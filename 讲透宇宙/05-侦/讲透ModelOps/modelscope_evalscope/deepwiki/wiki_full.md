# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/advanced_guides/custom_dataset/vlm.md](docs/en/advanced_guides/custom_dataset/vlm.md)
- [docs/en/best_practice/qwen3_coder.md](docs/en/best_practice/qwen3_coder.md)
- [docs/en/best_practice/qwen3_omni.md](docs/en/best_practice/qwen3_omni.md)
- [docs/en/best_practice/qwen3_vl.md](docs/en/best_practice/qwen3_vl.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/en/get_started/introduction.md](docs/en/get_started/introduction.md)
- [docs/en/get_started/supported_dataset/index.md](docs/en/get_started/supported_dataset/index.md)
- [docs/en/index.md](docs/en/index.md)
- [docs/en/third_party/bfcl_v3.md](docs/en/third_party/bfcl_v3.md)
- [docs/en/user_guides/backend/vlmevalkit_backend.md](docs/en/user_guides/backend/vlmevalkit_backend.md)
- [docs/zh/advanced_guides/custom_dataset/vlm.md](docs/zh/advanced_guides/custom_dataset/vlm.md)
- [docs/zh/best_practice/qwen3_omni.md](docs/zh/best_practice/qwen3_omni.md)
- [docs/zh/best_practice/qwen3_vl.md](docs/zh/best_practice/qwen3_vl.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [docs/zh/get_started/introduction.md](docs/zh/get_started/introduction.md)
- [docs/zh/get_started/supported_dataset/index.md](docs/zh/get_started/supported_dataset/index.md)
- [docs/zh/index.md](docs/zh/index.md)
- [docs/zh/third_party/bfcl_v3.md](docs/zh/third_party/bfcl_v3.md)
- [docs/zh/user_guides/backend/vlmevalkit_backend.md](docs/zh/user_guides/backend/vlmevalkit_backend.md)

</details>



EvalScope is a comprehensive model evaluation and benchmarking framework meticulously crafted by the ModelScope community. It offers a one-stop solution for evaluating Large Language Models (LLMs), Vision-Language Models (VLMs), Embedding models, Reranker models, and AIGC models [README.md:26-34](). The framework supports 70+ evaluation benchmarks, inference performance stress testing, and interactive result visualization [README.md:35-45]().

**Core Capabilities:**
- **Comprehensive Benchmarks**: Built-in support for industry-recognized benchmarks including MMLU, C-Eval, GSM8K, and HumanEval [README.md:37-38]().
- **Multi-modal & Multi-domain**: Native support for LLM, VLM (OCRBench, MMMU, MathVista, etc.), Audio, and AIGC evaluation [docs/zh/get_started/introduction.md:3-11]().
- **Multi-backend Integration**: Seamlessly routes tasks to Native, OpenCompass, VLMEvalKit, or RAGEval backends [README.md:39-40]().
- **Agent Evaluation**: Drives benchmarks inside a controlled multi-turn `AgentLoop` with pluggable tools, Docker sandboxes, and MCP server support [README.md:40-41, 80-83]().
- **Inference Performance Testing**: Measures TTFT, TPOT, RPS, and throughput under stress, including multi-turn agentic trace replay [README.md:41-42, 78-79]().
- **Interactive Visualization**: Provides a React-based Web Dashboard for model comparison and prediction inspection [README.md:42-43, 85-86]().

---

## High-Level Architecture

EvalScope follows a modular three-layer architecture designed for extensibility and unified access [docs/zh/get_started/introduction.md:19-23]().

### System Layers

| Layer | Components | Responsibility |
| :--- | :--- | :--- |
| **Input Layer** | CLI, Python API, `TaskConfig` | Handles user commands, argument parsing, and configuration normalization [docs/zh/get_started/introduction.md:25-27](). |
| **Core Layer** | Backends, Model Layer, Data Layer | Orchestrates model loading (`LazyModel`), data processing (`DataAdapter`), and metric calculation [docs/zh/get_started/introduction.md:29-41](). |
| **Output Layer** | Reports, Visualization, Tracking | Generates structured JSON/JSONL reports and provides Web Dashboard or third-party integration (WandB/SwanLab) [docs/zh/get_started/introduction.md:42-45](). |

### Architectural Data Flow

The following diagram maps natural language system concepts to their respective code entities and data flow paths.

Title: EvalScope Core Data Flow and Entity Mapping
```mermaid
graph TB
    subgraph "Input_Layer"
        CLI["evalscope_eval<br/>(evalscope/cli.py)"]
        PyAPI["run_task()<br/>(evalscope/run.py)"]
        TC["TaskConfig<br/>(evalscope/config.py)"]
    end
    
    subgraph "Core_Layer_Native_Backend"
        DE["DefaultEvaluator<br/>(evalscope/evaluator/default.py)"]
        LM["LazyModel<br/>(evalscope/models/lazy_model.py)"]
        DA["DataAdapter<br/>(evalscope/benchmarks/data_adapter.py)"]
        DL["DataLoader<br/>(evalscope/dataloader/dataloader.py)"]
    end

    subgraph "Execution_Logic"
        Judge["JudgeSystem<br/>(evalscope/benchmarks/judge/)"]
        Sandbox["SandboxBackend<br/>(evalscope/sandbox/backend/)"]
        AgentLoop["AgentLoop<br/>(evalscope/agent/agent_loop.py)"]
    end

    subgraph "Output_Layer"
        Cache["CacheManager<br/>(predictions/&reviews/)"]
        Dashboard["evalscope_service<br/>(React_WebUI)"]
    end

    CLI --> TC
    PyAPI --> TC
    TC --> DE
    DE --> LM
    DE --> DA
    DA --> DL
    DE --> Judge
    DE --> Sandbox
    DE --> AgentLoop
    DE --> Cache
    Cache --> Dashboard
```
Sources: [docs/zh/get_started/introduction.md:19-45](), [docs/en/get_started/introduction.md:19-45](), [README.md:82-83]()

---

## Core Components and Implementation

### 1. TaskConfig and Configuration
The `TaskConfig` class is the central source of truth for an evaluation task. It encapsulates model identifiers, dataset lists, generation parameters (e.g., `temperature`, `max_tokens`), and backend settings [docs/en/get_started/basic_usage.md:35-42](). It supports initialization from Python dictionaries, YAML, or JSON files [docs/en/get_started/basic_usage.md:44-88]().

### 2. DefaultEvaluator (Native Backend)
The `DefaultEvaluator` orchestrates the standard evaluation lifecycle:
1.  **Data Loading**: Uses `DataLoader` to fetch datasets from ModelScope or Hugging Face [docs/zh/get_started/basic_usage.md:243-248]().
2.  **Prediction**: Invokes the model (local or API) and stores results in `predictions/*.jsonl`.
3.  **Review**: Applies `DataAdapter` logic to extract answers and calculate sample-level scores, stored in `reviews/*.jsonl`.
4.  **Aggregation**: Summarizes scores into a final report using strategies like `mean_and_pass_at_k` or `mean_and_vote_at_k` [docs/zh/get_started/basic_usage.md:91-105, 194-205]().

### 3. Model Integration Layer
EvalScope abstracts model interaction through `LazyModel` and `OpenAICompatibleAPI`. It supports:
- **Local Loading**: Using `AutoModelForCausalLM` with `device_map='auto'` [docs/en/get_started/basic_usage.md:180-186]().
- **API Services**: Compatibility with OpenAI API, OpenAI Responses API, and Anthropic API formats [docs/en/get_started/basic_usage.md:153-193](), [README.md:97-98]().
- **Inference Engines**: Integration with vLLM, ms-swift, LMDeploy, and Ollama [docs/en/user_guides/backend/vlmevalkit_backend.md:92-158]().

### 4. LLM-as-a-Judge System
For subjective or complex tasks (e.g., `simple_qa`, `chinese_simpleqa`), EvalScope employs a Judge Model [docs/en/get_started/basic_usage.md:195-210]().
- **Strategies**: `JudgeStrategy.AUTO`, `LLM`, `RULE`, or `LLM_RECALL` [docs/zh/get_started/basic_usage.md:218-234]().
- **Configuration**: Managed via `judge_model_args` in `TaskConfig` [docs/zh/get_started/basic_usage.md:228-233]().

---

## Performance Testing (evalscope perf)

Separate from capability evaluation, the performance testing subsystem uses an asynchronous engine to stress test model endpoints, supporting both open-loop and closed-loop testing [README.md:41-42, 78-79](). It tracks metrics like TTFT (Time to First Token) and TPOT (Time Per Output Token) [README.md:41-42]().

Title: Performance Testing Subsystem Architecture
```mermaid
graph LR
    subgraph "Request_Engine"
        AsyncBench["AsyncBenchmark<br/>(evalscope/perf/benchmark.py)"]
        Sampler["DatasetPlugin<br/>(evalscope/perf/plugin/dataset/)"]
    end

    subgraph "Metrics"
        TTFT["TTFT_(First_Token)"]
        TPOT["TPOT_(Per_Token)"]
        TPS["TPS_(Throughput)"]
        TTFAT["TTFAT_(Turn_Action)"]
    end

    subgraph "Storage"
        SQLite["SQLite_DB<br/>(evalscope/perf/recorder.py)"]
    end

    AsyncBench --> Sampler
    AsyncBench --> TTFT
    AsyncBench --> TPOT
    AsyncBench --> TPS
    AsyncBench --> TTFAT
    TTFT & TPOT & TPS & TTFAT --> SQLite
```
Sources: [README.md:41-42, 78-79, 81-82](), [docs/zh/get_started/introduction.md:34-38, 57-58]()

---

## Key Features

### Agent Evaluation Mode
EvalScope can drive benchmarks inside a multi-turn `AgentLoop`. This supports pluggable strategies like `function_calling` or `react`, and provides full per-sample `agent_trace` recording for visualization in the dashboard [README.md:40-41, 78-79](). It also includes an **External Agent Bridge** to evaluate off-the-shelf CLI agents like Claude Code or OpenAI Codex [README.md:84-85]().

### Arena Mode
Supports pairwise battles between models to generate Elo ratings and intuitive rankings [README.md:43-44](). Modes include:
- **Single mode**: Individual model scoring.
- **Pairwise-baseline**: Comparison against a reference model.
- **Pairwise (all)**: Round-robin competition [docs/zh/get_started/introduction.md:52-55]().

### Cache and Checkpoint Management
The framework features a two-level caching system for predictions and reviews. Users can resume interrupted tasks by leveraging existing prediction files in the output directory [README.md:44-45, 80-81]().

---

## Page Navigation

- **[Getting Started](2)**: Quick installation and basic usage patterns.
- **[System Architecture](3)**: Detailed explanation of the three-layer architecture.
- **[Core Components](4)**: Detailed guides on `TaskConfig`, `DefaultEvaluator`, and `DataAdapter`.
- **[Evaluation Backends](5)**: Documentation for Native, OpenCompass, and VLMEvalKit backends.
- **[Performance Testing](6)**: Detailed stress testing and async engine configuration.
- **[Benchmark Catalogs](7)**: Comprehensive list of supported LLM and VLM benchmarks.

Sources: [README.md:35-45](), [docs/zh/index.md:20-80](), [docs/en/index.md:20-80]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/en/get_started/faq.md](docs/en/get_started/faq.md)
- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [docs/zh/get_started/faq.md](docs/zh/get_started/faq.md)
- [docs/zh/get_started/installation.md](docs/zh/get_started/installation.md)
- [evalscope/perf/plugin/datasets/flickr8k.py](evalscope/perf/plugin/datasets/flickr8k.py)
- [evalscope/perf/plugin/datasets/kontext_bench.py](evalscope/perf/plugin/datasets/kontext_bench.py)

</details>



This page provides a quick start guide for installing EvalScope and running your first model evaluation. It covers essential installation steps, basic command-line and Python API usage patterns, and how to interpret evaluation results.

---

## Installation

EvalScope requires Python 3.10 or higher and can be installed via `pip` or from source.

### Install via PyPI (Recommended)

The simplest installation method for most users is using `pip`. We recommend using `conda` to manage your environment.

```bash
# Create and activate a conda environment (recommended)
conda create -n evalscope python=3.10
conda activate evalscope

# Install EvalScope
pip install evalscope
```

**Optional Feature Modules:**

Install additional dependencies for specific features using extras:

| Feature | Installation Command |
|---------|----------------------|
| Inference Performance Testing | `pip install 'evalscope[perf]'` |
| Visualization Service (React WebUI) | `pip install 'evalscope[service]'` |
| AIGC Evaluation | `pip install 'evalscope[aigc]'` |
| OpenCompass Backend | `pip install 'evalscope[opencompass]'` |
| VLMEvalKit Backend | `pip install 'evalscope[vlmeval]'` |
| RAG Evaluation | `pip install 'evalscope[rag]'` |
| **All Features** | `pip install 'evalscope[all]'` |

Sources: [README.md:31-31](), [README.md:12-12](), [docs/en/get_started/installation.md:5-16](), [docs/en/get_started/installation.md:17-35]()

### Install from Source (Development)

For development or to use the latest features from the repository:

```bash
git clone https://github.com/modelscope/evalscope.git
cd evalscope/
pip install -e .

# Install optional dependencies for development
pip install -e '.[all]'
```

Sources: [README.md:15-15](), [docs/en/get_started/installation.md:48-79]()

---

## Two Ways to Run Evaluations

EvalScope provides two primary interfaces for running evaluations: a command-line interface (CLI) and a Python API. Both methods are functionally equivalent and converge on the same internal execution pipeline.

### Implementation and Data Flow

When an evaluation is triggered, the system parses the input into a `TaskConfig` object. This configuration is then passed to the `run_task` function, which orchestrates the evaluation lifecycle through the `DefaultEvaluator`.

```mermaid
graph TB
    subgraph "Entry_Points"
        CLI["evalscope eval CLI"]
        PythonAPI["run_task() API"]
    end
    
    subgraph "Configuration_Input"
        CLIArgs["CLI Arguments"]
        TaskConfigObj["TaskConfig Object"]
        PyDict["Python Dict"]
        YAMLJSON["YAML/JSON File"]
    end
    
    subgraph "Core_Logic"
        RunTask["evalscope.run.run_task"]
        ParseConfig["evalscope.config.parse_task_config"]
        TaskConfigClass["evalscope.config.TaskConfig"]
    end
    
    subgraph "Execution_Backends"
        Native["evalscope.run.evaluate_model (Native)"]
        OC["evalscope.backend.opencompass.OpenCompassBackendManager"]
        VLM["evalscope.backend.vlm_eval_kit.VLMEvalKitBackendManager"]
        RAG["evalscope.backend.rag_eval.RAGEvalBackendManager"]
    end
    
    CLI --> CLIArgs
    PythonAPI --> TaskConfigObj
    PythonAPI --> PyDict
    PythonAPI --> YAMLJSON
    
    CLIArgs --> RunTask
    TaskConfigObj --> RunTask
    PyDict --> RunTask
    YAMLJSON --> RunTask
    
    RunTask --> ParseConfig
    ParseConfig --> TaskConfigClass
    TaskConfigClass --> Native
    TaskConfigClass --> OC
    TaskConfigClass --> VLM
    TaskConfigClass --> RAG
```
**Diagram: Data Flow from Entry Points to Execution Backends**

Sources: [docs/en/get_started/basic_usage.md:26-88](), [docs/en/get_started/basic_usage.md:128-135]()

---

## Quick Start: Command Line Interface (CLI)

The `evalscope eval` command is the most recommended way to get started.

### First Evaluation Task
Run a quick test on the GSM8K and ARC benchmarks using a Qwen model:

```bash
evalscope eval \
 --model Qwen/Qwen2.5-0.5B-Instruct \
 --datasets gsm8k arc \
 --limit 5
```

**Basic Parameter Description:**
- `--model`: Specify the model's ModelScope ID (e.g., `Qwen/Qwen2.5-0.5B-Instruct`) or a local path.
- `--datasets`: Specify one or more dataset names, separated by spaces.
- `--limit`: Maximum number of samples to evaluate per dataset, convenient for quick verification.

### Evaluating Online API Models
EvalScope can evaluate any OpenAI-compatible API. This is the recommended way to start if you do not have a local GPU.

```bash
evalscope eval \
 --model your-model-name \
 --api-url $OPENAI_API_BASE_URL \
 --api-key $OPENAI_API_KEY \
 --eval-type openai_api \
 --datasets gsm8k \
 --limit 10
```

Sources: [README.md:30-33](), [docs/en/get_started/basic_usage.md:13-23](), [docs/en/get_started/basic_usage.md:153-181]()

---

## Quick Start: Python API

For programmatic integration, use the `run_task` function. It accepts a `TaskConfig` object, a dictionary, or a path to a configuration file.

### Using TaskConfig Object
The `TaskConfig` class provides type-safe configuration.

```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

task_cfg = TaskConfig(
    model='Qwen/Qwen2.5-0.5B-Instruct',
    datasets=['gsm8k', 'arc'],
    limit=5
)

run_task(task_cfg=task_cfg)
```

Sources: [docs/en/get_started/basic_usage.md:30-42]()

### Using Python Dictionary
```python
from evalscope.run import run_task

task_cfg = {
    'model': 'Qwen/Qwen2.5-0.5B-Instruct',
    'datasets': ['gsm8k', 'arc'],
    'limit': 5
}

run_task(task_cfg=task_cfg)
```

Sources: [docs/en/get_started/basic_usage.md:44-55]()

---

## Understanding Evaluation Results

Once the evaluation is complete, EvalScope prints a summary table and saves detailed reports to the output directory.

### CLI Result Table
The terminal displays an aggregated report including Model Name, Dataset Name, Metric Name, and Score.

```text
+-----------------------+----------------+-----------------+-----------------+---------------+-------+---------+
| Model Name            | Dataset Name   | Metric Name     | Category Name   | Subset Name   |   Num |   Score |
+=======================+================+=================+=================+===============+=======+=========+
| Qwen2.5-0.5B-Instruct | gsm8k          | AverageAccuracy | default         | main          |     5 |     0.4 |
+-----------------------+----------------+-----------------+-----------------+---------------+-------+---------+
```

### Output Artifacts
EvalScope organizes outputs in the following structure (default directory: `outputs/`):
- `reports/`: Summary scores in JSON and Markdown.
- `predictions/`: Raw model responses for every sample in JSONL format.
- `reviews/`: Individual sample scores and justifications (if using a judge) in JSONL format.
- `configs/`: A dump of the configuration used for the run.

Sources: [docs/en/get_started/basic_usage.md:91-105](), [docs/en/get_started/faq.md:103-103]()

---

## Visualizing Results

To launch the interactive Web Dashboard for in-depth analysis of scores and model predictions:

```bash
pip install 'evalscope[service]'
evalscope service
```

The dashboard allows you to compare multiple models side-by-side and inspect step-by-step **Agent Traces** for agentic benchmarks.

```mermaid
graph LR
    subgraph "Web_Dashboard"
        Dashboard["React_Frontend"]
        API["Flask_Service_API"]
    end
    
    subgraph "Storage_Entities"
        SQLite["evalscope.db (Perf_Metrics)"]
        JSONReports["outputs/ (Evaluation_Artifacts)"]
    end
    
    Dashboard <--> API
    API --> SQLite
    API --> JSONReports
```
**Diagram: Visualization System Architecture and Data Entities**

Sources: [README.md:41-43](), [README.md:48-73](), [README_zh.md:88-88](), [docs/en/get_started/basic_usage.md:107-116]()

---

## Configuration and Environment

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `model` | Model ID or local path. |
| `eval_type` | Backend type (e.g., `openai_api`, `llm_ckpt`). |
| `limit` | Max samples per dataset. |
| `generation_config` | Inference parameters like `temperature`, `max_tokens`. |
| `judge_model_args` | Configuration for LLM-as-a-Judge. |

### Multimodal Performance Testing
EvalScope supports stress testing for multimodal models using datasets like `flickr8k` or `kontext_bench`.

```bash
evalscope perf --dataset flickr8k --url http://.../v1/chat/completions
```

Sources: [docs/en/get_started/basic_usage.md:113-148](), [evalscope/perf/plugin/datasets/flickr8k.py:9-27](), [evalscope/perf/plugin/datasets/kontext_bench.py:9-27]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/trivia_qa.md](docs/en/benchmarks/trivia_qa.md)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/benchmarks/trivia_qa.md](docs/zh/benchmarks/trivia_qa.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/benchmark/adapters/default_data_adapter.py](evalscope/api/benchmark/adapters/default_data_adapter.py)
- [evalscope/api/benchmark/benchmark.py](evalscope/api/benchmark/benchmark.py)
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



This document describes the overall architecture of EvalScope, explaining how the major components interact to orchestrate model evaluation tasks. The architecture follows a three-layer design pattern that separates user input, core evaluation logic, and output generation.

For detailed information about specific components, refer to:
- Configuration parameters: [docs/en/get_started/parameters.md:1-118]()
- Core component details: [evalscope/evaluator/evaluator.py:1-146]()
- Python API usage: [evalscope/run.py:1-45]()

## Overview

EvalScope employs a **three-layer architecture** that cleanly separates concerns:

1. **Input Layer**: Accepts configuration from CLI, Python API, or configuration files.
2. **Core Execution Layer**: Orchestrates evaluation through adapters, models, and metrics.
3. **Output Layer**: Generates reports, visualizations, and cached results.

The system is designed around a central configuration object (`TaskConfig`) that flows through all components, enabling features like resumable evaluations and result caching.

```mermaid
graph TB
    subgraph InputLayer["Input Layer"]
        CLI["evalscope eval<br/>(evalscope/arguments.py)"]
        PythonAPI["run_task()<br/>(evalscope/run.py)"]
        ConfigFile["YAML/JSON<br/>Config Files"]
    end
    
    subgraph CoreLayer["Core Execution Layer"]
        TaskConfig["TaskConfig<br/>(evalscope/config.py)"]
        Evaluator["DefaultEvaluator<br/>(evalscope/evaluator/evaluator.py)"]
        DataAdapter["DataAdapter<br/>(evalscope/api/benchmark/benchmark.py)"]
        Model["LazyModel / ModelAPI<br/>(evalscope/api/model/)"]
        CacheManager["CacheManager<br/>(evalscope/api/evaluator/cache.py)"]
    end
    
    subgraph OutputLayer["Output Layer"]
        Reports["Report<br/>(evalscope/report/)"]
        Cache["predictions/<br/>reviews/"]
        Visualizers["evalscope app<br/>(evalscope/service/)"]
    end
    
    CLI --> TaskConfig
    PythonAPI --> TaskConfig
    ConfigFile --> TaskConfig
    
    TaskConfig --> Evaluator
    Evaluator --> DataAdapter
    Evaluator --> Model
    Evaluator --> CacheManager
    
    Evaluator --> Reports
    CacheManager --> Cache
    Reports --> Visualizers
```

**Three-Layer Architecture Overview**

Sources: [evalscope/config.py:114-211](), [evalscope/evaluator/evaluator.py:89-146](), [evalscope/run.py:19-48]()

## Central Configuration: TaskConfig

The `TaskConfig` class serves as the single source of truth for all evaluation parameters. It is initialized early in the execution pipeline and passed to all components that require configuration data.

| Configuration Category | Key Parameters | Description |
|----------------------|----------------|-------------|
| **Model** | `model`, `model_id`, `model_args` | Model identification and loading parameters [evalscope/config.py:116-123]() |
| **Datasets** | `datasets`, `dataset_args`, `dataset_dir` | Dataset selection and loading configuration [evalscope/config.py:133-144]() |
| **Generation** | `generation_config` | Model inference parameters (temperature, max_tokens, etc.) [evalscope/config.py:149-150]() |
| **Evaluation** | `eval_type`, `eval_backend`, `eval_batch_size` | Evaluation strategy and parallelism [evalscope/config.py:153-174]() |
| **Caching** | `use_cache`, `rerun_review`, `work_dir` | Result persistence and reuse [evalscope/config.py:177-188]() |
| **Agent** | `agent_config` | Native or external agent evaluation mode [evalscope/config.py:29-32]() |
| **Sandbox** | `sandbox` | `SandboxTaskConfig` for isolated code execution [evalscope/config.py:81-111]() |

The `TaskConfig` object is typically parsed from user input via `parse_task_config` [evalscope/config.py:25]() and validated using Pydantic fields.

Sources: [evalscope/config.py:114-250](), [evalscope/arguments.py:43-112]()

## Evaluation Orchestration: DefaultEvaluator

The `DefaultEvaluator` implements the core evaluation loop. It handles the complete pipeline from loading datasets to generating reports.

```mermaid
graph TB
    subgraph EvaluatorComponents["DefaultEvaluator Components"]
        Evaluator["DefaultEvaluator<br/>(evalscope/evaluator/evaluator.py:89)"]
        
        Benchmark["benchmark: DataAdapter"]
        Model["model: Model"]
        Outputs["outputs: OutputsStructure"]
        TaskCfg["task_config: TaskConfig"]
        Cache["cache_manager: CacheManager"]
        Reviewer["batch_reviewer: BatchReviewer"]
        
        Evaluator --> Benchmark
        Evaluator --> Model
        Evaluator --> Outputs
        Evaluator --> TaskCfg
        Evaluator --> Cache
        Evaluator --> Reviewer
    end
    
    subgraph ExecutionFlow["Evaluation Lifecycle"]
        Eval["eval()<br/>(evalscope/evaluator/evaluator.py:147)"]
        CollectItems["_collect_work_items()<br/>(evalscope/evaluator/evaluator.py:204)"]
        RunPool["_run_pool()<br/>(evalscope/evaluator/evaluator.py:255)"]
        AggScores["_aggregate_scores()<br/>(evalscope/evaluator/evaluator.py:313)"]
        
        Eval --> CollectItems
        CollectItems --> RunPool
        RunPool --> AggScores
    end
```

**Evaluator Component Structure**

### Evaluation Pipeline Phases

The evaluation process in `DefaultEvaluator.eval()` follows these steps:

**Phase 1: Dataset Loading**
- `self.benchmark.load_dataset()` retrieves the data [evalscope/evaluator/evaluator.py:161]().
- Subsets are identified and logged [evalscope/evaluator/evaluator.py:167-168]().

**Phase 2: Unified Work Pool Construction**
- `_collect_work_items()` flattens all subsets into a single pool of `_WorkItem` objects [evalscope/evaluator/evaluator.py:171]().
- This phase checks the `CacheManager` to skip already processed samples [evalscope/evaluator/evaluator.py:131-135]().

**Phase 3: Execution (`_run_pool`)**
- Uses `run_in_threads_with_progress` to execute predictions and reviews in parallel [evalscope/evaluator/evaluator.py:24]().
- The number of concurrent threads is controlled by `eval_batch_size` [evalscope/config.py:168-174]().
- For each item, it performs prediction and metric calculation [evalscope/evaluator/evaluator.py:179]().

**Phase 4: Score Aggregation and Reporting**
- Aggregates sample-level scores into subset-level metrics [evalscope/evaluator/evaluator.py:183]().
- Generates a final `Report` and writes it to the output directory [evalscope/evaluator/evaluator.py:185-186]().

Sources: [evalscope/evaluator/evaluator.py:89-196](), [evalscope/evaluator/evaluator.py:204-350]()

## Dataset Loading and Processing Pipeline

The dataset system uses a hierarchical loader pattern to support various sources (ModelScope, HuggingFace, local files).

```mermaid
graph TB
    subgraph LoaderLayer["DataLoader Hierarchy"]
        DataLoader["DataLoader<br/>(evalscope/api/dataset/loader.py)"]
        RemoteLoader["RemoteDataLoader<br/>(evalscope/api/dataset/loader.py)"]
        LocalLoader["LocalDataLoader<br/>(evalscope/api/dataset/loader.py)"]
        
        DataLoader -.-> RemoteLoader
        DataLoader -.-> LocalLoader
    end
    
    subgraph DataSources["Data Sources"]
        MS["ModelScope Hub"]
        HF["HuggingFace Hub"]
        JSONL["Local .jsonl"]
        CSV["Local .csv"]
        
        MS --> RemoteLoader
        HF --> RemoteLoader
        JSONL --> LocalLoader
        CSV --> LocalLoader
    end
    
    subgraph Output["Dataset Output"]
        MemoryDataset["DatasetDict<br/>(evalscope/api/dataset/dataset.py)"]
        RemoteLoader --> MemoryDataset
        LocalLoader --> MemoryDataset
    end
```

**Dataset Loading Architecture**

### Key Data Components
- **DataLoader**: Abstract base defining the `load()` interface [evalscope/api/dataset/loader.py]().
- **RemoteDataLoader**: Handles downloading from hubs and disk caching [evalscope/api/dataset/loader.py]().
- **LocalDataLoader**: Parses local files (JSONL, CSV, TSV) [evalscope/api/dataset/loader.py]().
- **DataAdapter**: Bridges the raw dataset records to the `Sample` format. The `DefaultDataAdapter` provides a standard pipeline for prompt formatting and few-shot loading [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]().

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:51-121](), [evalscope/api/benchmark/benchmark.py:77-80]()

## Model Integration Layer

EvalScope abstracts model interaction via the `Model` and `ModelAPI` classes, managed through a `LazyModel` wrapper to delay resource allocation.

| Component | Role | File Path |
|-----------|------|-----------|
| `LazyModel` | Defers model loading until the first inference call. | [evalscope/run.py:141]() |
| `ModelAPI` | Handles OpenAI-compatible, Anthropic, and LiteLLM services. | [evalscope/api/model/model.py]() |
| `GenerateConfig` | Unified dataclass for sampling parameters (temperature, max_tokens, etc.). | [evalscope/api/model/generate_config.py]() |
| `ModelTask` | Defines the task type (e.g., `TEXT_GENERATION`, `IMAGE_GENERATION`). | [evalscope/constants.py:122-125]() |

### Inference Data Flow
1. `DefaultEvaluator` calls model prediction through the `DataAdapter.run_inference()` [evalscope/api/benchmark/benchmark.py:81]().
2. The model applies the `chat_template` if it's a local checkpoint [evalscope/config.py:129-130]().
3. Requests are sent to the backend (Transformers, OpenAI API, etc.).
4. Performance metrics (TTFT, latency, token usage) are collected by `PerfCollector` [evalscope/evaluator/evaluator.py:145]().

Sources: [evalscope/run.py:130-153](), [evalscope/evaluator/evaluator.py:107-146]()

## Output and Cache Structure

EvalScope uses a structured directory for all outputs, managed by the `OutputsStructure` class.

```
outputs/{timestamp}/
├── configs/
│   └── task_config.yaml              # Saved TaskConfig [evalscope/run.py:160]()
├── logs/
│   └── eval_log.log                  # Execution logs [evalscope/run.py:34]()
├── predictions/
│   └── {model_id}/
│       └── {benchmark}.jsonl         # Inference results [evalscope/evaluator/evaluator.py:79]()
├── reviews/
│   └── {model_id}/
│       └── {benchmark}.jsonl         # Metric scores [evalscope/evaluator/evaluator.py:138]()
└── reports/
    └── {model_id}/
        └── {benchmark}.json          # Detailed metrics [evalscope/report/combinator.py:39-56]()
```

### Cache Logic
- **`use_cache`**: If set, the `work_dir` is pointed to the specified directory to resume tasks [evalscope/run.py:68-70]().
- **`rerun_review`**: If true, the system reuses predictions but forces re-scoring [evalscope/config.py:181-184]().

Sources: [evalscope/run.py:63-89](), [evalscope/config.py:177-188](), [evalscope/evaluator/evaluator.py:131-142]()

## Backend System Architecture

EvalScope supports multiple pluggable backends. The `Native` backend is the default, but others can be selected via `eval_backend`.

| Backend | Manager Class | Description |
|---------|---------------|-------------|
| **Native** | `DefaultEvaluator` | Built-in logic for LLM, VLM, and Code tasks [evalscope/run.py:39](). |
| **OpenCompass** | `OpenCompassBackendManager` | Integration with OpenCompass framework [evalscope/run.py:115](). |
| **VLMEvalKit** | `VLMEvalKitBackendManager` | Integration with VLMEvalKit for vision-language models [evalscope/run.py:119](). |
| **RAGEval** | `RAGEvalBackendManager` | Evaluation for RAG pipelines and MTEB [evalscope/run.py:123](). |

Backend selection is handled by `get_backend_manager_class` in the runtime layer [evalscope/run.py:111-127]().

Sources: [evalscope/run.py:92-127](), [evalscope/constants.py:96-101]()

---

# Page: Core Components

# Core Components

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



This page provides an overview of the main components that drive evaluation execution in EvalScope. Each component plays a specific role in the evaluation pipeline, from parsing configuration to generating reports.

**Detailed documentation for each component:**
- **[TaskConfig and Configuration](#4.1)** — Comprehensive guide to TaskConfig dataclass, all configuration parameters, validation, and default initialization logic.
- **[DefaultEvaluator](#4.2)** — Main orchestrator class, evaluation lifecycle phases, parallel execution, and hook system.
- **[DataAdapter System](#4.3)** — Abstract DataAdapter interface, DefaultDataAdapter implementation, benchmark registration, and custom adapter creation.
- **[Data Loading Pipeline](#4.4)** — DataLoader hierarchy (Remote/Local/Dict), dataset loading strategies, caching, and sample preprocessing.
- **[Model Integration](#4.5)** — How models are loaded and invoked (local ModelScope/HF, OpenAI-compatible APIs, service endpoints).
- **[Cache Management](#4.6)** — Two-level caching system (predictions and reviews), cache directory structure, use-cache and rerun-review flags.
- **[LLM Judge System](#4.7)** — LLM-as-a-Judge for subjective evaluation, judge strategies (AUTO, LLM, RULE, LLM_RECALL), judge model configuration.
- **[Sandbox Execution](#4.8)** — Sandboxed code execution for code benchmarks, SandboxBackend implementations (Enclave/Volcengine), configuration.

## Core Component Architecture

The evaluation system is organized into several key components that work together to execute evaluations. The following diagram bridges the high-level system concepts with the actual code entities:

**System to Code Entity Mapping**

```mermaid
graph TB
    subgraph "Input & Config"
        CLI["evalscope eval"]
        API["run_task()"]
        Config["TaskConfig"]
        SConfig["SandboxTaskConfig"]
    end
    
    subgraph "Execution Orchestration"
        Evaluator["DefaultEvaluator"]
        Pool["_PoolContext"]
        Work["_WorkItem"]
        Tracker["ProgressTracker"]
    end
    
    subgraph "Benchmark & Logic"
        Adapter["DataAdapter"]
        Judge["LLMJudgeMixin"]
        Sandbox["SandboxMixin"]
        BatchRev["BatchReviewer"]
    end
    
    subgraph "Inference Layer"
        Model["Model"]
        LazyModel["LazyModel"]
        GenConfig["GenerateConfig"]
        Perf["PerfCollector"]
    end
    
    subgraph "Persistence & State"
        Cache["CacheManager"]
        Outputs["OutputsStructure"]
        TaskState["TaskState"]
    end

    CLI --> Config
    API --> Config
    Config --> SConfig
    Config --> Evaluator
    
    Evaluator --> Adapter
    Evaluator --> Model
    Evaluator --> Cache
    Evaluator --> BatchRev
    Evaluator --> Perf
    
    Evaluator -- "updates" --> Tracker
    Evaluator -- "creates" --> Pool
    Pool -- "contains" --> Work
    
    Adapter -- "uses" --> Judge
    Adapter -- "uses" --> Sandbox
    
    Model -- "produces" --> TaskState
    TaskState -- "saved by" --> Cache
    Cache -- "writes to" --> Outputs
```
**Sources:** [evalscope/run.py:19-48](), [evalscope/config.py:114-185](), [evalscope/evaluator/evaluator.py:89-146](), [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]()

## Component Descriptions

### 1. TaskConfig: Central Configuration Object
`TaskConfig` is the central dataclass holding all evaluation parameters, from model IDs to dataset arguments. It supports initialization from CLI arguments or nested dictionaries. [evalscope/config.py:114-123]()

*   **Key Fields**: `model`, `datasets`, `eval_batch_size`, `use_cache`, and `generation_config`. [evalscope/config.py:116-179]()
*   **Sandbox Config**: Uses `SandboxTaskConfig` to manage code execution environments, including engine selection (Docker/Volcengine) and pool size. [evalscope/config.py:81-112]()
*   **Validation**: Uses Pydantic-style validation to ensure parameters like `eval_batch_size` or `limit` are correctly parsed. [evalscope/config.py:7-22]()

**See [TaskConfig and Configuration](#4.1)** for complete parameter reference.

### 2. DefaultEvaluator: Evaluation Orchestrator
The `DefaultEvaluator` coordinates the evaluation lifecycle. It handles loading datasets, flattening all subsets into a **single unified work pool** ([evalscope/evaluator/evaluator.py:148-158]()), and managing the thread pool for inference.

*   **Phase 1 (Collection)**: Gathers `_WorkItem` objects across all subsets via `_collect_work_items`. [evalscope/evaluator/evaluator.py:170-176]()
*   **Phase 2 (Execution)**: Processes the pool using `_run_pool` which invokes `run_in_threads_with_progress`. [evalscope/evaluator/evaluator.py:178-180]()
*   **Phase 3 (Aggregation)**: Aggregates scores per subset and generates the final `Report`. [evalscope/evaluator/evaluator.py:182-190]()
*   **Instrumentation**: Uses `PerfCollector` to gather latency and token usage metrics. [evalscope/evaluator/evaluator.py:145]()

**See [DefaultEvaluator](#4.2)** for details on the execution flow.

### 3. DataAdapter System
The `DataAdapter` defines how a specific benchmark's data is transformed into model prompts and how outputs are scored.
*   **Prompting**: Handles `few_shot_num`, `system_prompt`, and custom templates. [docs/en/get_started/parameters.md:103-107]()
*   **Scoring**: Provides methods to calculate metrics and aggregate results (e.g., `mean`, `pass@k`, `vote@k`). [docs/en/get_started/parameters.md:111]()

**See [DataAdapter System](#4.3)** for the adapter hierarchy.

### 4. Data Loading Pipeline
The system fetches and preprocesses data through a structured loading pipeline.
*   **Sources**: Supports ModelScope, HuggingFace, and local file paths. [evalscope/config.py:139-143]()
*   **Preprocessing**: Handles `limit` (integer count or float fraction), `shuffle`, and `repeats` logic. [evalscope/config.py:145-166]()

**See [Data Loading Pipeline](#4.4)** for details.

### 5. Model Integration Layer
EvalScope uses a `LazyModel` wrapper to defer actual model loading until the first inference call. [evalscope/run.py:141]()
*   **Local Models**: Inference via `llm_ckpt` (transformers) or `text2image` (diffusers). [evalscope/constants.py:77-79]()
*   **API Models**: Supports OpenAI-compatible endpoints, OpenAI Responses API, Anthropic, and LiteLLM. [evalscope/constants.py:82-85]()
*   **Generation**: Controlled by `generation_config`, supporting parameters like `temperature`, `max_tokens`, and `reasoning_effort`. [docs/en/get_started/parameters.md:41-72]()

**See [Model Integration](#4.5)** for model loading patterns.

### 6. Cache and Persistence
The system uses a robust caching mechanism managed by `CacheManager` and `BatchReviewer`.
*   **Predictions**: Saved as `TaskState` objects in the `predictions/` directory. [evalscope/evaluator/evaluator.py:52-54]()
*   **Reviews**: Saved as scores in the `reviews/` directory. [evalscope/evaluator/evaluator.py:131-142]()
*   **OutputsStructure**: Manages the filesystem hierarchy for logs, reports, and configs. [evalscope/run.py:74-89]()

**See [Cache Management](#4.6)** for cache management.

## Evaluation Sequence Flow

The following sequence diagram illustrates the interaction between core code entities during an evaluation run via `run_task`.

```mermaid
sequenceDiagram
    participant U as User
    participant R as run_task()
    participant C as TaskConfig
    participant E as DefaultEvaluator
    participant M as LazyModel
    participant A as DataAdapter
    participant CM as CacheManager
    participant PT as ProgressTracker

    U->>R: calls with config dict
    R->>C: parse_task_config()
    C-->>R: TaskConfig instance
    R->>PT: make_tracker(enabled, ...)
    R->>M: init LazyModel(task_config)
    R->>A: get_benchmark(dataset_name)
    R->>E: init DefaultEvaluator(benchmark, model, ...)
    
    E->>A: load_dataset()
    A-->>E: DatasetDict
    
    E->>CM: load cached results
    CM-->>E: context (_PoolContext)
    
    Note over E,M: Unified Pool Execution (_run_pool)
    E->>M: predict(sample)
    M-->>E: ModelOutput
    E->>PT: update(1)
    E->>CM: save TaskState (JSONL)
    
    E->>A: calculate_metrics(TaskState)
    A-->>E: SampleScore
    E->>CM: save SampleScore (JSONL)
    
    E->>A: aggregate_scores()
    A-->>E: Report
    E-->>R: res_dict
    R-->>U: Final Results
```
**Sources:** [evalscope/run.py:19-167](), [evalscope/evaluator/evaluator.py:147-195](), [evalscope/utils/tqdm_utils/progress_tracker.py:94-104]()

## Summary Table of Core Entities

| Code Entity | Purpose | File Path |
| :--- | :--- | :--- |
| `TaskConfig` | Central parameters & validation | [evalscope/config.py:114]() |
| `DefaultEvaluator` | Orchestrates inference and scoring | [evalscope/evaluator/evaluator.py:89]() |
| `LazyModel` | Manages deferred model initialization | [evalscope/run.py:141]() |
| `DataAdapter` | Benchmark-specific logic interface | [evalscope/evaluator/evaluator.py:28]() |
| `ProgressTracker` | File-backed progress reporting | [evalscope/utils/tqdm_utils/progress_tracker.py:14]() |
| `CacheManager` | Manages persistence of states/scores | [evalscope/evaluator/evaluator.py:17]() |

**Sources:** [evalscope/config.py:114](), [evalscope/evaluator/evaluator.py:89](), [evalscope/run.py:141](), [evalscope/utils/tqdm_utils/progress_tracker.py:14](), [evalscope/evaluator/evaluator.py:17-28]()

---

# Page: TaskConfig and Configuration

# TaskConfig and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



This document describes the `TaskConfig` class and the configuration system that controls evaluation behavior in EvalScope. The `TaskConfig` centralizes all parameters needed for evaluation, including model specifications, dataset settings, generation parameters, and workflow controls.

## Purpose and Scope

The configuration system provides a unified interface for specifying evaluation tasks through multiple input formats (command-line arguments, Python dictionaries, YAML/JSON files). The `TaskConfig` class validates inputs, sets intelligent defaults, and ensures all components of the evaluation pipeline receive consistent configuration. It is implemented as a Pydantic-based dataclass for robust validation and serialization.

**Sources:** [evalscope/config.py:114-117](), [evalscope/arguments.py:9-105]()

## Configuration Input Formats

EvalScope accepts configuration from four different sources, all of which are parsed into a `TaskConfig` object:

Title: Configuration Input Flow
```mermaid
graph TD
    CLI["Command Line Arguments<br/>(argparse.Namespace)"]
    Dict["Python Dictionary<br/>(dict)"]
    YAML["YAML File<br/>(.yaml/.yml)"]
    JSON["JSON File<br/>(.json)"]
    
    CLI --> Parser["TaskConfig.from_args()"]
    Dict --> Parser["TaskConfig.from_dict()"]
    YAML --> Parser["yaml_to_dict()"]
    JSON --> Parser["json_to_dict()"]
    
    Parser --> TaskConfig["TaskConfig Class Instance"]
    
    TaskConfig --> Validation["model_validator / field_validator<br/>Validation & Defaults"]
    Validation --> ReadyConfig["Ready for Evaluation"]
```

The `parse_task_config()` function handles format detection and conversion:

- **TaskConfig object**: Passed through directly [evalscope/config.py:328-331]()
- **Dictionary**: Converted via `TaskConfig.from_dict()` [evalscope/config.py:332-334]()
- **Namespace (CLI)**: Converted via `TaskConfig.from_args()` [evalscope/config.py:335-337]()
- **YAML/JSON file**: Loaded and converted based on extension [evalscope/config.py:338-346]()

**Sources:** [evalscope/config.py:328-350](), [evalscope/run.py:19-28]()

## TaskConfig Class Structure

The `TaskConfig` class organizes parameters into logical groups:

Title: TaskConfig Entity Space
```mermaid
graph LR
    TaskConfig["class TaskConfig(BaseArgument)"]
    
    TaskConfig --> ModelParams["Model Parameters<br/>model, model_id<br/>model_args, model_task<br/>chat_template"]
    TaskConfig --> DatasetParams["Dataset Parameters<br/>datasets, dataset_args<br/>dataset_dir, dataset_hub<br/>limit, repeats"]
    TaskConfig --> GenConfig["Generation Config<br/>generation_config<br/>(GenerateConfig object)"]
    TaskConfig --> EvalParams["Evaluation Parameters<br/>eval_type, eval_backend<br/>eval_config, eval_batch_size"]
    TaskConfig --> JudgeParams["Judge Parameters<br/>judge_strategy<br/>judge_model_args<br/>analysis_report"]
    TaskConfig --> WorkflowParams["Workflow Parameters<br/>work_dir, use_cache<br/>rerun_review, seed<br/>debug, ignore_errors"]
    TaskConfig --> SandboxParams["Sandbox Parameters<br/>sandbox: SandboxTaskConfig"]
    TaskConfig --> AgentParams["Agent Parameters<br/>agent_config: AgentConfigUnion"]
```

**Sources:** [evalscope/config.py:114-188]()

## Core Configuration Parameters

### Model Parameters

These parameters specify which model to evaluate and how to load it:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model` | `str \| Model \| ModelAPI` | Model identifier, path, or object | `None` |
| `model_id` | `str` | Display name for reports | Auto-generated from model |
| `model_args` | `Dict` | Model loading arguments (revision, precision, device_map) | `{}` |
| `model_task` | `str` | Task type (`text_generation` or `image_generation`) | `text_generation` |
| `chat_template` | `str` | Custom Jinja2 chat template | `None` |

**Sources:** [evalscope/config.py:116-130](), [evalscope/arguments.py:46-52]()

### Dataset Parameters

These parameters control which datasets to evaluate and how to process them:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `datasets` | `List[str]` | Dataset names to evaluate | `[]` |
| `dataset_args` | `Dict` | Per-dataset configuration | `{}` |
| `dataset_dir` | `str` | Local cache directory | `DEFAULT_DATASET_CACHE_DIR` |
| `dataset_hub` | `str` | Source hub (modelscope/huggingface) | `modelscope` |
| `limit` | `int \| float` | Max samples per dataset (count or fraction) | `None` |
| `repeats` | `int` | Repeat each sample N times for pass@k metrics | `1` |

The `dataset_args` dictionary allows per-dataset customization. Common options include `few_shot_num`, `subset_list`, `prompt_template`, `metric_list`, and `aggregation` method [docs/en/get_started/parameters.md:94-115]().

**Sources:** [evalscope/config.py:133-147](), [evalscope/arguments.py:55-58]()

### Generation Configuration

The `generation_config` parameter accepts either a dictionary or a `GenerateConfig` object. During initialization, dictionaries are automatically converted to `GenerateConfig` instances [evalscope/config.py:149-151]():

| Parameter | Type | Description | Backend Support |
|-----------|------|-------------|-----------------|
| `max_tokens` | `int` | Maximum tokens to generate | All |
| `temperature` | `float` | Sampling temperature (0=greedy, higher=random) | All |
| `top_p` | `float` | Nucleus sampling threshold | All |
| `top_k` | `int` | Top-k sampling | Transformers, vLLM |
| `do_sample` | `bool` | Enable sampling vs greedy decode | Transformers |
| `timeout` | `int` | Request timeout in seconds | All |
| `stream` | `bool` | Enable streaming responses | All |
| `reasoning_history` | `str` | Encoding for prior-turn reasoning (`none`, `think_tag`, `reasoning_field`) | OpenAI-compatible |

**Sources:** [evalscope/config.py:149-151](), [evalscope/api/model/generate_config.py:39-138](), [docs/en/get_started/parameters.md:41-72]()

### Evaluation Parameters

These control the evaluation process itself:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `eval_type` | `str` | Evaluation mode (llm_ckpt/openai_api/litellm) | Auto-detected |
| `eval_backend` | `str` | Backend framework (Native/OpenCompass/VLMEvalKit/RAGEval) | `Native` |
| `eval_config` | `str \| Dict` | Backend-specific configuration | `None` |
| `eval_batch_size` | `int` | Concurrent processing batch size / concurrency | `1` |

The `eval_type` is automatically determined based on other parameters [evalscope/config.py:199-223]().

**Sources:** [evalscope/config.py:153-175](), [evalscope/arguments.py:64-83]()

### Sandbox and Agent Parameters

Newer configurations support unified sandbox and agent loop settings:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sandbox` | `SandboxTaskConfig` | Configuration for Docker/Volcengine sandbox execution [evalscope/config.py:81-112]() |
| `agent_config` | `AgentConfigUnion` | Configuration for NativeAgentLoop or ExternalAgentBridge [evalscope/config.py:186-188]() |

**Sources:** [evalscope/config.py:81-112](), [evalscope/config.py:186-188]()

## Configuration Lifecycle

Title: TaskConfig Initialization Lifecycle
```mermaid
graph TD
    Input["Input Configuration<br/>(CLI/Dict/YAML/JSON)"]
    Input --> Parse["parse_task_config()"]
    Parse --> Create["TaskConfig() instance"]
    Create --> ModelVal["@model_validator(mode='before')<br/>_init_deprecated_fields()"]
    
    ModelVal --> ModelValAfter["@model_validator(mode='after')<br/>_init_model_and_id()"]
    ModelValAfter --> InitGen["_init_default_generation_config()"]
    InitGen --> InitSandbox["_init_default_sandbox_config()"]
    InitSandbox --> InitAgent["_init_agent_config()"]
    
    InitAgent --> Validated["Validated TaskConfig Instance"]
```

The validation logic is orchestrated via Pydantic validators:

1. **Deprecated Fields Handling**: Maps legacy parameters like `timeout` and `stream` into `generation_config` [evalscope/config.py:255-276]().
2. **Model and ID initialization**: Auto-detects `eval_type` based on `api_url` presence and generates `model_id` [evalscope/config.py:199-223]().
3. **Generation config defaults**: Sets task-specific defaults (e.g., `temperature=0.0` for services) and converts dicts to `GenerateConfig` objects [evalscope/config.py:225-246]().
4. **Sandbox and Agent Initialization**: Folds legacy sandbox fields into the `SandboxTaskConfig` object and validates agent configurations [evalscope/config.py:278-291]().

**Sources:** [evalscope/config.py:191-315]()

## Configuration Serialization

The `TaskConfig` provides methods for serialization and persistence while protecting sensitive data:

- **to_dict()**: Converts the config to a dictionary, automatically removing sensitive keys like `api_key` from the primary model and judge configurations using `_secretize_api_keys` [evalscope/config.py:317-326]().
- **dump_yaml()**: Saves the configuration to the `outputs/configs/` directory. It generates a hash of the config via `gen_hash` to ensure unique filenames [evalscope/config.py:307-315]().

**Sources:** [evalscope/config.py:307-326](), [evalscope/config.py:37-51]()

## Command Line Argument Parsing

The `arguments.py` module defines CLI argument structure using `argparse`. A custom action `ParseStrArgsAction` [evalscope/arguments.py:9-41]() allows parameters like `--model-args` or `--generation-config` to accept either JSON strings or comma-separated `key=value` pairs.

```bash
# JSON format example
evalscope eval --model-args '{"revision": "master", "precision": "torch.float16"}'

# Key=value format example
evalscope eval --generation-config temperature=0.7,max_tokens=512
```

**Sources:** [evalscope/arguments.py:9-41](), [evalscope/arguments.py:46-61]()

## Access Patterns in the System

- **DefaultEvaluator**: Uses `task_config` to initialize the `CacheManager`, `BatchReviewer`, and `PerfCollector` [evalscope/evaluator/evaluator.py:107-145]().
- **OpenAICompatibleAPI**: Consumes `GenerateConfig` to handle `retries`, `retry_interval`, and `reasoning_history` during API calls [evalscope/models/openai_compatible.py:114-140]().
- **BFCLV4Adapter**: Accesses `task_config.api_url` and `task_config.api_key` to initialize its internal API handlers for function calling evaluation [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:175-185]().

**Sources:** [evalscope/evaluator/evaluator.py:107-145](), [evalscope/models/openai_compatible.py:114-140](), [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:175-185]()

---

# Page: DefaultEvaluator

# DefaultEvaluator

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



## Overview

The `DefaultEvaluator` is the main orchestrator class in EvalScope's Native backend. It manages the complete evaluation lifecycle by coordinating data loading, model inference, metric calculation, caching, and report generation [evalscope/evaluator/evaluator.py:1-10](). Unlike legacy evaluators that processed subsets sequentially, the modern `DefaultEvaluator` flattens all subsets into a **unified work pool**, ensuring that slow samples in one subset do not block progress in others [evalscope/evaluator/evaluator.py:89-98]().

**Sources**: [evalscope/evaluator/evaluator.py:1-10](), [evalscope/evaluator/evaluator.py:89-98](), [evalscope/evaluator/evaluator.py:147-158]()

---

## Core Responsibilities

The `DefaultEvaluator` implements the `Evaluator` abstract base class and handles the following:

1.  **Unified Pool Management**: Flattens all benchmark subsets into a single task queue [evalscope/evaluator/evaluator.py:170-176]().
2.  **Inference Orchestration**: Executes model predictions in parallel using `TaskConfig.eval_batch_size` [evalscope/evaluator/evaluator.py:281-315]().
3.  **Atomic Review**: Calculates metrics per sample immediately after prediction (unless batch scoring is enabled) [evalscope/evaluator/evaluator.py:91-98]().
4.  **Resumable Execution**: Leverages a two-level cache (predictions and reviews) managed by `CacheManager` [evalscope/evaluator/evaluator.py:131-135]().
5.  **Performance Collection**: Tracks per-request metrics (latency, TTFT, token usage) via `PerfCollector` [evalscope/evaluator/evaluator.py:145-145]().
6.  **Progress Tracking**: Integrates with `ProgressTracker` to provide real-time status updates via a JSON snapshot [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]().

**Sources**: [evalscope/evaluator/evaluator.py:89-145](), [evalscope/evaluator/evaluator.py:170-176](), [evalscope/evaluator/evaluator.py:281-315](), [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]()

---

## Component Architecture

The diagram below maps the natural language components to their corresponding code entities.

### System Entity Map
```mermaid
graph TB
    subgraph "Configuration & Interface"
        TaskConfig["TaskConfig<br/>(evalscope/config.py)"]
        DataAdapter["DataAdapter<br/>(evalscope/api/benchmark.py)"]
        Model["Model<br/>(evalscope/api/model/model.py)"]
    end
    
    subgraph "Core Orchestrator"
        DefaultEvaluator["DefaultEvaluator<br/>(evalscope/evaluator/evaluator.py)"]
        BatchReviewer["BatchReviewer<br/>(evalscope/evaluator/batch_reviewer.py)"]
        PerfCollector["PerfCollector<br/>(evalscope/evaluator/perf_collector.py)"]
        ProgressTracker["ProgressTracker<br/>(evalscope/utils/tqdm_utils/progress_tracker.py)"]
    end
    
    subgraph "Storage & Caching"
        CacheManager["CacheManager<br/>(evalscope/api/evaluator/cache.py)"]
        OutputsStructure["OutputsStructure<br/>(evalscope/utils/io_utils.py)"]
    end
    
    TaskConfig --> DefaultEvaluator
    DataAdapter --> DefaultEvaluator
    Model --> DefaultEvaluator
    
    DefaultEvaluator --> CacheManager
    DefaultEvaluator --> BatchReviewer
    DefaultEvaluator --> PerfCollector
    DefaultEvaluator --> ProgressTracker
    
    CacheManager --> OutputsStructure
```
**Sources**: [evalscope/evaluator/evaluator.py:107-145](), [evalscope/run.py:129-153](), [evalscope/utils/tqdm_utils/progress_tracker.py:139-157]()

### Key Class Attributes
| Attribute | Type | Role |
|-----------|------|------|
| `self.benchmark` | `DataAdapter` | Provides benchmark-specific logic (loading, scoring) [evalscope/evaluator/evaluator.py:115](). |
| `self.model` | `Model` | Interface for model inference (often a `LazyModel`) [evalscope/evaluator/evaluator.py:116](). |
| `self.cache_manager` | `CacheManager` | Handles disk persistence for intermediate results [evalscope/evaluator/evaluator.py:131-135](). |
| `self.batch_reviewer` | `BatchReviewer` | Manages Pass 2 (batch refinement) for specific benchmarks [evalscope/evaluator/evaluator.py:138-142](). |
| `self.perf_collector` | `PerfCollector` | Captures latency and token usage metrics [evalscope/evaluator/evaluator.py:145](). |

**Sources**: [evalscope/evaluator/evaluator.py:114-145](), [evalscope/run.py:141-141]()

---

## Evaluation Lifecycle

The `eval()` method orchestrates the evaluation through four distinct phases [evalscope/evaluator/evaluator.py:147-191]().

### Data Flow and Lifecycle Phases
```mermaid
sequenceDiagram
    participant E as DefaultEvaluator
    participant B as DataAdapter
    participant M as Model
    participant C as CacheManager
    participant P as ProgressTracker

    Note over E: Phase 1: Load & Flatten
    E->>B: load_dataset()
    B-->>E: dataset_dict
    E->>E: _collect_work_items(dataset_dict)
    
    Note over E: Phase 2: Unified Pool Execution
    E->>E: _run_pool(context)
    loop Parallel Work Items
        E->>M: model.predict(sample)
        M-->>E: prediction
        E->>E: _review_task_state()
        E->>C: save_prediction_cache()
        E->>C: save_review_cache()
        E->>P: update()
    end

    Note over E: Phase 3: Aggregation
    E->>E: _aggregate_scores()
    alt use_batch_scoring
        E->>BatchReviewer: review_subset()
    end
    
    Note over E: Phase 4: Reporting
    E->>E: get_report()
    E->>B: generate_report()
    E->>C: save_report()
```
**Sources**: [evalscope/evaluator/evaluator.py:147-191](), [evalscope/utils/tqdm_utils/progress_tracker.py:94-98]()

### Phase 1: Dataset Flattening
The evaluator loads all subsets and creates a list of `_WorkItem` objects [evalscope/evaluator/evaluator.py:214-279](). If `use_cache` is enabled, it checks the `CacheManager` to skip already completed samples [evalscope/evaluator/evaluator.py:240-250]().
- **_WorkItem**: Represents a unit of work. If `task_state` is `None`, it needs prediction. If `task_state` exists, it reuses the cached prediction [evalscope/evaluator/evaluator.py:37-60]().
- **Context**: A `_PoolContext` object carries state through phases, including `work_items` and `cached_scores_by_subset` [evalscope/evaluator/evaluator.py:62-87]().

**Sources**: [evalscope/evaluator/evaluator.py:36-87](), [evalscope/evaluator/evaluator.py:214-279]()

### Phase 2: Parallel Execution
The evaluator uses `run_in_threads_with_progress` to process the unified pool [evalscope/evaluator/evaluator.py:281-315]().
- **Worker**: `_process_work_item` handles both inference and scoring [evalscope/evaluator/evaluator.py:317-360]().
- **Concurrency**: Controlled by `eval_batch_size` [evalscope/config.py:168-175](). For service-based models, this defaults to 8 [docs/zh/get_started/parameters.md:154-157]().
- **Atomic Persistence**: Results are written to JSONL caches immediately upon completion of each item [evalscope/evaluator/evaluator.py:355-358]().

**Sources**: [evalscope/evaluator/evaluator.py:281-360](), [evalscope/config.py:168-175](), [docs/zh/get_started/parameters.md:154-157]()

### Phase 3: Aggregation & Batch Review
For benchmarks where `use_batch_scoring=True`, a second pass is performed via `BatchReviewer` [evalscope/evaluator/evaluator.py:382-385]().
- **Pass 1**: Parallel per-sample preliminary scoring [evalscope/evaluator/evaluator.py:348-353]().
- **Pass 2**: Batch refinement via `benchmark.batch_calculate_metrics` in windows of `eval_batch_size` [evalscope/config.py:172-172]().

**Sources**: [evalscope/evaluator/evaluator.py:348-385](), [evalscope/config.py:168-175]()

---

## Configuration Parameters

The behavior of `DefaultEvaluator` is governed by `TaskConfig` [evalscope/config.py:114-114]().

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eval_batch_size` | `int` | `1` | Concurrency for inference, review, and batch windows [evalscope/config.py:168](). |
| `use_cache` | `str` | `None` | Path to previous output directory to resume from [evalscope/config.py:177](). |
| `rerun_review` | `bool` | `False` | Force re-running the review step while reusing predictions [evalscope/config.py:181](). |
| `ignore_errors` | `bool` | `False` | Continue evaluation even if samples fail [evalscope/arguments.py:93](). |
| `enable_progress_tracker` | `bool` | `False` | Writes `progress.json` for real-time tracking [evalscope/arguments.py:90](). |
| `collect_perf` | `bool` | `True` | Collect TTFT, latency, and token usage metrics [evalscope/arguments.py:106](). |

**Sources**: [evalscope/config.py:114-183](), [docs/en/get_started/parameters.md:145-165](), [evalscope/arguments.py:90-106]()

---

## Hook System and Registry

`DefaultEvaluator` is registered under the key `'default'` in the `EVALUATOR_REGISTRY` [evalscope/evaluator/evaluator.py:88-89](). This allows the system to fall back to this orchestrator if no specialized evaluator is registered for a specific benchmark.

### Evaluator Creation Logic
The `create_evaluator` function determines which class to instantiate:
1.  Check if an evaluator is registered specifically for the `benchmark.name`.
2.  If not found, it falls back to the `'default'` registered class.

**Sources**: [evalscope/evaluator/evaluator.py:88-89](), [evalscope/run.py:147-152]()

---

## Error Handling & Reliability

The evaluator implements a robust strategy during parallel execution:
- **Traceback Logging**: Captures full stack traces for failed samples to aid debugging [evalscope/evaluator/evaluator.py:328-331]().
- **Graceful Continuation**: If `ignore_errors` is enabled, the evaluator logs the failure and continues with the remaining items in the pool [evalscope/arguments.py:93]().
- **Heartbeat**: Progress is reported at intervals defined by `EVALSCOPE_HEARTBEAT_INTERVAL` (default 60s) [evalscope/constants.py:21-21]().
- **Atomic Writes**: Uses `os.replace` for progress files and immediate JSONL flushing to ensure data integrity on disk [evalscope/utils/tqdm_utils/progress_tracker.py:109-136]().

**Sources**: [evalscope/evaluator/evaluator.py:328-331](), [evalscope/constants.py:21-21](), [evalscope/utils/tqdm_utils/progress_tracker.py:109-136](), [evalscope/arguments.py:93]()

---

# Page: DataAdapter System

# DataAdapter System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/trivia_qa.md](docs/en/benchmarks/trivia_qa.md)
- [docs/zh/benchmarks/trivia_qa.md](docs/zh/benchmarks/trivia_qa.md)
- [evalscope/api/benchmark/adapters/default_data_adapter.py](evalscope/api/benchmark/adapters/default_data_adapter.py)
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/benchmark.py](evalscope/api/benchmark/benchmark.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)

</details>



The DataAdapter system defines the interface between benchmark datasets and the evaluation pipeline in EvalScope. Each benchmark implements a `DataAdapter` subclass that handles dataset loading, sample preprocessing, prompt formatting, model inference orchestration, metric calculation, and report generation.

## Purpose and Scope

This document covers:
- Abstract `DataAdapter` base class and its contract [evalscope/api/benchmark/benchmark.py:24-108]().
- `DefaultDataAdapter` implementation providing the standard evaluation pipeline [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]().
- The `@register_benchmark` decorator and `BenchmarkMeta` configuration system [evalscope/api/benchmark/meta.py:14-195]().
- Data loading pipeline: `RemoteDataLoader` and `LocalDataLoader` [evalscope/api/dataset/loader.py:32-267]().
- Sample processing: converting raw records to `Sample` objects with `record_to_sample()`.
- Prompt formatting: applying templates, few-shot examples, and system prompts [evalscope/api/benchmark/adapters/default_data_adapter.py:126-215]().
- Metric calculation: `calculate_metrics()`, `batch_calculate_metrics()`, and `aggregate_scores()`.
- Multimodal support: `VisionLanguageAdapter` for VLM benchmarks [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-114]().

## Architecture Overview

The following diagram bridges the conceptual evaluation flow to the specific class hierarchy used in the codebase.

```mermaid
classDiagram
    class DataAdapter {
        <<abstract>>
        +_benchmark_meta: BenchmarkMeta
        +_task_config: TaskConfig
        +test_dataset: DatasetDict
        +fewshot_dataset: DatasetDict
        +load_dataset() DatasetDict*
        +run_inference(model, sample, output_dir) TaskState*
        +calculate_metrics(task_state) SampleScore*
        +aggregate_scores(sample_scores) List~AggScore~*
        +generate_report(scores, model_name, output_dir) Report*
    }

    class DefaultDataAdapter {
        +load_dataset() DatasetDict
        +load() Tuple
        +load_from_remote() Tuple
        +load_from_disk() Tuple
        +record_to_sample(record) Sample*
        +sample_to_fewshot(sample) str*
        +process_sample_input(sample, subset) str
        +run_inference(model, sample, output_dir) TaskState
        +match_score(original, filtered, reference, task_state) Score
    }

    class VisionLanguageAdapter {
        +_max_image_bytes: int
        +_image_bytes_to_base64(image_bytes) str
        +_parse_text_with_media(text, image_map, video_map) List~Content~
    }

    class MultiChoiceAdapter {
        +multiple_correct: bool
        +format_prompt_template(sample) str
        +extract_answer(prediction, task_state) str
    }

    class MMMUPROAdapter {
        +record_to_sample(record) Sample
    }

    class MMBenchAdapter {
        +record_to_sample(record) Sample
    }

    DataAdapter <|-- DefaultDataAdapter
    DefaultDataAdapter <|-- VisionLanguageAdapter
    DefaultDataAdapter <|-- MultiChoiceAdapter
    VisionLanguageAdapter <|-- MMMUPROAdapter
    MultiChoiceAdapter <|-- MMMUPROAdapter
    VisionLanguageAdapter <|-- MMBenchAdapter
    MultiChoiceAdapter <|-- MMBenchAdapter
```

Sources:
- [evalscope/api/benchmark/benchmark.py:24-108]()
- [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]()
- [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-15]()
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py:15-26]()
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-116]()
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:123-126]()

## Core Components

### DataAdapter Base Classes

The system provides several specialized base classes to reduce boilerplate:

1.  **DefaultDataAdapter**: The standard implementation for text-based benchmarks. It manages the lifecycle from loading to reporting [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]().
2.  **VisionLanguageAdapter**: Extends `DefaultDataAdapter` with media handling utilities, such as image compression and placeholder parsing (`<image x>` or `<video x>`) [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-114]().
3.  **MultiChoiceAdapter**: A base for multiple-choice benchmarks, providing standardized choice formatting and answer extraction logic using `parse_answers` or `parse_answers_zh` [evalscope/api/benchmark/adapters/multi_choice_adapter.py:15-89]().

### Core Data Entities

| Class | File | Purpose |
| :--- | :--- | :--- |
| `Sample` | [evalscope/api/dataset/dataset.py]() | Contains input, target, choices, and metadata for one evaluation unit [evalscope/api/dataset/dataset.py:13](). |
| `TaskState` | [evalscope/api/evaluator/state.py]() | Tracks the state of a single inference, including raw model output and execution status [evalscope/api/evaluator/state.py:13](). |
| `BenchmarkMeta` | [evalscope/api/benchmark/meta.py]() | Configuration object defining dataset IDs, metrics, splits, and prompt templates [evalscope/api/benchmark/meta.py:14-124](). |
| `CacheManager` | [evalscope/api/evaluator/cache.py]() | Manages persistence of `ModelResult` and `ReviewResult` to avoid redundant computations [evalscope/api/evaluator/cache.py:18-40](). |

### Benchmark Registration

Benchmarks are registered using the `@register_benchmark` decorator, which associates a `BenchmarkMeta` configuration with a specific `DataAdapter` class.

```python
@register_benchmark(
    BenchmarkMeta(
        name='mm_star',
        dataset_id='evalscope/MMStar',
        subset_list=SUBSET_LIST,
        metric_list=['acc'],
        eval_split='val',
        prompt_template=MULT_CHOICE_PROMPT,
    )
)
class MMStarAdapter(VisionLanguageAdapter, MultiChoiceAdapter):
    ...
```

Sources:
- [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-70]()
- [evalscope/api/benchmark/meta.py:14-124]()

## DataAdapter Evaluation Pipeline

The `DefaultDataAdapter` implements a structured pipeline for evaluation:

```mermaid
sequenceDiagram
    participant DL as DataLoader
    participant DA as DefaultDataAdapter
    participant CM as CacheManager
    participant M as Model

    DA->>DL: load_dataset()
    DL-->>DA: DatasetDict (Samples)
    DA->>DA: _post_process_samples()
    
    loop For each Subset
        DA->>CM: filter_prediction_cache(subset, dataset)
        CM-->>DA: (CachedStates, RemainingDataset)
        
        loop For each Sample in RemainingDataset
            DA->>DA: run_inference(model, sample)
            DA->>M: model.predict(ChatMessage)
            M-->>DA: ModelOutput
            DA->>CM: save_prediction_cache(subset, task_state)
        end
        
        DA->>DA: calculate_metrics(task_states)
        DA->>CM: save_review_cache(subset, sample_score)
    end
    
    DA->>DA: aggregate_scores(sample_scores)
    DA->>DA: generate_report()
```

### Phase 1: Dataset Loading
The adapter uses `RemoteDataLoader` for ModelScope/HuggingFace datasets or `LocalDataLoader` for local disk paths [evalscope/api/benchmark/adapters/default_data_adapter.py:84-121](). It calls `record_to_sample()` to transform raw data into the internal `Sample` format [evalscope/api/benchmark/adapters/default_data_adapter.py:236-248]().

### Phase 2: Sample Preprocessing
`_post_process_samples()` iterates through the dataset to apply prompt templates and inject few-shot examples if `few_shot_num > 0` [evalscope/api/benchmark/adapters/default_data_adapter.py:126-135](). Input is normalized into a list of `ChatMessage` objects [evalscope/api/benchmark/adapters/default_data_adapter.py:136-156]().

### Phase 3: Model Inference
`run_inference()` orchestrates the model call. It handles the transition from `Sample` to `ChatMessage` and captures the `ModelOutput` into a `TaskState` [evalscope/api/benchmark/adapters/default_data_adapter.py:375-456](). Results are cached via `CacheManager` [evalscope/api/evaluator/cache.py:127-144]().

### Phase 4: Metric Calculation
`calculate_metrics()` is the core evaluation logic. It extracts the answer from the model's response and compares it against the target using registered metrics [evalscope/api/benchmark/adapters/default_data_adapter.py:510-556](). For multi-choice tasks, `MultiChoiceAdapter.extract_answer` uses regex-based parsers to find the predicted letter [evalscope/api/benchmark/adapters/multi_choice_adapter.py:77-89]().

Sources:
- [evalscope/api/benchmark/adapters/default_data_adapter.py:51-124]()
- [evalscope/api/benchmark/adapters/default_data_adapter.py:375-456]()
- [evalscope/api/evaluator/cache.py:66-109]()
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py:77-89]()

## Key Implementation Details

### Media Handling in VLMs
The `VisionLanguageAdapter` provides `_image_bytes_to_base64`, which optionally compresses images based on `max_image_bytes` before encoding [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-44](). It also includes `_parse_text_with_media` to interleave text segments with `ContentImage` or `ContentVideo` objects based on tags like `<image x>` [evalscope/api/benchmark/adapters/vision_language_adapter.py:58-96]().

### Multi-Choice and Academic Benchmarks
Adapters like `MMMUPROAdapter` and `MMBenchAdapter` combine `VisionLanguageAdapter` and `MultiChoiceAdapter` to handle complex multimodal academic questions [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107]() [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:123](). They implement `record_to_sample` to map dataset-specific fields (like `options`, `hint`, `image`) to the unified `Sample` structure [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:128-151]().

### Output Structure
The `OutputsStructure` class manages the directory hierarchy for `predictions`, `reviews`, `reports`, and `logs` [evalscope/utils/io_utils.py:57-137](). This ensures that artifacts are organized by model and benchmark name.

Sources:
- [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-96]()
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:117-158]()
- [evalscope/utils/io_utils.py:57-137]()

## Creating a Custom Adapter

To create a custom benchmark adapter:
1.  **Subclass** `DefaultDataAdapter` (or `VisionLanguageAdapter` for multimodal).
2.  **Implement** `record_to_sample(record)` to define how your data is parsed into a `Sample` [evalscope/benchmarks/mm_star/mm_star_adapter.py:77-98]().
3.  **Override** `extract_answer(...)` if the default regex extraction is insufficient for your format.
4.  **Register** the benchmark using `@register_benchmark` with a `BenchmarkMeta` instance [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-69]().

Sources:
- [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-98]()
- [evalscope/api/benchmark/meta.py:14-124]()

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/dataset/dataset.py](evalscope/api/dataset/dataset.py)
- [evalscope/api/dataset/loader.py](evalscope/api/dataset/loader.py)
- [evalscope/benchmarks/poly_math/__init__.py](evalscope/benchmarks/poly_math/__init__.py)
- [evalscope/benchmarks/poly_math/utils/instruction.py](evalscope/benchmarks/poly_math/utils/instruction.py)
- [evalscope/benchmarks/refcoco/__init__.py](evalscope/benchmarks/refcoco/__init__.py)
- [evalscope/benchmarks/refcoco/evaluation_lib.py](evalscope/benchmarks/refcoco/evaluation_lib.py)
- [evalscope/benchmarks/refcoco/utils.py](evalscope/benchmarks/refcoco/utils.py)
- [evalscope/benchmarks/tool_bench/tool_bench_adapter.py](evalscope/benchmarks/tool_bench/tool_bench_adapter.py)
- [examples/collection/reasoning_collection.py](examples/collection/reasoning_collection.py)
- [tests/api/__init__.py](tests/api/__init__.py)

</details>



This document describes the data loading pipeline in EvalScope, which handles loading benchmark datasets from various sources (remote hubs, local files, or in-memory data) and transforming them into `Sample` objects for evaluation.

---

## Overview

The data loading pipeline is responsible for:
- Loading datasets from ModelScope, HuggingFace, or local file systems [evalscope/api/dataset/loader.py:32-35]().
- Converting raw data records into structured `Sample` objects [evalscope/api/dataset/loader.py:158-162]().
- Applying preprocessing operations such as shuffling, limiting, filtering, and repeating [evalscope/api/dataset/loader.py:138-172]().
- Managing local caching of downloaded datasets [evalscope/api/dataset/loader.py:95-123]().
- Supporting various file formats (JSONL, CSV, TSV) for local datasets [evalscope/api/dataset/loader.py:187-191]().

The pipeline follows a three-tier architecture with specialized loaders for different data sources.

**Sources:** [evalscope/api/dataset/loader.py:32-200](), [evalscope/api/dataset/dataset.py:13-55]()

---

## DataLoader Architecture

The data loading system is built around an abstract `DataLoader` base class with three concrete implementations.

### Class Hierarchy

```mermaid
classDiagram
    class DataLoader {
        <<abstract>>
        +data_id_or_path: str
        +split: str
        +sample_fields: FieldSpec|Callable
        +filter_func: Callable
        +subset: str
        +limit: int|float
        +shuffle: bool
        +seed: int
        +repeats: int
        +load()* Dataset
    }
    
    class RemoteDataLoader {
        +data_source: str
        +trust_remote: bool
        +force_redownload: bool
        +dataset_dir: str
        +load() Dataset
    }
    
    class LocalDataLoader {
        +load() Dataset
    }
    
    class DictDataLoader {
        +dict_list: list
        +load() Dataset
    }
    
    DataLoader <|-- RemoteDataLoader
    DataLoader <|-- LocalDataLoader
    DataLoader <|-- DictDataLoader
```

**Sources:** [evalscope/api/dataset/loader.py:32-309]()

### DataLoader Base Class

The abstract `DataLoader` class [evalscope/api/dataset/loader.py:32-81]() defines the common interface and shared parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_id_or_path` | str | Dataset ID (for remote) or file path (for local) |
| `split` | str | Dataset split (e.g., 'train', 'test', 'validation') |
| `sample_fields` | FieldSpec\|Callable | Field mapping or conversion function |
| `filter_func` | Callable | Optional filter function for samples |
| `subset` | str | Dataset subset name (default: 'default') |
| `limit` | int\|float | Limit number of samples (int) or fraction (float) |
| `shuffle` | bool | Whether to shuffle the dataset |
| `shuffle_choices` | bool\|int | Whether to shuffle choices in MCQ samples |
| `seed` | int | Random seed for reproducibility |
| `auto_id` | bool | Auto-assign sample IDs |
| `repeats` | int | Number of times to repeat each sample |

All loader implementations must implement the abstract `load()` method that returns a `Dataset` object [evalscope/api/dataset/loader.py:75-79]().

**Sources:** [evalscope/api/dataset/loader.py:37-73]()

---

## Loading Strategies

### Remote Dataset Loading

The `RemoteDataLoader` [evalscope/api/dataset/loader.py:83-175]() handles datasets from ModelScope and HuggingFace hubs via the `DatasetHub` utility [evalscope/api/dataset/loader.py:113-119]().

#### Loading Flow

```mermaid
flowchart TB
    Start["RemoteDataLoader.load()"]
    Hash["Generate dataset hash<br/>gen_hash()"]
    CheckCache{"Local cache<br/>exists?"}
    CheckForce{"force_redownload<br/>enabled?"}
    RemoveCache["Remove cached dataset<br/>shutil.rmtree()"]
    LoadCache["Load from disk<br/>datasets.load_from_disk()"]
    LoadRemote["Load from DatasetHub"]
    
    CheckHub{"data_source"}
    LoadMS["ModelScope Hub"]
    LoadHF["HuggingFace Hub"]
    
    SaveDisk["Save to disk<br/>dataset.save_to_disk()"]
    ProcessImages["Disable auto-decoding<br/>for Audio/Image"]
    Shuffle{"shuffle?"}
    ShuffleOp["dataset.shuffle(seed)"]
    Limit{"limit?"}
    LimitOp["dataset.select(range(limit))"]
    ToList["Convert to list<br/>list(dataset)"]
    Repeat{"repeats > 1?"}
    RepeatOp["Repeat samples<br/>copy.deepcopy()"]
    Convert["Convert to MemoryDataset<br/>data_to_samples()"]
    Filter{"filter_func?"}
    FilterOp["Apply filter<br/>dataset.filter()"]
    AutoId{"auto_id?"}
    ReindexOp["Reindex samples<br/>reindex(group_size)"]
    ShuffleChoices{"shuffle_choices?"}
    ShuffleChoicesOp["shuffle_choices_if_requested()"]
    Return["Return Dataset"]
    
    Start --> Hash
    Hash --> CheckCache
    CheckCache -->|Yes| CheckForce
    CheckForce -->|Yes| RemoveCache
    RemoveCache --> LoadRemote
    CheckForce -->|No| LoadCache
    CheckCache -->|No| LoadRemote
    
    LoadRemote --> CheckHub
    CheckHub -->|HubType.MODELSCOPE| LoadMS
    CheckHub -->|HubType.HF| LoadHF
    LoadMS --> SaveDisk
    LoadHF --> SaveDisk
    
    LoadCache --> ProcessImages
    SaveDisk --> ProcessImages
    ProcessImages --> Shuffle
    Shuffle -->|Yes| ShuffleOp
    Shuffle -->|No| Limit
    ShuffleOp --> Limit
    Limit -->|Yes| LimitOp
    Limit -->|No| ToList
    LimitOp --> ToList
    ToList --> Repeat
    Repeat -->|Yes| RepeatOp
    Repeat -->|No| Convert
    RepeatOp --> Convert
    Convert --> Filter
    Filter -->|Yes| FilterOp
    Filter -->|No| AutoId
    FilterOp --> AutoId
    AutoId -->|Yes| ReindexOp
    AutoId -->|No| ShuffleChoices
    ReindexOp --> ShuffleChoices
    ShuffleChoices -->|Yes| ShuffleChoicesOp
    ShuffleChoices -->|No| Return
    ShuffleChoicesOp --> Return
```

**Sources:** [evalscope/api/dataset/loader.py:83-175]()

#### Multimodal Handling
`RemoteDataLoader` explicitly disables auto-decoding for `Image` and `Audio` features to keep raw bytes format (compatible with `datasets >= 3.0`) [evalscope/api/dataset/loader.py:125-135]().

#### Dataset Caching
Remote datasets are cached locally. The cache path is derived from a hash of the dataset ID, split, subset, and version [evalscope/api/dataset/loader.py:95-101]().
- **Default Directory**: `~/.cache/evalscope/datasets` [evalscope/api/dataset/loader.py:100]().
- **Force Redownload**: If `force_redownload=True`, the local directory is purged before fetching [evalscope/api/dataset/loader.py:102-105]().

**Sources:** [evalscope/api/dataset/loader.py:88-123]()

---

### Local File Loading

The `LocalDataLoader` [evalscope/api/dataset/loader.py:177-267]() reads datasets from local files.

#### File Discovery Strategy
The loader searches for files in the following order:
1. If the path is a file and ends with a supported extension, it uses it directly [evalscope/api/dataset/loader.py:196-197]().
2. If the path is a directory, it searches for `{subset}_{split}.{ext}` or `{subset}.{ext}` [evalscope/api/dataset/loader.py:207-210]().
3. Fallback: Uses the first file found in the directory matching the supported extensions [evalscope/api/dataset/loader.py:223-231]().

#### Supported File Formats
| Format | Extension | Loader Function |
|--------|-----------|-----------------|
| JSONL | `.jsonl` | `jsonl_to_list()` |
| CSV | `.csv` | `csv_to_list()` |
| TSV | `.tsv` | `tsv_to_list()` |

**Sources:** [evalscope/api/dataset/loader.py:187-191](), [evalscope/utils/io_utils.py:12]()

---

### In-Memory Loading

The `DictDataLoader` [evalscope/api/dataset/loader.py:269-309]() creates datasets directly from Python lists of dictionaries. This is commonly used for unit tests or dynamic evaluation tasks.

```python
loader = DictDataLoader(
    dict_list=[{'input': '2+2', 'target': '4'}],
    shuffle=True,
    seed=42
)
dataset = loader.load()
```

**Sources:** [evalscope/api/dataset/loader.py:269-309]()

---

## Sample Preprocessing

All loaders apply a standard sequence of preprocessing steps to the loaded data.

### The Sample Object
The output of the loading pipeline is a `MemoryDataset` containing `Sample` objects [evalscope/api/dataset/dataset.py:13-55]().
- `input`: The prompt (string or list of `ChatMessage`) [evalscope/api/dataset/dataset.py:16]().
- `target`: The ground truth [evalscope/api/dataset/dataset.py:22]().
- `choices`: Optional list for multiple-choice tasks [evalscope/api/dataset/dataset.py:19]().
- `metadata`: Dictionary for benchmark-specific fields [evalscope/api/dataset/dataset.py:37]().

### Preprocessing Operations
1. **Shuffling**: Uses `random.Random(seed).shuffle()` for reproducibility across Python versions [evalscope/api/dataset/loader.py:20-30]().
2. **Limiting**: Supports absolute integer counts or float fractions of the total dataset [evalscope/api/dataset/loader.py:142-148]().
3. **Repeating**: Duplicates samples `k` times using `copy.deepcopy()` [evalscope/api/dataset/loader.py:154-155]().
4. **Filtering**: Applies a user-provided `filter_func` to the `MemoryDataset` [evalscope/api/dataset/loader.py:165-166]().
5. **Reindexing**: Assigns unique IDs and `group_ids` (based on repeats) to samples [evalscope/api/dataset/loader.py:169-170]().
6. **Choice Shuffling**: Randomizes the order of options in MCQ samples if `shuffle_choices` is set [evalscope/api/dataset/loader.py:172]().

**Sources:** [evalscope/api/dataset/loader.py:138-174](), [evalscope/api/dataset/dataset.py:163-228]()

---

## Code Entity Association

The following diagram maps the high-level data flow concepts to specific code entities within the EvalScope repository.

```mermaid
flowchart LR
    subgraph Hubs ["Data Sources"]
        MS["ModelScope Hub"]
        HF["HuggingFace Hub"]
        Disk["Local File (.jsonl, .csv)"]
    end

    subgraph Core ["evalscope.api.dataset"]
        Loader["DataLoader<br/>(loader.py)"]
        Hub["DatasetHub<br/>(hub.py)"]
        DS["MemoryDataset<br/>(dataset.py)"]
        Smpl["Sample<br/>(dataset.py)"]
    end

    subgraph Utils ["evalscope.utils"]
        IO["io_utils.py<br/>(jsonl_to_list)"]
        Proc["utils.py<br/>(data_to_samples)"]
    end

    MS --> Hub
    HF --> Hub
    Disk --> IO
    Hub --> Loader
    IO --> Loader
    Loader --> Proc
    Proc --> Smpl
    Smpl --> DS
```

**Sources:** [evalscope/api/dataset/loader.py:1-310](), [evalscope/api/dataset/dataset.py:1-228](), [evalscope/utils/io_utils.py:12]()

---

# Page: Model Integration

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [evalscope/agent/external/bridge/server.py](evalscope/agent/external/bridge/server.py)
- [evalscope/agent/external/bridge/sse_anthropic.py](evalscope/agent/external/bridge/sse_anthropic.py)
- [evalscope/agent/external/bridge/translate_anthropic.py](evalscope/agent/external/bridge/translate_anthropic.py)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/__init__.py](evalscope/api/model/__init__.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/lazy_model.py](evalscope/api/model/lazy_model.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/multi_if/multi_if_adapter.py](evalscope/benchmarks/multi_if/multi_if_adapter.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/models/anthropic_compatible.py](evalscope/models/anthropic_compatible.py)
- [evalscope/models/litellm_compatible.py](evalscope/models/litellm_compatible.py)
- [evalscope/models/model_apis.py](evalscope/models/model_apis.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/anthropic.py](evalscope/models/utils/anthropic.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/import_utils.py](evalscope/utils/import_utils.py)
- [requirements/framework.txt](requirements/framework.txt)
- [tests/agent/external/test_anthropic_bridge_prompt_cache.py](tests/agent/external/test_anthropic_bridge_prompt_cache.py)
- [tests/models/test_anthropic_prompt_cache.py](tests/models/test_anthropic_prompt_cache.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



This document describes how models are loaded, configured, and invoked within EvalScope's evaluation pipeline. It covers the specification of model sources (local checkpoints vs. API services), configuration parameters for loading and inference, and the integration points with the evaluation system.

For information about using models in the evaluation pipeline, see [DefaultEvaluator](#4.2). For backend-specific model handling, see [Evaluation Backends](#5).

## Overview

EvalScope supports three primary model integration approaches:

1. **Local Checkpoint Models**: Models loaded directly from ModelScope/HuggingFace or local directories using the `transformers` library.
2. **API Service Models**: Models accessed via OpenAI-compatible API endpoints (e.g., vLLM, DashScope, OpenAI), Anthropic, or LiteLLM.
3. **Mock Models**: Simulated models for testing and validation purposes.

The model integration system is configured through `TaskConfig` and provides a unified interface regardless of the underlying model source.

**Sources:** [evalscope/models/model_apis.py:1-102](), [evalscope/api/model/generate_config.py:39-168]()

## Model Integration Architecture

The following diagram bridges the high-level configuration space to the internal code entities responsible for model handling.

### Model Integration System Bridge
```mermaid
graph TB
    subgraph "Configuration Space"
        CLI["CLI: --model, --api-url, --eval-type"]
        TaskCfg["TaskConfig Class<br/>evalscope/config.py"]
    end
    
    subgraph "Registry & Dispatch"
        ModelRegistry["BENCHMARK_REGISTRY<br/>evalscope/api/registry.py"]
        ModelAPIRegistry["@register_model_api<br/>evalscope/models/model_apis.py"]
    end
    
    subgraph "Model Implementations (Code Entities)"
        LocalMS["ModelScopeAPI<br/>evalscope/models/modelscope.py"]
        OpenAIComp["OpenAICompatibleAPI<br/>evalscope/models/openai_compatible.py"]
        AnthropicComp["AnthropicCompatibleAPI<br/>evalscope/models/anthropic_compatible.py"]
        LiteLLMComp["LiteLLMAPI<br/>evalscope/models/litellm_compatible.py"]
        MockLLM["MockLLM<br/>evalscope/models/mockllm.py"]
    end
    
    subgraph "Execution Interface"
        GenerateMethod["ModelAPI.generate()<br/>evalscope/api/model/model_api.py"]
        GenConfig["GenerateConfig Dataclass<br/>evalscope/api/model/generate_config.py"]
    end

    CLI --> TaskCfg
    TaskCfg --> ModelAPIRegistry
    
    ModelAPIRegistry -->|llm_ckpt| LocalMS
    ModelAPIRegistry -->|openai_api| OpenAIComp
    ModelAPIRegistry -->|anthropic_api| AnthropicComp
    ModelAPIRegistry -->|litellm| LiteLLMComp
    ModelAPIRegistry -->|mock_llm| MockLLM
    
    LocalMS --> GenerateMethod
    OpenAIComp --> GenerateMethod
    
    GenConfig --> GenerateMethod
```
**Sources:** [evalscope/models/model_apis.py:7-102](), [evalscope/api/model/generate_config.py:39-168](), [evalscope/models/openai_compatible.py:32-120]()

## API Model Integration

API models are accessed via standardized interfaces. While OpenAI-compatibility is the primary path, EvalScope provides specialized wrappers for other providers.

### Supported API Types
Registered via `register_model_api` in `evalscope/models/model_apis.py`:

| API Name | Implementation Class | Description |
| :--- | :--- | :--- |
| `openai_api` | `OpenAICompatibleAPI` | Default for vLLM, DashScope, and OpenAI. |
| `anthropic_api` | `AnthropicCompatibleAPI` | Native Anthropic SDK integration. |
| `litellm` | `LiteLLMAPI` | Wrapper for LiteLLM to support 100+ providers. |
| `llm_ckpt` | `ModelScopeAPI` | For local ModelScope/HF checkpoints. |
| `text2image` | `Text2ImageAPI` | For AIGC image generation models. |
| `image_editing` | `ImageEditAPI` | For AIGC image editing models. |

**Sources:** [evalscope/models/model_apis.py:14-102]()

### OpenAI-Compatible Flow
The `OpenAICompatibleAPI` class handles both synchronous and asynchronous requests. It utilizes `AsyncioLoopRunner` to manage per-thread event loops for the `AsyncOpenAI` client.

```mermaid
sequenceDiagram
    participant Adapter as DataAdapter
    participant API as OpenAICompatibleAPI
    participant Client as OpenAI Client
    participant Util as utils/openai.py

    Adapter->>API: generate(input, tools, config)
    API->>Util: openai_chat_messages(input)
    API->>Util: openai_completion_params(config)
    API->>Client: chat.completions.create(**request)
    Client-->>API: ChatCompletion / Stream
    API->>Util: model_output_from_openai(completion)
    API-->>Adapter: ModelOutput (with PerformanceMetrics)
```
**Sources:** [evalscope/models/openai_compatible.py:114-182](), [evalscope/models/utils/openai.py:20-27]()

## Generation Configuration

The `GenerateConfig` class is the central entity for controlling model behavior. It supports parameters for text, image, and reasoning models.

### Key Configuration Fields
- **Core**: `max_tokens`, `temperature`, `top_p`, `top_k`, `stop_seqs`. [evalscope/api/model/generate_config.py:64-95]()
- **API Control**: `retries` (default 5), `retry_interval` (default 10), `timeout`. [evalscope/api/model/generate_config.py:43-51]()
- **Advanced Features**: 
    - `response_schema`: For Structured Outputs via `ResponseSchema`. [evalscope/api/model/generate_config.py:10-25](), [evalscope/api/model/generate_config.py:141-143]()
    - `reasoning_effort`: Specific to OpenAI o1 models. [evalscope/api/model/generate_config.py:109-111]()
    - `reasoning_tokens`: Specific to Anthropic Claude models. [evalscope/api/model/generate_config.py:112-114]()
    - `reasoning_history`: Controls how `reasoning_content` is handled in multi-turn (none, think_tag, reasoning_field). [evalscope/api/model/generate_config.py:128-140]()
- **AIGC**: `height`, `width`, `num_inference_steps`, `guidance_scale`. [evalscope/api/model/generate_config.py:151-158]()

**Sources:** [evalscope/api/model/generate_config.py:39-168]()

## Data Transformation for Models

EvalScope maintains a decoupled message format (`ChatMessage`) which is translated into provider-specific formats (OpenAI, Anthropic) before invocation.

### OpenAI Transformation
Located in `evalscope/models/utils/openai.py`:
- `openai_chat_message()`: Converts `ChatMessage` (system, user, assistant, tool) to OpenAI `ChatCompletionMessageParam`. [evalscope/models/utils/openai.py:149-189]()
- `openai_chat_completion_part()`: Handles multimodal content (image, audio, video) including base64 encoding for local files and DashScope-specific URI requirements. [evalscope/models/utils/openai.py:108-147]()
- `openai_completion_params()`: Maps `GenerateConfig` to the dictionary expected by the OpenAI SDK.

### Anthropic Transformation
Located in `evalscope/models/utils/anthropic.py`:
- `anthropic_message_param()`: Converts `ChatMessage` to Anthropic `MessageParam`. [evalscope/models/utils/anthropic.py:154-186]()
- `anthropic_image_block_param()`: Specifically handles Anthropic's image source format. [evalscope/models/utils/anthropic.py:119-132]()
- `anthropic_chat_tools()`: Converts tool definitions with optional prompt caching support. [evalscope/models/utils/anthropic.py:93-104]()

**Sources:** [evalscope/models/utils/openai.py:108-189](), [evalscope/models/utils/anthropic.py:93-186]()

## Model Performance Metrics

During API invocation, EvalScope captures timing and usage data, which is attached to the `ModelOutput`.

### Metrics Collection Entity
The `PerformanceMetrics` class stores:
- `latency`: Total request time.
- `ttft`: Time to First Token (for streaming).
- `input_tokens` / `output_tokens`: Token counts from `ModelUsage`.

**Sources:** [evalscope/api/messages/perf_metrics.py:1-25](), [evalscope/models/openai_compatible.py:176-181]()

## Summary of Integration Logic

The following table summarizes how code entities interact during a model call:

| Action | Code Entity | File Reference |
| :--- | :--- | :--- |
| **Dispatch** | `register_model_api` | `evalscope/models/model_apis.py` |
| **Inference** | `OpenAICompatibleAPI.generate` | `evalscope/models/openai_compatible.py` |
| **Formatting** | `openai_chat_messages` | `evalscope/models/utils/openai.py` |
| **Retry Logic** | `retry_call` / `async_retry_call` | `evalscope/utils/function_utils.py` |
| **Output Parsing** | `model_output_from_openai` | `evalscope/models/utils/openai.py` |

**Sources:** [evalscope/models/model_apis.py:7-102](), [evalscope/models/openai_compatible.py:114-182](), [evalscope/utils/function_utils.py:16-17]()

---

# Page: Cache Management

# Cache Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



## Overview

EvalScope implements a two-level caching system that stores evaluation artifacts in separate layers. This architecture is designed to optimize for both expensive model inference (predictions) and potentially slow or resource-intensive evaluation logic (reviews/scoring).

1.  **Prediction Cache** (`predictions/`): Stores model inference results encapsulated in `TaskState` objects.
2.  **Review Cache** (`reviews/`): Stores evaluation scores and explanations encapsulated in `SampleScore` objects.

This separation enables:
*   **Resumable evaluations**: Continue from interruption without losing progress.
*   **Metric re-computation**: Change evaluation metrics or judge models without re-running model inference.
*   **Cost efficiency**: Avoid redundant API calls or GPU inference when results already exist.

The cache is organized hierarchically by `work_dir`, `model_id`, and `benchmark/subset`, with automatic deduplication based on `sample_id`.

Sources: [evalscope/api/evaluator/cache.py:18-25](), [evalscope/run.py:63-89](), [evalscope/api/evaluator/state.py:1-15]()

---

## Cache Directory Structure

The directory structure is managed by the `OutputsStructure` class, which uses lazy directory creation to ensure no empty folders are left behind when a particular output type is not used.

### Default Work Directory Layout

```text
{work_dir}/                               # Default: ./outputs/{timestamp}
├── configs/
│   └── task_config.yaml                 # TaskConfig snapshot
├── logs/
│   └── eval_log.log                     # Execution logs
├── predictions/                          # Level 1: Model outputs
│   └── {model_name}/
│       └── {benchmark_name}_{subset}.jsonl # JSONL: one TaskState per line
├── reviews/                              # Level 2: Evaluation scores
│   └── {model_name}/
│       └── {benchmark_name}_{subset}.jsonl # JSONL: one SampleScore per line
└── reports/                              # Aggregated results
    └── {model_name}/
        └── {dataset}.json               # Report JSON
```

### Cache Hierarchy Details

| Directory | Content Type | Key Field | Purpose |
| :--- | :--- | :--- | :--- |
| `predictions/` | `TaskState` objects | `sample_id` | Model inference results (expensive to regenerate) |
| `reviews/` | `SampleScore` objects | `sample_id` | Evaluation metrics (linked to predictions) |
| `reports/` | `Report` objects | - | Final aggregated scores and statistics |

Sources: [evalscope/utils/io_utils.py:57-137](), [evalscope/api/evaluator/cache.py:111-125](), [evalscope/run.py:63-89]()

---

## Cache Management Logic

The `CacheManager` class is the primary entity responsible for storage and retrieval operations. It handles persistent writers to avoid file-lock issues on Windows and provides filtering logic to skip existing samples.

### System Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Cache Manager"]
        B["Prediction Store"]
        C["Review Store"]
        D["Output Layout"]
    end

    subgraph "Code Entity Space"
        A1["evalscope.api.evaluator.cache.CacheManager"]
        B1["predictions/{model_name}/{benchmark}_{subset}.jsonl"]
        C1["reviews/{model_name}/{benchmark}_{subset}.jsonl"]
        D1["evalscope.utils.io_utils.OutputsStructure"]
    end

    A -- "implements" --> A1
    B -- "persists to" --> B1
    C -- "persists to" --> C1
    D -- "defined by" --> D1
    
    A1 -- "uses" --> D1
```

### CacheManager API

The `CacheManager` provides core methods used by the evaluation pipeline to manage state persistence. It uses `JsonlWriter` to maintain open file handles for performance.

| Method | Purpose | Return Type |
| :--- | :--- | :--- |
| `filter_prediction_cache` | Load cached predictions and filter the dataset to uncached samples. | `Tuple[List[TaskState], Dataset]` |
| `save_prediction_cache` | Append a new `TaskState` to the JSONL prediction file. | `ModelResult` |
| `filter_review_cache` | Load cached reviews and filter `TaskStates` to unreviewed items. | `Tuple[List[SampleScore], List[TaskState]]` |
| `save_review_cache` | Append a new `SampleScore` to the JSONL review file. | `ReviewResult` |
| `close` | Close all open `JsonlWriter` instances. | `None` |

Sources: [evalscope/api/evaluator/cache.py:18-60](), [evalscope/api/evaluator/cache.py:66-109](), [evalscope/api/evaluator/cache.py:146-179]()

---

## Cache Operations Workflow

### Prediction Cache Flow

During evaluation initialization, the system checks for existing predictions to skip redundant work. The `LazyModel` ensures the model is only loaded if there are remaining samples to process.

```mermaid
sequenceDiagram
    participant E as "Evaluator"
    participant CM as "CacheManager"
    participant FS as "FileSystem (.jsonl)"
    participant M as "LazyModel"

    E->>CM: "filter_prediction_cache(subset, dataset)"
    CM->>FS: "read predictions/{model}/{subset}.jsonl"
    FS-->>CM: "lines of serialized ModelResult"
    CM-->>E: "(cached_task_states, remaining_dataset)"
    
    alt "remaining_dataset is not empty"
        E->>M: "load_model()"
        loop "for sample in remaining_dataset"
            E->>M: "predict(sample)"
            M-->>E: "ModelOutput"
            E->>CM: "save_prediction_cache(subset, TaskState)"
            CM->>FS: "append to predictions/...jsonl"
        end
    end
```

Sources: [evalscope/api/evaluator/cache.py:66-109](), [evalscope/run.py:141-179]()

### Review Cache and `rerun_review`

The review phase handles metric calculation. The flag `rerun_review` allows users to re-evaluate existing predictions (e.g., when changing the LLM Judge model).

```mermaid
graph TB
    Start["Evaluator.eval()"] --> FilterPred["filter_prediction_cache"]
    FilterPred --> RunInf["Run Inference for remaining"]
    RunInf --> CheckRerun["rerun_review flag?"]
    
    CheckRerun -- "True" --> CalcAll["Calculate metrics for all predictions"]
    CheckRerun -- "False" --> FilterRev["filter_review_cache"]
    
    FilterRev --> CalcRem["Calculate metrics for remaining TaskStates"]
    
    CalcAll --> SaveRev["save_review_cache"]
    CalcRem --> SaveRev
    SaveRev --> Final["Aggregate scores & generate Report"]
```

Sources: [evalscope/api/evaluator/cache.py:146-179](), [evalscope/run.py:179-181]()

---

## Cache File Formats

EvalScope uses JSONL (JSON Lines) for all intermediate cache files via the `JsonlWriter` class. This allows for efficient append-only operations and robustness against process crashes.

### Prediction Cache Schema
Stored in `predictions/`. Each line is a serialized `ModelResult`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `sample_id` | `str` | Unique identifier for the sample. |
| `prediction` | `str` | The raw output generated by the model. |
| `model_output` | `dict` | Full model response including logprobs, etc. |
| `metadata` | `dict` | Execution metadata. |

### Review Cache Schema
Stored in `reviews/`. Each line is a serialized `ReviewResult`.

| Field | Type | Description |
| :--- | :--- | :--- |
| `sample_id` | `str` | References the prediction's `sample_id`. |
| `score` | `dict` | Metric names and their calculated values. |
| `explanation` | `str` | Reasoning provided by the judge. |

Sources: [evalscope/api/evaluator/cache.py:127-145](), [evalscope/api/evaluator/cache.py:181-197](), [evalscope/utils/io_utils.py:193-212]()

---

## Cache Control Parameters

### TaskConfig Configuration

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `use_cache` | `str` | `None` | Path to a previous output directory to resume from. |
| `rerun_review` | `bool` | `False` | Force re-running the review step while reusing predictions. |
| `work_dir` | `str` | `'outputs'` | Root directory for evaluation outputs. |
| `no_timestamp` | `bool` | `False` | If `True`, do not append a timestamp to the `work_dir`. |

Sources: [evalscope/run.py:63-89](), [evalscope/config.py:9-10]()

### CLI Usage Examples

**1. Resume an interrupted task:**
```bash
evalscope eval --use-cache outputs/20241210_100000
```

**2. Re-run scoring with a different judge model:**
```bash
evalscope eval --use-cache outputs/20241210_100000 --rerun-review --judge-model model_id_here
```

Sources: [evalscope/run.py:68-70](), [evalscope/api/evaluator/cache.py:146-179]()

---

# Page: LLM Judge System

# LLM Judge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



The LLM Judge System provides automated evaluation of model outputs using Large Language Models as judges. This system enables evaluation of open-ended responses, subjective tasks, and scenarios where traditional rule-based metrics (like exact match) are insufficient. It supports both correctness evaluation (comparing outputs against reference answers) and quality assessment (scoring outputs on multiple dimensions like helpfulness, relevance, and accuracy).

The judge system integrates into the evaluation pipeline through the `DefaultEvaluator` and is configured via `TaskConfig` parameters. Certain benchmarks (e.g., Humanity's Last Exam (HLE)) require LLM judges due to the complexity of evaluating expert-level knowledge where responses may be semantically correct but syntactically different from the reference.

Sources: [evalscope/evaluator/evaluator.py:137-142](), [evalscope/config.py:195-200]()

## System Architecture

The LLM Judge System is orchestrated through the `DefaultEvaluator` class. During the evaluation lifecycle, the system processes samples through a unified work pool where inference and review (judging) are executed.

### Data Flow and Code Entity Mapping

```mermaid
graph TB
    subgraph "Execution Layer [evalscope/evaluator/evaluator.py]"
        DefaultEvaluator["DefaultEvaluator"]
        Pool["_run_pool()"]
        WorkItem["_WorkItem"]
    end
    
    subgraph "Review Logic [evalscope/api/mixin/llm_judge_mixin.py]"
        LLMJudgeMixin["LLMJudgeMixin"]
        MaybeMatch["maybe_llm_match_score()"]
        LLMMatch["llm_match_score()"]
    end

    subgraph "Metric Component [evalscope/metrics/llm_judge.py]"
        LLMJudgeClass["LLMJudge"]
        JudgeCall["LLMJudge.judge()"]
    end
    
    subgraph "Configuration [evalscope/config.py]"
        TaskConfig["TaskConfig"]
        JudgeStrategy["JudgeStrategy (Enum)"]
    end

    TaskConfig -- "defines strategy" --> LLMJudgeMixin
    DefaultEvaluator -- "manages" --> Pool
    Pool -- "processes" --> WorkItem
    WorkItem -- "triggers calculate_metrics" --> LLMJudgeMixin
    LLMJudgeMixin -- "calls" --> MaybeMatch
    MaybeMatch -- "if LLM needed" --> LLMMatch
    LLMMatch -- "invokes" --> LLMJudgeClass
    LLMJudgeClass -- "API Request" --> JudgeCall
```

**Judge System Component Interaction**

Sources: [evalscope/evaluator/evaluator.py:89-146](), [evalscope/config.py:114-200]()

## Core Components

### LLMJudge Class
The `LLMJudge` class is the primary interface for invoking judge models. It handles API communication, prompt construction, and score extraction.

- **Initialization**: Configures the model endpoint, API key, and score extraction logic via `judge_model_args` passed from `TaskConfig`.
- **Scoring**: Supports both numeric scores (e.g., 1-10) and pattern-based scores (e.g., "Correct"/"Incorrect").

### LLMJudgeMixin
This mixin is inherited by `DataAdapter` implementations to provide standardized access to judge functionality.

- **Lazy Initialization**: The `llm_judge` property initializes the judge model only when first accessed.
- **Strategy Selection**: Determines whether to use the judge based on the `judge_strategy` parameter.
- **Match Logic**: Implements `maybe_llm_match_score` which handles the logic for `LLM_RECALL` (merging rule-based and LLM scores).

### Judge Strategy Enumeration

The system supports four primary strategies defined in `JudgeStrategy`:

| Strategy | Description | Implementation Logic |
|----------|-------------|----------------------|
| `AUTO` | Automatically decides based on the benchmark's internal `_use_llm_judge` flag. | [evalscope/constants.py:111-111]() |
| `LLM` | Always uses the LLM judge, bypassing rule-based metrics. | [evalscope/constants.py:113-113]() |
| `RULE` | Forces traditional rule-based evaluation (e.g., exact match, rouge). | [evalscope/constants.py:112-112]() |
| `LLM_RECALL` | Uses rule-based first; if the score is low, falls back to the LLM judge. | [evalscope/constants.py:114-114]() |

Sources: [evalscope/constants.py:110-114](), [evalscope/config.py:195-196]()

## Implementation Logic: HLE (Humanity's Last Exam)

Benchmarks like HLE leverage the LLM Judge System by using a specific prompt to compare the model's response against a reference.

```mermaid
sequenceDiagram
    participant Adapter as DataAdapter
    participant Mixin as LLMJudgeMixin
    participant Judge as LLMJudge
    
    Adapter->>Mixin: maybe_llm_match_score(pred, ref)
    Mixin->>Adapter: llm_match_score(pred, ref)
    Note over Adapter: Build Judge Prompt with<br/>Question, Response, Ref
    Adapter->>Judge: judge(prompt)
    Judge-->>Adapter: "GRADE: C"
    Note over Adapter: Parse result to score
    Adapter-->>Mixin: Score(acc=1.0)
    Mixin-->>Adapter: Final Merged Score
```

**Judge Logic Flow**

Sources: [evalscope/evaluator/evaluator.py:137-142](), [evalscope/config.py:195-200]()

## Configuration and Parameters

The judge system is configured through `TaskConfig` (or via CLI arguments).

### TaskConfig Judge Parameters
- `judge_strategy`: The strategy to use (default: `auto`). [evalscope/config.py:195-196]()
- `judge_model_args`: A dictionary containing judge model configuration (e.g., `model`, `api_url`, `api_key`). [evalscope/config.py:198-199]()
- `eval_batch_size`: Controls the number of concurrent threads used during the LLM-judge review phase. [evalscope/config.py:168-175]()
- `judge_worker_num`: Specific worker count for the judge model, separate from inference. [evalscope/arguments.py:104-104]()

### CLI Usage Example
```bash
evalscope eval \
  --model Qwen/Qwen2.5-7B-Instruct \
  --datasets hle \
  --judge-strategy llm \
  --judge-model-args '{"model": "qwen-max", "api_url": "https://...", "api_key": "sk-..."}' \
  --judge-worker-num 4
```

Sources: [evalscope/arguments.py:102-105](), [docs/en/get_started/parameters.md:160-165]()

## Caching Behavior

The `CacheManager` interacts with the judge system to prevent redundant API calls.
1. **Prediction Cache**: Reuses existing model outputs matched by `sample_id`. [evalscope/config.py:177-180]()
2. **Review Cache**: Reuses existing judge scores. [evalscope/evaluator/evaluator.py:131-135]()
3. **Rerun Review**: If `rerun_review=True` is set in `TaskConfig`, the system re-runs the judge logic while keeping the model predictions. [evalscope/config.py:181-184]()

Sources: [evalscope/evaluator/evaluator.py:127-142](), [evalscope/config.py:177-184]()

---

# Page: Sandbox Execution

# Sandbox Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/bigcodebench.md](docs/en/benchmarks/bigcodebench.md)
- [docs/en/benchmarks/bigcodebench_hard.md](docs/en/benchmarks/bigcodebench_hard.md)
- [docs/en/user_guides/sandbox.md](docs/en/user_guides/sandbox.md)
- [docs/zh/benchmarks/bigcodebench.md](docs/zh/benchmarks/bigcodebench.md)
- [docs/zh/benchmarks/bigcodebench_hard.md](docs/zh/benchmarks/bigcodebench_hard.md)
- [docs/zh/user_guides/sandbox.md](docs/zh/user_guides/sandbox.md)
- [evalscope/agent/environments/enclave.py](evalscope/agent/environments/enclave.py)
- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/api/sandbox/service.py](evalscope/api/sandbox/service.py)
- [evalscope/benchmarks/_meta/bigcodebench.json](evalscope/benchmarks/_meta/bigcodebench.json)
- [evalscope/benchmarks/_meta/bigcodebench_hard.json](evalscope/benchmarks/_meta/bigcodebench_hard.json)
- [evalscope/benchmarks/bigcodebench/bigcodebench_adapter.py](evalscope/benchmarks/bigcodebench/bigcodebench_adapter.py)
- [evalscope/benchmarks/gaia/gaia_adapter.py](evalscope/benchmarks/gaia/gaia_adapter.py)
- [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py](evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py)
- [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py](evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [requirements/sandbox.txt](requirements/sandbox.txt)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)
- [tests/agent/test_t2_environment.py](tests/agent/test_t2_environment.py)

</details>



This document describes the sandbox execution system used by EvalScope to safely evaluate code generation benchmarks and drive multi-turn agent loops. Sandboxed execution isolates generated code and agent actions in controlled environments to prevent potentially harmful operations from affecting the host system.

**Scope**: This page covers the sandbox backend architecture, implementations (Docker-based and Volcengine), configuration, and integration with both standard benchmarks and the Agentic evaluation framework.

## Architecture Overview

The sandbox system is built on an abstract backend pattern that allows different sandbox implementations to be plugged in. The core architecture consists of:

- **`SandboxBackend`**: Abstract base class defining the sandbox interface [evalscope/api/mixin/sandbox_mixin.py:38-64]().
- **`EnclaveSandboxBackend`**: `ms_enclave`-backed backend delegating to `SandboxService` for pooled execution [evalscope/api/mixin/sandbox_mixin.py:66-68]().
- **`SandboxService`**: Process-level facade for `ms_enclave` sandbox managers, providing a singleton registry and caching [evalscope/api/sandbox/service.py:1-12]().
- **`EnclaveAgentEnvironment`**: A specialized implementation of `AgentEnvironment` that provides per-sample isolated containers for agentic benchmarks [evalscope/agent/environments/enclave.py:108-132]().

```mermaid
graph TB
    subgraph "Data_Adapter_Layer"
        Adapter["DataAdapter_with_SandboxMixin"]
        AgentAdapter["AgentLoopAdapter"]
    end
    
    subgraph "Sandbox_Abstraction"
        Mixin["CodeExecutionSandboxMixin"]
        Backend["SandboxBackend_Abstract"]
        AgentEnv["AgentEnvironment_Abstract"]
    end
    
    subgraph "Service_Layer"
        Service["SandboxService_Singleton"]
        Registry["ENVIRONMENT_REGISTRY"]
    end
    
    subgraph "Backend_Implementations"
        EnclaveBackend["EnclaveSandboxBackend"]
        EnclaveEnv["EnclaveAgentEnvironment"]
    end
    
    subgraph "Execution_Entities"
        PH["PoolHandle"]
        SH["SandboxHandle"]
        Docker["Docker_Containers"]
    end
    
    Adapter --> Mixin
    Mixin --> EnclaveBackend
    EnclaveBackend --> Service
    
    AgentAdapter --> AgentEnv
    AgentEnv -.-> Registry
    Registry --> EnclaveEnv
    EnclaveEnv --> Service
    
    Service --> PH
    Service --> SH
    PH --> Docker
    SH --> Docker
```

**Diagram: Sandbox Architecture and Code Entities**

Sources: [evalscope/api/mixin/sandbox_mixin.py:15-25](), [evalscope/api/sandbox/service.py:1-12](), [evalscope/agent/environments/enclave.py:108-132](), [evalscope/api/registry.py:38-44]()

## SandboxService and Lifecycle Management

The `SandboxService` is the process-level registry for `ms_enclave` `SandboxManager` instances. It ensures that if multiple benchmarks or agent environments use the same engine (e.g., Docker) and configuration, they share the same manager instance [evalscope/api/sandbox/service.py:8-12]().

### Handle Types
The service returns two types of handles to callers to maintain lifecycle consistency:

1.  **`PoolHandle`**: Used for pooled execution where a sandbox is borrowed from a pre-warmed pool, used for a single command, and returned [evalscope/api/sandbox/service.py:39-45]().
2.  **`SandboxHandle`**: Used for per-sample containers (typical in Agent mode). It provides a stable `sandbox_id` and persists until explicitly closed [evalscope/api/sandbox/service.py:58-63]().

### Shutdown Logic
Sandbox managers are stopped by a shared `atexit` hook in the `SandboxService`. Additionally, `run_single_task` calls `shutdown_sandbox_service_if_enabled` in a `finally` block to ensure clean teardown [evalscope/run.py:45-47](), [evalscope/run.py:51-61]().

Sources: [evalscope/api/sandbox/service.py:1-12](), [evalscope/api/sandbox/service.py:39-63](), [evalscope/run.py:45-61]()

## Code Execution Flow (Pooled)

For code benchmarks like HumanEval or BigCodeBench, EvalScope uses the `EnclaveSandboxBackend` which leverages a pool of containers for performance.

```mermaid
sequenceDiagram
    participant Adapter as "DataAdapter"
    participant Backend as "EnclaveSandboxBackend"
    participant Service as "SandboxService"
    participant Manager as "SandboxManager"
    
    Adapter->>Backend: start()
    Backend->>Service: build_and_acquire_pool_sync()
    Service->>Service: get_or_create_manager(engine, config)
    Service->>Manager: initialize_pool(pool_size)
    Service-->>Backend: PoolHandle
    
    Adapter->>Backend: execute(code, timeout, language)
    Backend->>Service: PoolHandle.execute_tool(tool_name, params)
    Service->>Manager: execute_tool_in_pool(...)
    Manager-->>Adapter: Result
```

**Diagram: Pooled Code Execution Sequence**

Sources: [evalscope/api/mixin/sandbox_mixin.py:87-105](), [evalscope/api/sandbox/service.py:133-145](), [evalscope/api/sandbox/service.py:54-55]()

## Agent Environment Execution (Per-Sample)

Agentic benchmarks (e.g., SWE-bench, GAIA) require persistent environments where state (files, git history) remains between turns. The `EnclaveAgentEnvironment` handles this lifecycle [evalscope/agent/environments/enclave.py:1-17]().

### Execution Details
- **Lazy Initialization**: The sandbox container is created on the first `exec` call via `manager.create_sandbox` [evalscope/agent/environments/enclave.py:9-10]().
- **Command Rendering**: Commands are rendered with environment variables and working directory logic before being sent to the interpreter (defaulting to `['bash', '-c']`) [evalscope/agent/environments/enclave.py:76-95]().
- **Cleanup**: The environment is closed via `close()`, which calls `manager.delete_sandbox` [evalscope/agent/environments/enclave.py:13-14]().

Sources: [evalscope/agent/environments/enclave.py:1-17](), [evalscope/agent/environments/enclave.py:108-167]()

## Unified Sandbox Configuration

EvalScope manages sandbox settings via `TaskConfig.sandbox`, which maps to a `SandboxTaskConfig` object [docs/en/user_guides/sandbox.md:18-28]().

### Configuration Parameters

| Field | Type | Description |
| :--- | :--- | :--- |
| `enabled` | `bool` | Master toggle for sandbox execution. |
| `engine` | `str` | `docker` or `volcengine`. |
| `default_config` | `dict` | Merged with benchmark metadata; sets default CPU/Memory/Image. |
| `manager_config` | `dict` | Parameters for the `ms_enclave` manager (e.g., `base_url` for remote Docker). |
| `pool_size` | `int` | Size of the warmup pool for pooled execution. |

Sources: [evalscope/config/task_config.py:32-40](), [docs/en/user_guides/sandbox.md:20-28]()

## Implementation Backends

### Docker Backend
The default engine. It supports building custom images from a `DockerImageSpec` [evalscope/api/sandbox/docker_image.py:27-30](). This is used by benchmarks like SWE-bench to build per-instance images [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:169-173]().

### Volcengine Backend
EvalScope supports the Volcengine Sandbox engine via `ms-enclave` integration [docs/en/user_guides/sandbox.md:182-191]().
- Set `engine='volcengine'` in `TaskConfig.sandbox`.
- Requires `base_url` pointing to a `SandboxFusion` server [docs/en/user_guides/sandbox.md:203]().
- Registered under aliases `enclave`, `docker`, and `volcengine` within the same implementation [evalscope/agent/environments/enclave.py:107]().

Sources: [evalscope/api/sandbox/docker_image.py:27-30](), [evalscope/agent/environments/enclave.py:107-132](), [docs/en/user_guides/sandbox.md:182-212]()

## Best Practices

1.  **Resource Management**: For pooled execution, set `pool_size` to no more than half of the available CPU cores to prevent resource contention [docs/en/user_guides/sandbox.md:12]().
2.  **Remote Execution**: Use `ms-enclave server` on a remote machine with Docker and point the local `manager_config.base_url` to it for execution on non-Docker hosts [docs/en/user_guides/sandbox.md:125-130]().
3.  **Interpreter Selection**: Use `['bash', '-lc']` for `EnclaveAgentEnvironment.interpreter` if the sandbox image requires login-shell initialization (e.g., SWE-bench) [evalscope/agent/environments/enclave.py:127-132]().

Sources: [docs/en/user_guides/sandbox.md:10-14](), [evalscope/agent/environments/enclave.py:127-132]()

---

# Page: Evaluation Backends

# Evaluation Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/backend/opencompass/tasks/eval_api.py](evalscope/backend/opencompass/tasks/eval_api.py)
- [evalscope/backend/opencompass/tasks/eval_datasets.py](evalscope/backend/opencompass/tasks/eval_datasets.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [evalscope/version.py](evalscope/version.py)
- [requirements/opencompass.txt](requirements/opencompass.txt)
- [requirements/vlmeval.txt](requirements/vlmeval.txt)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



EvalScope provides a pluggable architecture that supports multiple evaluation backends. While the **Native Backend** is the default and recommended engine for most tasks (LLM, VLM, and Agent evaluation), EvalScope also integrates industry-standard frameworks like **OpenCompass**, **VLMEvalKit**, and **RAGEval** to leverage their specific benchmark ecosystems and existing workflows.

For detailed implementation of the built-in evaluation system, see [Native Backend](#5.1). For specific third-party integrations, see [OpenCompass Backend](#5.2), [VLMEvalKit Backend](#5.3), and [RAGEval Backend](#5.4).

## Backend Types

EvalScope categorizes backends into several types, each mapped to specific manager classes that handle the underlying framework's configuration and execution lifecycle.

| Backend Type | Target Models | Manager Class | Key Feature |
|--------------|---------------|---------------|-------------|
| **Native** | LLM, VLM, Agent | `DefaultEvaluator` | Unified evaluation for LLM/VLM/Embedding/T2I models. |
| **OpenCompass** | Text LLMs | `OpenCompassBackendManager` | Support for OpenCompass datasets and API model configuration. |
| **VLMEvalKit** | Multimodal (VLM) | `VLMEvalKitBackendManager` | Support for 70+ VLM benchmarks via `ms-vlmeval`. |
| **RAGEval** | Embedding, Reranker | `RAGEvalBackendManager` | MTEB benchmark support and RAG component evaluation. |

Sources: [evalscope/run.py:113-124](), [evalscope/constants.py:10-10]()

## Backend Architecture

The architecture follows a delegation pattern. The `run_task` function serves as the entry point, which calls `run_single_task` to determine if the evaluation should be handled by the Native engine or routed to a specialized backend manager.

### Logic Flow for Backend Selection
The routing logic resides in `evalscope/run.py` [evalscope/run.py:19-48](). If `eval_backend` in the `TaskConfig` is not set to `EvalBackend.NATIVE`, the system invokes `run_non_native_backend` [evalscope/run.py:36-37](), which retrieves the appropriate manager via `get_backend_manager_class` [evalscope/run.py:111-128]().

**Backend Routing and Entity Mapping**

```mermaid
graph TB
    subgraph "Input Layer: Code Entity Space"
        TaskCfg["TaskConfig (dataclass)"]
        RunTask["run_task()"]
    end
    
    subgraph "Routing Layer: evalscope/run.py"
        CheckBackend{"eval_backend?"}
        NativePath["evaluate_model()"]
        NonNativePath["run_non_native_backend()"]
    end
    
    subgraph "Execution Layer: Backend Managers"
        OC_Mgr["OpenCompassBackendManager"]
        VLM_Mgr["VLMEvalKitBackendManager"]
        RAG_Mgr["RAGEvalBackendManager"]
    end
    
    subgraph "Native Layer: evalscope/api/evaluator.py"
        DefEval["DefaultEvaluator"]
    end
    
    RunTask --> TaskCfg
    TaskCfg --> CheckBackend
    
    CheckBackend -- "NATIVE / None" --> NativePath
    NativePath --> DefEval
    
    CheckBackend -- "OPEN_COMPASS" --> NonNativePath
    CheckBackend -- "VLM_EVAL_KIT" --> NonNativePath
    CheckBackend -- "RAG_EVAL" --> NonNativePath
    
    NonNativePath -- "get_backend_manager_class()" --> OC_Mgr
    NonNativePath -- "get_backend_manager_class()" --> VLM_Mgr
    NonNativePath -- "get_backend_manager_class()" --> RAG_Mgr
```

Sources: [evalscope/run.py:19-48](), [evalscope/run.py:92-108](), [evalscope/run.py:111-128]()

## Backend Integration Details

### Native Backend
The Native backend is the core of EvalScope. It is recommended for LLM, VLM, and Agent evaluation as it provides a unified interface. It uses `LazyModel` [evalscope/run.py:141-141]() for efficient model loading and supports sandbox execution for code-heavy benchmarks [evalscope/run.py:51-61](). It also includes a `ProgressTracker` to monitor evaluation status in real-time [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]().

For details, see [Native Backend](#5.1).

### OpenCompass Backend
EvalScope provides an advanced encapsulation of OpenCompass via the `OpenCompassBackendManager`. It simplifies task submission for language models and supports a wide range of datasets such as `gsm8k`, `ARC_c`, and `ceval` [evalscope/backend/opencompass/tasks/eval_datasets.py:5-54](). It requires the `ms-opencompass` dependency [requirements/opencompass.txt:1-1]().

For details, see [OpenCompass Backend](#5.2).

### VLMEvalKit Backend
This backend uses `ms-vlmeval` [requirements/vlmeval.txt:1-1]() and is managed by `VLMEvalKitBackendManager`. It supports lightweight multimodal evaluation tasks and handles its own work directory structure within the EvalScope ecosystem [evalscope/run.py:79-80]().

**Multimodal Backend Comparison**

```mermaid
graph LR
    subgraph "VLM Evaluation Space"
        NativeVLM["evaluate_model() (Native)"]
        KitVLM["VLMEvalKitBackendManager"]
    end
    
    subgraph "Model Integration Entities"
        LazyModel["LazyModel"]
        OpenAI_API["ApiModelConfig"]
    end
    
    subgraph "Dependencies"
        MS_VLM["ms-vlmeval"]
    end
    
    NativeVLM --- LazyModel
    KitVLM --- MS_VLM
    KitVLM --- OpenAI_API
```

For details, see [VLMEvalKit Backend](#5.3).

### RAGEval Backend
Managed by `RAGEvalBackendManager`, this backend is integrated for evaluating Embedding and Reranker models. It primarily supports the **MTEB** (Massive Text Embedding Benchmark) suite and **CLIP** benchmarks [evalscope/run.py:81-88]().

For details, see [RAGEval Backend](#5.4).

## Summary of Child Pages

| Page | Description |
|------|-------------|
| [Native Backend](#5.1) | Default engine with support for LLM, VLM, Agent, and tool integration. |
| [OpenCompass Backend](#5.2) | Integration with OpenCompass for comprehensive text-only benchmark suites. |
| [VLMEvalKit Backend](#5.3) | Specialized multimodal evaluation using the `ms-vlmeval` toolkit. |
| [RAGEval Backend](#5.4) | Evaluation for embedding models, rerankers, and RAG pipelines via MTEB. |

Sources: [evalscope/run.py:111-128](), [evalscope/constants.py:10-15]()

---

# Page: Native Backend

# Native Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/en/user_guides/aigc/image_edit.md](docs/en/user_guides/aigc/image_edit.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [docs/zh/user_guides/aigc/image_edit.md](docs/zh/user_guides/aigc/image_edit.md)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [examples/aigc/image_edit.py](examples/aigc/image_edit.py)
- [examples/aigc/image_edit_local.py](examples/aigc/image_edit_local.py)
- [tests/benchmark/test_image_edit.py](tests/benchmark/test_image_edit.py)
- [tests/benchmark/test_sandbox.py](tests/benchmark/test_sandbox.py)
- [tests/cli/test_all.py](tests/cli/test_all.py)
- [tests/cli/test_custom.py](tests/cli/test_custom.py)
- [tests/cli/test_reasoning.py](tests/cli/test_reasoning.py)
- [tests/common.py](tests/common.py)

</details>



The Native Backend is EvalScope's default evaluation framework, providing comprehensive support for evaluating large language models (LLMs), vision-language models (VLMs), code generation models, and retrieval-augmented generation (RAG) systems. It serves as the primary evaluation engine with the most extensive feature coverage across all evaluation backends.

## Architecture Overview

The Native Backend operates as the core evaluation framework within EvalScope's layered architecture. It is selected when the `eval_backend` parameter is set to `EvalBackend.NATIVE` in the `TaskConfig` [evalscope/config.py:159-160]().

### Native Backend Position in System Architecture

```mermaid
graph TB
    subgraph "User Interface"
        CLI["evalscope eval CLI"]
        PythonAPI["run_task()"]
    end
    
    subgraph "Configuration Layer"
        TaskConfig["TaskConfig<br/>eval_backend='Native'"]
    end
    
    subgraph "Orchestration Layer"
        DefaultEvaluator["DefaultEvaluator"]
        Registry["Benchmark Registry<br/>@register_evaluator('default')"]
    end
    
    subgraph "Native Backend Core"
        NativeDispatch["Backend Dispatcher"]
        DataAdapter["DataAdapter<br/>Base Class"]
        DefaultAdapter["DefaultDataAdapter"]
    end
    
    subgraph "Model Integration Layer"
        LazyModel["LazyModel"]
        LocalModel["Local Models<br/>EvalType.CHECKPOINT"]
        APIModel["API Models<br/>EvalType.OPENAI_API"]
    end
    
    subgraph "Dataset Layer"
        StandardDS["Standard Benchmarks"]
        CustomDS["Custom Datasets<br/>general_qa, general_mcq"]
        DataLoader["DataLoader"]
    end
    
    subgraph "Specialized Systems"
        Sandbox["SandboxTaskConfig<br/>Code Execution"]
        Arena["Arena Mode"]
        Judge["LLM Judge<br/>JudgeStrategy"]
    end
    
    CLI --> TaskConfig
    PythonAPI --> TaskConfig
    TaskConfig --> DefaultEvaluator
    DefaultEvaluator --> NativeDispatch
    NativeDispatch --> Registry
    Registry --> DataAdapter
    DataAdapter --> DefaultAdapter
    
    DefaultAdapter --> DataLoader
    DataLoader --> StandardDS
    DataLoader --> CustomDS
    
    DefaultEvaluator --> LazyModel
    LazyModel --> LocalModel
    LazyModel --> APIModel
    
    DefaultEvaluator --> Sandbox
    DefaultEvaluator --> Judge
```

**Sources:** [evalscope/run.py:36-40](), [evalscope/config.py:159-160](), [evalscope/constants.py:96-101](), [evalscope/evaluator/evaluator.py:88-118]()

## Supported Evaluation Types

The Native Backend supports several primary evaluation categories through specialized adapters and configurations defined in `TaskConfig` [evalscope/config.py:114-174]().

| Evaluation Type | Supported Tasks | Key Features |
|-----------------|----------------|--------------|
| **LLM** | Knowledge, Reasoning, Math, Coding, NER, Instruction Following | Few-shot learning, multiple-choice, open QA, function calling |
| **VLM** | Multimodal QA, Visual Reasoning, OCR, Hallucination Detection | Image-text understanding, multimodal prompt templates |
| **Code** | Code generation, completion, reasoning | Sandbox execution via `SandboxTaskConfig` |
| **AIGC** | Text-to-Image, Image Editing, Text-to-Speech | Specialized metrics for generative media |

**Sources:** [evalscope/constants.py:122-160](), [evalscope/config.py:114-174](), [evalscope/arguments.py:63-77]()

### LLM and VLM Benchmarks
The Native Backend supports a wide catalog of benchmarks including:
- **Knowledge & Reasoning**: `mmlu` [tests/cli/test_all.py:18-21](), `gsm8k` [tests/cli/test_all.py:28-28]().
- **Coding**: `humaneval` [tests/cli/test_all.py:27-27](), `live_code_bench` [tests/cli/test_all.py:40-40]().
- **General & Custom**: `general_qa`, `general_mcq` [tests/cli/test_all.py:37-38]().
- **Vision**: `mmmu`, `math_vista` [tests/cli/test_all.py:186-187]().

## Model Integration

The Native Backend provides flexible model integration supporting multiple `EvalType` options [evalscope/constants.py:73-85]().

### Model Loading Architecture

```mermaid
graph TB
    subgraph "Model Integration"
        TC["TaskConfig"]
        LM["LazyModel"]
        
        subgraph "EvalType Dispatch"
            CKPT["EvalType.CHECKPOINT<br/>(Local transformers)"]
            OAPI["EvalType.OPENAI_API<br/>(Compatible Service)"]
            LITE["EvalType.LITELLM<br/>(Multi-vendor)"]
            MOCK["EvalType.MOCK_LLM<br/>(Testing)"]
        end
    end
    
    TC --> LM
    LM --> CKPT
    LM --> OAPI
    LM --> LITE
    LM --> MOCK
```

**Sources:** [evalscope/config.py:116-157](), [evalscope/constants.py:73-85](), [evalscope/arguments.py:64-77]()

### Generation Configuration
Model behavior is controlled via `generation_config`, supporting parameters like `temperature`, `max_tokens`, `top_p`, and specialized fields like `reasoning_history` for thinking models [evalscope/config.py:149-150](). Default configurations are optimized based on whether the model is a local checkpoint or a service [evalscope/config.py:62-73]().

**Sources:** [docs/en/get_started/parameters.md:38-75](), [evalscope/config.py:54-73]()

## Dataset and Adapter System

Datasets are managed through `DataAdapter` instances. The `DefaultEvaluator` handles the orchestration of data loading and sample processing [evalscope/evaluator/evaluator.py:107-118]().

### Data Flow from Dataset to Score

```mermaid
graph LR
    subgraph "Natural Language Space"
        Record["Raw Dataset Record"]
        Sample["Sample Object"]
        Prompt["Formatted Prompt"]
    end
    
    subgraph "Code Entity Space"
        DA["DataAdapter.record_to_sample()"]
        DE["DefaultEvaluator.eval()"]
        MS["DataAdapter.match_score()"]
    end
    
    Record --> DA
    DA --> Sample
    Sample --> DE
    DE --> Prompt
    Prompt -- "Model Prediction" --> MS
```

**Sources:** [evalscope/evaluator/evaluator.py:147-183](), [evalscope/config.py:133-147](), [docs/en/get_started/parameters.md:94-116]()

### Dataset Arguments
Each dataset can be customized via `dataset_args`, allowing control over `few_shot_num`, `subset_list`, `metric_list`, and output filters like `remove_until` [docs/en/get_started/parameters.md:94-116]().

**Sources:** [evalscope/config.py:136-137](), [docs/en/get_started/parameters.md:94-116]()

## LLM Judge System

The Native Backend includes an "LLM-as-a-Judge" system for evaluating complex or open-ended responses [evalscope/constants.py:110-115]().

### Judge Execution Logic
The judge behavior is governed by the `judge_strategy` [evalscope/config.py:192]():
- `AUTO`: Automatically determines if a judge is needed based on the benchmark [evalscope/constants.py:111]().
- `LLM`: Uses an LLM to score responses based on prompts [evalscope/constants.py:113]().
- `RULE`: Restricts evaluation to rule-based metrics [evalscope/constants.py:112]().
- `LLM_RECALL`: Uses LLM to check if the answer is present in the generated text [evalscope/constants.py:114]().

**Sources:** [evalscope/config.py:192-205](), [evalscope/constants.py:110-115](), [evalscope/arguments.py:102-104]()

## Sandbox Execution

For code-related benchmarks (e.g., `humaneval`, `mbpp`), the Native Backend supports sandboxed execution to safely run model-generated code [evalscope/config.py:81-91]().

### Sandbox Configuration (`SandboxTaskConfig`)
- `enabled`: Activates the sandbox subsystem [evalscope/config.py:93]().
- `engine`: Supports `docker` or `volcengine` [evalscope/config.py:96]().
- `manager_config`: Parameters for the sandbox manager (e.g., `base_url` for remote Docker) [evalscope/config.py:105-107]().
- `pool_size`: Controls the warm-pool size for pooled execution [evalscope/config.py:109-111]().

**Sources:** [evalscope/config.py:81-112](), [tests/benchmark/test_sandbox.py:42-44](), [docs/en/get_started/parameters.md:117-124]()

## Execution and Concurrency

The `DefaultEvaluator` orchestrates the execution using a unified work pool [evalscope/evaluator/evaluator.py:147-158]().

### Concurrency Management
Concurrency is controlled by `eval_batch_size`, which applies to multiple stages [evalscope/config.py:168-174]():
- **Inference**: Concurrent requests for service mode or batch size for checkpoint mode.
- **LLM-judge review**: Number of concurrent threads for judging.
- **Metric Calculation**: Number of samples processed per batch window.
- **Sandbox execution**: Size of the worker pool.

**Sources:** [evalscope/evaluator/evaluator.py:138-142](), [evalscope/config.py:168-174](), [evalscope/utils/function_utils.py:24-47]()

---

# Page: OpenCompass Backend

# OpenCompass Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/backend/opencompass_backend.md](docs/en/user_guides/backend/opencompass_backend.md)
- [docs/en/user_guides/stress_test/custom.md](docs/en/user_guides/stress_test/custom.md)
- [docs/en/user_guides/stress_test/index.md](docs/en/user_guides/stress_test/index.md)
- [docs/zh/user_guides/backend/opencompass_backend.md](docs/zh/user_guides/backend/opencompass_backend.md)
- [docs/zh/user_guides/stress_test/custom.md](docs/zh/user_guides/stress_test/custom.md)
- [docs/zh/user_guides/stress_test/index.md](docs/zh/user_guides/stress_test/index.md)
- [evalscope/backend/opencompass/backend_manager.py](evalscope/backend/opencompass/backend_manager.py)
- [evalscope/backend/opencompass/tasks/eval_api.py](evalscope/backend/opencompass/tasks/eval_api.py)
- [evalscope/backend/opencompass/tasks/eval_datasets.py](evalscope/backend/opencompass/tasks/eval_datasets.py)
- [evalscope/backend/rag_eval/utils/llm.py](evalscope/backend/rag_eval/utils/llm.py)
- [evalscope/benchmarks/hle/__init__.py](evalscope/benchmarks/hle/__init__.py)
- [evalscope/models/__init__.py](evalscope/models/__init__.py)
- [evalscope/perf/plugin/datasets/custom.py](evalscope/perf/plugin/datasets/custom.py)
- [evalscope/version.py](evalscope/version.py)
- [requirements/app.txt](requirements/app.txt)
- [requirements/opencompass.txt](requirements/opencompass.txt)
- [requirements/vlmeval.txt](requirements/vlmeval.txt)
- [tests/rag/test_ragas.py](tests/rag/test_ragas.py)

</details>



The OpenCompass Backend provides integration with the OpenCompass evaluation framework through a customized version called `ms-opencompass`. This backend enables users to leverage OpenCompass's comprehensive benchmark suite while using EvalScope's unified configuration and execution interface. The backend specifically supports OpenAI API-compatible model services for evaluation, facilitating a lightweight integration with inference engines like vLLM, ms-swift, and LMDeploy.

For information about other evaluation backends, see [Native Backend](#5.1), [VLMEvalKit Backend](#5.3), and [RAGEval Backend](#5.4). For details on the overall backend system architecture, see [Evaluation Backends](#5).

## Architecture and Integration

The OpenCompass backend integrates into EvalScope's evaluation ecosystem as a specialized backend manager that handles OpenCompass-specific configuration, dataset management, and execution workflows. It acts as a bridge between EvalScope's `TaskConfig` and OpenCompass's internal `Arguments` and configuration scripts.

### System to Code Entity Mapping
The following diagram maps high-level system components to their specific Python classes and configuration files within the codebase.

```mermaid
graph TB
    subgraph "EvalScope_Core_Space"
        TaskConfig["TaskConfig"]
        RunTask["run_task()"]
    end
    
    subgraph "OpenCompass_Backend_Space"
        OpenCompassMgr["OpenCompassBackendManager<br/>(backend_manager.py)"]
        ListDatasets["list_datasets()"]
        RunOC["run_oc (CLI Entry)"]
    end
    
    subgraph "Code_Configuration_Space"
        EvalDatasets["eval_datasets.py<br/>(Dataset Registry)"]
        EvalAPI["eval_api.py<br/>(Task Template)"]
    end
    
    subgraph "Execution_Entity_Space"
        MSOpenCompass["ms-opencompass (Library)"]
        OpenICLInferTask["OpenICLInferTask"]
        LocalRunner["LocalRunner"]
    end
    
    RunTask --> OpenCompassMgr
    OpenCompassMgr --> ListDatasets
    OpenCompassMgr --> RunOC
    
    OpenCompassMgr -- "loads" --> EvalAPI
    OpenCompassMgr -- "imports" --> EvalDatasets
    
    RunOC -- "invokes" --> MSOpenCompass
    MSOpenCompass --> LocalRunner
    LocalRunner --> OpenICLInferTask
```

**Sources:** [evalscope/backend/opencompass/backend_manager.py:38-152](), [evalscope/backend/opencompass/tasks/eval_datasets.py:1-73](), [evalscope/backend/opencompass/tasks/eval_api.py:1-28]()

## Backend Configuration

The OpenCompass backend is configured through the `eval_backend` field in `TaskConfig`, with backend-specific settings provided in the `eval_config` section.

### Installation and Dependencies

The OpenCompass backend requires the `ms-opencompass` package, which is installed as an optional dependency via the `opencompass` extra. This package is a customized version of OpenCompass optimized for lightweight task execution.

```python
# Install OpenCompass backend support
pip install evalscope[opencompass]
```

**Sources:** [requirements/opencompass.txt:1-1](), [docs/en/user_guides/backend/opencompass_backend.md:8-10]()

### Configuration Structure

The `OpenCompassBackendManager` accepts configuration in multiple formats (Python dict, YAML, JSON). It maps these inputs to the `opencompass.cli.arguments.Arguments` class.

| Field | Type | Description |
|-------|------|-------------|
| `eval_backend` | str | Must be set to `"OpenCompass"`. |
| `eval_config.datasets` | list | List of dataset names to evaluate. |
| `eval_config.models` | list | List of model configurations (API-based). |
| `eval_config.work_dir` | str | Output directory for results and logs. |
| `eval_config.limit` | int/float/str | Number of examples to evaluate per dataset. |
| `eval_config.reuse` | str | Reuse previous outputs & results if provided. |

**Sources:** [evalscope/backend/opencompass/backend_manager.py:44-54](), [evalscope/backend/opencompass/backend_manager.py:70-71](), [docs/en/user_guides/backend/opencompass_backend.md:221-237]()

## Dataset Management

The OpenCompass backend provides access to a comprehensive set of benchmark datasets through a centralized configuration system in `eval_datasets.py`.

### Available Datasets

The backend supports a wide range of benchmarks imported directly from `opencompass.configs.datasets`. The `eval_datasets.py` script dynamically collects these into a unified list.

| Category | Examples (Code Identifiers) |
|----------|----------|
| Knowledge | `ceval_datasets`, `mmlu_datasets`, `cmmlu_datasets`, `GaokaoBench_datasets` |
| Reasoning | `gsm8k_datasets`, `math_datasets`, `strategyqa_datasets` |
| Code | `humaneval_datasets`, `mbpp_datasets` |
| Reading Comprehension | `race_datasets`, `CMRC_datasets`, `DRCD_datasets`, `Xsum_datasets` |
| Common Sense | `hellaswag_datasets`, `winogrande_datasets`, `piqa_datasets`, `siqa_datasets` |
| NLI / Classification | `cmnli_datasets`, `ocnli_datasets`, `RTE_datasets`, `afqmc_datasets` |

**Sources:** [evalscope/backend/opencompass/tasks/eval_datasets.py:5-54](), [evalscope/backend/opencompass/tasks/eval_datasets.py:62-68]()

### Dataset Discovery

Users can programmatically discover available datasets using the `OpenCompassBackendManager.list_datasets()` static method, which reads the configuration template.

```python
from evalscope.backend.opencompass import OpenCompassBackendManager

# List all supported datasets
datasets = OpenCompassBackendManager.list_datasets()
print(datasets)
# Output: ['summedits', 'humaneval', 'lambada', 'ARC_c', 'ARC_e', ...]
```

**Sources:** [evalscope/backend/opencompass/backend_manager.py:110-128](), [docs/en/user_guides/backend/opencompass_backend.md:17-31]()

## Model Integration

The OpenCompass backend in EvalScope primarily focuses on OpenAI API-compatible interfaces, allowing it to evaluate models deployed via various inference frameworks.

### Supported Model Deployment Options

The backend is designed to work with any service providing an OpenAI-compatible `/v1/chat/completions` or `/v1/completions` endpoint.

| Deployment Method | Recommended Usage |
|-------------------|-------------------|
| **vLLM** | `python -m vllm.entrypoints.openai.api_server --model <model_id>` |
| **ms-swift** | `swift deploy --model <model_id> --port 8000` |
| **LMDeploy** | `lmdeploy serve api_server <model_id> --server-port 8000` |
| **Ollama** | `ollama serve` (Uses experimental OpenAI API support) |

**Sources:** [docs/en/user_guides/backend/opencompass_backend.md:101-183](), [evalscope/backend/opencompass/backend_manager.py:169-172]()

### API Model Configuration

When configuring models in `eval_config`, the `models` list should contain dictionaries compatible with `opencompass.cli.arguments.ApiModelConfig`.

| Parameter | Description |
|-----------|-------------|
| `path` | The model name as registered in the API service. |
| `openai_api_base` | The full URL to the completions endpoint. |
| `is_chat` | Boolean flag indicating if the model uses a chat template. |
| `batch_size` | The number of concurrent requests to send to the API. |

**Sources:** [evalscope/backend/opencompass/backend_manager.py:163-172](), [docs/en/user_guides/backend/opencompass_backend.md:227-232]()

## Execution Workflow

The OpenCompass backend execution follows a structured pipeline from configuration to results generation.

### Data Flow Diagram
This diagram shows how data flows from the initial `run_task` call through the `OpenCompassBackendManager` and into the underlying OpenCompass execution engine.

```mermaid
sequenceDiagram
    participant User
    participant ES as EvalScope (run_task)
    participant BM as OpenCompassBackendManager
    participant OC as ms-opencompass (cli.main)
    participant API as OpenAI API Service

    User->>ES: Provide TaskConfig (eval_backend='OpenCompass')
    ES->>BM: __init__(config)
    BM->>BM: load_task_template() (eval_api.py)
    ES->>BM: run(run_mode='function')
    BM->>BM: list_datasets(return_details=True)
    BM->>OC: run_task(args)
    OC->>API: POST /v1/chat/completions
    API-->>OC: JSON Response (Prediction)
    OC->>OC: Post-process & Metric Calculation
    OC-->>BM: Return Result Summary
    BM-->>ES: Final Report
```

**Sources:** [evalscope/backend/opencompass/backend_manager.py:152-212](), [evalscope/backend/opencompass/tasks/eval_api.py:1-28]()

### Command Line Mode

The backend also supports generating a raw command line string for execution via `get_cmd()`. It supports two modes:
1.  **BASIC**: Constructs a command with explicit `--models` and `--datasets` flags.
2.  **SCRIPT**: Constructs a command pointing to a pre-defined OpenCompass configuration script.

**Sources:** [evalscope/backend/opencompass/backend_manager.py:18-26](), [evalscope/backend/opencompass/backend_manager.py:133-150]()

## Specialized Logic

The backend includes dataset-specific customizations within `eval_api.py`, particularly for handling post-processing in code benchmarks like HumanEval.

```python
# Example of dataset-specific post-processor assignment in eval_api.py
for _dataset in datasets:
    if _dataset['path'] == 'openai_humaneval':
        from opencompass.datasets.humaneval import humaneval_gpt_postprocess
        _dataset['eval_cfg']['pred_postprocessor']['type'] = humaneval_gpt_postprocess
```

**Sources:** [evalscope/backend/opencompass/tasks/eval_api.py:24-27]()

---

# Page: VLMEvalKit Backend

# VLMEvalKit Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced_guides/custom_dataset/vlm.md](docs/en/advanced_guides/custom_dataset/vlm.md)
- [docs/en/get_started/introduction.md](docs/en/get_started/introduction.md)
- [docs/en/get_started/supported_dataset/index.md](docs/en/get_started/supported_dataset/index.md)
- [docs/en/user_guides/backend/vlmevalkit_backend.md](docs/en/user_guides/backend/vlmevalkit_backend.md)
- [docs/zh/advanced_guides/custom_dataset/vlm.md](docs/zh/advanced_guides/custom_dataset/vlm.md)
- [docs/zh/get_started/introduction.md](docs/zh/get_started/introduction.md)
- [docs/zh/get_started/supported_dataset/index.md](docs/zh/get_started/supported_dataset/index.md)
- [docs/zh/user_guides/backend/vlmevalkit_backend.md](docs/zh/user_guides/backend/vlmevalkit_backend.md)
- [evalscope/backend/vlm_eval_kit/backend_manager.py](evalscope/backend/vlm_eval_kit/backend_manager.py)
- [examples/example_eval_swift_openai_api.py](examples/example_eval_swift_openai_api.py)
- [examples/example_eval_vlm_local.py](examples/example_eval_vlm_local.py)
- [examples/example_eval_vlm_swift.py](examples/example_eval_vlm_swift.py)
- [examples/tasks/eval_vlm_local.yaml](examples/tasks/eval_vlm_local.yaml)
- [examples/tasks/eval_vlm_swift.yaml](examples/tasks/eval_vlm_swift.yaml)
- [requirements/dev.txt](requirements/dev.txt)
- [setup.py](setup.py)
- [tests/swift/test_run_swift_eval.py](tests/swift/test_run_swift_eval.py)
- [tests/swift/test_run_swift_vlm_eval.py](tests/swift/test_run_swift_vlm_eval.py)
- [tests/swift/test_run_swift_vlm_jugde_eval.py](tests/swift/test_run_swift_vlm_jugde_eval.py)
- [tests/test_run_all.py](tests/test_run_all.py)
- [tests/vlm/test_vlmeval.py](tests/vlm/test_vlmeval.py)

</details>



The VLMEvalKit Backend integrates the [VLMEvalKit](https://github.com/open-compass/VLMEvalKit) framework for vision-language model (VLM) evaluation. This backend delegates evaluation execution to a customized version of VLMEvalKit while maintaining EvalScope's unified configuration interface.

## Overview

To facilitate multimodal evaluation, EvalScope uses a customized VLMEvalKit source code named `ms-vlmeval` [docs/en/user_guides/backend/vlmevalkit_backend.md:8](). This version encapsulates task configuration and supports installation via PyPI, allowing for lightweight evaluation tasks.

**Primary use cases**:
- Accessing VLMEvalKit-specific benchmarks (70+ supported) [docs/en/user_guides/backend/vlmevalkit_backend.md:21-73]().
- Evaluating models fine-tuned with the `ms-swift` framework [docs/en/user_guides/backend/vlmevalkit_backend.md:8]().
- Evaluating models deployed via OpenAI-compatible APIs (vLLM, LMDeploy, Ollama) [docs/en/user_guides/backend/vlmevalkit_backend.md:92-159]().

**Recommendation**: For native multimodal evaluation, the Native backend is recommended as it already supports 40+ mainstream benchmarks (OCRBench, MMMU, etc.) [docs/en/user_guides/backend/vlmevalkit_backend.md:5]().

Sources: [docs/en/user_guides/backend/vlmevalkit_backend.md:1-73](), [docs/en/user_guides/backend/vlmevalkit_backend.md:92-159]()

## Backend Selection and Routing

The VLMEvalKit backend is selected by setting the `eval_backend` parameter in `TaskConfig`.

```python
from evalscope.constants import EvalBackend

# Backend selection
eval_backend = EvalBackend.VLM_EVAL_KIT  # or 'VLMEvalKit'
```

**Backend routing logic**:

Title: Backend Routing Data Flow
```mermaid
graph TB
    TaskConfig["TaskConfig object"]
    CheckBackend{"eval_backend?"}
    NativeFlow["run_task_by_cfg()<br/>evalscope/run.py:34"]
    NonNativeFlow["run_non_native_backend()<br/>evalscope/run.py:75"]
    GetManager["get_backend_manager_class()<br/>evalscope/run.py:94"]
    CreateManager["manager = VLMEvalKitBackendManager(config)"]
    Execute["manager.run()"]
    
    TaskConfig --> CheckBackend
    CheckBackend -->|"Native"| NativeFlow
    CheckBackend -->|"VLM_EVAL_KIT"| NonNativeFlow
    NonNativeFlow --> GetManager
    GetManager --> CreateManager
    CreateManager --> Execute
```

Sources: [evalscope/run.py:75-92](), [evalscope/run.py:34-46]()

## Architecture

### Backend Manager Implementation

The `VLMEvalKitBackendManager` inherits from `BackendManager` and serves as the bridge to the `ms-vlmeval` library [evalscope/backend/vlm_eval_kit/backend_manager.py:24](). It supports two execution modes: `FUNCTION` (direct Python call) and `CMD` (subprocess execution) [evalscope/backend/vlm_eval_kit/backend_manager.py:15-22]().

Title: VLMEvalKit Backend Class Structure
```mermaid
classDiagram
    class BackendManager {
        <<abstract>>
        +run()
    }
    class VLMEvalKitBackendManager {
        -args: VLMEvalArguments
        -valid_models: dict
        -valid_datasets: list
        +run(run_mode)
        +get_cmd() string
        +list_supported_models()$
        +list_supported_datasets()$
    }
    BackendManager <|-- VLMEvalKitBackendManager
    VLMEvalKitBackendManager ..> VLMEvalArguments : uses
```

The manager dynamically resolves models and datasets by calling `supported_VLM` from `vlmeval.config` and `SUPPORTED_DATASETS` from `vlmeval.dataset` [evalscope/backend/vlm_eval_kit/backend_manager.py:95-102]().

Sources: [evalscope/backend/vlm_eval_kit/backend_manager.py:15-163](), [evalscope/run.py:94-107]()

### Data and Configuration Flow

EvalScope automatically handles the directory structure. If datasets are missing locally, they are downloaded to `~/LMUData/` [docs/en/user_guides/backend/vlmevalkit_backend.md:17]().

Title: VLMEvalKit Execution Pipeline
```mermaid
graph TB
    TaskConfig["TaskConfig<br/>(eval_config, work_dir)"]
    SetupDir["setup_work_directory()<br/>evalscope/run.py:49"]
    InjectWorkDir["eval_config['work_dir'] = task_cfg.work_dir<br/>evalscope/run.py:63"]
    Manager["VLMEvalKitBackendManager<br/>evalscope/backend/vlm_eval_kit/backend_manager.py"]
    VLMEvalArgs["VLMEvalArguments<br/>vlmeval.utils.arguments"]
    RunTask["run_task(args)<br/>vlmeval.run"]
    
    TaskConfig --> SetupDir
    SetupDir --> InjectWorkDir
    InjectWorkDir --> Manager
    Manager --> VLMEvalArgs
    VLMEvalArgs --> RunTask
```

Sources: [evalscope/run.py:49-72](), [evalscope/backend/vlm_eval_kit/backend_manager.py:34-35](), [evalscope/backend/vlm_eval_kit/backend_manager.py:157-159]()

## Installation

The VLMEvalKit backend requires additional dependencies specified in the `vlmeval` extra.

```shell
pip install evalscope[vlmeval]
```

This installs `ms-vlmeval`, which provides the necessary VLM evaluation logic [docs/en/user_guides/backend/vlmevalkit_backend.md:13]().

Sources: [docs/en/user_guides/backend/vlmevalkit_backend.md:10-15](), [setup.py:1-5]()

## Task Configuration

### Configuration Parameters

The `eval_config` dictionary for VLMEvalKit is mapped to `VLMEvalArguments` [evalscope/backend/vlm_eval_kit/backend_manager.py:35](). Key parameters include:

| Key | Type | Description |
|-----|------|-------------|
| `data` | `list` | List of dataset names (e.g., `['MMBench_DEV_EN', 'ChartQA_TEST']`) |
| `model` | `list` | List of model configuration dicts (api_base, key, name, type) |
| `limit` | `int` | Optional: limit the number of samples per dataset |
| `mode` | `str` | Evaluation mode (e.g., `'all'`) |
| `reuse` | `bool` | Whether to reuse existing prediction files |
| `nproc` | `int` | Number of processes for parallel evaluation |
| `judge` | `str` | Judge model identifier (e.g., `'GPT4'`) |

Sources: [evalscope/backend/vlm_eval_kit/backend_manager.py:123-140](), [examples/example_eval_vlm_swift.py:26-39]()

### API Model Deployment

EvalScope supports evaluating VLMs deployed via various frameworks using the OpenAI API format.

**vLLM Example**:
```shell
VLLM_USE_MODELSCOPE=True python -m vllm.entrypoints.openai.api_server \
  --model Qwen/Qwen2.5-VL-3B-Instruct --port 8000 --limit-mm-per-prompt "image=5"
```

**ms-swift Example**:
```shell
swift deploy --model Qwen/Qwen2.5-VL-3B-Instruct --port 8000
```

Sources: [docs/en/user_guides/backend/vlmevalkit_backend.md:99-133]()

## Supported Datasets

The backend supports a wide range of multimodal datasets [docs/en/user_guides/backend/vlmevalkit_backend.md:21-73]():

| Category | Dataset Names (Partial List) |
|----------|------------------------------|
| **General VLM** | MMBench (DEV/TEST), MMStar, MMVet, SEEDBench |
| **Visual QA** | AI2D, ChartQA, DocVQA, InfoVQA, TextVQA |
| **Reasoning** | MathVision, MathVista, ScienceQA |
| **Video** | MMBench-Video, Video-MME, MVBench |
| **Hallucination** | HallusionBench, POPE |

Users can retrieve the full list programmatically:
```python
from evalscope.backend.vlm_eval_kit import VLMEvalKitBackendManager
print(VLMEvalKitBackendManager.list_supported_datasets())
```

Sources: [evalscope/backend/vlm_eval_kit/backend_manager.py:100-102](), [docs/en/user_guides/backend/vlmevalkit_backend.md:21-73]()

## Usage Examples

### Programmatic API

```python
from evalscope.run import run_task

task_cfg = {
    'eval_backend': 'VLMEvalKit',
    'eval_config': {
        'data': ['SEEDBench_IMG', 'ChartQA_TEST'],
        'limit': 20,
        'model': [{
            'api_base': 'http://localhost:8000/v1/chat/completions',
            'key': 'EMPTY',
            'name': 'CustomAPIModel',
            'type': 'qwen-vl-chat'
        }],
        'work_dir': 'output'
    }
}

run_task(task_cfg=task_cfg)
```

Sources: [examples/example_eval_vlm_swift.py:26-45](), [docs/en/user_guides/backend/vlmevalkit_backend.md:225-240]()

### YAML Configuration

```yaml
eval_backend: VLMEvalKit
eval_config:
  data:
    - MMBench_DEV_EN
  model:
    - api_base: http://localhost:8000/v1/chat/completions
      key: EMPTY
      name: CustomAPIModel
      type: qwen-vl-chat
  work_dir: outputs
```

Sources: [docs/en/user_guides/backend/vlmevalkit_backend.md:167-185](), [examples/tasks/eval_vlm_swift.yaml:1-31]()

## Execution Details

### Task Lifecycle

1. **Initialization**: `run_task` parses the configuration and identifies the backend [evalscope/run.py:19-32]().
2. **Directory Setup**: `setup_work_directory` creates the output path and injects it into the backend config [evalscope/run.py:49-72]().
3. **Manager Dispatch**: `run_non_native_backend` identifies the `VLM_EVAL_KIT` backend and loads the `VLMEvalKitBackendManager` [evalscope/run.py:75-92]().
4. **Validation**: The manager validates the provided models and datasets against VLMEvalKit's supported lists [evalscope/backend/vlm_eval_kit/backend_manager.py:43-89]().
5. **Execution**: The manager calls the underlying `ms-vlmeval` library using `run_task(self.args)` [evalscope/backend/vlm_eval_kit/backend_manager.py:157-159]().

Sources: [evalscope/run.py:19-107](), [evalscope/backend/vlm_eval_kit/backend_manager.py:1-163]()

---

# Page: RAGEval Backend

# RAGEval Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/en/user_guides/backend/opencompass_backend.md](docs/en/user_guides/backend/opencompass_backend.md)
- [docs/en/user_guides/backend/rageval_backend/mteb.md](docs/en/user_guides/backend/rageval_backend/mteb.md)
- [docs/en/user_guides/backend/rageval_backend/ragas.md](docs/en/user_guides/backend/rageval_backend/ragas.md)
- [docs/zh/blog/RAG/multimodal_RAG.md](docs/zh/blog/RAG/multimodal_RAG.md)
- [docs/zh/user_guides/backend/opencompass_backend.md](docs/zh/user_guides/backend/opencompass_backend.md)
- [docs/zh/user_guides/backend/rageval_backend/mteb.md](docs/zh/user_guides/backend/rageval_backend/mteb.md)
- [docs/zh/user_guides/backend/rageval_backend/ragas.md](docs/zh/user_guides/backend/rageval_backend/ragas.md)
- [evalscope/backend/base.py](evalscope/backend/base.py)
- [evalscope/backend/rag_eval/__init__.py](evalscope/backend/rag_eval/__init__.py)
- [evalscope/backend/rag_eval/backend_manager.py](evalscope/backend/rag_eval/backend_manager.py)
- [evalscope/backend/rag_eval/models/__init__.py](evalscope/backend/rag_eval/models/__init__.py)
- [evalscope/backend/rag_eval/models/encoder.py](evalscope/backend/rag_eval/models/encoder.py)
- [evalscope/backend/rag_eval/models/reranker.py](evalscope/backend/rag_eval/models/reranker.py)
- [evalscope/backend/rag_eval/ragas/arguments.py](evalscope/backend/rag_eval/ragas/arguments.py)
- [evalscope/backend/rag_eval/ragas/task_template.py](evalscope/backend/rag_eval/ragas/task_template.py)
- [evalscope/backend/rag_eval/ragas/tasks/testset_generation.py](evalscope/backend/rag_eval/ragas/tasks/testset_generation.py)
- [evalscope/backend/rag_eval/ragas/tasks/translate_prompt.py](evalscope/backend/rag_eval/ragas/tasks/translate_prompt.py)
- [evalscope/backend/rag_eval/utils/clip.py](evalscope/backend/rag_eval/utils/clip.py)
- [evalscope/backend/rag_eval/utils/llm.py](evalscope/backend/rag_eval/utils/llm.py)
- [evalscope/benchmarks/bfcl/v3/generation.py](evalscope/benchmarks/bfcl/v3/generation.py)
- [evalscope/benchmarks/bfcl/v4/utils.py](evalscope/benchmarks/bfcl/v4/utils.py)
- [evalscope/benchmarks/hle/__init__.py](evalscope/benchmarks/hle/__init__.py)
- [evalscope/models/__init__.py](evalscope/models/__init__.py)
- [examples/example_eval_mteb.py](examples/example_eval_mteb.py)
- [examples/example_eval_rag.py](examples/example_eval_rag.py)
- [requirements/app.txt](requirements/app.txt)
- [requirements/rag.txt](requirements/rag.txt)
- [setup.cfg](setup.cfg)
- [tests/rag/test_api_encoder.py](tests/rag/test_api_encoder.py)
- [tests/rag/test_api_reranker.py](tests/rag/test_api_reranker.py)
- [tests/rag/test_mteb.py](tests/rag/test_mteb.py)
- [tests/rag/test_ragas.py](tests/rag/test_ragas.py)

</details>



The RAGEval Backend is a specialized evaluation backend within EvalScope focused on assessing Retrieval-Augmented Generation (RAG) components. This backend enables evaluation of embedding models, reranker models, and retrieval systems using industry-standard benchmarks like MTEB and RAGAS.

**Scope**: This page covers the RAGEval backend's architecture, supported evaluation types, and implementation details for local and API-based models.

## Overview

The RAGEval backend provides three primary evaluation capabilities:

1. **Embedding Model Evaluation**: Using MTEB (Massive Text Embedding Benchmark) for retrieval, classification, clustering, and STS tasks.
2. **Reranker Model Evaluation**: Assessing cross-encoder performance in ranking candidate documents.
3. **RAG Pipeline Evaluation**: End-to-end evaluation using RAGAS for metrics like Faithfulness and Answer Correctness.

Sources: [docs/en/user_guides/backend/rageval_backend/mteb.md:3-5](), [docs/en/user_guides/backend/rageval_backend/mteb.md:162-170]()

## Architecture

### System Components

The RAGEval backend is managed by the `RAGEvalBackendManager`, which orchestrates different tools based on the user configuration.

**Component Relationship Diagram**
```mermaid
graph TB
    subgraph "EvalScope_Core"
        run_task["run_task()"]
        TaskConfig["TaskConfig<br/>eval_backend='RAGEval'"]
    end
    
    subgraph "RAGEval_Backend"
        Manager["RAGEvalBackendManager"]
        
        subgraph "Evaluation_Engines"
            MTEB_Engine["MTEB Engine<br/>(mteb>=2.7.0)"]
            RAGAS_Engine["RAGAS Engine<br/>(ragas>=0.4.0)"]
        end
        
        subgraph "Model_Abstraction"
            LLM_Factory["LLM Class"]
            LocalLLM["LocalLLM"]
            Encoder_Models["SentenceTransformerEncoder<br/>APIEncoder"]
            Reranker_Models["CrossEncoderReranker<br/>APIReranker"]
        end
    end
    
    subgraph "External_Resources"
        ModelScope["ModelScope Hub"]
        APIs["OpenAI/DashScope APIs"]
    end
    
    run_task --> Manager
    Manager --> MTEB_Engine
    Manager --> RAGAS_Engine
    
    RAGAS_Engine --> LLM_Factory
    LLM_Factory --> LocalLLM
    LLM_Factory --> APIs
    
    MTEB_Engine --> Encoder_Models
    MTEB_Engine --> Reranker_Models
    Encoder_Models --> ModelScope
    Reranker_Models --> APIs
```

**Key architectural characteristics:**
- **Tool Selection**: The `eval_config` contains a `tool` field (e.g., `"mteb"`, `"ragas"`) that determines the execution path. [docs/en/user_guides/backend/rageval_backend/mteb.md:34-37]()
- **Model Loading**: The backend uses `load_model()` to instantiate either `SentenceTransformerEncoder` for local embedding models or `APIReranker` for API-based reranking services. [evalscope/backend/rag_eval/models/reranker.py:140-150](), [evalscope/backend/rag_eval/models/encoder.py:28-47]()
- **LangChain Integration**: Local models are wrapped in `LocalLLM`, which inherits from LangChain's `BaseLLM`, allowing compatibility with RAGAS evaluation workflows. [evalscope/backend/rag_eval/utils/llm.py:36-45]()

Sources: [evalscope/backend/rag_eval/utils/llm.py:14-33](), [evalscope/backend/rag_eval/models/encoder.py:28-31](), [evalscope/backend/rag_eval/models/reranker.py:24-28](), [evalscope/backend/rag_eval/backend_manager.py:1-20]()

### Data Flow

The following sequence describes the flow from task initiation to score generation for a RAGAS evaluation.

**RAGAS Evaluation Data Flow**
```mermaid
sequenceDiagram
    participant CLI as "run_task()"
    participant Manager as "RAGEvalBackendManager"
    participant Template as "ragas/task_template.py"
    participant LLM as "LLM.load()"
    participant Tool as "ragas.aevaluate()"
    
    CLI->>Manager: run(task_cfg)
    Manager->>Template: _run_ragas_eval(args)
    Template->>LLM: load(critic_llm_config)
    LLM-->>Template: LocalLLM / ChatOpenAI
    Template->>Template: _load_dataset(testset_file)
    Template->>Tool: aevaluate(dataset, metrics, llm)
    Tool-->>Manager: EvaluationResult
    Manager-->>CLI: Final Scores
```

Sources: [evalscope/backend/rag_eval/utils/llm.py:18-33](), [evalscope/backend/rag_eval/ragas/task_template.py:181-205](), [docs/zh/user_guides/backend/rageval_backend/ragas.md:55-82]()

## Supported Evaluation Types

### MTEB (Massive Text Embedding Benchmark)
EvalScope supports MTEB 2.x for measuring performance across 35+ Chinese datasets and 112+ languages.

- **Single-Stage**: Directly evaluate embedding models on retrieval, classification, or clustering. [docs/en/user_guides/backend/rageval_backend/mteb.md:25-30]()
- **Two-Stage (Retrieval + Reranking)**: First retrieve top-K candidates using an embedding model (`is_cross_encoder: False`), then re-rank them using a reranker (`is_cross_encoder: True`). [docs/en/user_guides/backend/rageval_backend/mteb.md:162-173]()
- **API Models**: Support for DashScope, OpenAI, and other compatible embedding/reranking APIs. [docs/en/user_guides/backend/rageval_backend/mteb.md:92-100]()

### RAGAS (RAG Assessment)
Specialized for evaluating the quality of RAG pipelines through synthetic dataset generation and metric calculation.

| Metric | Ragas Class Name | Description |
| :--- | :--- | :--- |
| **Faithfulness** | `Faithfulness` | Ensures answer is derived from context. |
| **Answer Relevancy** | `AnswerRelevancy` | Measures how relevant the answer is to the query. |
| **Context Precision** | `ContextPrecision` | Evaluates the quality of retrieval. |
| **Answer Correctness** | `AnswerCorrectness` | Compares generated answer to reference. |
| **MultiModal Faithfulness**| `MultiModalFaithfulness`| Evaluates faithfulness in image-text RAG. |

Sources: [evalscope/backend/rag_eval/ragas/task_template.py:11-39](), [docs/zh/user_guides/backend/rageval_backend/ragas.md:7-14](), [docs/zh/user_guides/backend/rageval_backend/ragas.md:223-227](), [tests/rag/test_ragas.py:63-88]()

## Configuration and Implementation

### Model Implementation Details

The backend provides specific classes to handle different model types and deployment strategies:

- **`SentenceTransformerEncoder`**: Wraps `sentence_transformers.SentenceTransformer` for local encoding. It implements the `encode()` method which handles `MTEB 2.x` `DataLoader` inputs and supports ModelScope model resolution. [evalscope/backend/rag_eval/models/encoder.py:28-105]()
- **`APIReranker`**: Implements batched reranking via HTTP requests to OpenAI-compatible endpoints. It handles truncation via `max_seq_length` (calculated as `max_seq_length * 3` characters) and supports instruction-based queries. [evalscope/backend/rag_eval/models/reranker.py:136-181](), [tests/rag/test_api_reranker.py:152-164]()
- **`LocalLLM`**: A LangChain-compatible wrapper for local model checkpoints using EvalScope's internal `get_model` API and `GenerateConfig`. [evalscope/backend/rag_eval/utils/llm.py:36-55]()

### Task Configuration Example
The configuration follows a nested structure where `eval_backend` is set to `"RAGEval"`. Note the v1.9.0 breaking changes where `model` is now `models` and `tasks` is now `task_names`.

```python
from evalscope.run import run_task

task_cfg = {
    "eval_backend": "RAGEval",
    "eval_config": {
        "tool": "mteb",
        "models": [
            {
                "model_name_or_path": "AI-ModelScope/m3e-base",
                "max_seq_length": 512,
                "model_kwargs": {"torch_dtype": "auto"},
                "encode_kwargs": {"batch_size": 128},
            }
        ],
        "eval": {
            "task_names": ["T2Retrieval"],
            "top_k": 10,
            "limits": 500,
            "overwrite_results": True
        },
    },
}
run_task(task_cfg=task_cfg)
```
Sources: [docs/en/user_guides/backend/rageval_backend/mteb.md:8-17](), [docs/en/user_guides/backend/rageval_backend/mteb.md:31-57]()

### Dependencies
RAGEval requires specific dependencies defined in `requirements/rag.txt`, notably `mteb>=2.7.0` and `ragas>=0.4.0`. Other requirements include `langchain`, `sentence-transformers`, and `unstructured` for document processing.

Sources: [requirements/rag.txt:1-15](), [docs/en/user_guides/backend/rageval_backend/mteb.md:13-14]()

---

# Page: Performance Testing System

# Performance Testing System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)

</details>



The EvalScope performance testing system (`evalscope.perf`) is a specialized subsystem for benchmarking inference service performance. It operates independently from capability evaluation and focuses exclusively on measuring throughput, latency, and resource utilization under load.

**System Characteristics:**
- **Asynchronous Generation**: Non-blocking request dispatching using `asyncio` [evalscope/perf/benchmark.py:1-166]().
- **Protocol Support**: Native support for OpenAI-compatible APIs (Chat, Embedding, Rerank), local `transformers`, and `vLLM` [evalscope/perf/arguments.py:53-57]().
- **Flexible Load Patterns**: Support for both closed-loop (concurrency-limited) and open-loop (rate-limited) arrival models [evalscope/perf/arguments.py:129-140]().
- **Metric Persistence**: Real-time collection with SQLite storage for granular post-hoc analysis [evalscope/perf/utils/db_util.py:56-74]().
- **SLA Auto-tuning**: Automatic search for the maximum load a system can handle while staying within specified latency or throughput bounds [evalscope/perf/arguments.py:164-190]().

**Entry Points:**
- **CLI**: `evalscope perf --model <model> --url <url> --parallel <n> --number <n>` [evalscope/perf/main.py:192-195]()
- **Python API**: `run_perf_benchmark(args)` [evalscope/perf/main.py:134-189]()

**Related Documentation:**
- [Performance Testing CLI](#6.1) — Complete parameter reference and plugin development.
- [Async Execution Engine](#6.2) — Request generation pipeline and concurrency control strategies.
- [Performance Metrics](#6.3) — Metric definitions (TTFT, TPOT, RPS, TPS) and SQLite storage schema.
- [Multi-Turn Performance Testing](#6.4) — Stateful conversation benchmarking and KV-cache hit rate measurement.

Sources: [evalscope/perf/main.py:134-189](), [evalscope/perf/arguments.py:53-190](), [evalscope/perf/benchmark.py:115-165]()

## System Architecture

The performance testing system uses an asynchronous producer-consumer pattern. It bridges "Natural Language Space" (prompts/datasets) to "Code Entity Space" through specialized plugins and execution strategies.

**Title: Performance Testing System Architecture**

```mermaid
graph TB
    subgraph "Entry & Config"
        CLI["evalscope perf CLI"]
        PyAPI["run_perf_benchmark()"]
        Args["Arguments Class"]
    end
    
    subgraph "Plugin Layer (Code Entities)"
        ApiRegistry["ApiRegistry"]
        DatasetRegistry["DatasetRegistry"]
        OpenaiPlugin["OpenaiPlugin"]
        DefaultApiPlugin["DefaultApiPlugin"]
    end
    
    subgraph "Execution Layer (Async Engine)"
        BenchFunc["run_benchmark()"]
        Strategy["ClosedLoopStrategy / OpenLoopStrategy"]
        HttpClient["AioHttpClient"]
        GetReqs["get_requests() Generator"]
    end
    
    subgraph "Analysis & Storage"
        MetricsTask["statistic_benchmark_metric()"]
        Accumulator["MetricsAccumulator"]
        SQLite["benchmark_data.db"]
        ReportGen["gen_perf_html_report()"]
    end
    
    CLI --> Args
    PyAPI --> Args
    Args --> BenchFunc
    
    BenchFunc --> ApiRegistry
    BenchFunc --> DatasetRegistry
    ApiRegistry --> OpenaiPlugin
    OpenaiPlugin -- "inherits" --> DefaultApiPlugin
    
    BenchFunc --> Strategy
    Strategy --> HttpClient
    Strategy --> GetReqs
    
    HttpClient --> MetricsTask
    MetricsTask --> Accumulator
    Accumulator --> SQLite
    SQLite --> ReportGen
```

Sources: [evalscope/perf/main.py:134-189](), [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/plugin/api/openai_api.py:18-19](), [evalscope/perf/benchmark.py:25-112]()

### Component Responsibilities

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `run_perf_benchmark` | [evalscope/perf/main.py:134-189]() | Orchestrates multi-run sweeps, initializes logging, and triggers HTML report generation. |
| `run_benchmark` | [evalscope/perf/benchmark.py:115-165]() | Executes a single performance run; manages the `AioHttpClient` lifecycle and metrics task. |
| `Arguments` | [evalscope/perf/arguments.py:42-263]() | Pydantic-based configuration; handles complex logic like `warmup_count` and `total_count` calculation. |
| `OpenaiPlugin` | [evalscope/perf/plugin/api/openai_api.py:19-85]() | Builds JSON payloads for OpenAI-compatible endpoints and handles `--tokenize-prompt` logic. |
| `get_requests` | [evalscope/perf/benchmark.py:25-112]() | Async generator that yields `(request_dict, is_warmup)` tuples from prompts or datasets. |
| `MetricsAccumulator` | [evalscope/perf/utils/benchmark_util.py:137-162]() | Aggregates real-time metrics (latency sums, token counts) during a benchmark run. |

Sources: [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/arguments.py:107-128](), [evalscope/perf/utils/benchmark_util.py:137-162]()

## Execution Strategies

The system supports two primary execution loops, selectable via the `--open-loop` flag. For details, see [Async Execution Engine](#6.2).

**Title: Request Dispatching Strategies**

```mermaid
graph LR
    subgraph "Closed-Loop (Default)"
        Sema["asyncio.Semaphore(parallel)"]
        CLStrategy["ClosedLoopStrategy"]
        Wait["Wait for Response"]
        Sema --> CLStrategy
        CLStrategy --> Wait
        Wait --> Sema
    end
    
    subgraph "Open-Loop (--open-loop)"
        Poisson["Poisson Arrival Schedule"]
        OLStrategy["OpenLoopStrategy (rate)"]
        Fire["Fire Request (No Waiting)"]
        Poisson --> OLStrategy
        OLStrategy --> Fire
    end
```

| Strategy | Parameter | Behavior | Use Case |
|----------|-----------|----------|----------|
| **Closed-Loop** | `--parallel` | Maintains a fixed number of in-flight requests using backpressure [evalscope/perf/arguments.py:91-93](). | Measuring service capacity and latency under saturated load. |
| **Open-Loop** | `--rate` | Dispatches requests at a scheduled rate (Poisson arrival) regardless of server state [evalscope/perf/arguments.py:129-140](). | Simulating realistic user traffic and measuring queuing delays. |

Sources: [evalscope/perf/arguments.py:129-140](), [evalscope/perf/benchmark.py:147-152](), [docs/en/user_guides/stress_test/parameters.md:43-51]()

## Performance Metrics

Metrics are captured in the `BenchmarkData` container for every request and persisted in SQLite. For details, see [Performance Metrics](#6.3).

### Core Performance Metrics
- **TTFT (Time to First Token)**: Latency from request start to the first response chunk [evalscope/perf/utils/benchmark_util.py:33]().
- **TPOT (Time Per Output Token)**: Average generation time per token, calculated as `(latency - ttft) / (output_len - 1)` [evalscope/perf/utils/benchmark_util.py:96-99]().
- **RPS (Requests Per Second)**: Throughput of successful requests over the test duration [evalscope/perf/utils/benchmark_util.py:158-159]().
- **TPS (Tokens Per Second)**: Global token generation rate (Output Throughput) [evalscope/perf/utils/benchmark_util.py:160]().

Sources: [evalscope/perf/utils/benchmark_util.py:16-117](), [evalscope/perf/utils/db_util.py:23-37]()

## Multi-Turn Testing System

The system includes a specialized `run_multi_turn_benchmark` that maintains conversation state across multiple turns.

- **Stateful Execution**: Context is automatically updated with model responses for subsequent turns [evalscope/perf/main.py:57-60]().
- **Dataset Integration**: Supports replaying realistic conversation datasets like `ShareGPT` or `SWE-smith` via `dataset-args` [docs/zh/user_guides/stress_test/parameters.md:93]().
- **KV-Cache Analysis**: Measures `real_cached_tokens` reported by the server to calculate prefix cache hit rates [evalscope/perf/utils/benchmark_util.py:48-56]().

For implementation details, see [Multi-Turn Performance Testing](#6.4).

Sources: [evalscope/perf/main.py:57-60](), [evalscope/perf/utils/benchmark_util.py:45-70]()

## Local Model Support

EvalScope can benchmark models locally by launching a background API server thread.

- **`--api local`**: Uses `transformers` to host the model [evalscope/perf/arguments.py:53-57]().
- **`--api local_vllm`**: Uses `vLLM` for high-throughput local inference [evalscope/perf/arguments.py:53-57]().

The server is started via `start_app` before the benchmark begins [evalscope/perf/main.py:166-170]().

Sources: [evalscope/perf/main.py:166-170](), [docs/en/user_guides/stress_test/examples.md:3-27]()

---

# Page: Performance Testing CLI

# Performance Testing CLI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/custom_api.py](evalscope/perf/plugin/api/custom_api.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/api/openai_embedding_api.py](evalscope/perf/plugin/api/openai_embedding_api.py)
- [evalscope/perf/plugin/api/openai_rerank_api.py](evalscope/perf/plugin/api/openai_rerank_api.py)
- [evalscope/perf/plugin/api/openai_responses_api.py](evalscope/perf/plugin/api/openai_responses_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/handler.py](evalscope/perf/utils/handler.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [requirements/perf.txt](requirements/perf.txt)

</details>



The `evalscope perf` command provides a high-performance, asynchronous command-line interface for stress testing and benchmarking language model inference services. It evaluates throughput, latency, and reliability characteristics across various API protocols and workload patterns, supporting both closed-loop and open-loop execution strategies.

## Overview

The performance testing system is designed for technical evaluation of inference backends (like vLLM, SGLang, or LMDeploy) and API services. Key capabilities include:

- **Protocol Support**: OpenAI-compatible Chat/Completions, official Responses API, Embedding, and Rerank APIs. [evalscope/perf/arguments.py:53-57]()
- **In-Process Inference**: Support for local `transformers` and `vllm` backends without external servers. [evalscope/perf/arguments.py:56-57]()
- **Workload Generation**: Built-in datasets (OpenQA, LongAlpaca), custom file-based prompts, and deterministic random token generation. [evalscope/perf/plugin/datasets/base.py:34-160]()
- **Advanced Load Control**: 
    - **Closed-loop**: Fixed concurrency with backpressure. [docs/en/user_guides/stress_test/parameters.md:43-51]()
    - **Open-loop**: Poisson arrival process to simulate realistic traffic. [evalscope/perf/arguments.py:129-140]()
    - **SLA Auto-tuning**: Automatic search for the maximum load (concurrency or rate) that satisfies specific latency/throughput constraints. [evalscope/perf/arguments.py:163-192]()
- **Multi-turn Replay**: Stateful conversation benchmarking with support for tool-call latencies and KV-cache hit rate measurement. [evalscope/perf/utils/benchmark_util.py:45-70]()

**Sources:** [evalscope/perf/arguments.py:15-140](), [evalscope/perf/main.py:28-83]()

## Command Structure

### Basic Syntax
```bash
evalscope perf \
  --model <model_name> \
  --api <api_type> \
  --url <endpoint_url> \
  --parallel <concurrency> \
  --number <request_count> \
  --dataset <dataset_type> \
  [additional_options]
```

### Argument Processing Flow
The system uses a centralized `Arguments` dataclass to manage configuration. It handles parameter validation, normalization, and calculates derived values like `warmup_count`. [evalscope/perf/arguments.py:107-119]()

**Diagram: CLI Initialization and Argument Flow**
```mermaid
graph TB
    CLI["evalscope perf<br/>(CLI command)"]
    ParseArgs["parse_args()<br/>evalscope/perf/arguments.py"]
    ArgsNamespace["argparse.Namespace"]
    ArgsClass["Arguments.from_args()"]
    ArgsDataclass["Arguments dataclass<br/>evalscope/perf/arguments.py"]
    PostInit["__post_init__()<br/>Validation & URL formatting"]
    RunPerf["run_perf_benchmark(args)<br/>evalscope/perf/main.py"]
    
    CLI --> ParseArgs
    ParseArgs --> ArgsNamespace
    ArgsNamespace --> ArgsClass
    ArgsClass --> ArgsDataclass
    ArgsDataclass --> PostInit
    PostInit --> RunPerf
```

The `Arguments` class at [evalscope/perf/arguments.py:42-208]() handles parameter validation. For instance, it automatically appends the correct endpoint suffix to the base URL based on the `api` type using `_OPENAI_API_ENDPOINT_MAP`. [evalscope/perf/arguments.py:15-24]()

**Sources:** [evalscope/perf/arguments.py:42-246](), [evalscope/perf/main.py:134-157]()

## Execution Strategies

The system supports two primary execution loops, selected in `run_benchmark`. [evalscope/perf/benchmark.py:147-150]()

### 1. Closed-Loop Strategy (Default)
In this mode, workers dispatch requests and wait for a response before sending the next one. The number of in-flight HTTP requests is capped by `--parallel`. [docs/en/user_guides/stress_test/parameters.md:34]() It uses a semaphore-based backpressure mechanism implemented in `ClosedLoopStrategy`. [evalscope/perf/benchmark.py:150]()

### 2. Open-Loop Strategy
Enabled via `--open-loop`, requests arrive according to a Poisson process at a target `--rate` (req/s), independent of server processing speed. [evalscope/perf/arguments.py:129-140]() This is handled by `OpenLoopStrategy`. [evalscope/perf/benchmark.py:148]()

| Feature | Closed-loop | Open-loop (`--open-loop`) |
| :--- | :--- | :--- |
| **Control Variable** | `--parallel` (Max in-flight) | `--rate` (Arrival frequency) |
| **Arrival Pattern** | Dependent on service time | Independent (Poisson arrival) |
| **Backpressure** | Yes (Semaphore-based) | No (Dispatch continues until `--number`) |
| **Use Case** | Stress testing peak capacity | Latency-throughput curve scanning |

**Sources:** [evalscope/perf/arguments.py:129-140](), [evalscope/perf/benchmark.py:117-152](), [docs/en/user_guides/stress_test/parameters.md:43-51]()

## Dataset Plugin System

The system uses a registry-based plugin architecture for generating request payloads. All plugins inherit from `DatasetPluginBase`. [evalscope/perf/plugin/datasets/base.py:34]()

**Diagram: Dataset Plugin Hierarchy**
```mermaid
graph TD
    subgraph "DatasetRegistry"
        R["register_dataset()"]
    end
    
    subgraph "Text Plugins"
        RD["RandomDatasetPlugin<br/>evalscope/perf/plugin/datasets/random_dataset.py"]
        QA["OpenqaDatasetPlugin"]
        LA["LongAlpacaDatasetPlugin"]
    end
    
    subgraph "Multimodal Plugins"
        RVL["RandomVlDatasetPlugin<br/>evalscope/perf/plugin/datasets/random_vl_dataset.py"]
    end
    
    subgraph "Embedding/Rerank Plugins"
        ED["EmbeddingDatasetPlugin"]
        RE["RandomRerankPlugin"]
    end

    R --> RD
    R --> RVL
    R --> ED
```

### Key Dataset Features
- **Random Token Generation**: `RandomDatasetPlugin` generates deterministic random token sequences. If `--tokenize-prompt` is set, it yields raw token IDs directly to bypass server-side re-tokenization. [evalscope/perf/plugin/api/openai_api.py:55-58]()
- **Prompt Filtering**: Plugins use `check_prompt_length()` to ensure inputs fall within the `[min_prompt_length, max_prompt_length]` window. [evalscope/perf/plugin/datasets/base.py:135-160]()
- **Warmup Support**: `get_requests()` marks the first `warmup_count` requests as `is_warmup=True`, which are excluded from performance metrics. [evalscope/perf/benchmark.py:25-40]()

**Sources:** [evalscope/perf/plugin/datasets/random_dataset.py:14-107](), [evalscope/perf/plugin/datasets/base.py:34-160](), [evalscope/perf/benchmark.py:25-96]()

## API Plugin System

API plugins abstract differences between service providers. They are registered in `ApiRegistry` and selected via the `--api` argument. [evalscope/perf/benchmark.py:130-131]()

| API Type | Plugin Class | Supported Endpoints |
| :--- | :--- | :--- |
| `openai` | `OpenaiPlugin` | `/v1/chat/completions`, `/v1/completions` |
| `openai_embedding` | `OpenaiEmbeddingPlugin` | `/v1/embeddings` |
| `openai_rerank` | `OpenaiRerankPlugin` | `/v1/reranks` |
| `local_vllm` | `OpenaiPlugin` | In-process vLLM engine |

The `OpenaiPlugin` handles converting messages to token IDs when using `--tokenize-prompt` [evalscope/perf/plugin/api/openai_api.py:87-116]() and composing the JSON payload with parameters like `temperature` and `max_tokens`. [evalscope/perf/plugin/api/openai_api.py:118-160]()

**Sources:** [evalscope/perf/plugin/api/openai_api.py:18-160](), [evalscope/perf/benchmark.py:130-133]()

## Metrics and Data Flow

The system captures granular timing data for each request in the `BenchmarkData` container. [evalscope/perf/utils/benchmark_util.py:16]()

### Data Collection Lifecycle
1. **Request Generation**: `get_requests()` generates `(request_dict, is_warmup)`. [evalscope/perf/benchmark.py:25]()
2. **HTTP Client**: `AioHttpClient` records `start_time`, `chunk_times`, and `completed_time`. [evalscope/perf/utils/benchmark_util.py:23-29]()
3. **Finalization**: `BenchmarkData.finalize()` computes `query_latency`, `first_chunk_latency` (TTFT), and `time_per_output_token` (TPOT). [evalscope/perf/utils/benchmark_util.py:85-117]()
4. **Aggregation**: `MetricsAccumulator` maintains running sums and lists of latencies. [evalscope/perf/utils/benchmark_util.py:137-162]()
5. **Persistence**: Data is inserted into a SQLite table `result` via `insert_benchmark_data()`. [evalscope/perf/utils/db_util.py:76-113]()

### Percentile Analysis
`get_percentile_results()` queries the SQLite database to compute distribution metrics (P50, P90, P99) for Latency, TTFT, ITL, and TPOT. [evalscope/perf/utils/db_util.py:165-225]()

**Sources:** [evalscope/perf/utils/benchmark_util.py:16-162](), [evalscope/perf/utils/db_util.py:76-225](), [evalscope/perf/benchmark.py:144-157]()

## SLA Auto-tuning

The `--sla-auto-tune` flag enables an automated search for the maximum sustainable load. [evalscope/perf/arguments.py:164]()

- **Tuning Variable**: Can tune `parallel` (concurrency) or `rate` (RPS). [evalscope/perf/arguments.py:167-168]()
- **Constraints**: Specified via `--sla-params` using JSON (e.g., `[{"avg_ttft": "<=0.5"}]`). [docs/en/user_guides/stress_test/parameters.md:59]()
- **Process**: The system runs iterations controlled by `run_sla_auto_tune` to find the upper bound where constraints are still met. [evalscope/perf/main.py:158-160]()

**Sources:** [evalscope/perf/arguments.py:164-192](), [evalscope/perf/main.py:158-160](), [docs/en/user_guides/stress_test/parameters.md:53-64]()

---

# Page: Async Execution Engine

# Async Execution Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/benchmarks/humaneval/humaneval_adapter.py](evalscope/benchmarks/humaneval/humaneval_adapter.py)
- [evalscope/benchmarks/humaneval/utils.py](evalscope/benchmarks/humaneval/utils.py)
- [evalscope/benchmarks/live_code_bench/evaluate_utils.py](evalscope/benchmarks/live_code_bench/evaluate_utils.py)
- [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py](evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py)
- [evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py](evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py)
- [evalscope/benchmarks/live_code_bench/testing_util.py](evalscope/benchmarks/live_code_bench/testing_util.py)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/core/strategies/base.py](evalscope/perf/core/strategies/base.py)
- [evalscope/perf/core/strategies/closed_loop.py](evalscope/perf/core/strategies/closed_loop.py)
- [evalscope/perf/core/strategies/open_loop.py](evalscope/perf/core/strategies/open_loop.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/default_api.py](evalscope/perf/plugin/api/default_api.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [tests/benchmark/test_code_execution_timeouts.py](tests/benchmark/test_code_execution_timeouts.py)
- [tests/perf/test_perf_streaming.py](tests/perf/test_perf_streaming.py)

</details>



## Purpose and Scope

The Async Execution Engine is the core concurrent request processing system within EvalScope's performance benchmarking subsystem. It implements a sophisticated producer-consumer pattern to send HTTP requests concurrently while maintaining memory safety and applying backpressure to prevent resource exhaustion.

This document covers the internal architecture of the async execution engine, including request generation, concurrency control mechanisms, and metric collection. It specifically details the implementation of closed-loop and open-loop strategies, which define how requests are dispatched relative to server responses.

---

## System Architecture

The async execution engine implements a **producer-consumer pattern** orchestrated by the `run_benchmark` function [evalscope/perf/benchmark.py:115-129](). The system is divided into three distinct phases:

1.  **Request Generation**: An async generator `get_requests` produces request dictionaries based on datasets or prompts [evalscope/perf/benchmark.py:25-31]().
2.  **Request Dispatching (Strategies)**: Logic implemented in `OpenLoopStrategy` or `ClosedLoopStrategy` determines when to fire requests [evalscope/perf/benchmark.py:147-152]().
3.  **Metric Collection**: A consumer task `statistic_benchmark_metric` processes results and updates metrics in real-time [evalscope/perf/benchmark.py:144-144]().

### High-Level Flow Diagram

```mermaid
graph TB
    subgraph "Producer: Request Generation"
        GetRequests["get_requests()<br/>(async generator)"]
        DatasetRegistry["DatasetRegistry<br/>get_class()"]
        ApiPlugin["ApiPluginBase<br/>build_request()"]
        
        DatasetRegistry --> GetRequests
        ApiPlugin --> GetRequests
    end
    
    subgraph "Execution Engine (Strategies)"
        StrategyChoice{"args.open_loop?"}
        ClosedLoop["ClosedLoopStrategy<br/>(Semaphore-based)"]
        OpenLoop["OpenLoopStrategy<br/>(Poisson-arrival)"]
        
        StrategyChoice -->|"False"| ClosedLoop
        StrategyChoice -->|"True"| OpenLoop
    end
    
    subgraph "Async HTTP Client"
        AioHttpClient["AioHttpClient<br/>post()"]
        AioSession["aiohttp.ClientSession"]
        DefaultApiPlugin["DefaultApiPlugin<br/>process_request()"]
        
        AioHttpClient --> DefaultApiPlugin
        DefaultApiPlugin --> AioSession
    end
    
    subgraph "Consumer: Metrics & Storage"
        StatisticTask["statistic_benchmark_metric()"]
        MetricsAccumulator["MetricsAccumulator<br/>update()"]
        SQLiteDB["SQLite Database<br/>insert_benchmark_data()"]
        
        StatisticTask --> MetricsAccumulator
        StatisticTask --> SQLiteDB
    end
    
    GetRequests --> StrategyChoice
    ClosedLoop --> AioHttpClient
    OpenLoop --> AioHttpClient
    AioHttpClient -->|"BenchmarkData"| StatisticTask
```

**Sources:** [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/core/http_client.py:1-25](), [evalscope/perf/plugin/api/default_api.py:102-115](), [evalscope/perf/utils/benchmark_util.py:137-142]()

---

## Request Generation Pipeline

The `get_requests` generator is responsible for preparing payloads before they enter the dispatch queue. It handles warmup logic and request sourcing.

### Warmup Logic
The engine supports a warmup phase where the first `warmup_count` requests are marked with `is_warmup=True` [evalscope/perf/benchmark.py:32-33](). These requests are sent using the same concurrency/rate settings as the benchmark but are excluded from final performance metrics [evalscope/perf/utils/benchmark_util.py:77-78](). The resolved count is calculated based on `warmup_num` which can be an absolute integer or a ratio of the total requests [evalscope/perf/arguments.py:107-119]().

### Request Sourcing
*   **Prompt Mode**: Repeats a single prompt specified via `--prompt` [evalscope/perf/benchmark.py:41-47]().
*   **Dataset Mode**: Cycles through a dataset provided via `--dataset` until `total_count` is reached [evalscope/perf/benchmark.py:49-98](). It supports parallel generation for CPU-bound tasks [evalscope/perf/benchmark.py:63-68]().
*   **Dataset Offset**: To prevent KV-cache hits from identical prompts across multiple runs, the `dataset_offset` is auto-advanced after each benchmark in a sweep [evalscope/perf/main.py:121-123]().

**Sources:** [evalscope/perf/benchmark.py:25-111](), [evalscope/perf/arguments.py:107-128](), [evalscope/perf/main.py:121-123]()

---

## Dispatch Strategies

The engine supports two primary execution strategies that govern how requests are released to the network.

### 1. Closed-Loop Strategy (Default)
In this mode, concurrency is strictly controlled by a semaphore. A fixed number of "workers" (defined by `--parallel`) send requests. Each worker waits for a response before picking up the next request from the generator [evalscope/perf/arguments.py:91-92]().

*   **Backpressure**: Applied via an `asyncio.Queue` with `maxsize` proportional to parallelism [evalscope/perf/benchmark.py:138-138]().
*   **Use Case**: Measuring service latency and throughput under controlled concurrent load [docs/en/user_guides/stress_test/parameters.md:43-51]().

### 2. Open-Loop Strategy
Enabled via `--open-loop`, this strategy simulates realistic traffic where request arrival is independent of service time [evalscope/perf/arguments.py:129-141]().

*   **Poisson Arrival**: Requests are dispatched according to an exponential distribution with mean `1/rate` [docs/en/user_guides/stress_test/parameters.md:34-34]().
*   **Unbounded Concurrency**: The `--parallel` argument is ignored; concurrency is effectively infinite as requests are fired on schedule regardless of whether previous ones finished [docs/en/user_guides/stress_test/parameters.md:49-49]().
*   **Soft Exit**: If `--duration` is set, the dispatcher stops scheduling new requests once the deadline is reached, but allows in-flight requests to complete [evalscope/perf/arguments.py:145-161]().

**Sources:** [evalscope/perf/benchmark.py:135-152](), [docs/en/user_guides/stress_test/parameters.md:38-51](), [evalscope/perf/arguments.py:129-161]()

---

## Concurrency and Parallelism Implementation

The engine uses `asyncio` to manage high-concurrency I/O. Key code entities and their roles are mapped below.

### Code Entity Space Mapping

| System Concept | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Request Dispatcher** | `ClosedLoopStrategy` | Orchestrates requests based on `args.parallel` [evalscope/perf/benchmark.py:150]() |
| **Rate Limiter** | `OpenLoopStrategy` | Implements Poisson arrival logic using `args.rate` [evalscope/perf/benchmark.py:148]() |
| **HTTP Client** | `AioHttpClient` | Async client for making requests [evalscope/perf/benchmark.py:142]() |
| **Queue Control** | `queue_size_multiplier` | Configures max scheduled tasks in closed-loop [evalscope/perf/benchmark.py:138]() |
| **Data Buffer** | `asyncio.Queue` | Shared queue between strategy and metrics task [evalscope/perf/benchmark.py:135-138]() |

### Request Dispatch Logic (Natural Language to Code)

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd["'Run with 10 parallel workers'"]
        RateLimit["'Send 5 requests per second'"]
    end

    subgraph "Code Entity Space"
        Args["Arguments.parallel<br/>Arguments.rate"]
        Queue["asyncio.Queue"]
        Strategy["Strategy.run()"]
        MainLoop["run_one_benchmark()"]
    end

    UserCmd -.->|"parsed by"| Args
    RateLimit -.->|"parsed by"| Args
    Args -->|"configures"| Queue
    MainLoop --> Strategy
    Strategy -->|"dispatches"| Queue
```

**Sources:** [evalscope/perf/arguments.py:88-95](), [evalscope/perf/benchmark.py:135-152](), [evalscope/perf/main.py:28-64]()

---

## Metric Collection and Persistence

As requests complete, the consumer task `statistic_benchmark_metric` aggregates data and persists it to a SQLite database.

### Data Flow

1.  **Response Parsing**: The `ApiPlugin` implementation (e.g., `OpenaiPlugin`) parses raw response messages to derive token counts [evalscope/perf/utils/benchmark_util.py:91-94]().
2.  **Metric Finalization**: `BenchmarkData.finalize()` computes derived timing metrics like TPOT (Time per Output Token) and inter-chunk latencies [evalscope/perf/utils/benchmark_util.py:85-117]().
3.  **Persistence**: `insert_benchmark_data` saves the completed `BenchmarkData` into the `result` table [evalscope/perf/utils/db_util.py:76-114]().

### Storage Schema

| Column Name | Type | Source |
| :--- | :--- | :--- |
| `request` | TEXT | `DatabaseColumns.REQUEST` [evalscope/perf/utils/db_util.py:59]() |
| `latency` | REAL | `DatabaseColumns.LATENCY` [evalscope/perf/utils/db_util.py:65]() |
| `first_chunk_latency` | REAL | `DatabaseColumns.FIRST_CHUNK_LATENCY` [evalscope/perf/utils/db_util.py:66]() |
| `prompt_tokens` | INTEGER | `DatabaseColumns.PROMPT_TOKENS` [evalscope/perf/utils/db_util.py:67]() |
| `completion_tokens` | INTEGER | `DatabaseColumns.COMPLETION_TOKENS` [evalscope/perf/utils/db_util.py:68]() |

**Sources:** [evalscope/perf/utils/db_util.py:56-114](), [evalscope/perf/utils/benchmark_util.py:85-117](), [evalscope/perf/core/metrics_consumer.py:1-10]()

---

## Execution Engine Summary

| Feature | Closed-Loop | Open-Loop |
| :--- | :--- | :--- |
| **Primary Variable** | `--parallel` (Concurrency) | `--rate` (Arrival Rate) |
| **Arrival Process** | Reactive (wait for response) | Proactive (Poisson schedule) |
| **Backpressure** | Yes (Queue size limits) | No (Unbounded) |
| **Multi-run Support** | Sweep over `--parallel` list | Sweep over `--rate` list |
| **Metric Focus** | Max throughput @ latency | Latency-throughput curve |

**Sources:** [docs/en/user_guides/stress_test/parameters.md:43-51](), [evalscope/perf/arguments.py:129-141](), [evalscope/perf/main.py:86-131]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/en/user_guides/stress_test/sla_auto_tune.md](docs/en/user_guides/stress_test/sla_auto_tune.md)
- [docs/en/user_guides/stress_test/speed_benchmark.md](docs/en/user_guides/stress_test/speed_benchmark.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [docs/zh/user_guides/stress_test/sla_auto_tune.md](docs/zh/user_guides/stress_test/sla_auto_tune.md)
- [docs/zh/user_guides/stress_test/speed_benchmark.md](docs/zh/user_guides/stress_test/speed_benchmark.md)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/sla/__init__.py](evalscope/perf/sla/__init__.py)
- [evalscope/perf/sla/sla_criterion.py](evalscope/perf/sla/sla_criterion.py)
- [evalscope/perf/sla/sla_run.py](evalscope/perf/sla/sla_run.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/report/generate_report.py](evalscope/perf/utils/report/generate_report.py)
- [evalscope/perf/utils/report/perf_charts.py](evalscope/perf/utils/report/perf_charts.py)
- [evalscope/perf/utils/report/perf_data.py](evalscope/perf/utils/report/perf_data.py)
- [evalscope/perf/utils/report/summary.py](evalscope/perf/utils/report/summary.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [evalscope/report/template/js/i18n_perf.js](evalscope/report/template/js/i18n_perf.js)
- [evalscope/service/perf_archive.py](evalscope/service/perf_archive.py)
- [evalscope/web/src/App.tsx](evalscope/web/src/App.tsx)
- [evalscope/web/src/api/perf.ts](evalscope/web/src/api/perf.ts)

</details>



This page covers the comprehensive metrics collection, storage, and analysis capabilities of EvalScope's performance benchmarking system. It details how performance data is captured during stress testing, stored in databases, and analyzed to provide actionable insights about model performance characteristics, including TTFT, TPOT, RPS, and TPS.

## Metrics Collection Architecture

The performance testing framework employs a multi-layered metrics collection system that captures detailed timing and throughput data for each request while maintaining real-time aggregated statistics.

### Data Flow Architecture

```mermaid
graph TB
    subgraph "Request Execution"
        AioHttpClient["AioHttpClient"]
        BenchmarkData["BenchmarkData"]
        Queue["asyncio.Queue"]
    end
    
    subgraph "Metrics Processing"
        StatisticTask["statistic_benchmark_metric()"]
        MetricsAccumulator["MetricsAccumulator"]
        Finalize["BenchmarkData.finalize()"]
    end
    
    subgraph "Storage Layer"
        SQLiteDB["benchmark_data.db"]
        CreateTable["create_result_table()"]
        InsertData["insert_benchmark_data()"]
    end
    
    subgraph "Analysis Layer"
        PercentileAnalysis["get_percentile_results()"]
        SummaryResult["summary_result()"]
        JSONOutput["benchmark_summary.json<br/>benchmark_percentile.json"]
    end
    
    subgraph "Visualization"
        Visualizer["init_visualizer()"]
        RichDisplay["print_summary()"]
        HTMLReport["gen_perf_html_report()"]
    end
    
    AioHttpClient -->|"populates timing"| BenchmarkData
    BenchmarkData --> Queue
    Queue --> StatisticTask
    StatisticTask -->|"calls"| Finalize
    Finalize -->|"updates"| MetricsAccumulator
    StatisticTask -->|"calls"| CreateTable
    StatisticTask -->|"calls"| InsertData
    InsertData --> SQLiteDB
    SQLiteDB --> PercentileAnalysis
    MetricsAccumulator --> SummaryResult
    PercentileAnalysis --> SummaryResult
    SummaryResult --> JSONOutput
    SummaryResult --> RichDisplay
    SummaryResult --> HTMLReport
    Visualizer -->|"streams logs"| MetricsAccumulator
```

Sources: [evalscope/perf/benchmark.py:142-158](), [evalscope/perf/utils/benchmark_util.py:137-142](), [evalscope/perf/utils/db_util.py:56-73](), [evalscope/perf/utils/db_util.py:76-113]()

### Core Data Entities

The system uses two primary classes for metrics lifecycle management:

1.  **`BenchmarkData`**: A data container for a single request/response cycle. It is populated incrementally by the `AioHttpClient`. Raw timestamps are recorded, and the `finalize()` method is called to derive specific timing and token metrics using the `ApiPlugin` [evalscope/perf/utils/benchmark_util.py:16-84]().
2.  **`MetricsAccumulator`**: A stateful accumulator updated after every request. It maintains running sums (e.g., `total_latency`, `total_prompt_tokens`) and handles global state like concurrency and request rates [evalscope/perf/utils/benchmark_util.py:137-162]().

Sources: [evalscope/perf/utils/benchmark_util.py:16-162]()

## Core Performance Metrics

EvalScope captures comprehensive metrics categorized into timing, throughput, and resource utilization.

### Timing Metrics

| Metric | Code Symbol | Description | Calculation |
| :--- | :--- | :--- | :--- |
| **TTFT** | `first_chunk_latency` | Time to First Token. Only available in `--stream` mode | `first_chunk_time - start_time` [evalscope/perf/utils/benchmark_util.py:33]() |
| **ITL** | `inter_chunk_latency` | Inter-Token Latency. Time between consecutive chunks | `chunk_times[i] - chunk_times[i-1]` [evalscope/perf/utils/benchmark_util.py:35]() |
| **TPOT** | `time_per_output_token` | Average time per output token (excluding TTFT) | `(latency - ttft) / (completion_tokens - 1)` [evalscope/perf/utils/benchmark_util.py:97-99]() |
| **Latency** | `query_latency` | End-to-end request latency | `completed_time - start_time` [evalscope/perf/utils/benchmark_util.py:32]() |

Sources: [evalscope/perf/utils/benchmark_util.py:32-35](), [evalscope/perf/utils/benchmark_util.py:97-99](), [docs/en/user_guides/stress_test/quick_start.md:152-162]()

### Throughput and Token Metrics

*   **RPS (Requests Per Second)**: Calculated as `n_success / wall_time`.
*   **TPS (Tokens Per Second)**:
    *   **Output Throughput**: `total_completion_tokens / wall_time`.
    *   **Total Throughput**: `(total_prompt_tokens + total_completion_tokens) / wall_time`.
*   **Prompt/Completion Tokens**: Parsed from the API response via `api_plugin.parse_responses()` [evalscope/perf/utils/benchmark_util.py:91-94]().
*   **Success Rate**: The ratio of successful requests to total requests [evalscope/perf/utils/benchmark_util.py:149-150]().

Sources: [evalscope/perf/utils/benchmark_util.py:175-185](), [docs/en/user_guides/stress_test/quick_start.md:111-130]()

### Speculative Decoding Metrics

The system calculates metrics specifically for speculative decoding performance:
*   **Decoded Tok/Iter**: `decoded_tokens_per_iter`. Approximates the speculative decoding acceptance length $L$.
*   **Formula**: `(completion_tokens - 1) / (n_chunks - 1)` where `n_chunks` is derived from chunk timestamps or inter-chunk latencies [evalscope/perf/utils/benchmark_util.py:115-116]().

Sources: [evalscope/perf/utils/benchmark_util.py:81-83](), [evalscope/perf/utils/benchmark_util.py:115-116](), [docs/zh/user_guides/stress_test/quick_start.md:180-186]()

## Database Storage System

### SQLite Schema

Performance data is persisted in a SQLite database named `benchmark_data.db`. The `result` table stores granular data for every request [evalscope/perf/utils/db_util.py:56-73]().

| Column | Code Identifier | Type | Description |
| :--- | :--- | :--- | :--- |
| `request` | `DatabaseColumns.REQUEST` | TEXT | JSON-serialized request body |
| `start_time` | `DatabaseColumns.START_TIME` | REAL | Epoch timestamp of request start |
| `latency` | `DatabaseColumns.LATENCY` | REAL | Total latency in seconds |
| `first_chunk_latency` | `DatabaseColumns.FIRST_CHUNK_LATENCY` | REAL | TTFT in seconds |
| `inter_token_latencies` | `DatabaseColumns.INTER_TOKEN_LATENCIES`| TEXT | JSON list of inter-chunk intervals |
| `prompt_tokens` | `DatabaseColumns.PROMPT_TOKENS` | INTEGER | Input token count |
| `completion_tokens` | `DatabaseColumns.COMPLETION_TOKENS` | INTEGER | Output token count |
| `success` | `DatabaseColumns.SUCCESS` | INTEGER | Boolean flag (1 for success, 0 for failure) |

Sources: [evalscope/perf/utils/db_util.py:23-37](), [evalscope/perf/utils/db_util.py:56-73]()

### Commit Strategy

To minimize I/O overhead during high-concurrency testing, the `statistic_benchmark_metric` function buffers results. The `db_commit_interval` argument (default: 1000) controls how many rows are collected before a database commit is triggered [evalscope/perf/arguments.py:218-219]().

Sources: [evalscope/perf/arguments.py:218-219]()

## Analysis and Reporting

### Percentile Calculation

Percentiles (P50, P90, P99, etc.) are calculated by sorting the collected metrics and selecting the value at the corresponding rank [evalscope/perf/utils/db_util.py:141-162](). The `get_percentile_results` function queries the SQLite DB to compute these distributions for latency, TTFT, TPOT, and throughput [evalscope/perf/utils/db_util.py:165-231]().

Sources: [evalscope/perf/utils/db_util.py:141-162](), [evalscope/perf/utils/db_util.py:165-231]()

### SLA Auto-tuning

The SLA (Service Level Agreement) system allows for automatic search of the maximum `parallel` or `rate` that satisfies specific constraints.

```mermaid
graph TD
    subgraph "SLA Tuning Loop"
        Start["run_sla_auto_tune()"]
        CheckSLA["SLACriterion.is_satisfied()"]
        Adjust["Binary Search / Step Adjustment"]
        RunBench["run_one_benchmark()"]
    end

    Start --> RunBench
    RunBench --> CheckSLA
    CheckSLA -->|Satisfied| Adjust
    CheckSLA -->|Violated| Adjust
    Adjust -->|Next Value| RunBench
    Adjust -->|Converged| End["Final Optimized Value"]
```

*   **SLA Parameters**: Defined via `--sla-params`, e.g., `'[{"p99_latency": "<=2.0"}]'`. Supported metrics include `avg_latency`, `p99_ttft`, `rps`, `tps`, etc [evalscope/perf/arguments.py:170-171](), [docs/en/user_guides/stress_test/parameters.md:59]().
*   **SLA Variables**: Supports tuning `parallel` or `rate` [evalscope/perf/arguments.py:167-168]().
*   **Averaging**: The `sla_num_runs` parameter ensures stability by averaging metrics across multiple runs for each configuration [evalscope/perf/arguments.py:173-174]().

Sources: [evalscope/perf/arguments.py:164-190](), [evalscope/perf/main.py:158-160](), [docs/en/user_guides/stress_test/sla_auto_tune.md]()

### Multi-Turn Specific Metrics

When `--multi-turn` is enabled, the system collects additional context-aware metrics:
*   **Turns/Req**: `total_input_turns / n_success`. Average number of history turns carried in requests [evalscope/perf/utils/benchmark_util.py:46-47]().
*   **Cache Hit Rate**: `total_cached_tokens / total_prompt_tokens`. Estimated percentage of input tokens that are part of the historical context (prefix caching potential) [evalscope/perf/utils/benchmark_util.py:48-56]().
*   **Trace Summary**: Aggregated metrics at the conversation (trace) level rather than individual request level [evalscope/perf/utils/db_util.py:15]().

Sources: [evalscope/perf/utils/benchmark_util.py:45-75](), [evalscope/perf/main.py:57-64](), [docs/zh/user_guides/stress_test/quick_start.md:169-179]()

---

# Page: Multi-Turn Performance Testing

# Multi-Turn Performance Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/multi_turn.md](docs/en/user_guides/stress_test/multi_turn.md)
- [docs/zh/user_guides/stress_test/multi_turn.md](docs/zh/user_guides/stress_test/multi_turn.md)
- [evalscope/perf/core/strategies/multi_turn.py](evalscope/perf/core/strategies/multi_turn.py)
- [evalscope/perf/multi_turn_args.py](evalscope/perf/multi_turn_args.py)
- [evalscope/perf/plugin/datasets/base.py](evalscope/perf/plugin/datasets/base.py)
- [evalscope/perf/plugin/datasets/dataset_args.py](evalscope/perf/plugin/datasets/dataset_args.py)
- [evalscope/perf/plugin/datasets/line_by_line.py](evalscope/perf/plugin/datasets/line_by_line.py)
- [evalscope/perf/plugin/datasets/longalpaca.py](evalscope/perf/plugin/datasets/longalpaca.py)
- [evalscope/perf/plugin/datasets/multi_turn.py](evalscope/perf/plugin/datasets/multi_turn.py)
- [evalscope/perf/plugin/datasets/openqa.py](evalscope/perf/plugin/datasets/openqa.py)
- [evalscope/perf/plugin/datasets/random_dataset.py](evalscope/perf/plugin/datasets/random_dataset.py)
- [evalscope/perf/plugin/datasets/random_vl_dataset.py](evalscope/perf/plugin/datasets/random_vl_dataset.py)
- [evalscope/perf/plugin/datasets/share_gpt.py](evalscope/perf/plugin/datasets/share_gpt.py)
- [evalscope/perf/plugin/datasets/swe_smith.py](evalscope/perf/plugin/datasets/swe_smith.py)
- [evalscope/perf/plugin/datasets/utils.py](evalscope/perf/plugin/datasets/utils.py)
- [evalscope/perf/utils/worker_util.py](evalscope/perf/utils/worker_util.py)
- [examples/perf/benchmark_random_request_generation.py](examples/perf/benchmark_random_request_generation.py)
- [examples/perf/build_swe_smith_dataset.py](examples/perf/build_swe_smith_dataset.py)

</details>



Multi-turn performance testing evaluates model services under realistic, stateful interaction scenarios. Unlike standard single-turn benchmarks, the multi-turn mode maintains a conversation history where the model's **actual replies** are appended to the context for subsequent turns. This allows for precise measurement of latency, throughput, and KV-cache utilization as the context window grows over time.

## Architecture and Data Flow

The multi-turn testing system is built upon the `MultiTurnStrategy` [evalscope/perf/core/strategies/multi_turn.py:18-35](), which orchestrates concurrent workers to process sequential conversations.

### Execution Lifecycle
1.  **Conversation Pool Loading**: At startup, the system pre-loads a pool of conversations from the selected dataset plugin [evalscope/perf/core/strategies/multi_turn.py:43-46]().
2.  **Worker Dispatch**: The strategy launches `--parallel` concurrent workers. Each worker independently claims a conversation from the pool using a global counter [evalscope/perf/core/strategies/multi_turn.py:86-102]().
3.  **Sequential Turn Execution**: A worker processes turns within its assigned conversation one-by-one. It waits for the assistant's response before constructing the request for the next turn [evalscope/perf/core/strategies/multi_turn.py:117-151]().
4.  **Stateful Context Accumulation**: After each successful turn, the model's response is appended to the `context` list [evalscope/perf/core/strategies/multi_turn.py:112-115](). If a turn fails, the conversation is abandoned to prevent corrupted context from affecting subsequent turns [evalscope/perf/core/strategies/multi_turn.py:146-151]().

### Component Interaction Diagram

This diagram bridges the high-level performance testing concepts to the specific code entities responsible for multi-turn execution.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Prompt"]
        B["Model Response"]
        C["Conversation History"]
    end

    subgraph "Code Entity Space"
        D["MultiTurnStrategy"]
        E["BenchmarkData"]
        F["DatasetRegistry"]
        G["ApiPluginBase"]
        H["MetricsAccumulator"]
    end

    F -- "get_class()" --> D
    D -- "context.extend(messages)" --> D
    D -- "build_request(context)" --> G
    G -- "returns payload" --> D
    D -- "populates" --> E
    E -- "update()" --> H
    
    A -.-> F
    B -.-> E
    C -.-> D
```
Sources: [evalscope/perf/core/strategies/multi_turn.py:18-46](), [evalscope/perf/core/strategies/multi_turn.py:112-151](), [evalscope/perf/plugin/registry.py:1-20]().

## Key Metrics and TTFAT

The multi-turn system introduces specialized metrics to evaluate stateful performance.

### TTFAT (Time to First Assistant Token)
In multi-turn scenarios, the **Time to First Token (TTFT)** for turns > 1 is often referred to as **TTFAT**. This metric is sensitive to the server's KV-cache implementation (e.g., Prefix Caching). The `MultiTurnStrategy` tracks individual turns within a `Conversation` [evalscope/perf/plugin/datasets/base.py:35](), where each `Turn` carries delta messages [evalscope/perf/plugin/datasets/base.py:18-31]().

### KV-Cache Hit Rate Measurement
The system estimates the KV-cache hit rate by calculating the proportion of tokens from previous turns relative to the current total input.
*   **Context Management**: The `MultiTurnStrategy` maintains a `context` list that grows with each turn [evalscope/perf/core/strategies/multi_turn.py:112-134]().
*   **Hit Rate Logic**: Based on client-side token counts, the framework estimates the theoretical upper bound of tokens that could benefit from server-side prefix caching [docs/en/user_guides/stress_test/multi_turn.md:8-8]().

| Metric | Code Symbol | Description |
| :--- | :--- | :--- |
| **Turns per Request** | `turn_idx` | The current turn number in the active conversation [evalscope/perf/core/strategies/multi_turn.py:117-121](). |
| **Cache Hit Rate** | `Cache Hit (%)` | Ratio of tokens residing in KV-cache (estimated or real) [docs/zh/user_guides/stress_test/multi_turn.md:159-166](). |
| **Trace ID** | `trace_id` | Unique identifier for a single conversation across its turns [evalscope/perf/core/strategies/multi_turn.py:80-84](). |

Sources: [evalscope/perf/core/strategies/multi_turn.py:80-134](), [docs/en/user_guides/stress_test/multi_turn.md:8-10](), [evalscope/perf/plugin/datasets/base.py:18-35]().

## Dataset Plugins

The system supports various multi-turn dataset formats via specialized plugins.

### 1. Random Multi-Turn (`random_multi_turn`)
Generates synthetic token sequences of variable lengths. It reuses `RandomDatasetPlugin` token generation [evalscope/perf/plugin/datasets/multi_turn.py:53-62]().
*   **Sampling**: Randomly samples turn counts from `[min_turns, max_turns]` and generates tokens for each turn [evalscope/perf/plugin/datasets/multi_turn.py:115-145]().

### 2. ShareGPT (`share_gpt_*_multi_turn`)
Replays real human-assistant conversations while preserving the full alternation [evalscope/perf/plugin/datasets/multi_turn.py:153-158]().
*   **Mechanism**: Converts swift/sharegpt format into a `Conversation` object where each `Turn` contains the user message [evalscope/perf/plugin/datasets/multi_turn.py:159-170]().

### 3. SWE-smith (`swe_smith`)
Simulates complex agentic trajectories. It supports a **Live Construction** mode where trajectories are pulled from ModelScope and processed in parallel [evalscope/perf/plugin/datasets/swe_smith.py:1-22]().
*   **Fine-grained Control**: Supports target token lengths for the first turn (`first_turn_length`) and subsequent turns (`subsequent_turn_length`) [evalscope/perf/plugin/datasets/swe_smith.py:164-169]().

### Dataset Data Flow Diagram

```mermaid
sequenceDiagram
    participant P as "DatasetPluginBase"
    participant S as "MultiTurnStrategy"
    participant C as "AioHttpClient"
    participant W as "Worker"

    Note over P: build_messages() yields Conversation
    P->>S: Conversation (List[Turn])
    loop For each Turn in Conversation
        S->>W: Process Turn
        W->>W: Append Turn.messages to context
        W->>C: build_request(context)
        C-->>W: Receive Assistant Response
        W->>W: Append Response to context
        Note right of W: Next turn uses updated context
    end
```
Sources: [evalscope/perf/plugin/datasets/base.py:82-94](), [evalscope/perf/core/strategies/multi_turn.py:86-151](), [evalscope/perf/plugin/datasets/swe_smith.py:148-176]().

## Configuration Parameters

Multi-turn testing is enabled via the `--multi-turn` flag and configured using the following arguments:

| Argument | Type | Role |
| :--- | :--- | :--- |
| `--multi-turn` | `bool` | Enable multi-turn conversation benchmark mode [docs/en/user_guides/stress_test/multi_turn.md:18-18](). |
| `--min-turns` | `int` | Minimum user turns per conversation [evalscope/perf/plugin/datasets/multi_turn.py:70-70](). |
| `--max-turns` | `int` | Maximum user turns per conversation [evalscope/perf/plugin/datasets/multi_turn.py:71-71](). |
| `--dataset-offset` | `int` | Skip the first N conversations in the dataset [evalscope/perf/plugin/datasets/multi_turn.py:127-129](). |
| `first_turn_length` | `int/list` | Target prompt tokens for the first turn (SWE-smith) [evalscope/perf/plugin/datasets/swe_smith.py:164-167](). |
| `subsequent_turn_length`| `int/list` | Incremental token growth for subsequent turns [evalscope/perf/plugin/datasets/swe_smith.py:168-169](). |

Sources: [evalscope/perf/plugin/datasets/multi_turn.py:66-82](), [evalscope/perf/plugin/datasets/swe_smith.py:164-170](), [docs/en/user_guides/stress_test/multi_turn.md:14-40]().

---

# Page: LLM Benchmark Catalog

# LLM Benchmark Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/benchmarks/arc/arc_adapter.py](evalscope/benchmarks/arc/arc_adapter.py)
- [evalscope/benchmarks/bbh/bbh_adapter.py](evalscope/benchmarks/bbh/bbh_adapter.py)
- [evalscope/benchmarks/ceval/ceval_adapter.py](evalscope/benchmarks/ceval/ceval_adapter.py)
- [evalscope/benchmarks/cmmlu/cmmlu_adapter.py](evalscope/benchmarks/cmmlu/cmmlu_adapter.py)
- [evalscope/benchmarks/competition_math/competition_math_adapter.py](evalscope/benchmarks/competition_math/competition_math_adapter.py)
- [evalscope/benchmarks/gsm8k/gsm8k_adapter.py](evalscope/benchmarks/gsm8k/gsm8k_adapter.py)
- [evalscope/benchmarks/hellaswag/hellaswag_adapter.py](evalscope/benchmarks/hellaswag/hellaswag_adapter.py)
- [evalscope/benchmarks/math_500/math_500_adapter.py](evalscope/benchmarks/math_500/math_500_adapter.py)
- [evalscope/benchmarks/mmlu/mmlu_adapter.py](evalscope/benchmarks/mmlu/mmlu_adapter.py)
- [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py](evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py)
- [evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py](evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py)
- [evalscope/benchmarks/musr/musr_adapter.py](evalscope/benchmarks/musr/musr_adapter.py)
- [evalscope/benchmarks/race/race_adapter.py](evalscope/benchmarks/race/race_adapter.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



EvalScope provides a comprehensive catalog of 60+ built-in LLM benchmarks for evaluating large language models across diverse capabilities. These benchmarks are organized by task category: knowledge assessment, reasoning, coding, function calling, instruction following, and specialized tasks. Each benchmark is implemented via the `DataAdapter` system, providing standardized interfaces for dataset loading, inference, and scoring.

## Benchmark Organization by Task Category

The following diagram maps high-level task categories to specific code entities and benchmark implementations.

**Benchmark Capability Mapping**

```mermaid
graph TB
    subgraph "Knowledge & MCQ"
        MMLU["MMLUAdapter<br/>evalscope/benchmarks/mmlu/"]
        CEVAL["CEVALAdapter<br/>evalscope/benchmarks/ceval/"]
        ARC["ARCAdapter<br/>evalscope/benchmarks/arc/"]
        KINA["KINA (Metadata)<br/>evalscope/benchmarks/kina/"]
    end
    
    subgraph "Reasoning & Math"
        GSM8K["GSM8KAdapter<br/>evalscope/benchmarks/gsm8k/"]
        MATH500["MATH500Adapter<br/>evalscope/benchmarks/math_500/"]
        CompMath["CompetitionMathAdapter<br/>evalscope/benchmarks/competition_math/"]
        AIME["AIME (Test cases)<br/>tests/benchmark/test_eval.py"]
    end
    
    subgraph "Code & Tools"
        HumanEval["HumanevalAdapter<br/>evalscope/benchmarks/humaneval/"]
        BFCL["BFCLAdapter<br/>evalscope/benchmarks/bfcl/"]
        MBPP["MBPPAdapter<br/>evalscope/benchmarks/mbpp/"]
        BigCode["BigCodeBench (Metadata)<br/>docs/en/get_started/supported_dataset/llm.md"]
    end
    
    subgraph "Instruction Following"
        IFEval["IFEvalAdapter<br/>evalscope/benchmarks/ifeval/"]
        IFBench["IFBenchAdapter<br/>evalscope/benchmarks/ifbench/"]
        MultiIF["MultiIFAdapter<br/>evalscope/benchmarks/multi_if/"]
    end

    subgraph "Specialized"
        Needle["NeedleHaystackAdapter<br/>evalscope/benchmarks/needle_haystack/"]
        GeneralQA["GeneralQAAdapter<br/>evalscope/benchmarks/general_qa/"]
        ArXivRoll["ArxivRollBench (Metadata)<br/>docs/en/get_started/supported_dataset/llm.md"]
    end
```

Sources: [docs/en/get_started/supported_dataset/llm.md:1-100](), [evalscope/benchmarks/mmlu/mmlu_adapter.py:114-114](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:76-76](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:78-78](), [tests/benchmark/test_eval.py:144-155]()

## Supported Benchmarks by Category

### Knowledge Benchmarks
These evaluate acquired knowledge across STEM, humanities, and social sciences, typically using multiple-choice questions. They utilize the `MultiChoiceAdapter` which handles standard MCQ prompt formatting and `acc` (accuracy) calculation.

*   **Key Benchmarks:** `mmlu`, `ceval`, `cmmlu`, `mmlu_pro`, `gpqa_diamond`, `arc`, `kina`, `iquiz`.
*   **Configuration:** Supports `subset_list` for subject selection and `few_shot_num` for in-context learning.
*   **For details, see [Knowledge Benchmarks](#7.1).**

Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](), [evalscope/benchmarks/ceval/ceval_adapter.py:83-125](), [tests/benchmark/test_eval.py:83-132](), [docs/en/get_started/supported_dataset/llm.md:73-73]()

### Reasoning Benchmarks
Focuses on multi-step logical and mathematical reasoning. These benchmarks often use Chain-of-Thought (CoT) prompting and require numerical answer extraction via the `math_parser`.

*   **Key Benchmarks:** `gsm8k`, `math_500`, `competition_math`, `aime24`, `aime25`, `aime26`, `bbh`, `arc_agi_2`, `olympiad_bench`.
*   **Metrics:** Primarily `acc` with `numeric=True` for equivalence checking.
*   **For details, see [Reasoning Benchmarks](#7.2).**

Sources: [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:55-74](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76](), [tests/benchmark/test_eval.py:135-162](), [docs/en/get_started/supported_dataset/llm.md:17-17]()

### Code Benchmarks
Evaluates the model's ability to generate functional code. These benchmarks frequently leverage `Pass@k` metrics and can be integrated with secure sandbox execution environments.

*   **Key Benchmarks:** `humaneval`, `mbpp`, `live_code_bench`, `humaneval_plus`, `bigcodebench`, `scicode`.
*   **Execution:** Supports `sandbox_config` to run generated code in isolated environments like Docker.
*   **For details, see [Code Benchmarks](#7.3).**

Sources: [docs/en/get_started/supported_dataset/llm.md:26-27](), [docs/en/get_started/supported_dataset/llm.md:65-66](), [tests/benchmark/test_eval.py:331-348]()

### Function Calling Benchmarks
Tests the model's ability to output structured API calls and interact with external tools. This requires the model to follow specific schemas (e.g., JSON) and often involves multi-turn interactions.

*   **Key Benchmarks:** `bfcl` (v3/v4), `tool_bench`, `acebench`, `generalfc`.
*   **Special Params:** `is_fc_model=True` in `dataset_args` to enable native function-calling modes.
*   **For details, see [Function Calling Benchmarks](#7.4).**

Sources: [docs/en/get_started/supported_dataset/llm.md:8-8](), [tests/benchmark/test_eval.py:354-387](), [docs/en/get_started/supported_dataset/llm.md:54-54]()

### Instruction Following Benchmarks
Measures how strictly a model adheres to complex formatting or constraint instructions (e.g., "Answer in exactly 3 paragraphs", "Do not use the word 'the'").

*   **Key Benchmarks:** `ifeval`, `ifbench`, `multi_if`, `alpaca_eval`, `arena_hard`.
*   **Verification:** Uses specialized instruction verification systems to verify constraints.
*   **For details, see [Instruction Following Benchmarks](#7.5).**

Sources: [docs/en/get_started/supported_dataset/llm.md:67-68](), [tests/benchmark/test_eval.py:293-312](), [docs/en/get_started/supported_dataset/llm.md:13-18]()

### Specialized LLM Benchmarks
Covers niche capabilities such as long-context retrieval, multilingual reasoning, medical knowledge, and NER.

*   **Key Benchmarks:** 
    *   **Long Context:** `needle_haystack`, `openai_mrcr`, `longbench_v2`, `longmemeval`, `locomo`.
    *   **NER:** `conll2003`, `anat_em`, `bc5cdr`, `fin_ner`.
    *   **Multilingual:** `mgsm`, `mmmlu`, `wmt21`.
    *   **Domain Specific:** `health_bench`, `arxivrollbench`, `simpleqa`.
*   **For details, see [Specialized LLM Benchmarks](#7.6).**

Sources: [docs/en/get_started/supported_dataset/llm.md:75-78](), [docs/en/get_started/supported_dataset/llm.md:15-25](), [tests/benchmark/test_eval.py:71-75](), [docs/en/get_started/supported_dataset/llm.md:20-21]()

### Agent Benchmarks
Evaluates models in agentic scenarios requiring multi-turn planning, tool usage, and environment interaction.

*   **Key Benchmarks:** `gaia`, `tau_bench` (tau1/2/3), `swe_bench`, `terminal_bench`, `skills_bench`, `widesearch`.
*   **For details, see [Agent Benchmarks](#7.7).**

Sources: [docs/en/get_started/supported_dataset/llm.md:8-10](), [docs/en/get_started/supported_dataset/llm.md:111-125]()

## Adapter Discovery and Registration

All benchmarks are registered in a global registry using the `@register_benchmark` decorator. The system uses `BenchmarkMeta` to store metadata about each benchmark.

**Benchmark Discovery Flow**

```mermaid
graph LR
    TaskConfig["TaskConfig<br/>datasets=['mmlu']"] --> Registry["register_benchmark<br/>evalscope/api/registry.py"]
    Registry --> Meta["BenchmarkMeta<br/>evalscope/api/benchmark.py"]
    Meta --> Adapter["MMLUAdapter Instance<br/>evalscope/benchmarks/mmlu/"]
    Adapter --> Sample["Sample Object<br/>evalscope/api/dataset.py"]
```

**Registration Example:**
Benchmarks are registered with their specific metadata including default metrics and templates. For instance, `MMLUAdapter` is registered with 5-shot defaults and `acc` metric [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](). `CompetitionMathAdapter` registers with 4-shot and `math_parser` integration [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76]().

Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-112](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76]()

## Configuration Examples

### Basic Multi-Dataset Evaluation
```python
from evalscope.run import run_task

# Run evaluation on multiple datasets
run_task(
    model='qwen3-max',
    datasets=['mmlu', 'gsm8k'],
    dataset_args={
        'mmlu': {'subset_list': ['computer_security'], 'few_shot_num': 0},
        'gsm8k': {'few_shot_num': 0}
    },
    limit=5
)
```
Sources: [tests/benchmark/test_eval.py:53-89](), [tests/benchmark/test_eval.py:22-49]()

### Aggregation with Pass@k and Vote@k
EvalScope supports advanced aggregation strategies for reasoning and coding tasks.
```python
dataset_args = {
    'gsm8k': {
        'few_shot_num': 0,
        'aggregation': 'mean_and_vote_at_k', # Or 'mean_and_pass_at_k'
    }
}
# Execute with repeats=5 to calculate Vote@k or Pass@k
```
Sources: [tests/benchmark/test_eval.py:60-69]()

---

# Page: Knowledge Benchmarks

# Knowledge Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/benchmarks/arc/arc_adapter.py](evalscope/benchmarks/arc/arc_adapter.py)
- [evalscope/benchmarks/bbh/bbh_adapter.py](evalscope/benchmarks/bbh/bbh_adapter.py)
- [evalscope/benchmarks/ceval/ceval_adapter.py](evalscope/benchmarks/ceval/ceval_adapter.py)
- [evalscope/benchmarks/cmmlu/cmmlu_adapter.py](evalscope/benchmarks/cmmlu/cmmlu_adapter.py)
- [evalscope/benchmarks/competition_math/competition_math_adapter.py](evalscope/benchmarks/competition_math/competition_math_adapter.py)
- [evalscope/benchmarks/gsm8k/gsm8k_adapter.py](evalscope/benchmarks/gsm8k/gsm8k_adapter.py)
- [evalscope/benchmarks/hellaswag/hellaswag_adapter.py](evalscope/benchmarks/hellaswag/hellaswag_adapter.py)
- [evalscope/benchmarks/math_500/math_500_adapter.py](evalscope/benchmarks/math_500/math_500_adapter.py)
- [evalscope/benchmarks/mmlu/mmlu_adapter.py](evalscope/benchmarks/mmlu/mmlu_adapter.py)
- [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py](evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py)
- [evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py](evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py)
- [evalscope/benchmarks/musr/musr_adapter.py](evalscope/benchmarks/musr/musr_adapter.py)
- [evalscope/benchmarks/race/race_adapter.py](evalscope/benchmarks/race/race_adapter.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



## Purpose and Scope

This page documents knowledge benchmarks supported in EvalScope, which evaluate language models' factual knowledge, world understanding, and ability to answer questions across various domains. These benchmarks primarily test recall of information rather than complex reasoning capabilities. For mathematical and logical reasoning tasks, see [Reasoning Benchmarks (7.2)](). For coding tasks, see [Code Benchmarks (7.3)]().

Knowledge benchmarks typically use multiple-choice questions (MCQ) or short-answer formats to assess models' understanding of academic subjects, commonsense knowledge, factual information, and domain-specific content.

---

## Benchmark Taxonomy

Knowledge benchmarks in EvalScope are categorized based on their scope and domain. The system uses a registry-based architecture where each benchmark is associated with a `BenchmarkMeta` configuration [evalscope/api/benchmark.py:1-50]().

| Category | Benchmarks | Primary Focus |
|----------|-----------|---------------|
| **General Knowledge** | `mmlu`, `mmlu_pro`, `mmlu_redux` | Multi-domain academic knowledge across 57+ subjects |
| **Chinese Knowledge** | `ceval`, `cmmlu`, `iquiz`, `kina` | Chinese-language academic knowledge and cultural understanding |
| **Science & Graduate** | `arc`, `gpqa_diamond`, `super_gpqa` | Science reasoning, graduate-level domain expertise |
| **Factual Accuracy** | `chinese_simpleqa`, `halueval` | Truthfulness, factual correctness, hallucination detection |
| **Reading Comprehension** | `trivia_qa`, `race`, `hellaswag` | Information retrieval, context understanding, commonsense |
| **Domain-Specific** | `maritime_bench`, `med_mcqa`, `biomix_qa`, `health_bench` | Specialized fields (maritime, medical, health) |

**Diagram 1: Knowledge Benchmark Classification by Domain**

```mermaid
graph TB
    subgraph "Knowledge_Benchmarks_Space"
        General["General Knowledge<br/>MMLU, MMLU-Pro, MMLU-Redux"]
        Chinese["Chinese Knowledge<br/>C-Eval, C-MMLU, KINA"]
        Science["Science & Graduate<br/>ARC, GPQA, SuperGPQA"]
        Factual["Factual Accuracy<br/>SimpleQA, HaluEval"]
        Commonsense["Commonsense & Reading<br/>HellaSwag, TriviaQA, RACE"]
        Domain["Domain-Specific<br/>MaritimeBench, Med-MCQA, HealthBench"]
    end
    
    subgraph "Code_Entity_Space_(Adapters)"
        MCQ["MultiChoiceAdapter"]
        QA["DefaultDataAdapter"]
    end
    
    General --> MCQ
    Chinese --> MCQ
    Science --> MCQ
    Factual --> QA
    Commonsense --> MCQ
    Commonsense --> QA
    Domain --> MCQ
    
    subgraph "Metric_Space"
        Acc["Accuracy / ExactMatch"]
        MathAcc["MathAcc (numeric=True)"]
        MultiChoiceAcc["MultiChoiceAcc"]
    end
    
    MCQ --> MultiChoiceAcc
    QA --> Acc
    QA --> MathAcc
```

Sources: [docs/en/get_started/supported_dataset/llm.md:5-100](), [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-113](), [evalscope/benchmarks/ceval/ceval_adapter.py:83-124]()

---

## General Knowledge Benchmarks

### MMLU (Massive Multitask Language Understanding)

MMLU is the foundational general knowledge benchmark, covering 57 subjects across STEM, humanities, and social sciences [evalscope/benchmarks/mmlu/mmlu_adapter.py:79-88]().

*   **Implementation**: `MMLUAdapter` [evalscope/benchmarks/mmlu/mmlu_adapter.py:114]()
*   **Default Config**: 5-shot evaluation using the `dev` split for examples [evalscope/benchmarks/mmlu/mmlu_adapter.py:108-110]().
*   **Template**: Uses `MultipleChoiceTemplate.SINGLE_ANSWER_COT` [evalscope/benchmarks/mmlu/mmlu_adapter.py:111]().

```python
dataset_args = {
    'few_shot_num': 5,
    'subset_list': ['abstract_algebra', 'computer_security']
}
```
Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-132](), [tests/benchmark/test_eval.py:83-90]()

### MMLU-Pro & Redux

*   **MMLU-Pro**: Extends MMLU to 10 options and higher difficulty. It uses subject-specific few-shot examples (default 5-shot) and encourages step-by-step reasoning [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py:35-77]().
*   **MMLU-Redux**: A cleaned version of MMLU with corrected labels [tests/benchmark/test_eval.py:107-114]().

---

## Chinese Knowledge Benchmarks

### C-Eval

A comprehensive Chinese evaluation benchmark with 52 subjects ranging from middle school to professional exams [evalscope/benchmarks/ceval/ceval_adapter.py:89-107]().

*   **Implementation**: `CEVALAdapter` [evalscope/benchmarks/ceval/ceval_adapter.py:126]()
*   **Prompting**: Uses a specific Chinese template requiring the format "答案：[LETTER]" [evalscope/benchmarks/ceval/ceval_adapter.py:69-74]().
*   **Splits**: Uses `dev` for few-shot and `val` for evaluation [evalscope/benchmarks/ceval/ceval_adapter.py:120-121]().

Sources: [evalscope/benchmarks/ceval/ceval_adapter.py:83-124](), [tests/benchmark/test_eval.py:172-180]()

### CMMLU & KINA

*   **CMMLU**: A Chinese-specific MMLU equivalent covering 67 subjects [tests/benchmark/test_eval.py:115-123]().
*   **KINA**: Knowledge-Intensive Native Assessment for evaluating specialized knowledge [docs/en/get_started/supported_dataset/llm.md:73]().

---

## Science and Graduate-Level Benchmarks

### ARC (AI2 Reasoning Challenge)

*   **Subsets**: `ARC-Easy` (retrieval-based) and `ARC-Challenge` (reasoning-based) [evalscope/benchmarks/arc/arc_adapter.py:18-37]().
*   **Logic**: Uses `MultiChoiceAdapter` to convert raw records into standard `Sample` objects [evalscope/benchmarks/arc/arc_adapter.py:54-71]().

### GPQA (Graduate-Level Google-Proof Q&A)

*   **GPQA-Diamond**: High-difficulty science questions requiring expert knowledge. Usually evaluated in 0-shot [tests/benchmark/test_eval.py:191-198]().
*   **SuperGPQA**: Large-scale version with subjects like History and Psychology [tests/benchmark/test_eval.py:181-190]().

---

## Implementation Details

### Data Adapter Flow

The `DataAdapter` is the bridge between raw dataset records and the model-ready `Sample` objects. It handles transformation via `record_to_sample` and extraction via `extract_answer`.

**Diagram 2: Data Flow from Record to Metric**

```mermaid
sequenceDiagram
    participant DB as "Remote/Local_Dataset"
    participant AD as "MMLUAdapter_/_CEVALAdapter"
    participant MDL as "Model_(Inference)"
    participant MET as "MultiChoiceAcc_/_ExactMatch"

    DB->>AD: Raw Record (e.g. dict)
    AD->>AD: record_to_sample()
    Note right of AD: Converts record['question'] -> Sample.input
    AD->>AD: sample_to_fewshot() (if few_shot_num > 0)
    AD->>MDL: Formatted Prompt (Sample.input + Choices)
    MDL-->>AD: Raw String Response
    AD->>AD: extract_answer()
    Note right of AD: Parses "The answer is A" -> "A"
    AD->>MET: apply(prediction, target)
    MET-->>AD: Score (0.0 or 1.0)
```

Sources: [evalscope/benchmarks/mmlu/mmlu_adapter.py:123-131](), [evalscope/benchmarks/ceval/ceval_adapter.py:134-148](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:99-103]()

### Key Classes and Functions

*   **`BenchmarkMeta`**: Dataclass defining benchmark metadata (name, tags, dataset_id, default metrics) [evalscope/api/benchmark.py:1-50]().
*   **`register_benchmark`**: Decorator used to register an adapter class to the registry [evalscope/api/registry.py:9]().
*   **`MultiChoiceAdapter`**: Base class for MCQ benchmarks. Handles choice formatting (e.g., 0 -> 'A') and standard extraction logic [evalscope/benchmarks/mmlu/mmlu_adapter.py:114-128]().
*   **`extract_answer`**: Function implemented in adapters or imported from `evalscope.metrics.math.parser` to isolate the final answer from CoT reasoning [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:99-103](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:101-104]().

### Metric Calculation

Knowledge benchmarks primarily use:
1.  **`acc` (Accuracy)**: Standard exact match for MCQ or short QA.
2.  **`numeric=True`**: A parameter for the `acc` metric used when knowledge questions require numeric equivalence, such as in `competition_math` or `gsm8k` [evalscope/benchmarks/competition_math/competition_math_adapter.py:66-70](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:67-71]().

---

## Configuration Examples

### Subset Selection and Few-Shot

You can specify subsets and few-shot settings via `dataset_args` in the `TaskConfig`.

```python
from evalscope.config import TaskConfig

config = TaskConfig(
    model='qwen2.5-7b-instruct',
    datasets=['mmlu', 'ceval'],
    dataset_args={
        'mmlu': {
            'subset_list': ['abstract_algebra', 'anatomy'],
            'few_shot_num': 5
        },
        'ceval': {
            'subset_list': ['computer_network', 'law'],
            'few_shot_num': 0
        }
    },
    limit=10  # Limit samples for testing
)
```

Sources: [tests/benchmark/test_eval.py:83-89](), [tests/benchmark/test_eval.py:172-179]()

### Math-Knowledge Configuration

For benchmarks like `competition_math` or `gsm8k`, the adapter uses `numeric: True` in the accuracy metric to handle mathematical equivalence during answer extraction.

```python
# From competition_math_adapter.py
@register_benchmark(
    BenchmarkMeta(
        name='competition_math',
        metric_list=[{
            'acc': {
                'numeric': True
            }
        }],
        few_shot_num=4,
        # ...
    )
)
```
Sources: [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-76](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:55-75]()

---

# Page: Reasoning Benchmarks

# Reasoning Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/benchmarks/amc/__init__.py](evalscope/benchmarks/amc/__init__.py)
- [evalscope/benchmarks/amc/amc_adapter.py](evalscope/benchmarks/amc/amc_adapter.py)
- [evalscope/benchmarks/arc/arc_adapter.py](evalscope/benchmarks/arc/arc_adapter.py)
- [evalscope/benchmarks/bbh/bbh_adapter.py](evalscope/benchmarks/bbh/bbh_adapter.py)
- [evalscope/benchmarks/ceval/ceval_adapter.py](evalscope/benchmarks/ceval/ceval_adapter.py)
- [evalscope/benchmarks/cmmlu/cmmlu_adapter.py](evalscope/benchmarks/cmmlu/cmmlu_adapter.py)
- [evalscope/benchmarks/competition_math/competition_math_adapter.py](evalscope/benchmarks/competition_math/competition_math_adapter.py)
- [evalscope/benchmarks/gpqa/gpqa_adapter.py](evalscope/benchmarks/gpqa/gpqa_adapter.py)
- [evalscope/benchmarks/gsm8k/gsm8k_adapter.py](evalscope/benchmarks/gsm8k/gsm8k_adapter.py)
- [evalscope/benchmarks/hellaswag/hellaswag_adapter.py](evalscope/benchmarks/hellaswag/hellaswag_adapter.py)
- [evalscope/benchmarks/math_500/math_500_adapter.py](evalscope/benchmarks/math_500/math_500_adapter.py)
- [evalscope/benchmarks/mmlu/mmlu_adapter.py](evalscope/benchmarks/mmlu/mmlu_adapter.py)
- [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py](evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py)
- [evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py](evalscope/benchmarks/mmlu_redux/mmlu_redux_adapter.py)
- [evalscope/benchmarks/musr/musr_adapter.py](evalscope/benchmarks/musr/musr_adapter.py)
- [evalscope/benchmarks/olympiad_bench/__init__.py](evalscope/benchmarks/olympiad_bench/__init__.py)
- [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py](evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py)
- [evalscope/benchmarks/olympiad_bench/utils.py](evalscope/benchmarks/olympiad_bench/utils.py)
- [evalscope/benchmarks/process_bench/process_bench_adapter.py](evalscope/benchmarks/process_bench/process_bench_adapter.py)
- [evalscope/benchmarks/race/race_adapter.py](evalscope/benchmarks/race/race_adapter.py)

</details>



## Purpose and Scope

This page documents the reasoning benchmarks supported by EvalScope, including mathematical reasoning, logical reasoning, and expert-level scientific reasoning. These benchmarks evaluate a model's ability to perform multi-step reasoning, solve complex problems, and apply logical principles across diverse domains.

For general benchmark architecture and the adapter system, see [DataAdapter System](4.3). For other LLM benchmark categories, see [LLM Benchmark Catalog](7).

## Overview

EvalScope supports 30+ reasoning benchmarks organized into three main categories:

**Mathematical Reasoning**:
- Elementary/Middle School: **GSM8K** [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:26-52](), **MGSM**
- High School: **MATH-500** [evalscope/benchmarks/math_500/math_500_adapter.py:14-46](), **Competition-MATH** [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-63](), **AMC**
- Competition Level: **OlympiadBench** [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:39-82](), **AIME24**, **HMMT25**
- Advanced/Verification: **ProcessBench**

**Logical and Expert Reasoning**:
- Expert-Level: **GPQA** [evalscope/benchmarks/gpqa/gpqa_adapter.py:17-49](), **MMLU-Pro** [evalscope/benchmarks/mmlu_pro/mmlu_pro_adapter.py:35-67]()
- Multi-step: **BBH** (Big Bench Hard) [evalscope/benchmarks/bbh/bbh_adapter.py:68-101]()
- Pattern Recognition: **ARC** (AI2 Reasoning Challenge) [evalscope/benchmarks/arc/arc_adapter.py:13-44]()
- Reading Comprehension: **DROP**, **RACE**

**Knowledge-Reasoning Hybrids**:
- **MMLU** [evalscope/benchmarks/mmlu/mmlu_adapter.py:73-103](), **C-Eval** [evalscope/benchmarks/ceval/ceval_adapter.py:83-115](), **C-MMLU** [evalscope/benchmarks/cmmlu/cmmlu_adapter.py:85-117]()

Sources: [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:39-82](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:26-52](), [evalscope/benchmarks/bbh/bbh_adapter.py:68-101](), [evalscope/benchmarks/gpqa/gpqa_adapter.py:17-49]()

## Reasoning Benchmark Architecture

The reasoning benchmarks are implemented using a specialized adapter hierarchy. While knowledge benchmarks often use `MultiChoiceAdapter`, reasoning benchmarks typically utilize `DefaultDataAdapter` or `VisionLanguageAdapter` to handle complex extraction logic and multi-step Chain-of-Thought (CoT) prompts.

### System to Code Entity Mapping

The following diagram bridges the conceptual reasoning evaluation flow to specific classes and functions within the EvalScope codebase.

```mermaid
graph TD
    subgraph "Input Layer"
        Record["Dataset Record (Dict)"]
    end

    subgraph "Code Entity Space: Adapters"
        Base["DefaultDataAdapter [evalscope/api/benchmark/benchmark.py]"]
        MathBase["CompetitionMathAdapter [evalscope/benchmarks/competition_math/competition_math_adapter.py]"]
        Olympiad["OlympiadBenchAdapter [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py]"]
        GSM8K["GSM8KAdapter [evalscope/benchmarks/gsm8k/gsm8k_adapter.py]"]
        BBH["BBHAdapter [evalscope/benchmarks/bbh/bbh_adapter.py]"]
    end

    subgraph "Logic Execution"
        RTS["record_to_sample()"]
        EA["extract_answer()"]
        MS["match_score()"]
    end

    subgraph "Extraction & Judging Utilities"
        MP["math_parser.extract_answer [evalscope/metrics/math/parser.py]"]
        MJ["MathJudger [evalscope/benchmarks/olympiad_bench/utils.py]"]
        OP["OlympiadBenchPrompter [evalscope/benchmarks/olympiad_bench/utils.py]"]
    end

    Record --> RTS
    RTS --> MathBase
    RTS --> Olympiad
    RTS --> GSM8K
    RTS --> BBH
    
    MathBase --> EA
    GSM8K --> EA
    EA --> MP
    
    Olympiad --> MS
    MS --> MJ
    Olympiad --> RTS
    RTS --> OP
```

Sources: [evalscope/benchmarks/competition_math/competition_math_adapter.py:78-105](), [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:84-148](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:76-103](), [evalscope/benchmarks/bbh/bbh_adapter.py:111-161]()

## Mathematical Reasoning Benchmarks

### OlympiadBench
Olympiad-level bilingual multimodal scientific benchmark featuring 8,476 problems from mathematics and physics competitions.

*   **Key Features**: Supports multimodal inputs (up to 9 images) and bilingual (English/Chinese) problem statements [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:58-60]().
*   **Subsets**: `OE` (Open-Ended), `TP` (Theorem Proving - requires manual/LLM evaluation), `MM` (Multimodal), `TO` (Text-Only) [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:61-74]().
*   **Implementation**: Inherits from `VisionLanguageAdapter` to handle image content conversion via `bytes_to_base64` [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:84-123]().
*   **Answer Judger**: Uses `MathJudger` which employs `latex2sympy2_extended` for robust mathematical expression comparison and supports numerical precision thresholds [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:164-184](), [evalscope/benchmarks/olympiad_bench/utils.py:172-175]().

### GSM8K
Grade School Math 8K dataset focusing on multi-step arithmetic reasoning.

*   **Format**: Natural language math word problems requiring 2-8 reasoning steps [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:33-36]().
*   **Prompting**: Default uses 4-shot CoT with answers formatted in `\boxed{}` [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:48-49]().
*   **Extraction**: Utilizes `evalscope.metrics.math.parser.extract_answer` for numerical value identification [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:100-102]().

### Competition-MATH & MATH-500
Challenging competition mathematics problems from AMC, AIME, etc.

*   **Difficulty**: Organized into Level 1 to Level 5 [evalscope/benchmarks/competition_math/competition_math_adapter.py:46]().
*   **Structure**: `CompetitionMathAdapter` reformats subsets by difficulty level and extracts answers from human-written solutions [evalscope/benchmarks/competition_math/competition_math_adapter.py:83-96]().

Sources: [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:39-84](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:55-75](), [evalscope/benchmarks/competition_math/competition_math_adapter.py:31-77](), [evalscope/benchmarks/math_500/math_500_adapter.py:14-59]()

## Logical and Expert Reasoning

### BBH (Big-Bench Hard)
A subset of 23 challenging tasks from BIG-Bench where models initially struggled.

*   **Task Types**: Divided into 17 multiple-choice tasks (e.g., logical deduction) and 10 free-form tasks (e.g., arithmetic) [evalscope/benchmarks/bbh/bbh_adapter.py:18-51]().
*   **Adapter**: `BBHAdapter` uses task-specific CoT prompts from `cot_prompts.py` [evalscope/benchmarks/bbh/bbh_adapter.py:97-98]().
*   **Normalization**: Multiple-choice answers are normalized to single letters (A, B, C) using regex-based extraction in `_extract_mc_answer` [evalscope/benchmarks/bbh/bbh_adapter.py:164-194]().

### GPQA (Graduate-Level Google-Proof Q&A)
Extremely difficult science questions designed by domain experts.

*   **Complexity**: Requires PhD-level expertise; designed to be "Google-proof" [evalscope/benchmarks/gpqa/gpqa_adapter.py:37-40]().
*   **Implementation**: `GPQAAdapter` shuffles choices randomly in `_process_input` to prevent positional bias [evalscope/benchmarks/gpqa/gpqa_adapter.py:91-111]().

### ARC (AI2 Reasoning Challenge)
Science questions from grades 3-9, split into Easy and Challenge sets.

*   **Logic**: Challenge set specifically targets questions requiring deeper reasoning beyond simple word co-occurrence [evalscope/benchmarks/arc/arc_adapter.py:33-34]().
*   **Format**: Multiple-choice (3-5 options) handled by `ARCAdapter` [evalscope/benchmarks/arc/arc_adapter.py:54-71]().

Sources: [evalscope/benchmarks/bbh/bbh_adapter.py:68-111](), [evalscope/benchmarks/gpqa/gpqa_adapter.py:17-58](), [evalscope/benchmarks/arc/arc_adapter.py:13-53]()

## Data Flow and Extraction Logic

The reasoning evaluation pipeline relies on the `extract_answer` method to filter the model's Chain-of-Thought reasoning and identify the final result.

### Answer Extraction Flow

```mermaid
sequenceDiagram
    participant D as DataLoader
    participant A as Adapter (e.g., BBHAdapter)
    participant M as Model
    participant E as extract_answer()
    participant P as math_parser/regex

    D->>A: Raw Record (subset: logical_deduction)
    A->>M: Prompt (with 3-shot CoT)
    M->>A: Prediction ("...So the answer is (B)")
    A->>E: Prediction String
    E->>P: regex.search(r'\(([A-Z])\)')
    P->>E: "B"
    E->>A: Extracted Answer ("B")
    Note over A: match_score compares "B" to Target
```

Sources: [evalscope/benchmarks/bbh/bbh_adapter.py:153-194](), [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:99-103](), [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:148-159]()

## Configuration Examples

### Running GSM8K (4-shot CoT)
```bash
evalscope eval --model qwen/Qwen2.5-7B-Instruct --datasets gsm8k --dataset-args '{"few_shot_num": 4}'
```

### Running BBH (3-shot CoT)
```bash
evalscope eval --model qwen/Qwen2.5-7B-Instruct --datasets bbh --dataset-args '{"few_shot_num": 3}'
```

### Running OlympiadBench (Zero-shot Multimodal)
```bash
evalscope eval --model qwen/Qwen2-VL-7B-Instruct --datasets olympiad_bench --dataset-args '{"few_shot_num": 0}'
```

Sources: [evalscope/benchmarks/gsm8k/gsm8k_adapter.py:64](), [evalscope/benchmarks/bbh/bbh_adapter.py:103](), [evalscope/benchmarks/olympiad_bench/olympiad_bench_adapter.py:80-81]()

---

# Page: Code Benchmarks

# Code Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/bigcodebench.md](docs/en/benchmarks/bigcodebench.md)
- [docs/en/benchmarks/bigcodebench_hard.md](docs/en/benchmarks/bigcodebench_hard.md)
- [docs/en/benchmarks/live_code_bench.md](docs/en/benchmarks/live_code_bench.md)
- [docs/en/benchmarks/scicode.md](docs/en/benchmarks/scicode.md)
- [docs/zh/benchmarks/bigcodebench.md](docs/zh/benchmarks/bigcodebench.md)
- [docs/zh/benchmarks/bigcodebench_hard.md](docs/zh/benchmarks/bigcodebench_hard.md)
- [docs/zh/benchmarks/live_code_bench.md](docs/zh/benchmarks/live_code_bench.md)
- [docs/zh/benchmarks/scicode.md](docs/zh/benchmarks/scicode.md)
- [evalscope/api/sandbox/service.py](evalscope/api/sandbox/service.py)
- [evalscope/benchmarks/_meta/bigcodebench.json](evalscope/benchmarks/_meta/bigcodebench.json)
- [evalscope/benchmarks/_meta/bigcodebench_hard.json](evalscope/benchmarks/_meta/bigcodebench_hard.json)
- [evalscope/benchmarks/_meta/live_code_bench.json](evalscope/benchmarks/_meta/live_code_bench.json)
- [evalscope/benchmarks/_meta/scicode.json](evalscope/benchmarks/_meta/scicode.json)
- [evalscope/benchmarks/bigcodebench/bigcodebench_adapter.py](evalscope/benchmarks/bigcodebench/bigcodebench_adapter.py)
- [evalscope/benchmarks/humaneval/humaneval_adapter.py](evalscope/benchmarks/humaneval/humaneval_adapter.py)
- [evalscope/benchmarks/humaneval/utils.py](evalscope/benchmarks/humaneval/utils.py)
- [evalscope/benchmarks/live_code_bench/evaluate_utils.py](evalscope/benchmarks/live_code_bench/evaluate_utils.py)
- [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py](evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py)
- [evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py](evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py)
- [evalscope/benchmarks/live_code_bench/testing_util.py](evalscope/benchmarks/live_code_bench/testing_util.py)
- [evalscope/benchmarks/scicode/scicode_adapter.py](evalscope/benchmarks/scicode/scicode_adapter.py)
- [evalscope/perf/plugin/api/default_api.py](evalscope/perf/plugin/api/default_api.py)
- [tests/benchmark/test_code_execution_timeouts.py](tests/benchmark/test_code_execution_timeouts.py)
- [tests/perf/test_perf_streaming.py](tests/perf/test_perf_streaming.py)

</details>



This page documents EvalScope's code evaluation capabilities for assessing code generation models. EvalScope provides specialized adapters for benchmarks such as **HumanEval**, **LiveCodeBench**, **MBPP**, **BigCodeBench**, and **SciCode**, with support for secure sandbox execution to prevent local environment contamination.

## Overview

The code evaluation system executes model-generated code against test cases to measure correctness. It supports two primary execution modes:
1.  **Local Execution**: Faster but less secure; executes code directly on the host machine using `multiprocessing` to enforce timeouts and `reliability_guard` to restrict dangerous system calls. [evalscope/benchmarks/humaneval/utils.py:162-221]()
2.  **Sandbox Execution**: Secure; uses Docker containers via the `ms_enclave` manager to isolate the execution environment. [evalscope/api/sandbox/service.py:1-12]()

### Supported Benchmarks

| Benchmark | Dataset ID | Default Timeout | Metric | Description |
|-----------|-----------|-----------------|--------|-------------|
| `humaneval` | `opencompass/humaneval` | 4 seconds | `acc` (Pass@k) | 164 Python function generation tasks. [evalscope/benchmarks/humaneval/humaneval_adapter.py:18-65]() |
| `live_code_bench` | `evalscope/livecodebench_code_generation_lite_parquet` | 6 seconds | `acc` (Pass@k) | Contamination-free competitive programming problems. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:17-111]() |
| `scicode` | `evalscope/SciCode` | 300 seconds | `main_problem_pass_rate` | Multi-step scientific research problems. [evalscope/benchmarks/scicode/scicode_adapter.py:26-80]() |
| `bigcodebench` | `evalscope/bigcodebench` | 120 seconds | `acc` (Pass@k) | Diverse programming tasks with complex requirements. [evalscope/benchmarks/_meta/bigcodebench.json:1-20]() |

**Sources:** [evalscope/benchmarks/humaneval/humaneval_adapter.py:18-65](), [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:17-111](), [evalscope/benchmarks/scicode/scicode_adapter.py:26-80](), [evalscope/benchmarks/_meta/bigcodebench.json:1-20]()

## Architecture Overview

The code evaluation system bridges the gap between the Natural Language Space (prompts/descriptions) and the Code Entity Space (functions/test cases/execution).

**Code Evaluation Logic Flow**

```mermaid
graph TB
    subgraph "Natural Language Space"
        InputRecord["Dataset Record<br/>(prompt, docstring)"]
        TaskConfig["TaskConfig<br/>use_sandbox, review_timeout"]
    end

    subgraph "Adapter Layer"
        Adapter["HumanevalAdapter / LiveCodeBenchAdapter"]
        R2S["record_to_sample()"]
        Extract["extract_answer()"]
    end

    subgraph "Code Entity Space"
        PythonCode["Extracted Code Block<br/>(def function_name...)"]
        TestCases["Test Scripts<br/>(assert function_name...)"]
        Sandbox["SandboxBackend<br/>(Docker / Enclave)"]
    end

    InputRecord --> R2S
    R2S --> Adapter
    Adapter --> Extract
    Extract --> PythonCode
    PythonCode --> Sandbox
    TestCases --> Sandbox
    Sandbox --> Score["Score Object<br/>value: {'acc': bool}"]
```

**Sources:** [evalscope/benchmarks/humaneval/humaneval_adapter.py:72-128](), [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:113-162](), [evalscope/benchmarks/scicode/scicode_adapter.py:82-167]()

## HumanEval Benchmark

The `HumanevalAdapter` evaluates Python function generation. It parses code from model responses (usually within markdown blocks) and verifies it against the `test` field in the dataset record.

### Execution and Scoring
The `match_score` method handles both local and sandboxed execution.

*   **Local**: Calls `check_correctness` from the local utility module, which uses `multiprocessing.Process` to run `unsafe_execute`. [evalscope/benchmarks/humaneval/humaneval_adapter.py:112-116](), [evalscope/benchmarks/humaneval/utils.py:58-75]()
*   **Sandbox**: Constructs a `check_program` by concatenating the prompt, model completion, and test script, then calls `execute_code_in_sandbox`. [evalscope/benchmarks/humaneval/humaneval_adapter.py:118-122]()

**Sources:** [evalscope/benchmarks/humaneval/humaneval_adapter.py:100-128](), [evalscope/benchmarks/humaneval/utils.py:58-85]()

## LiveCodeBench (LCB)

LiveCodeBench is designed to be contamination-free by continuously collecting new problems from platforms like LeetCode, Codeforces, and AtCoder. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:25-32]()

### Key Implementation Details
- **Date Filtering**: Users can provide `start_date` and `end_date` in `extra_params` to filter problems by `contest_date`. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:121-124](), [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:146-149]()
- **Code Extraction**: Uses `extract_code_generation` to pull the solution from the model's response. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:151-154]()
- **Sandbox Evaluation**: The `evaluate_in_sandbox` function determines if a problem is call-based (using `_evaluate_call_based_in_sandbox`) or stdio-based (using `_evaluate_stdio_in_sandbox`) to construct appropriate test scripts for the sandbox. [evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py:12-54]()
- **Local Execution**: When not using a sandbox, it utilizes `codegen_metrics` which wraps `multiprocessing.Process` to enforce timeouts on local code execution via `codegen_check_correctness`. [evalscope/benchmarks/live_code_bench/evaluate_utils.py:25-53](), [evalscope/benchmarks/live_code_bench/evaluate_utils.py:147-196]()
- **Test Utility**: Includes `reliability_guard` and `_set_alarm` to manage execution safety and timing in local environments. [evalscope/benchmarks/live_code_bench/testing_util.py:55-68](), [evalscope/benchmarks/live_code_bench/testing_util.py:203-220]()

**Sources:** [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:87-111](), [evalscope/benchmarks/live_code_bench/evaluate_utils.py:25-53](), [evalscope/benchmarks/live_code_bench/sandbox_evaluate_utils.py:12-54](), [evalscope/benchmarks/live_code_bench/testing_util.py:55-68]()

## SciCode Benchmark

SciCode evaluates multi-step scientific problem-solving across 16 subdomains. [evalscope/benchmarks/scicode/scicode_adapter.py:34-41]() Unlike single-turn benchmarks, it uses the `MultiTurnAdapter`.

### Multi-Turn Workflow
1.  **Initialize History**: Seeds the conversation with a system prompt containing `required_dependencies` from the sample metadata. [evalscope/benchmarks/scicode/scicode_adapter.py:120-123]()
2.  **Turn Prompting**: Each turn corresponds to one subproblem (`sub_steps`). The adapter generates a prompt for each subproblem sequentially via `build_turn_prompt`. [evalscope/benchmarks/scicode/scicode_adapter.py:125-134]()
3.  **Scoring**: The `match_score` method verifies each subproblem using `_verify_subproblem`. It tracks `main_problem_pass_rate` (all subproblems correct) and `subproblem_pass_rate`. [evalscope/benchmarks/scicode/scicode_adapter.py:136-167]()

**Sources:** [evalscope/benchmarks/scicode/scicode_adapter.py:82-167](), [evalscope/benchmarks/_meta/scicode.json:1-39]()

## Sandbox Execution System

The sandbox system is a critical component for code benchmarks. It is implemented via the `CodeExecutionSandboxMixin` and configured in `BenchmarkMeta`.

**Sandbox Implementation Mapping**

```mermaid
graph LR
    subgraph "Adapter Code Entities"
        Adapter["HumanevalAdapter"]
        LCBAdapter["LiveCodeBenchAdapter"]
        SciCodeAdapter["SciCodeAdapter"]
    end

    subgraph "Sandbox Service (evalscope/api/sandbox/service.py)"
        Service["SandboxService"]
        Manager["SandboxManager"]
        Handle["SandboxHandle / PoolHandle"]
        Exec["execute_tool()"]
    end

    Adapter -- "calls" --> Exec
    LCBAdapter -- "calls" --> Exec
    SciCodeAdapter -- "calls" --> Exec
    Exec -- "manages" --> Handle
    Handle -- "proxies" --> Manager
    Manager -- "controlled by" --> Service
```

### Configuration and Management
- **SandboxService**: A process-level registry that caches `SandboxManager` instances to ensure Docker daemons or base URLs are reused across benchmarks. [evalscope/api/sandbox/service.py:108-128]()
- **Handles**: Callers receive a `SandboxHandle` (for per-sample containers) or `PoolHandle` (for pooled sandboxes) to interact with the environment. [evalscope/api/sandbox/service.py:39-83]()
- **Executors**: Sandboxes typically enable `python_executor` and `shell_executor` tools. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:104-110]()
- **Custom Images**: Benchmarks like `SciCode` use specialized Docker images (e.g., `scicode-benchmark:latest`) to provide necessary scientific libraries. [evalscope/benchmarks/scicode/scicode_adapter.py:73-79]()

**Sources:** [evalscope/api/sandbox/service.py:39-128](), [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:104-110](), [evalscope/benchmarks/scicode/scicode_adapter.py:73-79]()

## Metric Aggregation (Pass@k)

Code benchmarks typically report `Pass@k`. EvalScope calculates this by aggregating multiple generations for the same problem.

- **HumanEval**: Uses `mean_and_pass_at_k` aggregation. [evalscope/benchmarks/humaneval/humaneval_adapter.py:53-54]()
- **LiveCodeBench**: Uses `mean_and_pass_at_k` aggregation. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:82-83]() Evaluation results are sanitized using `convert_normal_types` for JSON compatibility. [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:186-187]()
- **SciCode**: Aggregates both `main_problem_pass_rate` and `subproblem_pass_rate` across the dataset. [evalscope/benchmarks/scicode/scicode_adapter.py:169-188]()

**Sources:** [evalscope/benchmarks/humaneval/humaneval_adapter.py:52-54](), [evalscope/benchmarks/live_code_bench/live_code_bench_adapter.py:81-83](), [evalscope/benchmarks/live_code_bench/evaluate_utils.py:183](), [evalscope/benchmarks/scicode/scicode_adapter.py:169-188]()

---

# Page: Function Calling Benchmarks

# Function Calling Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/benchmarks/acebench.md](docs/en/benchmarks/acebench.md)
- [docs/en/best_practice/general_fc.md](docs/en/best_practice/general_fc.md)
- [docs/en/best_practice/index.md](docs/en/best_practice/index.md)
- [docs/en/best_practice/index_collection.md](docs/en/best_practice/index_collection.md)
- [docs/en/third_party/toolbench.md](docs/en/third_party/toolbench.md)
- [docs/zh/benchmarks/acebench.md](docs/zh/benchmarks/acebench.md)
- [docs/zh/best_practice/general_fc.md](docs/zh/best_practice/general_fc.md)
- [docs/zh/best_practice/index.md](docs/zh/best_practice/index.md)
- [docs/zh/best_practice/index_collection.md](docs/zh/best_practice/index_collection.md)
- [docs/zh/third_party/toolbench.md](docs/zh/third_party/toolbench.md)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/benchmarks/_meta/acebench.json](evalscope/benchmarks/_meta/acebench.json)
- [evalscope/benchmarks/acebench/__init__.py](evalscope/benchmarks/acebench/__init__.py)
- [evalscope/benchmarks/acebench/acebench_adapter.py](evalscope/benchmarks/acebench/acebench_adapter.py)
- [evalscope/benchmarks/acebench/utils.py](evalscope/benchmarks/acebench/utils.py)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/general_fc/general_fc_adapter.py](evalscope/benchmarks/general_fc/general_fc_adapter.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



This page documents EvalScope's function calling and tool use evaluation capabilities. Function calling is a core capability for transforming LLMs into autonomous agents, requiring models to accurately select APIs, generate valid JSON parameters, and distinguish between casual conversation and tool-triggering instructions.

EvalScope supports several industry-standard benchmarks and specialized evaluation flows:

1.  **BFCL v3/v4** (Berkeley Function Calling Leaderboard): Comprehensive evaluation across categories including multi-turn, parallel calls, web search, and memory operations [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:44-66]().
2.  **ACEBench**: Evaluates API selection, argument filling, and handling of abnormal requests in agentic tasks [evalscope/benchmarks/acebench/acebench_adapter.py:31-52]().
3.  **ToolBench**: Static tool calling accuracy evaluation with in-domain and out-of-domain scenarios [docs/en/third_party/toolbench.md:3-9]().
4.  **GeneralFC**: A universal evaluation flow focusing on decision boundaries (call vs. not call) and parameter legality [docs/en/best_practice/general_fc.md:27-36]().
5.  **Claw-Eval**: Evaluates assistant agents on realistic personal-assistant workflows with sandbox execution and multimodal inputs [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:48-64]().
6.  **Toolathlon**: An agent benchmark for long-horizon tool use across MCP-backed (Model Context Protocol) software environments [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:148-152]().

Sources: [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:44-96](), [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:48-80](), [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:146-177](), [docs/en/best_practice/general_fc.md:1-36]()

## Tool Specification and Generation

Function calling in EvalScope uses the `ToolInfo` class for tool specifications, following the OpenAI function calling format. The system bridges natural language descriptions to structured code entities during inference.

**Tool Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserQuery["'Convert 37 degrees Celsius to Fahrenheit'"]
        DocString["'Temperature conversion'"]
    end

    subgraph "CodeEntitySpace"
        GenerateConfig["class GenerateConfig"]
        ToolInfo["class ToolInfo"]
        OpenAICompatibleAPI["class OpenAICompatibleAPI"]
    end

    UserQuery -->|intent| ToolInfo
    DocString -->|description| ToolInfo
    GenerateConfig -->|parallel_tool_calls| OpenAICompatibleAPI
    ToolInfo -->|processed_by| OpenAICompatibleAPI
    OpenAICompatibleAPI -->|calls| openai_chat_tools["openai_chat_tools()"]
```

The `GenerateConfig` class controls tool execution parameters such as `parallel_tool_calls` [evalscope/api/model/generate_config.py:106-107](). The `OpenAICompatibleAPI` handles the transformation of these tools into the format expected by the model endpoint [evalscope/models/openai_compatible.py:137-138]().

Sources: [evalscope/api/model/generate_config.py:106-107](), [evalscope/models/openai_compatible.py:114-140](), [evalscope/models/utils/openai.py:87-101]()

## BFCL v4: Agentic Function Calling

BFCL-v4 (Berkeley Function-Calling Leaderboard V4) tests building blocks for agentic applications including web search and memory operations [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:44-50]().

### Key Features
- **Scoring Categories**: Supports multiple scoring categories defined in `ALL_SCORING_CATEGORIES` [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:76]().
- **Tool Support**: Supports both native function-calling models and non-FC models via the `is_fc_model` parameter [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:85-89]().
- **Web Search**: Optional SerpAPI integration enabled via `SERPAPI_API_KEY` [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:90-94]().

The `BFCLV4Adapter` initializes an `OpenAICompletionsHandler` to manage the specialized inference requirements of the benchmark [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:175-179]().

Sources: [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:44-185]()

## GeneralFC: Decision Boundary Evaluation

The `GeneralFunctionCall` evaluation flow addresses "blurred decision boundaries"—the model's inability to distinguish between casual chat and tool instructions [docs/en/best_practice/general_fc.md:17-24]().

### Dual Verification Mechanism
1.  **Decision Accuracy**: Verifies if the model correctly determines if tools should be called based on the `should_call_tool` label [docs/en/best_practice/general_fc.md:56-58]().
2.  **Parameter Legality**: Verifies if the generated JSON conforms to the provided Schema [docs/en/best_practice/general_fc.md:31-32]().

**GeneralFC Data Flow**
```mermaid
graph LR
    record["JSONL Record"] --> adapter["GeneralFCAdapter"]
    adapter --> sample["Sample (should_call_tool)"]
    sample --> model["Model API"]
    model --> output["ModelOutput"]
    output --> metrics["F1 Score & Schema Pass Rate"]
```

Sources: [docs/en/best_practice/general_fc.md:27-36](), [docs/en/best_practice/general_fc.md:59-86]()

## Claw-Eval: Personal Assistant Workflows

Claw-Eval evaluates agents on realistic workflows requiring tool use, file access, and simulated user interactions [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:50-52]().

### Execution Sandbox
EvalScope automatically builds and runs the official Claw-Eval Docker sandbox image (`claw-eval-agent:latest`) to ensure secure and reproducible tool execution [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:78-79]().

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Asset Manager** | `prepare_claw_eval_assets` | Downloads fixtures and task manifest from ModelScope [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:30](). |
| **Runner** | `run_claw_eval_task` | Executes the task within the Docker sandbox [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:31](). |
| **Trace Loader** | `load_claw_eval_trace` | Loads JSONL traces for dashboard visualization [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:27](). |

Sources: [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:48-80](), [evalscope/benchmarks/claw_eval/claw_eval_adapter.py:118-123]()

## Toolathlon: Long-Horizon MCP Agents

Toolathlon evaluates agents across Model Context Protocol (MCP) environments. EvalScope acts as a wrapper for the official Toolathlon remote evaluation service [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:148-151]().

### Evaluation Modes
- **Private Mode**: Required for local or intranet OpenAI-compatible endpoints. EvalScope manages the WebSocket proxy for communication [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:160-161]().
- **Service Configuration**: Controlled via `ToolathlonServiceConfig`, which specifies host, port, and worker counts [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:20-21]().

Sources: [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:148-177](), [evalscope/benchmarks/toolathlon/toolathlon_adapter.py:180-205]()

## LLM Judge for Function Calling

For benchmarks requiring subjective evaluation or complex matching (like `LLM_RECALL`), EvalScope uses the `LLMJudgeMixin` [evalscope/api/mixin/llm_judge_mixin.py:17-22]().

The judge strategy is determined by `TaskConfig.judge_strategy` [evalscope/api/mixin/llm_judge_mixin.py:47-49](). If `LLM_RECALL` is selected, the system first attempts rule-based matching; if it fails or is imperfect, it invokes the `LLMJudge` to verify the tool call's semantic correctness [evalscope/api/mixin/llm_judge_mixin.py:110-123]().

Sources: [evalscope/api/mixin/llm_judge_mixin.py:17-83](), [evalscope/api/mixin/llm_judge_mixin.py:106-163]()

---

# Page: Instruction Following Benchmarks

# Instruction Following Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_eval/text/qa/example.jsonl](custom_eval/text/qa/example.jsonl)
- [docs/en/advanced_guides/custom_dataset/llm.md](docs/en/advanced_guides/custom_dataset/llm.md)
- [docs/en/benchmarks/ifbench.md](docs/en/benchmarks/ifbench.md)
- [docs/zh/advanced_guides/custom_dataset/llm.md](docs/zh/advanced_guides/custom_dataset/llm.md)
- [docs/zh/benchmarks/ifbench.md](docs/zh/benchmarks/ifbench.md)
- [evalscope/benchmarks/_meta/ifbench.json](evalscope/benchmarks/_meta/ifbench.json)
- [evalscope/benchmarks/general_mcq/general_mcq_adapter.py](evalscope/benchmarks/general_mcq/general_mcq_adapter.py)
- [evalscope/benchmarks/general_qa/general_qa_adapter.py](evalscope/benchmarks/general_qa/general_qa_adapter.py)
- [evalscope/benchmarks/ifbench/__init__.py](evalscope/benchmarks/ifbench/__init__.py)
- [evalscope/benchmarks/ifbench/evaluation_lib.py](evalscope/benchmarks/ifbench/evaluation_lib.py)
- [evalscope/benchmarks/ifbench/ifbench_adapter.py](evalscope/benchmarks/ifbench/ifbench_adapter.py)
- [evalscope/benchmarks/ifbench/instructions.py](evalscope/benchmarks/ifbench/instructions.py)
- [evalscope/benchmarks/ifbench/instructions_registry.py](evalscope/benchmarks/ifbench/instructions_registry.py)
- [evalscope/benchmarks/ifbench/instructions_util.py](evalscope/benchmarks/ifbench/instructions_util.py)
- [evalscope/benchmarks/ifeval/ifeval_adapter.py](evalscope/benchmarks/ifeval/ifeval_adapter.py)
- [evalscope/benchmarks/ifeval/instructions.py](evalscope/benchmarks/ifeval/instructions.py)
- [evalscope/benchmarks/multi_if/multi_if_adapter.py](evalscope/benchmarks/multi_if/multi_if_adapter.py)
- [evalscope/models/litellm_compatible.py](evalscope/models/litellm_compatible.py)
- [evalscope/models/model_apis.py](evalscope/models/model_apis.py)
- [evalscope/utils/import_utils.py](evalscope/utils/import_utils.py)
- [requirements/framework.txt](requirements/framework.txt)

</details>



This page describes the instruction following benchmarks supported by EvalScope. These benchmarks evaluate how well language models can follow explicit, verifiable instructions in their responses. For general benchmark information and configuration, see [LLM Benchmark Catalog](#7).

## Overview

Instruction following benchmarks test a model's ability to adhere to specific constraints when generating responses. These constraints can include formatting requirements (e.g., "write exactly 3 paragraphs"), structural requirements (e.g., "include 5 bullet points"), content requirements (e.g., "include the word 'example' at least twice"), or stylistic requirements (e.g., "start your response with 'I believe'").

EvalScope supports several instruction following benchmarks:

| Benchmark | Type | Key Features |
|-----------|------|--------------|
| `ifeval` | Verifiable Instructions | ~500 prompts with 25 types of objectively checkable instructions. [evalscope/benchmarks/ifeval/ifeval_adapter.py:23-38]() |
| `ifbench` | OOD Generalization | 58 manually curated verifiable constraints focusing on out-of-domain generalization. [evalscope/benchmarks/ifbench/ifbench_adapter.py:21-45]() |
| `multi_if` | Multilingual + Multi-turn | Instruction following in 11 languages with up to 3 conversational turns. [evalscope/benchmarks/multi_if/multi_if_adapter.py:37-64]() |

Sources: [evalscope/benchmarks/ifeval/ifeval_adapter.py:16-65](), [evalscope/benchmarks/ifbench/ifbench_adapter.py:16-60](), [evalscope/benchmarks/multi_if/multi_if_adapter.py:32-86]()

## IFEval: Instruction-Following Evaluation

IFEval (Instruction-Following Eval) is a benchmark for evaluating how well language models follow explicit, verifiable instructions. It contains prompts with specific formatting, content, or structural requirements that can be objectively verified.

### Architecture

```mermaid
graph TB
    subgraph "IFEval Benchmark System"
        Adapter["IFEvalAdapter<br/>(ifeval_adapter.py)"]
        Dataset["Dataset<br/>opencompass/ifeval"]
        Instructions["Instruction Checkers"]
    end
    
    subgraph "Sample Processing"
        Record["Raw Record<br/>{prompt, metadata}"]
        Sample["Sample<br/>input: ChatMessageUser<br/>metadata: record"]
    end
    
    subgraph "Instruction Verification System"
        Utils["process_results()<br/>(ifeval/utils.py)"]
        Checkers["Instruction Classes<br/>(ifeval/instructions.py)"]
        
        Checkers --> Lang["ResponseLanguageChecker"]
        Checkers --> Sent["NumberOfSentences"]
        Checkers --> Bullet["BulletListChecker"]
        Checkers --> Para["ParagraphChecker"]
        Checkers --> Post["PostscriptChecker"]
    end
    
    subgraph "Scoring"
        Metrics["Metrics<br/>prompt_level_strict<br/>inst_level_strict<br/>prompt_level_loose<br/>inst_level_loose"]
    end
    
    Dataset --> Adapter
    Adapter --> Record
    Record --> Sample
    Sample --> Utils
    Utils --> Checkers
    Utils --> Metrics
```

**IFEval Evaluation Flow**
The IFEval system processes prompts and verifies compliance using specialized checker classes. The `IFEvalAdapter` maps the `prompt` field to a `ChatMessageUser` [evalscope/benchmarks/ifeval/ifeval_adapter.py:74-87](). Scoring is performed via the `process_results` utility, which returns both strict and loose accuracy metrics [evalscope/benchmarks/ifeval/ifeval_adapter.py:95-111]().

Sources: [evalscope/benchmarks/ifeval/ifeval_adapter.py:66-117](), [evalscope/benchmarks/ifeval/instructions.py:1-200]()

## IFBench: Out-of-Domain Generalization

IFBench evaluates how reliably models follow novel and challenging verifiable instructions, addressing overfitting and data contamination [evalscope/benchmarks/ifbench/ifbench_adapter.py:21-24]().

### Verification System

IFBench utilizes 58 manually curated verifiable constraints [evalscope/benchmarks/ifbench/ifbench_adapter.py:34-34](). These are implemented as subclasses of the `Instruction` base class in `evalscope/benchmarks/ifbench/instructions.py`.

```mermaid
graph LR
    subgraph "IFBench Code Entity Space"
        Adapter["IFBenchAdapter<br/>(ifbench_adapter.py)"]
        EvalLib["process_results()<br/>(evaluation_lib.py)"]
        BaseInst["Instruction Class<br/>(instructions.py:66)"]
        Registry["INSTRUCTION_DICT<br/>(instructions_registry.py)"]
    end

    subgraph "Specific Checkers"
        WordCount["WordCountRangeChecker<br/>(instructions.py:88)"]
        UniqueWord["UniqueWordCountChecker<br/>(instructions.py:129)"]
        StopWord["StopWordPercentageChecker<br/>(instructions.py:168)"]
    end

    Adapter --> EvalLib
    EvalLib --> Registry
    Registry --> WordCount
    Registry --> UniqueWord
    Registry --> StopWord
    WordCount -- inherits --> BaseInst
    UniqueWord -- inherits --> BaseInst
    StopWord -- inherits --> BaseInst
```

**IFBench Checker Implementation**
Checkers like `WordCountRangeChecker` [evalscope/benchmarks/ifbench/instructions.py:88-127]() and `UniqueWordCountChecker` [evalscope/benchmarks/ifbench/instructions.py:129-166]() provide programmatic verification of constraint satisfaction. The `check_following` method in each class implements the specific logic for that constraint [evalscope/benchmarks/ifbench/instructions.py:123-127]().

Sources: [evalscope/benchmarks/ifbench/ifbench_adapter.py:76-103](), [evalscope/benchmarks/ifbench/instructions.py:66-204](), [evalscope/benchmarks/ifbench/evaluation_lib.py:42-123]()

## Multi-IF: Multilingual and Multi-Turn

Multi-IF evaluates LLM capabilities in multi-turn instruction following across 11 languages, including Chinese, English, German, and Thai [evalscope/benchmarks/multi_if/multi_if_adapter.py:17-55]().

### Multi-Turn Data Flow

The `MultiIFAdapter` inherits from `MultiTurnAdapter` [evalscope/benchmarks/multi_if/multi_if_adapter.py:87-87]() to handle conversational state. It supports up to 3 turns by default [evalscope/benchmarks/multi_if/multi_if_adapter.py:77-84]().

```mermaid
graph TD
    subgraph "Multi-IF Execution Loop"
        Start["record_to_sample()<br/>(multi_if_adapter.py:103)"]
        Prompt["build_turn_prompt()<br/>(multi_if_adapter.py:111)"]
        Complete["on_turn_complete()<br/>(multi_if_adapter.py:130)"]
        Score["match_score()<br/>(multi_if_adapter.py:156)"]
    end

    subgraph "Data Structures"
        SampleObj["Sample<br/>(metadata['step_record'])"]
        TurnRes["turn_{step}_prompt<br/>turn_{step}_instruction_id_list"]
    end

    subgraph "Verification Logic"
        Strict["gen_acc_strict()"]
        Loose["gen_acc_loose()"]
    end

    Start --> SampleObj
    SampleObj --> Prompt
    Prompt --> TurnRes
    TurnRes --> Complete
    Complete --> SampleObj
    SampleObj --> Score
    Score --> Strict
    Score --> Loose
```

1.  **Turn Prompting**: `build_turn_prompt` pulls the `turn_{step}_prompt` from metadata for the current turn and parses the JSON content [evalscope/benchmarks/multi_if/multi_if_adapter.py:111-128]().
2.  **Turn Completion**: `on_turn_complete` captures the model's response and associated instruction parameters into a `step_record` dictionary within the sample metadata [evalscope/benchmarks/multi_if/multi_if_adapter.py:130-154]().
3.  **Scoring**: `match_score` iterates through the turns stored in `step_record` to calculate per-turn strict and loose metrics using `gen_acc_strict` and `gen_acc_loose` [evalscope/benchmarks/multi_if/multi_if_adapter.py:156-194]().

Sources: [evalscope/benchmarks/multi_if/multi_if_adapter.py:87-195]()

## Dependency Management

Instruction following benchmarks require specific NLP libraries for language detection and linguistic analysis. EvalScope manages these via the `check_import` utility [evalscope/utils/import_utils.py:19-43]().

| Benchmark | Required Packages | File Reference |
|-----------|-------------------|----------------|
| `ifeval` | `langdetect`, `nltk` | [evalscope/benchmarks/ifeval/ifeval_adapter.py:70-72]() |
| `ifbench` | `emoji`, `syllapy`, `nltk` | [evalscope/benchmarks/ifbench/ifbench_adapter.py:66-68]() |
| `multi_if` | `nltk`, `langdetect`, `emoji`, `pythainlp` | [evalscope/benchmarks/multi_if/multi_if_adapter.py:93-98]() |

Sources: [evalscope/utils/import_utils.py:19-93](), [evalscope/benchmarks/ifeval/ifeval_adapter.py:68-73](), [evalscope/benchmarks/multi_if/multi_if_adapter.py:89-99]()

## Evaluation Metrics

Instruction-following adapters in this category generally report four standard metrics:

1.  **`prompt_level_strict`**: All instructions in the prompt must be followed perfectly. This is typically the `main_score_name` [evalscope/benchmarks/ifeval/ifeval_adapter.py:110-110]().
2.  **`inst_level_strict`**: Per-instruction accuracy with strict checking [evalscope/benchmarks/ifeval/ifeval_adapter.py:56-56]().
3.  **`prompt_level_loose`**: Prompt-level accuracy with some tolerance for minor deviations [evalscope/benchmarks/ifeval/ifeval_adapter.py:57-57]().
4.  **`inst_level_loose`**: Per-instruction accuracy with loose checking [evalscope/benchmarks/ifeval/ifeval_adapter.py:58-58]().

Sources: [evalscope/benchmarks/ifeval/ifeval_adapter.py:54-59](), [evalscope/benchmarks/multi_if/multi_if_adapter.py:68-73]()

---

# Page: Specialized LLM Benchmarks

# Specialized LLM Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/arxivrollbench.md](docs/en/benchmarks/arxivrollbench.md)
- [docs/en/benchmarks/arxivrollbench_full.md](docs/en/benchmarks/arxivrollbench_full.md)
- [docs/zh/benchmarks/arxivrollbench.md](docs/zh/benchmarks/arxivrollbench.md)
- [docs/zh/benchmarks/arxivrollbench_full.md](docs/zh/benchmarks/arxivrollbench_full.md)
- [docs/zh/benchmarks/locomo.md](docs/zh/benchmarks/locomo.md)
- [evalscope/api/evaluator/state.py](evalscope/api/evaluator/state.py)
- [evalscope/benchmarks/_meta/arxivrollbench.json](evalscope/benchmarks/_meta/arxivrollbench.json)
- [evalscope/benchmarks/_meta/arxivrollbench_full.json](evalscope/benchmarks/_meta/arxivrollbench_full.json)
- [evalscope/benchmarks/_meta/locomo.json](evalscope/benchmarks/_meta/locomo.json)
- [evalscope/benchmarks/aa_lcr/aa_lcr_adapter.py](evalscope/benchmarks/aa_lcr/aa_lcr_adapter.py)
- [evalscope/benchmarks/alpaca_eval/alpaca_eval_adapter.py](evalscope/benchmarks/alpaca_eval/alpaca_eval_adapter.py)
- [evalscope/benchmarks/arena_hard/arena_hard_adapter.py](evalscope/benchmarks/arena_hard/arena_hard_adapter.py)
- [evalscope/benchmarks/arxivrollbench/__init__.py](evalscope/benchmarks/arxivrollbench/__init__.py)
- [evalscope/benchmarks/arxivrollbench/arxivrollbench_adapter.py](evalscope/benchmarks/arxivrollbench/arxivrollbench_adapter.py)
- [evalscope/benchmarks/chinese_simple_qa/csimple_qa_adapter.py](evalscope/benchmarks/chinese_simple_qa/csimple_qa_adapter.py)
- [evalscope/benchmarks/data_collection/data_collection_adapter.py](evalscope/benchmarks/data_collection/data_collection_adapter.py)
- [evalscope/benchmarks/docmath/docmath_adapter.py](evalscope/benchmarks/docmath/docmath_adapter.py)
- [evalscope/benchmarks/drivelology/drivelology_writing_adapter.py](evalscope/benchmarks/drivelology/drivelology_writing_adapter.py)
- [evalscope/benchmarks/frames/frames_adapter.py](evalscope/benchmarks/frames/frames_adapter.py)
- [evalscope/benchmarks/general_arena/general_arena_adapter.py](evalscope/benchmarks/general_arena/general_arena_adapter.py)
- [evalscope/benchmarks/healthbench/__init__.py](evalscope/benchmarks/healthbench/__init__.py)
- [evalscope/benchmarks/healthbench/healthbench_adapter.py](evalscope/benchmarks/healthbench/healthbench_adapter.py)
- [evalscope/benchmarks/healthbench/utils.py](evalscope/benchmarks/healthbench/utils.py)
- [evalscope/benchmarks/hle/hle_adapter.py](evalscope/benchmarks/hle/hle_adapter.py)
- [evalscope/benchmarks/image_edit/gedit/gedit_adapter.py](evalscope/benchmarks/image_edit/gedit/gedit_adapter.py)
- [evalscope/benchmarks/locomo/__init__.py](evalscope/benchmarks/locomo/__init__.py)
- [evalscope/benchmarks/locomo/locomo_adapter.py](evalscope/benchmarks/locomo/locomo_adapter.py)
- [evalscope/benchmarks/locomo/utils.py](evalscope/benchmarks/locomo/utils.py)
- [evalscope/benchmarks/longmemeval/longmemeval_adapter.py](evalscope/benchmarks/longmemeval/longmemeval_adapter.py)
- [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py](evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py)
- [evalscope/benchmarks/openai_mrcr/__init__.py](evalscope/benchmarks/openai_mrcr/__init__.py)
- [evalscope/benchmarks/openai_mrcr/openai_mrcr_adapter.py](evalscope/benchmarks/openai_mrcr/openai_mrcr_adapter.py)
- [evalscope/benchmarks/openai_mrcr/utils.py](evalscope/benchmarks/openai_mrcr/utils.py)
- [evalscope/benchmarks/simple_qa/simple_qa_adapter.py](evalscope/benchmarks/simple_qa/simple_qa_adapter.py)
- [evalscope/benchmarks/wide_search/wide_search_adapter.py](evalscope/benchmarks/wide_search/wide_search_adapter.py)
- [evalscope/utils/logger.py](evalscope/utils/logger.py)
- [tests/benchmark/test_wide_search.py](tests/benchmark/test_wide_search.py)
- [tests/perf/test_request_generation.py](tests/perf/test_request_generation.py)
- [tests/test_logger.py](tests/test_logger.py)

</details>



This page documents EvalScope's support for long context evaluation and specialized benchmark tasks. Long context benchmarks test models' ability to process and reason over extended sequences, while specialized benchmarks evaluate performance on specific domains or task types such as safety evaluation, medical reasoning, fact-seeking accuracy (SimpleQA, HealthBench), and multi-dataset collections.

## Specialized Benchmark Data Flow

The following diagram illustrates how specialized benchmarks transition from natural language prompts to code-level execution using specific adapters and data loaders.

### From Natural Language to Code Entity Space

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserQuery["'Find the needle in this 32k context'"]
        MedicalPrompt["'Evaluate this health advice'"]
        FactQuery["'Who founded OpenAI?'"]
        ArenaQuery["'Which model answer is better?'"]
        CollectionQuery["'Run mixed benchmark suite'"]
    end

    subgraph "Code Entity Space (evalscope.benchmarks)"
        NH_Adapter["NeedleHaystackAdapter<br/>(needle_haystack_adapter.py)"]
        HB_Adapter["HealthBenchAdapter<br/>(healthbench_adapter.py)"]
        SQA_Adapter["SimpleQAAdapter<br/>(simple_qa_adapter.py)"]
        Arena_Adapter["GeneralArenaAdapter<br/>(general_arena_adapter.py)"]
        DC_Adapter["DataCollectionAdapter<br/>(data_collection_adapter.py)"]
    end

    subgraph "Execution Layer"
        DefaultEvaluator["DefaultEvaluator<br/>(evaluator.py)"]
        LLM_Judge["LLMJudge<br/>(judge.py)"]
        tiktoken["tiktoken<br/>(Token Counting)"]
    end

    UserQuery --> NH_Adapter
    MedicalPrompt --> HB_Adapter
    FactQuery --> SQA_Adapter
    ArenaQuery --> Arena_Adapter
    CollectionQuery --> DC_Adapter
    
    NH_Adapter --> DefaultEvaluator
    HB_Adapter --> LLM_Judge
    SQA_Adapter --> LLM_Judge
    Arena_Adapter --> LLM_Judge
    DC_Adapter --> DefaultEvaluator
    
    DefaultEvaluator --> LLM_Judge
```

**Sources:** [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:129-131](), [evalscope/benchmarks/simple_qa/simple_qa_adapter.py:131-133](), [evalscope/benchmarks/healthbench/healthbench_adapter.py:157-159](), [evalscope/benchmarks/general_arena/general_arena_adapter.py:87-89](), [evalscope/benchmarks/data_collection/data_collection_adapter.py:58-60]()

## Long Context Evaluation

Long context evaluation assesses models' ability to maintain coherence and retrieve information across thousands of tokens.

### Needle-in-a-Haystack (NIH)
The NIH benchmark tests a model's ability to find specific "needles" (facts) within "haystacks" (large documents) at varying depths and lengths.

*   **Implementation**: Uses `NeedleHaystackAdapter` to generate synthetic samples. [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:129-131]()
*   **Visualization**: Generates heatmaps using `matplotlib` and `seaborn`. [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:135-140]()
*   **Key Logic**:
    *   `_init_length()`: Initializes linear intervals for context lengths (default 1K to 32K) and document depths (0% to 100%) using `numpy.linspace`. [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:160-180]()
    *   `llm_match_score()`: Employs an LLM judge to verify if the model's response correctly identifies the needle. [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:270-285]()

### LongMemEval & LoCoMo
These benchmarks focus on long-term interactive memory and multi-day conversations.

*   **LongMemEval**: Evaluates memory in chat assistants across multi-session histories. It supports `oracle_context`, `long_context`, and `retrieval_log` modes. [evalscope/benchmarks/longmemeval/longmemeval_adapter.py:100-112]()
*   **LoCoMo**: Uses `locomo_f1_score` for QA evaluation. It handles different categories including `multi_hop`, `temporal`, and `adversarial` (category 5). [evalscope/benchmarks/locomo/utils.py:9-16](), [evalscope/benchmarks/locomo/utils.py:54-65]()

**Sources:** [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:41-56](), [evalscope/benchmarks/longmemeval/longmemeval_adapter.py:24-49](), [evalscope/benchmarks/locomo/utils.py:33-44]()

## Factual Knowledge & Specialist Benchmarks

### SimpleQA & Chinese-SimpleQA
Designed to measure factual accuracy for short, fact-seeking questions.

*   **SimpleQA**: Categorizes responses as `CORRECT`, `INCORRECT`, or `NOT_ATTEMPTED` using a detailed judge prompt. [evalscope/benchmarks/simple_qa/simple_qa_adapter.py:105-112]()
*   **Chinese-SimpleQA**: Localized version for Chinese world knowledge. [evalscope/benchmarks/chinese_simple_qa/csimple_qa_adapter.py:92-121]()

### HealthBench
Built with 262 physicians, this benchmark evaluates medical advice across 5,000 conversations.

*   **Metrics**: `communication_quality`, `accuracy`, `completeness`, etc. [evalscope/benchmarks/healthbench/healthbench_adapter.py:135-141]()
*   **Aggregation**: Uses `clipped_mean` for robust scoring. [evalscope/benchmarks/healthbench/healthbench_adapter.py:142]()

### Humanity's Last Exam (HLE)
A challenging expert-level benchmark where 14% of questions are multimodal.

*   **Judge Logic**: Uses a specific `JUDGE_PROMPT` to focus on meaningful differences between the response and the `correct_answer`. [evalscope/benchmarks/hle/hle_adapter.py:36-45]()
*   **Multimodal Support**: Can include image content in the `Sample` object if `include_multi_modal` is enabled. [evalscope/benchmarks/hle/hle_adapter.py:105-131]()

**Sources:** [evalscope/benchmarks/simple_qa/simple_qa_adapter.py:15-94](), [evalscope/benchmarks/healthbench/healthbench_adapter.py:102-132](), [evalscope/benchmarks/hle/hle_adapter.py:53-80]()

## Arena and Collection Systems

### General Arena
Pits models against each other to determine relative strengths.

*   **Logic**: Loads reports from previous evaluations and builds pairwise comparison samples. [evalscope/benchmarks/general_arena/general_arena_adapter.py:98-123]()
*   **ELO Calculation**: Aggregates win rates into ELO ratings using `elo` aggregation. [evalscope/benchmarks/general_arena/general_arena_adapter.py:61]()

### Data Collection Framework
A flexible framework for mixing multiple evaluation datasets into a unified suite.

*   **Implementation**: `DataCollectionAdapter` initializes sub-adapters for each dataset in the collection. [evalscope/benchmarks/data_collection/data_collection_adapter.py:107-124]()
*   **Reporting**: Generates hierarchical reports at the subset, dataset, task, and category levels. [evalscope/benchmarks/data_collection/data_collection_adapter.py:145-171]()

**Sources:** [evalscope/benchmarks/general_arena/general_arena_adapter.py:31-57](), [evalscope/benchmarks/data_collection/data_collection_adapter.py:25-50]()

## Specialized Task Architecture

The internal logic for these benchmarks involves complex state management and judge interactions.

### LLM-as-a-Judge Flow for Specialized Benchmarks

```mermaid
sequenceDiagram
    participant Adapter as SpecializedDataAdapter
    participant State as TaskState
    participant Judge as LLMJudge
    participant Metric as Score

    Adapter->>State: Extract input_text and reference
    Adapter->>Adapter: Format GRADER_TEMPLATE (e.g. SimpleQA or HealthBench)
    Adapter->>Judge: judge(prompt, system_prompt)
    Note over Judge: Model generates grading A/B/C or JSON
    Judge-->>Adapter: Return raw_response
    Adapter->>Adapter: Regex match or JSON parse
    Adapter->>Metric: Initialize Score object with extracted value
    Metric-->>Adapter: Return aggregated value
```

**Sources:** [evalscope/benchmarks/simple_qa/simple_qa_adapter.py:170-195](), [evalscope/benchmarks/chinese_simple_qa/csimple_qa_adapter.py:161-196](), [evalscope/benchmarks/hle/hle_adapter.py:139-183](), [evalscope/benchmarks/drivelology/drivelology_writing_adapter.py:146-196]()

## Summary of Specialized Benchmarks

| Benchmark | Primary Tag | Key Code Entity | Unique Feature |
|-----------|-------------|-----------------|----------------|
| **Needle-in-Haystack** | `LONG_CONTEXT` | `NeedleHaystackAdapter` | Heatmap generation via `matplotlib` |
| **SimpleQA** | `KNOWLEDGE` | `SimpleQAAdapter` | `NOT_ATTEMPTED` classification |
| **HealthBench** | `MEDICAL` | `HealthBenchAdapter` | Physician-designed rubrics & `clipped_mean` |
| **HLE** | `KNOWLEDGE` | `HLEAdapter` | 14% multimodal (image) questions |
| **Data-Collection** | `CUSTOM` | `DataCollectionAdapter` | Hierarchical multi-dataset aggregation |
| **GeneralArena** | `ARENA` | `GeneralArenaAdapter` | ELO rating calculation |
| **Drivelology** | `REASONING` | `DrivelologyNarrativeWritingAdapter` | Likert scale (1-5) scoring with BERTScore |

**Sources:** [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py:33-37](), [evalscope/benchmarks/simple_qa/simple_qa_adapter.py:97-101](), [evalscope/benchmarks/healthbench/healthbench_adapter.py:96-100](), [evalscope/benchmarks/hle/hle_adapter.py:48-52](), [evalscope/benchmarks/data_collection/data_collection_adapter.py:20-57](), [evalscope/benchmarks/general_arena/general_arena_adapter.py:26-30](), [evalscope/benchmarks/drivelology/drivelology_writing_adapter.py:75-80]()

---

# Page: Agent Benchmarks

# Agent Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/browsecomp.md](docs/en/benchmarks/browsecomp.md)
- [docs/en/benchmarks/deep_swe.md](docs/en/benchmarks/deep_swe.md)
- [docs/en/benchmarks/gdpval.md](docs/en/benchmarks/gdpval.md)
- [docs/en/benchmarks/locomo.md](docs/en/benchmarks/locomo.md)
- [docs/en/benchmarks/longmemeval.md](docs/en/benchmarks/longmemeval.md)
- [docs/en/benchmarks/mcp_atlas.md](docs/en/benchmarks/mcp_atlas.md)
- [docs/en/benchmarks/swe_bench_lite_agentic.md](docs/en/benchmarks/swe_bench_lite_agentic.md)
- [docs/en/benchmarks/swe_bench_multilingual_agentic.md](docs/en/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/en/benchmarks/swe_bench_pro.md](docs/en/benchmarks/swe_bench_pro.md)
- [docs/en/benchmarks/swe_bench_verified_agentic.md](docs/en/benchmarks/swe_bench_verified_agentic.md)
- [docs/en/benchmarks/swe_bench_verified_mini_agentic.md](docs/en/benchmarks/swe_bench_verified_mini_agentic.md)
- [docs/en/benchmarks/terminal_bench_v2.md](docs/en/benchmarks/terminal_bench_v2.md)
- [docs/en/benchmarks/terminal_bench_v2_1.md](docs/en/benchmarks/terminal_bench_v2_1.md)
- [docs/en/get_started/supported_dataset/agent.md](docs/en/get_started/supported_dataset/agent.md)
- [docs/en/third_party/swe_bench.md](docs/en/third_party/swe_bench.md)
- [docs/en/third_party/terminal_bench.md](docs/en/third_party/terminal_bench.md)
- [docs/zh/benchmarks/browsecomp.md](docs/zh/benchmarks/browsecomp.md)
- [docs/zh/benchmarks/deep_swe.md](docs/zh/benchmarks/deep_swe.md)
- [docs/zh/benchmarks/gdpval.md](docs/zh/benchmarks/gdpval.md)
- [docs/zh/benchmarks/mcp_atlas.md](docs/zh/benchmarks/mcp_atlas.md)
- [docs/zh/benchmarks/swe_bench_lite_agentic.md](docs/zh/benchmarks/swe_bench_lite_agentic.md)
- [docs/zh/benchmarks/swe_bench_multilingual_agentic.md](docs/zh/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/zh/benchmarks/swe_bench_pro.md](docs/zh/benchmarks/swe_bench_pro.md)
- [docs/zh/benchmarks/swe_bench_verified_agentic.md](docs/zh/benchmarks/swe_bench_verified_agentic.md)
- [docs/zh/benchmarks/swe_bench_verified_mini_agentic.md](docs/zh/benchmarks/swe_bench_verified_mini_agentic.md)
- [docs/zh/benchmarks/tau2_bench.md](docs/zh/benchmarks/tau2_bench.md)
- [docs/zh/benchmarks/terminal_bench_v2.md](docs/zh/benchmarks/terminal_bench_v2.md)
- [docs/zh/benchmarks/terminal_bench_v2_1.md](docs/zh/benchmarks/terminal_bench_v2_1.md)
- [docs/zh/get_started/supported_dataset/agent.md](docs/zh/get_started/supported_dataset/agent.md)
- [docs/zh/third_party/swe_bench.md](docs/zh/third_party/swe_bench.md)
- [docs/zh/third_party/terminal_bench.md](docs/zh/third_party/terminal_bench.md)
- [evalscope/agent/environments/enclave.py](evalscope/agent/environments/enclave.py)
- [evalscope/agent/strategies/swe_bench/_observation.py](evalscope/agent/strategies/swe_bench/_observation.py)
- [evalscope/api/benchmark/adapters/agent_adapter.py](evalscope/api/benchmark/adapters/agent_adapter.py)
- [evalscope/benchmarks/_meta/browsecomp.json](evalscope/benchmarks/_meta/browsecomp.json)
- [evalscope/benchmarks/_meta/deep_swe.json](evalscope/benchmarks/_meta/deep_swe.json)
- [evalscope/benchmarks/_meta/gdpval.json](evalscope/benchmarks/_meta/gdpval.json)
- [evalscope/benchmarks/_meta/mcp_atlas.json](evalscope/benchmarks/_meta/mcp_atlas.json)
- [evalscope/benchmarks/_meta/swe_bench_lite_agentic.json](evalscope/benchmarks/_meta/swe_bench_lite_agentic.json)
- [evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json](evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json)
- [evalscope/benchmarks/_meta/swe_bench_verified_agentic.json](evalscope/benchmarks/_meta/swe_bench_verified_agentic.json)
- [evalscope/benchmarks/_meta/swe_bench_verified_mini_agentic.json](evalscope/benchmarks/_meta/swe_bench_verified_mini_agentic.json)
- [evalscope/benchmarks/_meta/terminal_bench_v2.json](evalscope/benchmarks/_meta/terminal_bench_v2.json)
- [evalscope/benchmarks/_meta/terminal_bench_v2_1.json](evalscope/benchmarks/_meta/terminal_bench_v2_1.json)
- [evalscope/benchmarks/browsecomp/__init__.py](evalscope/benchmarks/browsecomp/__init__.py)
- [evalscope/benchmarks/browsecomp/browsecomp_adapter.py](evalscope/benchmarks/browsecomp/browsecomp_adapter.py)
- [evalscope/benchmarks/deep_swe/__init__.py](evalscope/benchmarks/deep_swe/__init__.py)
- [evalscope/benchmarks/deep_swe/deep_swe_adapter.py](evalscope/benchmarks/deep_swe/deep_swe_adapter.py)
- [evalscope/benchmarks/deep_swe/requirements.txt](evalscope/benchmarks/deep_swe/requirements.txt)
- [evalscope/benchmarks/deep_swe/utils.py](evalscope/benchmarks/deep_swe/utils.py)
- [evalscope/benchmarks/gaia/gaia_adapter.py](evalscope/benchmarks/gaia/gaia_adapter.py)
- [evalscope/benchmarks/gdpval/gdpval_adapter.py](evalscope/benchmarks/gdpval/gdpval_adapter.py)
- [evalscope/benchmarks/mcp_atlas/metadata.py](evalscope/benchmarks/mcp_atlas/metadata.py)
- [evalscope/benchmarks/researchrubrics/researchrubrics_adapter.py](evalscope/benchmarks/researchrubrics/researchrubrics_adapter.py)
- [evalscope/benchmarks/researchrubrics/utils.py](evalscope/benchmarks/researchrubrics/utils.py)
- [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py](evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py)
- [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py](evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py)
- [evalscope/benchmarks/tau_bench/tau2_bench/tau2_bench_adapter.py](evalscope/benchmarks/tau_bench/tau2_bench/tau2_bench_adapter.py)
- [evalscope/benchmarks/tau_bench/tau3_bench/tau3_bench_adapter.py](evalscope/benchmarks/tau_bench/tau3_bench/tau3_bench_adapter.py)
- [evalscope/benchmarks/tau_bench/tau_bench/tau_bench_adapter.py](evalscope/benchmarks/tau_bench/tau_bench/tau_bench_adapter.py)
- [evalscope/benchmarks/terminal_bench/requirements.txt](evalscope/benchmarks/terminal_bench/requirements.txt)
- [evalscope/benchmarks/terminal_bench/terminal_bench_adapter.py](evalscope/benchmarks/terminal_bench/terminal_bench_adapter.py)
- [evalscope/benchmarks/terminal_bench/utils.py](evalscope/benchmarks/terminal_bench/utils.py)
- [pyproject.toml](pyproject.toml)
- [requirements/sandbox.txt](requirements/sandbox.txt)
- [tests/agent/test_agent_integration.py](tests/agent/test_agent_integration.py)
- [tests/agent/test_t2_environment.py](tests/agent/test_t2_environment.py)
- [tests/api/test_gdpval_benchmark.py](tests/api/test_gdpval_benchmark.py)
- [tests/benchmark/test_agent.py](tests/benchmark/test_agent.py)
- [tests/benchmark/test_deep_swe.py](tests/benchmark/test_deep_swe.py)
- [tests/benchmark/test_researchrubrics.py](tests/benchmark/test_researchrubrics.py)

</details>



EvalScope provides a robust framework for evaluating AI agents on complex, multi-turn tasks that require tool use, environment interaction, and long-horizon reasoning. Unlike standard LLM benchmarks that evaluate single-turn completion, Agent Benchmarks drive an autonomous loop where the model interacts with a sandbox (e.g., Docker) to solve real-world problems.

## Supported Agent Benchmarks

EvalScope supports a wide range of industry-standard agentic datasets across coding, professional tasks, and general reasoning.

| Benchmark Name | Pretty Name | Task Categories |
|:---|:---|:---|
| `gaia` | [GAIA](../../benchmarks/gaia.md) | `Agent`, `MultiTurn`, `Reasoning` |
| `browsecomp` | [BrowseComp](../../benchmarks/browsecomp.md) | `Agent`, `Knowledge`, `QA` |
| `gdpval` | [GDPval](../../benchmarks/gdpval.md) | `Agent`, `Knowledge`, `MultiTurn` |
| `swe_bench_pro` | [SWE-bench_Pro](../../benchmarks/swe_bench_pro.md) | `Coding` |
| `deep_swe` | [DeepSWE](../../benchmarks/deep_swe.md) | `Agent`, `Coding`, `MultiTurn` |
| `swe_bench_verified_agentic` | [SWE-bench_Verified_Agentic](../../benchmarks/swe_bench_verified_agentic.md) | `Coding` |
| `terminal_bench_v2_1` | [Terminal-Bench-2.1](../../benchmarks/terminal_bench_v2_1.md) | `Coding` |
| `tau_bench` | [τ-bench](../../benchmarks/tau_bench.md) | `Agent`, `FunctionCalling`, `Reasoning` |
| `researchrubrics` | [ResearchRubrics](../../benchmarks/researchrubrics.md) | `Agent`, `MultiTurn`, `Reasoning`, `Retrieval` |
| `skillsbench` | [SkillsBench](../../benchmarks/skillsbench.md) | `Agent`, `MultiTurn` |

Sources: [docs/en/get_started/supported_dataset/agent.md:1-33](), [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:11-14]()

## System Architecture & Data Flow

Agent evaluation in EvalScope utilizes an `AgentLoop` which bridges the model's reasoning with a stateful execution environment.

### Agent Loop Logic
The `AgentLoopAdapter` orchestrates the lifecycle of a single evaluation sample. It initializes the environment, generates the initial prompt, and enters a loop where the model's output (thought + tool call) is executed in a sandbox, and the result is fed back as a new observation.

### Natural Language to Code Entity Mapping

The following diagram illustrates how high-level agent tasks are translated into specific code entities and sandbox operations within EvalScope.

**Agent Execution Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Task (e.g. GitHub Issue)"]
        Thought["Model Reasoning (Thought)"]
    end

    subgraph "Code Entity Space"
        Adapter["AgentLoopAdapter (agent_adapter.py)"]
        Env["EnclaveAgentEnvironment (enclave.py)"]
        Service["SandboxService (sandbox/service.py)"]
        Handle["SandboxHandle (sandbox/model.py)"]
    end

    subgraph "Sandbox (Docker/Enclave)"
        Bash["Bash Tool (bash.py)"]
        FileSystem["/workspace or /app"]
    end

    UserPrompt --> Adapter
    Adapter --> Thought
    Thought -->|"Parse Tool Call"| Bash
    Bash -->|"execute()"| Env
    Env -->|"create_sandbox"| Service
    Service --> Handle
    Handle -->|"execute_tool"| FileSystem
    FileSystem -->|"ExecResult"| Env
    Env -->|"Observation"| Adapter
    Adapter -->|"New Context"| Thought
```

Sources: [evalscope/api/benchmark/adapters/agent_adapter.py:1-20](), [evalscope/agent/environments/enclave.py:107-132](), [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:30-35](), [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:50-158]()

## Key Implementation Details

### SWE-bench Agentic Adapters
The agentic versions of SWE-bench (Verified, Lite, Pro, Multilingual) drive a multi-turn loop where the model acts as a software engineer.

*   **Instance Template**: Uses a specialized prompt (`INSTANCE_TEMPLATE`) that instructs the model to use bash tools to explore codebases, reproduce issues, and edit source code [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:50-158]().
*   **Docker Integration**: Uses repository-specific Docker images. For `swe_bench_pro`, it uses `jefzda/sweap-images:{tag}` [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py:1-7]().
*   **Submission Protocol**: The agent must execute a specific command: `echo COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT && cat patch.txt` to signal task completion and provide the git patch [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:143-155]().

Sources: [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:1-19](), [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py:145-165]()

### GDPval Implementation
GDPval evaluates models on realistic economically valuable work tasks (e.g., auditing, report generation).

*   **Artifact Management**: Uses `GDPvalArtifactEnvironment` to extract files written to `deliverable_files/` before the sandbox is torn down [evalscope/benchmarks/gdpval/gdpval_adapter.py:67-74]().
*   **Reference Files**: Mounts reference documents (spreadsheets, PDFs) read-only under `/reference_files` in the sandbox [evalscope/benchmarks/gdpval/gdpval_adapter.py:94-102]().
*   **Submission Package**: Generates a standardized package with `deliverable_text` and extracted files for external grading [evalscope/benchmarks/gdpval/gdpval_adapter.py:37-51]().

Sources: [evalscope/benchmarks/gdpval/gdpval_adapter.py:120-140](), [docs/en/benchmarks/gdpval.md:17-42]()

### Sandbox Environment Lifecycle
The `EnclaveAgentEnvironment` manages the per-sample sandbox lifecycle.

**Sandbox Lifecycle Diagram**
```mermaid
sequenceDiagram
    participant Adapter as AgentLoopAdapter
    participant Env as EnclaveAgentEnvironment
    participant Service as SandboxService
    participant Handle as SandboxHandle

    Adapter->>Env: exec(cmd, timeout)
    Note over Env: First call?
    Env->>Service: create_sandbox(config)
    Service-->>Env: SandboxHandle
    Env->>Handle: execute_tool("shell_executor", payload)
    Handle-->>Env: ExecutionStatus (SUCCESS/TIMEOUT)
    Env-->>Adapter: ExecResult (stdout, stderr, exit_code)
    Note over Adapter: End of Sample
    Adapter->>Env: close()
    Env->>Handle: close()
    Note over Handle: Sandbox Deleted
```

Sources: [evalscope/agent/environments/enclave.py:1-18](), [evalscope/agent/environments/enclave.py:107-166](), [tests/agent/test_t2_environment.py:126-175]()

## Configuration Examples

### Running SWE-bench Pro
This configuration executes the long-horizon software engineering benchmark with a 30-minute timeout per sample.

```python
from evalscope.config import TaskConfig, SandboxTaskConfig
from evalscope import run_task

task_cfg = TaskConfig(
    model='qwen3-max',
    datasets=['swe_bench_pro'],
    dataset_args={
        'swe_bench_pro': {
            'extra_params': {'eval_timeout': 1800}
        }
    },
    sandbox=SandboxTaskConfig(
        default_config={'platform': 'linux/amd64', 'memory_limit': '12g', 'cpu_limit': 4.0},
    )
)
run_task(task_cfg=task_cfg)
```
Sources: [tests/benchmark/test_agent.py:177-193](), [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py:164-175]()

### Running Terminal-Bench with Custom Agent
Terminal-Bench allows swapping the agent logic (e.g., using `claude-code` instead of native EvalScope inference).

```python
task_cfg = TaskConfig(
    datasets=['terminal_bench_v2_1'],
    dataset_args={
        'terminal_bench_v2_1': {
            'extra_params': {
                'agent_name': 'claude-code',
                'environment_type': 'docker',
                'max_turns': 200
            }
        }
    }
)
```
Sources: [evalscope/benchmarks/terminal_bench/terminal_bench_adapter.py:25-40](), [evalscope/benchmarks/terminal_bench/terminal_bench_adapter.py:132-155]()

## Evaluation Parameters

| Parameter | Description | Default |
|:---|:---|:---|
| `max_steps` | Maximum interaction turns per sample. | 250 (SWE), 50 (GAIA) |
| `action_protocol` | Communication format: `toolcall` (JSON) or `backticks` (Markdown). | `toolcall` |
| `environment_type` | Backend for Terminal-Bench (docker, daytona, e2b, modal). | `docker` |
| `auto_build_docker_image` | Automatically build benchmark images if missing locally. | `True` |
| `interpreter` | Command interpreter argv prefix (e.g., `['bash', '-lc']`). | `['bash', '-c']` |

Sources: [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py:168-180](), [evalscope/benchmarks/terminal_bench/terminal_bench_adapter.py:26-31](), [evalscope/agent/environments/enclave.py:158-163](), [evalscope/benchmarks/gdpval/gdpval_adapter.py:40-51]()

---

# Page: VLM Benchmark Catalog

# VLM Benchmark Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



## Purpose and Scope

This page documents the **Vision-Language Model (VLM) evaluation benchmarks** supported by EvalScope. VLM benchmarks evaluate multimodal models that process visual inputs (images, video) and audio alongside text to perform tasks such as visual question answering, mathematical reasoning with diagrams, document understanding (OCR), hallucination detection, and multimodal knowledge assessment.

EvalScope currently supports a vast array of VLM benchmarks. This page provides a high-level overview of the architecture, adapter systems, and categories, linking to detailed child pages for specific benchmark groups.

**Related pages:**
- For text-only LLM benchmarks, see [LLM Benchmark Catalog](#7)
- For multimodal knowledge/QA benchmarks, see [Multimodal Knowledge Benchmarks](#8.1)
- For visual reasoning and math benchmarks, see [Visual Reasoning Benchmarks](#8.2)
- For document and OCR benchmarks, see [OCR and Document Benchmarks](#8.3)
- For hallucination benchmarks, see [Hallucination and Perception Benchmarks](#8.4)
- For video and audio benchmarks, see [Video and Audio Benchmarks](#8.5)
- For AIGC (Text-to-Image/Video) metrics, see [AIGC Benchmarks](#8.6)

---

## VLM Benchmark Categories

VLM benchmarks in EvalScope are categorized by the primary capability they measure. The following table highlights prominent supported benchmarks:

| Benchmark Name | Task Categories | Key Metrics | Code Reference |
|----------------|----------------|-------------|----------------|
| **Knowledge** ||||
| `mmmu` / `mmmu_pro` | Knowledge, MultiModal, QA | `acc` | [tests/benchmark/test_vlm.py:46-54]() |
| `mm_bench` | Knowledge, MultiModal, QA | `acc` | [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:83-122]() |
| `cmmmu` | Chinese Knowledge, MultiModal | `acc` | [tests/benchmark/test_vlm.py:56-63]() |
| **Reasoning** ||||
| `math_vista` | Math, Reasoning, MCQ | `acc` | [tests/benchmark/test_vlm.py:66-70]() |
| `mm_star` | Vision-Dependent Reasoning | `acc` | [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-69]() |
| `olympiad_bench` | Math, Physics Reasoning | `acc` | [tests/benchmark/test_vlm.py:132-148]() |
| **OCR & Doc** ||||
| `ocr_bench` | OCR, Document QA | `acc` | [tests/benchmark/test_vlm.py:189-194]() |
| `docvqa` | Document Understanding | `anls` | [tests/benchmark/test_vlm.py:177-182]() |
| `maritime_ocr_bench`| Domain-specific OCR | `acc` | [tests/benchmark/test_vlm.py:195-199]() |
| **Video & Audio** ||||
| `mvbench` | Video Understanding | `acc` | [docs/en/get_started/supported_dataset/vlm.md:43-43]() |
| `air_bench_chat` | Audio, Instruction Following | `acc` | [docs/en/get_started/supported_dataset/vlm.md:9-9]() |
| `videomme_v2` | Video Multi-choice | `acc` | [docs/en/get_started/supported_dataset/vlm.md:57-57]() |

Sources: [docs/en/get_started/supported_dataset/vlm.md:5-63](), [tests/benchmark/test_vlm.py:46-217]()

---

## VLM Evaluation Architecture

### Multimodal Data Flow
The architecture bridges raw multimodal datasets to model-agnostic `Sample` objects. The `VisionLanguageAdapter` handles the interleaving of text, images, and video content.

Title: VLM Evaluation Logic and Entities
```mermaid
graph TB
    subgraph "Data Sources"
        Raw["Dataset Record<br/>(Dict[str, Any])"]
        Meta["BenchmarkMeta<br/>(max_image_bytes, subset_list)"]
    end
    
    subgraph "Adapter Logic (evalscope.api.benchmark.adapters)"
        VLA["VisionLanguageAdapter<br/>(Image/Video handling)"]
        MCA["MultiChoiceAdapter<br/>(MCQ Logic)"]
        RTS["record_to_sample()"]
    end
    
    subgraph "Core Entities (evalscope.api)"
        Sample["Sample<br/>(input, target, choices)"]
        CMU["ChatMessageUser"]
        CImg["ContentImage"]
        CTxt["ContentText"]
        CVid["ContentVideo"]
    end
    
    subgraph "Output & Scoring"
        MO["ModelOutput"]
        MS["match_score()"]
        Result["SampleScore"]
    end
    
    Raw --> RTS
    Meta --> VLA
    VLA --> RTS
    MCA --> RTS
    RTS --> Sample
    Sample --> CMU
    CMU --> CImg
    CMU --> CTxt
    CMU --> CVid
    MO --> MS
    Sample --> MS
    MS --> Result
```
Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-43](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:57-80](), [evalscope/api/benchmark/meta.py:14-123]()

---

## VisionLanguageAdapter System

The `VisionLanguageAdapter` is the specialized base class for all multimodal benchmarks. It provides critical utilities for handling non-textual data.

### Key Capabilities
*   **Image Compression**: Automatically handles `max_image_bytes` configuration to prevent payload errors (e.g., 413 errors) by downscaling or re-encoding images before Base64 conversion [evalscope/api/benchmark/adapters/vision_language_adapter.py:15-43]().
*   **Media Parsing**: Uses `_parse_text_with_media` to interleave text segments with `<image x>` or `<video x>` placeholders into `Content` lists [evalscope/api/benchmark/adapters/vision_language_adapter.py:58-96]().
*   **Base64 Encoding**: Provides `_image_bytes_to_base64` for standardizing image representation across different model backends [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-43]().

### Adapter Inheritance Structure

Title: Multimodal Adapter Hierarchy
```mermaid
graph TD
    subgraph "Abstract Layer"
        DA["DefaultDataAdapter"]
        VLA["VisionLanguageAdapter"]
        MCA["MultiChoiceAdapter"]
    end

    subgraph "Benchmark Implementations"
        MMB["MMBenchAdapter"]
        MMS["MMStarAdapter"]
        CCB["CCBenchAdapter"]
        OBB["OmniBenchAdapter"]
    end

    DA --> VLA
    DA --> MCA
    VLA --> MMB
    MCA --> MMB
    VLA --> MMS
    MCA --> MMS
    VLA --> CCB
    MCA --> CCB
    VLA --> OBB
```
Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-10](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:123-123](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:70-70]()

---

## Configuration and Execution

VLM evaluations are configured via `TaskConfig`. Users can specify image size limits and multimodal parameters in `dataset_args`.

### Example: Basic VLM Task
```python
from evalscope import run_task, TaskConfig

task_cfg = TaskConfig(
    model='qwen-vl-plus',
    datasets=['mmmu', 'math_vista'],
    dataset_args={
        'mmmu': {
            'subset_list': ['Math', 'Physics'],
            'max_image_bytes': '5mb'  # Limit image size
        }
    },
    limit=10
)
run_task(task_cfg)
```
Sources: [tests/benchmark/test_vlm.py:19-54](), [evalscope/api/benchmark/meta.py:117-123]()

### Specialized Parameters
Certain benchmarks like `omni_bench` allow toggling specific modalities:
*   `use_image`: Whether to include visual input [tests/benchmark/test_vlm.py:126-126]().
*   `use_audio`: Whether to include audio input [tests/benchmark/test_vlm.py:127-127]().

---

## Child Pages

For detailed lists of subsets, metric definitions, and benchmark-specific configuration examples, refer to the following sub-sections:

*   **[Multimodal Knowledge Benchmarks](#8.1)**: In-depth coverage of `MMMU`, `MMBench`, `CMMMU`, and `ScienceQA`.
*   **[Visual Reasoning Benchmarks](#8.2)**: Details on `MathVista`, `MathVision`, `CharXiv`, and `OlympiadBench`.
*   **[OCR and Document Benchmarks](#8.3)**: Focus on `OCRBench`, `DocVQA`, `ChartQA`, and `OmniDocBench`.
*   **[Hallucination and Perception Benchmarks](#8.4)**: Coverage for `POPE`, `HallusionBench`, and `BLINK`.
*   **[Video and Audio Benchmarks](#8.5)**: Evaluation of temporal and acoustic models using `MVBench`, `VideoMME`, `AIR-Bench`, and `LibriSpeech`.
*   **[AIGC Benchmarks](#8.6)**: Metrics for image/video generation and editing quality.

---

# Page: Multimodal Knowledge Benchmarks

# Multimodal Knowledge Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/llm.md](docs/en/get_started/supported_dataset/llm.md)
- [docs/en/get_started/supported_dataset/vlm.md](docs/en/get_started/supported_dataset/vlm.md)
- [docs/zh/get_started/supported_dataset/llm.md](docs/zh/get_started/supported_dataset/llm.md)
- [docs/zh/get_started/supported_dataset/vlm.md](docs/zh/get_started/supported_dataset/vlm.md)
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)
- [tests/benchmark/test_eval.py](tests/benchmark/test_eval.py)
- [tests/benchmark/test_vlm.py](tests/benchmark/test_vlm.py)

</details>



## Purpose and Scope

This page covers VLM (Vision-Language Model) benchmarks that evaluate multimodal knowledge and question-answering capabilities. Specifically, it documents major benchmarks including **MMMU**, **MMMU-Pro**, **MMStar**, **KINA**, and **CCBench** (Chinese Culture Bench). These benchmarks test models on their ability to understand and reason about visual content combined with textual information, covering diverse academic disciplines and culture-specific knowledge.

For visual reasoning and math benchmarks, see [8.2](). For OCR and document understanding, see [8.3](). For hallucination evaluation, see [8.4]().

## Overview of Benchmarks

The multimodal knowledge category includes benchmarks that assess different aspects of vision-language understanding:

| Benchmark | Standard Name | Task Categories | Subsets | Adapter Class |
|-----------|---------------|-----------------|---------|---------------|
| `mmmu` | MMMU | `Knowledge`, `MultiModal`, `QA` | 30 disciplines | `VisionLanguageAdapter` |
| `mmmu_pro` | MMMU-PRO | `Knowledge`, `MCQ`, `MultiModal` | 30 disciplines | `MMMUPROAdapter` |
| `mm_star` | MMStar | `Knowledge`, `MCQ`, `MultiModal` | 6 categories | `MMStarAdapter` |
| `kina` | KINA | `Knowledge`, `MCQ` | `default` | `DefaultDataAdapter` |
| `cc_bench` | CCBench | `Knowledge`, `MCQ`, `Culture` | `cc` | `CCBenchAdapter` |
| `mm_bench` | MMBench | `Knowledge`, `MCQ`, `QA` | `en`, `cn` | `MMBenchAdapter` |

Sources: [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:57-106](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-69](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:17-56](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:83-122](), [docs/en/get_started/supported_dataset/llm.md:73-73]()

### MMMU-Pro (Enhanced MMMU)

MMMU-Pro builds upon the original MMMU benchmark with key improvements:
1. **Multiple choice formats**: `standard (4 options)`, `standard (10 options)`, and `vision` (embedded in images) variants. [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:54-54]()
2. **Enhanced difficulty**: Designed to test genuine multimodal understanding rather than text-only shortcuts. [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:82-82]()
3. **Format Selection**: Controlled via the `dataset_format` extra parameter in `BenchmarkMeta`. [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:97-104]()

Sources: [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:62-91](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:114-115]()

### MMStar (Elite Vision-Indispensable)

MMStar is curated to ensure visual dependency, meaning questions cannot be answered correctly without analyzing the image. It covers:
- **Perception**: Coarse and fine-grained.
- **Reasoning**: Instance and logical.
- **Science & Math**: High-quality curated samples.

Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:35-54](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:24-27]()

### CCBench (Chinese Culture Bench)

An extension of MMBench designed for Chinese traditional culture. It covers:
- **Categories**: Calligraphy, Painting, Cultural Relics, Food, Historical Figures, and Scenery. [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:37-38]()
- **Language**: Primarily Chinese content. [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:32-32]()

Sources: [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:22-41]()

## Architecture and Code Entities

### Multimodal Adapter Hierarchy

The system uses a mixin-based architecture where multimodal knowledge adapters inherit from both `VisionLanguageAdapter` (for media handling) and `MultiChoiceAdapter` (for MCQ formatting).

```mermaid
classDiagram
    class DataAdapter {
        <<Abstract>>
        +record_to_sample(record)
        +match_score(prediction, reference)
    }
    class DefaultDataAdapter {
        +load_dataset()
        +process_sample_str_input()
    }
    class VisionLanguageAdapter {
        +_image_bytes_to_base64()
        +_parse_text_with_media()
        +max_image_bytes
    }
    class MultiChoiceAdapter {
        +format_prompt_template()
        +extract_answer()
        +multiple_correct
    }
    class MMMUPROAdapter {
        +dataset_format
        +record_to_sample()
    }
    class MMStarAdapter {
        +reformat_subset
        +record_to_sample()
    }
    class CCBenchAdapter {
        +record_to_sample()
    }

    DataAdapter <|-- DefaultDataAdapter
    DefaultDataAdapter <|-- VisionLanguageAdapter
    DefaultDataAdapter <|-- MultiChoiceAdapter
    VisionLanguageAdapter <.. MMMUPROAdapter
    MultiChoiceAdapter <.. MMMUPROAdapter
    VisionLanguageAdapter <.. MMStarAdapter
    MultiChoiceAdapter <.. MMStarAdapter
    VisionLanguageAdapter <.. CCBenchAdapter
    MultiChoiceAdapter <.. CCBenchAdapter
```

Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-10](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-107](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:70-70](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:57-57]()

### Data Flow: From Hub to Sample

The following diagram illustrates how a raw record is transformed into a `Sample` with interleaved multimodal content, specifically focusing on how `VisionLanguageAdapter` handles image assets.

```mermaid
sequenceDiagram
    participant Hub as "DatasetHub"
    participant Loader as "RemoteDataLoader"
    participant Adapter as "MMStarAdapter"
    participant VLBase as "VisionLanguageAdapter"

    Hub->>Loader: Raw Record (contains image bytes)
    Loader->>Adapter: record_to_sample(record)
    Adapter->>VLBase: _image_bytes_to_base64(image['bytes'])
    VLBase->>VLBase: compress_image_to_limit(max_image_bytes)
    VLBase-->>Adapter: base64_uri (with MIME header)
    Adapter->>Loader: Sample(input=[ChatMessageUser(content=[ContentText, ContentImage])])
```

Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:77-98](), [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-43](), [evalscope/api/benchmark/adapters/vision_language_adapter.py:45-56]()

## Configuration and Parameters

### Benchmark Metadata Configuration

Each benchmark is registered via the `BenchmarkMeta` dataclass, which defines its behavior in the `evalscope` framework.

| Parameter | Purpose | Example (MMStar) |
|-----------|---------|---------------------|
| `dataset_id` | Remote or local path | `evalscope/MMStar` |
| `subset_list` | List of supported subsets | `SUBSET_LIST` (6 categories) |
| `metric_list` | Metrics to calculate | `['acc']` |
| `max_image_bytes` | Image size limit for APIs | `None` (can be set to '5mb') |
| `extra_params` | Custom runtime parameters | `use_image` (for OmniBench) |

Sources: [evalscope/api/benchmark/meta.py:14-115](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:30-69](), [evalscope/api/benchmark/adapters/vision_language_adapter.py:18-18]()

### Specialized Prompts

Multimodal knowledge benchmarks often require specific formatting instructions to ensure the model outputs a parseable answer letter.

**MMStar Prompt Example:**
```text
Answer the following multiple choice question.
The last line of your response should be of the following format:
'ANSWER: [LETTER]' (without quotes)
where [LETTER] is one of A,B,C,D. Think step by step before answering.
```
Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:15-22]()

**MMMU-Pro Vision Prompt Example:**
```text
Answer the following multiple choice question in image. The last line of your response should be of the following format: 'ANSWER: [LETTER]' (without quotes) where [LETTER] is one of {letters}. Think step by step before answering.
```
Sources: [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:49-52]()

## Implementation Details

### Image Compression and Handling
The `VisionLanguageAdapter` provides a utility `_image_bytes_to_base64` which uses `compress_image_to_limit` to ensure that high-resolution images do not exceed the payload limits of external APIs. The `max_image_bytes` can be configured via `BenchmarkMeta` or `dataset_args`.

Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:20-43](), [evalscope/api/benchmark/meta.py:117-123](), [evalscope/utils/io_utils.py:14-15]()

### Multi-Media Parsing
The `_parse_text_with_media` function in `VisionLanguageAdapter` allows for complex prompts where text and media placeholders (e.g., `<image 1>`, `<video 2>`) are interleaved. It uses regular expressions to replace these placeholders with actual `ContentImage` or `ContentVideo` objects.

Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:58-96]()

### Caching and Subset Management
Benchmarks like `MMStar` and `MMMU-Pro` set `self.reformat_subset = True`. This allows the `CacheManager` to group results by the `subset_key` found in the sample metadata (e.g., specific academic subjects) rather than just the global dataset name. Caching is handled by `CacheManager`, which saves predictions and reviews to `.jsonl` files.

Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:75](), [evalscope/api/evaluator/cache.py:18-25](), [evalscope/api/evaluator/cache.py:111-125](), [evalscope/api/evaluator/cache.py:161-182]()

---

# Page: Visual Reasoning Benchmarks

# Visual Reasoning Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci_test.yaml](.github/workflows/ci_test.yaml)
- [.github/workflows/ci_test_full.yaml](.github/workflows/ci_test_full.yaml)
- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [docs/en/benchmarks/baby_vision.md](docs/en/benchmarks/baby_vision.md)
- [docs/en/benchmarks/charxiv.md](docs/en/benchmarks/charxiv.md)
- [docs/en/user_guides/aigc/t2i.md](docs/en/user_guides/aigc/t2i.md)
- [docs/zh/benchmarks/baby_vision.md](docs/zh/benchmarks/baby_vision.md)
- [docs/zh/benchmarks/charxiv.md](docs/zh/benchmarks/charxiv.md)
- [docs/zh/user_guides/aigc/t2i.md](docs/zh/user_guides/aigc/t2i.md)
- [evalscope/api/benchmark/adapters/text2image_adapter.py](evalscope/api/benchmark/adapters/text2image_adapter.py)
- [evalscope/api/metric/__init__.py](evalscope/api/metric/__init__.py)
- [evalscope/api/metric/metric.py](evalscope/api/metric/metric.py)
- [evalscope/benchmarks/_meta/baby_vision.json](evalscope/benchmarks/_meta/baby_vision.json)
- [evalscope/benchmarks/_meta/charxiv.json](evalscope/benchmarks/_meta/charxiv.json)
- [evalscope/benchmarks/baby_vision/__init__.py](evalscope/benchmarks/baby_vision/__init__.py)
- [evalscope/benchmarks/baby_vision/baby_vision_adapter.py](evalscope/benchmarks/baby_vision/baby_vision_adapter.py)
- [evalscope/benchmarks/charxiv/__init__.py](evalscope/benchmarks/charxiv/__init__.py)
- [evalscope/benchmarks/charxiv/charxiv_adapter.py](evalscope/benchmarks/charxiv/charxiv_adapter.py)
- [evalscope/benchmarks/cmmu/cmmu_adapter.py](evalscope/benchmarks/cmmu/cmmu_adapter.py)
- [evalscope/benchmarks/math_verse/math_verse_adapter.py](evalscope/benchmarks/math_verse/math_verse_adapter.py)
- [evalscope/benchmarks/math_vision/math_vision_adapter.py](evalscope/benchmarks/math_vision/math_vision_adapter.py)
- [evalscope/benchmarks/math_vista/math_vista_adapter.py](evalscope/benchmarks/math_vista/math_vista_adapter.py)
- [evalscope/benchmarks/minerva_math/minerva_math_adapter.py](evalscope/benchmarks/minerva_math/minerva_math_adapter.py)
- [evalscope/benchmarks/simple_vqa/simple_vqa_adapter.py](evalscope/benchmarks/simple_vqa/simple_vqa_adapter.py)
- [evalscope/benchmarks/text2image/evalmuse_adapter.py](evalscope/benchmarks/text2image/evalmuse_adapter.py)
- [evalscope/benchmarks/text2image/general_t2i_adapter.py](evalscope/benchmarks/text2image/general_t2i_adapter.py)
- [evalscope/cli/benchmark_info.py](evalscope/cli/benchmark_info.py)
- [requirements/aigc.txt](requirements/aigc.txt)

</details>



This page documents the visual reasoning and mathematical benchmarks supported by EvalScope for evaluating Vision-Language Models (VLMs). These benchmarks test models' ability to understand mathematical diagrams, scientific charts, geometric figures, and solve mathematical problems requiring complex visual comprehension.

---

## Overview

EvalScope supports a wide range of visual reasoning benchmarks, categorized by their focus on math, scientific charts, or fundamental perception.

| Benchmark Name | Dataset ID | Primary Task Type | Key Feature |
|----------------|------------|-------------------|-------------|
| `math_vista` | `evalscope/MathVista` | Visual Math Reasoning | 6,141 examples from 31 datasets [evalscope/benchmarks/math_vista/math_vista_adapter.py:44-49]() |
| `chartqa` | `evalscope/ChartQA` | Chart Understanding | Human-curated and generated chart QA |
| `charxiv` | `princeton-nlp/CharXiv` | Scientific Chart Reasoning | 2,323 real scientific charts from arXiv [evalscope/benchmarks/charxiv/charxiv_adapter.py:31-35]() |
| `baby_vision` | `evalscope/BabyVision` | Fundamental Perception | Tasks inspired by infant visual development [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:16-19]() |
| `math_vision` | `evalscope/MathVision` | Math Reasoning | Competition-level math across 5 difficulty levels |
| `simple_vqa` | `m-a-p/SimpleVQA` | Factual VQA | Factuality in multimodal short questions [evalscope/benchmarks/simple_vqa/simple_vqa_adapter.py:108-115]() |

Sources: [evalscope/benchmarks/math_vista/math_vista_adapter.py:26-58](), [evalscope/benchmarks/charxiv/charxiv_adapter.py:53-65](), [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:57-68](), [evalscope/benchmarks/simple_vqa/simple_vqa_adapter.py:99-122]()

---

## Evaluation Pipeline Architecture

The following diagram bridges the high-level evaluation concepts to the specific code entities used in EvalScope for visual reasoning tasks.

### System Flow: From Record to Metric
"Natural Language Space" (Concepts) to "Code Entity Space" (Implementation)

```mermaid
graph TB
    subgraph "Data Preparation (Code Entity Space)"
        Record["Dataset Record<br/>(dict)"]
        Adapter["VisionLanguageAdapter<br/>(e.g. CharXivAdapter)"]
        SampleObj["evalscope.api.dataset.Sample"]
    end
    
    subgraph "Message Construction"
        ContentTextObj["evalscope.api.messages.ContentText"]
        ContentImageObj["evalscope.api.messages.ContentImage"]
        BytesToBase64["evalscope.utils.io_utils.bytes_to_base64"]
    end
    
    subgraph "Execution & Extraction"
        VLM["VLM Model<br/>(OpenAI API / Local)"]
        Prediction["Model Output String"]
        ExtractFunc["evalscope.metrics.math.parser.extract_answer"]
    end
    
    subgraph "Scoring (Code Entity Space)"
        LLMJudge["LLM Judge<br/>(llm_match_score)"]
        MathEqual["evalscope.metrics.math.parser.math_equal"]
        MetricAcc["evalscope.api.metric.scorer.Score"]
    end
    
    Record --> Adapter
    Adapter --> SampleObj
    SampleObj --> ContentTextObj
    SampleObj --> BytesToBase64
    BytesToBase64 --> ContentImageObj
    ContentTextObj --> VLM
    ContentImageObj --> VLM
    VLM --> Prediction
    Prediction --> ExtractFunc
    ExtractFunc --> MathEqual
    Prediction --> LLMJudge
    MathEqual --> MetricAcc
    LLMJudge --> MetricAcc
```

**Visual Reasoning Evaluation Pipeline**

1.  **Record to Sample Transformation**: The `record_to_sample` method in adapters like `CharXivAdapter` [evalscope/benchmarks/charxiv/charxiv_adapter.py:82-156]() or `MathVistaAdapter` [evalscope/benchmarks/math_vista/math_vista_adapter.py:73-100]() standardizes input messages.
2.  **Content Construction**: Images are converted to base64 using `bytes_to_base64` or `_image_bytes_to_base64` [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:88]().
3.  **Model Inference**: Models are prompted to use specific formats, such as `\boxed{}` [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:54]().
4.  **Scoring Dispatch**: 
    *   **Rule-based**: Math benchmarks use `extract_answer` and numerical equivalence [evalscope/benchmarks/math_vista/math_vista_adapter.py:138-141]().
    *   **LLM-as-Judge**: Complex reasoning benchmarks like `CharXiv` [evalscope/benchmarks/charxiv/charxiv_adapter.py:158-170]() and `BabyVision` [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:74]() use LLM judges with specialized rubrics.

Sources: [evalscope/benchmarks/math_vista/math_vista_adapter.py:68-141](), [evalscope/benchmarks/charxiv/charxiv_adapter.py:66-170](), [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:69-130]()

---

## Benchmark Implementations

### MathVista
`MathVistaAdapter` handles mathematical reasoning in visual contexts. It supports both multiple-choice and free-form questions [evalscope/benchmarks/math_vista/math_vista_adapter.py:37-41]().

*   **Prompting**: Uses `OPEN_PROMPT` with `\boxed{}` instructions [evalscope/benchmarks/math_vista/math_vista_adapter.py:16]().
*   **Metric**: Configured with `acc` where `numeric=True` for numerical equivalence checking [evalscope/benchmarks/math_vista/math_vista_adapter.py:60-62]().

### CharXiv
A NeurIPS 2024 benchmark evaluating models on realistic scientific charts from arXiv papers [evalscope/benchmarks/charxiv/charxiv_adapter.py:18-21]().

*   **Sample Expansion**: Each chart record is expanded into 5 samples: 4 descriptive questions (e.g., titles, axes) and 1 reasoning question [evalscope/benchmarks/charxiv/charxiv_adapter.py:69-72]().
*   **Judge Protocol**: Implements `llm_match_score` using official CharXiv grading rubrics based on question type [evalscope/benchmarks/charxiv/charxiv_adapter.py:158-170]().

### BabyVision
Evaluates fundamental visual abilities (fine-grained discrimination, spatial perception) inspired by early childhood development [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:16-19]().

*   **Answer Types**: Handles both `choice` and `blank` (fill-in-the-blank) types [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:31]().
*   **LLM Judge**: Sets `llm_judge_default = True` to evaluate open-ended and choice answers uniformly [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:74]().

### Benchmark Routing Logic

```mermaid
graph LR
    subgraph "Adapter Logic (Code Entity Space)"
        InputRecord["record (Dict)"]
        Adapter["VisionLanguageAdapter"]
        
        subgraph "Record Expansion"
            Single["record_to_sample<br/>(1:1 mapping)"]
            Multi["record_to_sample<br/>(1:N mapping)"]
        end
        
        subgraph "Metric Selection"
            RuleBased["acc (numeric=True)"]
            JudgeBased["llm_match_score"]
        end
    end
    
    InputRecord --> Adapter
    Adapter --> Single
    Adapter --> Multi
    
    Single -- "MathVista" --> RuleBased
    Multi -- "CharXiv" --> JudgeBased
```

Sources: [evalscope/benchmarks/math_vista/math_vista_adapter.py:68-100](), [evalscope/benchmarks/charxiv/charxiv_adapter.py:82-156](), [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:81-130]()

---

## Configuration and Usage

### Example: Running Visual Reasoning Benchmarks
You can evaluate VLMs using the `run_task` API with specific `TaskConfig`.

```python
from evalscope import TaskConfig, run_task
from evalscope.constants import EvalType

task_cfg = TaskConfig(
    model='qwen-vl-plus',
    eval_type=EvalType.OPENAI_API,
    datasets=['math_vista', 'charxiv', 'baby_vision'],
    dataset_args={
        'charxiv': {'subset_list': ['descriptive', 'reasoning']},
        'baby_vision': {'subset_list': ['Spatial Perception']}
    },
    judge_model_args={
        'model': 'gpt-4o',
        'api_key': 'YOUR_API_KEY'
    }
)

run_task(task_cfg)
```

### Specialized Parameters
*   **`llm_judge_default`**: When set to `True` in the adapter class, the benchmark will automatically trigger the LLM judge system for scoring [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:74]().
*   **`subset_key`**: Used in `Sample` to categorize results by fine-grained categories (e.g., `descriptive` vs `reasoning` in CharXiv) [evalscope/benchmarks/charxiv/charxiv_adapter.py:120]().
*   **`numeric=True`**: Enables numeric equivalence checking in the accuracy metric, crucial for math tasks where `1/2` and `0.5` are both correct [evalscope/benchmarks/math_vista/math_vista_adapter.py:61]().

Sources: [evalscope/benchmarks/charxiv/charxiv_adapter.py:62-75](), [evalscope/benchmarks/baby_vision/baby_vision_adapter.py:65-74](), [evalscope/benchmarks/math_vista/math_vista_adapter.py:59-66]()

---

# Page: OCR and Document Benchmarks

# OCR and Document Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/maritime_ocr_bench.md](docs/en/benchmarks/maritime_ocr_bench.md)
- [docs/zh/benchmarks/maritime_ocr_bench.md](docs/zh/benchmarks/maritime_ocr_bench.md)
- [evalscope/benchmarks/_meta/maritime_ocr_bench.json](evalscope/benchmarks/_meta/maritime_ocr_bench.json)
- [evalscope/benchmarks/maritime_ocr_bench/__init__.py](evalscope/benchmarks/maritime_ocr_bench/__init__.py)
- [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py](evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py)
- [evalscope/benchmarks/maritime_ocr_bench/requirements.txt](evalscope/benchmarks/maritime_ocr_bench/requirements.txt)
- [evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py](evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py)
- [evalscope/benchmarks/maritime_ocr_bench/scoring/__init__.py](evalscope/benchmarks/maritime_ocr_bench/scoring/__init__.py)
- [evalscope/benchmarks/maritime_ocr_bench/scoring/spotting_json_quantization_eval.py](evalscope/benchmarks/maritime_ocr_bench/scoring/spotting_json_quantization_eval.py)
- [evalscope/benchmarks/omnidoc_bench/end2end_eval.py](evalscope/benchmarks/omnidoc_bench/end2end_eval.py)
- [evalscope/benchmarks/omnidoc_bench/metrics.py](evalscope/benchmarks/omnidoc_bench/metrics.py)
- [evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py](evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py)
- [evalscope/benchmarks/omnidoc_bench/utils.py](evalscope/benchmarks/omnidoc_bench/utils.py)
- [evalscope/benchmarks/swe_bench/build_images.py](evalscope/benchmarks/swe_bench/build_images.py)
- [evalscope/benchmarks/swe_bench/swe_bench_adapter.py](evalscope/benchmarks/swe_bench/swe_bench_adapter.py)
- [evalscope/benchmarks/swe_bench/utils.py](evalscope/benchmarks/swe_bench/utils.py)

</details>



This page documents the OCR (Optical Recognition) and document understanding benchmarks supported by EvalScope. These benchmarks evaluate vision-language models (VLMs) on their ability to extract, interpret, and reason about text and structured content in images of documents, forms, charts, and maritime materials.

## Supported Benchmarks Overview

EvalScope supports several major OCR and document understanding benchmarks through the Native Backend:

| Benchmark Name | Dataset ID | Task Categories | Primary Focus |
|---------------|------------|-----------------|---------------|
| **OCRBench** | `ocr_bench` | Knowledge, MultiModal, QA | Comprehensive OCR evaluation across 5 components |
| **OCRBench-v2** | `ocr_bench_v2` | Knowledge, MultiModal, QA | Large-scale bilingual text-centric benchmark |
| **DocVQA** | `docvqa` | Knowledge, MultiModal, QA | Question answering on document images |
| **OmniDocBench** | `omni_doc_bench` | Knowledge, MultiModal, QA | Document parsing (9 types, 4 layouts, 1,355 pages) |
| **Maritime-OCR-Bench** | `maritime_ocr_bench` | MultiModal, QA | 1,888 samples across VQA, IE, and text spotting |
| **SWE-bench Verified**| `swe_bench_verified` | Coding | Real-world GitHub issue resolution (500 samples) |

Sources: [evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py:44-52](), [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:39-48](), [evalscope/benchmarks/swe_bench/swe_bench_adapter.py:15-23]()

## Benchmark Architecture

```mermaid
graph TB
    subgraph "EvalScope_Core_Space"
        TaskConfig["TaskConfig (evalscope.config.TaskConfig)"]
        DefaultEvaluator["DefaultEvaluator (evalscope.api.evaluator.DefaultEvaluator)"]
    end
    
    subgraph "OCR_Adapter_Space"
        MaritimeOCRBenchAdapter["MaritimeOCRBenchAdapter (evalscope.benchmarks.maritime_ocr_bench.maritime_ocr_bench_adapter.MaritimeOCRBenchAdapter)"]
        OmniDocBenchAdapter["OmniDocBenchAdapter (evalscope.benchmarks.omnidoc_bench.omnidoc_bench_adapter.OmniDocBenchAdapter)"]
        SWEBenchVerifiedAdapter["SWEBenchVerifiedAdapter (evalscope.benchmarks.swe_bench.swe_bench_adapter.SWEBenchVerifiedAdapter)"]
    end
    
    subgraph "Scoring_Entity_Space"
        End2EndEvaluator["End2EndEvaluator (evalscope.benchmarks.omnidoc_bench.end2end_eval.End2EndEvaluator)"]
        IEScorer["evaluate_ie_sample (evalscope.benchmarks.maritime_ocr_bench.scoring.IE_eval.evaluate_ie_sample)"]
        EvalInstance["eval_instance (evalscope.benchmarks.swe_bench.utils.eval_instance)"]
    end
    
    TaskConfig --> DefaultEvaluator
    DefaultEvaluator --> MaritimeOCRBenchAdapter
    DefaultEvaluator --> OmniDocBenchAdapter
    DefaultEvaluator --> SWEBenchVerifiedAdapter
    
    OmniDocBenchAdapter -- "instantiates" --> End2EndEvaluator
    MaritimeOCRBenchAdapter -- "calls" --> IEScorer
    SWEBenchVerifiedAdapter -- "calls" --> EvalInstance
```

**Benchmark Component Integration**

This diagram associates system names with code entities, showing how OCR and document benchmarks integrate with EvalScope's evaluation pipeline. Each benchmark uses a dedicated adapter that connects to specialized scoring logic.

Sources: [evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py:111-114](), [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:72-75](), [evalscope/benchmarks/swe_bench/swe_bench_adapter.py:82-85]()

## OmniDocBench Implementation

OmniDocBench evaluates document parsing accuracy across complex layouts. The `OmniDocBenchAdapter` provides a `PROMPT_TEMPLATE` that instructs models to convert PDF images to Markdown with LaTeX for formulas and HTML for tables [evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py:17-41]().

### Data Flow and Scoring

```mermaid
sequenceDiagram
    participant Adapter as OmniDocBenchAdapter
    participant Model as VLM_Inference
    participant Evaluator as End2EndEvaluator
    participant Utils as omnidoc_bench/utils.py
    
    Adapter->>Model: Sends ChatMessageUser with ContentImage
    Model-->>Adapter: Returns Markdown String
    Adapter->>Evaluator: score() via aggregate_scores()
    Evaluator->>Evaluator: get_matched_elements()
    Evaluator->>Utils: normalized_html_table()
    Evaluator->>Utils: textblock2unicode()
    Evaluator-->>Adapter: Returns AggScore (Edit_dist, BLEU, TEDS)
```

**OmniDocBench Evaluation Sequence**

The `End2EndEvaluator` handles complex layout matching [evalscope/benchmarks/omnidoc_bench/end2end_eval.py:12-21](). It processes truncated text blocks by merging them based on reading order annotations [evalscope/benchmarks/omnidoc_bench/end2end_eval.py:50-83](). It uses specialized normalization for formulas (filtering LaTeX commands like `\mathbf`) and tables (converting `th` to `td`) [evalscope/benchmarks/omnidoc_bench/utils.py:115-178]().

Sources: [evalscope/benchmarks/omnidoc_bench/omnidoc_bench_adapter.py:146-178](), [evalscope/benchmarks/omnidoc_bench/end2end_eval.py:41-44](), [evalscope/benchmarks/omnidoc_bench/utils.py:115-151]()

## Maritime-OCR-Bench

Maritime-OCR-Bench assesses multimodal capabilities on 1,888 curated samples [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:44-48]().

### Task Types and Metrics

| Task Type | Description | Metric Logic |
|-----------|-------------|--------------|
| **VQA** | Visual Question Answering | Multi-dimensional text similarity |
| **IE** | Information Extraction | `0.5 * text_coverage + 0.5 * json_strict` |
| **parsing** | Text recognition | Edit distance, char F1, LCS F1 |
| **json1/2** | Structured Text Spotting | `0.7 * DIoU + 0.3 * text_score` |

Sources: [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:52-63](), [evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py:8-10]()

### Information Extraction (IE) Scoring
The `evaluate_ie_sample` function performs strict JSON validation. It strips Markdown code fences and requires a complete JSON payload without trailing text [evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py:32-48](). The coverage score is calculated using `SequenceMatcher` to ensure the solution text exists within the model's output [evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py:51-67]().

Sources: [evalscope/benchmarks/maritime_ocr_bench/scoring/IE_eval.py:70-97](), [evalscope/benchmarks/maritime_ocr_bench/scoring/spotting_json_quantization_eval.py:162-230]()

## SWE-bench Verified Implementation

While primarily a coding benchmark, `swe_bench_verified` is integrated as a document-driven engineering task where models resolve GitHub issues from repository context [evalscope/benchmarks/swe_bench/swe_bench_adapter.py:23-30]().

### Image and Environment Management

```mermaid
graph LR
    subgraph "Docker_Execution_Space"
        BuildImages["build_images (evalscope.benchmarks.swe_bench.build_images.build_images)"]
        PullImage["_pull_image (evalscope.benchmarks.swe_bench.build_images._pull_image)"]
        BuildContainer["build_container (evalscope.benchmarks.swe_bench.build_images.build_container)"]
    end
    
    subgraph "Architecture_Resolution"
        ResolveArch["resolve_swebench_arch (evalscope.benchmarks.swe_bench.utils.resolve_swebench_arch)"]
    end
    
    BuildImages --> ResolveArch
    BuildImages --> PullImage
    PullImage --> BuildContainer
```

**SWE-bench Environment Lifecycle**

The benchmark uses `build_images` to prepare Docker environments [evalscope/benchmarks/swe_bench/build_images.py:14-21](). It supports pulling remote images from DockerHub (default namespace `swebench`) and automatically resolves the system architecture (`arm64` or `x86_64`) [evalscope/benchmarks/swe_bench/utils.py:25-33]().

Sources: [evalscope/benchmarks/swe_bench/swe_bench_adapter.py:141-150](), [evalscope/benchmarks/swe_bench/build_images.py:78-93](), [evalscope/benchmarks/swe_bench/utils.py:84-109]()

## Image Processing and Normalization

For multimodal OCR tasks, EvalScope ensures images are compatible with model service limits. The `MaritimeOCRBenchAdapter` includes logic to normalize images:
- **Constraints**: Max side of 4096px, max aspect ratio of 180.0, and max size of ~1.5MB [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:21-25]().
- **Normalization**: Images exceeding these limits are resized using `PIL.Image` while maintaining aspect ratio and converted to RGB [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:179-210]().

Sources: [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:21-25](), [evalscope/benchmarks/maritime_ocr_bench/maritime_ocr_bench_adapter.py:179-210]()

---

# Page: Hallucination and Perception Benchmarks

# Hallucination and Perception Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [AGENTS.md](AGENTS.md)
- [docs/en/advanced_guides/sandbox.md](docs/en/advanced_guides/sandbox.md)
- [docs/en/benchmarks/skillsbench.md](docs/en/benchmarks/skillsbench.md)
- [docs/en/third_party/skillsbench.md](docs/en/third_party/skillsbench.md)
- [evalscope/api/benchmark/adapters/multi_choice_adapter.py](evalscope/api/benchmark/adapters/multi_choice_adapter.py)
- [evalscope/api/benchmark/adapters/vision_language_adapter.py](evalscope/api/benchmark/adapters/vision_language_adapter.py)
- [evalscope/api/benchmark/meta.py](evalscope/api/benchmark/meta.py)
- [evalscope/api/evaluator/cache.py](evalscope/api/evaluator/cache.py)
- [evalscope/api/messages/chat_message.py](evalscope/api/messages/chat_message.py)
- [evalscope/benchmarks/hallusion_bench/__init__.py](evalscope/benchmarks/hallusion_bench/__init__.py)
- [evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py](evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py)
- [evalscope/benchmarks/mm_bench/__init__.py](evalscope/benchmarks/mm_bench/__init__.py)
- [evalscope/benchmarks/mm_bench/mm_bench_adapter.py](evalscope/benchmarks/mm_bench/mm_bench_adapter.py)
- [evalscope/benchmarks/mm_star/__init__.py](evalscope/benchmarks/mm_star/__init__.py)
- [evalscope/benchmarks/mm_star/mm_star_adapter.py](evalscope/benchmarks/mm_star/mm_star_adapter.py)
- [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py](evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py)
- [evalscope/benchmarks/omni_bench/omni_bench_adapter.py](evalscope/benchmarks/omni_bench/omni_bench_adapter.py)
- [evalscope/benchmarks/pope/__init__.py](evalscope/benchmarks/pope/__init__.py)
- [evalscope/benchmarks/pope/pope_adapter.py](evalscope/benchmarks/pope/pope_adapter.py)
- [evalscope/utils/io_utils.py](evalscope/utils/io_utils.py)

</details>



## Purpose and Scope

This page documents the hallucination detection and visual perception benchmarks available in EvalScope for evaluating Vision-Language Models (VLMs). These benchmarks specifically test two critical capabilities:

1. **Hallucination Detection**: Measuring whether VLMs incorrectly claim the presence of objects or information not actually present in images.
2. **Visual Perception**: Evaluating core computer vision abilities such as object localization, counting, spatial reasoning, and visual correspondence.

EvalScope provides native adapters for these benchmarks, handling the complex data flow from multimodal input to multi-metric aggregation.

---

## Overview of Hallucination and Perception Evaluation

Hallucination in VLMs occurs when models generate descriptions or answers that are not grounded in the actual visual content. Perception evaluation tests fundamental visual understanding abilities. EvalScope provides several primary benchmarks in this category:

| Benchmark | Type | Task Format | Primary Focus |
|-----------|------|-------------|---------------|
| `pope` | Hallucination | Yes/No QA | Object existence verification |
| `hallusion_bench` | Hallucination | Yes/No QA | Language hallucination & visual illusion |
| `mm_star` | Perception/Reasoning | Multiple-choice | Visual dependency and elite reasoning |
| `mm_bench` | Perception/Knowledge | Multiple-choice | 20 fine-grained ability dimensions |

Sources: [evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py:19-57](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:32-68](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:85-121]()

---

## System Integration Architecture

The following diagram illustrates the relationship between the benchmark registration system and the specific VLM adapters.

**Benchmark Adapter Hierarchy**:
```mermaid
graph TB
    subgraph "Code Entity Space: Registry"
        ["BenchmarkMeta"]
        ["@register_benchmark"]
    end
    
    subgraph "Code Entity Space: Adapters"
        ["VisionLanguageAdapter"]
        ["MultiChoiceAdapter"]
        
        ["CCBenchAdapter"]
        ["MMBenchAdapter"]
        ["MMStarAdapter"]
        ["HallusionBenchAdapter"]
        ["MMMUPROAdapter"]
        
        ["VisionLanguageAdapter"] --> ["CCBenchAdapter"]
        ["VisionLanguageAdapter"] --> ["MMBenchAdapter"]
        ["VisionLanguageAdapter"] --> ["MMStarAdapter"]
        ["VisionLanguageAdapter"] --> ["HallusionBenchAdapter"]
        ["VisionLanguageAdapter"] --> ["MMMUPROAdapter"]
        
        ["MultiChoiceAdapter"] --> ["CCBenchAdapter"]
        ["MultiChoiceAdapter"] --> ["MMBenchAdapter"]
        ["MultiChoiceAdapter"] --> ["MMStarAdapter"]
        ["MultiChoiceAdapter"] --> ["MMMUPROAdapter"]
    end
    
    subgraph "Natural Language Space: Benchmarks"
        ["POPE Benchmark"]
        ["HallusionBench"]
        ["MMStar (Perception)"]
        ["MMMU-PRO"]
    end
    
    ["@register_benchmark"] --> ["BenchmarkMeta"]
    ["BenchmarkMeta"] --> ["CCBenchAdapter"]
    ["BenchmarkMeta"] --> ["MMBenchAdapter"]
    ["BenchmarkMeta"] --> ["MMStarAdapter"]
    ["BenchmarkMeta"] --> ["HallusionBenchAdapter"]
    ["BenchmarkMeta"] --> ["MMMUPROAdapter"]
    
    ["POPE Benchmark"] -.-> ["VisionLanguageAdapter"]
    ["HallusionBench"] -.-> ["HallusionBenchAdapter"]
    ["MMStar (Perception)"] -.-> ["MMStarAdapter"]
    ["MMMU-PRO"] -.-> ["MMMUPROAdapter"]
```

Sources: [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-10](), [evalscope/api/benchmark/adapters/multi_choice_adapter.py:15-15](), [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:57-57](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:70-70](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-107]()

---

## HallusionBench: Language Hallucination and Visual Illusion

### Benchmark Overview

HallusionBench evaluates both language hallucination (incorrect textual descriptions) and visual illusion (misinterpreting visual elements). It uses grouped accuracy metrics to provide a more robust evaluation than simple per-question accuracy.

**Dataset Configuration**:
- **Benchmark Name**: `hallusion_bench`
- **Dataset ID**: `lmms-lab/HallusionBench`
- **Metric List**: `aAcc` (Answer-level), `qAcc` (Question-level), `fAcc` (Figure-level)
- **Aggregation**: `f1`
- **Eval Split**: `image`

Sources: [evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py:18-57]()

### Implementation Details

The `HallusionBenchAdapter` implements custom logic for matching scores and aggregating results based on hierarchical metadata (category, subcategory, set_id, figure_id).

**HallusionBench Processing Pipeline**:
```mermaid
graph LR
    subgraph "Code Entity Space: HallusionBenchAdapter"
        ["record_to_sample()"]
        ["match_score()"]
        ["aggregate_scores()"]
    end

    subgraph "Data Structures"
        ["Sample (VLM)"]
        ["SampleScore"]
        ["AggScore"]
    end

    subgraph "Logic Flow"
        ["bytes_to_base64()"]
        ["compute_group_accuracy()"]
    end

    ["record_to_sample()"] --> ["bytes_to_base64()"]
    ["bytes_to_base64()"] --> ["Sample (VLM)"]
    ["Sample (VLM)"] --> ["match_score()"]
    ["match_score()"] --> ["SampleScore"]
    ["SampleScore"] --> ["aggregate_scores()"]
    ["aggregate_scores()"] --> ["compute_group_accuracy()"]
    ["compute_group_accuracy()"] --> ["AggScore"]
```

Sources: [evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py:64-124](), [evalscope/api/benchmark/adapters/vision_language_adapter.py:45-56]()

---

## Perception and Reasoning: MMStar and MMBench

EvalScope integrates benchmarks like **MMStar** and **MMBench** to evaluate high-level perception and reasoning where visual understanding is indispensable.

### MMStar: Visual Dependency
MMStar ensures that questions cannot be answered without the image, preventing models from relying on language priors.
- **Subsets**: `coarse perception`, `fine-grained perception`, `instance reasoning`, `logical reasoning`, `math`, `science & technology`.
- **Implementation**: `MMStarAdapter` inherits from `VisionLanguageAdapter` and `MultiChoiceAdapter`. It uses a specific prompt template requiring step-by-step reasoning and a formatted answer line.

Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:15-27](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:70-70]()

### MMBench: Fine-grained Abilities
MMBench evaluates 20 fine-grained dimensions using a CircularEval strategy.
- **Subsets**: `cn` (Chinese), `en` (English).
- **Implementation**: `MMBenchAdapter` processes records into `Sample` objects. It combines hints and questions into the prompt text via `MultipleChoiceTemplate.SINGLE_ANSWER_COT`.

Sources: [evalscope/benchmarks/mm_bench/mm_bench_adapter.py:116-151]()

---

## Multimodal Knowledge: MMMU-PRO

### Benchmark Overview
MMMU-PRO is an enhanced version of MMMU designed to test genuine multimodal understanding by embedding questions in images or providing up to 7 images per sample.

**Key Features**:
- **Dataset ID**: `AI-ModelScope/MMMU_Pro`
- **Extra Params**: `dataset_format` (standard 4 options, standard 10 options, vision).
- **Multi-Image Support**: Handles `image_1` through `image_7` using `_parse_text_with_images`.

Sources: [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:92-105](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:138-150]()

---

## Usage Examples

### Running HallusionBench Evaluation
```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

config = TaskConfig(
    model='qwen-vl-max',
    datasets=['hallusion_bench'],
    limit=10,
    use_cache=True
)

run_task(config)
```

Sources: [evalscope/benchmarks/hallusion_bench/hallusion_bench_adapter.py:19-19](), [evalscope/api/evaluator/cache.py:18-25]()

### Running MMStar Perception
```python
from evalscope.run import run_task

task_cfg = {
    'model': 'qwen-vl-plus',
    'datasets': ['mm_star'],
    'dataset_args': {
        'subset_list': ['fine-grained perception', 'logical reasoning']
    },
    'limit': 20
}
run_task(task_cfg)
```

Sources: [evalscope/benchmarks/mm_star/mm_star_adapter.py:24-27](), [evalscope/benchmarks/mm_star/mm_star_adapter.py:77-98]()

---

# Page: Video and Audio Benchmarks

# Video and Audio Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/air_bench_chat.md](docs/en/benchmarks/air_bench_chat.md)
- [docs/en/benchmarks/air_bench_foundation.md](docs/en/benchmarks/air_bench_foundation.md)
- [docs/en/benchmarks/msr_vtt.md](docs/en/benchmarks/msr_vtt.md)
- [docs/en/benchmarks/msvd.md](docs/en/benchmarks/msvd.md)
- [docs/en/benchmarks/mvbench.md](docs/en/benchmarks/mvbench.md)
- [docs/en/benchmarks/tvbench.md](docs/en/benchmarks/tvbench.md)
- [docs/en/benchmarks/videomme_v2.md](docs/en/benchmarks/videomme_v2.md)
- [docs/zh/benchmarks/air_bench_chat.md](docs/zh/benchmarks/air_bench_chat.md)
- [docs/zh/benchmarks/air_bench_foundation.md](docs/zh/benchmarks/air_bench_foundation.md)
- [docs/zh/benchmarks/msr_vtt.md](docs/zh/benchmarks/msr_vtt.md)
- [docs/zh/benchmarks/msvd.md](docs/zh/benchmarks/msvd.md)
- [docs/zh/benchmarks/mvbench.md](docs/zh/benchmarks/mvbench.md)
- [docs/zh/benchmarks/tvbench.md](docs/zh/benchmarks/tvbench.md)
- [docs/zh/benchmarks/videomme_v2.md](docs/zh/benchmarks/videomme_v2.md)
- [evalscope/api/messages/content.py](evalscope/api/messages/content.py)
- [evalscope/benchmarks/_meta/air_bench_chat.json](evalscope/benchmarks/_meta/air_bench_chat.json)
- [evalscope/benchmarks/_meta/air_bench_foundation.json](evalscope/benchmarks/_meta/air_bench_foundation.json)
- [evalscope/benchmarks/_meta/msr_vtt.json](evalscope/benchmarks/_meta/msr_vtt.json)
- [evalscope/benchmarks/_meta/msvd.json](evalscope/benchmarks/_meta/msvd.json)
- [evalscope/benchmarks/_meta/mvbench.json](evalscope/benchmarks/_meta/mvbench.json)
- [evalscope/benchmarks/_meta/tvbench.json](evalscope/benchmarks/_meta/tvbench.json)
- [evalscope/benchmarks/_meta/videomme_v2.json](evalscope/benchmarks/_meta/videomme_v2.json)
- [evalscope/benchmarks/air_bench/__init__.py](evalscope/benchmarks/air_bench/__init__.py)
- [evalscope/benchmarks/air_bench/air_bench_chat_adapter.py](evalscope/benchmarks/air_bench/air_bench_chat_adapter.py)
- [evalscope/benchmarks/air_bench/air_bench_foundation_adapter.py](evalscope/benchmarks/air_bench/air_bench_foundation_adapter.py)
- [evalscope/benchmarks/air_bench/utils.py](evalscope/benchmarks/air_bench/utils.py)
- [evalscope/benchmarks/common_voice_15/common_voice_15_adapter.py](evalscope/benchmarks/common_voice_15/common_voice_15_adapter.py)
- [evalscope/benchmarks/fleurs/__init__.py](evalscope/benchmarks/fleurs/__init__.py)
- [evalscope/benchmarks/fleurs/fleurs_adapter.py](evalscope/benchmarks/fleurs/fleurs_adapter.py)
- [evalscope/benchmarks/librispeech/__init__.py](evalscope/benchmarks/librispeech/__init__.py)
- [evalscope/benchmarks/librispeech/librispeech_adapter.py](evalscope/benchmarks/librispeech/librispeech_adapter.py)
- [evalscope/benchmarks/msr_vtt/msr_vtt_adapter.py](evalscope/benchmarks/msr_vtt/msr_vtt_adapter.py)
- [evalscope/benchmarks/msvd/msvd_adapter.py](evalscope/benchmarks/msvd/msvd_adapter.py)
- [evalscope/benchmarks/mvbench/mvbench_adapter.py](evalscope/benchmarks/mvbench/mvbench_adapter.py)
- [evalscope/benchmarks/torgo/__init__.py](evalscope/benchmarks/torgo/__init__.py)
- [evalscope/benchmarks/torgo/torgo_adapter.py](evalscope/benchmarks/torgo/torgo_adapter.py)
- [evalscope/benchmarks/tvbench/tvbench_adapter.py](evalscope/benchmarks/tvbench/tvbench_adapter.py)
- [evalscope/benchmarks/videomme_v2/videomme_v2_adapter.py](evalscope/benchmarks/videomme_v2/videomme_v2_adapter.py)
- [evalscope/utils/url_utils.py](evalscope/utils/url_utils.py)

</details>



This page details the implementation and evaluation protocols for video and audio understanding benchmarks within EvalScope. These benchmarks cover a wide spectrum of capabilities, including temporal perception, speech recognition, and complex multimodal reasoning.

## Video Understanding Benchmarks

Video benchmarks in EvalScope typically involve processing temporal sequences alongside textual queries. The framework supports multiple-choice question answering (MCQ) and open-ended captioning tasks.

### Core Video Benchmarks

| Benchmark | Task Type | Primary Metric | Subsets |
| :--- | :--- | :--- | :--- |
| **MVBench** | MCQ | Accuracy | 20 tasks (e.g., `action_antonym`, `object_shuffle`) |
| **Video-MME v2** | MCQ | Accuracy | `level_1`, `level_2`, `level_3`, `logic`, `relevance` |
| **MSR-VTT** | Captioning | CIDEr | `validation` split |
| **MSVD** | Captioning | CIDEr | `test` split |
| **TVBench** | MCQ | Accuracy | Television-based video understanding |

### Implementation and Data Flow

Video benchmarks utilize the `DatasetHub` abstraction to manage large media files. For MCQ tasks like MVBench, the `MVBenchAdapter` transforms raw records into `Sample` objects containing video metadata and formatted choice strings.

#### Video Data Processing Flow
The following diagram illustrates how video data flows from the dataset source to the model input.

**Video Evaluation Pipeline**
```mermaid
graph TD
    subgraph "Data Layer"
        A["DatasetHub"] -- "Load Annotations" --> B["Native Adapter"]
        A -- "Download/Cache MP4" --> C["Local Media Storage"]
    end

    subgraph "Processing Layer (Code Entities)"
        B -- "record_to_sample()" --> D["Sample Object"]
        D -- "Format Prompt" --> E["ContentText"]
        D -- "Extract Metadata" --> F["ContentVideo"]
    end

    subgraph "Inference Layer"
        E & F --> G["Model.invoke()"]
        G --> H["Model Prediction"]
    end

    subgraph "Scoring Layer"
        H --> I["match_score()"]
        I -- "Regex Extraction" --> J["Accuracy / CIDEr"]
    end
```
Sources: `evalscope/benchmarks/mvbench/mvbench_adapter.py` (), `evalscope/benchmarks/videomme_v2/videomme_v2_adapter.py` ()

### Detailed Benchmark Specifications

#### MVBench
Covers temporal perception and high-level cognition. The adapter defaults to the `PKU-Alignment/MVBench` mirror on ModelScope [evalscope/benchmarks/_meta/mvbench.json:4-9]().
*   **Prompting**: Includes segment instructions for time-bounded records [evalscope/benchmarks/_meta/mvbench.json:20]().
*   **Evaluation**: 0-shot by default [evalscope/benchmarks/_meta/mvbench.json:14]().

#### Video-MME v2
A comprehensive benchmark with 3,200 samples. It supports optional word-level subtitles [docs/en/benchmarks/videomme_v2.md:24]().
*   **Extra Parameters**: Users can toggle `video_source` between `url` (lightweight) and `archive` (full MP4) [evalscope/benchmarks/_meta/videomme_v2.json:25-34]().

#### MSR-VTT & MSVD
Classic video captioning benchmarks.
*   **Grouping Logic**: The native adapter groups multiple human annotations by `video_id`, allowing a single video sample to be evaluated against multiple reference captions [docs/en/benchmarks/msr_vtt.md:7-8]().
*   **Metrics**: Computes CIDEr (primary), BLEU-1/2/3/4, METEOR, and ROUGE-L [evalscope/benchmarks/_meta/msr_vtt.json:11-19]().

Sources: `docs/en/benchmarks/mvbench.md` (), `docs/en/benchmarks/videomme_v2.md` (), `docs/en/benchmarks/msr_vtt.md` (), `docs/en/benchmarks/msvd.md` ()

---

## Audio and Speech Benchmarks

Audio benchmarks focus on Automatic Speech Recognition (ASR) and Speech-to-Text understanding. EvalScope supports standard datasets like LibriSpeech and specialized benchmarks like TORGO for dysarthric speech.

### Audio Benchmark Catalog

| Benchmark | Purpose | Key Metrics |
| :--- | :--- | :--- |
| **AIR-Bench** | Audio Instruction Reasoning | Accuracy, LLM-Judge |
| **LibriSpeech** | Standard English ASR | WER, CER |
| **FLEURS** | Multilingual ASR | WER |
| **TORGO** | Dysarthric Speech Recognition | WER, CER, SemScore |
| **Common Voice** | Crowdsourced Multilingual ASR | WER |

### TORGO Implementation Detail
The `TorgoAdapter` inherits from `AudioLanguageAdapter` [evalscope/benchmarks/torgo/torgo_adapter.py:59](). It processes audio bytes into base64 format for model consumption.

**Natural Language to Code Entity Space: Audio Adapter**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        NL1["Audio File"]
        NL2["Transcription"]
        NL3["Error Rate"]
    end

    subgraph "Code Entity Space"
        CE1["bytes_to_base64()"]
        CE2["ContentAudio"]
        CE3["TorgoAdapter.record_to_sample()"]
        CE4["jiwer.wer"]
        CE5["SemScore"]
    end

    NL1 -.-> CE1
    CE1 --> CE2
    CE2 --> CE3
    NL2 -.-> CE3
    CE4 & CE5 -.-> NL3
```
Sources: `evalscope/benchmarks/torgo/torgo_adapter.py:97-111, 125-156` ()

### Key Audio Features
*   **Text Normalization**: Audio adapters use `normalize_text` (specifically for WER/CER) to ensure fair comparison by removing punctuation and casing inconsistencies [evalscope/benchmarks/torgo/torgo_adapter.py:114-119]().
*   **Batch Scoring**: For efficiency, audio metrics like `SemScore` are often computed in batches using `batch_match_score` [evalscope/benchmarks/torgo/torgo_adapter.py:130-156]().
*   **AIR-Bench**: Divided into `foundation` and `chat` subsets to test both basic perception and complex instruction following in audio [evalscope/benchmarks/_meta/air_bench_chat.json:1-10]().

Sources: `evalscope/benchmarks/torgo/torgo_adapter.py` (), `evalscope/benchmarks/air_bench/air_bench_chat_adapter.py` (), `evalscope/benchmarks/librispeech/librispeech_adapter.py` ()

## Configuration and Usage

### Python API Example
```python
from evalscope import run_task
from evalscope.config import TaskConfig

task_cfg = TaskConfig(
    model='my_multimodal_model',
    datasets=['mvbench', 'torgo'],
    dataset_args={
        'mvbench': {'subset_list': ['action_antonym']},
        'videomme_v2': {'extra_params': {'video_source': 'archive'}}
    }
)
run_task(task_cfg=task_cfg)
```
Sources: `docs/en/benchmarks/mvbench.md:99-116` (), `docs/en/benchmarks/videomme_v2.md:94-114` ()

### CLI Usage
```bash
evalscope eval --model YOUR_MODEL --datasets mvbench videomme_v2 --limit 10
```
Sources: `docs/en/benchmarks/mvbench.md:87-93` (), `docs/en/benchmarks/videomme_v2.md:82-91` ()

---

# Page: AIGC Benchmarks

# AIGC Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/supported_dataset/aigc.md](docs/en/get_started/supported_dataset/aigc.md)
- [docs/en/user_guides/aigc/image_edit.md](docs/en/user_guides/aigc/image_edit.md)
- [docs/en/user_guides/aigc/t2i.md](docs/en/user_guides/aigc/t2i.md)
- [docs/zh/get_started/supported_dataset/aigc.md](docs/zh/get_started/supported_dataset/aigc.md)
- [docs/zh/user_guides/aigc/image_edit.md](docs/zh/user_guides/aigc/image_edit.md)
- [docs/zh/user_guides/aigc/t2i.md](docs/zh/user_guides/aigc/t2i.md)
- [evalscope/api/benchmark/adapters/text2image_adapter.py](evalscope/api/benchmark/adapters/text2image_adapter.py)
- [evalscope/api/metric/__init__.py](evalscope/api/metric/__init__.py)
- [evalscope/api/metric/metric.py](evalscope/api/metric/metric.py)
- [evalscope/benchmarks/text2image/evalmuse_adapter.py](evalscope/benchmarks/text2image/evalmuse_adapter.py)
- [evalscope/benchmarks/text2image/general_t2i_adapter.py](evalscope/benchmarks/text2image/general_t2i_adapter.py)
- [examples/aigc/image_edit.py](examples/aigc/image_edit.py)
- [examples/aigc/image_edit_local.py](examples/aigc/image_edit_local.py)
- [requirements/aigc.txt](requirements/aigc.txt)
- [tests/benchmark/test_image_edit.py](tests/benchmark/test_image_edit.py)
- [tests/benchmark/test_sandbox.py](tests/benchmark/test_sandbox.py)
- [tests/cli/test_all.py](tests/cli/test_all.py)
- [tests/cli/test_custom.py](tests/cli/test_custom.py)
- [tests/cli/test_reasoning.py](tests/cli/test_reasoning.py)
- [tests/common.py](tests/common.py)

</details>



The AIGC (AI Generated Content) Benchmarks in EvalScope provide a comprehensive suite for evaluating generative models across multiple modalities, specifically focusing on Text-to-Image (T2I), Image Editing, and Text-to-Video (T2V) tasks. These benchmarks utilize specialized metrics that go beyond simple text overlap, incorporating visual perception, alignment scoring, and reference-based quality assessment.

## 1. Supported AIGC Benchmarks

EvalScope categorizes AIGC evaluation into three primary domains: image generation, image editing, and custom evaluation adapters.

### 1.1 Text-to-Image (T2I) Benchmarks
These benchmarks evaluate the ability of models to generate high-quality images that align with textual prompts.

| Benchmark Name | Task Category | Key Metrics / Description |
| :--- | :--- | :--- |
| `evalmuse` | `TextToImage` | Fine-grained semantic alignment using `FGA_BLIP2Score`. |
| `genai_bench` | `TextToImage` | General generative AI benchmark for T2I models. |
| `hpdv2` | `TextToImage` | Human Preference Dataset v2; aligns model output with human aesthetic preferences. |
| `tifa160` | `TextToImage` | Text-to-Image Faithfulness Assessment based on VQA. |
| `general_t2i` | `TextToImage` | A custom/generic adapter for evaluating arbitrary T2I tasks. |

### 1.2 Image Editing Benchmarks
Focuses on the model's ability to modify existing images based on instructions while preserving relevant content.

| Benchmark Name | Task Category | Description |
| :--- | :--- | :--- |
| `gedit` | `ImageEditing` | GEdit-Bench for instruction-based image editing evaluation. |

Sources: [docs/en/get_started/supported_dataset/aigc.md:5-12](), [docs/zh/get_started/supported_dataset/aigc.md:5-12](), [evalscope/api/benchmark/adapters/text2image_adapter.py:33-35]()

---

## 2. AIGC Evaluation Framework

The AIGC evaluation pipeline is centered around the `Text2ImageAdapter`, which extends the standard `DefaultDataAdapter` to handle image-specific lifecycle events, such as saving generated artifacts and calculating vision-language metrics.

### 2.1 Text2ImageAdapter Implementation
The `Text2ImageAdapter` manages the transformation of dataset records into model-consumable samples and handles the post-inference storage of generated images.

- **`record_to_sample`**: Converts a raw dataset record into a `Sample` object, setting the prompt as the user message and capturing metadata like `image_path` and `id`. [evalscope/api/benchmark/adapters/text2image_adapter.py:44-58]()
- **`_on_inference_end`**: A hook called after the model generates an output. It decodes the base64 image from the `ModelOutput`, saves it to the local filesystem (typically under `images/` in the output directory), and updates the sample metadata with the new path. [evalscope/api/benchmark/adapters/text2image_adapter.py:84-128]()
- **`match_score`**: Orchestrates metric calculation. It retrieves the generated image path and prompt, then invokes configured metrics like `VQAScore` or `CLIPScore`. [evalscope/api/benchmark/adapters/text2image_adapter.py:131-182]()

### 2.2 Dependency Management
AIGC benchmarks require a specific set of dependencies for computer vision and diffusion models. These are defined in `requirements/aigc.txt` and include `diffusers`, `open_clip_torch`, `opencv-python`, and `peft`. [requirements/aigc.txt:1-10]()

---

## 3. AIGC Metrics and Alignment

EvalScope supports a wide range of metrics to assess image quality, human preference, and text-image consistency.

### 3.1 Supported Metrics
| Evaluation Metric | Scoring Range | Description |
| :--- | :--- | :--- |
| `VQAScore` | [0, 1] | Evaluates text-image consistency using Q&A. |
| `CLIPScore` | [0, 0.3] | Uses CLIP to assess image-text matching. |
| `PickScore` | [0, 0.3] | Predicts user preference for generated images. |
| `HPSv2Score` | [0, 0.3] | Based on the Human Preference Dataset (HPD v2). |
| `FGA_BLIP2Score` | [0, 5] | Fine-grained quality and semantic alignment (EvalMuse). |
| `ssim` / `psnr` | Various | Traditional reference-based image quality metrics. |

Sources: [docs/en/user_guides/aigc/t2i.md:14-26](), [evalscope/api/benchmark/adapters/text2image_adapter.py:149-166]()

### 3.2 Fine-Grained Alignment (FGA)
The `EvalMuseAdapter` specifically utilizes the `FGA_BLIP2Score` for fine-grained analysis. It breaks down the score into categories such as `activity`, `attribute`, `location`, `object`, and `spatial` alignment. [docs/en/user_guides/aigc/t2i.md:100-118]()

**Diagram: AIGC Scoring and Adapter Flow**
```mermaid
graph TD
    subgraph "Data Preparation"
        Record["Dataset Record"]
        Adapter["Text2ImageAdapter [text2image_adapter.py]"]
        SampleObj["Sample Object [evalscope.api.dataset.Sample]"]
    end

    subgraph "Inference & Storage"
        Model["Diffusion Model [diffusers]"]
        InfHook["_on_inference_end()"]
        FS["Local File System [.png]"]
    end

    subgraph "Metric Calculation"
        MS["match_score()"]
        Registry["Metric Registry [get_metric]"]
        ScoreObj["Score [evalscope.api.metric.Score]"]
    end

    Record --> Adapter
    Adapter -- "record_to_sample()" --> SampleObj
    SampleObj --> Model
    Model -- "ModelOutput (base64)" --> InfHook
    InfHook -- "base64.b64decode" --> FS
    FS --> MS
    MS --> Registry
    Registry -- "calculate" --> ScoreObj
```
Sources: [evalscope/api/benchmark/adapters/text2image_adapter.py:33-128](), [evalscope/api/registry.py:11]()

---

## 4. Technical Architecture

### 4.1 Class Hierarchy for AIGC Metrics
AIGC metrics are implemented as singletons to manage heavy model weights (like CLIP or BLIP-2) efficiently across multiple evaluation samples.

- **`Metric`**: Base abstract class for sample-level operations. [evalscope/api/metric/metric.py:10-28]()
- **`SingletonMetric`**: Ensures only one instance of a metric (and its underlying model) is loaded into memory. [evalscope/api/metric/metric.py:31-51]()
- **`T2IMetric`**: Specialized base class for Text-to-Image metrics, providing utility for resolving device (CPU/GPU) and cache directories. [evalscope/api/metric/metric.py:53-71]()

### 4.2 Code Entity Mapping
The following diagram maps high-level AIGC tasks to the internal class structures.

**Diagram: AIGC Task to Code Entity Mapping**
```mermaid
classDiagram
    class DefaultDataAdapter {
        +load_from_disk()
    }
    class Text2ImageAdapter {
        +record_to_sample(record)
        +match_score(prediction, reference)
        +_on_inference_end(model, sample, model_output)
    }
    class EvalMuseAdapter {
        +match_score()
    }
    class GeneralT2IAdapter {
        +load_from_disk()
    }
    class T2IMetric {
        <<abstract>>
        +apply(images, texts)
    }

    DefaultDataAdapter <|-- Text2ImageAdapter
    Text2ImageAdapter <|-- EvalMuseAdapter
    Text2ImageAdapter <|-- GeneralT2IAdapter
    Text2ImageAdapter ..> T2IMetric : "invokes via get_metric"
```
Sources: [evalscope/api/benchmark/adapters/text2image_adapter.py:33](), [evalscope/api/metric/metric.py:53](), [evalscope/api/registry.py:11]()

---

## 5. Configuration and Usage

AIGC evaluations are configured via the `TaskConfig` with the `model_task` set to `IMAGE_GENERATION`.

### 5.1 Example Configuration (Text-to-Image)
```python
from evalscope import TaskConfig, run_task
from evalscope.constants import ModelTask, EvalType

task_cfg = TaskConfig(
    model='stabilityai/stable-diffusion-xl-base-1.0',
    model_task=ModelTask.IMAGE_GENERATION,
    eval_type=EvalType.TEXT2IMAGE,
    model_args={
        'pipeline_cls': 'DiffusionPipeline',
        'torch_dtype': 'torch.float16',
    },
    datasets=['tifa160', 'evalmuse'],
    generation_config={
        'height': 1024,
        'width': 1024,
        'num_inference_steps': 50,
    }
)

run_task(task_cfg=task_cfg)
```
Sources: [docs/en/user_guides/aigc/t2i.md:44-73]()

### 5.2 Example Configuration (Image Editing)
Image editing tasks use `EvalType.IMAGE_EDITING` and can specify local files for offline evaluation.
```python
from evalscope.constants import EvalType, ModelTask
from evalscope.run import run_task

task_cfg = {
    'model': 'Qwen/Qwen-Image-Edit',
    'model_task': ModelTask.IMAGE_GENERATION,
    'eval_type': EvalType.IMAGE_EDITING,
    'datasets': ['gedit'],
    'dataset_args': {
        'gedit': {'extra_params': {'language': 'cn'}}
    }
}
```
Sources: [tests/benchmark/test_image_edit.py:18-56]()

### 5.3 Key Parameters
- **`model_args`**: Supports `pipeline_cls` (defaulting to `DiffusionPipeline`) and other `diffusers` parameters like `use_safetensors` or `variant`. [docs/en/user_guides/aigc/t2i.md:81-84]()
- **`generation_config`**: Controls the image generation process, including `height`, `width`, `num_inference_steps`, and `guidance_scale`. [docs/en/user_guides/aigc/t2i.md:85-89]()
- **`limit`**: Restricts evaluation to a specific number of samples for testing. [docs/en/user_guides/aigc/t2i.md:62]()

---

# Page: Metrics and Scoring

# Metrics and Scoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/aigc/t2i.md](docs/en/user_guides/aigc/t2i.md)
- [docs/zh/user_guides/aigc/t2i.md](docs/zh/user_guides/aigc/t2i.md)
- [evalscope/api/benchmark/adapters/text2image_adapter.py](evalscope/api/benchmark/adapters/text2image_adapter.py)
- [evalscope/api/metric/__init__.py](evalscope/api/metric/__init__.py)
- [evalscope/api/metric/metric.py](evalscope/api/metric/metric.py)
- [evalscope/benchmarks/text2image/evalmuse_adapter.py](evalscope/benchmarks/text2image/evalmuse_adapter.py)
- [evalscope/benchmarks/text2image/general_t2i_adapter.py](evalscope/benchmarks/text2image/general_t2i_adapter.py)
- [evalscope/benchmarks/tool_bench/utils.py](evalscope/benchmarks/tool_bench/utils.py)
- [evalscope/metrics/__init__.py](evalscope/metrics/__init__.py)
- [requirements/aigc.txt](requirements/aigc.txt)

</details>



This page describes the metrics and scoring system in EvalScope, which is responsible for calculating evaluation metrics, aggregating scores across samples, and generating final benchmark results. The system provides a flexible framework for computing both rule-based metrics (BLEU, Rouge, Accuracy) and specialized metrics for multimodal tasks like text-to-image generation.

For information about specific built-in metrics and their usage, see [Built-in Metrics](#9.1). For details on how scores are aggregated across samples, see [Score Aggregation](#9.2). For information about LLM-based evaluation, see [LLM Judge System](#4.7).

---

## Overview

The metrics and scoring system operates through a pipeline that transforms model outputs into quantitative evaluation results:

1.  **Prediction Filtering**: Model outputs are filtered and processed through `filter_prediction()` and `extract_answer()` [evalscope/api/benchmark/adapters/default_data_adapter.py:472-508]().
2.  **Metric Calculation**: Individual sample scores are computed via `match_score()` or `batch_match_score()` [evalscope/api/benchmark/adapters/default_data_adapter.py:510-555]().
3.  **Score Aggregation**: Sample scores are aggregated into summary statistics via `aggregate_scores()` [evalscope/api/benchmark/adapters/default_data_adapter.py:687-709]().
4.  **Report Generation**: Aggregated scores are formatted into evaluation reports.

The system is designed to be extensible, allowing benchmarks to define custom metrics, extraction logic, and aggregation strategies.

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:458-710]()

---

## Metric Calculation Pipeline

The following diagram shows the complete flow from model output to aggregated scores, associating the logical steps with the specific code entities responsible for them.

### Data Flow: From Prediction to AggScore

```mermaid
flowchart TB
    subgraph "Input Layer"
        TaskState["TaskState<br/>(model output)"]
    end
    
    subgraph "Prediction Processing"
        FilterEnsemble["FilterEnsemble<br/>filter_prediction()"]
        ExtractAnswer["extract_answer()<br/>(custom logic)"]
    end
    
    subgraph "Scoring Strategy"
        JudgeStrategy{"JudgeStrategy"}
        UseLLMJudge{"use_llm_judge"}
    end
    
    subgraph "Metric Calculation (Code Space)"
        MatchScore["match_score()<br/>(Rule-based)"]
        LLMMatchScore["llm_match_score()<br/>(LLMJudge class)"]
        MaybeLLMMatch["maybe_llm_match_score()<br/>(LLM_RECALL strategy)"]
        BatchMatchScore["batch_match_score()<br/>(Vectorized)"]
        T2IMatch["Text2ImageAdapter.match_score()<br/>(Vision Metrics)"]
    end
    
    subgraph "Score Objects (Data Space)"
        ScoreObj["Score class<br/>{metric: value}"]
        SampleScoreObj["SampleScore class<br/>(per sample)"]
    end
    
    subgraph "Aggregation Layer"
        AggregateScores["aggregate_scores()"]
        Aggregator["Aggregator registry<br/>(mean, pass@k, vote@k)"]
        AggScoreObj["AggScore class<br/>(final statistics)"]
    end
    
    TaskState --> FilterEnsemble
    FilterEnsemble --> ExtractAnswer
    ExtractAnswer --> JudgeStrategy
    
    JudgeStrategy -->|"LLM_RECALL"| MaybeLLMMatch
    JudgeStrategy -->|"LLM"| LLMMatchScore
    JudgeStrategy -->|"RULE / AUTO"| UseLLMJudge
    JudgeStrategy -->|"TEXT2IMAGE"| T2IMatch
    
    UseLLMJudge -->|"True"| LLMMatchScore
    UseLLMJudge -->|"False"| MatchScore
    
    MaybeLLMMatch --> ScoreObj
    LLMMatchScore --> ScoreObj
    MatchScore --> ScoreObj
    T2IMatch --> ScoreObj
    
    ScoreObj --> SampleScoreObj
    SampleScoreObj --> BatchMatchScore
    BatchMatchScore --> AggregateScores
    AggregateScores --> Aggregator
    Aggregator --> AggScoreObj
```

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:558-709](), [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](), [evalscope/api/metric/scorer.py:1-3]()

---

## Score Data Structures

The scoring system uses primary data structures defined in `evalscope.api.metric.scorer` to represent results at different levels [evalscope/api/metric/__init__.py:2-2]():

### Score Object
The `Score` object represents the evaluation result for a single sample, containing individual metric values and metadata [evalscope/api/metric/scorer.py:2-2]().

```python
# Represents the core result of match_score()
Score(
    extracted_prediction=str,     # Processed prediction (or image path)
    prediction=str,                # Original raw prediction
    value=Dict[str, float],        # Metric name -> score value (e.g. {"acc": 1.0})
    metadata=Dict[str, Any],       # Additional info
    main_score_name=str            # Primary metric for this benchmark
)
```

### SampleScore Object
`SampleScore` wraps a `Score` with sample identification information for tracking during the evaluation lifecycle [evalscope/api/metric/scorer.py:2-2]().

### AggScore Object
`AggScore` represents aggregated statistics across multiple samples (e.g., mean accuracy) [evalscope/api/metric/scorer.py:2-2]().

Sources: [evalscope/api/metric/scorer.py:1-3](), [evalscope/api/benchmark/adapters/text2image_adapter.py:144-147]()

---

## Metric Registry and Hierarchy

EvalScope uses a registry system to decouple metric implementation from benchmark configuration. Metrics are registered and retrieved by name.

### Metric Hierarchy

```mermaid
flowchart TD
    Metric["Metric (Abstract Base)"]
    SingletonMetric["SingletonMetric"]
    T2IMetric["T2IMetric"]
    
    Metric --> SingletonMetric
    SingletonMetric --> T2IMetric
    
    subgraph "Specialized Implementations"
        ExactMatch["ExactMatch"]
        CLIPScore["CLIPScore"]
        VQAScore["VQAScore"]
        FGA_BLIP2Score["FGA_BLIP2Score"]
    end
    
    SingletonMetric --> ExactMatch
    T2IMetric --> CLIPScore
    T2IMetric --> VQAScore
    T2IMetric --> FGA_BLIP2Score
```

**Common Registered Metrics:**
*   **NLP Metrics**: `ExactMatch`, `bleu`, `rouge` [evalscope/metrics/__init__.py:16-39]().
*   **Math Metrics**: `math_equal`, `extract_answer` for specialized math checks [evalscope/metrics/__init__.py:45-49]().
*   **Vision Metrics (AIGC)**: `VQAScore`, `CLIPScore`, `PickScore`, `FGA_BLIP2Score`, `ssim`, `psnr`, `lpips` [docs/en/user_guides/aigc/t2i.md:14-26]().

Sources: [evalscope/api/metric/metric.py:10-72](), [evalscope/metrics/__init__.py:16-55](), [docs/en/user_guides/aigc/t2i.md:14-26]()

---

## Specialized Evaluation Adapters

### Text-to-Image (T2I) Scoring
The `Text2ImageAdapter` overrides `match_score` to handle image generation metrics. It saves generated images to disk and calculates metrics like `PickScore` or `CLIPScore` using the generated image path and the original prompt [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](). For AIGC metrics requiring a reference image (like `ssim`, `psnr`, or `lpips`), the adapter resolves the reference path via `_resolve_reference_image` [evalscope/api/benchmark/adapters/text2image_adapter.py:162-164]().

### ToolBench Scoring
Tool evaluation requires multi-dimensional metrics calculated in `calculate_metrics()` [evalscope/benchmarks/tool_bench/utils.py:134-202]():
*   `Act.EM`: Action Exact Match [evalscope/benchmarks/tool_bench/utils.py:196]().
*   `HalluRate`: Hallucination Rate for invalid tool calls [evalscope/benchmarks/tool_bench/utils.py:198]().
*   `Easy_F1` / `Hard_F1`: Parameter matching accuracy for action inputs [evalscope/benchmarks/tool_bench/utils.py:200-201]().

Sources: [evalscope/api/benchmark/adapters/text2image_adapter.py:132-182](), [evalscope/benchmarks/tool_bench/utils.py:134-202]()

---

## Score Aggregation Strategies

Aggregation transforms a list of `SampleScore` objects into `AggScore` summaries via the `Aggregator` interface [evalscope/api/metric/scorer.py:2-2]().

*   **Mean**: Simple average of scores [evalscope/metrics/__init__.py:26-26]().
*   **ClippedMean**: Mean calculation with outliers clipped [evalscope/metrics/__init__.py:27-27]().
*   **Pass@k / Vote@k**: Probability-based aggregation for code or reasoning benchmarks [evalscope/metrics/__init__.py:28-30]().
*   **Fine-grained Aggregation**: Used in `EvalMuseAdapter` to aggregate scores by category (e.g., activity, object, location) extracted from metric names [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]().

For details on mathematical implementations, see [Score Aggregation](#9.2).

Sources: [evalscope/metrics/__init__.py:25-31](), [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]()

---

## Key Methods Summary

| Method | Location | Purpose |
|---|---|---|
| `filter_prediction()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:472]() | Apply filters to raw model output |
| `extract_answer()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:494]() | Extract final answer from filtered prediction |
| `match_score()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:510]() | Calculate rule-based metrics for one sample |
| `batch_calculate_metrics()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:653]() | Complete metric calculation for batch |
| `aggregate_scores()` | [evalscope/api/benchmark/adapters/default_data_adapter.py:687]() | Aggregate sample scores into summary statistics |
| `register_metric()` | [evalscope/api/registry.py:8]() | Register a new metric class |

Sources: [evalscope/api/benchmark/adapters/default_data_adapter.py:458-710](), [evalscope/api/registry.py:8-8]()

---

# Page: Built-in Metrics

# Built-in Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/benchmarks/drop/__init__.py](evalscope/benchmarks/drop/__init__.py)
- [evalscope/benchmarks/drop/drop_adapter.py](evalscope/benchmarks/drop/drop_adapter.py)
- [evalscope/benchmarks/drop/utils.py](evalscope/benchmarks/drop/utils.py)
- [evalscope/benchmarks/tool_bench/utils.py](evalscope/benchmarks/tool_bench/utils.py)
- [evalscope/benchmarks/winogrande/__init__.py](evalscope/benchmarks/winogrande/__init__.py)
- [evalscope/benchmarks/winogrande/winogrande_adapter.py](evalscope/benchmarks/winogrande/winogrande_adapter.py)
- [evalscope/metrics/__init__.py](evalscope/metrics/__init__.py)

</details>



This page documents the built-in evaluation metrics in EvalScope's Native backend. These metrics compute scores by comparing model predictions against reference answers for various benchmarks, ranging from exact string matching to complex mathematical equivalence and semantic similarity.

## Overview

EvalScope provides a comprehensive suite of text-based and specialized metrics for evaluating LLM and VLM outputs. These metrics are registered in a global registry and are invoked by benchmark adapters during the evaluation lifecycle.

| Metric Category | Metrics | Key File Path |
| :--- | :--- | :--- |
| **NLP Core** | `exact_match`, `acc`, `numeric_match`, `simple_f1_score` | [evalscope/metrics/__init__.py:17-24]() |
| **Mathematical** | `math_acc`, `math_equal`, `extract_answer` | [evalscope/metrics/__init__.py:45-49]() |
| **Generative** | `bleu_ngram_one_sample`, `compute_rouge_score`, `bert_score` | [evalscope/metrics/__init__.py:35-39]() |
| **Specialized** | `Act.EM`, `HalluRate`, `Easy_F1`, `Hard_F1` | [evalscope/benchmarks/tool_bench/utils.py:196-201]() |

Sources: [evalscope/metrics/__init__.py:1-65](), [evalscope/benchmarks/tool_bench/utils.py:134-202]()

## System Architecture and Data Flow

The metric system bridges the "Natural Language Space" (raw model outputs) to the "Code Entity Space" through a registration and lookup mechanism using a `_LazyModule` for efficient loading.

### Code-to-Logic Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        Pred["Model Prediction<br/>'Answer: 42'"]
        Ref["Reference Answer<br/>'42'"]
    end

    subgraph "Code Entity Space (Metric Implementation)"
        Lazy["evalscope.utils.import_utils._LazyModule"]
        MathParser["evalscope.metrics.math.parser"]
        RougeUtil["evalscope.metrics.utils.rouge"]
        DropUtil["evalscope.benchmarks.drop.utils"]
    end

    subgraph "Execution Pipeline"
        Adapter["DROPAdapter.record_to_sample()"]
        ToolUtils["tool_bench.utils.calculate_metrics()"]
        Normalizer["EnglishTextNormalizer"]
    end

    Pred --> Adapter
    Ref --> Adapter
    Adapter -- "Invoke" --> Lazy
    Lazy -- "Import" --> MathParser
    ToolUtils -- "Call" --> RougeUtil
    Adapter -- "Uses" --> DropUtil
    RougeUtil --> Normalizer
```

**Metric Execution Pipeline**
The `DataAdapter` receives raw predictions and uses the `match_score` or `batch_match_score` methods to invoke registered metrics. For discrete reasoning tasks like `DROP`, the system parses complex gold answers including numbers, spans, and dates [evalscope/benchmarks/drop/utils.py:106-113]().

Sources: [evalscope/metrics/__init__.py:15-55](), [evalscope/benchmarks/drop/utils.py:147-156](), [evalscope/benchmarks/tool_bench/utils.py:134-190]()

## NLP and Classification Metrics

### ExactMatch and F1
The `ExactMatch` metric performs case-insensitive string comparison after normalization. 
*   **Standard Mode**: Uses `exact_match` for strict string comparison [evalscope/metrics/__init__.py:19]().
*   **F1 Score**: Implemented as `simple_f1_score` for token-level overlap assessment [evalscope/metrics/__init__.py:23]().
*   **Text Normalization**: Supported by `BasicTextNormalizer`, `EnglishTextNormalizer`, and `ChineseTextNormalizer` to strip punctuation and handle casing [evalscope/metrics/__init__.py:50-54]().
*   **Winogrande Accuracy**: Specifically uses `acc` to evaluate binary choice pronoun resolution [evalscope/benchmarks/winogrande/winogrande_adapter.py:42]().

### Discrete Reasoning (DROP)
For the DROP benchmark, metrics involve complex alignment of answer bags.
*   **Bag Alignment**: `_align_bags` finds the optimal 1-1 alignment between gold and predicted answer sets using `linear_sum_assignment` [evalscope/benchmarks/drop/utils.py:86-103]().
*   **Number Matching**: `_match_numbers_if_present` ensures numerical consistency within text spans [evalscope/benchmarks/drop/utils.py:78-83]().

Sources: [evalscope/benchmarks/winogrande/winogrande_adapter.py:8-49](), [evalscope/benchmarks/drop/utils.py:64-103]()

## Mathematical Metrics

### MathAcc
The `MathAcc` logic is centered around the `math.parser` module, which is essential for benchmarks like GSM8K and the reasoning components of DROP.
*   **Extraction**: `extract_answer()` identifies the core numerical or symbolic answer from model reasoning [evalscope/metrics/__init__.py:46]().
*   **Comparison**: `math_equal()` performs symbolic comparison, ensuring that different mathematical representations (e.g., fractions vs decimals) are treated as equivalent [evalscope/metrics/__init__.py:47]().
*   **Cleaning**: `strip_answer_string()` removes LaTeX artifacts and units [evalscope/metrics/__init__.py:48]().
*   **DROP Specifics**: Handles numerical reasoning by converting text to floats via `_fix_number` [evalscope/benchmarks/drop/utils.py:47-48]().

Sources: [evalscope/metrics/__init__.py:45-49](), [evalscope/benchmarks/drop/utils.py:23-28]()

## Generative and Tool-Use Metrics

### ROUGE and BLEU
EvalScope provides utilities for sequence-to-sequence evaluation, often used as fallback metrics for tool-use or open-ended generation.
*   **ROUGE**: Supports Chinese-specific scoring via `compute_rouge_score_one_sample_zh` and standard scoring via `compute_rouge_score` [evalscope/metrics/__init__.py:35-39]().
*   **BLEU**: Implements `bleu_ngram_one_sample` for n-gram precision calculation [evalscope/metrics/__init__.py:18]().

### Tool Use Metrics
For agentic benchmarks like `tool_bench`, specialized metrics evaluate the accuracy of API calls and parameter selection.
*   **Action EM**: Checks if the model selected the correct tool using `evaluate_action_em` [evalscope/benchmarks/tool_bench/utils.py:15-21]().
*   **Action Input F1**: Evaluates tool parameters by parsing JSON inputs. It calculates `precision` and `recall` based on key-value matches, where partial matches contribute 0.5 to the score [evalscope/benchmarks/tool_bench/utils.py:24-64]().
*   **Hallucination Rate**: `hallu_pred` tracks if the model calls functions not present in the provided toolset [evalscope/benchmarks/tool_bench/utils.py:163-165]().

```mermaid
graph LR
    subgraph "Tool Evaluation Flow"
        Parse["parse_output()"]
        ActionMatch["evaluate_action_em()"]
        InputF1["evaluate_action_input_f1()"]
        RougeL["evaluate_rougel()"]
    end

    Output["Model Response"] --> Parse
    Parse -- "Action/Input" --> ActionMatch
    Parse -- "JSON Params" --> InputF1
    Parse -- "Final Answer" --> RougeL
    
    ActionMatch --> Score["Act.EM"]
    InputF1 --> Score2["Easy/Hard F1"]
    RougeL --> Score3["Rouge-L"]
```

Sources: [evalscope/benchmarks/tool_bench/utils.py:134-202](), [evalscope/metrics/__init__.py:35-39]()

## Aggregation Strategies

Metrics are typically aggregated from individual samples to a final benchmark score using the following classes:
*   **Mean**: Simple arithmetic average [evalscope/metrics/__init__.py:26]().
*   **ClippedMean**: Average after removing outliers [evalscope/metrics/__init__.py:27]().
*   **Pass@K / Vote@K**: Specialized aggregators for coding and reasoning tasks where multiple samples are generated per prompt [evalscope/metrics/__init__.py:28-30]().
*   **Macro/Micro Mean**: Utilities for averaging across different subsets or categories [evalscope/metrics/__init__.py:20-22]().

Sources: [evalscope/metrics/__init__.py:25-31]()

---

# Page: Score Aggregation

# Score Aggregation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



## Purpose and Scope

This page documents the score aggregation system in EvalScope, which transforms individual sample-level scores into final aggregate metrics. Score aggregation is **Phase 3** of the evaluation pipeline (after prediction and scoring, before report generation) [evalscope/evaluator/evaluator.py:183](). This process handles the conversion of granular `SampleScore` objects into `AggScore` summaries, supporting various statistical methods including simple means, weighted means, and multi-sample metrics like Pass@k.

For information about how individual sample scores are calculated, see **9.1 Built-in Metrics**. For the complete evaluation pipeline, see **4.2 DefaultEvaluator**.

---

## Aggregation in the Evaluation Pipeline

Score aggregation occurs within the `DefaultEvaluator._aggregate_scores` method [evalscope/evaluator/evaluator.py:183](). After model inference and initial review (Phase 2), the system takes the list of results and applies the specified aggregation logic.

```mermaid
graph TD
    subgraph "Natural Language Space (Input/Concepts)"
        Task["Evaluation Task"]
        AggregationGoal["Aggregation Goal: Mean, Pass@k, etc."]
    end

    subgraph "Code Entity Space (Implementation)"
        DefaultEvaluator["DefaultEvaluator.eval()"]
        BatchReviewer["BatchReviewer.batch_calculate_metrics()"]
        DataAdapter["DataAdapter.match_score()"]
        SampleScore["SampleScore (dataclass)"]
        AggScore["AggScore (dataclass)"]
        Report["Report (Pydantic Model)"]
    end

    Task --> DefaultEvaluator
    DefaultEvaluator --> DataAdapter
    DataAdapter --> SampleScore
    SampleScore --> BatchReviewer
    BatchReviewer --> AggScore
    AggScore --> Report
    AggregationGoal -.-> BatchReviewer
```
**Data Flow from Task Definition to Aggregated Report**

Sources: [evalscope/evaluator/evaluator.py:138-145](), [evalscope/api/metric.py:18-20](), [evalscope/report/report.py:140-147]()

---

## Core Data Structures

### SampleScore
The input to aggregation logic is a list of `SampleScore` objects. These represent the result of a single inference attempt [evalscope/api/metric.py:18]().

| Field | Type | Description |
|-------|------|-------------|
| `sample_id` | `str` | Unique identifier for the sample. |
| `score` | `Dict[str, float]` | A dictionary mapping metric names (e.g., `acc`) to their numeric values. |

### AggScore
The output of the aggregation phase. These are used to populate the `Subset` and `Metric` models in the final report [evalscope/report/report.py:67-110]().

| Field | Type | Description |
|-------|------|-------------|
| `score` | `float` | The primary aggregated score value (e.g., micro-mean). |
| `macro_score` | `float` | The macro-averaged score value. |
| `num` | `int` | Total number of samples aggregated. |

Sources: [evalscope/api/metric.py:18-20](), [evalscope/report/report.py:67-125]()

---

## Aggregator Selection and Configuration

Aggregation methods are configured via the `aggregation` field in `dataset_args` within the `TaskConfig` [evalscope/config.py:136-137]().

```mermaid
graph LR
    subgraph "Configuration Entities"
        TaskConfig["TaskConfig (evalscope/config.py)"]
        DatasetArgs["dataset_args['aggregation']"]
    end

    subgraph "Aggregation Logic Entities"
        BatchReviewer["BatchReviewer (evalscope/evaluator/batch_reviewer.py)"]
        DefaultEvaluator["DefaultEvaluator._aggregate_scores()"]
    end

    TaskConfig --> DatasetArgs
    DatasetArgs --> DefaultEvaluator
    DefaultEvaluator --> BatchReviewer
```
**Association between Task Configuration and Aggregation Execution**

Sources: [evalscope/config.py:133-137](), [evalscope/evaluator/evaluator.py:138-143](), [docs/en/get_started/parameters.md:111]()

### Supported Methods

| Method Name | `aggregation` Value | Description |
|-------------|---------------------|-------------|
| **Mean** | `mean` (Default) | Standard arithmetic average of all sample scores. [docs/en/get_started/parameters.md:111]() |
| **Pass@k** | `mean_and_pass_at_k` | Probability that at least one of $k$ samples is correct. Requires `repeats=k`. [docs/en/get_started/parameters.md:111]() |
| **Vote@k** | `mean_and_vote_at_k` | Majority vote across $k$ samples for a single prompt. [docs/en/get_started/parameters.md:111]() |
| **Pass Hat @ k** | `mean_and_pass_hat_k`| Probability that all $k$ samples for a prompt are correct (used in `tau2_bench`). [docs/en/get_started/parameters.md:111]() |

---

## Implementation Details

### Aggregation Logic in Evaluator
The `DefaultEvaluator` manages aggregation through its `_aggregate_scores` method [evalscope/evaluator/evaluator.py:183](). It handles two main paths:
1. **Standard Scoring**: For benchmarks where each sample is scored independently.
2. **Batch Scoring**: Handled by `BatchReviewer`, used for metrics that require looking at the entire dataset or multiple repeats (like `Pass@k`) [evalscope/evaluator/evaluator.py:138-143]().

### Micro vs. Macro Averaging
The reporting system implements two levels of mean calculation:
- **Micro Mean**: Calculated by summing all sample scores and dividing by the total number of samples across all subsets [evalscope/report/report.py:105]().
- **Macro Mean**: Calculated by averaging the final scores of each category/subset [evalscope/report/report.py:106]().

### Score Normalization
All aggregated scores are passed through `normalize_score`, which rounds values to a standard precision (default 4 decimal places) [evalscope/report/report.py:45-64]().

Sources: [evalscope/evaluator/evaluator.py:138-143](), [evalscope/report/report.py:45-107]()

---

## Main Score Selection
In reports containing multiple metrics, the `Report` class by default selects the score of the first metric in the `metrics` list as the "main" score for the dataset [evalscope/report/report.py:156-157](). This behavior can be customized by the `DataAdapter` by ordering the `metric_list` [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:77]().

Sources: [evalscope/report/report.py:156-157](), [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py:77]()

---

# Page: Arena Mode

# Arena Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/evaluator/state.py](evalscope/api/evaluator/state.py)
- [evalscope/benchmarks/alpaca_eval/__init__.py](evalscope/benchmarks/alpaca_eval/__init__.py)
- [evalscope/benchmarks/arena_hard/__init__.py](evalscope/benchmarks/arena_hard/__init__.py)
- [evalscope/benchmarks/arena_hard/utils.py](evalscope/benchmarks/arena_hard/utils.py)
- [evalscope/benchmarks/data_collection/data_collection_adapter.py](evalscope/benchmarks/data_collection/data_collection_adapter.py)
- [evalscope/benchmarks/frames/frames_adapter.py](evalscope/benchmarks/frames/frames_adapter.py)
- [evalscope/benchmarks/general_arena/general_arena_adapter.py](evalscope/benchmarks/general_arena/general_arena_adapter.py)
- [evalscope/benchmarks/general_arena/utils.py](evalscope/benchmarks/general_arena/utils.py)
- [evalscope/benchmarks/healthbench/__init__.py](evalscope/benchmarks/healthbench/__init__.py)
- [evalscope/benchmarks/healthbench/healthbench_adapter.py](evalscope/benchmarks/healthbench/healthbench_adapter.py)
- [evalscope/benchmarks/healthbench/utils.py](evalscope/benchmarks/healthbench/utils.py)
- [evalscope/benchmarks/longmemeval/longmemeval_adapter.py](evalscope/benchmarks/longmemeval/longmemeval_adapter.py)
- [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py](evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py)
- [evalscope/benchmarks/ocr_bench/ocr_bench_v2/ocr_bench_v2_adapter.py](evalscope/benchmarks/ocr_bench/ocr_bench_v2/ocr_bench_v2_adapter.py)
- [evalscope/benchmarks/wide_search/wide_search_adapter.py](evalscope/benchmarks/wide_search/wide_search_adapter.py)
- [tests/benchmark/test_wide_search.py](tests/benchmark/test_wide_search.py)

</details>



Arena mode provides pairwise comparative evaluation of multiple models through head-to-head competitions scored by judge models. Instead of evaluating models in isolation, arena mode runs candidate models against each other on the same evaluation tasks, uses LLM judges to determine winners, and calculates Elo ratings with statistical confidence intervals. This approach produces intuitive relative performance metrics and model rankings.

EvalScope implements arena evaluation through specialized benchmark adapters: `ArenaHardAdapter` for the ArenaHard benchmark dataset and `GeneralArenaAdapter` for custom datasets. Both use Maximum Likelihood Estimation (MLE) to compute Elo ratings from battle outcomes.

Sources: [evalscope/benchmarks/arena_hard/utils.py:1-187](), [evalscope/benchmarks/general_arena/utils.py:1-224]()

## Arena Battle Structure

Arena evaluation implements pairwise model comparison using a two-game battle structure with position swapping to eliminate position bias. Each model pair competes twice on the same question, with positions (Model A vs Model B) swapped between games.

### Battle Execution Flow

The following diagram maps the logical flow of a battle to the specific code entities responsible for processing judgments and extracting results.

**Battle Execution and Code Entity Mapping**

```mermaid
graph TB
    subgraph "Natural Language Space"
        Question["User Prompt / Question"]
        ResponseA["Assistant A Answer"]
        ResponseB["Assistant B Answer"]
    end

    subgraph "Code Entity Space: Arena Evaluation Logic"
        Adapter["ArenaHardAdapter / GeneralArenaAdapter"]
        
        subgraph "Judgment Process"
            JudgeTemplate["PROMPT_TEMPLATE / USER_PROMPT_TEMPLATE"]
            LLM_Judge["LLMJudge.judge()"]
        end

        subgraph "Result Extraction"
            PostProcess["post_process_arenahard() / post_process_result()"]
            ScoreCalc["get_judge_score()"]
            BattleRow["get_battles_from_row()"]
        end
    end

    Question --> JudgeTemplate
    ResponseA --> JudgeTemplate
    ResponseB --> JudgeTemplate
    
    JudgeTemplate --> LLM_Judge
    
    LLM_Judge --> PostProcess
    PostProcess --> ScoreCalc
    ScoreCalc --> BattleRow
    BattleRow --> "Battle Record {model_a, model_b, winner}"
```

The two-game structure ensures fairness by removing position bias. The judge model sees Model A first in game 1 and Model B first in game 2. In arena logic, two prompts are typically generated with reversed model answers to facilitate this.

Sources: [evalscope/benchmarks/arena_hard/utils.py:56-107](), [evalscope/benchmarks/general_arena/utils.py:88-141](), [evalscope/benchmarks/arena_hard/utils.py:13-18]()

### Judge Scoring System

Arena evaluation uses a five-level judgment system that captures both outcome and confidence. This is implemented in the `get_judge_score` function:

| Judgment | Meaning | Winner | Weight Multiplier |
|----------|---------|---------|-------------------|
| `[[A>>B]]` | Assistant A is significantly better | model_a | 3x |
| `[[A>B]]` | Assistant A is slightly better | model_a | 1x |
| `[[A=B]]` | Tie, relatively the same | tie | 1x |
| `[[B>A]]` | Assistant B is slightly better | model_b | 1x |
| `[[B>>A]]` | Assistant B is significantly better | model_b | 3x |

High-confidence judgments (`>>`) are weighted three times more heavily in Elo calculations to reflect the judge's certainty. The judgment is extracted using regex in `post_process_arenahard()` or `post_process_result()`.

Sources: [evalscope/benchmarks/arena_hard/utils.py:13-18](), [evalscope/benchmarks/arena_hard/utils.py:21-53](), [evalscope/benchmarks/general_arena/utils.py:45-50](), [evalscope/benchmarks/general_arena/utils.py:53-85]()

### Battle Records

The `get_battles_from_row()` function processes each question's two games into battle records. Position swapping means that in game 2, the judgment is interpreted in reverse to maintain consistency for the model identifiers. If a judgment is `A>>B` in the second game (where positions were swapped), it is recorded as a win for `model_b`.

Sources: [evalscope/benchmarks/arena_hard/utils.py:56-107](), [evalscope/benchmarks/general_arena/utils.py:88-141]()

## Elo Rating Calculation

Arena mode uses Maximum Likelihood Estimation (MLE) with logistic regression to compute Elo ratings from battle outcomes. This is implemented in `compute_mle_elo()`.

### Elo Computation Algorithm

The system transforms battle records into a mathematical optimization problem using `sklearn.linear_model.LogisticRegression`.

**MLE Elo Calculation Pipeline**

```mermaid
graph TB
    subgraph "Data Preparation"
        Battles["Battle DataFrame"]
        Models["Unique Models Series"]
    end

    subgraph "Feature Engineering: compute_mle_elo()"
        MatrixX["Matrix X (n_battles, p_models)"]
        TargetY["Vector Y (1.0 for model_a win)"]
        LogBase["X[i, model_a] = +log(BASE)<br/>X[i, model_b] = -log(BASE)"]
    end

    subgraph "Optimization: LogisticRegression"
        LR["LogisticRegression(fit_intercept=False)"]
        Fit["lr.fit(X, Y)"]
        Coef["lr.coef_"]
    end

    subgraph "Rating Normalization"
        RawElo["Elo = SCALE * coef + INIT_RATING"]
        Anchor["Anchor to baseline_model (e.g. gpt4-0314)"]
    end

    Battles --> Models
    Battles --> MatrixX
    MatrixX --> LogBase
    LogBase --> Fit
    TargetY --> Fit
    Fit --> Coef
    Coef --> RawElo
    RawElo --> Anchor
```

Sources: [evalscope/benchmarks/arena_hard/utils.py:110-153](), [evalscope/benchmarks/general_arena/utils.py:144-187]()

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `SCALE` | 400 | Elo scaling factor (standard chess Elo). |
| `BASE` | 10 | Base for logarithm in feature encoding. |
| `INIT_RATING` | 1000 | Initial rating before anchoring. |
| `baseline_model` | `'gpt4-0314'` | Anchor model for rating normalization. |

Sources: [evalscope/benchmarks/arena_hard/utils.py:110](), [evalscope/benchmarks/general_arena/utils.py:144]()

## Bootstrap Analysis

To quantify uncertainty in Elo ratings, arena mode uses bootstrap resampling. The `get_bootstrap_result()` function repeatedly samples battles with replacement and recomputes Elo ratings to determine the stability of the rankings.

### Bootstrap Procedure

1. **Sampling**: Sample battles with replacement using `battles.sample(frac=1.0, replace=True)`.
2. **Iteration**: Repeat the Elo calculation for `num_round` iterations.
3. **Aggregation**: Collect all Elo scores into a `pandas.DataFrame`.
4. **Statistics**: The system returns a DataFrame sorted by the median Elo score across all bootstrap rounds.

Sources: [evalscope/benchmarks/arena_hard/utils.py:156-163](), [evalscope/benchmarks/general_arena/utils.py:190-200]()

### Win Rate Prediction

Once Elo ratings are established, the system can predict win rates between any pair of models using the Elo formula:

```python
# Predicted Win Rate of A over B
ea = 1 / (1 + BASE**((elo_ratings[b] - elo_ratings[a]) / SCALE))
```

The `predict_win_rate()` function generates a full win-rate matrix for all participating models.

Sources: [evalscope/benchmarks/arena_hard/utils.py:166-180](), [evalscope/benchmarks/general_arena/utils.py:203-217]()

## Implementation Notes

- **Data Processing**: The `process_review_item` function in `general_arena/utils.py` handles the conversion of `ReviewResult` objects into a format suitable for arena analysis, extracting predictions, targets, and scores [evalscope/benchmarks/general_arena/utils.py:15-42]().
- **Robustness**: The MLE calculation includes a fallback if only one class (all wins or all losses) is present in the data, preventing the logistic regression from failing [evalscope/benchmarks/arena_hard/utils.py:133-140]().
- **Anchoring**: Ratings are shifted so that a baseline model (defaulting to `gpt4-0314`) has a fixed rating of 1000, making scores comparable across different evaluation runs [evalscope/benchmarks/arena_hard/utils.py:151-152](), [evalscope/benchmarks/general_arena/utils.py:185-186]().

Sources: [evalscope/benchmarks/arena_hard/utils.py:133-153](), [evalscope/benchmarks/general_arena/utils.py:15-42](), [evalscope/benchmarks/general_arena/utils.py:185-187]()

---

# Page: Agent Evaluation

# Agent Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/gdpval.md](docs/en/benchmarks/gdpval.md)
- [docs/en/benchmarks/mcp_atlas.md](docs/en/benchmarks/mcp_atlas.md)
- [docs/en/get_started/supported_dataset/agent.md](docs/en/get_started/supported_dataset/agent.md)
- [docs/en/user_guides/agent/index.md](docs/en/user_guides/agent/index.md)
- [docs/en/user_guides/agent/native.md](docs/en/user_guides/agent/native.md)
- [docs/zh/benchmarks/gdpval.md](docs/zh/benchmarks/gdpval.md)
- [docs/zh/benchmarks/mcp_atlas.md](docs/zh/benchmarks/mcp_atlas.md)
- [docs/zh/get_started/supported_dataset/agent.md](docs/zh/get_started/supported_dataset/agent.md)
- [docs/zh/user_guides/agent/index.md](docs/zh/user_guides/agent/index.md)
- [docs/zh/user_guides/agent/native.md](docs/zh/user_guides/agent/native.md)
- [evalscope/agent/runner.py](evalscope/agent/runner.py)
- [evalscope/api/agent/__init__.py](evalscope/api/agent/__init__.py)
- [evalscope/api/agent/runner.py](evalscope/api/agent/runner.py)
- [evalscope/api/agent/types.py](evalscope/api/agent/types.py)
- [evalscope/benchmarks/_meta/gdpval.json](evalscope/benchmarks/_meta/gdpval.json)
- [evalscope/benchmarks/_meta/mcp_atlas.json](evalscope/benchmarks/_meta/mcp_atlas.json)
- [evalscope/benchmarks/gdpval/gdpval_adapter.py](evalscope/benchmarks/gdpval/gdpval_adapter.py)
- [evalscope/benchmarks/mcp_atlas/metadata.py](evalscope/benchmarks/mcp_atlas/metadata.py)
- [pyproject.toml](pyproject.toml)
- [tests/api/test_gdpval_benchmark.py](tests/api/test_gdpval_benchmark.py)
- [tests/benchmark/test_agent.py](tests/benchmark/test_agent.py)

</details>



EvalScope provides a robust framework for evaluating AI agents across a spectrum of complexity, from simple tool-calling models to autonomous software engineering agents. The system supports multiple execution modes, integration with the Model Context Protocol (MCP), and a wide array of industry-standard agent benchmarks.

## Evaluation Modes

EvalScope categorizes agent evaluation into two primary operational modes based on how the agent loop is managed. Both modes are configured via `TaskConfig.agent_config` [evalscope/config.py:104-105]().

### Native AgentLoop Mode
In this mode, EvalScope orchestrates the multi-turn interaction loop. It transforms standard benchmarks (e.g., GSM8K, GAIA) into agentic tasks by allowing the model to use tools like `python_exec` or `bash` to solve problems. The framework handles the **Generate → Parse → Execute → Observe** cycle [evalscope/agent/runner.py:1-6]().

Key features include:
*   **Strategy Configuration**: Support for `function_calling`, `react`, and specialized protocols like `swe_bench_backticks` [docs/en/user_guides/agent/native.md:61-69]().
*   **Sandbox Environments**: Tools can be executed in `local` or `docker` environments to ensure isolation [evalscope/agent/runner.py:74-82]().
*   **Tool Registration**: Built-in tools for shell execution and Python, with automatic `submit` tool injection [evalscope/agent/runner.py:69-77]().

For details, see [Native AgentLoop Mode](#11.1).

### External Agent Bridge Mode
This mode is designed for evaluating off-the-shelf agent CLIs (e.g., Claude Code, Codex, OpenCode) that manage their own internal loops. EvalScope acts as a protocol translation bridge, translating requests (e.g., Anthropic Messages or Gemini generateContent) into OpenAI-compatible Chat Completions for the backend model [docs/en/user_guides/agent/bridge.md:3-3]().

Key features include:
*   **Protocol Translation**: Supports Anthropic Messages, OpenAI Responses, and Gemini protocols [docs/en/user_guides/agent/bridge.md:47-54]().
*   **AgentTrace Recording**: Captures external interactions for replay in the Web UI [docs/en/user_guides/agent/bridge.md:3-3]().
*   **Pre-built Dockerfiles**: Provided for major agent CLIs to simplify setup [docs/en/user_guides/agent/bridge.md:114-116]().

For details, see [External Agent Bridge Mode](#11.2).

## MCP Tool Integration

EvalScope supports the **Model Context Protocol (MCP)**, allowing models to access a vast ecosystem of third-party tools without custom implementation. By configuring `mcp_servers` within `NativeAgentConfig`, models can interact with local processes or remote endpoints [evalscope/agent/runner.py:112-125]().

**Supported MCP Transports:**
| Config Class | Description |
| :--- | :--- |
| `MCPServerConfigStdio` | Spawns a local MCP server process via command line [evalscope/api/agent/mcp.py:12-12](). |
| `MCPServerConfigHTTP` | Connects to remote Streamable HTTP endpoints [evalscope/api/agent/mcp.py:13-13](). |
| `MCPServerConfigSSE` | Connects to legacy Server-Sent Events (SSE) endpoints [evalscope/api/agent/mcp.py:14-14](). |

**Sources:** [evalscope/agent/runner.py:112-125](), [docs/en/user_guides/agent/native.md:140-149](), [evalscope/api/agent/mcp.py:12-14]()

## Agent Benchmark Catalog

EvalScope includes a comprehensive suite of benchmarks specifically designed for agentic capabilities, ranging from general reasoning to complex software engineering.

| Benchmark | Category | Description |
| :--- | :--- | :--- |
| `gaia` | Reasoning/Multi-turn | Requires tool use (search, fetch) for real-world questions [docs/en/get_started/supported_dataset/agent.md:12-12](). |
| `swe_bench_verified_agentic` | Coding/Agentic | Autonomous software engineering tasks with internal loop [docs/en/get_started/supported_dataset/agent.md:25-25](). |
| `gdpval` | Professional Work | Evaluates production of economically valuable deliverables [evalscope/benchmarks/gdpval/gdpval_adapter.py:56-65](). |
| `tau_bench` | Function Calling | Evaluates tool-use reasoning in realistic scenarios [docs/en/get_started/supported_dataset/agent.md:29-29](). |

**Sources:** [docs/en/get_started/supported_dataset/agent.md:7-33](), [evalscope/benchmarks/gdpval/gdpval_adapter.py:53-92]()

## System Data Flow

The following diagrams illustrate the internal architecture and data flow for both Native and External modes.

### Native Agent Loop Architecture
This diagram maps the model's interaction loop to the core Python classes and execution components.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Dataset Sample Input"]
        B["Model Thought / Reasoning"]
        C["Observation (Tool Output)"]
    end

    subgraph "Code Entity Space"
        D["TaskConfig"]
        E["NativeAgentConfig"]
        F["run_agent_loop"]
        G["get_strategy"]
        H["resolve_tools"]
        I["AgentEnvironment"]
        J["MCPServerConfig"]
    end

    A --> D
    D --> E
    E --> F
    F --> G
    F -- "Uses" --> H
    H -- "Executes in" --> I
    E -- "Configures" --> J
    J -- "Adds Tools to" --> F
    G -- "Parses" --> B
    H -- "Returns" --> C
    C -- "Fed to" --> F
    F -- "Produces" --> Final["AgentLoopResult"]
```
**Sources:** [evalscope/agent/runner.py:38-130](), [evalscope/api/agent/runner.py:34-111](), [evalscope/api/agent/__init__.py:8-22]()

### External Agent Bridge Data Flow
This diagram shows how the `ModelProxyServer` acts as a protocol translator between an external CLI and EvalScope models.

```mermaid
graph LR
    subgraph "External CLI Space"
        CLI["Agent CLI (e.g. Claude Code)"]
        REQ["Protocol Request (Anthropic/Gemini)"]
    end

    subgraph "Bridge Space"
        MPS["ModelProxyServer"]
        TS["TrialSession"]
        BTR["BridgeTraceRecorder"]
    end

    subgraph "EvalScope Model Space"
        M["Model.generate_async"]
        MO["ModelOutput"]
    end

    CLI -- "HTTP" --> REQ
    REQ -- "Captured by" --> MPS
    MPS -- "Keyed by Token" --> TS
    TS -- "Translate & Call" --> M
    M -- "Return" --> MO
    MO -- "Record" --> BTR
    MO -- "Translate & Respond" --> CLI
```
**Sources:** [evalscope/agent/external/bridge/server.py:104-168](), [evalscope/agent/external/adapter.py:125-135](), [evalscope/agent/external/bridge/__init__.py:1-8]()

## Visualization and Replay

When Agent Evaluation is enabled, EvalScope records an `AgentTrace` [evalscope/api/agent/types.py:12-12](). These traces can be visualized via the Web UI:
1. Start the service: `evalscope service --outputs ./outputs` [docs/zh/user_guides/agent/index.md:18-18]().
2. Navigate to the "Prediction" tab in the dashboard.
3. Replay step-by-step: model replies, tool calls, sandbox commands, and system observations [docs/zh/user_guides/agent/index.md:22-27]().

**Sources:** [docs/zh/user_guides/agent/index.md:14-29](), [evalscope/api/agent/types.py:12-12]()

---

# Page: Native AgentLoop Mode

# Native AgentLoop Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/agent/index.md](docs/en/user_guides/agent/index.md)
- [docs/en/user_guides/agent/native.md](docs/en/user_guides/agent/native.md)
- [docs/zh/user_guides/agent/index.md](docs/zh/user_guides/agent/index.md)
- [docs/zh/user_guides/agent/native.md](docs/zh/user_guides/agent/native.md)
- [evalscope/agent/environments/enclave.py](evalscope/agent/environments/enclave.py)
- [evalscope/agent/runner.py](evalscope/agent/runner.py)
- [evalscope/agent/strategies/swe_bench/swe_bench_backticks.py](evalscope/agent/strategies/swe_bench/swe_bench_backticks.py)
- [evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py](evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py)
- [evalscope/agent/tools/bash.py](evalscope/agent/tools/bash.py)
- [evalscope/api/agent/__init__.py](evalscope/api/agent/__init__.py)
- [evalscope/api/agent/runner.py](evalscope/api/agent/runner.py)
- [evalscope/api/agent/types.py](evalscope/api/agent/types.py)
- [evalscope/benchmarks/gaia/gaia_adapter.py](evalscope/benchmarks/gaia/gaia_adapter.py)
- [evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py](evalscope/benchmarks/swe_bench/swe_bench_agentic_adapter.py)
- [evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py](evalscope/benchmarks/swe_bench_pro/swe_bench_pro_agentic_adapter.py)
- [requirements/sandbox.txt](requirements/sandbox.txt)
- [tests/agent/test_t2_environment.py](tests/agent/test_t2_environment.py)

</details>



The **Native AgentLoop Mode** in EvalScope transforms standard benchmarks (such as GSM8K, AIME, or SWE-bench) into multi-turn agentic tasks. In this mode, EvalScope manages a closed-loop execution cycle: **Generate → Parse → Execute Tool → Observe → Regenerate**. This allows for evaluating a model's autonomous reasoning and tool-use capabilities within a controlled sandbox environment.

### 1. Architectural Overview

Native AgentLoop mode operates by wrapping the standard evaluation flow in a stateful loop. The core logic resides in the interaction between the model's generated output and the registered tools.

#### Data Flow and Logic
The loop continues until the model invokes a termination tool (typically `submit`) or the `max_steps` limit is reached.

1.  **Initialization**: The `TaskConfig` initializes a `NativeAgentConfig` object [docs/en/user_guides/agent/native.md:23-44]().
2.  **Prompt Injection**: EvalScope injects tool definitions and system instructions into the model's context [docs/en/user_guides/agent/native.md:45-47]().
3.  **The Loop**:
    *   **Generation**: The model generates a response (e.g., a function call).
    *   **Parsing**: The `AgentStrategy` parses the action based on the selected protocol (e.g., `function_calling`, `react`) [evalscope/agent/runner.py:66-67]().
    *   **Execution**: The `ToolExecutor` (invoked via `run_agent_loop`) dispatches the call to the specified `AgentEnvironment` (Docker or Local) [evalscope/agent/runner.py:112-125]().
    *   **Observation**: The tool's output (stdout/stderr) is formatted by the strategy and fed back to the model [evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py:102-109]().
4.  **Trace Recording**: Every step is recorded into an `AgentTrace` for visualization [evalscope/agent/runner.py:112-125]().

#### System Entity Map
The following diagram bridges the high-level AgentLoop concepts to specific code entities within EvalScope.

**Diagram: AgentLoop System Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["User Task Configuration"]
        AgentAction["Model Tool Call"]
        ToolResult["Tool Output/Observation"]
    end

    subgraph "Code Entity Space"
        TC["TaskConfig"] -- "contains" --> NAC["NativeAgentConfig"]
        NAC -- "defines" --> Strategy["AgentStrategy (e.g. SweBenchToolcallStrategy)"]
        
        Runner["run_native_agent"] -- "spawns" --> Loop["run_agent_loop"]
        Loop -- "uses" --> Executor["ToolExecutor"]
        Loop -- "calls" --> Model["Model.generate()"]
        
        Executor -- "runs in" --> Env["AgentEnvironment (e.g. EnclaveAgentEnvironment)"]
        
        Loop -- "updates" --> Trace["AgentTrace"]
        Trace -- "contains" --> Event["AgentTraceEvent"]
    end

    UserConfig -.-> TC
    AgentAction -.-> Event
    ToolResult -.-> Event
```
Sources: `[evalscope/agent/runner.py:38-67]()`, `[evalscope/agent/runner.py:112-125]()`, `[evalscope/agent/environments/enclave.py:107-108]()`

---

### 2. Strategy and Tool Configuration

The `NativeAgentConfig` class defines how the model interacts with tools.

| Field | Type | Description |
| :--- | :--- | :--- |
| `strategy` | `str` | The interaction protocol: `function_calling` (default), `react`, `swe_bench_toolcall`, or `swe_bench_backticks` [docs/en/user_guides/agent/native.md:62-69](). |
| `tools` | `List[str]` | Whitelist of tools: `bash`, `python_exec`. Note: `submit` is auto-injected [docs/en/user_guides/agent/native.md:71-77](). |
| `max_steps` | `int` | Maximum iterations per sample (e.g., 5-10 for Math, 100+ for SWE-bench) [docs/en/user_guides/agent/native.md:58](). |
| `environment` | `str` | Execution environment: `local` or `docker` [docs/en/user_guides/agent/native.md:56](). |

#### Interaction Strategies
*   **`function_calling`**: Uses the model's native API support for tools (e.g., OpenAI/DashScope compatible).
*   **`react`**: Implements the "Thought-Action-Observation" pattern for models without native tool-calling support.
*   **`swe_bench_toolcall`**: Specifically for SWE-bench; exposes a single `bash` tool and uses a sentinel string (`COMPLETE_TASK_AND_SUBMIT_FINAL_OUTPUT`) for submission instead of a `submit` tool [evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py:1-7]().
*   **`swe_bench_backticks`**: Text-based fallback where the model emits shell commands inside `mswea_bash_command` markdown blocks [evalscope/agent/strategies/swe_bench/swe_bench_backticks.py:1-10]().

Sources: `[docs/en/user_guides/agent/native.md:48-78]()`, `[evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py:30-47]()`, `[evalscope/agent/strategies/swe_bench/swe_bench_backticks.py:48-57]()`

---

### 3. Sandbox Environment Setup

EvalScope utilizes an `AgentEnvironment` to isolate tool execution. The configuration is resolved by merging task-level settings with per-sample overrides.

#### Implementation: Environment Resolution
The `run_native_agent` function orchestrates the environment setup [evalscope/agent/runner.py:38-46]().

*   **Precedence**: Configuration is resolved in order: `TaskConfig.sandbox` → `build_sandbox_config(sample)` → `agent_config.environment_extra` [evalscope/agent/runner.py:133-149]().
*   **Lifecycle**: For `docker` (aliased to `enclave`), the `EnclaveAgentEnvironment` manages a `SandboxHandle` via `ms_enclave` [evalscope/agent/environments/enclave.py:1-18]().

**Diagram: Environment and Tool Execution**
```mermaid
sequenceDiagram
    participant Loop as run_agent_loop
    participant Executor as ToolExecutor
    participant Handler as ToolHandler (e.g. run_bash)
    participant Env as EnclaveAgentEnvironment (Docker)

    Loop->>Executor: execute(tool_call)
    Executor->>Handler: __call__(call, env)
    Handler->>Env: exec(command, timeout)
    Env->>Env: Render Command with Exports
    Env-->>Handler: ExecResult(stdout, stderr)
    Handler-->>Executor: Formatted Observation String
    Executor-->>Loop: ChatMessageTool
```
Sources: `[evalscope/agent/runner.py:133-175]()`, `[evalscope/agent/tools/bash.py:32-41]()`, `[evalscope/agent/environments/enclave.py:107-132]()`

---

### 4. MCP Server Integration

EvalScope supports the **Model Context Protocol (MCP)**, allowing models to access a vast ecosystem of external tools (e.g., Google Search, GitHub, Fetch) without custom tool definitions.

#### Connection Methods
Native AgentLoop mode supports three MCP transports [docs/en/user_guides/agent/native.md:143-149]():

1.  **`MCPServerConfigStdio`**: Spawns a local process (e.g., `python -m mcp_server_fetch`) [docs/en/user_guides/agent/native.md:119-123]().
2.  **`MCPServerConfigHTTP`**: Connects to a remote Streamable HTTP endpoint [docs/en/user_guides/agent/native.md:125-129]().
3.  **`MCPServerConfigSSE`**: Connects to legacy Server-Sent Events endpoints.

#### Tool Resolution
During loop initialization, the `mcp_configs` from `NativeAgentConfig` are passed to `run_agent_loop` [evalscope/agent/runner.py:123](). MCP tool failures are fed back as observations to allow model retries [docs/en/user_guides/agent/native.md:138-139]().

Sources: `[docs/en/user_guides/agent/native.md:90-151]()`, `[evalscope/agent/runner.py:112-125]()`

---

### 5. AgentTrace Recording

The `AgentTrace` system captures every interaction within the loop for post-evaluation analysis and visualization.

#### Trace Structure
A trace is initialized at the start of `run_agent_loop` [evalscope/agent/runner.py:112-125](). It captures:
*   **Strategy and Environment**: The configuration used for the run (e.g., `trace_strategy_name`, `trace_env_name`).
*   **Steps**: Sequential records of model generations, tool calls, and observations.
*   **Metadata**: Sample IDs and termination reasons (e.g., `submission_source` hit via sentinel) [evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py:131-136]().

These traces can be visualized using the `evalscope service` dashboard [docs/zh/user_guides/agent/index.md:14-29]().

Sources: `[evalscope/agent/runner.py:112-130]()`, `[evalscope/agent/strategies/swe_bench/swe_bench_toolcall.py:128-136]()`, `[docs/zh/user_guides/agent/index.md:14-29]()`

---

# Page: External Agent Bridge Mode

# External Agent Bridge Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/agent/bridge.md](docs/en/user_guides/agent/bridge.md)
- [docs/zh/user_guides/agent/bridge.md](docs/zh/user_guides/agent/bridge.md)
- [evalscope/agent/external/adapter.py](evalscope/agent/external/adapter.py)
- [evalscope/agent/external/bridge/server.py](evalscope/agent/external/bridge/server.py)
- [evalscope/agent/external/bridge/sse_anthropic.py](evalscope/agent/external/bridge/sse_anthropic.py)
- [evalscope/agent/external/bridge/translate_anthropic.py](evalscope/agent/external/bridge/translate_anthropic.py)
- [evalscope/agent/external/runners/claude_code.py](evalscope/agent/external/runners/claude_code.py)
- [evalscope/agent/external/runners/codex.py](evalscope/agent/external/runners/codex.py)
- [evalscope/agent/external/runners/gemini_cli.py](evalscope/agent/external/runners/gemini_cli.py)
- [evalscope/agent/external/runners/hermes.py](evalscope/agent/external/runners/hermes.py)
- [evalscope/agent/external/runners/opencode.py](evalscope/agent/external/runners/opencode.py)
- [evalscope/api/model/__init__.py](evalscope/api/model/__init__.py)
- [evalscope/api/model/lazy_model.py](evalscope/api/model/lazy_model.py)
- [evalscope/models/anthropic_compatible.py](evalscope/models/anthropic_compatible.py)
- [evalscope/models/utils/anthropic.py](evalscope/models/utils/anthropic.py)
- [tests/agent/external/test_anthropic_bridge_prompt_cache.py](tests/agent/external/test_anthropic_bridge_prompt_cache.py)
- [tests/models/test_anthropic_prompt_cache.py](tests/models/test_anthropic_prompt_cache.py)

</details>



The **External Agent Bridge Mode** allows EvalScope to evaluate off-the-shelf agent CLIs (such as Claude Code, Codex, OpenCode, Gemini CLI, or Hermes) directly. In this mode, EvalScope acts as a **protocol translator** and orchestrator, sitting between the external agent framework and the evaluation model. It captures the full interaction as an `AgentTrace` for visualization without requiring any modifications to the agent CLI itself [docs/en/user_guides/agent/bridge.md:1-4]().

## Overview and Purpose

While the [Native AgentLoop Mode](11.1) is designed to wrap regular benchmarks in a multi-turn loop managed by EvalScope, the Bridge Mode is designed for:
*   **Benchmarking existing agent frameworks**: Measuring the performance of tools like Claude Code on standard datasets like SWE-bench Pro or GAIA [docs/en/user_guides/agent/bridge.md:9-10]().
*   **Cross-model comparison**: Running the same agent CLI against different backend models (e.g., Qwen-3 Max, DeepSeek-V3) to evaluate their support for agentic workloads [docs/en/user_guides/agent/bridge.md:12-13]().
*   **Protocol Translation**: Transparently converting specialized protocols (like Anthropic Messages, Gemini `generateContent`, or OpenAI Responses) into standard OpenAI Chat Completions for the backend [docs/en/user_guides/agent/bridge.md:15-16]().

Sources: [docs/en/user_guides/agent/bridge.md:1-17]()

## System Architecture and Data Flow

The Bridge Mode operates by spawning the agent CLI in a controlled environment (Local or Docker) and intercepting its network requests via an in-process HTTP proxy server.

### Protocol Translation Layer
The `ModelProxyServer` [evalscope/agent/external/bridge/server.py:137-148]() listens on a local port and translates inbound requests. For example, `claude-code` emits Anthropic Messages, which are translated using `anthropic_request_to_messages` [evalscope/agent/external/bridge/translate_anthropic.py:38-46]() into standard `ChatMessage` objects for the EvalScope model layer. 

The bridge supports synthetic streaming: for agents that require streaming responses (like Claude Code), the bridge awaits the full `ModelOutput` from the backend and then synthesizes an SSE (Server-Sent Events) stream using `stream_anthropic_response` [evalscope/agent/external/bridge/sse_anthropic.py:36-46](), simulating the timing and chunking of the native API [evalscope/agent/external/bridge/sse_anthropic.py:10-18]().

### Data Flow Diagram
The following diagram illustrates how EvalScope bridges the "Natural Language Space" (User Prompt/Dataset) to the "Code Entity Space" (Agent CLI execution and API calls).

**Title: External Agent Bridge Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        DS["Dataset (e.g. gsm8k, gaia)"] -- "Sample.input" --> TC["TaskConfig"]
    end

    subgraph "EvalScope Core (Code Entity Space)"
        TC -- "agent_config" --> EAC["ExternalAgentConfig"]
        EAC -- "framework" --> Runner["AgentRunner (e.g. ClaudeCodeRunner)"]
        
        subgraph "Bridge Infrastructure"
            Proxy["ModelProxyServer"]
            Trial["TrialSession"]
            Recorder["BridgeTraceRecorder"]
            Trans["translate_anthropic.py"]
        end
    end

    subgraph "Sandbox (Docker/Local)"
        Runner -- "subprocess.run" --> CLI["Agent CLI (claude --print)"]
        CLI -- "Anthropic Messages" --> Proxy
        Proxy -- "anthropic_request_to_messages" --> Trans
        Trans -- "Model.generate_async" --> Backend["Backend Model (OpenAI API)"]
        Backend -- "ModelOutput" --> Proxy
        Proxy -- "stream_anthropic_response" --> CLI
    end

    Proxy -- "record_event" --> Recorder
    Recorder -- "generate" --> Trace["AgentTrace"]
```
Sources: [docs/en/user_guides/agent/bridge.md:3-4](), [evalscope/agent/external/bridge/server.py:137-165](), [evalscope/agent/external/adapter.py:48-92](), [evalscope/agent/external/bridge/translate_anthropic.py:38-66]()

## Configuration

The primary configuration object is `ExternalAgentConfig`, which is passed to the `TaskConfig` [docs/en/user_guides/agent/bridge.md:23-39]().

### ExternalAgentConfig Key Fields

| Field | Description | Recommended Values |
| :--- | :--- | :--- |
| `framework` | The name of the external agent CLI to drive. | `'claude-code'`, `'codex'`, `'opencode'`, `'gemini-cli'`, `'hermes'` |
| `environment` | Execution environment for the CLI. | `'local'` (dev), `'docker'` (production) |
| `timeout` | Wall-clock timeout (seconds) per sample. | `120` (math), `1800+` (code fix) |
| `environment_extra` | Sandbox-specific parameters (e.g., image name). | `{'sandbox_config': {'image': 'evalscope-claude-code:latest'}}` |
| `kwargs` | Framework-specific arguments (e.g., `auto_install`, `allowed_tools`). | `{}` |

Sources: [docs/en/user_guides/agent/bridge.md:58-77](), [evalscope/agent/external/adapter.py:48-57]()

## Implementation Detail: ModelProxyServer

The `ModelProxyServer` is a per-loop singleton managed via `AsyncioLoopRunner` [evalscope/agent/external/bridge/server.py:137-148](). It ensures that each worker thread in a parallel evaluation has its own isolated bridge instance and port [evalscope/agent/external/bridge/server.py:140-144]().

### Trial Sessions
When a sample starts, the bridge creates a `TrialSession` [evalscope/agent/external/bridge/server.py:104-121](). This session generates a unique bearer token that the runner injects into the agent's environment [evalscope/agent/external/bridge/server.py:6-7](). This token allows the proxy to route traffic from a specific subprocess back to the correct `Model` instance and `BridgeTraceRecorder` [evalscope/agent/external/bridge/server.py:138-144]().

**Title: Sandbox and Bridge Session Relationship**
```mermaid
classDiagram
    class AgentRunner {
        <<interface>>
        +run(task: ExternalAgentTask, env: AgentEnvironment) AgentRunResult
    }
    class ClaudeCodeRunner {
        +framework_name: "claude-code"
    }
    class ModelProxyServer {
        +get_or_start(host, port) ModelProxyServer
        +trial_session(model, framework) TrialSession
    }
    class TrialSession {
        +trial_id: str
        +token: str
        +endpoint_view(for_env) BridgeEndpoint
    }
    class BridgeTraceRecorder {
        +record_run_start()
        +record_model_request()
    }

    AgentRunner ..> ModelProxyServer : requests session
    ModelProxyServer "1" *-- "many" TrialSession
    TrialSession "1" *-- "1" BridgeTraceRecorder
    ClaudeCodeRunner --|> AgentRunner
```
Sources: [evalscope/agent/external/bridge/server.py:104-165](), [evalscope/agent/external/adapter.py:131-158](), [evalscope/agent/external/runners/base.py:43-65]()

## Advanced: Prompt Caching Support

EvalScope's bridge supports **Anthropic Prompt Caching**. When an agent like Claude Code sends `cache_control` markers in its messages, the bridge preserves these markers through the translation layer [evalscope/agent/external/bridge/translate_anthropic.py:1-6]().

*   **Preservation**: Markers are stored in the `internal` field of `ChatMessage` objects [evalscope/agent/external/bridge/translate_anthropic.py:151-155]().
*   **Restoration**: If the backend model is an `AnthropicCompatibleAPI`, it extracts these markers to enable native prompt caching on the Anthropic API [evalscope/models/anthropic_compatible.py:141-148]().
*   **Strategies**: Supports `evaluation` (caching system prompts/tools) and `recent_messages` (caching the rolling conversation) [evalscope/models/utils/anthropic.py:44-46]().

Sources: [evalscope/agent/external/bridge/translate_anthropic.py:1-7](), [evalscope/models/anthropic_compatible.py:140-148](), [evalscope/models/utils/anthropic.py:72-80]()

## Trace Visualization

Every sample run through the bridge generates an `AgentTrace`. The `BridgeTraceRecorder` captures:
1.  **Model Requests**: The translated transcript sent to the LLM [evalscope/agent/external/bridge/server.py:28]().
2.  **Model Outputs**: The raw response including reasoning and token usage [evalscope/agent/external/bridge/sse_anthropic.py:108-118]().
3.  **Tool Usage**: Inferred from the protocol (e.g., `tool_use` blocks in Anthropic Messages) [evalscope/agent/external/bridge/translate_anthropic.py:120-131]().

To view the trace, users launch the `evalscope service` and use the Web Dashboard to replay the agent's trajectory step-by-step [docs/en/user_guides/agent/bridge.md:3-4]().

Sources: [evalscope/agent/external/bridge/server.py:120-121](), [evalscope/agent/external/adapter.py:158-175]()

---

# Page: Custom Evaluation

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

# Page: Custom Datasets

# Custom Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [custom_eval/text/qa/example.jsonl](custom_eval/text/qa/example.jsonl)
- [docs/en/advanced_guides/custom_dataset/llm.md](docs/en/advanced_guides/custom_dataset/llm.md)
- [docs/en/advanced_guides/custom_dataset/vlm.md](docs/en/advanced_guides/custom_dataset/vlm.md)
- [docs/en/get_started/introduction.md](docs/en/get_started/introduction.md)
- [docs/en/get_started/supported_dataset/index.md](docs/en/get_started/supported_dataset/index.md)
- [docs/en/user_guides/backend/vlmevalkit_backend.md](docs/en/user_guides/backend/vlmevalkit_backend.md)
- [docs/zh/advanced_guides/custom_dataset/llm.md](docs/zh/advanced_guides/custom_dataset/llm.md)
- [docs/zh/advanced_guides/custom_dataset/vlm.md](docs/zh/advanced_guides/custom_dataset/vlm.md)
- [docs/zh/get_started/introduction.md](docs/zh/get_started/introduction.md)
- [docs/zh/get_started/supported_dataset/index.md](docs/zh/get_started/supported_dataset/index.md)
- [docs/zh/user_guides/backend/vlmevalkit_backend.md](docs/zh/user_guides/backend/vlmevalkit_backend.md)
- [evalscope/benchmarks/general_mcq/general_mcq_adapter.py](evalscope/benchmarks/general_mcq/general_mcq_adapter.py)
- [evalscope/benchmarks/general_qa/general_qa_adapter.py](evalscope/benchmarks/general_qa/general_qa_adapter.py)
- [evalscope/benchmarks/ifeval/ifeval_adapter.py](evalscope/benchmarks/ifeval/ifeval_adapter.py)
- [evalscope/benchmarks/ifeval/instructions.py](evalscope/benchmarks/ifeval/instructions.py)

</details>



## Purpose and Scope

This document describes how to evaluate models on custom datasets using EvalScope's predefined dataset formats. EvalScope provides general-purpose adapters that handle common evaluation scenarios for Large Language Models (LLM) and Vision-Language Models (VLM) without requiring custom code.

For information about creating custom benchmark adapters with specialized logic, see [Custom Benchmark Adapters](#12.2). For custom scoring functions, see [Custom Metrics](#12.3).

## Overview

EvalScope supports several predefined dataset formats for custom data, mapped to specific adapter classes. These adapters handle the conversion from local file formats (JSONL/CSV/TSV) to the internal `Sample` format.

| Format | Adapter Class | Dataset Name | Use Case |
|--------|---------------|--------------|----------|
| **LLM Multiple-Choice** | `GeneralMCQAdapter` | `general_mcq` | Questions with 2-10 labeled choices |
| **LLM Question-Answering** | `GeneralQAAdapter` | `general_qa` | Open-ended text generation (BLEU/Rouge) |
| **LLM Function Calling** | `GeneralFCAdapter` | `general_fc` | Tool invocation and parameter validation |
| **VLM Question-Answering** | `GeneralVQAAdapter` | `general_vqa` | Multimodal QA (Image/Audio/Video) |
| **VLM Multiple-Choice** | `GeneralVMCQAdapter` | `general_vmcq` | Multimodal MCQ with image placeholders |

**Sources:** [docs/en/advanced_guides/custom_dataset/llm.md:3-77](), [docs/en/advanced_guides/custom_dataset/vlm.md:3-8](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:18-58](), [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:15-71]()

## System Architecture

The diagram below bridges the configuration space to the internal code entities responsible for processing custom data.

### Configuration to Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language / User Input"
        TaskConfig["TaskConfig(datasets=['general_mcq'])"]
        DatasetArgs["dataset_args['general_mcq']"]
    end
    
    subgraph "Code Entity Space: Adapters"
        GeneralMCQ["GeneralMCQAdapter"]
        GeneralQA["GeneralQAAdapter"]
        GeneralVQA["GeneralVQAAdapter"]
        GeneralFC["GeneralFCAdapter"]
    end
    
    subgraph "Code Entity Space: Data Pipeline"
        LocalLoader["LocalDataLoader"]
        CSVParser["CSV Parser"]
        JSONLParser["JSONL Parser"]
        RecordToSample["record_to_sample()"]
    end
    
    subgraph "Code Entity Space: Scoring"
        MatchScore["match_score()"]
        RuleMetrics["Accuracy, BLEU, Rouge"]
        FCMetrics["tool_call_f1, schema_accuracy"]
        LLMJudge["JudgeSystem (LLM Judge)"]
    end
    
    TaskConfig --> DatasetArgs
    DatasetArgs --> GeneralMCQ
    DatasetArgs --> GeneralQA
    DatasetArgs --> GeneralVQA
    DatasetArgs --> GeneralFC
    
    GeneralMCQ --> LocalLoader
    GeneralQA --> LocalLoader
    GeneralFC --> LocalLoader
    
    LocalLoader --> CSVParser
    LocalLoader --> JSONLParser
    
    CSVParser --> RecordToSample
    JSONLParser --> RecordToSample
    
    RecordToSample --> MatchScore
    MatchScore --> RuleMetrics
    MatchScore --> FCMetrics
    MatchScore --> LLMJudge
```

**Sources:** [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:72-117](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:58-90](), [docs/en/advanced_guides/custom_dataset/vlm.md:195-216]()

## Large Language Model (LLM) Formats

### Multiple-Choice Questions (MCQ)

`GeneralMCQAdapter` supports single and multiple correct answers with flexible choice counts (up to 10).

**Data Format:**
- **CSV**: `id,question,A,B,C,D,answer` [docs/en/advanced_guides/custom_dataset/llm.md:20-26]()
- **JSONL**: `{"id": "1", "question": "...", "A": "...", "B": "...", "answer": "C"}` [docs/en/advanced_guides/custom_dataset/llm.md:36-41]()

**Implementation Details:**
The adapter extracts choices dynamically based on keys `A` through `J` [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:77-101](). If `multiple_correct` is enabled via `extra_params`, the `answer` field must be a list of letters (e.g., `["A", "C"]`) [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:104-109]().

**Sources:** [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:72-117](), [docs/en/advanced_guides/custom_dataset/llm.md:89-112]()

### Question-Answering (QA)

`GeneralQAAdapter` supports three JSONL structures for open-ended text generation tasks:
1. **System + Query**: `{"system": "...", "query": "...", "response": "..."}` [docs/en/advanced_guides/custom_dataset/llm.md:161-161]()
2. **Query only**: `{"query": "...", "response": "..."}` [docs/en/advanced_guides/custom_dataset/llm.md:162-162]()
3. **Messages**: `{"messages": [{"role": "user", "content": "..."}], "response": "..."}` [docs/en/advanced_guides/custom_dataset/llm.md:163-163]()

**Evaluation Metrics:**
- **Reference-based**: Default metrics are `ROUGE` (specifically `Rouge-L-R` as main score) and `BLEU` [evalscope/benchmarks/general_qa/general_qa_adapter.py:45-51](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:118-118]().
- **LLM Judge**: Can be configured for semantic correctness assessment [docs/en/advanced_guides/custom_dataset/llm.md:143-145]().

**Sources:** [evalscope/benchmarks/general_qa/general_qa_adapter.py:58-119](), [docs/en/advanced_guides/custom_dataset/llm.md:140-177]()

## Multimodal (VLM) Formats

### General-VQA (OpenAI Format)

Supports complex multimodal inputs including images, audio, and video using the OpenAI message format [docs/en/advanced_guides/custom_dataset/vlm.md:5-10]().

**Supported Modalities:**
- **Images**: Local path, HTTP URL, or Base64 [docs/en/advanced_guides/custom_dataset/vlm.md:36-40]().
- **Audio**: Local path or Base64 in `input_audio` format (wav/mp3) [docs/en/advanced_guides/custom_dataset/vlm.md:120-134]().
- **Video**: Local path, URL, or Base64 in `video_url` format (mp4/mpeg/mov) [docs/en/advanced_guides/custom_dataset/vlm.md:168-188]().

**Sources:** [docs/en/advanced_guides/custom_dataset/vlm.md:12-50](), [docs/en/advanced_guides/custom_dataset/vlm.md:120-188]()

## Data Flow and Implementation

The following diagram illustrates the data transformation flow from raw file records to the internal `Sample` entity and finally to evaluation scores.

### Data Transformation Pipeline

```mermaid
sequenceDiagram
    participant U as User (TaskConfig)
    participant A as DataAdapter (e.g. GeneralMCQAdapter)
    participant L as LocalDataLoader
    participant M as Model
    participant S as Scorer (match_score)

    U->>A: dataset_args(local_path, subset_list)
    A->>L: load_from_disk(use_local_loader=True)
    L-->>A: List[Dict] (Raw Records)
    loop For each record
        A->>A: record_to_sample(record)
        Note right of A: Converts Dict to Sample object
    end
    A-->>M: List[Sample]
    M-->>A: List[Prediction]
    A->>S: match_score(prediction, target)
    S-->>U: Final Metrics (Score)
```

### Key Classes and Functions

- **`BenchmarkMeta`**: Defines metadata like `dataset_id`, `metric_list`, and `extra_params` for registration [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:16-70](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:18-57]().
- **`record_to_sample`**: Normalizes diverse input formats (e.g., mapping `query` or `question` to `Sample.input`) [evalscope/benchmarks/general_qa/general_qa_adapter.py:66-89](), [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:94-116]().
- **`match_score`**: Calculates per-sample metrics. For `general_qa`, it invokes `compute_rouge_score_one_sample_zh` and `bleu_ngram_one_sample` [evalscope/benchmarks/general_qa/general_qa_adapter.py:91-119]().

**Sources:** [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:72-117](), [evalscope/benchmarks/general_qa/general_qa_adapter.py:58-119]()

## Configuration Examples

### Running MCQ with Multiple Correct Answers

```python
from evalscope import TaskConfig, run_task

task_cfg = TaskConfig(
    model='Qwen/Qwen2-0.5B-Instruct',
    datasets=['general_mcq'],
    dataset_args={
        'general_mcq': {
            'local_path': 'custom_eval/text/mcq',
            'subset_list': ['example_multi'],
            'extra_params': {
                'multiple_correct': True,
                # 'use_cot': True,  # Optional: enable CoT template
            }
        }
    },
)
run_task(task_cfg=task_cfg)
```

**Sources:** [docs/en/advanced_guides/custom_dataset/llm.md:116-134](), [evalscope/benchmarks/general_mcq/general_mcq_adapter.py:82-89]()

### Running Multimodal QA (General-VQA)

```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

task_cfg = TaskConfig(
    model='qwen-vl-plus',
    eval_type='openai_api',
    datasets=['general_vqa'],
    dataset_args={
        'general_vqa': {
            'local_path': 'custom_eval/multimodal/vqa',
            'subset_list': ['example_openai'],
        }
    },
)

result = run_task(task_cfg=task_cfg)
```

**Sources:** [docs/en/advanced_guides/custom_dataset/vlm.md:195-216]()

---

# Page: Custom Benchmark Adapters

# Custom Benchmark Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [custom_eval/text/mcq/example_dev.jsonl](custom_eval/text/mcq/example_dev.jsonl)
- [custom_eval/text/mcq/example_val.jsonl](custom_eval/text/mcq/example_val.jsonl)
- [docs/en/advanced_guides/add_benchmark.md](docs/en/advanced_guides/add_benchmark.md)
- [docs/en/advanced_guides/custom_model.md](docs/en/advanced_guides/custom_model.md)
- [docs/en/benchmarks/trivia_qa.md](docs/en/benchmarks/trivia_qa.md)
- [docs/zh/advanced_guides/add_benchmark.md](docs/zh/advanced_guides/add_benchmark.md)
- [docs/zh/advanced_guides/custom_model.md](docs/zh/advanced_guides/custom_model.md)
- [docs/zh/benchmarks/trivia_qa.md](docs/zh/benchmarks/trivia_qa.md)
- [evalscope/api/benchmark/adapters/default_data_adapter.py](evalscope/api/benchmark/adapters/default_data_adapter.py)
- [evalscope/api/benchmark/benchmark.py](evalscope/api/benchmark/benchmark.py)
- [examples/custom/custom_eval_model.py](examples/custom/custom_eval_model.py)

</details>



This document explains how to implement custom benchmark adapters to evaluate models on new datasets or tasks. Benchmark adapters are responsible for loading datasets, formatting prompts, executing model inference, calculating metrics, and generating reports.

## Overview

A **benchmark adapter** is a class that implements the complete evaluation pipeline for a specific benchmark or task type. EvalScope provides a robust hierarchy of classes to minimize boilerplate:

- **`DataAdapter`**: Abstract base class defining the required interface ([evalscope/api/benchmark/benchmark.py:24-109]()).
- **`DefaultDataAdapter`**: Full-featured implementation with hooks for customization, data loading, and inference orchestration ([evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]()).
- **`MultiChoiceAdapter`**: Specialized adapter for multiple-choice tasks (e.g., MMLU, C-Eval) that handles option formatting and letter extraction ([docs/en/advanced_guides/add_benchmark.md:231-235]()).

Custom adapters extend these classes and override specific methods to implement benchmark-specific logic while inheriting common functionality like caching and parallel processing.

**Sources:** [evalscope/api/benchmark/benchmark.py:24-109](), [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44](), [docs/en/advanced_guides/add_benchmark.md:18-22]()

---

## Adapter Architecture

### Class Hierarchy and Call Flow

The `DataAdapter` uses a Pipeline architecture, supporting custom behavior through hook methods.

```mermaid
graph TB
    subgraph "Base Interfaces"
        ABC["ABC"]
        LLMJudgeMixin["LLMJudgeMixin"]
    end

    subgraph "Core Adapter Logic"
        DataAdapter["DataAdapter (Abstract)"]
        DefaultDataAdapter["DefaultDataAdapter"]
    end

    subgraph "Specialized Adapters"
        MultiChoiceAdapter["MultiChoiceAdapter"]
        AgentAdapter["AgentAdapter"]
        VisionLanguageAdapter["VisionLanguageAdapter"]
    end
    
    ABC --> DataAdapter
    LLMJudgeMixin --> DataAdapter
    DataAdapter --> DefaultDataAdapter
    DefaultDataAdapter --> MultiChoiceAdapter
    DefaultDataAdapter --> AgentAdapter
    DefaultDataAdapter --> VisionLanguageAdapter
    
    style DataAdapter stroke-width:2px
    style DefaultDataAdapter stroke-width:2px
```

**Mixin Capabilities:**
- `LLMJudgeMixin`: Inherited by `DataAdapter` to provide LLM-as-a-judge capabilities for subjective evaluation ([evalscope/api/benchmark/benchmark.py:24-33]()).

**Sources:** [evalscope/api/benchmark/benchmark.py:24-34](), [docs/en/advanced_guides/add_benchmark.md:20-22](), [CONTRIBUTING.md:171-182]()

---

## Evaluation Data Flow

The following diagram bridges the **Natural Language Space** (Evaluation Task) to the **Code Entity Space** (Class Methods and Dataclasses).

```mermaid
sequenceDiagram
    participant User as "run_task()"
    participant Adapter as "DefaultDataAdapter"
    participant Sample as "Sample (Dataclass)"
    participant State as "TaskState (Dataclass)"
    participant Score as "SampleScore (Dataclass)"

    User->>Adapter: load_dataset()
    Adapter->>Adapter: record_to_sample(record)
    Note right of Adapter: Implementation: record_to_sample()
    Adapter-->>Sample: Returns Sample(input, target, metadata)
    
    User->>Adapter: run_inference(model, sample)
    Adapter->>Adapter: process_sample_input(sample)
    Note right of Adapter: Applies prompt templates
    Adapter-->>State: Returns TaskState(model, sample, output)

    User->>Adapter: calculate_metrics(task_state)
    Adapter->>Adapter: extract_answer(prediction, task_state)
    Note right of Adapter: Implementation: extract_answer()
    Adapter->>Adapter: match_score()
    Adapter-->>Score: Returns SampleScore(score, sample_id)
```

**Sources:** [docs/en/advanced_guides/add_benchmark.md:24-62](), [evalscope/api/benchmark/adapters/default_data_adapter.py:50-68](), [evalscope/api/benchmark/benchmark.py:76-86]()

---

## Creating a Custom Adapter

### Step 1: Registration
Use the `@register_benchmark` decorator with `BenchmarkMeta`. This metadata defines the dataset source, metrics, and default templates. Adapters are auto-discovered if placed in `evalscope/benchmarks/` ([CONTRIBUTING.md:167-168]()).

```python
@register_benchmark(
    BenchmarkMeta(
        name='my_benchmark',
        dataset_id='org/dataset-name',
        subset_list=['default'],
        metric_list=['acc'],
        few_shot_num=0,
        prompt_template='Question: {question}\nAnswer:',
    )
)
class MyBenchmarkAdapter(DefaultDataAdapter):
    pass
```

**Sources:** [CONTRIBUTING.md:186-220](), [docs/en/advanced_guides/add_benchmark.md:13-17]()

### Step 2: Implement record_to_sample()
This method is **mandatory**. It converts a raw dictionary from the dataset into a standardized `Sample` object ([docs/en/advanced_guides/add_benchmark.md:162-164]()).

```python
def record_to_sample(self, record: Dict[str, Any]) -> Sample:
    return Sample(
        input=record['question'],
        target=record['answer'],
        metadata={'id': record.get('id')}
    )
```

**Sources:** [docs/en/advanced_guides/add_benchmark.md:164-176](), [evalscope/api/benchmark/adapters/default_data_adapter.py:346-353]()

### Step 3: Implement Answer Extraction and Scoring
Optional overrides to handle specific model output formats or custom metrics.

| Method | Purpose | Implementation Timing |
|--------|---------|----------------------|
| `extract_answer` | Clean model output (e.g., regex extraction) | Before metric calculation ([docs/en/advanced_guides/add_benchmark.md:186-190]()) |
| `match_score` | Compare prediction vs. target | Inside `calculate_metrics` ([docs/en/advanced_guides/add_benchmark.md:50]()) |
| `sample_to_fewshot` | Format a sample for few-shot prompts | During prompt construction ([docs/en/advanced_guides/add_benchmark.md:180-184]()) |

**Sources:** [docs/en/advanced_guides/add_benchmark.md:178-208](), [evalscope/api/benchmark/adapters/default_data_adapter.py:158-183]()

---

## Core Data Structures

The evaluation pipeline relies on standardized dataclasses to pass information between phases.

| Class | Role | Key Fields |
|-------|------|------------|
| `Sample` | Input definition | `input`, `target`, `choices`, `subset_key`, `metadata` ([docs/en/advanced_guides/add_benchmark.md:70-78]()) |
| `TaskState` | Execution state | `model`, `sample`, `messages`, `output`, `completed` ([docs/en/advanced_guides/add_benchmark.md:84-94]()) |
| `Score` | Metric result | `value` (Dict), `extracted_prediction`, `prediction` ([docs/en/advanced_guides/add_benchmark.md:111-117]()) |
| `AggScore` | Summary result | `metric`, `value`, `subset`, `num_samples`, `agg_method` ([docs/en/advanced_guides/add_benchmark.md:135-143]()) |

**Sources:** [docs/en/advanced_guides/add_benchmark.md:66-143](), [evalscope/api/benchmark/benchmark.py:8-11]()

---

## Advanced Features

### Hook Method System
`DataAdapter` provides hooks to inject logic at specific points in the lifecycle:

- **Inference Phase**: `_on_inference_start`, `_on_inference`, `_on_inference_end` ([docs/en/advanced_guides/add_benchmark.md:214-217]()).
- **Reporting Phase**: `_on_generate_report`, `_on_generate_report_end` ([docs/en/advanced_guides/add_benchmark.md:219-221]()).

### Data Loading Logic
`DefaultDataAdapter` manages loading from local or remote sources. It uses `RemoteDataLoader` or `LocalDataLoader` based on the `dataset_id` path ([evalscope/api/benchmark/adapters/default_data_adapter.py:70-83]()).

1. **`load_dataset()`**: Orchestrates the entire loading and post-processing flow ([evalscope/api/benchmark/adapters/default_data_adapter.py:50-68]()).
2. **`_post_process_samples()`**: Applies prompt templates and handles few-shot example injection ([evalscope/api/benchmark/adapters/default_data_adapter.py:126-135]()).

**Sources:** [evalscope/api/benchmark/adapters/default_data_adapter.py:50-135](), [docs/en/advanced_guides/add_benchmark.md:22-62]()

---

# Page: Custom Metrics

# Custom Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/aigc/t2i.md](docs/en/user_guides/aigc/t2i.md)
- [docs/zh/user_guides/aigc/t2i.md](docs/zh/user_guides/aigc/t2i.md)
- [evalscope/api/benchmark/adapters/text2image_adapter.py](evalscope/api/benchmark/adapters/text2image_adapter.py)
- [evalscope/api/metric/__init__.py](evalscope/api/metric/__init__.py)
- [evalscope/api/metric/metric.py](evalscope/api/metric/metric.py)
- [evalscope/benchmarks/text2image/evalmuse_adapter.py](evalscope/benchmarks/text2image/evalmuse_adapter.py)
- [evalscope/benchmarks/text2image/general_t2i_adapter.py](evalscope/benchmarks/text2image/general_t2i_adapter.py)
- [evalscope/benchmarks/tool_bench/utils.py](evalscope/benchmarks/tool_bench/utils.py)
- [evalscope/metrics/__init__.py](evalscope/metrics/__init__.py)
- [requirements/aigc.txt](requirements/aigc.txt)

</details>



## Purpose and Scope

This document explains how to create and integrate custom evaluation metrics into EvalScope's evaluation system. Custom metrics allow you to implement domain-specific scoring logic beyond the built-in metrics (BLEU, Rouge, Accuracy, etc.) described in section 9.1.

The metric system is designed to be pluggable, allowing users to register new metric classes and apply them to specific benchmarks via configuration. This is particularly relevant for specialized tasks like Text-to-Image (T2I) evaluation, where metrics often involve vision-language models.

Sources: [evalscope/api/metric/metric.py:10-22](), [evalscope/api/metric/metric.py:53-72]()

---

## Metric System Overview

### Architecture

The metric system in EvalScope follows a registry-based architecture. Metrics are defined as classes, registered with a unique name, and then referenced in the `TaskConfig` or `BenchmarkMeta`.

```mermaid
graph TB
    subgraph "Metric Definition Space"
        MetricBase["Metric Class (evalscope.api.metric.Metric)"]
        SingletonMetric["SingletonMetric Class"]
        T2IMetric["T2IMetric Class"]
        CustomMetric["User Custom Metric"]
        
        MetricBase --> SingletonMetric
        SingletonMetric --> T2IMetric
        T2IMetric --> CustomMetric
    end
    
    subgraph "Registry Space"
        Registry["Metric Registry<br/>(evalscope.api.registry)"]
        RegisterMetric["@register_metric(name)"]
        
        CustomMetric -.->|registered as 'my_metric'| Registry
    end
    
    subgraph "Execution Space"
        DataAdapter["DataAdapter<br/>(Text2ImageAdapter)"]
        MatchScore["match_score()"]
        GetMetric["get_metric(name)"]
        
        Registry -.->|retrieve by name| GetMetric
        GetMetric --> MatchScore
        MatchScore -->|calculate| Score["Score Object"]
    end
```

**Diagram: Metric Registration and Execution Flow**

Sources: [evalscope/api/metric/metric.py:10-31](), [evalscope/api/metric/metric.py:53-68](), [evalscope/api/benchmark/adapters/text2image_adapter.py:160-161]()

### Key Classes and Interfaces

| Class | File Path | Description |
|-------|-----------|-------------|
| `Metric` | [evalscope/api/metric/metric.py:10-30]() | Base abstract class for all metrics. Requires implementation of `apply()`. |
| `SingletonMetric` | [evalscope/api/metric/metric.py:31-51]() | Thread-safe base class ensuring only one instance of a metric exists, useful for loading large model-based metrics. |
| `T2IMetric` | [evalscope/api/metric/metric.py:53-72]() | Specialized singleton for Text-to-Image metrics, handling device and cache directory resolution. |
| `Score` | [evalscope/api/metric/scorer.py:2-3]() | Dataclass representing the raw score and metadata for a single evaluation sample. |
| `AggScore` | [evalscope/api/metric/scorer.py:2-3]() | Dataclass representing aggregated results across multiple samples. |

Sources: [evalscope/api/metric/metric.py:10-72](), [evalscope/api/metric/scorer.py:1-3]()

---

## Creating a Custom Metric

### Implementation Pattern

A custom metric must inherit from the `Metric` base class and implement the `apply` method. For metrics that involve heavy model loading (like `CLIPScore` or `VQAScore`), inheriting from `SingletonMetric` or `T2IMetric` is recommended to manage resources efficiently.

**Example: Text-to-Image Metric Implementation**
[evalscope/api/metric/metric.py:67-71]()

```python
class MyT2IMetric(T2IMetric):
    def _init_once(self, *args, **kwargs):
        # Load model or heavy resources here
        self.device, self.cache_dir = self._resolve_defaults()
        
    def apply(self, images: List[str], texts: List[str], **kwargs) -> List[Union[float, dict]]:
        # Batch processing logic
        results = []
        for img, txt in zip(images, texts):
            score = self.compute_custom_logic(img, txt)
            results.append(score)
        return results
```

### Specialized Metric Types

EvalScope provides specialized base classes and utility functions for different evaluation paradigms:

1.  **NLP Metrics**: Standard string comparison and NLP scores such as `ExactMatch`, `BLEU`, and `Rouge`. [evalscope/metrics/__init__.py:10-12]()
2.  **Math Metrics**: Uses specialized parsers like `extract_answer` and `math_equal` to compare mathematical expressions. [evalscope/metrics/__init__.py:45-49]()
3.  **Vision/T2I Metrics**: Supports complex multi-modal scoring like `VQAScore`, `CLIPScore`, `ImageReward`, and `FGA_BLIP2Score`. [evalscope/api/benchmark/adapters/text2image_adapter.py:162-166](), [docs/en/user_guides/aigc/t2i.md:16-26]()

Sources: [evalscope/metrics/__init__.py:1-55](), [evalscope/api/metric/metric.py:53-72](), [docs/en/user_guides/aigc/t2i.md:14-27]()

---

## Metric Registration and Retrieval

Metrics are registered using the `@register_metric` decorator. This allows adapters to dynamically retrieve metrics by name during the evaluation loop.

### Natural Language to Code Entity Mapping

The following diagram bridges the gap between configuration (Natural Language Space) and the internal registry (Code Entity Space) using the T2I system as an example.

```mermaid
graph LR
    subgraph "Natural Language / Config Space"
        ConfigName["'VQAScore'"]
        ConfigName2["'CLIPScore'"]
        ConfigName3["'FGA_BLIP2Score'"]
    end

    subgraph "Code Entity Space (evalscope.api.registry)"
        Registry["Metric Registry"]
        GetMetric["get_metric()"]
    end
    
    subgraph "Implementation (evalscope.api.metric)"
        VQA_Class["VQAScore Class"]
        CLIP_Class["CLIPScore Class"]
        BLIP_Class["FGA_BLIP2Score Class"]
    end

    ConfigName -->|lookup| GetMetric
    ConfigName2 -->|lookup| GetMetric
    ConfigName3 -->|lookup| GetMetric
    
    GetMetric --> Registry
    Registry -->|instantiate| VQA_Class
    Registry -->|instantiate| CLIP_Class
    Registry -->|instantiate| BLIP_Class
```

**Diagram: Mapping Configuration Names to Metric Classes**

Sources: [evalscope/api/registry.py:11-15](), [evalscope/api/benchmark/adapters/text2image_adapter.py:159-161](), [evalscope/benchmarks/text2image/evalmuse_adapter.py:82-83]()

---

## Batch Scoring Optimization

EvalScope optimizes scoring by supporting batch execution in the `apply` method of the `Metric` class. This is critical for metrics that run on GPUs or remote APIs.

### T2I Batch Scoring
In the `Text2ImageAdapter`, while `match_score` is often called per sample during the sequential processing phase, the underlying metric implementations (especially those in `evalscope[aigc]`) are designed to leverage batching within their `apply` methods to process multiple images or prompts simultaneously when called from appropriate orchestrators.

[evalscope/api/benchmark/adapters/text2image_adapter.py:131-150]()

1.  **Adapter Hook**: `match_score` is marked with `@thread_safe` to handle parallel execution across different samples. [evalscope/api/benchmark/adapters/text2image_adapter.py:131]()
2.  **Metric Instantiation**: The metric is retrieved via `get_metric(metric_name)`. [evalscope/api/benchmark/adapters/text2image_adapter.py:160]()
3.  **Execution**: `metric_func(image_path, reference_image)` is called, which internally invokes the batch-capable `apply` method. [evalscope/api/benchmark/adapters/text2image_adapter.py:164]()

Sources: [evalscope/api/benchmark/adapters/text2image_adapter.py:131-166](), [evalscope/api/metric/metric.py:21-28]()

### Aggregation Strategies
Metrics can define how sample-level scores are aggregated into final reports.

[evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]()

*   **Default Aggregation**: Most metrics use simple `mean` or `micro_mean`. [evalscope/metrics/__init__.py:21-22]()
*   **Custom Aggregation**: The `EvalMuseAdapter` overrides `aggregate_scores` to provide fine-grained analysis (e.g., category-specific scores like `object`, `location`, `activity` extracted from the metric output). [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108]()

Sources: [evalscope/benchmarks/text2image/evalmuse_adapter.py:95-108](), [evalscope/metrics/__init__.py:25-31]()

---

## Advanced Scoring: Tool and Agent Metrics

For agentic and tool-use tasks, metrics go beyond simple string matching to evaluate structured execution logic and tool interaction fidelity.

### Implementation Details
[evalscope/benchmarks/tool_bench/utils.py:134-202]()

1.  **Action EM (Exact Match)**: Evaluates if the model called the correct tool name. [evalscope/benchmarks/tool_bench/utils.py:15-21]()
2.  **Action Input F1 Score**: Calculates the precision and recall of the parameters passed to the tool. [evalscope/benchmarks/tool_bench/utils.py:24-85]()
3.  **Hallucination Rate**: Detects if the model called tools that do not exist in the provided toolset metadata. [evalscope/benchmarks/tool_bench/utils.py:163-165]()
4.  **Rouge-L**: Used for evaluating the final answer generated after tool execution sequence completion. [evalscope/benchmarks/tool_bench/utils.py:6-12]()

Sources: [evalscope/benchmarks/tool_bench/utils.py:6-21](), [evalscope/benchmarks/tool_bench/utils.py:134-202]()

---

## Best Practices for Custom Metrics

1.  **Use Singletons**: For metrics requiring GPU memory (e.g., `CLIP`, `BLIP`), inherit from `SingletonMetric` to prevent redundant model loading and OOM errors during parallel evaluation. [evalscope/api/metric/metric.py:31-40]()
2.  **Thread Safety**: Ensure your `match_score` implementation in the `DataAdapter` is thread-safe if using multi-threaded evaluation. [evalscope/api/benchmark/adapters/text2image_adapter.py:131]()
3.  **Granular Metadata**: Store auxiliary information in the `Score.metadata` field for better debugging in reports. [evalscope/api/benchmark/adapters/text2image_adapter.py:179-180]()
4.  **Reference Resolution**: For full-reference metrics (like `ssim` or `psnr`), use the adapter's helper methods to resolve ground-truth image paths from the dataset records. [evalscope/api/benchmark/adapters/text2image_adapter.py:162-164]()

Sources: [evalscope/api/metric/metric.py:31-51](), [evalscope/api/benchmark/adapters/text2image_adapter.py:131-182]()

---

# Page: Evaluation Collections and Indices

# Evaluation Collections and Indices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/advanced_guides/collection/evaluate.md](docs/en/advanced_guides/collection/evaluate.md)
- [docs/en/advanced_guides/collection/index.md](docs/en/advanced_guides/collection/index.md)
- [docs/en/advanced_guides/collection/sample.md](docs/en/advanced_guides/collection/sample.md)
- [docs/en/advanced_guides/collection/schema.md](docs/en/advanced_guides/collection/schema.md)
- [docs/en/best_practice/deepseek_r1_distill.md](docs/en/best_practice/deepseek_r1_distill.md)
- [docs/en/best_practice/eval_qwq.md](docs/en/best_practice/eval_qwq.md)
- [docs/en/best_practice/qwen3.md](docs/en/best_practice/qwen3.md)
- [docs/zh/advanced_guides/collection/evaluate.md](docs/zh/advanced_guides/collection/evaluate.md)
- [docs/zh/advanced_guides/collection/index.md](docs/zh/advanced_guides/collection/index.md)
- [docs/zh/advanced_guides/collection/sample.md](docs/zh/advanced_guides/collection/sample.md)
- [docs/zh/advanced_guides/collection/schema.md](docs/zh/advanced_guides/collection/schema.md)
- [docs/zh/best_practice/deepseek_r1_distill.md](docs/zh/best_practice/deepseek_r1_distill.md)
- [docs/zh/best_practice/eval_qwq.md](docs/zh/best_practice/eval_qwq.md)
- [docs/zh/best_practice/qwen3.md](docs/zh/best_practice/qwen3.md)
- [evalscope/api/evaluator/state.py](evalscope/api/evaluator/state.py)
- [evalscope/benchmarks/data_collection/data_collection_adapter.py](evalscope/benchmarks/data_collection/data_collection_adapter.py)
- [evalscope/benchmarks/frames/frames_adapter.py](evalscope/benchmarks/frames/frames_adapter.py)
- [evalscope/benchmarks/general_arena/general_arena_adapter.py](evalscope/benchmarks/general_arena/general_arena_adapter.py)
- [evalscope/benchmarks/healthbench/__init__.py](evalscope/benchmarks/healthbench/__init__.py)
- [evalscope/benchmarks/healthbench/healthbench_adapter.py](evalscope/benchmarks/healthbench/healthbench_adapter.py)
- [evalscope/benchmarks/healthbench/utils.py](evalscope/benchmarks/healthbench/utils.py)
- [evalscope/benchmarks/longmemeval/longmemeval_adapter.py](evalscope/benchmarks/longmemeval/longmemeval_adapter.py)
- [evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py](evalscope/benchmarks/needle_haystack/needle_haystack_adapter.py)
- [evalscope/benchmarks/wide_search/wide_search_adapter.py](evalscope/benchmarks/wide_search/wide_search_adapter.py)
- [evalscope/collections/sampler.py](evalscope/collections/sampler.py)
- [evalscope/collections/schema.py](evalscope/collections/schema.py)
- [examples/example_deepseek_distill_collection.py](examples/example_deepseek_distill_collection.py)
- [examples/example_qwen3_collection.py](examples/example_qwen3_collection.py)
- [tests/benchmark/test_wide_search.py](tests/benchmark/test_wide_search.py)

</details>



The Evaluation Collection system in EvalScope provides a flexible framework for mixing multiple evaluation datasets into a unified evaluation suite. It allows users to build custom evaluation indices by combining various benchmarks, applying weights, and employing specific sampling strategies to create a representative dataset for comprehensive model assessment.

## Overview of the Collection System

The Collection system moves beyond evaluating single benchmarks in isolation. It enables the creation of a "Data Collection" which acts as a virtual dataset composed of samples from multiple sources. This is particularly useful for building proprietary capability indices, such as a "Reasoning Index" or "Coding Proficiency Index", as demonstrated in the Qwen3 evaluation best practices [docs/en/best_practice/qwen3.md:121-144]().

### Key Components

*   **`CollectionSchema`**: A recursive data structure used to define the hierarchy of the collection. It can contain other schemas or specific datasets [evalscope/collections/schema.py:1-50]().
*   **`DatasetInfo`**: Defines the metadata for a specific benchmark included in the schema, including its weight, task type, and subset arguments [evalscope/collections/schema.py:1-50]().
*   **`WeightedSampler`**: Logic for extracting samples from the defined benchmarks based on the schema's weights and structure [evalscope/collections/sampler.py:1-100]().
*   **`DataCollectionAdapter`**: A specialized adapter that handles the execution of mixed-dataset evaluations, routing samples to their original benchmark adapters for inference and scoring [evalscope/benchmarks/data_collection/data_collection_adapter.py:58-155]().

### Data Flow Architecture

The following diagram illustrates the flow from defining a schema to generating a mixed dataset and running the evaluation.

**Evaluation Collection Workflow**

```mermaid
graph TD
    subgraph "Natural Language Space (User Configuration)"
        A["CollectionSchema Definition"] -- "JSON/Dict" --> B["Weight Configuration"]
    end

    subgraph "Code Entity Space (Implementation)"
        B -- "Initialize" --> C["WeightedSampler"]
        C -- "Call .sample(n)" --> D["DatasetInfo Registry"]
        D -- "Fetch" --> E["Benchmark Adapters"]
        E -- "Generate" --> F["Mixed JSONL (DatasetEntry)"]
    end

    subgraph "Evaluation Execution"
        F -- "Input to" --> G["DataCollectionAdapter"]
        G -- "Route to" --> H["Original Benchmark Adapters"]
        H -- "Compute" --> I["Multi-level Reports"]
    end
```
Sources: [evalscope/collections/schema.py:1-50](), [evalscope/collections/sampler.py:1-100](), [evalscope/benchmarks/data_collection/data_collection_adapter.py:58-155](), [docs/en/best_practice/qwen3.md:121-150]()

---

## Defining the Collection Schema

The `CollectionSchema` is the core configuration object. It supports nested structures, allowing for complex categorization of datasets.

### Schema Structure
*   **`name`**: Identifier for the collection or category.
*   **`datasets`**: A list of either `DatasetInfo` objects (leaf nodes) or nested `CollectionSchema` objects [evalscope/collections/schema.py:1-50]().
*   **`weight`**: The relative importance of the dataset/collection within its parent node.

### Code Example: Building a Multi-Capability Index
This example demonstrates a schema used for evaluating Qwen3, covering English, Chinese, Code, and Math/Science categories [docs/en/best_practice/qwen3.md:124-143]().

```python
from evalscope.collections import CollectionSchema, DatasetInfo

schema = CollectionSchema(name='Qwen3', datasets=[
    CollectionSchema(name='English', datasets=[
        DatasetInfo(name='mmlu_pro', weight=1, task_type='exam', tags=['en']),
        DatasetInfo(name='ifeval', weight=1, task_type='instruction', tags=['en']),
    ]),
    CollectionSchema(name='Code', datasets=[
        DatasetInfo(name='live_code_bench', weight=1, task_type='code', tags=['en']),
    ]),
])
```
Sources: [evalscope/collections/schema.py:1-50](), [docs/en/best_practice/qwen3.md:124-143]()

---

## Sampling and Weighted Evaluation

Once a schema is defined, a `WeightedSampler` is used to generate a physical dataset (usually a `.jsonl` file) containing a specific number of samples distributed according to the weights [evalscope/collections/sampler.py:1-100]().

### Sample Generation Process
The sampler produces a list of `DatasetEntry` objects. Each entry contains the original prompt and metadata identifying the source benchmark [evalscope/benchmarks/data_collection/data_collection_adapter.py:93-102]().

```python
from evalscope.collections import WeightedSampler
from evalscope.utils.io_utils import dump_jsonl_data

# Sample 100,000 samples based on the schema weights
mixed_data = WeightedSampler(schema).sample(100000)
dump_jsonl_data(mixed_data, 'outputs/qwen3_test.jsonl')
```
Sources: [evalscope/collections/sampler.py:1-100](), [docs/en/best_practice/qwen3.md:146-150]()

---

## Running the Evaluation

To evaluate a model against the generated collection, the `data_collection` dataset identifier is used in the `TaskConfig`. The evaluation can point to a local JSONL file or a remote dataset ID [evalscope/benchmarks/data_collection/data_collection_adapter.py:22-57]().

### Execution Logic

The `DataCollectionAdapter` orchestrates the process:
1.  **Loading**: Reads the mixed JSONL file using `load_local_file_dataset` [evalscope/benchmarks/data_collection/data_collection_adapter.py:66-81]().
2.  **Initialization**: It parses the metadata for each sample and initializes the corresponding `DataAdapter` for the original benchmark using `get_benchmark` [evalscope/benchmarks/data_collection/data_collection_adapter.py:107-125]().
3.  **Routing**: As the evaluator iterates through samples, the `DataCollectionAdapter` routes each sample to its original adapter via `run_inference` and `calculate_metrics` [evalscope/benchmarks/data_collection/data_collection_adapter.py:131-143]().

**Adapter Routing Mechanism**

```mermaid
graph LR
    subgraph "Task Execution"
        A["DefaultEvaluator"] -- "Process Sample" --> B["DataCollectionAdapter"]
    end

    subgraph "Routing Logic"
        B -- "Check Sample Metadata" --> C{"dataset_name?"}
        C -- "mmlu_pro" --> D["MMLUProAdapter"]
        C -- "ceval" --> E["CevalAdapter"]
        C -- "ifeval" --> F["IFEvalAdapter"]
    end

    subgraph "Scoring"
        D -- "Score" --> G["SampleScore"]
        E -- "Score" --> G
        F -- "Score" --> G
    end
```
Sources: [evalscope/benchmarks/data_collection/data_collection_adapter.py:107-143](), [docs/en/best_practice/qwen3.md:157-185]()

---

## Multi-Level Reporting

The Collection system provides hierarchical reporting by aggregating scores across multiple dimensions [evalscope/benchmarks/data_collection/data_collection_adapter.py:145-171]():

1.  **`subset_level`**: Accuracy for specific subsets within a dataset.
2.  **`dataset_level`**: Aggregated scores for an entire benchmark (e.g., CEVAL).
3.  **`task_level`**: Aggregation by `task_type` (e.g., code, math, exam) [docs/en/best_practice/qwen3.md:192-201]().
4.  **`tag_level`**: Aggregation based on tags (e.g., language "en" or "zh").
5.  **`category_level`**: Aggregation based on the names defined in the `CollectionSchema` hierarchy.

### Aggregation Methods
The system calculates both micro and macro averages. For the `dataset_level` and `task_level`, it can compute a `macro_avg.` based on children subsets or a `weighted_avg.` if sample weights are provided [evalscope/benchmarks/data_collection/data_collection_adapter.py:158-161]().

### Integration with Thinking Models
When evaluating reasoning models (like Qwen3 or QwQ), the collection system supports filters such as `remove_until: '</think>'` to isolate the final answer from the chain-of-thought process during evaluation [docs/en/best_practice/qwen3.md:168](), [docs/en/best_practice/eval_qwq.md:120]().

Sources: [evalscope/benchmarks/data_collection/data_collection_adapter.py:145-180](), [docs/en/best_practice/qwen3.md:157-201](), [docs/en/best_practice/eval_qwq.md:107-133]()

---

# Page: Visualization and Reporting

# Visualization and Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/service.md](docs/en/user_guides/service.md)
- [docs/zh/user_guides/service.md](docs/zh/user_guides/service.md)
- [evalscope/report/generator.py](evalscope/report/generator.py)
- [evalscope/report/renderer.py](evalscope/report/renderer.py)
- [evalscope/report/template/partials/footer.html](evalscope/report/template/partials/footer.html)
- [evalscope/report/template/partials/header_eval.html](evalscope/report/template/partials/header_eval.html)
- [evalscope/report/template/partials/header_perf.html](evalscope/report/template/partials/header_perf.html)
- [evalscope/service/app.py](evalscope/service/app.py)
- [evalscope/service/blueprints/eval.py](evalscope/service/blueprints/eval.py)
- [evalscope/service/blueprints/perf.py](evalscope/service/blueprints/perf.py)
- [evalscope/service/utils/log.py](evalscope/service/utils/log.py)
- [evalscope/service/utils/process.py](evalscope/service/utils/process.py)
- [tests/cli/test_collection.py](tests/cli/test_collection.py)

</details>



This document covers EvalScope's visualization and reporting capabilities, including structured report generation, interactive web dashboards (the `evalscope service`), and specialized visualization outputs. The system transforms raw evaluation results into human-readable reports and provides both programmatic and interactive ways to analyze model performance.

For details on the web-based interface, see [Web Dashboard and Service API](#13.1). For details on the report data model and aggregation logic, see [Report Generation](#13.2).

## System Overview

The visualization system acts as the final stage of the evaluation pipeline, processing outputs from the core evaluation engine into structured formats. The `evalscope service` orchestrates these components via a Flask backend.

### Natural Language to Code Entity Mapping

The following diagram bridges high-level reporting concepts to the specific code entities responsible for their execution, showing how requests flow from the API to the underlying report generation logic.

```mermaid
graph TD
    subgraph "Request Handling Space"
        API["REST API Endpoints"]
        BP_EVAL["bp_eval (Blueprint)"]
        BP_PERF["bp_perf (Blueprint)"]
        BP_REPORTS["bp_reports (Blueprint)"]
    end

    subgraph "Logic & Execution Space"
        SubProc["run_in_subprocess"]
        EvalWrap["run_eval_wrapper"]
        PerfWrap["run_perf_wrapper"]
        RepGen["ReportGenerator"]
    end

    subgraph "Data & Output Space"
        ReportModel["Report (BaseModel)"]
        HTMLRen["gen_html_report_file"]
        LogUtil["get_log_content"]
    end

    API --> BP_EVAL
    API --> BP_PERF
    API --> BP_REPORTS
    BP_EVAL -->|invokes| SubProc
    BP_PERF -->|invokes| SubProc
    SubProc -->|calls| EvalWrap
    SubProc -->|calls| PerfWrap
    EvalWrap -->|produces| ReportModel
    RepGen -->|builds| ReportModel
    ReportModel -->|rendered by| HTMLRen
    LogUtil -->|reads| API
    
    Sources: [evalscope/service/blueprints/eval.py:145-169](), [evalscope/service/blueprints/perf.py:58-109](), [evalscope/service/utils/process.py:98-167](), [evalscope/service/app.py:47-49]()
```

## Report Generation System

EvalScope uses a centralized report generation system that converts evaluation results into structured formats. The `ReportGenerator` class serves as the main entry point for creating reports from evaluation scores. It supports generating reports for standard datasets and complex `DataCollection` indices.

The report generation follows a hierarchical structure where evaluation results are organized by metrics, categories, and subsets. Each `DataAdapter` can customize its report generation through the `generate_report()` method, which maps raw scores to the `Metric` and `Category` models.

Sources: [evalscope/report/generator.py:13-131](), [evalscope/report/report.py:66-172](), [evalscope/report/generator.py:16-31]()

## Core Report Data Models

Reports in EvalScope follow a structured data model defined in `evalscope/report/report.py` that organizes evaluation results hierarchically using Pydantic `BaseModel`.

| Level | Class | Role |
| :--- | :--- | :--- |
| **Report** | `Report` | Root object containing model name, dataset metadata, and metrics. [evalscope/report/report.py:139-150]() |
| **Metric** | `Metric` | Groups categories by a specific metric name (e.g., "AverageAccuracy"). [evalscope/report/report.py:109-114]() |
| **Category** | `Category` | Groups subsets by capability or domain. [evalscope/report/report.py:81-86]() |
| **Subset** | `Subset` | The leaf node containing the raw score and sample count. [evalscope/report/report.py:66-70]() |

### Score Aggregation Logic
- **Micro-average**: `Category` and `Metric` compute scores weighted by sample count using `micro_mean`. [evalscope/report/report.py:104](), [evalscope/report/report.py:122]()
- **Macro-average**: Unweighted average across groups using `macro_mean`. [evalscope/report/report.py:105](), [evalscope/report/report.py:123]()

Sources: [evalscope/report/report.py:66-124](), [evalscope/report/generator.py:112-121]()

## Web Dashboard and Service API

EvalScope provides a modern web-based visualization tool launched via `evalscope service`. The backend is a Flask application defined in `evalscope/service/app.py` that serves a React SPA from the `web/dist` directory.

### REST Service API
The service provides several RESTful endpoints for task management and data retrieval:
- `POST /api/v1/eval/invoke`: Starts an evaluation task in a spawned subprocess. [evalscope/service/blueprints/eval.py:171-185]()
- `POST /api/v1/perf/invoke`: Starts a performance benchmark. [evalscope/service/blueprints/perf.py:58-109]()
- `GET /api/v1/eval/progress`: Polls real-time task progress from `progress.json`. [evalscope/service/blueprints/eval.py:228-249]()
- `GET /api/v1/eval/log`: Streams log content with pagination using `get_log_content`. [evalscope/service/blueprints/eval.py:209-226]()
- `GET /api/v1/reports/list`: Provides filterable, paginated report listings. [evalscope/service/app.py:102]()

Sources: [evalscope/service/app.py:16-110](), [evalscope/service/utils/log.py:36-90](), [docs/en/user_guides/service.md:64-190]()

## Static HTML Reports

For offline viewing, EvalScope generates self-contained interactive HTML reports using Jinja2 templates and Plotly for visualization.

```mermaid
graph LR
    subgraph "Template Components"
        H_EVAL["header_eval.html"]
        H_PERF["header_perf.html"]
        FOOT["footer.html"]
    end

    subgraph "Rendering Logic"
        REN["renderer.py"]
        PLOT["visualization.py"]
    end

    REN -->|includes| H_EVAL
    REN -->|includes| H_PERF
    REN -->|includes| FOOT
    PLOT -->|generates| PLOTLY["Plotly Charts"]
    PLOTLY -->|inlined into| REN
    REN -->|output| HTML["report.html"]

    Sources: [evalscope/report/renderer.py:170-195](), [evalscope/report/template/partials/header_eval.html:1-33](), [evalscope/report/template/partials/footer.html:1-8]()
```

The `gen_html_report_file` function in `evalscope/report/renderer.py` handles the creation of these files, including inlined CSS and interactive charts (bar charts, sunburst charts) rendered via the Plotly CDN.

Sources: [evalscope/report/renderer.py:113-162](), [evalscope/report/renderer.py:170-195](), [evalscope/report/template/partials/header_eval.html:1-33]()

## Performance and Stress Test Reporting

Performance results are analyzed differently than capability benchmarks. The system uses specialized analyzers to process metrics and generate tabular summaries.

- **LLMResultAnalyzer**: For text generation models, tracking TTFT (Time to First Token), TPOT (Time Per Output Token), RPS, and TPS. [evalscope/service/blueprints/perf.py:8](), [evalscope/service/blueprints/perf.py:45-48]()
- **EmbeddingResultAnalyzer**: For embedding/rerank models, tracking Latency, P99, and Input TPS. [evalscope/service/blueprints/perf.py:8](), [evalscope/service/blueprints/perf.py:42-43]()

The `_build_perf_table` function formats these metrics into Markdown tables for the dashboard using Chinese headers for localized reporting.

Sources: [evalscope/service/blueprints/perf.py:31-52](), [evalscope/service/blueprints/perf.py:130-151]()

---

### Child Pages
- [Web Dashboard and Service API](#13.1) — Detailed guide on the Flask-based service, React dashboard, and REST endpoints.
- [Report Generation](#13.2) — Technical deep-dive into the Report data model, Metric/Category/Subset hierarchy, and aggregation algorithms.

---

# Page: Web Dashboard and Service API

# Web Dashboard and Service API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/visualization.md](docs/en/get_started/visualization.md)
- [docs/en/user_guides/service.md](docs/en/user_guides/service.md)
- [docs/zh/get_started/visualization.md](docs/zh/get_started/visualization.md)
- [docs/zh/user_guides/service.md](docs/zh/user_guides/service.md)
- [evalscope/cli/start_app.py](evalscope/cli/start_app.py)
- [evalscope/cli/start_eval.py](evalscope/cli/start_eval.py)
- [evalscope/cli/start_perf.py](evalscope/cli/start_perf.py)
- [evalscope/perf/__init__.py](evalscope/perf/__init__.py)
- [evalscope/report/__init__.py](evalscope/report/__init__.py)
- [evalscope/report/generator.py](evalscope/report/generator.py)
- [evalscope/service/app.py](evalscope/service/app.py)
- [evalscope/service/blueprints/eval.py](evalscope/service/blueprints/eval.py)
- [evalscope/service/blueprints/perf.py](evalscope/service/blueprints/perf.py)
- [evalscope/service/utils/log.py](evalscope/service/utils/log.py)
- [evalscope/service/utils/process.py](evalscope/service/utils/process.py)
- [evalscope/utils/chat_service.py](evalscope/utils/chat_service.py)
- [evalscope/utils/model_utils.py](evalscope/utils/model_utils.py)
- [tests/cli/test_collection.py](tests/cli/test_collection.py)

</details>



The EvalScope service provides a React-based web dashboard and a Flask-powered REST API for managing model evaluation and performance testing tasks. It enables users to trigger evaluations, track progress in real-time, stream logs, and visualize results through interactive reports.

## System Architecture

The service is built on a client-server architecture where the Flask backend manages long-running evaluation processes as subprocesses to ensure isolation and prevent blocking the main event loop.

### Service Entity Relationship
The following diagram illustrates the relationship between the service components and the underlying execution logic.

**Title: EvalScope Service Component Mapping**
```mermaid
graph TD
    subgraph "Web Dashboard (React SPA)"
        "WebDist"["web/dist/index.html"]
    end

    subgraph "Flask Service (evalscope.service.app)"
        "App"["create_app()"]
        "BPEval"["bp_eval (Blueprint)"]
        "BPPerf"["bp_perf (Blueprint)"]
        "BPReports"["bp_reports (Blueprint)"]
    end

    subgraph "Execution Layer"
        "Subproc"["run_in_subprocess()"]
        "EvalWrapper"["run_eval_wrapper()"]
        "PerfWrapper"["run_perf_wrapper()"]
    end

    subgraph "Data & Configuration"
        "TaskCfg"["TaskConfig"]
        "PerfArgs"["PerfArguments"]
        "OutDir"["OUTPUT_DIR"]
    end

    "WebDist" -- "REST API" --> "App"
    "App" --> "BPEval"
    "App" --> "BPPerf"
    "App" --> "BPReports"
    "BPEval" -- "spawns" --> "Subproc"
    "BPPerf" -- "spawns" --> "Subproc"
    "Subproc" --> "EvalWrapper"
    "Subproc" --> "PerfWrapper"
    "EvalWrapper" --> "TaskCfg"
    "PerfWrapper" --> "PerfArgs"
    "EvalWrapper" -- "writes to" --> "OutDir"
    "PerfWrapper" -- "writes to" --> "OutDir"
```
Sources: [evalscope/service/app.py:16-49](), [evalscope/service/blueprints/eval.py:145-169](), [evalscope/service/blueprints/perf.py:58-109](), [evalscope/service/app.py:120-132]()

## REST API Endpoints

The API is versioned under `/api/v1/` and divided into functional blueprints.

### Evaluation API (`/api/v1/eval`)
Handled by `bp_eval` in `evalscope/service/blueprints/eval.py`.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/invoke` | POST | Starts a model evaluation task. Requires `model`, `datasets`, and `api_url`. |
| `/stop` | POST | Stops a running task using the `task_id`. |
| `/progress` | GET | Returns hierarchical progress from `progress.json`. |
| `/log` | GET | Streams evaluation logs with pagination support. |
| `/benchmarks` | GET | List supported benchmarks with descriptions. |
| `/resume/invoke` | POST | Resume a previous evaluation (blocking). |

Sources: [evalscope/service/blueprints/eval.py:29-30](), [evalscope/service/blueprints/eval.py:171-185](), [evalscope/service/blueprints/eval.py:188-204](), [evalscope/service/app.py:84-89]()

### Performance API (`/api/v1/perf`)
Handled by `bp_perf` in `evalscope/service/blueprints/perf.py`.

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/invoke` | POST | Starts a performance benchmark (TTFT, TPOT, RPS). |
| `/stop` | POST | Terminates a running performance test. |
| `/progress` | GET | Fetches real-time performance metrics from `progress.json`. |
| `/report` | GET | Serves the interactive performance HTML report. |
| `/log` | GET | Get performance benchmark log content with pagination. |

Sources: [evalscope/service/blueprints/perf.py:55-59](), [evalscope/service/blueprints/perf.py:112-128](), [evalscope/service/blueprints/perf.py:130-151](), [evalscope/service/blueprints/perf.py:153-178](), [evalscope/service/blueprints/perf.py:180-201]()

## Task Management and Progress Tracking

Tasks are identified by a unique `task_id` passed in the `EvalScope-Task-Id` header. The service validates these IDs to prevent path traversal attacks via `validate_task_id`.

### Real-time Log Streaming
The function `get_log_content` provides paginated access to log files, allowing the frontend to poll for updates without loading the entire file into memory.

- **Pagination**: Uses `start_line` and `page` parameters. [evalscope/service/utils/log.py:36-43]()
- **Efficiency**: Employs a `deque(maxlen=page)` for efficient tail-reading when `start_line` is not specified. [evalscope/service/utils/log.py:68-74]()

### Process Isolation
To handle the heavy resource requirements of LLM evaluation and avoid fork-based deadlocks, the service forces the `multiprocessing` start method to `spawn`.

**Title: Task Execution Data Flow**
```mermaid
sequenceDiagram
    participant FE as Frontend (React)
    participant API as Flask API (bp_eval)
    participant Proc as Subprocess (run_in_subprocess)
    participant Disk as Filesystem (OUTPUT_DIR)

    FE->>API: POST /invoke (TaskConfig JSON)
    API->>API: _parse_request() & validate_task_id()
    API->>Proc: run_in_subprocess(run_eval_wrapper, config)
    Proc->>Disk: Write eval_log.log
    Proc->>Disk: Write progress.json
    loop Polling
        FE->>API: GET /progress?task_id=XYZ
        API->>Disk: Read progress.json
        API-->>FE: Progress %
        FE->>API: GET /log?task_id=XYZ&start_line=N
        API->>Disk: get_log_content()
        API-->>FE: Log text lines
    end
    Proc-->>API: Task Result
    API-->>FE: HTTP 200 (Result + Table)
```
Sources: [evalscope/service/utils/log.py:9-19](), [evalscope/service/utils/log.py:36-52](), [evalscope/service/app.py:129-132](), [evalscope/service/blueprints/eval.py:145-169]()

## Visualization and Report Serving

EvalScope generates structured reports that are served via the dashboard for analysis and comparison.

### Report Data Model
The reporting system uses a hierarchical structure to represent evaluation results:
- `Report`: Top-level container for a dataset's results. [evalscope/report/report.py:139-147]()
- `Metric`: Groups results by scoring method (e.g., Accuracy). [evalscope/report/report.py:109-114]()
- `Category`: Groups subsets by capability (e.g., Reasoning). [evalscope/report/report.py:81-86]()
- `Subset`: The finest granularity of evaluation (e.g., a specific task in MMLU). [evalscope/report/report.py:66-70]()

### Key Functions
- `ReportGenerator.generate_report`: Orchestrates the creation of a `Report` object from raw scores and a `DataAdapter`. [evalscope/report/generator.py:34-39]()
- `_build_result_table`: Converts JSON reports into a Markdown pipe-table with localized (Chinese) headers for the API response. [evalscope/service/blueprints/eval.py:41-68]()
- `_build_perf_table`: Analyzes performance metrics using `LLMResultAnalyzer` or `EmbeddingResultAnalyzer` to generate summary tables. [evalscope/service/blueprints/perf.py:31-49]()

Sources: [evalscope/report/generator.py:111-131](), [evalscope/service/blueprints/eval.py:41-71](), [evalscope/service/blueprints/perf.py:31-52]()

## Implementation Details

### JSON Serialization
The Flask app is configured with `app.json.ensure_ascii = False` to ensure that non-ASCII characters (such as Chinese benchmark names) are serialized correctly in API responses. [evalscope/service/app.py:35-37]()

### Static File Serving
The service serves a pre-built React SPA from the `web/dist` directory. All non-API routes are redirected to `index.html` to support client-side routing. [evalscope/service/app.py:16-17](), [evalscope/service/app.py:65-74]()

### Subprocess Management
Worker processes are managed via `run_in_subprocess` to ensure the main Flask thread remains responsive during heavy evaluation tasks. The service tracks these processes to allow for remote termination via the `/stop` endpoints. [evalscope/service/blueprints/eval.py:149-149](), [evalscope/service/blueprints/perf.py:98-98]()

Sources: [evalscope/service/app.py:129-132](), [evalscope/service/blueprints/eval.py:188-204](), [evalscope/service/blueprints/perf.py:112-128]()

---

# Page: Report Generation

# Report Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/benchmarks/refcoco/refcoco_adapter.py](evalscope/benchmarks/refcoco/refcoco_adapter.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/perf/utils/report/generate_report.py](evalscope/perf/utils/report/generate_report.py)
- [evalscope/perf/utils/report/perf_charts.py](evalscope/perf/utils/report/perf_charts.py)
- [evalscope/perf/utils/report/perf_data.py](evalscope/perf/utils/report/perf_data.py)
- [evalscope/perf/utils/report/summary.py](evalscope/perf/utils/report/summary.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/report/renderer.py](evalscope/report/renderer.py)
- [evalscope/report/template/css/base.css](evalscope/report/template/css/base.css)
- [evalscope/report/template/js/i18n_eval.js](evalscope/report/template/js/i18n_eval.js)
- [evalscope/report/template/js/i18n_perf.js](evalscope/report/template/js/i18n_perf.js)
- [evalscope/report/template/partials/brand_logo.html](evalscope/report/template/partials/brand_logo.html)
- [evalscope/report/template/partials/footer.html](evalscope/report/template/partials/footer.html)
- [evalscope/report/template/partials/header_eval.html](evalscope/report/template/partials/header_eval.html)
- [evalscope/report/template/partials/header_perf.html](evalscope/report/template/partials/header_perf.html)
- [evalscope/report/template/perf_report.html.j2](evalscope/report/template/perf_report.html.j2)
- [evalscope/report/template/report.html.j2](evalscope/report/template/report.html.j2)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/service/perf_archive.py](evalscope/service/perf_archive.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [evalscope/web/src/App.tsx](evalscope/web/src/App.tsx)
- [evalscope/web/src/api/perf.ts](evalscope/web/src/api/perf.ts)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



This document covers EvalScope's visualization and reporting capabilities, including structured report data models, interactive HTML templates, and performance data aggregation. The system transforms raw evaluation results into human-readable reports and provides both programmatic and interactive ways to analyze model performance.

## Report Data Model

EvalScope uses a centralized report generation system that converts evaluation results into structured formats. The core data models are defined in `evalscope/report/report.py` using Pydantic for validation and serialization.

### Hierarchy

The report follows a strict four-level hierarchy: `Report` → `Metric` → `Category` → `Subset`.

```mermaid
graph TD
    subgraph "Code Entity Space: Report Data Model"
        Report["[Report]<br/>evalscope/report/report.py<br/>name: str<br/>dataset_name: str<br/>model_name: str<br/>score: float"]
        Metric["[Metric]<br/>evalscope/report/report.py<br/>name: str<br/>score: float<br/>macro_score: float"]
        Category["[Category]<br/>evalscope/report/report.py<br/>name: tuple[str]<br/>score: float<br/>macro_score: float"]
        Subset["[Subset]<br/>evalscope/report/report.py<br/>name: str<br/>score: float<br/>num: int"]
    end

    Report -- "contains 1..N" --> Metric
    Metric -- "contains 1..N" --> Category
    Category -- "contains 1..N" --> Subset
```

### Aggregation Logic
The system implements automatic aggregation at each level of the hierarchy:
*   **Subset**: The base unit containing a name, a normalized score, and the sample count (`num`) [evalscope/report/report.py:66-73]().
*   **Category**: Aggregates its child `subsets`. It computes a `score` (micro-mean, weighted by sample count) and a `macro_score` (unweighted average of subset scores) [evalscope/report/report.py:100-106]().
*   **Metric**: Aggregates its child `categories`. It computes overall `score` and `macro_score` based on the category results [evalscope/report/report.py:116-124]().
*   **Report**: The top-level container. By default, the overall `score` of the report is taken from the first `Metric` in the list [evalscope/report/report.py:153-157](). It also computes a total `num` field derived from the first metric's subsets to avoid double-counting [evalscope/report/report.py:159-171]().

The system also supports complex average calculations from subsets, such as `weighted_average_from_subsets` (micro-mean) and `unweighted_average_from_subsets` (macro-mean) [evalscope/report/combinator.py:115-163]().

Sources: [evalscope/report/report.py:66-172](), [evalscope/report/combinator.py:115-163]()

## Report Generation Process

The `ReportGenerator` class transforms raw scores from `DataAdapter` objects into the structured `Report` model.

```mermaid
graph LR
    subgraph "Natural Language Space: Input"
        Scores["Raw Aggregate Scores"]
        Meta["Benchmark Metadata"]
    end

    subgraph "Code Entity Space: Logic"
        direction TB
        RG["[ReportGenerator]<br/>evalscope/report/generator.py"]
        FS["flatten_subset()"]
        GBM["Group by metric_name"]
        GBC["Group by categories"]
    end

    subgraph "Code Entity Space: Output"
        FinalReport["[Report] Pydantic Model"]
    end

    Scores --> RG
    Meta --> RG
    RG --> FS
    FS --> GBM
    GBM --> GBC
    GBC --> FinalReport
```

1.  **Flattening**: The `flatten_subset()` internal function converts the score dictionary into a pandas DataFrame containing `name`, `score`, `num`, `metric_name`, and `categories` [evalscope/report/generator.py:66-98]().
2.  **Grouping**: The generator groups data by `metric_name` and then by `categories` [evalscope/report/generator.py:112-114]().
3.  **Construction**: It instantiates `Subset`, `Category`, and `Metric` objects, eventually building the final `Report` [evalscope/report/generator.py:116-131]().

Sources: [evalscope/report/generator.py:13-131]()

## HTML and JSON Formats

EvalScope produces reports in multiple formats for different consumption needs.

### JSON Format
The `Report` class provides `to_json()` and `from_json()` methods. The JSON output includes all levels of the hierarchy, including computed fields [evalscope/report/report.py:177-196](). The function `_is_report_json` is used to validate if a dictionary contains the required report fields [evalscope/report/combinator.py:21-31]().

### HTML Templates
EvalScope uses Jinja2 templates located in `evalscope/report/template/` to generate self-contained interactive reports.
*   **Evaluation Report**: `report.html.j2` displays score summaries, Plotly-based distribution charts (sunburst and bar), and detailed results by dataset with collapsible sections [evalscope/report/template/report.html.j2:1-95]().
*   **Performance Report**: `perf_report.html.j2` provides latency analysis, throughput charts, and best-configuration recommendations for benchmarking tasks [evalscope/report/template/perf_report.html.j2:1-123]().

### Rendering Pipeline
The `renderer.py` module handles the transformation of JSON reports into HTML.
*   **`gen_html_report_file`**: The public API for generating self-contained reports [evalscope/report/renderer.py:170-173]().
*   **Visualizations**: It integrates Plotly charts including sunburst charts via `plot_single_report_sunburst` for score distribution and bar charts for subset scores [evalscope/report/renderer.py:113-162]().
*   **Metadata Enrichment**: It loads benchmark descriptions (README) from metadata files in both English and Chinese using `load_benchmark_data` [evalscope/report/renderer.py:51-67]().

Sources: [evalscope/report/report.py:180-185](), [evalscope/report/renderer.py:170-192](), [evalscope/report/template/report.html.j2:44-95](), [evalscope/report/combinator.py:21-31]()

## Performance Reporting

Performance reports (from `evalscope perf`) use specialized generation logic in `evalscope/perf/utils/report/generate_report.py`.

*   **Data Loading**: The `RunLoader` class discovers and loads all benchmark runs (from `parallel_*` or `rate_*` directories) from an output directory [evalscope/perf/utils/report/perf_data.py:42-74](). It reads `benchmark_summary.json`, `benchmark_percentile.json`, and the per-request SQLite database `benchmark_data.db` [evalscope/perf/utils/report/perf_data.py:90-126]().
*   **Metrics Collection**: During evaluation, the `PerfCollector` class provides thread-safe collection of `PerformanceMetrics` (latency, TTFT, TPOT, tokens) and computes aggregate `PerfSummary` statistics [evalscope/evaluator/perf_collector.py:58-156]().
*   **Summary Generation**: `gen_perf_html_report` creates a report including:
    *   **Basic Information**: Summarizes model ID, API type, and dataset [evalscope/perf/utils/report/generate_report.py:141-146]().
    *   **Latency/Throughput Tabs**: Generates interactive Plotly charts for TTFT, TPOT, RPS, and Token Throughput [evalscope/perf/utils/report/generate_report.py:113-131]().
    *   **Best Config**: Identifies the configuration with the highest throughput [evalscope/perf/utils/report/generate_report.py:149]().

Sources: [evalscope/perf/utils/report/generate_report.py:70-162](), [evalscope/perf/utils/report/perf_data.py:42-126](), [evalscope/evaluator/perf_collector.py:58-156]()

## Progress Tracking

EvalScope includes a file-backed progress tracker to monitor long-running evaluation or performance tasks.

*   **Progress Schema**: The system writes a `progress.json` file to the work directory containing `status`, `pipeline`, `total_count`, `processed_count`, and `percent` [evalscope/utils/tqdm_utils/progress_tracker.py:22-31]().
*   **Lifecycle**: The `ProgressTracker` class acts as a context manager. It updates the status to `completed` or `error` upon exit [evalscope/utils/tqdm_utils/progress_tracker.py:69-79]().
*   **Integration**: The `run_single_task` function in `evalscope/run.py` initializes the tracker using `make_tracker` before starting the evaluation loop [evalscope/run.py:163-170]().

Sources: [evalscope/utils/tqdm_utils/progress_tracker.py:14-157](), [evalscope/run.py:163-170]()

---

# Page: Installation and Dependencies

# Installation and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/installation.md](docs/en/get_started/installation.md)
- [docs/zh/get_started/installation.md](docs/zh/get_started/installation.md)
- [evalscope/backend/opencompass/tasks/eval_api.py](evalscope/backend/opencompass/tasks/eval_api.py)
- [evalscope/backend/opencompass/tasks/eval_datasets.py](evalscope/backend/opencompass/tasks/eval_datasets.py)
- [evalscope/backend/vlm_eval_kit/backend_manager.py](evalscope/backend/vlm_eval_kit/backend_manager.py)
- [evalscope/benchmarks/multi_if/multi_if_adapter.py](evalscope/benchmarks/multi_if/multi_if_adapter.py)
- [evalscope/models/litellm_compatible.py](evalscope/models/litellm_compatible.py)
- [evalscope/models/model_apis.py](evalscope/models/model_apis.py)
- [evalscope/utils/import_utils.py](evalscope/utils/import_utils.py)
- [evalscope/version.py](evalscope/version.py)
- [examples/example_eval_swift_openai_api.py](examples/example_eval_swift_openai_api.py)
- [examples/example_eval_vlm_local.py](examples/example_eval_vlm_local.py)
- [examples/example_eval_vlm_swift.py](examples/example_eval_vlm_swift.py)
- [examples/tasks/eval_vlm_local.yaml](examples/tasks/eval_vlm_local.yaml)
- [examples/tasks/eval_vlm_swift.yaml](examples/tasks/eval_vlm_swift.yaml)
- [requirements/dev.txt](requirements/dev.txt)
- [requirements/framework.txt](requirements/framework.txt)
- [requirements/opencompass.txt](requirements/opencompass.txt)
- [requirements/vlmeval.txt](requirements/vlmeval.txt)
- [setup.py](setup.py)
- [tests/swift/test_run_swift_eval.py](tests/swift/test_run_swift_eval.py)
- [tests/swift/test_run_swift_vlm_eval.py](tests/swift/test_run_swift_vlm_eval.py)
- [tests/swift/test_run_swift_vlm_jugde_eval.py](tests/swift/test_run_swift_vlm_jugde_eval.py)
- [tests/test_run_all.py](tests/test_run_all.py)
- [tests/vlm/test_vlmeval.py](tests/vlm/test_vlmeval.py)

</details>



This page provides comprehensive documentation for installing EvalScope and managing its dependencies. It covers system requirements, installation methods, and the framework's modular dependency architecture that enables selective feature installation for different evaluation backends and specialized benchmarks.

## System Requirements

EvalScope requires **Python 3.10 or higher**. The framework is tested on Python 3.10, 3.11, and 3.12 for optimal compatibility across modern environments.

**Operating System Support:**
- **Linux**: Primary development and testing platform.
- **macOS**: Supported for core features and API-based evaluation.
- **Windows**: Supported; WSL (Windows Subsystem for Linux) is recommended for full feature support, particularly for sandboxed code execution.

**Python Version Compatibility:**
- `python >= 3.10` is recommended and used in standard environment setup instructions [docs/zh/get_started/installation.md:9-10]().

Sources: [docs/zh/get_started/installation.md:9-10]()

## Installation Methods

### Method 1: PyPI Installation (Recommended)

The simplest way to install EvalScope is via PyPI. This installs the core framework with minimal dependencies required for standard evaluation tasks.

```bash
# Create and activate conda environment
conda create -n evalscope python=3.10
conda activate evalscope

# Install EvalScope core
pip install evalscope
```

This installs the base dependencies defined in `requirements/framework.txt`.

Sources: [docs/zh/get_started/installation.md:3-17](), [requirements/framework.txt:1-34]()

### Method 2: Source Installation (For Development)

For developers who want to modify the framework or contribute to the project, installing from source allows for real-time code changes.

```bash
# Clone the repository
git clone https://github.com/modelscope/evalscope.git
cd evalscope

# Install in editable mode
pip install -e .
```

Sources: [docs/zh/get_started/installation.md:38-51](), [setup.py:1-5]()

## Dependency Architecture

EvalScope utilizes a modular dependency system. The core package remains lightweight, while specialized features (like multimodal evaluation, performance testing, or specific backends) are provided as "extras".

### Dependency Hierarchy and Integration

The following diagram illustrates how the installation configurations map high-level features to specific dependency sets.

```mermaid
graph TD
    subgraph "Core_Installation"
        [Base_evalscope] --> [Framework_requirements_framework_txt]
    end
    
    subgraph "Backend_Extras"
        [OC_evalscope_opencompass] --> [OpenCompass_ms_opencompass]
        [VLM_evalscope_vlmeval] --> [VLMEvalKit_ms_vlmeval]
        [RAG_evalscope_rag]
    end
    
    subgraph "Feature_Extras"
        [Perf_evalscope_perf]
        [Service_evalscope_service]
        [AIGC_evalscope_aigc]
    end

    subgraph "Development"
        [Dev_requirements_dev_txt] -.-> [Base_evalscope]
    end
    
    [Framework_requirements_framework_txt] --> [OC_evalscope_opencompass]
    [Framework_requirements_framework_txt] --> [VLM_evalscope_vlmeval]
    [Framework_requirements_framework_txt] --> [RAG_evalscope_rag]
    [Framework_requirements_framework_txt] --> [Perf_evalscope_perf]
    [Framework_requirements_framework_txt] --> [Service_evalscope_service]
    [Framework_requirements_framework_txt] --> [AIGC_evalscope_aigc]
```

Sources: [docs/zh/get_started/installation.md:28-36](), [requirements/framework.txt:1-34](), [requirements/dev.txt:1-4](), [requirements/opencompass.txt:1](), [requirements/vlmeval.txt:1]()

### Core Framework Dependencies

The `requirements/framework.txt` file defines the baseline requirements for EvalScope. These are automatically installed during a standard `pip install evalscope`.

| Category | Key Dependencies | Purpose |
|----------|-----------------|---------|
| **Model/Data** | `modelscope[datasets]>=1.34`, `transformers>=4.33` | Core model loading and dataset management [requirements/framework.txt:13,32]() |
| **Inference** | `openai`, `litellm>=1.55,<2.0` | API-based model invocation and routing [requirements/framework.txt:11,16]() |
| **Metrics** | `nltk`, `rouge-score`, `sacrebleu`, `editdistance` | Standard NLP evaluation metrics [requirements/framework.txt:5,15,27,28]() |
| **Processing** | `pandas`, `pillow`, `jinja2`, `pydantic` | Data manipulation, image handling, and templating [requirements/framework.txt:7,18,19,21]() |
| **Math** | `sympy`, `latex2sympy2_extended` | Mathematical expression parsing [requirements/framework.txt:10,29]() |

Sources: [requirements/framework.txt:1-34]()

## Feature-Specific Extras

EvalScope defines several optional dependency groups. These can be installed using the `pip install 'evalscope[extra]'` syntax.

### Backend Integrations

| Extra | Command | Description |
|-------|---------|-------------|
| **OpenCompass** | `pip install 'evalscope[opencompass]'` | Enables the OpenCompass backend for text evaluation. Installs `ms-opencompass` [requirements/opencompass.txt:1](). |
| **VLMEvalKit** | `pip install 'evalscope[vlmeval]'` | Required for multimodal VLM evaluation. Installs `ms-vlmeval` [requirements/vlmeval.txt:1](). |
| **RAGEval** | `pip install 'evalscope[rag]'` | For embedding and reranker model evaluation [docs/zh/get_started/installation.md:35](). |

### Specialized Capabilities

| Extra | Command | Description |
|-------|---------|-------------|
| **Performance** | `pip install 'evalscope[perf]'` | Enables the `evalscope perf` CLI for stress testing [docs/zh/get_started/installation.md:30](). |
| **AIGC** | `pip install 'evalscope[aigc]'` | Required for text-to-image and image editing tasks. Checks for `torch`, `torchvision`, `diffusers` [evalscope/models/model_apis.py:75-78](). |
| **Service** | `pip install 'evalscope[service]'` | Installs dependencies for the web dashboard and API service [docs/zh/get_started/installation.md:31](). |

Sources: [docs/zh/get_started/installation.md:28-36](), [requirements/opencompass.txt:1](), [requirements/vlmeval.txt:1](), [evalscope/models/model_apis.py:75-78]()

## Runtime Dependency Validation

EvalScope uses a lazy-loading and validation pattern to ensure dependencies are present only when a specific feature is invoked. This is primarily managed via the `check_import` utility in `evalscope/utils/import_utils.py`.

### Import Validation Logic

The `check_import` function validates if modules are available and provides helpful installation hints if they are missing [evalscope/utils/import_utils.py:19-43]().

```mermaid
sequenceDiagram
    participant Component as "evalscope.models.model_apis"
    participant Utils as "evalscope.utils.import_utils.check_import"
    participant Sys as "importlib.import_module"

    Component->>Utils: check_import(module_name='anthropic', package='anthropic', raise_error=True)
    Utils->>Sys: import_module('anthropic')
    alt Module Missing
        Sys-->>Utils: ImportError
        Utils-->>Component: raise ImportError("Please run pip install anthropic")
    else Module Present
        Utils-->>Component: return True
    end
```

Sources: [evalscope/utils/import_utils.py:19-93](), [evalscope/models/model_apis.py:30]()

### Model API Dependency Checks

The `evalscope/models/model_apis.py` registry uses these checks to guard model-specific implementations:

- **Anthropic API**: Checks for `anthropic` [evalscope/models/model_apis.py:30]().
- **LiteLLM**: Checks for `litellm` [evalscope/models/model_apis.py:39]().
- **ModelScope/Local Checkpoints**: Checks for `torch` [evalscope/models/model_apis.py:56]().
- **AIGC (Text2Image/ImageEditing)**: Checks for `torch`, `torchvision`, and `diffusers`, suggesting the `evalscope[aigc]` extra [evalscope/models/model_apis.py:75-78, 87-90]().

## Verification and Troubleshooting

### Verification

After installation, you can verify the core and optional features:

```bash
# Core CLI check
evalscope --version

# Check if VLM backend is ready (requires vlmeval extra)
python -c "from evalscope.backend.vlm_eval_kit import VLMEvalKitBackendManager; print('VLM Ready')"
```

Sources: [evalscope/version.py:3](), [evalscope/backend/vlm_eval_kit/backend_manager.py:20-21]()

### Common Issues

1.  **Multimodal Imports**: If running VLM tasks, ensure `evalscope[vlmeval]` is installed. The backend manager will fail if `ms-vlmeval` is missing [examples/example_eval_vlm_swift.py:4]().
2.  **OpenCompass Datasets**: Using the OpenCompass backend requires specific data preparation. Users often need to download the core dataset zip separately [examples/example_eval_swift_openai_api.py:8-9]().
3.  **Benchmark-Specific Requirements**: Some benchmarks like `Multi-IF` require specific libraries (`nltk`, `langdetect`, `emoji`, `pythainlp`) which are checked at runtime [evalscope/benchmarks/multi_if/multi_if_adapter.py:93-98]().
4.  **Legacy Compatibility**: The project was formerly named `llmuses`. For versions `<= 0.4.3`, use `pip install llmuses`. For `v1.0.0+`, use `pip install evalscope` [docs/zh/get_started/installation.md:69-71]().

Sources: [examples/example_eval_vlm_swift.py:4](), [examples/example_eval_swift_openai_api.py:8-9](), [evalscope/benchmarks/multi_if/multi_if_adapter.py:93-98](), [docs/zh/get_started/installation.md:69-71]()

---

# Page: Command-Line Reference

# Command-Line Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [evalscope/cli/start_app.py](evalscope/cli/start_app.py)
- [evalscope/cli/start_eval.py](evalscope/cli/start_eval.py)
- [evalscope/cli/start_perf.py](evalscope/cli/start_perf.py)
- [evalscope/perf/__init__.py](evalscope/perf/__init__.py)
- [evalscope/report/__init__.py](evalscope/report/__init__.py)
- [evalscope/utils/chat_service.py](evalscope/utils/chat_service.py)
- [evalscope/utils/model_utils.py](evalscope/utils/model_utils.py)

</details>



This document provides a comprehensive reference for all command-line interface (CLI) commands available in EvalScope. The CLI is the primary interface for running evaluations, performance tests, and visualization tools.

For detailed Python API usage, see [Python API Reference](#16). For parameter descriptions and configuration options, refer to the individual command pages listed below.

## Overview

EvalScope provides three main CLI commands:

| Command | Purpose | Detailed Reference |
|---------|---------|-------------------|
| `evalscope eval` | Run model evaluations on benchmarks | [evalscope eval](#15.1) |
| `evalscope perf` | Run performance/stress testing on model services | [evalscope perf](#15.2) |
| `evalscope service` | Launch visualization interface and REST API | [evalscope app](#15.3) |

Note: The `evalscope app` command is a deprecated alias for `evalscope service` [evalscope/cli/start_app.py:1-5]().

Sources: [README.md:28-33](), [docs/en/get_started/basic_usage.md:9-23](), [evalscope/cli/start_app.py:1-5]()

## CLI Architecture

The following diagram illustrates how CLI commands map to code components, bridging the gap between natural language commands and code entities.

**CLI to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Natural Language Space (CLI)"
        EvalCmd["'evalscope eval'"]
        PerfCmd["'evalscope perf'"]
        ServiceCmd["'evalscope service'"]
    end
    
    subgraph "Code Entity Space (Core)"
        EvalCMD_Class["evalscope.cli.start_eval.EvalCMD"]
        PerfBenchCMD_Class["evalscope.cli.start_perf.PerfBenchCMD"]
        StartAppCMD_Class["evalscope.cli.start_app.StartAppCMD"]
        RunTask["evalscope.run.run_task"]
        PerfMain["evalscope.perf.main.run_perf_benchmark"]
        ServiceRunner["evalscope.service.run_service"]
    end
    
    EvalCmd --> EvalCMD_Class
    EvalCMD_Class --> RunTask
    
    PerfCmd --> PerfBenchCMD_Class
    PerfBenchCMD_Class --> PerfMain
    
    ServiceCmd --> StartAppCMD_Class
    StartAppCMD_Class --> ServiceRunner
```

**CLI Command Flow:**
1. User invokes a command (e.g., `evalscope eval`).
2. The `EvalCMD.execute()` method [evalscope/cli/start_eval.py:29-32]() is triggered.
3. For evaluation, `evalscope.run.run_task` [evalscope/cli/start_eval.py:30-32]() is called with parsed arguments.
4. For performance, `evalscope.perf.main.run_perf_benchmark` [evalscope/cli/start_perf.py:32-39]() is invoked.
5. For the web interface, `evalscope.service.run_service` [evalscope/cli/start_app.py:45-47]() starts the backend via `StartAppCMD.execute()` [evalscope/cli/start_app.py:38-47]().

Sources: [evalscope/cli/start_eval.py:1-33](), [evalscope/cli/start_perf.py:1-40](), [evalscope/cli/start_app.py:1-48]()

## Parameter Categories

CLI parameters are organized into logical categories. Evaluation parameters are defined via `evalscope.arguments.add_argument` [evalscope/cli/start_eval.py:23-26](), while performance parameters are handled in `evalscope.perf.arguments` [evalscope/cli/start_perf.py:24-27]().

### Evaluation Parameters (`evalscope eval`)
For details, see [evalscope eval](#15.1).

| Category | Key Parameters | Role |
|----------|----------------|-------------|
| **Model** | `--model`, `--api-url`, `--api-key`, `--eval-type` | Defines target model or API [docs/en/get_started/basic_usage.md:121-135]() |
| **Dataset** | `--datasets`, `--limit`, `--dataset-hub` | Selects benchmarks and data sources [docs/en/get_started/basic_usage.md:20-23]() |
| **Generation**| `--generation-config`, `--repeats` | Configures LLM inference (temperature, max_tokens) [docs/en/get_started/basic_usage.md:175-192]() |
| **Judge** | `--judge-strategy`, `--judge-model-args` | Configures LLM-as-a-Judge settings [docs/en/get_started/basic_usage.md:212-241]() |

Sources: [evalscope/cli/start_eval.py:20-27](), [docs/en/get_started/basic_usage.md:113-211]()

### Performance Parameters (`evalscope perf`)
For details, see [evalscope perf](#15.2).

| Category | Key Parameters | Role |
|----------|----------------|-------------|
| **Concurrency** | `--parallel`, `--rate` | Controls request pressure [evalscope/cli/start_perf.py:20-27]() |
| **Volume** | `--number`, `--duration` | Defines test length by request count or time [README.md:79-81]() |
| **Model API** | `--model`, `--url`, `--stream` | Target endpoint configuration [README.md:41-41]() |

Sources: [evalscope/cli/start_perf.py:14-29](), [README.md:79-81]()

## Performance Testing Execution Flow

The `evalscope perf` command utilizes an asynchronous engine to measure metrics like TTFT (Time to First Token) and TPOT (Time Per Output Token).

**Performance Engine Component Map**
```mermaid
graph LR
    subgraph "CLI Entry"
        PerfCMD["PerfBenchCMD.execute()"]
    end
    
    subgraph "Core Engine"
        RunPerf["run_perf_benchmark()"]
        AsyncClient["AioHttpClient"]
    end
    
    subgraph "Data & Metrics"
        DB["SQLite Storage"]
        ReportGen["ReportGenerator"]
    end
    
    PerfCMD --> RunPerf
    RunPerf --> AsyncClient
    AsyncClient --> DB
    DB --> ReportGen
```

1. **Initialization:** `PerfBenchCMD.execute` [evalscope/cli/start_perf.py:30-39]() imports and runs the benchmark logic.
2. **Execution:** The engine sends requests to the model service (e.g., vLLM or OpenAI-compatible API) [README.md:41-41]().
3. **Metric Collection:** Captures performance data including TTFT, TPOT, RPS, and TPS [README.md:41-41]().
4. **Reporting:** Results can be visualized in the dashboard [README.md:46-73]().

Sources: [evalscope/cli/start_perf.py:14-40](), [README.md:41-41](), [README.md:46-73]()

## Common CLI Patterns

### Capability Evaluation
```bash
evalscope eval --model Qwen/Qwen2.5-0.5B-Instruct --datasets gsm8k --limit 10
```
This command triggers `run_task` [evalscope/cli/start_eval.py:32]() to evaluate model accuracy on the GSM8K dataset [docs/en/get_started/basic_usage.md:13-18]().

### Performance Stress Testing
```bash
evalscope perf --model qwen2.5 --url http://127.0.0.1:8000/v1/chat/completions --parallel 10 --number 100
```
This triggers `run_perf_benchmark` [evalscope/cli/start_perf.py:39]() to test the throughput and latency of a local model service.

### Launching the Dashboard
```bash
evalscope service --port 9000
```
Launches the interactive Web Dashboard [README.md:46-73]() for multi-dimensional model comparison and report inspection. This is implemented in `run_service` [evalscope/cli/start_app.py:45-47]().

Sources: [docs/en/get_started/basic_usage.md:13-18](), [evalscope/cli/start_perf.py:30-40](), [evalscope/cli/start_app.py:30-47]()

---

# Page: evalscope eval

# evalscope eval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)

</details>



The `evalscope eval` command is the primary command-line interface for running model capability evaluations in EvalScope. This command accepts a model and one or more datasets, runs inference, calculates metrics, and generates evaluation reports.

For information about performance testing (stress testing model services), see [evalscope perf](#15.2). For launching the visualization interface, see [evalscope app](#15.3). For Python API usage, see [run_task Function](#16.1).

## Overview

The `evalscope eval` command orchestrates the complete evaluation pipeline:
1. Loads the specified model (local checkpoint, ModelScope/HuggingFace model, or API service).
2. Loads and preprocesses datasets from benchmarks.
3. Runs model inference on samples.
4. Calculates evaluation metrics using rule-based or LLM-judge methods.
5. Generates and saves structured evaluation reports.

All parameters can be specified via command-line flags or loaded from YAML/JSON configuration files.

Sources: [README.md:26-33](), [docs/en/get_started/basic_usage.md:5-24](), [evalscope/evaluator/evaluator.py:91-98]()

## Command Syntax

```bash
evalscope eval [OPTIONS]
```

To view all available parameters:
```bash
evalscope eval --help
```

Sources: [docs/en/get_started/parameters.md:1-4](), [evalscope/arguments.py:43-112]()

## Basic Usage Examples

**Minimal Example:**
```bash
evalscope eval \
 --model Qwen/Qwen2.5-0.5B-Instruct \
 --datasets gsm8k arc \
 --limit 5
```

**With Custom Parameters:**
```bash
evalscope eval \
 --model Qwen/Qwen3-0.6B \
 --model-args '{"revision": "master", "precision": "torch.float16", "device_map": "auto"}' \
 --generation-config '{"do_sample":true,"temperature":0.6,"max_tokens":512}' \
 --dataset-args '{"gsm8k": {"few_shot_num": 4}}' \
 --datasets gsm8k \
 --limit 10
```

**Evaluating API Service:**
```bash
evalscope eval \
 --model qwen2.5 \
 --api-url http://127.0.0.1:8801/v1 \
 --api-key EMPTY \
 --eval-type openai_api \
 --datasets gsm8k \
 --limit 10
```

Sources: [docs/en/get_started/basic_usage.md:13-18](), [docs/en/get_started/basic_usage.md:121-129](), [docs/en/get_started/basic_usage.md:173-181]()

## Architecture: CLI to Evaluation Pipeline

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["evalscope eval"]
        Args["CLI Arguments<br/>--model<br/>--datasets<br/>--generation-config<br/>..."]
    end
    
    subgraph "Argument Parsing"
        ArgParser["argparse.ArgumentParser<br/>evalscope/arguments.py"]
        ParseAction["ParseStrArgsAction<br/>JSON/key=value parser"]
        Namespace["argparse.Namespace"]
    end
    
    subgraph "Configuration Layer"
        ParseFunc["parse_task_config()<br/>evalscope/config.py"]
        TaskConfig["TaskConfig Class<br/>evalscope/config.py:114"]
        PostInit["__post_init__()<br/>Validation & defaults"]
    end
    
    subgraph "Core Evaluation Components"
        RunTask["run_task()<br/>evalscope/run.py"]
        DefaultEvaluator["DefaultEvaluator<br/>evalscope/evaluator/evaluator.py:89"]
        BenchmarkRegistry["Benchmark Registry<br/>@register_benchmark"]
        DataAdapter["DataAdapter<br/>Load & process data"]
        Model["Model<br/>Inference engine"]
    end
    
    subgraph "Output"
        OutputStructure["OutputsStructure<br/>work_dir/timestamp/"]
        Reports["reports/{model_id}/{dataset}.json"]
        Predictions["predictions/{model_id}/{dataset}.jsonl"]
        Reviews["reviews/{model_id}/{dataset}.jsonl"]
    end
    
    CLI --> Args
    Args --> ArgParser
    ArgParser --> ParseAction
    ParseAction --> Namespace
    Namespace --> ParseFunc
    ParseFunc --> TaskConfig
    TaskConfig --> PostInit
    PostInit --> RunTask
    RunTask --> DefaultEvaluator
    DefaultEvaluator --> BenchmarkRegistry
    BenchmarkRegistry --> DataAdapter
    DefaultEvaluator --> Model
    DefaultEvaluator --> OutputStructure
    OutputStructure --> Reports
    OutputStructure --> Predictions
    OutputStructure --> Reviews
```

**Parameter Flow Details:**

The command-line arguments flow through several transformation stages:

1. **CLI Parsing**: `evalscope/arguments.py:43-112` defines all CLI arguments using `argparse`.
2. **Type Conversion**: `ParseStrArgsAction` class handles JSON strings and key=value pairs for complex parameters [evalscope/arguments.py:9-40]().
3. **TaskConfig Construction**: The `TaskConfig` dataclass (inherited from `BaseArgument`) manages the schema for all evaluation settings [evalscope/config.py:114-220]().
4. **Post-Initialization**: `TaskConfig.__post_init__()` applies defaults, validates parameters, and resolves dependencies.
5. **Evaluation Execution**: `DefaultEvaluator` receives the validated configuration and orchestrates the unified work pool [evalscope/evaluator/evaluator.py:107-146]().

Sources: [evalscope/arguments.py:43-112](), [evalscope/config.py:114-220](), [evalscope/evaluator/evaluator.py:107-146]()

## Parameter Categories and Data Flow

```mermaid
graph LR
    subgraph "Model Configuration"
        ModelArgs["--model<br/>--model-id<br/>--model-args<br/>--model-task<br/>--chat-template"]
        APIArgs["--api-url<br/>--api-key<br/>--eval-type"]
    end
    
    subgraph "Dataset Configuration"
        DatasetArgs["--datasets<br/>--dataset-args<br/>--dataset-dir<br/>--dataset-hub<br/>--limit<br/>--repeats"]
    end
    
    subgraph "Generation Configuration"
        GenArgs["--generation-config<br/>temperature<br/>max_tokens<br/>top_p<br/>do_sample<br/>..."]
    end
    
    subgraph "Evaluation Control"
        EvalArgs["--eval-type<br/>--eval-backend<br/>--eval-config<br/>--eval-batch-size"]
    end
    
    subgraph "Judge Configuration"
        JudgeArgs["--judge-strategy<br/>--judge-model-args<br/>--judge-worker-num<br/>--analysis-report"]
    end
    
    subgraph "Cache & Output"
        CacheArgs["--use-cache<br/>--rerun-review<br/>--work-dir<br/>--no-timestamp"]
    end
    
    subgraph "Agent & Sandbox"
        AgentArgs["--agent-config"]
        SandboxArgs["--sandbox-config"]
    end
    
    ModelArgs --> TaskConfig
    APIArgs --> TaskConfig
    DatasetArgs --> TaskConfig
    GenArgs --> TaskConfig
    EvalArgs --> TaskConfig
    JudgeArgs --> TaskConfig
    CacheArgs --> TaskConfig
    AgentArgs --> TaskConfig
    SandboxArgs --> TaskConfig
    
    TaskConfig["TaskConfig Class<br/>evalscope/config.py:114"]
    TaskConfig --> Evaluator["DefaultEvaluator<br/>evalscope/evaluator/evaluator.py:89"]
```

Sources: [evalscope/arguments.py:43-112](), [evalscope/config.py:114-220]()

## Model Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--model` | `str` | Model identifier: ModelScope/HuggingFace ID, local path, or API service name. | Required |
| `--model-id` | `str` | Display name for the model in reports. | Last part of `model` |
| `--model-args` | `dict` | Model loading parameters: `revision`, `precision`, `device_map`. | `revision=master`, `precision=torch.float16` |
| `--model-task` | `str` | Task type: `text_generation` or `image_generation`. | `text_generation` |
| `--chat-template` | `str` | Jinja template string for chat formatting (local models only). | `None` |

**Model Args Format:**
The `--model-args` parameter accepts two formats via `ParseStrArgsAction`:
- **JSON format**: `--model-args '{"revision": "master", "precision": "torch.float16"}'`
- **key=value format**: `--model-args revision=master,precision=torch.float16`

Sources: [evalscope/arguments.py:46-52](), [evalscope/config.py:116-127](), [docs/en/get_started/parameters.md:18-26]()

## Dataset Parameters

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--datasets` | `list[str]` | List of dataset names to evaluate. | Required |
| `--dataset-dir` | `str` | Directory where datasets are cached. | `~/.cache/modelscope/hub/datasets` |
| `--dataset-hub` | `str` | Hub platform: `modelscope` or `huggingface`. | `modelscope` |
| `--limit` | `int`/`float` | Max samples: `int` (count) or `float` (fraction). | `None` |
| `--repeats` | `int` | Number of inference repetitions for k-metrics. | `1` |
| `--dataset-args` | `dict` | Per-dataset configuration in JSON format. | `{}` |

**Dataset Args Options:**
- `dataset_id`: ModelScope dataset ID or local path.
- `subset_list`: Specific subsets to evaluate.
- `few_shot_num`: Number of few-shot examples.
- `prompt_template`: Custom template for the prompt.
- `aggregation`: Score aggregation method (`mean`, `pass_at_k`, `vote_at_k`, etc.).
- `sandbox_config`: Configuration for code execution sandboxes.

Sources: [evalscope/arguments.py:55-59](), [evalscope/config.py:133-147](), [docs/en/get_started/parameters.md:83-114]()

## Generation Config Parameters

The `--generation-config` parameter controls model inference behavior. It accepts JSON or key=value pairs and is mapped to the `GenerateConfig` class [evalscope/api/model.py]().

| Parameter | Type | Description | Supported Backends |
|-----------|------|-------------|-------------------|
| `max_tokens` | `int` | Maximum tokens to generate. | All |
| `temperature` | `float` | Sampling temperature (0.0-2.0). | All |
| `top_p` | `float` | Nucleus sampling threshold. | All |
| `do_sample` | `bool` | Use sampling strategy. | Transformers |
| `stream` | `bool` | Stream response tokens. | All |
| `timeout` | `int` | Request timeout in seconds. | All |
| `reasoning_history` | `str` | Strategy for encoding `reasoning_content` (e.g. `think_tag`). | OpenAI-compatible |

Sources: [evalscope/arguments.py:61](), [evalscope/config.py:149-150](), [docs/en/get_started/parameters.md:39-68]()

## Judge Parameters

LLM-as-a-Judge uses a powerful model to evaluate subjective or complex tasks.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--judge-strategy` | `str` | Strategy: `auto`, `llm`, `rule`, `llm_recall`. | `auto` |
| `--judge-model-args` | `dict` | Judge model configuration (JSON). | `{}` |
| `--judge-worker-num` | `int` | Number of workers for the judge model. | `1` |
| `--analysis-report` | `bool` | Generate analysis report using judge model. | `false` |

Sources: [evalscope/arguments.py:102-105](), [evalscope/constants.py:110-115](), [docs/en/get_started/parameters.md:152-162]()

## Cache and Working Directory Parameters

EvalScope uses a structured output directory and a two-level caching system.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `--work-dir` | `str` | Root directory for evaluation outputs. | `./outputs` |
| `--no-timestamp` | `bool` | Disable timestamp subdirectory creation. | `false` |
| `--use-cache` | `str` | Path to a previous output directory to resume from. | `None` |
| `--rerun-review` | `bool` | Force re-running scoring while reusing predictions. | `false` |

**Caching Logic:**
- **Prediction Cache**: Reuses model outputs from `predictions/` subdirectory [evalscope/evaluator/evaluator.py:127-129]().
- **Review Cache**: Reuses scoring results from `reviews/` unless `rerun_review` is True [evalscope/evaluator/evaluator.py:181-183]().

Sources: [evalscope/arguments.py:86-89](), [evalscope/config.py:177-191](), [evalscope/evaluator/evaluator.py:127-143]()

## Sandbox Parameters

The sandbox system enables secure code execution for code evaluation benchmarks. It is configured via `SandboxTaskConfig`.

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `enabled` | `bool` | Enable the sandbox subsystem. | `false` |
| `engine` | `str` | Engine: `docker` or `volcengine`. | `docker` |
| `pool_size` | `int` | Warm-pool size for execution. | `eval_batch_size` |

Sources: [evalscope/config.py:81-113](), [docs/en/get_started/parameters.md:117-124]()

## Parameter Validation and Defaults

```mermaid
graph TB
    subgraph "Input Sources"
        CLI["Command-line args"]
        ConfigFile["YAML/JSON config"]
        Defaults["TaskConfig defaults"]
    end
    
    subgraph "TaskConfig Validation"
        InitModel["__init_model_and_id()<br/>Infer model_id<br/>Set eval_type"]
        InitData["__init_eval_data_config()<br/>Parse limit<br/>Validate datasets"]
        InitGen["__init_default_generation_config()<br/>Set defaults by eval_type"]
        InitSandbox["_init_default_sandbox_config()<br/>Merge legacy fields"]
    end
    
    subgraph "Output"
        ValidConfig["Validated TaskConfig"]
        Error["ValueError / ValidationError"]
    end
    
    CLI --> TaskConfig
    ConfigFile --> TaskConfig
    Defaults --> TaskConfig
    
    TaskConfig["TaskConfig Class<br/>evalscope/config.py:114"]
    TaskConfig --> InitModel
    InitModel --> InitData
    InitData --> InitGen
    InitGen --> InitSandbox
    InitSandbox --> ValidConfig
```

**Default Value Application:**
The `TaskConfig` uses `pydantic` for validation [evalscope/config.py:7-8](). Defaults for text generation are applied based on whether the model is a local checkpoint [evalscope/config.py:62-69]() or a service [evalscope/config.py:71-73]().

Sources: [evalscope/config.py:7-8](), [evalscope/config.py:62-73](), [evalscope/config.py:114-220]()

## Parameter Reference Summary Table

| Category | Parameters | Purpose |
|----------|-----------|---------|
| **Model** | `--model`, `--model-id`, `--model-args`, `--model-task`, `--chat-template` | Define model and loading parameters. |
| **API** | `--api-url`, `--api-key`, `--eval-type` | Configure remote service endpoints. |
| **Dataset** | `--datasets`, `--dataset-args`, `--dataset-dir`, `--dataset-hub`, `--limit`, `--repeats` | Manage data loading and sampling. |
| **Generation** | `--generation-config` | Fine-tune inference (temp, top_p, etc.). |
| **Execution** | `--eval-backend`, `--eval-batch-size`, `--ignore-errors` | Control the evaluation engine. |
| **Judge** | `--judge-strategy`, `--judge-model-args`, `--analysis-report` | Configure LLM-as-a-Judge. |
| **Cache** | `--use-cache`, `--rerun-review`, `--work-dir`, `--no-timestamp` | Manage persistence and resumption. |
| **Advanced** | `--agent-config`, `--sandbox-config`, `--seed`, `--debug` | Configure agents, sandboxes, and runtime. |

Sources: [evalscope/arguments.py:43-112](), [evalscope/config.py:114-220]()

---

# Page: evalscope perf

# evalscope perf

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/handler.py](evalscope/perf/utils/handler.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [requirements/perf.txt](requirements/perf.txt)

</details>



## Purpose

The `evalscope perf` command provides a performance benchmarking and stress testing system for evaluating LLM inference services. Unlike the main evaluation system focused on model capabilities, this subsystem measures throughput, latency, and service characteristics under varying load conditions.

This system supports:
- **LLM generation endpoints** - Chat completions and text completions with streaming.
- **Embedding models** - Single and batch embedding endpoints.
- **Rerank models** - Document reranking endpoints.
- **Local and remote APIs** - Local transformers/vLLM inference or remote OpenAI-compatible services.
- **Multi-turn conversations** - Stateful performance testing with conversation traces.

## System Architecture

The performance testing system is organized around a plugin architecture with three main layers: input processing, execution, and output aggregation.

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Entry Point"
        CLI["evalscope perf CLI<br/>run_perf_benchmark()"]
        Args["Arguments dataclass<br/>evalscope/perf/arguments.py"]
    end
    
    subgraph "Plugin Registry"
        APIRegistry["ApiRegistry<br/>evalscope/perf/plugin/registry.py"]
        DatasetRegistry["DatasetRegistry<br/>evalscope/perf/plugin/registry.py"]
    end
    
    subgraph "API Plugins"
        OpenAI["OpenaiPlugin<br/>openai, local_vllm, local"]
        Embedding["OpenaiEmbeddingPlugin<br/>openai_embedding"]
        Rerank["OpenaiRerankPlugin<br/>openai_rerank"]
    end
    
    subgraph "Dataset Plugins"
        Random["RandomDatasetPlugin<br/>random token sequences"]
        OpenQA["OpenqaDatasetPlugin<br/>short questions"]
        RandomVL["RandomVLDatasetPlugin<br/>multimodal"]
        MultiTurnDS["RandomMultiTurnDatasetPlugin<br/>multi-turn traces"]
        CustomDS["CustomDatasetPlugin<br/>user-defined"]
    end
    
    subgraph "Execution Engine"
        RunBenchmark["run_benchmark()<br/>evalscope/perf/benchmark.py"]
        Strategies["Execution Strategies<br/>ClosedLoopStrategy / OpenLoopStrategy"]
        AsyncClient["AioHttpClient<br/>evalscope/perf/core/http_client.py"]
    end
    
    subgraph "Metrics Collection"
        Queue["asyncio.Queue<br/>BenchmarkData"]
        Collector["statistic_benchmark_metric()<br/>evalscope/perf/core/metrics_consumer.py"]
        SQLite["benchmark_data.db<br/>evalscope/perf/utils/db_util.py"]
    end
    
    CLI --> Args
    Args --> RunBenchmark
    RunBenchmark --> APIRegistry
    RunBenchmark --> DatasetRegistry
    
    RunBenchmark --> Strategies
    Strategies --> AsyncClient
    AsyncClient --> Queue
    
    Queue --> Collector
    Collector --> SQLite
```

**Sources:** [evalscope/perf/main.py:134-189](), [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/arguments.py:42-263]()

### Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Main as run_perf_benchmark
    participant Bench as run_benchmark
    participant Strat as ExecutionStrategy
    participant Client as AioHttpClient
    participant Metric as MetricsConsumer
    
    User->>Main: evalscope perf [args]
    Main->>Bench: run_benchmark(args)
    Bench->>Metric: start statistic_benchmark_metric task
    
    alt is open_loop
        Bench->>Strat: OpenLoopStrategy.run()
        Note over Strat: Poisson arrival schedule
    else is closed_loop (default)
        Bench->>Strat: ClosedLoopStrategy.run()
        Note over Strat: Semaphore backpressure (parallel)
    end
    
    loop Until total_count reached
        Strat->>Client: send_request()
        Client->>Metric: push BenchmarkData to queue
    end
    
    Metric->>Bench: return MetricsSummary
    Bench->>Main: return results
    Main->>User: Display summary & Save reports
```

**Sources:** [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/main.py:28-83](), [evalscope/perf/core/strategies.py:1-100]()

## Core Components

### Arguments Dataclass
The `Arguments` class in [evalscope/perf/arguments.py:42-263]() centralizes all configuration. It inherits from `BaseArgument` and provides validation and derived properties like `warmup_count` [evalscope/perf/arguments.py:107-119]() and `total_count` [evalscope/perf/arguments.py:121-127]().

| Category | Parameters | Description |
|----------|------------|-------------|
| **Model & API** | `model`, `api`, `url`, `api_key` | Model path, protocol (openai/local), and endpoint. |
| **Request Control** | `parallel`, `number`, `rate`, `open_loop` | Concurrency, total requests, and arrival rate. |
| **Timeouts** | `connect_timeout`, `read_timeout`, `total_timeout` | Network and execution limits. |
| **Warmup** | `warmup_num` | Number or ratio (0.0-1.0) of requests to exclude from metrics [evalscope/perf/arguments.py:97-105](). |
| **SLA Tuning** | `sla_auto_tune`, `sla_variable`, `sla_params` | Parameters for automated load searching. |
| **Multi-Turn** | `multi_turn`, `max_turns` | Flags for stateful conversation testing. |

**Sources:** [evalscope/perf/arguments.py:42-263](), [docs/en/user_guides/stress_test/parameters.md:7-130]()

### Execution Strategies
EvalScope Perf supports two primary execution loops [evalscope/perf/benchmark.py:147-150]():

1.  **Closed-Loop Strategy (`ClosedLoopStrategy`)**:
    *   **Behavior**: Maintains a fixed number of concurrent requests defined by `--parallel`.
    *   **Mechanism**: Uses an `asyncio.Semaphore` to apply backpressure. A new request is only dispatched when a previous one completes.
    *   **Use Case**: Measuring system capacity and latency under controlled concurrency.

2.  **Open-Loop Strategy (`OpenLoopStrategy`)**:
    *   **Behavior**: Dispatches requests at a scheduled rate regardless of server completion.
    *   **Mechanism**: Follows a Poisson arrival process where intervals between requests follow an exponential distribution with mean `1/rate` [docs/en/user_guides/stress_test/parameters.md:34]().
    *   **Use Case**: Simulating realistic user traffic where arrivals are independent of service time.

**Sources:** [evalscope/perf/benchmark.py:147-150](), [docs/en/user_guides/stress_test/parameters.md:43-51](), [evalscope/perf/core/strategies.py:1-100]()

### Dataset Plugins
The system uses a registry to manage different data sources via `DatasetRegistry` [evalscope/perf/benchmark.py:51]().

*   **`random`**: Generates random token sequences based on `--tokenizer-path`, `--min-prompt-length`, and `--max-prompt-length` [docs/en/user_guides/stress_test/parameters.md:104]().
*   **`openqa` / `longalpaca`**: Automatically downloads and formats standard benchmarks from ModelScope [docs/en/user_guides/stress_test/parameters.md:101-102]().
*   **`line_by_line`**: Reads prompts from a local file via `--dataset-path` [docs/en/user_guides/stress_test/parameters.md:103]().
*   **`random_vl`**: Generates multimodal inputs with random images and text [docs/en/user_guides/stress_test/parameters.md:113]().
*   **`embedding` / `rerank`**: Specialized datasets for non-generative tasks [docs/en/user_guides/stress_test/parameters.md:119-127]().

**Sources:** [evalscope/perf/benchmark.py:49-98](), [docs/en/user_guides/stress_test/parameters.md:95-130]()

## Metrics and SLA Tuning

### Performance Metrics
Raw data is collected in `BenchmarkData` objects [evalscope/perf/utils/benchmark_util.py:16-84]() and persisted to a SQLite database `benchmark_data.db` [evalscope/perf/utils/db_util.py:131-138]().

Key metrics calculated [evalscope/perf/utils/db_util.py:23-37]():
*   **TTFT (Time to First Token)**: Latency until the first chunk is received.
*   **TPOT (Time Per Output Token)**: Average time taken to generate each token (excluding TTFT).
*   **ITL (Inter-Token Latency)**: The distribution of time between consecutive tokens [evalscope/perf/utils/benchmark_util.py:102-103]().
*   **RPS (Requests Per Second)**: Successful requests divided by total test duration.
*   **TPS (Tokens Per Second)**: Total output tokens divided by total test duration.

**Sources:** [evalscope/perf/utils/db_util.py:23-73](), [evalscope/perf/utils/benchmark_util.py:85-117](), [docs/en/user_guides/stress_test/quick_start.md:148-188]()

### SLA Auto-Tuning
The `sla_auto_tune` mode [evalscope/perf/sla/sla_run.py:1-100]() uses search logic to find the maximum load (concurrency or rate) that satisfies specific constraints.

*   **Variable**: Can tune `parallel` or `rate` [evalscope/perf/arguments.py:167]().
*   **Constraints**: Provided as JSON, e.g., `[{"p99_latency": "<=2"}]` [docs/en/user_guides/stress_test/parameters.md:59]().
*   **Bounds**: Defined by `sla_lower_bound` and `sla_upper_bound` [evalscope/perf/arguments.py:176-179]().

**Sources:** [evalscope/perf/main.py:158-160](), [evalscope/perf/arguments.py:164-190](), [docs/en/user_guides/stress_test/parameters.md:53-68]()

## Implementation Details

### Data Flow for Requests
The `get_requests` function in [evalscope/perf/benchmark.py:25-112]() acts as the primary data producer:
1.  It resolves the total count as `number + warmup_count` [evalscope/perf/benchmark.py:33]().
2.  It loads the prompt (from string or file starting with `@`) via `load_prompt` [evalscope/perf/utils/db_util.py:39-43]().
3.  It initializes the selected dataset plugin from `DatasetRegistry` [evalscope/perf/benchmark.py:51]().
4.  It yields tuples of `(request_dict, is_warmup)` to the execution strategy [evalscope/perf/benchmark.py:110-111]().

**Sources:** [evalscope/perf/benchmark.py:25-112](), [evalscope/perf/utils/db_util.py:39-43]()

### Multi-Turn Execution
When `--multi-turn` is enabled, the system uses `run_multi_turn_benchmark` [evalscope/perf/main.py:57-60]().
*   It tracks conversation state (history) across multiple turns.
*   It measures `TTFT` for both 1st-turn (cold) and subsequent turns (warm) [docs/en/user_guides/stress_test/quick_start.md:177-178]().
*   Soft-exit via `--duration` ensures that if a time limit is hit, currently "claimed" conversation traces are allowed to complete all remaining turns to maintain metric coherence [evalscope/perf/arguments.py:145-161]().

**Sources:** [evalscope/perf/main.py:57-60](), [evalscope/perf/arguments.py:145-161](), [evalscope/perf/multi_turn_benchmark.py:1-100]()

### Output and Reporting
After execution, the system:
1.  Summarizes results using `summary_result` [evalscope/perf/benchmark.py:159-165]().
2.  Prints rich tables to the console using `print_summary` [evalscope/perf/main.py:129]().
3.  Generates an HTML report via `gen_perf_html_report` [evalscope/perf/main.py:183]().
4.  Calculates percentiles (p50, p99, etc.) from the SQLite data [evalscope/perf/utils/db_util.py:141-162]().

**Sources:** [evalscope/perf/main.py:129-189](), [evalscope/perf/utils/db_util.py:116-127](), [evalscope/perf/utils/rich_display.py:1-100]()

---

# Page: evalscope app

# evalscope app

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/user_guides/service.md](docs/en/user_guides/service.md)
- [docs/zh/user_guides/service.md](docs/zh/user_guides/service.md)
- [evalscope/cli/start_app.py](evalscope/cli/start_app.py)
- [evalscope/cli/start_eval.py](evalscope/cli/start_eval.py)
- [evalscope/cli/start_perf.py](evalscope/cli/start_perf.py)
- [evalscope/perf/__init__.py](evalscope/perf/__init__.py)
- [evalscope/report/__init__.py](evalscope/report/__init__.py)
- [evalscope/report/generator.py](evalscope/report/generator.py)
- [evalscope/service/app.py](evalscope/service/app.py)
- [evalscope/service/blueprints/eval.py](evalscope/service/blueprints/eval.py)
- [evalscope/service/blueprints/perf.py](evalscope/service/blueprints/perf.py)
- [evalscope/service/utils/log.py](evalscope/service/utils/log.py)
- [evalscope/service/utils/process.py](evalscope/service/utils/process.py)
- [evalscope/utils/chat_service.py](evalscope/utils/chat_service.py)
- [evalscope/utils/model_utils.py](evalscope/utils/model_utils.py)
- [tests/cli/test_collection.py](tests/cli/test_collection.py)

</details>



## Purpose and Scope

The `evalscope app` command (and its modern alias `evalscope service`) launches a Flask-based web service and React-based dashboard for visualizing evaluation results, tracking task progress, and managing performance benchmarks. This interface provides a centralized hub for interactive analysis of model capabilities and system performance.

> **Note:** The `evalscope app` command is technically deprecated in favor of `evalscope service`, but both currently map to the same underlying Flask service implementation [evalscope/cli/start_app.py:18-48]().

---

## Overview

The EvalScope service architecture consists of a backend Flask API and a frontend React Single Page Application (SPA). It provides RESTful endpoints for triggering evaluation tasks, streaming logs, and retrieving structured reports [evalscope/service/app.py:47-101]().

**Key capabilities:**
- **Task Management**: Invoke, stop, and resume evaluation or performance tasks via API [evalscope/service/blueprints/eval.py:171-207]().
- **Real-time Monitoring**: Stream pagination-supported logs and hierarchical progress JSON [evalscope/service/utils/log.py:36-90]().
- **Visual Reporting**: Serve HTML reports and generate Markdown tables for model comparisons [evalscope/service/blueprints/eval.py:41-71]().
- **Performance Analysis**: Specialized analyzers for LLM and Embedding models to calculate metrics like TTFT, TPOT, and TPS [evalscope/service/blueprints/perf.py:31-52]().

---

## Command Syntax

```bash
evalscope service [OPTIONS]
# OR (Deprecated)
evalscope app [OPTIONS]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--host` | str | `0.0.0.0` | Host address to bind the service to [evalscope/cli/start_app.py:30](). |
| `--port` | int | `9000` | Port to listen on [evalscope/cli/start_app.py:31](). |
| `--outputs` | str | `None` | Root directory for scanning evaluation outputs. Defaults to `outputs/` [evalscope/cli/start_app.py:32-34](). |
| `--debug` | flag | `False` | Enable Flask debug mode [evalscope/cli/start_app.py:35](). |

---

## System Architecture

The service bridges the "Natural Language Space" (UI requests) to the "Code Entity Space" (Task execution logic) by wrapping core EvalScope functions in subprocesses to ensure stability and isolation.

### Service Data Flow

```mermaid
graph TD
    subgraph "Frontend_React_SPA"
        Dashboard["Web_Dashboard"]
        LogViewer["Log_Viewer_Component"]
    end

    subgraph "Backend_Flask_Service"
        App["evalscope.service.app:create_app"]
        BPEval["blueprints.eval:bp_eval"]
        BPPerf["blueprints.perf:bp_perf"]
        BPReports["blueprints.reports:bp_reports"]
        ProcMgr["evalscope.service.utils.process:run_in_subprocess"]
    end

    subgraph "Worker_Subprocess"
        RunTask["evalscope.run:run_task"]
        RunPerf["evalscope.perf.main:run_perf_benchmark"]
    end

    subgraph "Storage_Layer"
        LogFiles["logs/eval_log.log"]
        ReportFiles["reports/*.json"]
        ProgressFile["progress.json"]
    end

    Dashboard -- "POST /api/v1/eval/invoke" --> BPEval
    BPEval -- "spawn" --> ProcMgr
    ProcMgr --> RunTask
    RunTask -- "updates" --> LogFiles
    RunTask -- "updates" --> ProgressFile
    LogViewer -- "GET /api/v1/eval/log" --> BPEval
    BPEval -- "read" --> LogFiles
    RunTask -- "generates" --> ReportFiles
```
Sources: [evalscope/service/app.py:47-49](), [evalscope/service/utils/process.py:98-120](), [evalscope/service/blueprints/eval.py:145-165]()

### Component Association

| UI / API Concept | Code Entity | File Path |
|------------------|-------------|-----------|
| Evaluation Task | `run_eval_wrapper` | [evalscope/service/utils/process.py:173]() |
| Performance Task | `run_perf_wrapper` | [evalscope/service/utils/process.py:178]() |
| Subprocess Registry | `_active_processes` | [evalscope/service/utils/process.py:21]() |
| Result Serialization | `serialize_result` | [evalscope/service/utils/process.py:183]() |
| Log Pagination | `get_log_content` | [evalscope/service/utils/log.py:36]() |

---

## Key Implementation Details

### Subprocess Execution and Safety
To prevent the main Flask thread from blocking and to avoid resource conflicts with model loading, all tasks are executed via `multiprocessing` with the `spawn` start method [evalscope/service/app.py:131]().

The `run_in_subprocess` function handles the lifecycle of these workers:
1. **Registration**: Adds the process to `_active_processes` using a `task_id` key [evalscope/service/utils/process.py:27-30]().
2. **Communication**: Uses a `multiprocessing.Queue` to stream results back. It implements a polling loop to drain the pipe and prevent deadlocks [evalscope/service/utils/process.py:127-133]().
3. **Termination**: The `/stop` endpoint allows users to kill a running task by calling `proc.terminate()` and `proc.kill()` if necessary [evalscope/service/utils/process.py:39-55]().

### Reporting and Visualization
The service uses `ReportGenerator` to transform raw scores into structured `Report` objects [evalscope/report/generator.py:34-60](). These reports are then used to build Markdown tables for the UI:

- **Evaluation Tables**: Uses `tabulate` to create Chinese-header tables showing Model, Dataset, Metric, and Score [evalscope/service/blueprints/eval.py:31-68]().
- **Performance Tables**: Analyzes `Metrics` via `LLMResultAnalyzer` or `EmbeddingResultAnalyzer` [evalscope/service/blueprints/perf.py:31-42]().

### Report Data Model
The visualization system relies on a hierarchical data model to ensure consistent reporting across the dashboard and API [evalscope/report/report.py:6-18]().

```mermaid
classDiagram
    class Report {
        +str name
        +str dataset_name
        +str model_name
        +List~Metric~ metrics
        +to_dict()
    }
    class Metric {
        +str name
        +List~Category~ categories
    }
    class Category {
        +str name
        +List~Subset~ subsets
    }
    class Subset {
        +str name
        +float score
        +int num
    }
    Report *-- Metric
    Metric *-- Category
    Category *-- Subset
```
Sources: [evalscope/report/report.py:6-18](), [evalscope/report/generator.py:112-131]()

---

## API Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/eval/invoke` | POST | Starts an evaluation task based on a `TaskConfig` JSON body [evalscope/service/blueprints/eval.py:171](). |
| `/api/v1/eval/log` | GET | Returns paginated log content using `start_line` and `page` parameters [evalscope/service/blueprints/eval.py:228](). |
| `/api/v1/perf/invoke` | POST | Starts a performance benchmark using `PerfArguments` [evalscope/service/blueprints/perf.py:58](). |
| `/api/v1/reports/scan` | GET | Scans the `OUTPUTS_ROOT` for available task directories [evalscope/service/app.py:101](). |
| `/api/v1/config` | GET | Returns the runtime `outputs_root` configuration [evalscope/service/app.py:56-62](). |

Sources: [evalscope/service/app.py:80-102](), [evalscope/service/blueprints/eval.py:171-185](), [evalscope/service/blueprints/perf.py:58-109]()

---

# Page: Python API Reference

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

# Page: run_task Function

# run_task Function

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [evalscope/api/sandbox/__init__.py](evalscope/api/sandbox/__init__.py)
- [evalscope/evaluator/perf_collector.py](evalscope/evaluator/perf_collector.py)
- [evalscope/report/combinator.py](evalscope/report/combinator.py)
- [evalscope/run.py](evalscope/run.py)
- [evalscope/utils/doc_utils/translate_description.py](evalscope/utils/doc_utils/translate_description.py)
- [evalscope/utils/tqdm_utils/progress_tracker.py](evalscope/utils/tqdm_utils/progress_tracker.py)
- [tests/agent/test_sandbox_service.py](tests/agent/test_sandbox_service.py)

</details>



## Purpose and Scope

The `run_task` function is the primary programmatic entry point for initiating model evaluation tasks in EvalScope [evalscope/run.py:19-20](). It provides a Python API for executing evaluations that can also be triggered via the command-line interface. This function accepts evaluation configurations in multiple formats, validates them, and orchestrates the entire evaluation pipeline from dataset loading through result reporting [evalscope/run.py:21-45]().

---

## Overview

The `run_task` function serves as a facade that abstracts the complexity of the evaluation system. It handles configuration parsing, backend selection, evaluator instantiation, and execution orchestration [evalscope/run.py:21-45](). The function is designed to be flexible, accepting configurations as Python objects, dictionaries, lists of configurations, or file paths [evalscope/run.py:19-23]().

**Function Location and Import:**

```python
from evalscope.run import run_task
```

Sources: [evalscope/run.py:19-20](), [docs/en/get_started/basic_usage.md:31-42]()

---

## Function Signature

```python
def run_task(task_cfg: Union[str, dict, TaskConfig, List[TaskConfig], Namespace]) -> Union[dict, List[dict]]
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_cfg` | `Union[str, dict, TaskConfig, List[TaskConfig], Namespace]` | Evaluation configuration as a `TaskConfig` object, dictionary, file path (YAML/JSON), or a list of these for batch execution [evalscope/run.py:19](). |

**Returns:**

| Return Type | Description |
|-------------|-------------|
| `Union[dict, List[dict]]` | A dictionary (or list of dictionaries) containing the evaluation results, including metric scores and output paths [evalscope/run.py:19-45](). |

Sources: [evalscope/run.py:19-45](), [docs/en/get_started/basic_usage.md:26-89]()

---

## Configuration Input Types

The `run_task` function handles input normalization via `parse_task_config` [evalscope/run.py:25]():

### 1. TaskConfig Object
The recommended type-safe approach using the `TaskConfig` dataclass [evalscope/config.py:9]():
```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

task_cfg = TaskConfig(model='Qwen/Qwen2.5-0.5B-Instruct', datasets=['gsm8k'], limit=5)
run_task(task_cfg=task_cfg)
```

### 2. Python Dictionary
Direct dictionary configuration, which is internally converted to a `TaskConfig` [docs/en/get_started/basic_usage.md:44-55]():
```python
task_cfg = {'model': 'Qwen/Qwen2.5-0.5B-Instruct', 'datasets': ['gsm8k'], 'limit': 5}
run_task(task_cfg=task_cfg)
```

### 3. Configuration File Path (YAML/JSON)
Path to a local configuration file [docs/en/get_started/basic_usage.md:57-88]():
```python
run_task(task_cfg="config.yaml")
```

### 4. Batch Execution
Passing a list of configurations triggers recursive calls to `run_task` for sequential execution [evalscope/run.py:22-23]():
```python
run_task(task_cfg=[cfg1, cfg2])
```

Sources: [evalscope/run.py:19-26](), [docs/en/get_started/basic_usage.md:29-89]()

---

## Execution Flow

The `run_task` function manages the transition from high-level configuration to low-level execution components.

### Implementation Logic
1. **Config Normalization**: Converts input to `TaskConfig` using `parse_task_config` [evalscope/run.py:25]().
2. **Environment Setup**: 
    - Sets random seeds via `seed_everything` [evalscope/run.py:31-32]().
    - Initializes the working directory structure via `setup_work_directory` [evalscope/run.py:33, 63-89]().
    - Configures logging to both console and file [evalscope/run.py:34]().
3. **Backend Dispatch**:
   - If `eval_backend` is not `NATIVE`, it calls `run_non_native_backend` to hand off to OpenCompass, VLMEvalKit, or RAGEval [evalscope/run.py:36-37]().
   - If `eval_backend` is `NATIVE`, it calls `evaluate_model` [evalscope/run.py:41]().
4. **Cleanup**: Shuts down sandbox services (e.g., Docker containers) if they were enabled for code execution [evalscope/run.py:46, 51-60]().

### Data Flow Diagram

```mermaid
graph TD
    subgraph "EntryLayer"
        RT["run_task()"]
        RST["run_single_task()"]
    end

    subgraph "CoreLogic_evalscope_run_py"
        PTC["parse_task_config()"]
        SWD["setup_work_directory()"]
        EM["evaluate_model()"]
        RNNB["run_non_native_backend()"]
    end

    subgraph "BackendSpace"
        OC["OpenCompassBackendManager"]
        VLM["VLMEvalKitBackendManager"]
        RAG["RAGEvalBackendManager"]
    end

    subgraph "NativeExecutionSpace"
        LM["LazyModel"]
        CE["create_evaluator()"]
        EV["DefaultEvaluator.eval()"]
    end

    RT -->|"List[TaskConfig]"| RT
    RT -->|"TaskConfig"| RST
    RST --> PTC
    RST --> SWD
    
    SWD -->|"EvalBackend.NATIVE"| EM
    SWD -->|"EvalBackend != NATIVE"| RNNB
    
    RNNB -->|"get_backend_manager_class"| OC
    RNNB -->|"get_backend_manager_class"| VLM
    RNNB -->|"get_backend_manager_class"| RAG
    
    EM --> LM
    EM --> CE
    CE --> EV
```

Sources: [evalscope/run.py:19-48](), [evalscope/run.py:92-108](), [evalscope/run.py:129-181]()

---

## Component Integration

The `run_task` function acts as the glue between the configuration layer and the execution backends.

### Native Backend Execution
When using the native backend, `evaluate_model` performs the following steps:
1. **Model Initialization**: Wraps the model in a `LazyModel` to delay loading until inference is actually called [evalscope/run.py:141]().
2. **Evaluator Creation**: Iterates through `task_config.datasets`, calling `get_benchmark` and `create_evaluator` for each dataset [evalscope/run.py:144-153]().
3. **Progress Tracking**: Initializes a `ProgressTracker` via `make_tracker` to provide real-time updates [evalscope/run.py:163-170](), [evalscope/utils/tqdm_utils/progress_tracker.py:14-41]().
4. **Execution Loop**: Runs `evaluator.eval()` for each dataset and collects results into `eval_results` [evalscope/run.py:178-180]().
5. **Report Generation**: Aggregates results to generate summary tables and HTML reports [evalscope/run.py:183-195]().

### Non-Native Backend Execution
For third-party backends, `run_non_native_backend` performs the following:
1. **Manager Resolution**: Calls `get_backend_manager_class` to find the appropriate manager (e.g., `OpenCompassBackendManager`) [evalscope/run.py:100-101, 111-124]().
2. **Initialization**: Instantiates the manager with the provided `eval_config` [evalscope/run.py:101]().
3. **Execution**: Calls `backend_manager.run()` to hand off control to the external framework [evalscope/run.py:106]().

### Natural Language to Code Entity Mapping

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N1["'Start evaluation'"]
        N2["'Set up output folders'"]
        N3["'Load the model'"]
        N4["'Run benchmarks'"]
        N5["'Generate final report'"]
    end

    subgraph "CodeEntitySpace"
        C1["run_task()"]
        C2["setup_work_directory()"]
        C3["LazyModel"]
        C4["DefaultEvaluator.eval()"]
        C5["gen_table() / gen_html_report_file()"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3
    N4 -.-> C4
    N5 -.-> C5
```

Sources: [evalscope/run.py:19-45](), [evalscope/run.py:129-153](), [evalscope/run.py:183-195]()

---

## Usage Examples

### Native Evaluation with Local Checkpoint
```python
from evalscope.run import run_task
from evalscope.config import TaskConfig

task_cfg = TaskConfig(
    model='Qwen/Qwen2.5-0.5B-Instruct',
    datasets=['gsm8k', 'arc'],
    limit=10
)

run_task(task_cfg=task_cfg)
```
Sources: [docs/en/get_started/basic_usage.md:30-42]()

### API Model with LLM Judge
```python
import os
from evalscope.run import run_task
from evalscope.config import TaskConfig
from evalscope.constants import JudgeStrategy

task_cfg = TaskConfig(
    model='qwen2.5-7b-instruct',
    api_url='https://dashscope.aliyuncs.com/compatible-mode/v1',
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    eval_type='openai_api',
    datasets=['chinese_simpleqa'],
    judge_strategy=JudgeStrategy.AUTO,
    judge_model_args={
        'model_id': 'qwen2.5-72b-instruct',
        'api_url': 'https://dashscope.aliyuncs.com/compatible-mode/v1',
        'api_key': os.getenv('DASHSCOPE_API_KEY'),
    }
)

run_task(task_cfg=task_cfg)
```
Sources: [docs/en/get_started/basic_usage.md:199-213]()

---

## Output Structure Management

The `run_task` function orchestrates the creation of a unified output directory via `setup_work_directory` [evalscope/run.py:63-89]().

| Backend | Directory Logic |
|---------|-----------------|
| **Native** | Uses a timestamped subfolder in `work_dir` (default `./outputs`) unless `no_timestamp` is True or `use_cache` is specified [evalscope/run.py:68-72, 74](). |
| **OpenCompass** | Injects `time_str` into the `eval_config` for external framework synchronization [evalscope/run.py:77-78](). |
| **RAGEval** | Configures `output_folder` (for MTEB) or `output_dir` (for CLIP) within the `eval_config` [evalscope/run.py:81-88](). |

Sources: [evalscope/run.py:63-89](), [evalscope/constants.py:10]()

---

# Page: TaskConfig Class

# TaskConfig Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)

</details>



The `TaskConfig` class is the central configuration object for all evaluation tasks in EvalScope. It encapsulates all parameters needed to define model loading, dataset selection, generation settings, and evaluation logic.

## Overview

The `TaskConfig` class is defined in [evalscope/config.py:114-411]() as a Pydantic-based dataclass. It provides type validation, default value initialization, and factory methods to instantiate configurations from Python dictionaries, YAML/JSON files, or command-line arguments.

### TaskConfig in the Evaluation Pipeline

The diagram below illustrates how `TaskConfig` is initialized from various input sources and then consumed by the evaluation orchestration logic.

```mermaid
graph TD
    subgraph "Input Space (Natural Language / User Input)"
        dict_in["Python dict"]
        yaml_in["YAML file"]
        json_in["JSON file"]
        cli_in["CLI args (argparse)"]
    end
    
    subgraph "Code Entity Space (Configuration Layer)"
        from_dict["TaskConfig.from_dict()"]
        from_yaml["TaskConfig.from_yaml()"]
        from_json["TaskConfig.from_json()"]
        from_args["TaskConfig.from_args()"]
        TaskConfig["TaskConfig Instance"]
    end
    
    subgraph "Internal Logic (Initialization)"
        post_init["__post_init__()"]
        init_model["_init_model_and_id()"]
        init_data["_init_eval_data_config()"]
        init_gen["_init_default_generation_config()"]
        init_sandbox["_init_default_sandbox_config()"]
    end
    
    subgraph "Execution Layer"
        run_task["run_task()"]
        evaluator["DefaultEvaluator"]
    end
    
    dict_in --> from_dict
    yaml_in --> from_yaml
    json_in --> from_json
    cli_in --> from_args
    
    from_dict --> TaskConfig
    from_yaml --> TaskConfig
    from_json --> TaskConfig
    from_args --> TaskConfig
    
    TaskConfig --> post_init
    post_init --> init_model
    post_init --> init_data
    post_init --> init_gen
    post_init --> init_sandbox
    
    init_sandbox --> run_task
    run_task --> evaluator
```

Sources: [evalscope/config.py:114-156](), [evalscope/config.py:302-309]()

## TaskConfig Class Structure

The `TaskConfig` class inherits from `BaseArgument` [evalscope/utils/argument_utils.py:20-22](), which provides the serialization and deserialization logic.

```mermaid
classDiagram
    class BaseArgument {
        +from_dict(data: dict) TaskConfig
        +from_yaml(path: str) TaskConfig
        +from_json(path: str) TaskConfig
        +from_args(args: Namespace) TaskConfig
    }
    
    class TaskConfig {
        +model: Union[str, Model, ModelAPI]
        +model_id: str
        +model_args: dict
        +datasets: List[str]
        +dataset_args: dict
        +generation_config: GenerateConfig
        +eval_type: str
        +eval_backend: str
        +eval_batch_size: int
        +work_dir: str
        +use_cache: str
        +agent_config: AgentConfigUnion
        +sandbox: SandboxTaskConfig
        +__post_init__()
        +to_dict() dict
        +dump_yaml(output_dir: str)
    }
    
    BaseArgument <|-- TaskConfig
```

Sources: [evalscope/config.py:114-411](), [evalscope/utils/argument_utils.py:20-22]()

## Configuration Parameters Reference

### Model Configuration
Parameters for loading and identifying the model.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `model` | `Union[str, Model, ModelAPI]` | `None` | The model to be evaluated. Can be a string path, Model object, or ModelAPI object [evalscope/config.py:116-117](). |
| `model_id` | `str` | `None` | Unique identifier for the model. Auto-generated from model name if not provided [evalscope/config.py:119-120](). |
| `model_args` | `dict` | `{}` | Additional arguments to pass to the model during initialization (e.g., `revision`, `precision`) [evalscope/config.py:122-123](). |
| `model_task` | `str` | `text_generation` | The type of task the model performs [evalscope/config.py:125-126](). |
| `chat_template` | `str` | `None` | Chat template to use for formatting conversations with the model [evalscope/config.py:129-130](). |

### Dataset Configuration
Parameters for data loading and preprocessing.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `datasets` | `List[str]` | `[]` | List of dataset names to evaluate the model on [evalscope/config.py:133-134](). |
| `dataset_args` | `dict` | `{}` | Additional arguments to pass to datasets during loading [evalscope/config.py:136-137](). |
| `dataset_dir` | `str` | `DEFAULT_DATASET_CACHE_DIR` | Directory where datasets are cached locally [evalscope/config.py:139-140](). |
| `dataset_hub` | `str` | `HubType.MODELSCOPE` | Hub platform to download datasets from [evalscope/config.py:142-143](). |
| `limit` | `Union[int, float]` | `None` | Maximum number of samples to evaluate (count or fraction) [evalscope/config.py:165-167](). |
| `repeats` | `int` | `1` | Number of times to repeat the dataset items for k-metrics evaluation [evalscope/config.py:145-146](). |

### Evaluation & Generation Configuration
Parameters controlling the execution and model output.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `eval_type` | `str` | `None` | Evaluation backend type (e.g., `llm_ckpt`, `openai_api`, `litellm`) [evalscope/config.py:153-157](). |
| `eval_backend` | `str` | `EvalBackend.NATIVE` | Backend framework to use for evaluation [evalscope/config.py:159-160](). |
| `eval_batch_size` | `int` | `1` | Batch size / concurrency for inference, judging, and sandbox [evalscope/config.py:168-174](). |
| `generation_config` | `Union[Dict, GenerateConfig]` | `{}` | Configuration parameters for text/image generation [evalscope/config.py:149-150](). |
| `judge_strategy` | `str` | `JudgeStrategy.AUTO` | The judge strategy (e.g., `auto`, `llm`, `rule`) [evalscope/config.py:233-234](). |
| `judge_model_args` | `dict` | `{}` | Configuration for the judge model [evalscope/config.py:236-237](). |

### Runtime & Cache Configuration
Parameters for output management and debugging.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `work_dir` | `str` | `DEFAULT_WORK_DIR` | Root directory for evaluation outputs [evalscope/config.py:185-187](). |
| `use_cache` | `str` | `None` | Path to a previous output directory to resume from [evalscope/config.py:177-179](). |
| `rerun_review` | `bool` | `False` | Force re-running the review step while reusing prediction cache [evalscope/config.py:181-183](). |
| `debug` | `bool` | `False` | Enable debug mode [evalscope/config.py:202-203](). |
| `ignore_errors` | `bool` | `False` | Whether to ignore errors during evaluation [evalscope/config.py:199-200](). |
| `collect_perf` | `bool` | `True` | Whether to collect performance metrics during evaluation [evalscope/config.py:242-243](). |

Sources: [evalscope/config.py:114-253](), [evalscope/constants.py:13-22]()

## Initialization Logic

When `TaskConfig` is instantiated, the `__post_init__` method [evalscope/config.py:302-309]() triggers internal initialization routines to ensure consistency.

### 1. Model and EvalType Detection
The `_init_model_and_id` method [evalscope/config.py:311-344]() auto-detects the evaluation mode:
- If `api_url` is provided in `model_args`, `eval_type` defaults to `openai_api` [evalscope/config.py:321-322]().
- If `model` is a local path or ModelScope ID, `eval_type` defaults to `llm_ckpt` [evalscope/config.py:326-328]().
- If no model is provided, it defaults to `mock_llm` [evalscope/config.py:330-332]().

### 2. Default Generation Config
The `_init_default_generation_config` method [evalscope/config.py:350-411]() applies defaults based on the `eval_type` and `model_task`:
- **Checkpoint (local):** Uses `DEFAULT_TEXT_GEN_CHECKPOINT_CONFIG` (e.g., `max_tokens: 2048`, `do_sample: False`) [evalscope/config.py:62-69]().
- **Service (API):** Uses `DEFAULT_TEXT_GEN_SERVICE_CONFIG` (e.g., `temperature: 0.0`) [evalscope/config.py:71-73]().
- **Image Generation:** Uses `DEFAULT_IMAGE_GEN_CONFIG` (e.g., `height: 1024`, `width: 1024`) [evalscope/config.py:55-60]().

### 3. Sandbox Configuration
The `_init_default_sandbox_config` method [evalscope/config.py:423-431]() initializes the `SandboxTaskConfig` object [evalscope/config.py:81-111](). It folds legacy fields like `use_sandbox` and `sandbox_type` into the unified `sandbox` attribute.

Sources: [evalscope/config.py:302-431]()

## Key Methods

### to_dict()
Converts the configuration to a dictionary while sanitizing sensitive information. It automatically wraps `api_key` values in `SecretStr` [evalscope/config.py:448-463]().

### dump_yaml()
Serializes the current configuration to a YAML file in the specified output directory. The filename includes a unique hash generated via `gen_hash` to avoid collisions [evalscope/config.py:438-446]().

### update()
Allows merging parameters from another `TaskConfig` instance or a dictionary into the current instance [evalscope/config.py:433-436]().

Sources: [evalscope/config.py:433-463](), [evalscope/utils/io_utils.py:25]()

## Usage Examples

### Python API Instantiation
```python
from evalscope.config import TaskConfig
from evalscope.run import run_task

# 1. Direct instantiation
config = TaskConfig(
    model='Qwen/Qwen2.5-0.5B-Instruct',
    datasets=['gsm8k'],
    limit=10,
    generation_config={'temperature': 0.7, 'max_tokens': 512}
)

# 2. From dictionary
config_dict = {
    'model': 'qwen2.5',
    'api_url': 'http://127.0.0.1:8000/v1',
    'eval_type': 'openai_api',
    'datasets': ['arc']
}
config = TaskConfig.from_dict(config_dict)

run_task(task_cfg=config)
```

Sources: [docs/en/get_started/parameters.md:120-141](), [evalscope/config.py:114-150]()

### YAML Configuration Example
```yaml
model: Qwen/Qwen2.5-0.5B-Instruct
datasets:
  - gsm8k
  - arc
limit: 5
dataset_args:
  gsm8k:
    few_shot_num: 4
    few_shot_random: false
generation_config:
  do_sample: true
  temperature: 0.5
eval_batch_size: 8
```

Sources: [docs/en/get_started/parameters.md:120-141]()

---

# Page: DataAdapter Class

# DataAdapter Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/benchmarks/trivia_qa.md](docs/en/benchmarks/trivia_qa.md)
- [docs/zh/benchmarks/trivia_qa.md](docs/zh/benchmarks/trivia_qa.md)
- [evalscope/api/benchmark/adapters/default_data_adapter.py](evalscope/api/benchmark/adapters/default_data_adapter.py)
- [evalscope/api/benchmark/benchmark.py](evalscope/api/benchmark/benchmark.py)

</details>



The `DataAdapter` class is the foundational abstraction for implementing evaluation benchmarks in EvalScope. It defines the contract that all benchmark adapters must follow to transform raw dataset records into standardized evaluation samples, execute model inference, calculate metrics, and generate reports.

This document covers:
- The `DataAdapter` abstract base interface and its core methods.
- The adapter class hierarchy and specialization for different modalities.
- Core data structures (`Sample`, `Score`, `TaskState`).
- Implementation patterns for custom benchmarks.

---

## DataAdapter Class Hierarchy

The `DataAdapter` hierarchy provides specialized base classes to handle common evaluation paradigms like multiple-choice questions, multimodal inputs, and code execution. It utilizes a mixin architecture to provide optional capabilities like LLM-as-a-Judge or Sandboxed execution.

**Natural Language Space to Code Entity Space Mapping**

| System Concept | Code Entity | File Path |
| :--- | :--- | :--- |
| **Base Interface** | `DataAdapter` | [evalscope/api/benchmark/benchmark.py:24-28]() |
| **Standard Text Adapter** | `DefaultDataAdapter` | [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44]() |
| **Multimodal Adapter** | `VisionLanguageAdapter` | [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-11]() |
| **Multiple Choice** | `MultiChoiceAdapter` | [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-107]() |
| **Code Execution Mixin** | `SandboxMixin` | [evalscope/api/benchmark/benchmark.py:24-24]() |
| **LLM Judge Mixin** | `LLMJudgeMixin` | [evalscope/api/benchmark/benchmark.py:24-24]() |

**Class Relationship Diagram**

```mermaid
graph TB
    subgraph "Base Interfaces"
        ["ABC"]
        ["LLMJudgeMixin"]
        ["SandboxMixin"]
        DataAdapter["DataAdapter (Abstract)"]
    end

    ["ABC"] --> DataAdapter
    ["LLMJudgeMixin"] --> DataAdapter
    ["SandboxMixin"] --> DataAdapter

    subgraph "Specialized Base Adapters"
        DefaultDataAdapter["DefaultDataAdapter"]
        VisionLanguageAdapter["VisionLanguageAdapter"]
        MultiChoiceAdapter["MultiChoiceAdapter"]
    end

    DataAdapter --> DefaultDataAdapter
    DefaultDataAdapter --> VisionLanguageAdapter
    DefaultDataAdapter --> MultiChoiceAdapter

    subgraph "Concrete Benchmark Implementations"
        ToolBenchAdapter["ToolBenchAdapter"]
        MMMUPROAdapter["MMMUPROAdapter"]
    end

    DefaultDataAdapter --> ToolBenchAdapter
    VisionLanguageAdapter --> MMMUPROAdapter
    MultiChoiceAdapter --> MMMUPROAdapter
```
**Sources:** [evalscope/api/benchmark/benchmark.py:24-28](), [evalscope/api/benchmark/adapters/default_data_adapter.py:22-44](), [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-11](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-107]()

---

## Abstract Methods

The `DataAdapter` class defines the following abstract methods that orchestrate the evaluation lifecycle.

### Interface Definition

| Method | Purpose | Source |
| :--- | :--- | :--- |
| `load_dataset()` | Load and prepare the benchmark dataset from disk or hub. | [evalscope/api/benchmark/benchmark.py:77-78]() |
| `run_inference()` | Execute model inference on a single sample and return state. | [evalscope/api/benchmark/benchmark.py:81-82]() |
| `calculate_metrics()` | Score the model's prediction against the reference answer. | [evalscope/api/benchmark/benchmark.py:85-86]() |
| `batch_calculate_metrics()` | Batch process metrics for performance optimization. | [evalscope/api/benchmark/benchmark.py:89-92]() |
| `aggregate_scores()` | Aggregate sample-level scores into metric summaries. | [evalscope/api/benchmark/benchmark.py:95-96]() |
| `generate_report()` | Generate final evaluation report with all metrics. | [evalscope/api/benchmark/benchmark.py:99-103]() |

**Sources:** [evalscope/api/benchmark/benchmark.py:72-108]()

---

## Core Data Flow and Structures

The evaluation pipeline moves data through standardized containers. The `DataAdapter` is responsible for the transformations between these stages.

**Natural Language Space to Code Entity Space Mapping**

| Pipeline Stage | Code Entity | File Path |
| :--- | :--- | :--- |
| **Input Record** | `Dict[str, Any]` | [evalscope/api/benchmark/adapters/default_data_adapter.py:164-164]() |
| **Standardized Sample** | `Sample` | [evalscope/api/dataset/dataset.py:13-13]() |
| **Execution State** | `TaskState` | [evalscope/api/evaluator/state.py:13-13]() |
| **Raw Model Result** | `ModelOutput` | [evalscope/api/model/model.py:12-12]() |
| **Sample Score** | `SampleScore` | [evalscope/api/metric/metric.py:11-11]() |
| **Aggregated Result** | `AggScore` | [evalscope/api/metric/metric.py:11-11]() |

**Data Transformation Pipeline**

```mermaid
graph LR
    subgraph "Data Loading Phase"
        Record["Raw Record (Dict)"]
        Sample["Sample Class"]
    end

    subgraph "Inference Phase"
        TaskState["TaskState Class"]
        ModelOutput["ModelOutput Class"]
    end

    subgraph "Scoring Phase"
        Score["Score Class"]
        SampleScore["SampleScore Class"]
        AggScore["AggScore Class"]
    end

    Record -- "record_to_sample()" --> Sample
    Sample -- "model.generate()" --> ModelOutput
    ModelOutput --> TaskState
    TaskState -- "calculate_metrics()" --> Score
    Score --> SampleScore
    SampleScore -- "aggregate_scores()" --> AggScore
```
**Sources:** [evalscope/api/benchmark/adapters/default_data_adapter.py:51-68](), [evalscope/api/benchmark/benchmark.py:8-14](), [evalscope/api/dataset/dataset.py:13-13](), [evalscope/api/evaluator/state.py:13-13](), [evalscope/api/model/model.py:12-12](), [evalscope/api/metric/metric.py:11-11]()

---

## Implementation Details: DefaultDataAdapter

The `DefaultDataAdapter` provides a robust implementation of the loading and processing pipeline, supporting both local and remote datasets.

### Data Loading Flow
1. **Source Selection**: Checks if `dataset_id` is a local path or a remote hub ID. [evalscope/api/benchmark/adapters/default_data_adapter.py:76-82]()
2. **DataLoader Invocation**: Uses `RemoteDataLoader` or `LocalDataLoader` based on the hub type. [evalscope/api/benchmark/adapters/default_data_adapter.py:89-117]()
3. **Few-shot Preparation**: Loads additional samples if `few_shot_num > 0`. [evalscope/api/benchmark/adapters/default_data_adapter.py:122-124]()
4. **Post-processing**: Applies prompt templates and formats inputs into `ChatMessage` objects. [evalscope/api/benchmark/adapters/default_data_adapter.py:126-135]()

**Sources:** [evalscope/api/benchmark/adapters/default_data_adapter.py:51-158](), [evalscope/api/dataset/dataset.py:13-13]()

---

## Specialized Adapter Features

### Multimodal Processing (`VisionLanguageAdapter`)
The `VisionLanguageAdapter` handles the complexities of vision-language models, including image compression and placeholder parsing.

- **Image Compression**: Automatically compresses images exceeding `max_image_bytes` before base64 encoding to avoid payload size errors. [evalscope/api/benchmark/adapters/vision_language_adapter.py:35-43]()
- **Placeholder Parsing**: Replaces tags like `<image 1>` or `<video 2>` in text with actual `ContentImage` or `ContentVideo` objects. [evalscope/api/benchmark/adapters/vision_language_adapter.py:71-96]()

### Multiple Choice Logic (`MultiChoiceAdapter`)
Specialized for benchmarks like MMMU-PRO or MMLU, it provides standard logic for choice formatting and answer extraction.

- **Choice Mapping**: Maps choice indices to letters (A, B, C...). [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:130-130]()
- **Formatting**: Integrates with `MultipleChoiceTemplate` for single-answer or Chain-of-Thought (CoT) prompts. [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:96-96]()

**Sources:** [evalscope/api/benchmark/adapters/vision_language_adapter.py:10-18](), [evalscope/benchmarks/mmmu_pro/mmmu_pro_adapter.py:107-158]()

---

## Custom Adapter Example: ToolBench

The `ToolBenchAdapter` demonstrates how to implement a custom adapter for function calling evaluation, including specialized metric calculation.

```python
class ToolBenchAdapter(DefaultDataAdapter):
    def record_to_sample(self, record: Dict[str, Any]) -> Sample:
        # Transform raw messages into ChatMessage objects and handle role conversion
        messages = record['messages']
        processed_messages = []
        # ... logic to convert 'function' role to 'user' with JSON content ...
        return Sample(
            input=processed_messages,
            target='', 
            metadata={'target': record['target'], 'tools': record['tools']}
        )

    def match_score(self, original_prediction, filtered_prediction, reference, task_state) -> Score:
        # Retrieve metadata from task_state and call ToolBench-specific metrics
        doc = task_state.metadata
        data = {'target': doc['target'], 'predictions': filtered_prediction, 'tools': doc['tools']}
        metrics = calculate_metrics(data) # External utility call
        
        score = Score(extracted_prediction=filtered_prediction, prediction=original_prediction)
        score.value = metrics
        score.main_score_name = 'F1'
        return score
```
**Sources:** [evalscope/benchmarks/tool_bench/tool_bench_adapter.py:55-126]()

---

# Page: Best Practices and Examples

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

# Page: Evaluating Specific Models

# Evaluating Specific Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/best_practice/deepseek_r1_distill.md](docs/en/best_practice/deepseek_r1_distill.md)
- [docs/en/best_practice/eval_qwq.md](docs/en/best_practice/eval_qwq.md)
- [docs/en/best_practice/gpt_oss.md](docs/en/best_practice/gpt_oss.md)
- [docs/en/best_practice/qwen3.md](docs/en/best_practice/qwen3.md)
- [docs/en/best_practice/think_eval.md](docs/en/best_practice/think_eval.md)
- [docs/zh/best_practice/deepseek_r1_distill.md](docs/zh/best_practice/deepseek_r1_distill.md)
- [docs/zh/best_practice/eval_qwq.md](docs/zh/best_practice/eval_qwq.md)
- [docs/zh/best_practice/gpt_oss.md](docs/zh/best_practice/gpt_oss.md)
- [docs/zh/best_practice/images/DeepSeek-R1-Distill-Qwen-7B_math_500_metrics.png](docs/zh/best_practice/images/DeepSeek-R1-Distill-Qwen-7B_math_500_metrics.png)
- [docs/zh/best_practice/qwen3.md](docs/zh/best_practice/qwen3.md)
- [docs/zh/best_practice/qwen3_coder.md](docs/zh/best_practice/qwen3_coder.md)
- [docs/zh/best_practice/think_eval.md](docs/zh/best_practice/think_eval.md)
- [evalscope/third_party/thinkbench/eval.py](evalscope/third_party/thinkbench/eval.py)
- [evalscope/third_party/thinkbench/infer.py](evalscope/third_party/thinkbench/infer.py)
- [evalscope/third_party/thinkbench/tools/llm.py](evalscope/third_party/thinkbench/tools/llm.py)
- [examples/example_deepseek_distill_collection.py](examples/example_deepseek_distill_collection.py)
- [examples/example_qwen3_collection.py](examples/example_qwen3_collection.py)

</details>



This page provides technical details, best practices, and concrete examples for evaluating specific model families using EvalScope. It focuses on the implementation details for popular families like **Qwen**, **DeepSeek**, and **GPT-OSS**, demonstrating configuration patterns, optimization strategies, and benchmark recommendations.

---

## Overview of Model Family Evaluation

Evaluating specific model families requires understanding their unique architectural features (e.g., thinking modes in reasoning models) and their integration via different backends.

Title: Model Evaluation Data Flow Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["Evaluation Request"]
        ModelFamily["Model Family: Qwen, DeepSeek, GPT-OSS"]
        Capabilities["Capabilities: Reasoning, Coding, Knowledge"]
    end

    subgraph "Code Entity Space"
        TConfig["TaskConfig (dataclass)"]
        RTask["run_task (function)"]
        DAdapter["DataAdapter (registry)"]
        MBackend["Model Backend (OpenAI API / vLLM)"]
    end

    UserReq --> TConfig
    ModelFamily --> MBackend
    Capabilities --> DAdapter
    TConfig --> RTask
    RTask --> DAdapter
    RTask --> MBackend
```

**Sources**: [evalscope/api/evaluator.py:8-10](), [evalscope/api/registry.py:10-20](), [docs/en/best_practice/qwen3.md:3-15]()

---

## Qwen Model Family Evaluation

The Qwen family includes general-purpose LLMs, reasoning models (QwQ, Qwen3), and coding-specialized models (Qwen-Coder).

### Qwen3 and QwQ (Reasoning Models)

Qwen3 and QwQ models support a "thinking mode" which generates long chains of thought (CoT) before providing the final answer.

#### Implementation of Thinking Mode Filtering
When evaluating reasoning models, it is often necessary to filter out the `</think>` tag and preceding content to score only the final answer. This is handled via the `filters` parameter in `dataset_args`.

```python
from evalscope import TaskConfig, run_task

task_cfg = TaskConfig(
    model='Qwen/QwQ-32B',
    api_url='http://127.0.0.1:8801/v1/chat/completions',
    eval_type='openai_api',
    datasets=['math_500'],
    dataset_args={
        'math_500': {
            'filters': {'remove_until': '</think>'}  # Implementation of CoT filtering
        }
    },
    generation_config={
        'max_tokens': 32000, # Large limit for reasoning tokens
        'temperature': 0.6,
        'top_p': 0.95,
    }
)
run_task(task_cfg=task_cfg)
```

**Sources**: [docs/en/best_practice/eval_qwq.md:44-60](), [docs/en/best_practice/eval_qwq.md:120-123](), [examples/example_qwen3_collection.py:42-47](), [docs/zh/best_practice/qwen3.md:165-170]()

---

## DeepSeek and R1-Distill Models

DeepSeek-R1 and its distilled versions (e.g., DeepSeek-R1-Distill-Qwen) are primarily evaluated on reasoning capabilities using high-difficulty math and science benchmarks.

### Recommended Benchmark Suite for R1
Based on the R1 technical report, the following suite is recommended:
1. **MATH-500**: 500 challenging high school math problems [docs/zh/best_practice/deepseek_r1_distill.md:7]().
2. **GPQA-Diamond**: 198 master-level science multiple-choice questions [docs/zh/best_practice/deepseek_r1_distill.md:8]().
3. **AIME-2024**: 30 high-level competitive math problems [docs/zh/best_practice/deepseek_r1_distill.md:9]().

### Data Flow for R1 Evaluation
The following diagram describes the flow from a local vLLM/lmdeploy service to the evaluation report.

Title: DeepSeek-R1 Evaluation Sequence
```mermaid
sequenceDiagram
    participant CLI as "evalscope perf/eval"
    participant Srv as "vLLM / lmdeploy (Local)"
    participant Coll as "WeightedSampler"
    participant Adap as "DataCollectionAdapter"

    CLI->>Coll: Sample from DeepSeekDistill Schema
    Coll->>Adap: Generate outputs/deepseek_distill_test.jsonl
    CLI->>Srv: Parallel Requests (eval_batch_size=32)
    Srv-->>CLI: Long CoT Responses (>10k tokens)
    CLI->>Adap: calculate_metrics()
    Adap-->>CLI: Aggregated Scores (Pass@1)
```

**Sources**: [docs/zh/best_practice/deepseek_r1_distill.md:5-10](), [docs/zh/best_practice/deepseek_r1_distill.md:24-37](), [examples/example_deepseek_distill_collection.py:1-16](), [docs/en/best_practice/deepseek_r1_distill.md:23-38]()

---

## GPT-OSS Evaluation

For the OpenAI GPT-OSS family (e.g., `gpt-oss-120b`, `gpt-oss-20b`), EvalScope focuses on high-concurrency performance and math reasoning benchmarks like AIME2025.

### Configuration Example
For GPT-OSS, the `reasoning_effort` parameter can be passed in `generation_config` to control the model's internal reasoning level.

```python
task_cfg = TaskConfig(
    model='gpt-oss-20b',
    api_url='http://127.0.0.1:8801/v1',
    eval_type='openai_api',
    datasets=['aime25'],
    generation_config={
        'extra_body': {"reasoning_effort": "high"}
    },
    eval_batch_size=10,
)
```

**Sources**: [docs/zh/best_practice/gpt_oss.md:108-124](), [docs/en/best_practice/gpt_oss.md:108-124]()

---

## Technical Implementation: Thinking Efficiency

For reasoning models (QwQ, DeepSeek-R1), accuracy is not the only metric. EvalScope introduces **ThinkEval** (via the `EvalThink` class) to measure the trade-off between "Thinking" and "Correctness".

### Key Metrics and Implementation
The `EvalThink` class processes model outputs to calculate efficiency metrics by comparing the model's reasoning content against the gold answer using a judge model (e.g., `qwen-max`).

| Metric | Code Symbol | Description |
|--------|-------------|-------------|
| **Reasoning Tokens** | `reasoning_tokens` | Total tokens before the `</think>` tag [evalscope/third_party/thinkbench/eval.py:46](). |
| **First Correct Tokens** | `first_correct_tokens` | Tokens generated until the first identifiable correct answer [evalscope/third_party/thinkbench/eval.py:46](). |
| **Token Efficiency** | `token_efficiency` | Ratio of first correct tokens to total reasoning tokens [evalscope/third_party/thinkbench/eval.py:47](). |
| **Thought Num** | `thought_num` | Count of sub-thought blocks detected via keywords like "alternatively" [evalscope/third_party/thinkbench/eval.py:35-47](). |

### ThinkEval Logic
The `EvalThink` class uses the following key methods:
- `get_think_part`: Extracts content before `</think>` or the `reasoning_content` field [evalscope/third_party/thinkbench/eval.py:133-151]().
- `process_item`: Orchestrates the extraction of metrics for a single sample [evalscope/third_party/thinkbench/eval.py:157-163]().
- `request_url`: Communicates with a judge model to verify at which step the model first reached the correct answer [evalscope/third_party/thinkbench/tools/llm.py:6-30]().

Title: ThinkEval Internal Process
```mermaid
graph TD
    subgraph "ThinkEval Component"
        ET["EvalThink Class"]
        TP["get_think_part()"]
        JS["request_url (Judge)"]
        TC["cal_tokens()"]
    end

    RawData["Model Output (JSONL)"] --> TP
    TP --> TC
    RawData --> JS
    JS --> ET
    TC --> ET
    ET --> Metrics["Reasoning Tokens, Efficiency, Thought Num"]
```

**Sources**: [evalscope/third_party/thinkbench/eval.py:20-52](), [evalscope/third_party/thinkbench/eval.py:133-151](), [evalscope/third_party/thinkbench/tools/llm.py:6-30](), [docs/zh/best_practice/think_eval.md:86-105]()

---

## Summary of Recommended Benchmarks by Model Family

| Model Family | Primary Capability | Recommended Benchmarks | Key Config |
|--------------|-------------------|------------------------|------------|
| **Qwen3 / QwQ** | Reasoning | `math_500`, `aime24`, `gpqa_diamond` | `filters: {'remove_until': '</think>'}` |
| **DeepSeek-R1** | Reasoning | `math_500`, `aime24`, `gpqa_diamond` | `max_tokens: 30000` |
| **GPT-OSS** | Performance/Math | `aime25`, `perf` | `reasoning_effort: 'high'` |
| **Qwen-Coder** | Coding | `live_code_bench`, `bfcl_v3` | `subset_list: ['v5_v6']` |

**Sources**: [docs/en/best_practice/qwen3.md:125-143](), [docs/zh/best_practice/deepseek_r1_distill.md:5-10](), [docs/zh/best_practice/gpt_oss.md:108-124](), [docs/zh/best_practice/eval_qwq.md:107-123]()

---

# Page: Performance Optimization

# Performance Optimization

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



## Purpose and Scope

This document provides technical guidance for optimizing performance when using EvalScope for both **model evaluation** (`evalscope eval`) and **stress testing** (`evalscope perf`). It covers caching strategies, parallelization, resource management, and configuration tuning to achieve optimal throughput.

For general parameter reference, see [Command-Line Reference](#15) and [TaskConfig Class](#16.2). For performance testing basics, see [Performance Testing System](#6).

---

## Evaluation Performance Optimization

### Caching System

EvalScope implements a two-level caching system that significantly reduces evaluation time for repeated runs or partial re-evaluations by persisting model outputs and scoring results.

**Cache Architecture:**

```mermaid
graph TB
    subgraph "Cache Structure [evalscope/evaluator/evaluator.py]"
        WorkDir["work_dir/<br/>timestamp/"]
        WorkDir --> PredCache["predictions/<br/>model_id/benchmark/"]
        WorkDir --> ReviewCache["reviews/<br/>model_id/benchmark/"]
        
        PredCache --> PredFile["subset.jsonl"]
        ReviewCache --> ReviewFile["subset.jsonl"]
    end
    
    subgraph "Evaluation Flow with Caching [DefaultEvaluator]"
        Start["Start Evaluation"]
        Start --> CheckUseCache{"TaskConfig.use_cache<br/>set?"}
        
        CheckUseCache -->|Yes| FilterPred["CacheManager.<br/>filter_prediction_cache"]
        CheckUseCache -->|No| RunPred["Run all<br/>predictions"]
        
        FilterPred --> PredCached["Load cached<br/>predictions"]
        FilterPred --> PredRemaining["Identify<br/>remaining samples"]
        
        PredRemaining --> RunPred
        RunPred --> SavePred["CacheManager.<br/>save_prediction_cache"]
        
        SavePred --> CheckRerun{"TaskConfig.rerun_review?"}
        CheckRerun -->|Yes| DeleteReview["CacheManager.<br/>delete_review_cache"]
        CheckRerun -->|No| FilterReview["CacheManager.<br/>filter_review_cache"]
        
        FilterReview --> ReviewCached["Load cached<br/>reviews"]
        FilterReview --> ReviewRemaining["Identify<br/>remaining reviews"]
        
        DeleteReview --> RunReview["Run all<br/>reviews"]
        ReviewRemaining --> RunReview
        RunReview --> SaveReview["CacheManager.<br/>save_review_cache"]
    end
    
    SavePred -.-> PredFile
    SaveReview -.-> ReviewFile
    PredCached -.-> PredFile
    ReviewCached -.-> ReviewFile
```

**Optimization Strategies:**

| Strategy | Configuration | Use Case | Performance Gain |
|----------|--------------|----------|------------------|
| **Full cache reuse** | `--use-cache outputs/20241210_194434` | Re-run evaluation with different aggregation | ~100% (skips inference) |
| **Prediction cache only** | `--use-cache <path> --rerun-review` | Re-score with different metrics/judge | Skip model inference phase |
| **Incremental evaluation** | `--use-cache <path> --limit 1000` | Evaluate more samples on existing run | Reuse existing results |
| **No caching** | `--use-cache None` (default) | First evaluation or full re-evaluation | Baseline performance |

**Implementation Details:**

The `DefaultEvaluator` class [evalscope/evaluator/evaluator.py:89-105]() manages the evaluation lifecycle. It initializes a `CacheManager` [evalscope/evaluator/evaluator.py:131-135]() to handle persistence. The `use_cache` parameter in `TaskConfig` determines if existing results are loaded [evalscope/config.py:177-180]().

**Sources:** [evalscope/evaluator/evaluator.py:127-146](), [evalscope/config.py:177-184](), [docs/en/get_started/parameters.md:151-161]()

---

### Parallel Processing Configuration

EvalScope uses a unified work pool to handle all dataset subsets concurrently, ensuring that slow samples in one subset do not block progress in others.

**Parallelization Architecture:**

```mermaid
graph LR
    subgraph "Unified Work Pool [evalscope/evaluator/evaluator.py]"
        Dataset["Dataset<br/>Subsets"]
        Dataset --> Flatten["DefaultEvaluator.<br/>_collect_work_items"]
        Flatten --> WorkPool["_WorkItem Pool"]
        
        WorkPool --> ThreadPool["run_in_threads_with_progress"]
        
        ThreadPool --> W1["Worker 1<br/>_predict_and_review_sample"]
        ThreadPool --> W2["Worker 2<br/>_predict_and_review_sample"]
        ThreadPool --> W3["Worker N<br/>_predict_and_review_sample"]
        
        W1 --> Model["Model<br/>Inference"]
        W2 --> Model
        W3 --> Model
        
        Model --> AtomicSave["Atomic Persistence<br/>per sample"]
    end
```

**Optimal Configuration:**

| Parameter | Purpose | Recommended Value | Notes |
|-----------|---------|-------------------|-------|
| `eval_batch_size` | Global parallelism | **GPU count × 2-4** for local models<br/>**8-16** for API services | Applied to inference, judge review, and sandbox pools [evalscope/config.py:168-175]() |
| `repeats` | Metric repetition | **1** (default) | Set >1 for `pass@k` or `vote@k` [evalscope/config.py:145-146]() |

**Implementation:**

The `DefaultEvaluator` flattens all subsets into a single `_WorkItem` list [evalscope/evaluator/evaluator.py:37-60](). It then executes them using `run_in_threads_with_progress` [evalscope/evaluator/evaluator.py:179](), which uses a `ThreadPoolExecutor` [evalscope/utils/function_utils.py:5]().

**Sources:** [evalscope/evaluator/evaluator.py:147-183](), [evalscope/config.py:168-175](), [docs/en/get_started/parameters.md:154-157]()

---

### Batch Scoring Optimization

For metrics that benefit from batch computation (e.g., BERTScore), the `BatchReviewer` handles sample windowing to optimize GPU/CPU utilization.

**Configuration:**

Batch scoring is managed by the `BatchReviewer` [evalscope/evaluator/evaluator.py:138-142](). It processes samples in windows defined by `eval_batch_size` [evalscope/config.py:168-175]().

**Sources:** [evalscope/evaluator/evaluator.py:138-142](), [evalscope/config.py:168-175]()

---

## Sandbox Performance Optimization

When evaluating code benchmarks (e.g., HumanEval), EvalScope uses a sandbox worker pool to execute generated code safely and concurrently.

**Sandbox Pool Architecture:**

```mermaid
graph TB
    subgraph "Sandbox Subsystem [evalscope/config.py]"
        SBC["SandboxTaskConfig"]
        SBC --> PoolSize["pool_size<br/>(Defaults to eval_batch_size)"]
    end

    subgraph "Service Management [evalscope/api/sandbox/service.py]"
        SS["SandboxService"]
        SS --> Ctor["_construct_manager"]
        Ctor --> Mng["ms_enclave.Manager"]
    end

    PoolSize --> SS
```

**Optimization Strategies:**

- **Pool Sizing**: Ensure `pool_size` matches your CPU core availability for Docker-based execution [evalscope/config.py:109-111]().
- **Image Pre-building**: Use `ensure_docker_image_built` to avoid cold-start delays during the evaluation run [evalscope/api/sandbox/config_builder.py:19]().
- **Engine Selection**: Choose `volcengine` for remote high-performance execution if local resources are constrained [evalscope/config.py:96-98]().

**Sources:** [evalscope/config.py:81-113](), [evalscope/api/sandbox/service.py:32-39](), [evalscope/api/sandbox/config_builder.py:15-23]()

---

## Performance Monitoring and Progress Tracking

Monitoring is crucial for identifying bottlenecks. EvalScope provides real-time progress tracking and performance collection.

**Progress Tracking Flow:**

```mermaid
graph LR
    subgraph "Tracking System [evalscope/utils/tqdm_utils/progress_tracker.py]"
        PT["ProgressTracker"]
        PT --> Write["_write (JSON)"]
        Write --> Disk["progress.json"]
    end

    subgraph "Execution Context [evalscope/run.py]"
        RT["run_task"]
        RT --> MT["make_tracker"]
        MT --> PT
    end
```

**Tuning Parameters:**

| Parameter | Purpose | Default | Optimization |
|-----------|---------|---------|--------------|
| `enable_progress_tracker` | Write progress to JSON | False | Enable for long-running jobs to monitor via dashboard [evalscope/config.py:192-193]() |
| `collect_perf` | Collect TTFT/Latency | True | Disable if performance overhead is a concern [evalscope/arguments.py:106]() |

**Sources:** [evalscope/utils/tqdm_utils/progress_tracker.py:14-41](), [evalscope/run.py:163-168](), [evalscope/config.py:192-193]()

---

## Summary: Quick Reference

**Evaluation Optimization Checklist:**

- [ ] **Reuse results**: Set `use_cache` to the previous output directory path [evalscope/config.py:177-180]().
- [ ] **Scale concurrency**: Increase `eval_batch_size` for API or multi-GPU setups [evalscope/config.py:168-175]().
- [ ] **Limit scope**: Use `limit` (int or float) to evaluate a subset of data during initial testing [evalscope/config.py:165-167]().
- [ ] **Optimize Sandbox**: Set `sandbox.pool_size` explicitly if different from inference batch size [evalscope/config.py:109-111]().

**Sources:** [evalscope/config.py:81-193](), [evalscope/evaluator/evaluator.py:147-183]()

---

# Page: Swift Integration

# Swift Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [evalscope/backend/vlm_eval_kit/backend_manager.py](evalscope/backend/vlm_eval_kit/backend_manager.py)
- [examples/example_eval_swift_openai_api.py](examples/example_eval_swift_openai_api.py)
- [examples/example_eval_vlm_local.py](examples/example_eval_vlm_local.py)
- [examples/example_eval_vlm_swift.py](examples/example_eval_vlm_swift.py)
- [examples/tasks/eval_vlm_local.yaml](examples/tasks/eval_vlm_local.yaml)
- [examples/tasks/eval_vlm_swift.yaml](examples/tasks/eval_vlm_swift.yaml)
- [requirements/dev.txt](requirements/dev.txt)
- [setup.py](setup.py)
- [tests/swift/test_run_swift_eval.py](tests/swift/test_run_swift_eval.py)
- [tests/swift/test_run_swift_vlm_eval.py](tests/swift/test_run_swift_vlm_eval.py)
- [tests/swift/test_run_swift_vlm_jugde_eval.py](tests/swift/test_run_swift_vlm_jugde_eval.py)
- [tests/test_run_all.py](tests/test_run_all.py)
- [tests/vlm/test_vlmeval.py](tests/vlm/test_vlmeval.py)

</details>



## Purpose and Scope

This document describes how to integrate EvalScope with Swift, a model deployment and inference framework, for efficient local model serving and evaluation. Swift enables rapid deployment of large language models (LLMs) and vision-language models (VLMs) with optimized inference performance and OpenAI-compatible API endpoints. These services can be evaluated using EvalScope's evaluation backends (OpenCompass, VLMEvalKit) and performance testing system.

## Swift and EvalScope Workflow Overview

Swift serves as an inference engine that deploys models locally or as API services, while EvalScope connects to these services to perform capability evaluation and performance benchmarking. The integration typically utilizes the OpenAI-compatible API layer provided by Swift.

### System Architecture and Data Flow

The following diagram illustrates the relationship between Swift deployment and EvalScope evaluation components.

**Swift-EvalScope Integration Data Flow**

```mermaid
graph TB
    subgraph "Model Deployment (Swift)"
        ModelFiles["Model Files<br/>(ModelScope/HuggingFace)"]
        SwiftDeploy["'swift deploy' command"]
        SwiftAPI["OpenAI-Compatible API<br/>http://localhost:port/v1"]
    end
    
    subgraph "EvalScope Evaluation Layer"
        TaskCfg["task_cfg (dict/YAML)"]
        RunTask["run_task() function"]
        BackendMgr["BackendManager<br/>(OpenCompass/VLMEvalKit)"]
    end
    
    subgraph "Outputs"
        CapabilityResults["Capability Metrics<br/>(Accuracy, etc.)"]
        PerfMetrics["Performance Metrics<br/>(TTFT, TPS, TPOT)"]
    end
    
    ModelFiles --> SwiftDeploy
    SwiftDeploy --> SwiftAPI
    
    SwiftAPI -- "openai_api_base" --> TaskCfg
    TaskCfg --> RunTask
    RunTask --> BackendMgr
    BackendMgr -- "REST POST" --> SwiftAPI
    
    BackendMgr --> CapabilityResults
    SwiftAPI -- "evalscope perf" --> PerfMetrics
```

**Sources:** [examples/example_eval_vlm_swift.py:10-12](), [evalscope/backend/vlm_eval_kit/backend_manager.py:123-140](), [examples/example_eval_swift_openai_api.py:30-36]()

## Swift Deployment for Evaluation

### Local Swift Service Deployment

Swift allows you to deploy models locally with optimized inference performance. The deployment creates an OpenAI-compatible API endpoint that EvalScope can connect to for evaluation.

**Typical Swift Deployment Pattern:**

```bash
# Start Swift service with a model
swift deploy --model_type qwen2-1_5b-instruct
```

**Sources:** [examples/example_eval_swift_openai_api.py:12-12]()

## Capability Evaluation with Swift

EvalScope supports evaluating Swift-deployed models using various backends. The most common are `OpenCompass` for text models and `VLMEvalKit` for multimodal models.

### Text Model Evaluation (OpenCompass Backend)

To evaluate a text model served by Swift, configure the `eval_backend` as `OpenCompass` and provide the `openai_api_base`. The `path` attribute in the configuration should align with the model name used in the deployment.

```python
from evalscope.run import run_task

task_cfg = {
    'eval_backend': 'OpenCompass',
    'eval_config': {
        'datasets': ['gsm8k', 'ARC_c'],
        'models': [
            {
                'path': 'Qwen2.5-7B-Instruct',  # Served model id
                'openai_api_base': 'http://127.0.0.1:8000/v1/chat/completions',
                'is_chat': True,
                'batch_size': 16,
            },
        ],
        'work_dir': 'outputs',
        'limit': 10,
    },
}

run_task(task_cfg=task_cfg)
```

**Sources:** [examples/example_eval_swift_openai_api.py:46-63](), [examples/example_eval_swift_openai_api.py:72-72]()

### Multimodal Evaluation (VLMEvalKit Backend)

For VLMs, use the `VLMEvalKit` backend. The configuration requires setting the model `name` to `CustomAPIModel` to trigger the API-based evaluation logic in `VLMEvalKitBackendManager`.

**Configuration Example (YAML):**

```yaml
eval_backend: VLMEvalKit
work_dir: outputs
eval_config:
  model:
    - type: internvl2-8b   # model id of the model
      name: CustomAPIModel # Don't change, must be CustomAPIModel for deploy evaluation
      api_base: http://localhost:8801/v1/chat/completions # deployed model api
      key: EMPTY
      temperature: 0.0
  data:
    - MME
  mode: all
  limit: 2
  reuse: true
  nproc: 1
  judge: exact_matching
```

**Sources:** [examples/tasks/eval_vlm_swift.yaml:1-31](), [evalscope/backend/vlm_eval_kit/backend_manager.py:65-75]()

## Implementation Details: VLMEvalKit Backend Manager

The `VLMEvalKitBackendManager` class handles the translation of EvalScope configurations into commands or function calls compatible with the VLM Evaluation Kit.

| Method | Role |
|:---|:---|
| `__init__` | Initializes `VLMEvalArguments` and validates model/dataset availability against supported lists. [evalscope/backend/vlm_eval_kit/backend_manager.py:26-42]() |
| `_check_valid` | Specifically handles `CustomAPIModel` logic, mapping the API configuration to internal VLM types and normalizing model strings (replacing dots/colons). [evalscope/backend/vlm_eval_kit/backend_manager.py:43-84]() |
| `get_cmd` | Generates the shell command for running `python -m vlmeval` with appropriate flags like `--model`, `--data`, `--work-dir`, and `--judge`. [evalscope/backend/vlm_eval_kit/backend_manager.py:123-140]() |
| `run` | Executes the evaluation either via `subprocess` (CMD mode) or direct function call to `vlmeval.run.run_task` (FUNCTION mode). [evalscope/backend/vlm_eval_kit/backend_manager.py:142-160]() |

### Sequence Diagram: API Evaluation Execution

This diagram shows the interaction between the `BackendManager` and the deployed Swift service.

```mermaid
sequenceDiagram
    participant User
    participant RT as run_task() [evalscope/run.py]
    participant BM as VLMEvalKitBackendManager [evalscope/backend/vlm_eval_kit/backend_manager.py]
    participant Swift as Swift API Service [http://localhost:8801/v1]
    
    User->>RT: task_cfg (CustomAPIModel)
    RT->>BM: __init__(config)
    BM->>BM: _check_valid()
    Note over BM: Normalizes model type<br/>Sets up partial function for API
    RT->>BM: run(mode=FUNCTION)
    BM->>Swift: POST /v1/chat/completions (Inference)
    Swift-->>BM: JSON Response
    BM->>BM: Calculate Metrics (e.g. exact_matching)
    BM-->>User: Result Summary
```

**Sources:** [evalscope/backend/vlm_eval_kit/backend_manager.py:142-160](), [examples/example_eval_vlm_swift.py:45-45](), [examples/tasks/eval_vlm_swift.yaml:31-31]()

## Performance Testing Swift Services

Swift-deployed models can be benchmarked using the `evalscope perf` command to measure throughput and latency. This is separate from capability evaluation and focuses on inference efficiency.

**Key Performance Metrics:**
* **TTFT**: Time to First Token.
* **TPOT**: Time Per Output Token.
* **TPS**: Tokens Per Second (Throughput).

**Sources:** [README.md:41-41](), [README.md:79-79]()

## Integration Checklist

When integrating a new Swift model for evaluation:

1.  **Deploy Model**: Use `swift deploy` with the desired `model_type`. [examples/example_eval_swift_openai_api.py:12-12]()
2.  **Verify Service**: Ensure the endpoint is reachable (e.g., `http://localhost:8000/v1/chat/completions`). [examples/example_eval_swift_openai_api.py:55-55]()
3.  **Select Backend**: Choose `OpenCompass` for text or `VLMEvalKit` for multimodal tasks. [examples/example_eval_swift_openai_api.py:47-47](), [examples/example_eval_vlm_swift.py:26-26]()
4.  **Configure `task_cfg`**:
    *   For text: Provide `path` and `openai_api_base`. [examples/example_eval_swift_openai_api.py:52-55]()
    *   For VLM: Set `name` to `CustomAPIModel` and provide `api_base` and `type`. [examples/tasks/eval_vlm_swift.yaml:5-7]()
5.  **Execute**: Call `run_task(task_cfg=task_cfg)`. [examples/example_eval_swift_openai_api.py:72-72]()

**Sources:** [examples/example_eval_swift_openai_api.py:46-72](), [examples/tasks/eval_vlm_swift.yaml:1-31]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [docs/en/benchmarks/deep_swe.md](docs/en/benchmarks/deep_swe.md)
- [docs/en/benchmarks/gdpval.md](docs/en/benchmarks/gdpval.md)
- [docs/en/benchmarks/locomo.md](docs/en/benchmarks/locomo.md)
- [docs/en/benchmarks/longmemeval.md](docs/en/benchmarks/longmemeval.md)
- [docs/en/benchmarks/mcp_atlas.md](docs/en/benchmarks/mcp_atlas.md)
- [docs/en/benchmarks/swe_bench_multilingual_agentic.md](docs/en/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/en/get_started/basic_usage.md](docs/en/get_started/basic_usage.md)
- [docs/en/get_started/parameters.md](docs/en/get_started/parameters.md)
- [docs/en/get_started/supported_dataset/agent.md](docs/en/get_started/supported_dataset/agent.md)
- [docs/en/third_party/swe_bench.md](docs/en/third_party/swe_bench.md)
- [docs/en/user_guides/stress_test/examples.md](docs/en/user_guides/stress_test/examples.md)
- [docs/en/user_guides/stress_test/parameters.md](docs/en/user_guides/stress_test/parameters.md)
- [docs/en/user_guides/stress_test/quick_start.md](docs/en/user_guides/stress_test/quick_start.md)
- [docs/zh/benchmarks/browsecomp.md](docs/zh/benchmarks/browsecomp.md)
- [docs/zh/benchmarks/deep_swe.md](docs/zh/benchmarks/deep_swe.md)
- [docs/zh/benchmarks/gdpval.md](docs/zh/benchmarks/gdpval.md)
- [docs/zh/benchmarks/mcp_atlas.md](docs/zh/benchmarks/mcp_atlas.md)
- [docs/zh/benchmarks/swe_bench_multilingual_agentic.md](docs/zh/benchmarks/swe_bench_multilingual_agentic.md)
- [docs/zh/get_started/basic_usage.md](docs/zh/get_started/basic_usage.md)
- [docs/zh/get_started/parameters.md](docs/zh/get_started/parameters.md)
- [docs/zh/get_started/supported_dataset/agent.md](docs/zh/get_started/supported_dataset/agent.md)
- [docs/zh/third_party/swe_bench.md](docs/zh/third_party/swe_bench.md)
- [docs/zh/user_guides/stress_test/examples.md](docs/zh/user_guides/stress_test/examples.md)
- [docs/zh/user_guides/stress_test/parameters.md](docs/zh/user_guides/stress_test/parameters.md)
- [docs/zh/user_guides/stress_test/quick_start.md](docs/zh/user_guides/stress_test/quick_start.md)
- [evalscope/agent/strategies/swe_bench/_observation.py](evalscope/agent/strategies/swe_bench/_observation.py)
- [evalscope/api/mixin/llm_judge_mixin.py](evalscope/api/mixin/llm_judge_mixin.py)
- [evalscope/api/model/generate_config.py](evalscope/api/model/generate_config.py)
- [evalscope/api/model/model.py](evalscope/api/model/model.py)
- [evalscope/api/model/model_output.py](evalscope/api/model/model_output.py)
- [evalscope/arguments.py](evalscope/arguments.py)
- [evalscope/benchmarks/_meta/deep_swe.json](evalscope/benchmarks/_meta/deep_swe.json)
- [evalscope/benchmarks/_meta/gdpval.json](evalscope/benchmarks/_meta/gdpval.json)
- [evalscope/benchmarks/_meta/mcp_atlas.json](evalscope/benchmarks/_meta/mcp_atlas.json)
- [evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json](evalscope/benchmarks/_meta/swe_bench_multilingual_agentic.json)
- [evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py](evalscope/benchmarks/bfcl/v4/bfcl_v4_adapter.py)
- [evalscope/benchmarks/claw_eval/claw_eval_adapter.py](evalscope/benchmarks/claw_eval/claw_eval_adapter.py)
- [evalscope/benchmarks/deep_swe/__init__.py](evalscope/benchmarks/deep_swe/__init__.py)
- [evalscope/benchmarks/deep_swe/deep_swe_adapter.py](evalscope/benchmarks/deep_swe/deep_swe_adapter.py)
- [evalscope/benchmarks/deep_swe/requirements.txt](evalscope/benchmarks/deep_swe/requirements.txt)
- [evalscope/benchmarks/deep_swe/utils.py](evalscope/benchmarks/deep_swe/utils.py)
- [evalscope/benchmarks/gdpval/gdpval_adapter.py](evalscope/benchmarks/gdpval/gdpval_adapter.py)
- [evalscope/benchmarks/mcp_atlas/metadata.py](evalscope/benchmarks/mcp_atlas/metadata.py)
- [evalscope/benchmarks/toolathlon/toolathlon_adapter.py](evalscope/benchmarks/toolathlon/toolathlon_adapter.py)
- [evalscope/config.py](evalscope/config.py)
- [evalscope/constants.py](evalscope/constants.py)
- [evalscope/evaluator/evaluator.py](evalscope/evaluator/evaluator.py)
- [evalscope/models/openai_compatible.py](evalscope/models/openai_compatible.py)
- [evalscope/models/utils/openai.py](evalscope/models/utils/openai.py)
- [evalscope/models/utils/openai_responses.py](evalscope/models/utils/openai_responses.py)
- [evalscope/perf/arguments.py](evalscope/perf/arguments.py)
- [evalscope/perf/benchmark.py](evalscope/perf/benchmark.py)
- [evalscope/perf/core/http_client.py](evalscope/perf/core/http_client.py)
- [evalscope/perf/main.py](evalscope/perf/main.py)
- [evalscope/perf/plugin/api/openai_api.py](evalscope/perf/plugin/api/openai_api.py)
- [evalscope/perf/plugin/datasets/__init__.py](evalscope/perf/plugin/datasets/__init__.py)
- [evalscope/perf/utils/benchmark_util.py](evalscope/perf/utils/benchmark_util.py)
- [evalscope/perf/utils/db_util.py](evalscope/perf/utils/db_util.py)
- [evalscope/perf/utils/local_server.py](evalscope/perf/utils/local_server.py)
- [evalscope/perf/utils/rich_display.py](evalscope/perf/utils/rich_display.py)
- [evalscope/report/report.py](evalscope/report/report.py)
- [evalscope/utils/argument_utils.py](evalscope/utils/argument_utils.py)
- [evalscope/utils/function_utils.py](evalscope/utils/function_utils.py)
- [pyproject.toml](pyproject.toml)
- [tests/api/test_gdpval_benchmark.py](tests/api/test_gdpval_benchmark.py)
- [tests/benchmark/test_agent.py](tests/benchmark/test_agent.py)
- [tests/benchmark/test_deep_swe.py](tests/benchmark/test_deep_swe.py)
- [tests/models/test_openai_stream_retry.py](tests/models/test_openai_stream_retry.py)

</details>



This page provides definitions for codebase-specific terms, abbreviations, and domain concepts used throughout EvalScope. It serves as a technical reference for engineers to understand the implementation and data flow of the system.

## Core Evaluation Concepts

### TaskConfig
The central configuration object for an evaluation task. It encapsulates model details, dataset selections, generation parameters, and execution environment settings. It is implemented as a Pydantic-based dataclass for validation.
*   **Implementation**: `TaskConfig` in [evalscope/config.py:114-224]().
*   **Key Fields**: `model`, `datasets`, `eval_type`, `eval_backend`, `generation_config`.
*   **Initialization**: Handles legacy field migration for sandboxes and default generation settings [evalscope/config.py:55-112]().

### DefaultEvaluator
The primary orchestrator for the evaluation lifecycle. It handles dataset loading, model invocation (inference), and the subsequent review/scoring phases.
*   **Implementation**: `DefaultEvaluator` in [evalscope/evaluator/evaluator.py:89-146]().
*   **Unified Pool**: Subsets are merged into a single work pool to prevent slow subsets from blocking others [evalscope/evaluator/evaluator.py:151-155]().
*   **Lifecycle**: Orchestrates `_collect_work_items`, `_run_pool`, and `_aggregate_scores` [evalscope/evaluator/evaluator.py:147-186]().

### DataAdapter
An abstraction layer that translates raw benchmark data into a standardized `Sample` format for the model and maps model outputs back to scores.
*   **Implementation**: Base class `DataAdapter` and `DefaultDataAdapter` in `evalscope/api/benchmark/`.
*   **Key Methods**: `record_to_sample` (converts raw data to model input) and `match_score` (calculates score for a prediction).
*   **Specialized Adapters**: `AudioLanguageAdapter` for multimodal audio tasks and `FunctionCallAdapter` for tool-use benchmarks [README.md:78-82]().

### LLM-as-a-Judge
A pattern where a secondary LLM (the "Judge") is used to evaluate the quality or correctness of the primary model's output, especially for open-ended or complex reasoning tasks.
*   **Configuration**: Controlled via `judge_strategy` and `judge_model_args` in `TaskConfig` [evalscope/config.py:192-195]().
*   **Strategies**: `AUTO`, `LLM`, `RULE`, `LLM_RECALL` [evalscope/constants.py:10]().

### Sandbox
An isolated execution environment used to run code generated by the model for benchmarks like HumanEval or SWE-bench.
*   **Implementation**: `SandboxTaskConfig` in [evalscope/config.py:81-112]().
*   **Engines**: Supports `docker` and `volcengine` (aliased via `resolve_engine`) [evalscope/config.py:96-98]().

**Sources**: [evalscope/config.py:55-224](), [evalscope/evaluator/evaluator.py:89-181](), [evalscope/constants.py:10](), [README.md:78-86]()

---

## Agent and Multi-Turn Concepts

### AgentLoop
A controlled multi-turn execution environment where an agent model interacts with tools and a sandbox to solve complex tasks.
*   **Native Mode**: Driven by `NativeAgentConfig` with pluggable strategies like `function_calling` or `react` [README.md:40](), [evalscope/config.py:11]().
*   **AgentTrace**: A detailed recording of every step (thought, tool call, observation) taken by the agent, visualizable in the dashboard [README.md:84-86]().

### External Agent Bridge
A protocol translation layer that allows EvalScope to evaluate off-the-shelf agent CLIs (e.g., Claude Code, Codex) by intercepting and forwarding their LLM traffic.
*   **Configuration**: `ExternalAgentConfig` defines the bridge mode and runner registration [evalscope/config.py:10](), [evalscope/config.py:30]().
*   **Functionality**: Transparently records interactions as `agent_trace` while the CLI runs in its native environment [README.md:84]().

### MCP (Model Context Protocol)
A standard protocol for connecting LLMs to external tools. EvalScope supports any `NativeAgentConfig`-driven benchmark plugging into MCP servers (stdio/HTTP/SSE).
*   **Usage**: Enables tools like web search or GitHub access without per-benchmark wiring [README.md:83]().

### Pier API
Internal infrastructure for managing tool calls and environment interactions within the agent loop, often associated with the `EnclaveAgentEnvironment` [evalscope/config.py:82-91]().

**Sources**: [README.md:40-86](), [evalscope/config.py:10-32]()

---

## Performance Testing (Perf) Concepts

### Closed-Loop Mode
The default stress testing mode where the system maintains a fixed number of concurrent requests. A new request is only dispatched after a previous one completes (backpressure).
*   **Control**: Managed by the `--parallel` parameter [evalscope/perf/arguments.py:91]().
*   **Strategy**: Implemented via `ClosedLoopStrategy` [evalscope/perf/benchmark.py:150]().

### Open-Loop Mode
A stress testing mode where requests are dispatched according to a scheduled arrival rate (Poisson process), regardless of whether previous requests have finished.
*   **Control**: Enabled via `--open-loop` and configured with `--rate` [evalscope/perf/arguments.py:129-140]().
*   **Strategy**: Implemented via `OpenLoopStrategy` [evalscope/perf/benchmark.py:148]().

### TTFT (Time to First Token)
The duration between sending a request and receiving the first generated token. This is a critical metric for user experience in streaming applications.
*   **Requirement**: Requires `--stream` to be enabled [evalscope/perf/arguments.py:36]().

### SLA Auto-Tuning
A feature that automatically searches for the maximum concurrency (`parallel`) or throughput (`rate`) that a model service can handle while still meeting specific Service Level Agreement (SLA) constraints.
*   **Implementation**: Logic in `evalscope perf` [evalscope/perf/arguments.py:163-191]().
*   **Parameters**: `sla_variable`, `sla_params`, `sla_upper_bound`.

**Sources**: [evalscope/perf/arguments.py:88-191](), [evalscope/perf/benchmark.py:135-152](), [docs/en/user_guides/stress_test/parameters.md:43-51]()

---

## Benchmark Specific Terms

| Term | Benchmark Category | Definition | Code Pointer |
| :--- | :--- | :--- | :--- |
| **DeepSWE** | Agent / Coding | A multi-turn software engineering benchmark focusing on deep issue resolution. | [docs/en/get_started/supported_dataset/agent.md:11]() |
| **WideSearch** | Agent / Retrieval | Benchmark for evaluating long-horizon information retrieval and synthesis. | [docs/en/get_started/supported_dataset/agent.md:33]() |
| **ResearchRubrics**| Agent / Reasoning | Evaluates the model's ability to follow complex rubrics in research-oriented tasks. | [docs/en/get_started/supported_dataset/agent.md:20]() |
| **SkillsBench** | Agent / Multi-turn | A benchmark designed to test specific agentic skills across multiple turns. | [docs/en/get_started/supported_dataset/agent.md:21]() |
| **TIR-Bench** | Multimodal | Thinking-with-Images Reasoning Benchmark for VLMs. | [README.md:94]() |
| **KINA** | Knowledge / VLM | Knowledge-Intensive Multimodal QA benchmark. | [README.md:77]() |
| **ArXivRollBench** | Specialized LLM | Long-context benchmark based on ArXiv paper rolling windows. | [README.md:79]() |
| **TAU-bench** | Agent / FC | A series of benchmarks (`tau`, `tau2`, `tau3`) for tool-use in domains like banking and retail. | [docs/en/get_started/supported_dataset/agent.md:27-29]() |

**Sources**: [docs/en/get_started/supported_dataset/agent.md](), [README.md:77-94]()

---

## System Architecture Mapping

### Evaluation Data Flow Diagram
"Evaluation Data Flow: From TaskConfig to Report"
```mermaid
graph TD
    subgraph "Input Layer"
        A["TaskConfig [evalscope/config.py]"] --> B["DefaultEvaluator [evalscope/evaluator/evaluator.py]"]
    end

    subgraph "Core Processing"
        B --> C["DataLoader [evalscope/api/dataset/loader.py]"]
        B --> D["DataAdapter [evalscope/api/benchmark/adapters/default_data_adapter.py]"]
        B --> E["LazyModel [evalscope/api/model/lazy_model.py]"]
    end

    subgraph "Execution Environment"
        E --> F{"eval_type?"}
        F -- "llm_ckpt" --> G["Transformers Inference"]
        F -- "openai_api" --> H["OpenAI ModelAPI [evalscope/api/model/model.py]"]
        F -- "agent" --> I["NativeAgentConfig [evalscope/api/agent.py]"]
    end

    subgraph "Output Layer"
        G & H & I --> J["CacheManager [evalscope/api/evaluator/cache.py]"]
        J --> K["BatchReviewer [evalscope/evaluator/batch_reviewer.py]"]
        K --> L["Report [evalscope/report/report.py]"]
    end
```
**Sources**: [evalscope/config.py:114-224](), [evalscope/evaluator/evaluator.py:147-186](), [evalscope/api/model/model.py](), [evalscope/report/report.py]()

### Performance Testing Architecture
"Performance Testing: Request Dispatch and Metrics Collection"
```mermaid
graph LR
    subgraph "Configuration"
        Arg["Arguments [evalscope/perf/arguments.py]"]
    end

    subgraph "Dispatch Logic"
        Arg --> Mode{"open_loop?"}
        Mode -- "True" --> Poisson["OpenLoopStrategy [evalscope/perf/core/strategies.py]"]
        Mode -- "False" --> Semaphore["ClosedLoopStrategy [evalscope/perf/core/strategies.py]"]
    end

    subgraph "Execution"
        Poisson & Semaphore --> Client["AioHttpClient [evalscope/perf/core/http_client.py]"]
        Client --> API["OpenaiPlugin [evalscope/perf/plugin/api/openai_api.py]"]
    end

    subgraph "Metrics Pipeline"
        API --> Collector["statistic_benchmark_metric [evalscope/perf/core/metrics_consumer.py]"]
        Collector --> DB["SQLite [evalscope/perf/utils/db_util.py]"]
    end
```
**Sources**: [evalscope/perf/arguments.py:42-191](), [evalscope/perf/benchmark.py:115-165](), [evalscope/perf/plugin/api/openai_api.py]()

---

## Technical Abbreviations

| Abbreviation | Full Term | Description | Code Pointer |
| :--- | :--- | :--- | :--- |
| **VLM** | Vision Language Model | Models that process both text and images. | [evalscope/constants.py:20]() |
| **MCQ** | Multiple Choice Question | Task format where the model selects from options. | [evalscope/constants.py:20]() |
| **RPS** | Requests Per Second | A throughput metric for model services. | [evalscope/perf/arguments.py:59]() |
| **TPS** | Tokens Per Second | A throughput metric measuring generation speed. | [evalscope/perf/arguments.py:59]() |
| **SSE** | Server-Sent Events | Protocol for streaming LLM responses. | [evalscope/perf/arguments.py:36]() |
| **MCP** | Model Context Protocol | Protocol for connecting LLMs to external tools. | [README.md:83]() |
| **TTFT** | Time to First Token | Latency until the first token is generated. | [evalscope/perf/arguments.py:36]() |
| **TPOT** | Time Per Output Token | Average latency per token after the first. | [docs/en/user_guides/stress_test/parameters.md:59]() |

**Sources**: [evalscope/perf/arguments.py](), [evalscope/constants.py](), [README.md](), [docs/en/user_guides/stress_test/parameters.md]()