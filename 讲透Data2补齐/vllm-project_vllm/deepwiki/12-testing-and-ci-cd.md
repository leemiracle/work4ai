<!-- source: DeepWiki mcp.deepwiki.com · repo vllm-project/vllm · page 12 Testing and CI/CD · fetched 2026-11-22 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/test-amd.yaml](.buildkite/test-amd.yaml)
- [.buildkite/test_areas/attention.yaml](.buildkite/test_areas/attention.yaml)
- [.buildkite/test_areas/basic_correctness.yaml](.buildkite/test_areas/basic_correctness.yaml)
- [.buildkite/test_areas/benchmarks.yaml](.buildkite/test_areas/benchmarks.yaml)
- [.buildkite/test_areas/disaggregated.yaml](.buildkite/test_areas/disaggregated.yaml)
- [.buildkite/test_areas/distributed.yaml](.buildkite/test_areas/distributed.yaml)
- [.buildkite/test_areas/engine.yaml](.buildkite/test_areas/engine.yaml)
- [.buildkite/test_areas/entrypoints.yaml](.buildkite/test_areas/entrypoints.yaml)
- [.buildkite/test_areas/expert_parallelism.yaml](.buildkite/test_areas/expert_parallelism.yaml)
- [.buildkite/test_areas/kernels.yaml](.buildkite/test_areas/kernels.yaml)
- [.buildkite/test_areas/lm_eval.yaml](.buildkite/test_areas/lm_eval.yaml)
- [.buildkite/test_areas/lora.yaml](.buildkite/test_areas/lora.yaml)
- [.buildkite/test_areas/misc.yaml](.buildkite/test_areas/misc.yaml)
- [.buildkite/test_areas/models_basic.yaml](.buildkite/test_areas/models_basic.yaml)
- [.buildkite/test_areas/models_distributed.yaml](.buildkite/test_areas/models_distributed.yaml)
- [.buildkite/test_areas/models_language.yaml](.buildkite/test_areas/models_language.yaml)
- [.buildkite/test_areas/models_multimodal.yaml](.buildkite/test_areas/models_multimodal.yaml)
- [.buildkite/test_areas/pytorch.yaml](.buildkite/test_areas/pytorch.yaml)
- [.buildkite/test_areas/quantization.yaml](.buildkite/test_areas/quantization.yaml)
- [.buildkite/test_areas/rust_frontend.yaml](.buildkite/test_areas/rust_frontend.yaml)
- [.buildkite/test_areas/spec_decode.yaml](.buildkite/test_areas/spec_decode.yaml)
- [.buildkite/test_areas/torch_abi.yaml](.buildkite/test_areas/torch_abi.yaml)
- [tests/v1/kv_connector/nixl_integration/run_accuracy_test.sh](tests/v1/kv_connector/nixl_integration/run_accuracy_test.sh)

</details>



## Purpose and Scope

This page provides a high-level overview of vLLM's testing infrastructure, CI pipelines, hardware-specific testing strategies, and validation tooling. vLLM relies on a comprehensive automated testing framework centered around Buildkite configurations located in `.buildkite/` to validate engine behavior, core operations, distributed execution, model accuracy, and serving APIs across multiple hardware accelerators [.buildkite/test_areas/engine.yaml:1-29](), [.buildkite/test_areas/kernels.yaml:1-15](), [.buildkite/test_areas/distributed.yaml:1-20](), [.buildkite/test_areas/lm_eval.yaml:1-16]().

As a parent page, this document summarizes core concepts and links to detailed child pages:
- [Test Organization and Infrastructure](#12.1) — Test categories, conftest fixtures, `VllmRunner`/`HfRunner` harnesses, and model test registries.
- [Buildkite CI Pipelines](#12.2) — Buildkite configuration, `test_areas` layout, test sharding, mirroring, and pipeline structure.
- [Hardware-Specific Testing](#12.3) — AMD GPU testing, Intel XPU jobs, CPU hardware tests, TPU testing, and hardware-specific overrides.
- [Model Correctness Validation and Benchmarking](#12.4) — `lm_eval`/`gsm8k` correctness suites, acceptance criteria, and benchmarking tools (`benchmark_serving`, throughput, latency, sweeps).
- [Developer Tooling and Governance](#12.5) — Pre-commit hooks, mypy tooling, GitHub Actions workflows, mergify automation, CODEOWNERS, agent skills (`.agents/`, `.claude/`), and contribution processes.

Sources: [.buildkite/test_areas/engine.yaml:1-29](), [.buildkite/test_areas/kernels.yaml:1-15](), [.buildkite/test_areas/distributed.yaml:1-20](), [.buildkite/test_areas/lm_eval.yaml:1-16]()

---

## Overview

CI test definitions are organized into area-specific YAML files under `.buildkite/test_areas/` [.buildkite/test_areas/engine.yaml:1-29](), [.buildkite/test_areas/kernels.yaml:1-15](). These configurations cover engine and V1 execution, core and specialized kernels, distributed communication, language and multimodal models, API entrypoints, speculative decoding, and correctness evaluation [.buildkite/test_areas/distributed.yaml:1-20](), [.buildkite/test_areas/models_basic.yaml:1-19](), [.buildkite/test_areas/models_multimodal.yaml:1-15](), [.buildkite/test_areas/entrypoints.yaml:26-41](), [.buildkite/test_areas/spec_decode.yaml:5-26](), [.buildkite/test_areas/lm_eval.yaml:5-16]().

Jobs pair execution commands with target device specifications, timeouts, and `source_file_dependencies` to optimize CI resource utilization through change-based test selection [.buildkite/test_areas/misc.yaml:5-39](), [.buildkite/test_areas/kernels.yaml:33-68](). Many NVIDIA-targeted jobs also declare AMD ROCm mirrors, while dedicated steps target CPU environments [.buildkite/test_areas/models_multimodal.yaml:137-149]().

Sources: [.buildkite/test_areas/engine.yaml:1-37](), [.buildkite/test_areas/kernels.yaml:1-68](), [.buildkite/test_areas/models_basic.yaml:1-19](), [.buildkite/test_areas/models_multimodal.yaml:100-149](), [.buildkite/test_areas/entrypoints.yaml:26-41](), [.buildkite/test_areas/spec_decode.yaml:5-26](), [.buildkite/test_areas/lm_eval.yaml:5-16]()

---

## CI Pipeline Architecture

Buildkite test-area files define logical groups of pipeline steps that typically depend on base container image builds [.buildkite/test_areas/misc.yaml:1-30](). Sharding strategies such as `automatic_shard` and `parallelism` distribute heavy suites across parallel worker pods [.buildkite/test_areas/misc.yaml:5-30](), [.buildkite/test_areas/kernels.yaml:35-39](), [.buildkite/test_areas/entrypoints.yaml:26-30]().

AMD ROCm mirrors translate NVIDIA jobs to AMD hardware targets using platform-specific overrides, such as custom device identifiers (`mi355_dpx`, `mi300_1`) and timeout adjustments [.buildkite/test_areas/misc.yaml:31-39](), [.buildkite/test_areas/distributed.yaml:28-34](), [.buildkite/test-amd.yaml:8-27]().

For deep dives into pipeline composition, layout, and sharding, see [Buildkite CI Pipelines](#12.2). Hardware-specific coverage is documented in [Hardware-Specific Testing](#12.3).

```mermaid
---
title: "Pipeline Configuration to Code Entities"
---
flowchart TD
  TestAreas["Test Area YAMLs"] --> EngineConfig[".buildkite/test_areas/engine.yaml"]
  TestAreas --> KernelConfig[".buildkite/test_areas/kernels.yaml"]
  TestAreas --> DistConfig[".buildkite/test_areas/distributed.yaml"]
  TestAreas --> EvalConfig[".buildkite/test_areas/lm_eval.yaml"]
  EngineConfig --> V1EngineTest["tests/v1/engine/"]
  KernelConfig --> CoreKernelTest["tests/kernels/core/"]
  DistConfig --> CommOpsTest["tests/distributed/test_comm_ops.py"]
  EvalConfig --> GSM8KTest["evals/gsm8k/test_gsm8k_correctness.py"]
```
Sources: [.buildkite/test_areas/engine.yaml:1-29](), [.buildkite/test_areas/kernels.yaml:1-15](), [.buildkite/test_areas/distributed.yaml:1-20](), [.buildkite/test_areas/lm_eval.yaml:1-16]()

---

## Test Areas and Step Configuration

Test suites are structured around specific vLLM subsystems. The table below outlines key configuration fields used across CI step definitions [.buildkite/test_areas/misc.yaml:5-39](), [.buildkite/test_areas/kernels.yaml:35-68]():

| Configuration Field | Role and Description |
|---|---|
| `label`, `key` | Identifies the step in the Buildkite UI and tracking system [.buildkite/test_areas/misc.yaml:5-9]() |
| `device`, `num_devices` | Selects hardware accelerator targets and device counts [.buildkite/test_areas/distributed.yaml:5-11]() |
| `timeout_in_minutes` | Enforces maximum job execution time limits [.buildkite/test_areas/misc.yaml:7-9]() |
| `source_file_dependencies` | Restricts job execution to PRs touching specified code paths [.buildkite/test_areas/misc.yaml:10-27]() |
| `automatic_shard`, `parallelism` | Scales test execution across multiple parallel worker nodes [.buildkite/test_areas/misc.yaml:5-9](), [.buildkite/test_areas/kernels.yaml:35-39]() |
| `commands` | Defines shell commands and `pytest` execution targets [.buildkite/test_areas/misc.yaml:28-30]() |
| `mirror` | Configures platform-specific hardware mirrors (e.g., AMD ROCm) [.buildkite/test_areas/misc.yaml:31-39]() |

For comprehensive CI configuration details, see [Buildkite CI Pipelines](#12.2).

Sources: [.buildkite/test-amd.yaml:8-27](), [.buildkite/test_areas/misc.yaml:5-39](), [.buildkite/test_areas/kernels.yaml:35-68](), [.buildkite/test_areas/distributed.yaml:5-20]()

---

## Hardware-Specific Testing Infrastructure

Testing spans multiple hardware platforms, including NVIDIA GPUs (Hopper, Blackwell, L4), AMD ROCm accelerators (MI300, MI355), and CPU executors [.buildkite/test_areas/misc.yaml:5-39](), [.buildkite/test_areas/kernels.yaml:35-82](), [.buildkite/test_areas/models_multimodal.yaml:137-149](). Platform-specific execution requirements are managed via step overrides and environment variables [.buildkite/test-amd.yaml:8-27]().

```mermaid
---
title: "Hardware Target Mapping to Test Scripts"
---
flowchart LR
  CoreOps["Core Kernels Test"] --> KernelJob[".buildkite/test_areas/kernels.yaml"]
  KernelJob --> NvidiaDevice["h200_35gb"]
  KernelJob --> AmdDevice["mi300_1"]
  ProcessorTests["Multimodal Processor"] --> CpuJob[".buildkite/test_areas/models_multimodal.yaml"]
  CpuJob --> CpuDevice["cpu-medium"]
  EvalTests["GSM8K Correctness"] --> EvalJob[".buildkite/test_areas/lm_eval.yaml"]
  EvalJob --> EvalNvidia["tests/evals/gsm8k/test_gsm8k_correctness.py"]
  EvalJob --> EvalAmd["tests/evals/gsm8k/test_gsm8k_correctness.py"]
```
Sources: [.buildkite/test_areas/kernels.yaml:35-82](), [.buildkite/test_areas/models_multimodal.yaml:137-149](), [.buildkite/test_areas/lm_eval.yaml:5-32]()

For platform-specific configuration and execution rules, consult [Hardware-Specific Testing](#12.3).

Sources: [.buildkite/test_areas/kernels.yaml:35-82](), [.buildkite/test_areas/models_multimodal.yaml:137-149](), [.buildkite/test_areas/lm_eval.yaml:5-32]()

---

## Relationship to Other Subsystems

The test suites map directly to vLLM's internal architectural layers:
- **Engine & V1 Core:** Validated via engine and asynchronous scheduler integration tests [.buildkite/test_areas/engine.yaml:5-120]()
- **Kernels & IR:** Covered by low-level `csrc/` and Triton operator test targets [.buildkite/test_areas/kernels.yaml:1-50]()
- **Distributed & Communication:** Tested using multi-device communication and process group verification suites [.buildkite/test_areas/distributed.yaml:5-108]()
- **Models & Multimodal:** Verified through initialization checks, language generation benchmarks, and multimodal processors [.buildkite/test_areas/models_basic.yaml:5-19](), [.buildkite/test_areas/models_multimodal.yaml:5-15]()
- **Serving APIs:** Validated via OpenAI-compatible API server integration tests [.buildkite/test_areas/entrypoints.yaml:54-103]()

For correctness metrics and benchmarking strategies, see [Model Correctness Validation and Benchmarking](#12.4). For development workflows and governance rules, refer to [Developer Tooling and Governance](#12.5).

Sources: [.buildkite/test_areas/engine.yaml:39-120](), [.buildkite/test_areas/kernels.yaml:5-50](), [.buildkite/test_areas/distributed.yaml:5-108](), [.buildkite/test_areas/models_language.yaml:5-43](), [.buildkite/test_areas/lm_eval.yaml:5-16](), [.buildkite/test_areas/entrypoints.yaml:54-103](), [.buildkite/test_areas/models_multimodal.yaml:5-15]()

---

