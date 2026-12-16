<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 4 Command-Line Tools · fetched 2026-11-17 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/commands/trtllm-bench.rst](docs/source/commands/trtllm-bench.rst)
- [docs/source/commands/trtllm-eval.rst](docs/source/commands/trtllm-eval.rst)
- [docs/source/commands/trtllm-serve/run-benchmark-with-trtllm-serve.md](docs/source/commands/trtllm-serve/run-benchmark-with-trtllm-serve.md)
- [docs/source/commands/trtllm-serve/trtllm-serve.rst](docs/source/commands/trtllm-serve/trtllm-serve.rst)
- [docs/source/deployment-guide/deployment-guide-for-deepseek-r1-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-deepseek-r1-on-trtllm.md)
- [docs/source/deployment-guide/deployment-guide-for-gpt-oss-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-gpt-oss-on-trtllm.md)
- [docs/source/deployment-guide/deployment-guide-for-llama3.3-70b-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-llama3.3-70b-on-trtllm.md)
- [docs/source/deployment-guide/deployment-guide-for-llama4-scout-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-llama4-scout-on-trtllm.md)
- [docs/source/deployment-guide/deployment-guide-for-nemotron-3-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-nemotron-3-on-trtllm.md)
- [docs/source/deployment-guide/deployment-guide-for-qwen3-on-trtllm.md](docs/source/deployment-guide/deployment-guide-for-qwen3-on-trtllm.md)
- [docs/source/developer-guide/perf-benchmarking.md](docs/source/developer-guide/perf-benchmarking.md)
- [docs/source/examples/customization.md](docs/source/examples/customization.md)
- [docs/source/features/attention.md](docs/source/features/attention.md)
- [docs/source/features/ray-orchestrator.md](docs/source/features/ray-orchestrator.md)
- [docs/source/features/sparse-attention.md](docs/source/features/sparse-attention.md)
- [docs/source/features/speculative-decoding.md](docs/source/features/speculative-decoding.md)
- [docs/source/legacy/performance/perf-benchmarking.md](docs/source/legacy/performance/perf-benchmarking.md)
- [docs/source/torch/attention.md](docs/source/torch/attention.md)
- [examples/models/core/kimi_k2/README.md](examples/models/core/kimi_k2/README.md)
- [examples/models/core/kimi_k2/kimi_k2_tool_calling_example.py](examples/models/core/kimi_k2/kimi_k2_tool_calling_example.py)
- [examples/sparse_attention/RocketKV.md](examples/sparse_attention/RocketKV.md)
- [tensorrt_llm/bench/benchmark/__init__.py](tensorrt_llm/bench/benchmark/__init__.py)
- [tensorrt_llm/bench/benchmark/low_latency.py](tensorrt_llm/bench/benchmark/low_latency.py)
- [tensorrt_llm/bench/benchmark/throughput.py](tensorrt_llm/bench/benchmark/throughput.py)
- [tensorrt_llm/bench/benchmark/utils/asynchronous.py](tensorrt_llm/bench/benchmark/utils/asynchronous.py)
- [tensorrt_llm/bench/benchmark/utils/general.py](tensorrt_llm/bench/benchmark/utils/general.py)
- [tensorrt_llm/bench/dataclasses/configuration.py](tensorrt_llm/bench/dataclasses/configuration.py)
- [tensorrt_llm/bench/dataclasses/general.py](tensorrt_llm/bench/dataclasses/general.py)
- [tensorrt_llm/bench/dataclasses/reporting.py](tensorrt_llm/bench/dataclasses/reporting.py)
- [tensorrt_llm/bench/dataclasses/statistics.py](tensorrt_llm/bench/dataclasses/statistics.py)
- [tensorrt_llm/bench/utils/data.py](tensorrt_llm/bench/utils/data.py)
- [tensorrt_llm/commands/bench.py](tensorrt_llm/commands/bench.py)
- [tensorrt_llm/commands/eval.py](tensorrt_llm/commands/eval.py)
- [tensorrt_llm/evaluate/__init__.py](tensorrt_llm/evaluate/__init__.py)
- [tensorrt_llm/evaluate/lm_eval_tasks/gsm8k_inferencex/gsm8k_inferencex.yaml](tensorrt_llm/evaluate/lm_eval_tasks/gsm8k_inferencex/gsm8k_inferencex.yaml)
- [tensorrt_llm/evaluate/longbench_v2.py](tensorrt_llm/evaluate/longbench_v2.py)
- [tests/integration/defs/accuracy/README.md](tests/integration/defs/accuracy/README.md)
- [tests/integration/defs/accuracy/references/gsm8k_inferencex.yaml](tests/integration/defs/accuracy/references/gsm8k_inferencex.yaml)
- [tests/integration/defs/accuracy/references/longbench_v2.yaml](tests/integration/defs/accuracy/references/longbench_v2.yaml)

</details>





## Purpose and Scope

This page provides a high-level overview of the main command-line interface (CLI) tools in TensorRT-LLM that cover building, serving, evaluating, and benchmarking models [tensorrt_llm/bench/benchmark/throughput.py:52-60](), [tensorrt_llm/commands/eval.py:53-65](). Each tool targets a specific part of the LLM lifecycle and offers tailored functionality. As a PARENT page, this document outlines the core CLI subsystems and links to detailed child pages.

The core CLI tools managed within the codebase include:
- `trtllm-build` — For compiling model checkpoints into optimized engine binaries.
- `trtllm-serve` — To launch HTTP/gRPC inference servers and OpenAI-compatible endpoints.
- `trtllm-bench` — For comprehensive throughput and latency benchmarking.
- `trtllm-eval` — For accuracy evaluation on standard NLP benchmarks.

For details on the lower-level programmatic API common to these tools, see [LLM API and User Interface](#3). For serving architecture internals, see [Serving Infrastructure](#15).

Sources:
[tensorrt_llm/bench/benchmark/throughput.py:52-60]()
[tensorrt_llm/commands/eval.py:53-65]()

---

## Command-Line Tools Ecosystem Overview

The tools interact with different model artifacts and workflows. The following diagram maps natural language tool names to their corresponding code entities and execution paths in the repository, bridging natural language concepts to code entity space.

```mermaid
flowchart TD
    CLI["User Command Line"]
    
    CLI -->|"trtllm-serve"| ServeModule["tensorrt_llm/commands/serve.py"]
    CLI -->|"trtllm-bench"| BenchModule["tensorrt_llm/bench/benchmark/throughput.py"]
    CLI -->|"trtllm-eval"| EvalModule["tensorrt_llm/commands/eval.py"]
    
    ServeModule --> OpenAIServer["tensorrt_llm/serve/openai_server.py::OpenAIServer"]
    BenchModule --> AsyncBench["tensorrt_llm/bench/benchmark/utils/asynchronous.py::async_benchmark"]
    EvalModule --> PyTorchLLM["tensorrt_llm.LLM"]
    
    OpenAIServer --> HTTPAPI["OpenAI-Compatible HTTP API Endpoints"]
    AsyncBench --> StatsKeeper["tensorrt_llm/bench/dataclasses/reporting.py::StatsKeeper"]
    PyTorchLLM --> EvalRunner["tensorrt_llm/evaluate package"]
```

**Explanation:**
- `trtllm-build` converts model checkpoints into engine directories required by backend tools.
- `trtllm-bench` uses `async_benchmark` [tensorrt_llm/bench/benchmark/utils/asynchronous.py:29]() and records performance via reporting classes like `StatsKeeper` [tensorrt_llm/bench/dataclasses/reporting.py:53-57]().
- `trtllm-serve` delegates to `OpenAIServer` defined under `tensorrt_llm/serve/`.
- `trtllm-eval` initializes `tensorrt_llm.LLM` [tensorrt_llm/commands/eval.py:22]() and runs evaluation tasks from `tensorrt_llm.evaluate` [tensorrt_llm/evaluate/__init__.py:1-10]().

Sources:
[tensorrt_llm/bench/benchmark/throughput.py:52-60]()
[tensorrt_llm/commands/eval.py:22]()
[tensorrt_llm/evaluate/__init__.py:1-10]()
[tensorrt_llm/bench/dataclasses/reporting.py:53-57]()
[tensorrt_llm/bench/benchmark/utils/asynchronous.py:29]()

---

## trtllm-build

`trtllm-build` is the tool dedicated to compiling HuggingFace or TRT-LLM checkpoints into serialized TensorRT engines optimized for inference.

Key points:
- Invokes engine building and serialization logic.
- Outputs optimized engine directories usable by serving and benchmarking tools.

Sources:
[tensorrt_llm/commands/eval.py:53-65]()

---

## trtllm-bench: Benchmarking Tool

`trtllm-bench` is a versatile benchmarking CLI focused on measuring throughput and latency performance across backends [tensorrt_llm/bench/benchmark/throughput.py:52-60](). The tool supports different benchmarking modes and dataset preparation.

| Subcommand       | Description                         | Code Entity / Module                     |
|------------------|-----------------------------------|------------------------------------------|
| `throughput`     | Maximize throughput measurement   | `tensorrt_llm.bench.benchmark.throughput` [tensorrt_llm/bench/benchmark/throughput.py:52-60]() |
| `latency`        | Measure minimum latency            | `tensorrt_llm.bench.benchmark.low_latency` [tensorrt_llm/bench/benchmark/low_latency.py:51-53]() |
| `prepare-dataset`| Prepares datasets for benchmark   | `tensorrt_llm.bench.utils.data` [tensorrt_llm/bench/utils/data.py:40-48]() |

The benchmarking process involves collecting statistics using `StatsKeeper` [tensorrt_llm/bench/dataclasses/reporting.py:53-57]() and generating reports via `ReportUtility` [tensorrt_llm/bench/dataclasses/reporting.py:40-41]().

For details, see [trtllm-bench: Benchmarking Tool](#4.2).

Sources:
[tensorrt_llm/bench/benchmark/throughput.py:52-60]()
[tensorrt_llm/bench/benchmark/low_latency.py:51-53]()
[tensorrt_llm/bench/dataclasses/reporting.py:53-57]()
[tensorrt_llm/bench/dataclasses/reporting.py:40-41]()

---

## trtllm-serve: Inference Server

`trtllm-serve` is the primary command to launch HTTP/gRPC inference servers and OpenAI-compatible endpoints using TensorRT-LLM.

### Key Features
- Launches servers exposing OpenAI-compatible REST APIs (`/v1/models`, `/v1/completions`, `/v1/chat/completions`) [docs/source/commands/trtllm-serve/trtllm-serve.rst:10-15]().
- Supports disaggregated serving parameters, KV cache transceiver configurations, and custom YAML config files [docs/source/commands/trtllm-serve/trtllm-serve.rst:138-152]().
- Provides additional endpoints for health checks, metrics, version information, and prototype profiling/rendering features [docs/source/commands/trtllm-serve/trtllm-serve.rst:18-25]().
- For encoder-only models, `trtllm-serve embeddings` starts a server for OpenAI-compatible `/v1/embeddings` endpoint [docs/source/commands/trtllm-serve/trtllm-serve.rst:29-30]().

### Serving Architecture Diagram

```mermaid
flowchart TD
    ServeCLI["trtllm-serve CLI"] --> ParseArgs["tensorrt_llm/commands/serve.py"]
    ParseArgs -->|Standard Mode| OpenAIServer["tensorrt_llm/serve/openai_server.py::OpenAIServer"]
    ParseArgs -->|Disaggregated Mode| DisaggServer["tensorrt_llm/serve/openai_disagg_server.py::OpenAIDisaggServer"]
    
    OpenAIServer --> Router["tensorrt_llm/serve/openai_server.py::Router"]
    DisaggServer --> CoordService["tensorrt_llm/serve/openai_disagg_service.py::OpenAIDisaggregatedService"]
```

For details, see [trtllm-serve: Inference Server](#4.1).

Sources:
[tensorrt_llm/commands/eval.py:53-65]()
[docs/source/commands/trtllm-serve/trtllm-serve.rst:10-15]()
[docs/source/commands/trtllm-serve/trtllm-serve.rst:18-25]()
[docs/source/commands/trtllm-serve/trtllm-serve.rst:29-30]()
[docs/source/commands/trtllm-serve/trtllm-serve.rst:138-152]()

---

## trtllm-eval and Accuracy Evaluation Harness

`trtllm-eval` is the CLI tool for performing accuracy evaluation on various NLP, reasoning, and multimodal benchmarks using TensorRT-LLM models [tensorrt_llm/commands/eval.py:53-65](). It provides a unified entry point for accuracy evaluation, sharing core logic with the internal accuracy test suite [docs/source/commands/trtllm-eval.rst:7-8]().

- Integrates with the `tensorrt_llm.evaluate` package [tensorrt_llm/evaluate/__init__.py:1-10]().
- Supports tasks like MMLU, GSM8K, CNN/DailyMail, JSON-mode eval, and visual generation evaluation [tensorrt_llm/commands/eval.py:22-27](), [docs/source/commands/trtllm-eval.rst:22-61]().
- The tool is built on the offline LLM API, which simplifies debugging [docs/source/commands/trtllm-eval.rst:9-10]().

For details, see [trtllm-eval and Accuracy Evaluation Harness](#4.3).

Sources:
[tensorrt_llm/commands/eval.py:53-65]()
[tensorrt_llm/evaluate/__init__.py:1-10]()
[tensorrt_llm/commands/eval.py:22-27]()
[docs/source/commands/trtllm-eval.rst:7-8]()
[docs/source/commands/trtllm-eval.rst:9-10]()
[docs/source/commands/trtllm-eval.rst:22-61]()

---

## Entry Points and Registration

The CLI commands correspond to Python entry points and Click groups registered in the codebase:

| CLI Command      | Code Location & Entry Function                         |
|------------------|-------------------------------------------------------|
| `trtllm-bench`   | `tensorrt_llm.bench.benchmark.throughput.throughput` [tensorrt_llm/bench/benchmark/throughput.py:52-60]() |
| `trtllm-serve`   | `tensorrt_llm.commands.serve.serve_command` |
| `trtllm-eval`    | `tensorrt_llm.commands.eval.main` [tensorrt_llm/commands/eval.py:53-65]() |

Sources:
[tensorrt_llm/bench/benchmark/throughput.py:52-60]()
[tensorrt_llm/commands/eval.py:53-65]()

---

