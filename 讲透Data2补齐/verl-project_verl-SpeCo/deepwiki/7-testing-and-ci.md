<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 7 Testing and CI · fetched 2026-11-22 -->

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ci/README.md](ci/README.md)
- [ci/run_example_test.sh](ci/run_example_test.sh)
- [tests/examples/test_ci_example_runner.py](tests/examples/test_ci_example_runner.py)
- [verl_speco/models/__init__.py](verl_speco/models/__init__.py)

</details>



The verl-SpeCo repository implements a three-layer Continuous Integration (CI) strategy designed to balance rapid pull-request feedback with comprehensive hardware-specific validation. The strategy spans CPU-only unit tests for logic and configuration, and self-hosted GPU/NPU environments for full-scale speculative decoding training examples.

### CI Strategy Overview

The testing infrastructure is divided into six primary workflow layers, as defined in `ci/README.md` [ci/README.md:3-10]():

1.  **CPU Unit Tests**: Required PR checks (`cpu_unit_tests.yml`) that run without installing the repository or using accelerator runtimes [ci/README.md:5-5]().
2.  **GPU Example Tests**: Scheduled and manual runs (`gpu_vllm_unit_tests.yml`, `gpu_sglang_unit_tests.yml`) that execute full training scripts for EAGLE3 or DFLASH using vLLM or SGLang backends on NVIDIA hardware [ci/README.md:6-7]().
3.  **GPU Training Smoke Tests**: Standalone tests (`gpu_drafter_training_smoke.yml`) for algorithms like EAGLE-1/2, Domino, and P-EAGLE [ci/README.md:8-8]().
4.  **NPU Example Tests**: PR, push, and scheduled runs (`npu_vllm_unit_tests.yml`, `npu_sglang_unit_tests.yml`) targeting Ascend NPU hardware [ci/README.md:9-10]().

#### CI Workflow Architecture

The following diagram illustrates the relationship between the GitHub Actions workflows and the underlying test suites.

**CI Execution Flow**
```mermaid
graph TD
    subgraph "GitHub Actions"
        CPU["cpu_unit_tests.yml"]
        GPU["gpu_vllm_unit_tests.yml"]
        NPU["npu_vllm_unit_tests.yml"]
    end

    subgraph "Test Suites"
        UT["tests/compat, tests/config, tests/integration"]
        EX["examples/*.sh"]
    end

    subgraph "Runners"
        UBN["ubuntu-latest (GitHub)"]
        G_RUN["self-hosted, gpu"]
        N_RUN["self-hosted, linux-aarch64-a2-8"]
    end

    CPU -->|pytest| UT
    CPU -->|bash -n| EX
    CPU --> UBN

    GPU -->|run_example_test.sh| EX
    GPU --> G_RUN

    NPU -->|run_example_test.sh| EX
    NPU --> N_RUN
```
**Sources:** [ci/README.md:3-15](), [tests/examples/test_ci_example_runner.py:65-75](), [tests/examples/test_ci_example_runner.py:95-108]()

---

### CPU-Based Unit and Integration Testing

The CPU suite focuses on verifying the "contract" between verl-SpeCo and its dependencies. A critical step in this workflow is checking out the pinned version of upstream `verl` defined in `REQUIRED_VERL.txt` to ensure version compatibility [tests/examples/test_ci_example_runner.py:100-100]().

Key test directories include:
*   `tests/compat`: Ensures the verl version contract is maintained [tests/examples/test_ci_example_runner.py:105-105]().
*   `tests/config`: Validates Hydra configuration overlays and `speco_trainer.yaml` [tests/examples/test_ci_example_runner.py:106-106]().
*   `tests/integration`: Tests the internal interfaces for `vllm_runtime`, `oldlogprob_runtime`, and drafter training backends [tests/examples/test_ci_example_runner.py:108-108]().

For a detailed guide on running these tests locally and understanding the specific contract checks, see **[Unit and Integration Test Suite (#7.1)]**.

**Sources:** [ci/README.md:58-65](), [tests/examples/test_ci_example_runner.py:95-110]()

---

### Hardware CI: GPU and NPU

The hardware CI layers utilize a dispatcher script, `ci/run_example_test.sh`, to map platform/backend/drafter combinations to specific example scripts in the `examples/` directory [ci/run_example_test.sh:8-38]().

#### Environment Configuration
Hardware runners require pre-configured environments. The workflows look for models and data in standardized paths (e.g., `/home/runner/models`) but allow overrides via environment variables [ci/README.md:35-42]().

| Variable | Description |
| :--- | :--- |
| `SPECO_TARGET_MODEL` | Path to the base LLM (e.g., Qwen2.5-7B) [ci/run_example_test.sh:46-46]() |
| `SPECO_EAGLE3_DRAFT_MODEL` | Path to the initial EAGLE3 drafter weights [ci/run_example_test.sh:60-60]() |
| `SPECO_TRAIN_FILE` | Path to the training dataset (Parquet) [ci/run_example_test.sh:47-47]() |
| `SPECO_ACCELERATOR_COUNT` | Number of devices to use (defaults to 8 on NPU) [ci/README.md:17-19]() |

#### NPU Specifics
The NPU workflow includes specialized environment setup for Ascend devices, including `HCCL` port ranges and `ASCEND_RT_VISIBLE_DEVICES` calculation based on the requested accelerator count [ci/run_example_test.sh:100-120]().

For details on triggering these workflows, managing runner labels, and overriding Hydra arguments for hardware runs, see **[Hardware CI: GPU and NPU Example Tests (#7.2)]**.

**Sources:** [ci/README.md:12-19](), [ci/run_example_test.sh:81-127](), [tests/examples/test_ci_example_runner.py:113-123]()

---

### Mapping: CI Logic to Code Entities

The following diagram maps the CI workflow logic to the specific shell scripts and configuration entities used to execute them.

**CI-to-Code Entity Mapping**
```mermaid
graph LR
    subgraph "CI Entrypoints"
        workflow_gpu["gpu_vllm_unit_tests.yml"]
        workflow_npu["npu_vllm_unit_tests.yml"]
    end

    subgraph "Dispatcher Logic"
        dispatcher["ci/run_example_test.sh"]
    end

    subgraph "Target Scripts"
        vllm_script["examples/run_qwen3-8b_drafter_eagle3_vllm.sh"]
        npu_script["examples/run_qwen3-8b_drafter_eagle3_vllm_npu.sh"]
    end

    subgraph "Hydra Overrides"
        overrides["overrides array in run_example_test.sh"]
    end

    workflow_gpu -->|calls| dispatcher
    workflow_npu -->|calls| dispatcher
    dispatcher -->|selects| vllm_script
    dispatcher -->|selects| npu_script
    dispatcher -->|injects| overrides
    overrides -->|modifies| speco_trainer["actor_rollout_ref.rollout.drafter"]
```
**Sources:** [ci/run_example_test.sh:9-35](), [ci/run_example_test.sh:137-171](), [tests/examples/test_ci_example_runner.py:126-127]()

---

