<!-- source: DeepWiki mcp.deepwiki.com · repo NVIDIA/TensorRT-LLM · page 5 Testing Infrastructure · fetched 2026-11-19 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jenkins/scripts/generate_timeout_xml.py](jenkins/scripts/generate_timeout_xml.py)
- [jenkins/scripts/test_rerun.py](jenkins/scripts/test_rerun.py)
- [tests/integration/defs/accuracy/references/cnn_dailymail.yaml](tests/integration/defs/accuracy/references/cnn_dailymail.yaml)
- [tests/integration/defs/accuracy/references/gsm8k.yaml](tests/integration/defs/accuracy/references/gsm8k.yaml)
- [tests/integration/defs/accuracy/references/mmlu.yaml](tests/integration/defs/accuracy/references/mmlu.yaml)
- [tests/integration/defs/accuracy/test_disaggregated_serving.py](tests/integration/defs/accuracy/test_disaggregated_serving.py)
- [tests/integration/defs/accuracy/test_llm_api_pytorch.py](tests/integration/defs/accuracy/test_llm_api_pytorch.py)
- [tests/integration/defs/agg_unit_mem_df.csv](tests/integration/defs/agg_unit_mem_df.csv)
- [tests/integration/defs/conftest.py](tests/integration/defs/conftest.py)
- [tests/integration/defs/disaggregated/test_disaggregated.py](tests/integration/defs/disaggregated/test_disaggregated.py)
- [tests/integration/defs/pytest.ini](tests/integration/defs/pytest.ini)
- [tests/integration/defs/test_e2e.py](tests/integration/defs/test_e2e.py)
- [tests/integration/defs/test_unittests.py](tests/integration/defs/test_unittests.py)
- [tests/integration/defs/utils/periodic_junit.py](tests/integration/defs/utils/periodic_junit.py)
- [tests/integration/test_lists/qa/llm_function_core.txt](tests/integration/test_lists/qa/llm_function_core.txt)
- [tests/integration/test_lists/test-db/l0_a10.yml](tests/integration/test_lists/test-db/l0_a10.yml)
- [tests/integration/test_lists/test-db/l0_b200.yml](tests/integration/test_lists/test-db/l0_b200.yml)
- [tests/integration/test_lists/test-db/l0_dgx_b200.yml](tests/integration/test_lists/test-db/l0_dgx_b200.yml)
- [tests/integration/test_lists/test-db/l0_dgx_b300.yml](tests/integration/test_lists/test-db/l0_dgx_b300.yml)
- [tests/integration/test_lists/test-db/l0_dgx_h100.yml](tests/integration/test_lists/test-db/l0_dgx_h100.yml)
- [tests/integration/test_lists/test-db/l0_dgx_h200.yml](tests/integration/test_lists/test-db/l0_dgx_h200.yml)
- [tests/integration/test_lists/test-db/l0_gb200_multi_gpus.yml](tests/integration/test_lists/test-db/l0_gb200_multi_gpus.yml)
- [tests/integration/test_lists/test-db/l0_h100.yml](tests/integration/test_lists/test-db/l0_h100.yml)
- [tests/integration/test_lists/test-db/l0_rtx_pro_6000.yml](tests/integration/test_lists/test-db/l0_rtx_pro_6000.yml)
- [tests/integration/test_lists/waives.txt](tests/integration/test_lists/waives.txt)
- [tests/test_common/s3_output.py](tests/test_common/s3_output.py)
- [tests/test_common/s3_output_hooks.py](tests/test_common/s3_output_hooks.py)
- [tests/unittest/_torch/flashinfer/test_trtllm_flashinfer_symbol_collision.py](tests/unittest/_torch/flashinfer/test_trtllm_flashinfer_symbol_collision.py)
- [tests/unittest/conftest.py](tests/unittest/conftest.py)
- [tests/unittest/pytest.ini](tests/unittest/pytest.ini)
- [tests/unittest/test_s3_output.py](tests/unittest/test_s3_output.py)
- [tests/unittest/tools/test_periodic_junit.py](tests/unittest/tools/test_periodic_junit.py)
- [tests/unittest/tools/test_test_to_stage_mapping.py](tests/unittest/tools/test_test_to_stage_mapping.py)
- [tests/unittest/tools/test_unittest_culprits.py](tests/unittest/tools/test_unittest_culprits.py)

</details>



## Purpose and Scope

This document provides a high-level overview of the comprehensive testing infrastructure of TensorRT-LLM, which validates code quality, accuracy, performance, and disaggregated serving capabilities across diverse NVIDIA GPU platforms (such as H100, B200, GB200, and A10) [tests/integration/test_lists/test-db/l0_h100.yml:1-18](), [tests/integration/test_lists/test-db/l0_b200.yml:1-18](). The testing framework encompasses test organization, YAML-based test databases, pytest orchestration, accuracy benchmarks, performance profiling, and test waiver tracking [tests/integration/test_lists/waives.txt:1-56]().

As this is a parent page, it introduces the major subsystems and summarizes their design. For deep technical details, please refer to the dedicated child pages:
- [Test Framework Overview and Architecture](#5.1) — For details on test organization, execution flow, `conftest` setup, session reuse/prefetch helpers, and pytest configuration.
- [Accuracy Testing Framework](#5.2) — For details on accuracy tests against benchmarks like MMLU, GSM8K, CNN/DailyMail, MMMU, and LongBench, including `LlmapiAccuracyTestHarness` [tests/integration/defs/accuracy/test_llm_api_pytorch.py:55-59]() and reference YAML files.
- [Performance Testing Framework](#5.3) — For details on performance test execution, `PerfTestConfig`, `MultiMetricPerfTest`, metric collection, and disaggregated performance testing.
- [Test Configuration and Test Database](#5.4) — For details on YAML-based test database files, hardware-specific test lists (`l0_h100.yml`, `l0_b200.yml`, etc.), coverage-based test selection, and conditional execution.
- [Test Waives and Known Issues](#5.5) — For details on the `waives.txt` system for tracking known test failures, merging mechanisms, and hardware-specific waiver applications.

---

## 5.1 Test Framework Overview and Architecture

The TensorRT-LLM test framework is structured around pytest and organizes test suites into unit, integration, accuracy, performance, and stress categories. Test execution flows through pre-configured session hooks, shared fixture setups, and multi-process MPI session managers [tests/integration/defs/accuracy/test_llm_api_pytorch.py:66-86](). Conftest files establish shared parameters, device counts, and environment variables across test nodes.

For comprehensive details on test organization, execution flow, and architecture, see [Test Framework Overview and Architecture](#5.1).

Sources: [tests/integration/defs/accuracy/test_llm_api_pytorch.py:66-86]()

---

## 5.2 Accuracy Testing Framework

Accuracy tests validate output correctness across model versions, quantization modes (e.g., FP8, NVFP4), and decoding algorithms (e.g., EAGLE-3, MTP, DSpark) [tests/integration/defs/accuracy/references/gsm8k.yaml:3-49](). These tests verify that accuracy metrics meet expected thresholds on benchmark datasets like MMLU, GSM8K, CNN/DailyMail, MMMU, and LongBench. The framework leverages a structured test harness centered around the `LlmapiAccuracyTestHarness` class [tests/integration/defs/accuracy/test_llm_api_pytorch.py:55-59](), which orchestrates model loading, inference runs, and metrics extraction.

Reference accuracy scores and configurations are stored in YAML files such as `gsm8k.yaml` and `mmlu.yaml` under accuracy references, providing a canonical baseline for continuous integration and regression testing [tests/integration/defs/accuracy/references/gsm8k.yaml:1-189]().

For extensive details on accuracy test organization, benchmarks, and configuration, see [Accuracy Testing Framework](#5.2).

Sources: [tests/integration/defs/accuracy/test_llm_api_pytorch.py:55-59](), [tests/integration/defs/accuracy/references/gsm8k.yaml:1-189]()

---

## 5.3 Performance Testing Framework

Performance tests focus on measuring throughput, latency, and resource utilization for models across various backends and hardware configurations. They employ classes like `PerfTestConfig` and `MultiMetricPerfTest` to configure test parameters and gather multiple metrics.

The framework supports multi-node and disaggregated setups, reflecting real-world deployment scenarios with separated context and generation stages and complex IPC transports (e.g., UCX, NIXL). Throughput benchmarking tools like `trtllm-bench` and helper runners (e.g., `BenchRunner` in `test_e2e.py`) automate workload generation and reporting [tests/integration/defs/test_e2e.py:88-187]().

For a comprehensive understanding of performance test execution and metric collection, see [Performance Testing Framework](#5.3).

Sources: [tests/integration/defs/test_e2e.py:88-187]()

---

## 5.4 Test Configuration and Test Database

TensorRT-LLM employs a YAML-based test database system located under the directory `tests/integration/test_lists/test-db/`. These test database files specify collections of tests grouped by hardware configuration and environment. For example, files like `l0_h100.yml` and `l0_b200.yml` define tests to be run on specific GPU systems, filtered by system properties such as system GPU count, GPU model wildcards, Linux distributions, and backend types (`pytorch` or `cpp`) [tests/integration/test_lists/test-db/l0_h100.yml:1-18](), [tests/integration/test_lists/test-db/l0_b200.yml:1-18](), [tests/integration/test_lists/test-db/l0_dgx_b200.yml:1-20]().

The test database system supports coverage-based test selection (CBTS) and selective execution criteria for flexible, efficient testing [tests/integration/test_lists/test-db/l0_dgx_b200.yml:1-38]().

#### Diagram: Test Database Selection Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
    TestingRequirement["Requirement: Run H100 Pre-Merge PyTorch Tests"]
    end

    subgraph "Code Entity Space"
    TestDB["l0_h100.yml<br/>(tests/integration/test_lists/test-db/)"]
    ConditionBlock["condition"]

    Ranges["ranges:<br/>system_gpu_count: gte/lte"]
    Wildcards["wildcards:<br/>gpu: '*h100*'"]
    Terms["terms:<br/>stage: pre_merge"]

    TestList["tests:<br/>- unittest/_torch/attention<br/>- accuracy/test_llm_api_pytorch.py"]

    TestDB --> ConditionBlock
    ConditionBlock --> Ranges
    ConditionBlock --> Wildcards
    ConditionBlock --> Terms
    TestDB --> TestList
    
    TestSelector["Pytest collection<br/>matches hardware config"]
    FilteredTests["Filtered test list<br/>for test execution"]
    end

    TestingRequirement -.-> TestDB
    TestDB --> TestSelector
    TestSelector --> FilteredTests
```
Sources: [tests/integration/test_lists/test-db/l0_h100.yml:1-18](), [tests/integration/test_lists/test-db/l0_b200.yml:1-18](), [tests/integration/test_lists/test-db/l0_dgx_b200.yml:1-20]()

For detailed information on database schemas, hardware mappings, and conditional execution, see [Test Configuration and Test Database](#5.4).

Sources: [tests/integration/test_lists/test-db/l0_h100.yml:1-18](), [tests/integration/test_lists/test-db/l0_b200.yml:1-18]()

---

## 5.5 Test Waives and Known Issues

Known failures, flaky tests, or hardware-specific limitations are tracked via a waiver file `waives.txt` located at `tests/integration/test_lists/waives.txt`. This text file lists test identifiers (pytest node ids), associated skip markers, and references to internal bug tracking tickets (e.g., `https://nvbugs/5748664`) [tests/integration/test_lists/waives.txt:1-56](). During test collection, pytest hooks parse this file and apply skip markers to matching tests to avoid spurious CI failures and manage known issues gracefully.

The waiver system supports merging multiple waive lists and filtering by hardware type so that waivers can be customized per GPU architecture [tests/integration/test_lists/waives.txt:1-56]().

#### Diagram: Waiver System Processing Flow
```mermaid
graph TB
    subgraph "Natural Language Space"
    WaiverReq["Requirement: Skip flaky test (bug linked)"]
    end

    subgraph "Code Entity Space"
    WaiveFile["waives.txt<br/>(tests/integration/test_lists/)"]
    Entry["TestPath + SKIP + (nvbugs/ID)"]

    PytestHook["pytest_collection_modifyitems hook"]

    MatchedWaives["Matched waive entries"]
    PytestMarker["pytest.mark.skip(reason)"]

    TestCollection["pytest test collection"]
    SkippedTests["Tests marked SKIPPED in results"]
    end

    WaiverReq -.-> WaiveFile
    WaiveFile --> Entry
    Entry --> PytestHook
    PytestHook --> MatchedWaives
    MatchedWaives --> PytestMarker
    PytestMarker --> TestCollection
    TestCollection --> SkippedTests
```
Sources: [tests/integration/test_lists/waives.txt:1-56](), [tests/integration/test_lists/qa/llm_function_core.txt:1-79]()

For details on waive mechanisms and issue tracking workflows, see [Test Waives and Known Issues](#5.5).

Sources: [tests/integration/test_lists/waives.txt:1-56]()

---

## Summary Diagram: Testing Infrastructure Ecosystem

```mermaid
graph LR
  subgraph "Test Subsystems"
    NLAccuracy["Accuracy Tests"]
    NLPerformance["Performance Tests"]
    NLIntegration["Integration & Disaggregated Tests"]
    NLConfigDB["Test Configuration DB"]
    NLWaivers["Waiver System"]
  end

  subgraph "Core Code Entities"
    AccuracyHarness["LlmapiAccuracyTestHarness<br/>(test_llm_api_pytorch.py)"]
    PerfTestConfig["PerfTestConfig & MultiMetricPerfTest"]
    DisaggUtils["ProcessWrapper & run_disagg_server<br/>(disagg_test_utils.py)"]
    TestDBYAML["YAML Test DB Files<br/>(l0_h100.yml, l0_b200.yml)"]
    WaiveTxt["waives.txt<br/>(Known failures & bug links)"]
  end

  NLAccuracy --> AccuracyHarness
  NLPerformance --> PerfTestConfig
  NLIntegration --> DisaggUtils
  NLConfigDB --> TestDBYAML
  NLWaivers --> WaiveTxt
```
Sources: [tests/integration/defs/accuracy/test_llm_api_pytorch.py:55-59](), [tests/integration/defs/disaggregated/test_disaggregated.py:40-50](), [tests/integration/test_lists/test-db/l0_h100.yml:1-18](), [tests/integration/test_lists/waives.txt:1-56]()

---

## References

- [tests/integration/test_lists/test-db/l0_h100.yml:1-18]()
- [tests/integration/test_lists/test-db/l0_b200.yml:1-18]()
- [tests/integration/test_lists/test-db/l0_dgx_b200.yml:1-20]()
- [tests/integration/test_lists/test-db/l0_a10.yml:1-15]()
- [tests/integration/test_lists/waives.txt:1-56]()
- [tests/integration/test_lists/qa/llm_function_core.txt:1-79]()
- [tests/integration/defs/accuracy/test_llm_api_pytorch.py:55-59]()
- [tests/integration/defs/accuracy/references/gsm8k.yaml:1-189]()
- [tests/integration/defs/disaggregated/test_disaggregated.py:40-131]()
- [tests/integration/defs/test_e2e.py:88-187]()

---

