<!-- source: DeepWiki mcp.deepwiki.com · repo flashinfer-ai/flashinfer · page 10 Testing and Validation · fetched 2026-11-17 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/docker-tags.yml](ci/docker-tags.yml)
- [scripts/test_sharding/pytest_plugin.py](scripts/test_sharding/pytest_plugin.py)
- [tests/attention/test_mla_wrapper_autotune.py](tests/attention/test_mla_wrapper_autotune.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/experimental/test_mok_bf16.py](tests/experimental/test_mok_bf16.py)
- [tests/experimental/test_mok_bf16_distributed.py](tests/experimental/test_mok_bf16_distributed.py)
- [tests/infra/test_helpers/cuda_matmul.py](tests/infra/test_helpers/cuda_matmul.py)
- [tests/infra/test_helpers/parametrize.py](tests/infra/test_helpers/parametrize.py)
- [tests/trace/test_batch_attention_run_reference_correctness.py](tests/trace/test_batch_attention_run_reference_correctness.py)

</details>



FlashInfer maintains a comprehensive testing and validation infrastructure to ensure correctness, performance, and reliability across its multi-backend, multi-architecture high-performance kernel library for LLM inference. This infrastructure encompasses unit and integration tests, statistical validation, parameterized matrix expansions, and continuous integration (CI) automation to verify kernel functionality, API contracts, and artifact integrity across GPU architectures ranging from SM 7.5 through 12.x [tests/conftest.py:28-76](), [tests/infra/test_helpers/parametrize.py:107-170]().

This page provides a high-level overview of the testing philosophy, infrastructure categories, and CI automation. For extensive technical details and procedural descriptions, refer to the child pages: [Unit and Integration Tests](#10.1) and [Continuous Integration](#10.2).

---

## Testing Philosophy

FlashInfer’s testing strategy is tailored to the challenges of high-performance GPU kernel development with the following focal points:

- **Correctness Validation:** Kernel outputs are verified against reference implementations or mathematically precise results using tolerance-aware comparisons (`torch.testing.assert_close`), accommodating floating-point precisions (FP32, FP16, BF16, FP8, FP4) and non-deterministic accumulation [tests/attention/test_mla_wrapper_autotune.py:140-150]().
- **Statistical Testing:** Sampling operations (Top-K, Top-P, Min-P) are tested to verify probability distributions and adherence to expected statistical behaviors [tests/conftest.py:85-95]().
- **Parameter Matrix Coverage:** Parameterized testing frameworks support both regular test subsets and full Cartesian parameter expansions via custom pytest options like `--full` [tests/infra/test_helpers/parametrize.py:107-170]().
- **Artifact and JIT Integrity:** JIT compilation specs, cache tracking (`_MISSING_JIT_CACHE_MODULES`), and pre-compiled CUDA `.cubin` binary validation ensure reliable binary execution [tests/conftest.py:40-112]().

Sources: [tests/conftest.py:40-112](), [tests/infra/test_helpers/parametrize.py:107-170](), [tests/attention/test_mla_wrapper_autotune.py:140-150]()

---

## Test Infrastructure Overview

The core testing infrastructure combines diversified test types, validation methodologies, and execution controls coordinated via pytest plugins and helper modules.

```mermaid
graph TB
    subgraph "Test Types"
        UNIT["Unit Tests<br/>Location: tests/"]
        INTEGRATION["Integration Tests<br/>Multi-component validation"]
        STATISTICAL["Statistical Tests<br/>Sampling correctness"]
    end
    
    subgraph "Validation Methods"
        CORRECTNESS["Correctness Validation<br/>torch.testing.assert_close()"]
        JIT_TRACK["JIT Cache Tracking<br/>_MISSING_JIT_CACHE_MODULES"]
        PARAM["Matrix Parametrization<br/>parametrize_product()"]
    end
    
    subgraph "Execution Control"
        PYTEST["pytest<br/>Test runner"]
        PLUGIN["pytest_plugin.py<br/>Sharding & JSON reporting"]
        CONFIG["tests/conftest.py<br/>Fixtures & torch.compile"]
    end
    
    UNIT --> CORRECTNESS
    UNIT --> JIT_TRACK
    INTEGRATION --> PARAM
    
    UNIT --> PYTEST
    INTEGRATION --> PYTEST
    STATISTICAL --> PYTEST
    
    PYTEST --> CONFIG
    PYTEST --> PLUGIN
```

**Key components:**
- **Unit and Integration Tests** reside under `tests/` and test individual kernels, attention wrappers, GEMM/MoE components, and sampling pipelines [tests/conftest.py:28-95]().
- **Parametrization Framework** (`tests/infra/test_helpers/parametrize.py`) provides `parametrize_product` and pairwise product reduction for exploring complex kernel configuration spaces efficiently [tests/infra/test_helpers/parametrize.py:43-113]().
- **Test Sharding and Telemetry** (`scripts/test_sharding/pytest_plugin.py`) communicates test execution state, node selection, and progress through atomic JSON files [scripts/test_sharding/pytest_plugin.py:1-55]().

Sources: [tests/conftest.py:28-95](), [tests/infra/test_helpers/parametrize.py:43-113](), [scripts/test_sharding/pytest_plugin.py:1-55]()

---

## Test Categories and Organization

FlashInfer organizes tests by functional subsystem to streamline maintenance and execution:

| Category | Test Location | Key Features and Scope |
| :--- | :--- | :--- |
| **Attention** | `tests/attention/` | Paged KV-cache, MLA wrappers, Blackwell FMHA, and autotune contracts [tests/attention/test_mla_wrapper_autotune.py:1-45]() |
| **GEMM / MoE** | `tests/moe/` | Mixture of Experts routing, MoK training graphs, and fused GEMM backends [tests/experimental/test_mok_bf16.py:1-15]() |
| **Sampling & Ops** | `tests/sampling/` | Top-K, Top-P, Min-P sampling validation and auxiliary operations [tests/conftest.py:85-95]() |
| **Trace & Infrastructure** | `tests/trace/` | Operation schemas (`fi_trace`), reference correctness, and trace application tests [tests/trace/test_batch_attention_run_reference_correctness.py:1-38]() |

Sources: [tests/conftest.py:85-95](), [tests/attention/test_mla_wrapper_autotune.py:1-45](), [tests/experimental/test_mok_bf16.py:1-15](), [tests/trace/test_batch_attention_run_reference_correctness.py:1-38]()

---

## Continuous Integration and Automation

FlashInfer’s CI and test sharding architecture manages large test suites efficiently across distributed environments:
- **JSON-based Sharding:** The pytest sharding plugin (`scripts/test_sharding/pytest_plugin.py`) collects test nodes, manages node selection files, and writes atomic JSON results without parsing terminal output [scripts/test_sharding/pytest_plugin.py:1-55]().
- **Custom Markers:** Test items support specialized markers such as `shard_group`, `node_exclusive`, `long_running`, `gpu_exclusive`, and `host_memory_heavy` for optimal task scheduling [scripts/test_sharding/pytest_plugin.py:57-88]().
- **JIT and Compilation Checks:** Global conftest hooks track missing JIT cache entries and optionally monkeypatch functions for `torch.compile` validation [tests/conftest.py:40-192]().

Sources: [tests/conftest.py:40-192](), [scripts/test_sharding/pytest_plugin.py:1-88]()

---

## Child Pages & Detailed Documentation

For comprehensive technical details, see the child pages:
- [Unit and Integration Tests](#10.1) — Document test suites, correctness validation, statistical testing, conftest/fixtures, CPU-only contract tests under `tests/cpu`, and test sharding.
- [Continuous Integration](#10.2) — Explain CI workflows, automated testing, Blackwell kernel tests, targeted testing/CI bot, API-diff/doc checks, and the xfails reporting system.

---

# Diagrams Bridging Natural Language to Code Entities

```mermaid
flowchart TD
    subgraph "Natural Language Concepts"
        NL_Attention["Attention & MLA Testing"]
        NL_MoE["MoE & Quantized GEMM Testing"]
        NL_Trace["Operation Trace & Schema Validation"]
    end

    subgraph "Code Entity Space"
        TestsAttention["tests/attention/test_mla_wrapper_autotune.py"]
        TestsMoE["tests/experimental/test_mok_bf16.py"]
        TestsTrace["tests/trace/test_batch_attention_run_reference_correctness.py"]
        Conftest["tests/conftest.py"]
        Parametrize["tests/infra/test_helpers/parametrize.py"]
    end

    NL_Attention --> TestsAttention
    NL_MoE --> TestsMoE
    NL_Trace --> TestsTrace

    TestsAttention --> Conftest
    TestsMoE --> Parametrize
    TestsTrace --> Conftest
```

```mermaid
flowchart TB
    subgraph "Execution & Sharding Pipeline"
        ShardingPlugin["scripts/test_sharding/pytest_plugin.py"]
        PytestRunner["pytest Test Runner"]
        JITRegistry["tests/conftest.py (_MISSING_JIT_CACHE_MODULES)"]
        ParametrizeProduct["tests/infra/test_helpers/parametrize.py (parametrize_product)"]
    end

    ShardingPlugin --> PytestRunner
    PytestRunner --> JITRegistry
    PytestRunner --> ParametrizeProduct
```

Sources: [tests/conftest.py:40-50](), [tests/infra/test_helpers/parametrize.py:107-115](), [scripts/test_sharding/pytest_plugin.py:30-88](), [tests/attention/test_mla_wrapper_autotune.py:1-25]()

---

