<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/evalscope · page 6 Performance Testing System · fetched 2026-11-28 -->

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

