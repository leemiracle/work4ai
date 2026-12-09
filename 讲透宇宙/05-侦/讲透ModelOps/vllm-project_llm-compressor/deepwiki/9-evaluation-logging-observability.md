<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/llm-compressor · page 9 Evaluation, Logging & Observability · fetched 2026-11-28 -->

# Evaluation, Logging & Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/llmcompressor/logger.py](src/llmcompressor/logger.py)
- [src/llmcompressor/utils/metric_logging.py](src/llmcompressor/utils/metric_logging.py)
- [tests/lmeval/configs/awq_nvfp4.yaml](tests/lmeval/configs/awq_nvfp4.yaml)
- [tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml](tests/lmeval/configs/int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/configs/w4a16_actorder_weight.yaml](tests/lmeval/configs/w4a16_actorder_weight.yaml)
- [tests/lmeval/configs/w4a16_awq_sym.yaml](tests/lmeval/configs/w4a16_awq_sym.yaml)
- [tests/lmeval/configs/w4a16_gptq.yaml](tests/lmeval/configs/w4a16_gptq.yaml)
- [tests/lmeval/configs/w4a4_nvfp4.yaml](tests/lmeval/configs/w4a4_nvfp4.yaml)
- [tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_fp8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml](tests/lmeval/vl_configs/vl_int8_w8a8_dynamic_per_token.yaml)
- [tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml](tests/lmeval/vl_configs/vl_nvfp4_fp8.yaml)
- [tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml](tests/lmeval/vl_configs/vl_w4a16_actorder_weight.yaml)
- [tests/unit/test_logger.py](tests/unit/test_logger.py)

</details>



## Purpose and Scope

This parent page provides a high-level overview of how `llm-compressor` measures compressed model accuracy, monitors runtime resource usage during optimization, and tracks performance across benchmarks. The observability and evaluation subsystem ensures that compressed models retain high fidelity against their base counterparts while providing rich telemetry for debugging and profiling.

For detailed information on each sub-topic, refer to the child pages:
- [Model Evaluation & Metrics](#9.1) — Accuracy assessment using `lm_eval`, recovery thresholds, caching, and vLLM-backed validation.
- [Logging & Monitoring](#9.2) — Loguru configuration, `CompressionLogger` telemetry, GPU memory tracking, and performance measurement.
- [Benchmarks & Research Notes](#9.3) — Performance profiling benchmarks and research accuracy sweep artifacts.

---

## Model Evaluation & Metrics

Validating model quality post-compression is critical to ensure that techniques like quantization or sparsity do not degrade downstream task accuracy. The evaluation framework automates comparison against uncompressed base models using `lm-evaluation-harness` and enforces strict recovery thresholds.

### Evaluation & Recovery Workflow

The following diagram bridges the natural language concepts of accuracy validation to their corresponding code entities in the test suite:

**Evaluation Code Mapping**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        A[""Base Model Evaluation""] --> B[""Compressed Model Evaluation""]
        B --> C[""Recovery Ratio Check""]
    end

    subgraph "CodeEntitySpace"
        D[""TestLmmEval.test_lm_eval()""] --> E[""_eval_base_model()""]
        E --> F[""_eval_compressed_model()""]
        F --> G[""_validate_recovery()""]
    end

    A -.-> D
    B -.-> F
    C -.-> G
```
**Sources:** [tests/lmeval/test_lmeval.py:153-187](), [tests/lmeval/test_lmeval.py:221-308]()

For a comprehensive guide on setting up evaluation configs, using cached results, and running multimodal evaluations, see [Model Evaluation & Metrics](#9.1).

---

## Logging & Monitoring

During the compression and optimization loop (such as GPTQ or AWQ calibration), tracking resource consumption, layer-wise error (SQNR), and execution time is essential for diagnosing bottlenecks and memory pressure.

### Telemetry & Logging Architecture

The following diagram maps logging and monitoring concepts to their implementation in the codebase:

**Logging Code Mapping**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        H[""Console Logging""] --> I[""Metrics Telemetry""]
        I --> J[""GPU Memory Tracking""]
    end

    subgraph "CodeEntitySpace"
        K[""configure_logger()""] --> L[""LoggerConfig""]
        L --> M[""CompressionLogger""]
        M --> N[""_get_visible_devices()""]
    end

    H -.-> K
    I -.-> M
    J -.-> N
```
**Sources:** [src/llmcompressor/logger.py:65-76](), [src/llmcompressor/utils/metric_logging.py:18-37]()

For detailed documentation on configuring `loguru`, parsing structured logs, tracking device memory, and measuring optimization runtimes, see [Logging & Monitoring](#9.2).

---

## Benchmarks & Research Notes

The codebase includes specialized benchmarking scripts and research artifacts to measure subgraph execution overhead, tracing efficiency, and experimental accuracy sweeps across model families.

For details on the `benchmarks/` directory (such as subgraph tracing benchmarks) and research sweep documentation, see [Benchmarks & Research Notes](#9.3).

---

