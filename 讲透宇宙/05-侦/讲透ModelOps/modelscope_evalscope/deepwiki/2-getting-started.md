<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 2 Getting Started · fetched 2026-11-28 -->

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

