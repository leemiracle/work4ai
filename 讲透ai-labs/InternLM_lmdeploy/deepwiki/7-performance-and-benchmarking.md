<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/lmdeploy · page 7 Performance and Benchmarking · fetched 2026-11-19 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark_guided.py](benchmark/benchmark_guided.py)
- [benchmark/benchmark_pipeline.py](benchmark/benchmark_pipeline.py)
- [benchmark/benchmark_serving.py](benchmark/benchmark_serving.py)
- [benchmark/benchmark_throughput.py](benchmark/benchmark_throughput.py)
- [benchmark/lmdeploy.yml](benchmark/lmdeploy.yml)
- [benchmark/profile_pipeline_api.py](benchmark/profile_pipeline_api.py)
- [benchmark/profile_restful_api.py](benchmark/profile_restful_api.py)
- [benchmark/profile_throughput.py](benchmark/profile_throughput.py)
- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/profiler.py](lmdeploy/profiler.py)
- [lmdeploy/pytorch/utils.py](lmdeploy/pytorch/utils.py)
- [src/turbomind/engine/engine.cc](src/turbomind/engine/engine.cc)
- [src/turbomind/python/bind.cpp](src/turbomind/python/bind.cpp)
- [src/turbomind/utils/metrics.h](src/turbomind/utils/metrics.h)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



This document provides an overview of LMDeploy's performance evaluation capabilities and benchmarking infrastructure. It covers the tools, methodologies, and metrics used to measure inference performance across different backends, hardware configurations, and workloads.

For detailed information about specific benchmarking utilities and how to run performance tests, see [Benchmarking Tools](#7.1) and for comprehensive metrics and monitoring details, see [Metrics, Monitoring and Profiling](#7.2).

## Purpose and Scope

LMDeploy incorporates a comprehensive benchmarking system designed to evaluate and optimize inference performance. This is critical for selecting the best engine configurations and deployment strategies to meet production requirements.

Key performance aspects the system addresses include:

- **Throughput measurement:** Quantifying requests per second (RPS) and tokens per second (TPS) under concurrent load scenarios.
- **Latency profiling:** Tracking time-to-first-token (TTFT), inter-token latency (ITL), and total request latency for responsive interaction.
- **Backend comparison:** Assessing relative performance of the TurboMind C++/CUDA engine against the PyTorch engine.
- **Configuration tuning:** Enabling exploration of tensor parallelism, data parallelism, batch sizes, and caching mechanisms to optimize resource use.
- **Hardware utilization:** Monitoring GPU KV cache occupancy and prefix caching hit rates.
- **Guided decoding overhead:** Evaluating runtime impact of constraints like JSON schema or regex guidance on generation speed.

The benchmarking tools target offline model profiling, pipeline API testing, and live OpenAI-compatible REST API serving benchmarks, providing a flexible performance evaluation toolkit.

## Benchmark Architecture

The LMDeploy benchmarking infrastructure is structured around modular profiling scripts, shared datasets, and a unified metrics system that seamlessly integrates with both TurboMind and PyTorch backends.

```mermaid
graph TB
    subgraph "Benchmark Entry Points"
        profile_throughput["profile_throughput.py\nOffline throughput benchmark"]
        profile_restful_api["profile_restful_api.py\nAPI server benchmark"]
        profile_pipeline_api["profile_pipeline_api.py\nPipeline API benchmark"]
        benchmark_guided["benchmark_guided.py\nGuided decoding overhead"]
        benchmark_serving["benchmark_serving.py\nYAML-based benchmark orchestrator"]
    end

    subgraph "Dataset Loading"
        sharegpt_dataset["ShareGPT Dataset\nsample_sharegpt_requests()"]
        random_dataset["Random Dataset\nsample_random_requests()"]
        dataset_sampler["Dataset Sampler\nFilters and prepares requests"]
    end

    subgraph "Profiling Infrastructure"
        profiler["Profiler\nlmdeploy/profiler.py"]
        session["Session\nPer request metrics tracker"]
    end

    subgraph "Engine Wrappers"
        engine_class["Engine\nUnified backend interface"]
        turbomind_backend["TurboMind.from_pretrained()"]
        pytorch_backend["PytorchEngine.from_pretrained()"]
        pipeline_api["pipeline()\nlmdeploy/pipeline.py"]
    end

    subgraph "Inference Execution"
        async_infer["async_stream_infer()\nToken generation loop"]
        stream_infer["stream_infer()\nPipeline streaming"]
        rest_api["POST /v1/chat/completions\nAsync HTTP requests"]
    end

    subgraph "Metrics Collection"
        session_tick["Session.tick(n_token)\nProgress update"]
        session_finish["Session.finish(status)\nCompletion signal"]
        metrics_compute["compute_metrics()\nAggregates TTFT, TPOT and throughput"]
    end

    subgraph "Output"
        summary["summarize()\nConsole performance summary"]
        csv_export["save_csv()\nExport metrics to CSV"]
    end

    profile_throughput --> sharegpt_dataset
    profile_throughput --> random_dataset
    profile_restful_api --> sharegpt_dataset
    benchmark_serving --> profile_restful_api
    benchmark_guided --> sharegpt_dataset

    sharegpt_dataset --> dataset_sampler
    random_dataset --> dataset_sampler

    dataset_sampler --> profiler
    profiler --> session

    profile_throughput --> engine_class
    profile_pipeline_api --> pipeline_api
    benchmark_guided --> pipeline_api

    engine_class --> turbomind_backend
    engine_class --> pytorch_backend

    turbomind_backend --> async_infer
    pytorch_backend --> async_infer
    pipeline_api --> stream_infer
    profile_restful_api --> rest_api

    async_infer --> session_tick
    stream_infer --> session_tick
    rest_api --> session_tick

    session_tick --> session_finish
    session_finish --> metrics_compute

    metrics_compute --> summary
    metrics_compute --> csv_export
```

**Sources:**  
[benchmark/profile_throughput.py:134-220](), [benchmark/profile_pipeline_api.py:132-185](), [benchmark/profile_restful_api.py:159-205](), [benchmark/benchmark_serving.py:92-111](), [benchmark/benchmark_guided.py:34-46]()

## Benchmark Datasets

LMDeploy benchmarking supports two main datasets to synthesize workloads representing real and synthetic usage:

### ShareGPT Dataset

- Contains real conversation data from ShareGPT, used to simulate realistic conversational prompts and completions.
- The benchmark extracts the first two turns of each conversation; the first as the prompt, the second as expected completion.
- Length filtering ensures input prompts and outputs are neither too short nor too long (minimum token length 4, max around 1024/2048 tokens).
- Dataset is randomly shuffled to avoid bias.
- Supports optional fixed output token length override for controlled experiments.

| Feature          | Details                                                   |
|------------------|-----------------------------------------------------------|
| Loader           | `sample_sharegpt_requests()`                              |
| Format           | JSON of conversation turns                                |
| Length Filtering | Input tokens: 4–1024, total tokens: ≤2048                 |
| Sampling         | Random shuffle, configurable request count                |
| Example Command  | Download: `wget https://huggingface.co/datasets/anon8231489123/ShareGPT_Vicuna_unfiltered/resolve/main/ShareGPT_V3_unfiltered_cleaned_split.json` |

### Random Dataset

- Used for controlled benchmark scenarios requiring precise input/output size control.
- Input and output token lengths sampled uniformly within a range based on a configurable `range_ratio`.
- Samples tokens from ShareGPT data, truncates or repeats to match sampled lengths.
- Provides predictable and tunable workloads for stress testing different batch sizes and request rates.

| Feature              | Details                                                 |
|----------------------|---------------------------------------------------------|
| Loader               | `sample_random_requests()`                               |
| Input Length Sampling | Uniformly sampled between `[input_len * ratio, input_len]` |
| Output Length Sampling| Uniformly sampled between `[output_len * ratio, output_len]` |
| Source               | ShareGPT tokens repeated or truncated                   |

**Sources:**  
[benchmark/profile_throughput.py:23-131](), [benchmark/profile_pipeline_api.py:20-129]()

## Profiling Infrastructure

### Engine Wrapper

The benchmarking scripts use a unified `Engine` abstraction that manages instantiation and invocation of either TurboMind or PyTorch backends transparently.

- The wrapper initializes the model and tokenizer based on passed engine configurations:
  - Uses `TurboMind.from_pretrained()` for the TurboMind engine.
  - Uses `PytorchEngine.from_pretrained()` for PyTorch engine.
- Handles the asynchronous inference call loop with a concurrent request queue.
- Tracks and manages progress bars and metrics sessions.

| Class / Method           | Description                                 |
|-------------------------|---------------------------------------------|
| `Engine.__init__`       | Instantiates TurboMind or PyTorch engine based on config [benchmark/profile_throughput.py:136-154]() |
| `Engine._inference()`   | Async method handling concurrency and streaming inference [benchmark/profile_throughput.py:157-185]() |
| `Profiler.compute_metrics()` | Aggregates and computes TTFT, TPOT, throughput statistics from sessions [lmdeploy/profiler.py:48-103]() |

### Session Tracking

- `Session` objects are created per request to record token generation progress and timestamps.
- Sessions track start time, time to first token (TTFT), per-token latencies (TPOT), and finish status.
- Utilities to increment token counts (`tick()`) and mark completion (`finish()`) with statuses such as SUCCESS or FAIL.
- Post-benchmark, sessions are used to compute aggregate statistics like mean TTFT, TPOT, and requests per second.

### Specialized Benchmarks

- **Guided Decoding**: The `benchmark_guided.py` tool isolates overhead due to JSON schema or regex-based output constraints by comparing runs with and without such constraints. It emphasizes per-token latency metrics over throughput due to output length variations introduced by constraints.  
- **RESTful API Benchmarking**: `profile_restful_api.py` tests live HTTP serving endpoints with dynamic concurrent requests, measuring TTFT, inter-token latencies (ITL), and overall success rates.

**Sources:**  
[benchmark/profile_throughput.py:134-175](), [benchmark/benchmark_guided.py:34-46](), [benchmark/profile_restful_api.py:71-80](), [lmdeploy/profiler.py:9-173]()

## Real-time Monitoring and Metrics

LMDeploy features an extensible real-time metrics collection and monitoring framework integrated with its inference engines and API server.

### Metrics Collection Pipeline

- The `MetricsProcessor` singleton acts as a central collector aggregating request and scheduler metrics asynchronously.
- Metrics flow from:
  - Async engines (TurboMind and PyTorch),
  - Scheduler components tracking active and waiting requests,
  - Through the `MetricsProcessor` which queues updates for downstream loggers.
- Loggers include:
  - Console loggers for human-readable output,
  - Prometheus clients for integration with monitoring stacks like Grafana.

```mermaid
graph TD
    subgraph "Data Generators"
        AsyncEngine["AsyncEngine\n(lmdeploy/serve/core/async_engine.py)"]
        Scheduler["Scheduler\n(lmdeploy/pytorch/engine/scheduler.py)"]
        TMEngineImpl["Engine::Impl\n(src/turbomind/engine/engine.cc)"]
    end

    subgraph "Processor"
        MetricsProc["MetricsProcessor\n(lmdeploy/metrics/metrics_processor.py)"]
        MetricsQueue["metrics_queue\n(asyncio.Queue)"]
    end

    subgraph "Loggers"
        LoggingLogger["LoggingStatLogger\n(console print output)"]
        PrometheusLogger["PrometheusStatLogger\n(prometheus metrics)"]
    end

    AsyncEngine -->|queue_update| MetricsProc
    Scheduler -->|update_schedule_stats| MetricsProc
    TMEngineImpl -->|UpdateScheduleMetrics| MetricsProc
    MetricsProc --> MetricsQueue
    MetricsQueue -->|record_iteration| LoggingLogger
    MetricsQueue -->|record_iteration| PrometheusLogger
```

### Core Metrics

LMDeploy tracks several important metrics categories:

| Metric Type       | Description and Role                                             |
|-------------------|------------------------------------------------------------------|
| **SchedulerStats** | Tracks engine request states (running, waiting), GPU KV cache usage, and prefix cache hit rates. These paint a picture of system load and memory efficiency [lmdeploy/metrics/stats.py:45-56](). |
| **RequestStats**   | Per-request timing statistics, such as arrival, schedule start, first token generated, last token generated, and finish time, including the finishing reason (success, cancel, error) [lmdeploy/metrics/stats.py:123-133](). |
| **Speculative Decoding Stats** | Tracks metrics unique to speculative decoding, including draft vs accepted tokens, acceptance length distributions, and per-position acceptance rates [lmdeploy/metrics/loggers.py:61-95](). |

In the TurboMind backend, these metrics map to data structures such as `ScheduleMetrics` designed for recording cache usage and workload distribution efficiently [src/turbomind/utils/metrics.h:10-35]().

**Sources:**  
[lmdeploy/metrics/metrics_processor.py:14-31](), [lmdeploy/metrics/stats.py:13-143](), [lmdeploy/metrics/loggers.py:34-130](), [src/turbomind/utils/metrics.h:10-35](), [src/turbomind/engine/engine.cc:124-125]()

---

For comprehensive details:

- See [Benchmarking Tools](#7.1) for instructions and usage of profiling utilities like `profile_throughput.py`, `profile_restful_api.py`, `benchmark_serving.py`, and `benchmark_guided.py`.
- See [Metrics, Monitoring and Profiling](#7.2) for an in-depth description of the metrics subsystem, logging integrations, Prometheus/Grafana monitoring stack, and profiling support with PyTorch.

This performance and benchmarking infrastructure enables systematic measurement, comparison, and optimization of LMDeploy inference deployments in production or research settings.

---

