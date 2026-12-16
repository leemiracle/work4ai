<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 6 Testing Infrastructure · fetched 2026-11-22 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/conftest.py](tests/conftest.py)
- [tests/test_import_boundaries.py](tests/test_import_boundaries.py)
- [tests/test_router.py](tests/test_router.py)
- [tests/test_verl_backend.py](tests/test_verl_backend.py)
- [tests/verl_fake_runtime.py](tests/verl_fake_runtime.py)

</details>



The `verl-mint` test suite is designed to validate the entire stack from low-level data contracts and lazy-loading boundaries to complex RL training loops. The infrastructure utilizes a combination of **Fake Backends** to test the control plane without heavy dependencies and a **Fake Runtime** to simulate veRL's distributed execution.

## Testing Philosophy and Structure

The testing strategy is divided into three primary tiers:

1.  **Unit Tests & Logic Validation**: Located in `tests/`, these verify the `BackendRouter`, session lifecycle, and strict import boundaries to ensure the client SDK remains lightweight.
2.  **Mocked Backend Integration**: Uses `verl_fake_runtime.py` to simulate complex training behaviors (PPO, GRPO, DPO) and checkpointing without requiring a Ray cluster or GPUs.
3.  **End-to-End Smoke Tests**: Located in `scripts/`, these run full server-client interactions using both real and fake backends.

### Component Relationship Map

The following diagram illustrates how the testing infrastructure bridges the gap between the `MintService` logic and the simulated execution environments.

**Test Component Architecture**
```mermaid
graph TD
    subgraph "Test Suite (tests/)"
        TR["test_router.py"]
        TIB["test_import_boundaries.py"]
        TVB["test_verl_backend.py"]
    end

    subgraph "Simulated Environment"
        FTB["FakeTrainingBackend"]
        FIB["FakeInferenceBackend"]
        VFR["verl_fake_runtime.py"]
    end

    subgraph "Core System"
        BR["BackendRouter"]
        VTB["VerlTrainingBackend"]
        MS["MintService"]
    end

    TR -->|Instantiates| FTB
    TR -->|Tests| BR
    TVB -->|Uses| VFR
    TVB -->|Tests| VTB
    TIB -->|Validates| MS
    BR -->|Routes to| FTB
```
**Sources:** [tests/test_router.py:162-184](), [tests/test_verl_backend.py:62-70](), [tests/verl_fake_runtime.py:21-80]()

---

## Core Test Modules

### 1. Router and Session Logic
The `test_router.py` file serves as the primary validation for the `BackendRouter`. It uses `FakeTrainingBackend` and `FakeInferenceBackend` to ensure that session handles are correctly managed and that `TrainOpRequest` payloads are properly dispatched.

*   **Key Entities**: `FakeTrainingBackend` [tests/test_router.py:66-71](), `FakeInferenceBackend` [tests/test_router.py:47-48]().
*   **Coverage**: Session opening/closing, checkpoint URI resolution, and capability reporting.

For details, see [Unit Tests](#6.1).

### 2. Import Boundary Enforcement
A critical requirement of `verl-mint` is that the client-side SDK does not pull in heavy server-side dependencies like `torch`, `ray`, or `verl`. The `test_import_boundaries.py` script programmatically checks `sys.modules` to ensure that top-level imports remain "clean".

*   **Logic**: It verifies that `import verl_mint` does not trigger the loading of `verl_mint.backends.verl` [tests/test_import_boundaries.py:8-16]().
*   **Client Surface**: It scans `scripts/client_*_smoke.py` to ensure they do not import server-only classes like `MintService` [tests/test_import_boundaries.py:29-53]().

### 3. veRL Simulation (Fake Runtime)
To test the `VerlTrainingBackend` without a Ray cluster, the suite uses a "Fake Runtime". This module provides stubs that mimic the behavior of veRL's distributed runners.

**Fake Runtime Entity Mapping**
```mermaid
graph LR
    subgraph "Code Entities (verl_fake_runtime.py)"
        VFR_PPO["run_ppo()"]
        VFR_FT["FakeTrainer"]
        VFR_FR["FakeRollout"]
    end

    subgraph "System Roles"
        SR_PPO["PPO Job Runner"]
        SR_TRAIN["Training Engine"]
        SR_INF["Inference Engine"]
    end

    VFR_PPO -.->|Simulates| SR_PPO
    VFR_FT -.->|Simulates| SR_TRAIN
    VFR_FR -.->|Simulates| SR_INF
```
**Sources:** [tests/verl_fake_runtime.py:10-14](), [tests/verl_fake_runtime.py:21-28](), [tests/verl_fake_runtime.py:80-82]()

*   **`FakeTrainer`**: Implements `train_step`, `ppo_step`, and `grpo_step`, returning deterministic loss values and incrementing internal step counters [tests/verl_fake_runtime.py:32-46]().
*   **`run_ppo`**: A standalone function that records calls to `RUN_PPO_CALLS` to verify that the backend correctly passes Hydra configurations and overrides [tests/verl_fake_runtime.py:10-14]().

For details, see [veRL Backend Tests and Fake Runtime](#6.2).

---

## Testing Infrastructure Summary

| Feature | Implementation | File Reference |
| :--- | :--- | :--- |
| **Backend Mocking** | `FakeTrainingBackend` | [tests/test_router.py:66]() |
| **Inference Mocking** | `FakeInferenceBackend` | [tests/test_router.py:47]() |
| **Dependency Isolation** | `test_top_level_import_does_not_load_verl_backend` | [tests/test_import_boundaries.py:8]() |
| **Distributed RL Simulation** | `verl_fake_runtime.py` | [tests/verl_fake_runtime.py:1]() |
| **Batch Adaptation** | `test_verl_batch_adapter_builds_dataproto` | [tests/test_verl_backend.py:42]() |

**Sources:** [tests/test_router.py:47-71](), [tests/test_import_boundaries.py:8-16](), [tests/verl_fake_runtime.py:1-86](), [tests/test_verl_backend.py:42-55]()

---

