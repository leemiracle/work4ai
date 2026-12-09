<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 1 Overview · fetched 2026-11-28 -->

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

