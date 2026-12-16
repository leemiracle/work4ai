<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 17 Performance Benchmarking · fetched 2026-11-17 -->

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/defs/examples/serve/test_configs/Qwen3-30B-A3B-FP8.yml](tests/integration/defs/examples/serve/test_configs/Qwen3-30B-A3B-FP8.yml)
- [tests/integration/defs/examples/serve/test_serve.py](tests/integration/defs/examples/serve/test_serve.py)
- [tests/integration/defs/perf/README.md](tests/integration/defs/perf/README.md)
- [tests/integration/defs/perf/_model_paths.py](tests/integration/defs/perf/_model_paths.py)
- [tests/integration/defs/perf/base_perf_pytorch.csv](tests/integration/defs/perf/base_perf_pytorch.csv)
- [tests/integration/defs/perf/pytorch_model_config.py](tests/integration/defs/perf/pytorch_model_config.py)
- [tests/integration/defs/perf/sanity_perf_check.py](tests/integration/defs/perf/sanity_perf_check.py)
- [tests/integration/defs/perf/test_perf.py](tests/integration/defs/perf/test_perf.py)
- [tests/integration/defs/perf/utils.py](tests/integration/defs/perf/utils.py)
- [tests/integration/test_lists/qa/llm_perf_core.yml](tests/integration/test_lists/qa/llm_perf_core.yml)
- [tests/integration/test_lists/qa/llm_spark_func.yml](tests/integration/test_lists/qa/llm_spark_func.yml)
- [tests/integration/test_lists/qa/llm_spark_perf.yml](tests/integration/test_lists/qa/llm_spark_perf.yml)
- [tests/integration/test_lists/test-db/l0_perf.yml](tests/integration/test_lists/test-db/l0_perf.yml)

</details>





## Purpose and Scope

TensorRT-LLM’s performance benchmarking infrastructure provides integration tests and baseline comparisons for assessing inference performance across models and GPU configurations. This parent page maps the main pieces of that system; detailed implementation and operational guidance is in the linked child pages. [tests/integration/defs/perf/test_perf.py:15-18]()

- For test architecture and execution flow, see [Performance Testing Framework](#17.1).
- For PyTorch backend settings and model-specific benchmark configurations, see [Backend-Specific Performance Configuration](#17.2).
- For metric extraction, thresholds, and regression detection, see [Performance Metrics and Regression Detection](#17.3).

Sources: `[tests/integration/defs/perf/test_perf.py:15-18]()` `[tests/integration/defs/perf/README.md:4-8]()`

## Performance Benchmarking Architecture

The framework brings together test cases, model-specific configuration, metric definitions, and result comparison. Test lists select cases according to hardware conditions; `test_perf.py` imports the model configuration and performance-test utilities; and `PerfMetricType` names the kinds of measurements used by the framework. [tests/integration/test_lists/qa/llm_perf_core.yml:25-43]() [tests/integration/defs/perf/test_perf.py:34-42]() [tests/integration/defs/perf/utils.py:90-120]()

**Diagram: Benchmark concepts mapped to code entities**

```mermaid
flowchart LR
    TestLists["Hardware-conditioned test lists"]
    CoreYaml["llm_perf_core.yml"]
    PerfTest["test_perf.py"]
    ModelConfig["get_model_yaml_config"]
    PyConfig["pytorch_model_config.py"]
    Metrics["PerfMetricType"]
    PerfUtils["utils.py"]
    Baseline["base_perf_pytorch.csv"]
    Sanity["SanityPerfCheck"]

    TestLists --> CoreYaml
    CoreYaml --> PerfTest
    PerfTest --> ModelConfig
    ModelConfig --> PyConfig
    PerfTest --> Metrics
    Metrics --> PerfUtils
    Baseline --> Sanity
```

Sources: `[tests/integration/test_lists/qa/llm_perf_core.yml:25-43]()` `[tests/integration/defs/perf/test_perf.py:34-42]()` `[tests/integration/defs/perf/pytorch_model_config.py:55-69]()` `[tests/integration/defs/perf/utils.py:90-120]()` `[tests/integration/defs/perf/base_perf_pytorch.csv:1-5]()` `[tests/integration/defs/perf/sanity_perf_check.py:23-30]()`

## Performance Testing Framework

`test_perf.py` is the integration-test entry point for performance cases and imports shared utilities, model-path definitions, and `get_model_yaml_config`. The test lists express benchmark cases through parameters such as model, input/output lengths, concurrency, and GPU or parallelism settings. See [Performance Testing Framework](#17.1) for details about `PerfTestConfig`, `MultiMetricPerfTest`, and execution flow. [tests/integration/defs/perf/test_perf.py:34-42]() [tests/integration/test_lists/qa/llm_perf_core.yml:33-43]()

Sources: `[tests/integration/defs/perf/test_perf.py:34-42]()` `[tests/integration/test_lists/qa/llm_perf_core.yml:33-43]()`

## Backend-Specific Performance Configuration

`get_model_yaml_config` returns configuration for a model label and starts with common settings before applying model-pattern-specific overrides. The shown examples include settings for CUDA graphs, attention and MoE backends, KV cache, and speculative decoding. See [Backend-Specific Performance Configuration](#17.2) for PyTorch configuration, LoRA cases, and distributed or disaggregated benchmark topics. [tests/integration/defs/perf/pytorch_model_config.py:55-69]() [tests/integration/defs/perf/pytorch_model_config.py:77-111]() [tests/integration/defs/perf/pytorch_model_config.py:114-121]()

Sources: `[tests/integration/defs/perf/pytorch_model_config.py:55-69]()` `[tests/integration/defs/perf/pytorch_model_config.py:77-121]()`

## Performance Metrics and Regression Detection

`PerfMetricType` covers latency, throughput, build, memory, engine-size, and KV-cache measurements. The repository includes a PyTorch baseline CSV with metric names, thresholds, and recorded values, plus `SanityPerfCheck`, which compares target and baseline CSVs and reports differences. See [Performance Metrics and Regression Detection](#17.3) for extraction, threshold behavior, and regression workflows. [tests/integration/defs/perf/utils.py:90-120]() [tests/integration/defs/perf/base_perf_pytorch.csv:1-5]() [tests/integration/defs/perf/sanity_perf_check.py:23-41]() [tests/integration/defs/perf/sanity_perf_check.py:74-89]()

| Measurement area | Example `PerfMetricType` values |
|---|---|
| Latency | `INFERENCE_TIME`, `FIRST_TOKEN_TIME`, `INTER_TOKEN_TIME` |
| Throughput | `TOTAL_OUTPUT_THROUGHPUT`, `SEQ_THROUGHPUT` |
| Memory and artifacts | `INFERENCE_PEAK_GPU_MEMORY`, `KV_CACHE_SIZE`, `ENGINE_SIZE` |
| Build resources | `BUILD_TIME`, `BUILD_PEAK_CPU_MEMORY`, `BUILD_PEAK_GPU_MEMORY` |

Sources: `[tests/integration/defs/perf/utils.py:95-120]()`

## Test Configuration and Database

YAML test lists define performance cases and conditions such as GPU count, compute capability, and test stage. For example, `l0_perf.yml` selects a pre-merge PyTorch case under hardware and environment conditions, while `llm_perf_core.yml` groups broader cases by GPU capability and count. [tests/integration/test_lists/test-db/l0_perf.yml:1-16]() [tests/integration/test_lists/qa/llm_perf_core.yml:4-43]()

**Diagram: Hardware selection mapped to test-list entities**

```mermaid
flowchart TD
    Hardware["GPU count and capability"]
    L0["l0_perf.yml"]
    Core["llm_perf_core.yml"]
    Spark["llm_spark_perf.yml"]
    Case["perf/test_perf.py::test_perf"]
    ModelPaths["MODEL_PATH_DICT"]
    YAMLConfig["get_model_yaml_config"]

    Hardware --> L0
    Hardware --> Core
    Hardware --> Spark
    L0 --> Case
    Core --> Case
    Spark --> Case
    Case --> ModelPaths
    Case --> YAMLConfig
```

Sources: `[tests/integration/test_lists/test-db/l0_perf.yml:3-16]()` `[tests/integration/test_lists/qa/llm_perf_core.yml:4-43]()` `[tests/integration/test_lists/qa/llm_spark_perf.yml:1-17]()` `[tests/integration/defs/perf/_model_paths.py:15-29]()` `[tests/integration/defs/perf/pytorch_model_config.py:55-69]()`

Sources: `[tests/integration/test_lists/test-db/l0_perf.yml:3-16]()` `[tests/integration/test_lists/qa/llm_perf_core.yml:4-43]()` `[tests/integration/test_lists/qa/llm_spark_perf.yml:1-17]()`

## Summary

Performance benchmarking connects hardware-conditioned test selection, model-aware configuration, typed metrics, and baseline comparisons. Use the child pages for implementation details: [Performance Testing Framework](#17.1), [Backend-Specific Performance Configuration](#17.2), and [Performance Metrics and Regression Detection](#17.3). [tests/integration/test_lists/qa/llm_perf_core.yml:25-43]() [tests/integration/defs/perf/pytorch_model_config.py:55-69]() [tests/integration/defs/perf/utils.py:90-120]() [tests/integration/defs/perf/sanity_perf_check.py:74-89]()

Sources: `[tests/integration/test_lists/qa/llm_perf_core.yml:25-43]()` `[tests/integration/defs/perf/pytorch_model_config.py:55-69]()` `[tests/integration/defs/perf/utils.py:90-120]()` `[tests/integration/defs/perf/sanity_perf_check.py:74-89]()`

---

