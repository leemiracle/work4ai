<!-- source: DeepWiki mcp.deepwiki.com · repo internlm/lmdeploy · page 7 Performance and Benchmarking · fetched 2026-11-28 -->

# Performance and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/lint.yml](.github/workflows/lint.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [benchmark/README.md](benchmark/README.md)
- [benchmark/benchmark_chat_completion.py](benchmark/benchmark_chat_completion.py)
- [benchmark/benchmark_guided.py](benchmark/benchmark_guided.py)
- [benchmark/benchmark_pipeline.py](benchmark/benchmark_pipeline.py)
- [benchmark/benchmark_serving.py](benchmark/benchmark_serving.py)
- [benchmark/benchmark_throughput.py](benchmark/benchmark_throughput.py)
- [benchmark/lmdeploy.yml](benchmark/lmdeploy.yml)
- [benchmark/profile_pipeline_api.py](benchmark/profile_pipeline_api.py)
- [benchmark/profile_restful_api.py](benchmark/profile_restful_api.py)
- [benchmark/profile_throughput.py](benchmark/profile_throughput.py)
- [docs/en/advance/spec_decoding.md](docs/en/advance/spec_decoding.md)
- [docs/zh_cn/advance/spec_decoding.md](docs/zh_cn/advance/spec_decoding.md)
- [lmdeploy/metrics/loggers.py](lmdeploy/metrics/loggers.py)
- [lmdeploy/metrics/metrics_processor.py](lmdeploy/metrics/metrics_processor.py)
- [lmdeploy/metrics/stats.py](lmdeploy/metrics/stats.py)
- [lmdeploy/profiler.py](lmdeploy/profiler.py)
- [lmdeploy/pytorch/utils.py](lmdeploy/pytorch/utils.py)
- [tests/test_lmdeploy/test_metrics_loggers.py](tests/test_lmdeploy/test_metrics_loggers.py)

</details>



This document provides an overview of LMDeploy's performance evaluation capabilities and benchmarking infrastructure. It covers the tools, methodologies, and metrics used to measure inference performance across different backends, hardware configurations, and workloads.

For detailed information about specific benchmarking utilities and how to run performance tests, see [Benchmarking Tools](#7.1).

## Purpose and Scope

LMDeploy includes a comprehensive benchmarking system to evaluate inference performance across multiple dimensions:

- **Throughput measurement**: Requests per second and tokens per second under concurrent load.
- **Latency profiling**: Time-to-first-token (TTFT), inter-token latency (ITL), and end-to-end request latency.
- **Backend comparison**: Performance evaluation of TurboMind vs PyTorch engines.
- **Configuration optimization**: Testing different parallelism strategies (TP/DP/EP), batch sizes, and caching configurations.
- **Hardware utilization**: GPU KV cache memory usage and prefix caching efficiency.
- **Guided Decoding Overhead**: Measuring the performance impact of JSON schema or regex constraints on generation.

The benchmarking tools support offline inference profiling, pipeline API testing, and live OpenAI-compatible API server performance evaluation.

## Benchmark Architecture

The benchmarking system is built around a unified profiling infrastructure that works with both inference backends and can measure performance under various configurations.

```mermaid
graph TB
    subgraph "Benchmark Entry Points"
        ProfileThroughput["profile_throughput.py<br/>Offline throughput benchmark"]
        ProfileRestful["profile_restful_api.py<br/>API server benchmark"]
        ProfilePipeline["profile_pipeline_api.py<br/>Pipeline API benchmark"]
        ProfileGuided["benchmark_guided.py<br/>Guided decoding overhead"]
        BenchmarkServing["benchmark_serving.py<br/>YAML-based orchestration"]
        BenchmarkChat["benchmark_chat_completion.py<br/>OpenAI-compatible sweep"]
    end
    
    subgraph "Dataset Loading"
        ShareGPT["ShareGPT Dataset<br/>sample_sharegpt_requests()"]
        RandomDataset["Random Dataset<br/>sample_random_requests()"]
        DatasetSampler["Dataset Sampler<br/>Filter and prepare requests"]
    end
    
    subgraph "Profiling Infrastructure"
        Profiler["Profiler<br/>lmdeploy/profiler.py"]
        Session["Session<br/>Per-request tracking"]
    end
    
    subgraph "Engine Wrapper"
        EngineClass["Engine<br/>Unified interface"]
        TMBackend["TurboMind.from_pretrained()"]
        PTBackend["PytorchEngine.from_pretrained()"]
        PipelineAPI["pipeline()<br/>lmdeploy/api.py"]
    end
    
    subgraph "Inference Execution"
        AsyncInfer["async_stream_infer()<br/>Token generation"]
        StreamInfer["stream_infer()<br/>Pipeline streaming"]
        RestAPI["POST /v1/chat/completions<br/>AIOHTTP request"]
    end
    
    subgraph "Metrics Collection"
        SessionTick["sess.tick(n_token)<br/>Progress tracking"]
        SessionFinish["sess.finish(status)<br/>Request completion"]
        MetricsCompute["compute_metrics()<br/>Aggregate statistics"]
    end
    
    subgraph "Output"
        Summary["summarize()<br/>Console output"]
        CSV["save_csv()<br/>Results export"]
    end
    
    ProfileThroughput --> ShareGPT
    ProfileThroughput --> RandomDataset
    ProfileRestful --> ShareGPT
    BenchmarkServing --> ProfileRestful
    ProfileGuided --> ShareGPT
    BenchmarkChat --> ShareGPT
    
    ShareGPT --> DatasetSampler
    RandomDataset --> DatasetSampler
    
    DatasetSampler --> Profiler
    Profiler --> Session
    
    ProfileThroughput --> EngineClass
    ProfilePipeline --> PipelineAPI
    ProfileGuided --> PipelineAPI
    
    EngineClass --> TMBackend
    EngineClass --> PTBackend
    
    TMBackend --> AsyncInfer
    PTBackend --> AsyncInfer
    PipelineAPI --> StreamInfer
    ProfileRestful --> RestAPI
    BenchmarkChat --> RestAPI
    
    AsyncInfer --> SessionTick
    StreamInfer --> SessionTick
    RestAPI --> SessionTick
    
    SessionTick --> SessionFinish
    SessionFinish --> MetricsCompute
    
    MetricsCompute --> Summary
    MetricsCompute --> CSV
```

**Sources:** [benchmark/profile_throughput.py:134-220](), [benchmark/profile_pipeline_api.py:132-185](), [benchmark/profile_restful_api.py:159-205](), [benchmark/benchmark_serving.py:92-111](), [benchmark/benchmark_guided.py:34-46](), [benchmark/benchmark_chat_completion.py:1-12]()

## Benchmark Datasets

LMDeploy's benchmarking tools support two types of datasets for generating realistic workloads:

### ShareGPT Dataset

The ShareGPT dataset contains real conversational data from users, providing realistic input/output length distributions. The benchmark uses the first turn as the prompt and the second turn to determine expected output length.

| Feature | Description |
|---------|-------------|
| **Function** | `sample_sharegpt_requests()` |
| **Format** | JSON with conversation turns [benchmark/profile_throughput.py:32-37]() |
| **Filtering** | Sequences between 4-1024 input tokens, 4-2048 total tokens [benchmark/profile_throughput.py:55-60]() |
| **Sampling** | Random shuffle, configurable request count [benchmark/profile_throughput.py:40-45]() |
| **Output Control** | Optional fixed output length override [benchmark/profile_throughput.py:27-30]() |

### Random Dataset

For controlled testing scenarios, the random dataset generates requests with specified input/output length distributions:

| Feature | Description |
|---------|-------------|
| **Function** | `sample_random_requests()` |
| **Input Length** | Sampled from `[input_len * range_ratio, input_len]` [benchmark/profile_throughput.py:77-81]() |
| **Output Length** | Sampled from `[output_len * range_ratio, output_len]` [benchmark/profile_throughput.py:82-86]() |
| **Content Source** | ShareGPT tokens repeated/truncated to target length [benchmark/profile_throughput.py:89-119]() |

**Sources:** [benchmark/profile_throughput.py:23-131](), [benchmark/profile_pipeline_api.py:20-129]()

## Profiling Infrastructure

### Engine Wrapper

The `Engine` class in the benchmark scripts provides a unified interface for both TurboMind and PyTorch backends, managing the underlying model instances and tokenizer.

| Class/Method | Role |
|--------------|------|
| `Engine.__init__` | Initializes `TurboMind` or `PytorchEngine` based on config [benchmark/profile_throughput.py:136-154]() |
| `Engine._inference` | Manages the asynchronous inference loop for concurrent requests [benchmark/profile_throughput.py:157-161]() |
| `Profiler.compute_metrics` | Aggregates session data into TTFT, TPOT, and throughput metrics [lmdeploy/profiler.py:48-103]() |

### Session Tracking

Each request is tracked through a `Session` object that records timing and token generation progress:

- `Session.tick(n_token)`: Records the timestamp and current token count [lmdeploy/profiler.py:22-24]().
- `Session.finish(status)`: Marks the request as SUCCESS or FAIL [lmdeploy/profiler.py:26-27]().
- `Profiler.save_csv()`: Exports results including `mean_ttft_ms`, `mean_tpot_ms`, and `request_throughput` [lmdeploy/profiler.py:139-173]().

### Specialized Benchmarking

- **Guided Decoding**: `benchmark_guided.py` measures overhead of JSON/Regex constraints. It focuses on **TPOT / ITL** (per-token latency) as the primary metric because constraints bias output length [benchmark/README.md:39-46]().
- **Chat Completion Sweep**: `benchmark_chat_completion.py` performs concurrency/RPS sweeps against OpenAI-compatible endpoints, recording latency traces for TTFT/ITL/TPOT [benchmark/benchmark_chat_completion.py:1-12]().

**Sources:** [benchmark/profile_throughput.py:134-175](), [benchmark/benchmark_guided.py:34-46](), [benchmark/benchmark_chat_completion.py:65-110](), [lmdeploy/profiler.py:9-173]()

## Real-time Monitoring and Metrics

LMDeploy includes a sophisticated metrics collection system for live monitoring, supporting console logging and Prometheus/Grafana integration.

### Metrics Collection Pipeline

The `MetricsProcessor` serves as a central hub for collecting statistics from the inference engines and API server.

```mermaid
graph TD
    subgraph "Data Generation"
        AsyncEngine["AsyncEngine<br/>lmdeploy/serve/core/async_engine.py"]
        Scheduler["Scheduler<br/>lmdeploy/pytorch/engine/scheduler.py"]
        BlockTrie["BlockTrie<br/>lmdeploy/pytorch/paging/block_trie.py"]
    end

    subgraph "Processor"
        MP["MetricsProcessor<br/>lmdeploy/metrics/metrics_processor.py"]
        MQueue["metrics_queue<br/>asyncio.Queue"]
    end

    subgraph "Loggers"
        LoggingLogger["LoggingStatLogger<br/>Console print()"]
        PrometheusLogger["PrometheusStatLogger<br/>Prometheus client"]
    end

    AsyncEngine -->|queue_update| MP
    Scheduler -->|update_schedule_stats| MP
    BlockTrie -->|stats.hit_rate| Scheduler
    MP --> MQueue
    MQueue -->|record_iteration| LoggingLogger
    MQueue -->|record_iteration| PrometheusLogger
```

**Sources:** [lmdeploy/metrics/metrics_processor.py:14-31](), [lmdeploy/metrics/loggers.py:34-131](), [lmdeploy/metrics/stats.py:90-94]()

### Core Metrics

The system tracks `SchedulerStats` and `RequestStats` to provide a complete view of system health:

- **Scheduler Metrics**: Tracks `num_running_reqs`, `num_waiting_reqs`, `gpu_cache_usage`, and `prefix_cache_hit_rate` [lmdeploy/metrics/stats.py:45-56]().
- **Request Metrics**: Tracks `arrival_time`, `first_token_time`, `lastest_token_time`, and `finish_reason` [lmdeploy/metrics/stats.py:123-133]().
- **Speculative Decoding Metrics**: Tracks `num_draft_tokens`, `num_accepted_tokens`, mean acceptance length, and per-position acceptance rates [lmdeploy/metrics/loggers.py:61-71](), [lmdeploy/metrics/loggers.py:80-95]().

**Sources:** [lmdeploy/metrics/stats.py:13-143](), [lmdeploy/metrics/loggers.py:34-130](), [lmdeploy/metrics/metrics_processor.py:84-90]()

---

