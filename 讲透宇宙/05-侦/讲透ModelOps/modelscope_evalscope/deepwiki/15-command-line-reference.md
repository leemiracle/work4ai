<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 15 Command-Line Reference · fetched 2026-11-28 -->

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

