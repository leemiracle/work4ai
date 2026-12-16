<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 7 Testing Infrastructure · fetched 2026-11-22 -->

# 7. Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/tests/README.md](experimental/lite/tests/README.md)
- [experimental/lite/tests/_test_harness/markers.py](experimental/lite/tests/_test_harness/markers.py)
- [experimental/lite/tests/_test_harness/pytest_worker.py](experimental/lite/tests/_test_harness/pytest_worker.py)
- [experimental/lite/tests/_test_harness/runner.py](experimental/lite/tests/_test_harness/runner.py)
- [experimental/lite/tests/conftest.py](experimental/lite/tests/conftest.py)
- [experimental/lite/tests/run_tests.sh](experimental/lite/tests/run_tests.sh)
- [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py](experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py)
- [experimental/lite/tests/unit/primitive/test_checkpoint_unit.py](experimental/lite/tests/unit/primitive/test_checkpoint_unit.py)
- [experimental/lite/tests/unit/primitive/test_init_device.py](experimental/lite/tests/unit/primitive/test_init_device.py)
- [experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py](experimental/lite/tests/unit/primitive/test_ops_data_trainstep_unit.py)
- [experimental/lite/tests/unit/runtime/test_local_validation_runner.py](experimental/lite/tests/unit/runtime/test_local_validation_runner.py)

</details>



The Megatron Lite (MLite) testing infrastructure provides a unified local-validation framework designed to ensure model correctness, primitive stability, and runtime reliability across different hardware generations (H100/GB200). It utilizes a centralized test harness that manages hardware profiles, distributed execution via `torchrun`, and strict result policies.

## Test Framework Overview

The primary entry point for validation is the `run_tests.sh` script, which wraps a Python-based orchestrator. The framework is designed to be zero-configuration for developers: adding a new test file under the `unit/` or `smoke/` directories automatically includes it in discovery without requiring manual registration in the runner [experimental/lite/tests/README.md:93-95]().

### Hardware Profiles
The harness automatically detects the visible hardware and selects a corresponding profile. If the hardware does not match a known reference, the suite exits to prevent misleading results on non-standard topologies.

| Visible Hardware | Default Profile | Behavior |
| :--- | :--- | :--- |
| 8x H100 (SM90) | `standard` | Runs CPU and Hopper-compatible tests [experimental/lite/tests/README.md:73]() |
| 4x GB200 (SM100) | `blackwell` | Runs Blackwell-specific tests [experimental/lite/tests/README.md:74]() |

### Execution Logic
The harness implements a tiered execution strategy to optimize resource usage:
*   **CPU Tests**: Tests without a `gpus` marker share a single pytest process to minimize overhead [experimental/lite/tests/README.md:125-127]().
*   **GPU Tests**: Tests requesting GPUs are isolated into separate `torchrun` or pytest processes. The harness restricts `CUDA_VISIBLE_DEVICES` to match the requested count [experimental/lite/tests/README.md:127-129]().
*   **Environment Sanitization**: The harness unsets distributed variables (e.g., `RANK`, `WORLD_SIZE`) and applies allowlisted overrides defined in the test markers [experimental/lite/tests/_test_harness/runner.py:57-78]().

### System Architecture Diagram
The following diagram illustrates the relationship between the shell entry point, the Python orchestrator, and the worker processes.

**Testing Infrastructure Execution Flow**
```mermaid
graph TD
    subgraph "Entry Layer"
        SH["run_tests.sh"] --> Runner["_test_harness/runner.py"]
    end

    subgraph "Orchestration Space"
        Runner --> Marker["markers.py: ExecutionSpec"]
        Runner --> Discovery["pytest --collect-only"]
        Discovery --> Plan["MLITE_TEST_PLAN_PATH"]
    end

    subgraph "Execution Space (Workers)"
        Plan --> Worker["_test_harness/pytest_worker.py"]
        Worker --> CPU["CPU Worker (Shared Process)"]
        Worker --> GPU["GPU Worker (torchrun isolated)"]
    end

    subgraph "Result Space"
        CPU --> Report["rank-N.json"]
        GPU --> Report
        Report --> Summary["runner.py: SuiteResult"]
    end
```
**Sources:** [experimental/lite/tests/run_tests.sh:14](), [experimental/lite/tests/_test_harness/runner.py:25-53](), [experimental/lite/tests/_test_harness/pytest_worker.py:92-106](), [experimental/lite/tests/conftest.py:26-48]()

## Execution Markers

MLite uses `pytest` markers to declare resource requirements and constraints. These are strictly enforced via `--strict-markers` [experimental/lite/tests/_test_harness/runner.py:47]().

*   `@pytest.mark.gpus(count, min_architecture="hopper")`: Requests a specific number of GPUs. Defaults to Hopper if not specified [experimental/lite/tests/_test_harness/markers.py:19-21]().
*   `@pytest.mark.env(NAME="value")`: Sets an allowlisted environment variable (e.g., `CUDA_DEVICE_MAX_CONNECTIONS`) for the duration of the test [experimental/lite/tests/_test_harness/markers.py:22-23]().
*   `@pytest.mark.timeout(seconds=N)`: Overrides the default 600-second suite timeout [experimental/lite/tests/_test_harness/markers.py:24-26]().
*   `@pytest.mark.optional`: Excludes the test from the default `run_tests.sh` flow; it must be targeted by path explicitly [experimental/lite/tests/README.md:96-98]().

**Sources:** [experimental/lite/tests/_test_harness/markers.py:18-30](), [experimental/lite/tests/README.md:99-123]()

## Test Categories

The suite is divided into two main hierarchies to balance development speed with integration confidence.

### 7.1 Unit Tests
Located in `tests/unit/`, these are focused tests for individual components.
*   **Model Units**: Verify static wiring, configuration logic, and contract adherence (e.g., QAT/R3 router replay).
*   **Primitive Units**: Test individual modules like Attention (GQA/MLA), MoE dispatchers, and custom kernels (e.g., Gated Delta Rule).
*   **Runtime Units**: Validate the `MegatronLiteRuntime` lifecycle, including checkpoint saving/loading and micro-batch loop orchestration [experimental/lite/tests/unit/primitive/test_checkpoint_unit.py:45-71]().

For details, see [Unit Tests](#7.1).

### 7.2 Smoke Tests & Benchmark Correctness
Located in `tests/smoke/`, these are end-to-end integration tests.
*   **Model Smokes**: Run short training steps for GLM-5, Kimi K2, and Qwen models to verify numerical stability and CP/TP/PP compatibility [experimental/lite/tests/smoke/model/glm5/lite/test_glm5_lite_cp_smoke.py:179-214]().
*   **Checkpoint Smokes**: Validate full save/load/export cycles, including FSDP2 offloading and distributed optimizer state.
*   **Bench Correctness**: A specialized tool (`correctness.py`) for comparing SHA256 fingerprints of weights and activations against reference implementations.

For details, see [Smoke Tests & Benchmark Correctness](#7.2).

## Result Policy

The framework enforces a strict "fail-fast" policy to maintain CI integrity:
1.  **Inconsistent Ranks**: If multiple ranks in a distributed test report different outcomes (e.g., Rank 0 passes, Rank 1 hangs), the test fails [experimental/lite/tests/README.md:129-130]().
2.  **Unexpected Skips**: Skips in mandatory suites (non-optional) result in a workflow failure [experimental/lite/tests/README.md:118-119]().
3.  **Outcome Integrity**: The worker generates an `outcome_digest` (SHA256) of all test results to ensure the runner receives a complete and untampered report from every rank [experimental/lite/tests/_test_harness/pytest_worker.py:78]().

**Sources:** [experimental/lite/tests/README.md:134-154](), [experimental/lite/tests/_test_harness/pytest_worker.py:56-79]()

## Code Entity Mapping

This diagram maps high-level testing concepts to the specific Python classes and functions that implement them.

**Testing Infrastructure Component Mapping**
```mermaid
graph LR
    subgraph "Logic Space"
        Discovery["Test Discovery"]
        MarkerDef["Marker Definition"]
        Execution["Process Isolation"]
        Reporting["Result Aggregation"]
    end

    subgraph "Code Entity Space"
        Discovery -- "calls" --> runner_resolve["runner.py: resolve_targets()"]
        MarkerDef -- "defined in" --> spec_class["markers.py: ExecutionSpec"]
        Execution -- "manages" --> worker_main["pytest_worker.py: main()"]
        Reporting -- "summarizes" --> result_class["runner.py: SuiteResult"]
    end
```
**Sources:** [experimental/lite/tests/_test_harness/runner.py:105-142](), [experimental/lite/tests/_test_harness/markers.py:38-53](), [experimental/lite/tests/_test_harness/pytest_worker.py:92-106]()

---

