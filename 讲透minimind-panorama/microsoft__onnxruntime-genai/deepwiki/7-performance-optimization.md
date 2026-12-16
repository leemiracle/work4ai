<!-- source: DeepWiki mcp.deepwiki.com · repo microsoft/onnxruntime-genai · page 7 Performance Optimization · fetched 2026-11-26 -->

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [benchmark/c/main.cpp](benchmark/c/main.cpp)
- [benchmark/c/options.cpp](benchmark/c/options.cpp)
- [benchmark/c/options.h](benchmark/c/options.h)
- [benchmark/c/resource_utils.h](benchmark/c/resource_utils.h)
- [benchmark/c/windows/resource_utils.cpp](benchmark/c/windows/resource_utils.cpp)
- [src/config_utils.cpp](src/config_utils.cpp)
- [src/config_utils.h](src/config_utils.h)

</details>



This page explains the performance optimization techniques available in ONNX Runtime GenAI. It covers hardware acceleration, memory management, graph optimization, input processing, and benchmarking to achieve maximum throughput and minimal latency during text generation.

## Hardware Acceleration

ONNX Runtime GenAI supports multiple execution providers (EPs) to accelerate inference on different hardware.

```mermaid
graph TD
    subgraph "Device Abstraction Architecture"
        App["Application"] --> Generator["Generator"]
        Generator --> Model["Model"]
        Model --> Config["Config"]
        Config --> ProviderOptions["Provider Options"]
        Model --> DeviceInterface["DeviceInterface"]
        DeviceInterface --> |"CPU"| CPU["CPUInterface"]
        DeviceInterface --> |"GPU"| CUDA["CUDAInterface"]
        DeviceInterface --> |"DirectML"| DML["DMLInterface"]
        DeviceInterface --> |"WebGPU"| WebGPU["WebGPUInterface"]
        DeviceInterface --> |"QNN"| QNN["QNNInterface"]
        DeviceInterface --> |"OpenVINO"| OpenVINO["OpenVINOInterface"]

        Model --> OrtSession["ORT Session"]
        Model --> |"Device-specific"| Allocator["Device Allocator"]
    end
```

Sources: [src/generators.h:110-110](), [src/models/model.h:100-100]()

### Execution Provider Selection

Execution providers can be selected and configured via the `genai_config.json` or through runtime overlays. The `SetProviderSessionOptions` function configures the right execution provider based on config options. For detailed information on specific EPs and their optimization flags, see [Execution Providers](#7.3).

```mermaid
flowchart LR
    subgraph "EP Configuration Flow"
        Config["Config JSON"] --> ParseConfig["Parse Config"]
        ParseConfig --> SetProvider["SetProviderSessionOptions()"]
        SetProvider --> CheckDevice["CPU/CUDA/DML/etc."]
        CheckDevice --> SetOptions["Set Provider Options"]
        SetOptions --> CreateSession["Create ORT Session"]
    end
```

Sources: [src/config.h:100-100]()

### Device Memory Management

Device memory is managed through the `DeviceInterface` abstraction. The code initializes device allocators lazily and ensures they persist for the lifetime of the application using a global lifecycle management pattern.

Sources: [.github/copilot-instructions.md:73-78]()

## KV Cache Optimization

Key-Value (KV) cache management is critical for performance in generative models. The system offers multiple KV cache strategies including `DefaultKeyValueCache`, `WindowedKeyValueCache`, and `ModelManagedKeyValueCache` for EPs like OpenVINO.

### Memory Sharing Optimization

The `past_present_share_buffer` optimization allocates a single buffer for both past and present key-value states, reducing memory usage and avoiding copying. This is particularly effective for greedy search (beam size 1).

### Windowed KV Cache

For long sequences, a windowed approach is implemented to limit memory usage by only keeping the most recent tokens' cached keys and values, enabling processing of sequences longer than the maximum context length.

### KV Cache Quantization

The KV cache can be quantized to reduce memory footprint and potentially improve performance. The `GetKvCacheQuantizationBits` function in `src/config_utils.h` retrieves the configured quantization bit-width (0, 4, or 8 bits) from the session options for a given execution provider. This allows for provider-specific KV cache quantization settings.

Sources: [src/config_utils.h:15-17](), [src/config_utils.cpp:19-57]()

## Graph Optimization

### Graph Capture

Graph capture (CUDA Graphs or DML Graphs) is a technique used to optimize the execution graph for repeated operations by reducing CPU launch overhead. It is enabled in the `State` class using a unique `graph_id_`.

```cpp
// src/models/model.cpp:24-86
if (params_->use_graph_capture) {
  std::random_device rd;
  std::mt19937 gen(rd());
  std::uniform_int_distribution<> dis(1, INT_MAX);
  graph_id_ = std::to_string(dis(gen));
}
```

### Session Options Optimization

Session options are tuned to optimize thread utilization and memory patterns. By default, the system limits intra-op threads to a maximum of 16 to prevent over-subscription on high-core systems.

## Continuous Generation and Decoding

Continuous text generation requires optimizations to minimize overhead between generations. The `Generator` class maintains state to avoid recomputing logits when they are already available from a previous step.

For advanced scenarios involving structured output, the system uses a `constrained_logits_processor`. For details, see [Constrained Decoding and Guidance](#7.4).

## Benchmarking and Debugging

To verify performance gains, the repository provides comprehensive benchmarking scripts and C++ tools. These tools measure Time To First Token (TTFT), token generation throughput, and peak memory consumption.

| Tool | Language | Purpose |
|---|---|---|
| `benchmark_e2e.py` | Python | End-to-end throughput and latency measurement |
| `model_benchmark` | C++ | Low-level performance profiling with generator reuse |

For detailed instructions on running benchmarks and interpreting metrics, see [Benchmarking](#7.1). For diagnosing performance bottlenecks or numerical issues, see [Debugging and Logging](#7.2).

### C++ Benchmark Tool (`benchmark/c/main.cpp`)

The C++ benchmark tool (`benchmark/c/main.cpp`) provides fine-grained control over benchmarking parameters, including prompt length, generation length, batch size, and the number of repetitions. It also supports profiling of prefill and generation phases using ONNX Runtime's profiling capabilities.

```mermaid
graph TD
    A[benchmark::Options] --> B{ParseOptionsFromCommandLine}
    B --> C{RunBenchmark}
    C --> D[OgaModel::Create]
    C --> E[OgaTokenizer::Create]
    C --> F[OgaGenerator::Create]
    F --> G[OgaGenerator::GenerateNextToken]
    G --> H[Timing Class]
    H --> I[ComputeStats]
    I --> J[WritePerTokenStats]
    I --> K[WriteE2EStats]
    C --> L[ScopedProfilingRuntimeOption]
    L --> M[OgaGenerator::SetRuntimeOption]
```
Sources: [benchmark/c/main.cpp:162-191](), [benchmark/c/main.cpp:32-49](), [benchmark/c/main.cpp:89-123](), [benchmark/c/main.cpp:125-137](), [benchmark/c/main.cpp:139-148](), [benchmark/c/main.cpp:51-78]()

The `benchmark::Options` struct [benchmark/c/options.h:14-37]() defines various parameters for the benchmark, such as `model_path`, `execution_provider`, `batch_size`, `num_tokens_to_generate`, and profiling flags (`profile_prefill`, `profile_generation`). These options are parsed from the command line by `ParseOptionsFromCommandLine` [benchmark/c/options.h:39-39]().

The `Timing` class [benchmark/c/main.cpp:32-49]() is used to measure the duration of operations, and `ComputeStats` [benchmark/c/main.cpp:89-123]() calculates statistics like average, standard deviation, and percentiles (p50, p90, p99) from these measurements. The `ScopedProfilingRuntimeOption` class [benchmark/c/main.cpp:51-78]() temporarily enables ONNX Runtime profiling for specific phases of the benchmark.

### Memory Monitoring

The C++ benchmark tool also includes utilities for monitoring memory usage. On Windows, `GetPeakWorkingSetSizeInBytes` [benchmark/c/resource_utils.h:10-10]() and `GetGpuMemoryUsage` [benchmark/c/resource_utils.h:14-20]() can be used to track peak working set size and GPU memory usage, respectively.

Sources: [benchmark/c/resource_utils.h:10-10](), [benchmark/c/windows/resource_utils.cpp:18-25](), [benchmark/c/resource_utils.h:14-20](), [benchmark/c/windows/resource_utils.cpp:27-79]()

### Logging and Value Stats
The logging system in `src/logging.cpp` allows for tracking `value_stats`, which provides min/max/mean/stddev for tensors to help identify numerical instabilities that might affect performance or accuracy.

## Best Practices for Performance

1.  **Generator Reuse**: In C++, use `OgaGenerator::RewindTo(0)` or the `--reuse_generator` flag in benchmarks to avoid reallocating KV caches.
2.  **Execution Provider Tuning**: Use `NvTensorRtRtx` for NVIDIA GPUs to leverage TensorRT optimizations.
3.  **Precision**: Use INT4 or FP16 models where possible to reduce memory bandwidth bottlenecks.
4.  **Monitoring**: Use the `BenchmarkRecord` format to export results for historical performance tracking.

Sources: [benchmark/c/options.cpp:58-60](), [benchmark/c/main.cpp:166-186]()

---

