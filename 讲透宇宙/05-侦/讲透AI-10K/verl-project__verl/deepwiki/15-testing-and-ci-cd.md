<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl · page 15 Testing and CI/CD · fetched 2026-11-19 -->

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cpu_unit_tests.yml](.github/workflows/cpu_unit_tests.yml)
- [.github/workflows/e2e_ppo_trainer_megatron_sglang.yml](.github/workflows/e2e_ppo_trainer_megatron_sglang.yml)
- [.github/workflows/e2e_ppo_trainer_megatron_sglang_2.yml](.github/workflows/e2e_ppo_trainer_megatron_sglang_2.yml)
- [.github/workflows/e2e_ppo_trainer_megatron_vllm.yml](.github/workflows/e2e_ppo_trainer_megatron_vllm.yml)
- [.github/workflows/e2e_ppo_trainer_megatron_vllm_2.yml](.github/workflows/e2e_ppo_trainer_megatron_vllm_2.yml)
- [.github/workflows/gpu_unit_tests.yml](.github/workflows/gpu_unit_tests.yml)
- [.github/workflows/model.yml](.github/workflows/model.yml)
- [.github/workflows/reward_model_sglang.yml](.github/workflows/reward_model_sglang.yml)
- [.github/workflows/reward_model_vllm.yml](.github/workflows/reward_model_vllm.yml)
- [.github/workflows/sgl.yml](.github/workflows/sgl.yml)
- [.github/workflows/vllm.yml](.github/workflows/vllm.yml)
- [docs/advance/ppo_lora.rst](docs/advance/ppo_lora.rst)

</details>



## Purpose and Scope

This document describes the testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline for `verl`. It provides a high-level overview of test organization, GitHub Actions workflows, dynamic GPU runner provisioning, and code quality enforcement mechanisms. The testing infrastructure supports a production-ready RL framework across multiple hardware backends (NVIDIA and Ascend NPU) and distributed training engines (FSDP, Megatron, MindSpeed) [.github/workflows/vllm.yml:1-17](), [.github/workflows/model.yml:1-14]().

The CI system utilizes `uv` for environment synchronization and deterministic dependency management from a shared lock file [.github/workflows/vllm.yml:109-110]().

For detailed information, refer to the child pages:
- [Test Organization](#15.1)
- [GitHub Actions Workflows](#15.2)
- [Dynamic GPU Runners](#15.3)
- [Code Quality and Style](#15.4)

---

## Test Organization

The `verl` codebase organizes test suites into category-specific directories under `tests/`. Standard unit and integration tests reside in sub-namespaces mirroring the package structure, while special execution modes use prefixes such as `special_distributed`, `special_e2e`, `special_npu`, `special_sanity`, and `special_standalone` [.github/workflows/vllm.yml:8-13](). By default, tests assume a GPU environment unless the file is suffixed with `_on_cpu.py`, which targets Linux CPU environments [.github/workflows/vllm.yml:16-17]().

Diagram: Test Suite to Code Execution Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NS_CPU["CPU_Unit_Tests"]
        NS_DIST["Distributed_Multi_GPU_Tests"]
        NS_E2E["End_to_End_PPO_Training"]
        NS_VLLM_AGENT["vLLM_Agent_Loop_Tests"]
        NS_SGL_AGENT["SGLang_Agent_Loop_Tests"]
        NS_VLLM_ABORT["vLLM_Abort_Functionality_Tests"]
        NS_RM_VLLM["Reward_Model_vLLM_Tests"]
        NS_RM_SGL["Reward_Model_SGLang_Tests"]
    end

    subgraph "CodeEntitySpace"
        CE_CPU["tests/workers/rollout/test_vllm_cli_args_on_cpu.py"]
        CE_DIST["tests/special_distributed/test_fsdp_ckpt.py"]
        CE_MOD["tests/models/test_transformer.py"]
        CE_E2E["tests/special_e2e/run_ppo_trainer_megatron.sh"]
        CE_VLLM_AGENT["tests/experimental/agent_loop"]
        CE_SGL_AGENT["tests/experimental/agent_loop"]
        CE_VLLM_ABORT["tests/workers/rollout/rollout_vllm/test_vllm_abort.py"]
        CE_RM_VLLM_GENRM["tests/experimental/reward_loop/test_reward_model_genrm.py"]
        CE_RM_VLLM_DISRM["tests/experimental/reward_loop/test_reward_model_disrm.py"]
        CE_RM_SGL_GENRM["tests/experimental/reward_loop/test_reward_model_genrm.py"]
        CE_RM_SGL_DISRM["tests/experimental/reward_loop/test_reward_model_disrm.py"]
    end

    NS_CPU --> CE_CPU
    NS_DIST --> CE_DIST
    NS_DIST --> CE_MOD
    NS_E2E --> CE_E2E
    NS_VLLM_AGENT --> CE_VLLM_AGENT
    NS_SGL_AGENT --> CE_SGL_AGENT
    NS_VLLM_ABORT --> CE_VLLM_ABORT
    NS_RM_VLLM --> CE_RM_VLLM_GENRM
    NS_RM_VLLM --> CE_RM_VLLM_DISRM
    NS_RM_SGL --> CE_RM_SGL_GENRM
    NS_RM_SGL --> CE_RM_SGL_DISRM

    CE_DIST --> CMD_TR["torchrun --nproc_per_node=8"]
    CE_E2E --> CMD_UV["uv run --frozen --all-packages"]
    CE_VLLM_AGENT --> CMD_PYTEST_VLLM_AGENT["ROLLOUT_NAME=vllm uv run pytest -svvv"]
    CE_SGL_AGENT --> CMD_PYTEST_SGL_AGENT["ROLLOUT_NAME=sglang uv run pytest -svvv"]
    CE_VLLM_ABORT --> CMD_PYTEST_VLLM_ABORT["uv run pytest -v -s"]
    CE_RM_VLLM_GENRM --> CMD_PYTEST_RM_VLLM_GENRM["ROLLOUT_NAME=vllm uv run pytest -s -x"]
    CE_RM_VLLM_DISRM --> CMD_PYTEST_RM_VLLM_DISRM["ROLLOUT_NAME=vllm uv run pytest -s -x"]
    CE_RM_SGL_GENRM --> CMD_PYTEST_RM_SGL_GENRM["ROLLOUT_NAME=sglang uv run pytest -s -x"]
    CE_RM_SGL_DISRM --> CMD_PYTEST_RM_SGL_DISRM["ROLLOUT_NAME=sglang uv run pytest -s -x"]
```
Sources: [.github/workflows/vllm.yml:8-17](), [.github/workflows/model.yml:8-13](), [.github/workflows/model.yml:116-129](), [.github/workflows/vllm.yml:126-138](), [.github/workflows/vllm.yml:145-146](), [.github/workflows/sgl.yml:138-146](), [.github/workflows/reward_model_vllm.yml:118-123](), [.github/workflows/reward_model_sglang.yml:117-122]()

For details, see [Test Organization](#15.1).

---

## GitHub Actions Workflows

Continuous integration is driven by YAML workflow definitions located in `.github/workflows/` [.github/workflows/vllm.yml:21-23](). These include always-triggered CPU sanity checks, heavy multi-GPU unit tests (`model.yml`, `vllm.yml`, `sgl.yml`), and comprehensive end-to-end training pipelines (`e2e_ppo_trainer_megatron_vllm.yml`, `e2e_ppo_trainer_megatron_vllm_2.yml`, `e2e_ppo_trainer_megatron_sglang.yml`, `e2e_ppo_trainer_megatron_sglang_2.yml`) [.github/workflows/vllm.yml:21-30](), [.github/workflows/model.yml:33-54](), [.github/workflows/e2e_ppo_trainer_megatron_vllm.yml:32-88](), [.github/workflows/e2e_ppo_trainer_megatron_vllm_2.yml:32-88](), [.github/workflows/e2e_ppo_trainer_megatron_sglang.yml:32-87](), [.github/workflows/e2e_ppo_trainer_megatron_sglang_2.yml:32-87](). Additionally, dedicated workflows exist for reward model testing with different rollout backends (`reward_model_vllm.yml`, `reward_model_sglang.yml`) [.github/workflows/reward_model_vllm.yml:33-56](), [.github/workflows/reward_model_sglang.yml:33-55]().

Diagram: CI Workflow Execution Architecture
```mermaid
graph TD
    subgraph "Workflows"
        WF_SANITY[".github/workflows/sanity.yml"]
        WF_CPU_UNIT[".github/workflows/cpu_unit_tests.yml"]
        WF_GPU_UNIT[".github/workflows/gpu_unit_tests.yml"]
        WF_MODEL[".github/workflows/model.yml"]
        WF_VLLM[".github/workflows/vllm.yml"]
        WF_SGL[".github/workflows/sgl.yml"]
        WF_E2E_MEG_VLLM[".github/workflows/e2e_ppo_trainer_megatron_vllm.yml"]
        WF_E2E_MEG_VLLM_2[".github/workflows/e2e_ppo_trainer_megatron_vllm_2.yml"]
        WF_E2E_MEG_SGL[".github/workflows/e2e_ppo_trainer_megatron_sglang.yml"]
        WF_E2E_MEG_SGL_2[".github/workflows/e2e_ppo_trainer_megatron_sglang_2.yml"]
        WF_RM_VLLM[".github/workflows/reward_model_vllm.yml"]
        WF_RM_SGL[".github/workflows/reward_model_sglang.yml"]
    end

    subgraph "Setup_and_Runner"
        JOB_SETUP_CPU["setup job<br/>ubuntu-latest"]
        JOB_SETUP_GPU["setup job<br/>volcengine/vemlp-github-runner@v1"]
        RUNNER_CPU["runs-on: ubuntu-latest"]
        RUNNER_GPU["runs-on: L20x8 (dynamic)"]
    end

    subgraph "Execution_Commands"
        CMD_SANITY["uv run pytest tests/special_sanity"]
        CMD_CPU_UNIT["uv run pytest -s -x --asyncio-mode=auto tests/"]
        CMD_GPU_UNIT["uv run pytest -s -x --ignore-glob='*on_cpu.py' tests/"]
        CMD_MODEL["uv run pytest tests/models/test_transformer.py"]
        CMD_VLLM["uv run pytest tests/experimental/agent_loop"]
        CMD_SGL["uv run pytest tests/experimental/agent_loop (sglang)"]
        CMD_E2E_MEG_VLLM_RUN["bash tests/special_e2e/run_ppo_trainer_megatron.sh"]
        CMD_E2E_MEG_SGL_RUN["bash tests/special_e2e/run_ppo_trainer_megatron.sh (sglang)"]
        CMD_RM_VLLM["uv run pytest tests/experimental/reward_loop/"]
        CMD_RM_SGL["uv run pytest tests/experimental/reward_loop/ (sglang)"]
    end

    WF_SANITY --> JOB_SETUP_CPU
    WF_CPU_UNIT --> JOB_SETUP_CPU
    WF_GPU_UNIT --> JOB_SETUP_GPU
    WF_MODEL --> JOB_SETUP_GPU
    WF_VLLM --> JOB_SETUP_GPU
    WF_SGL --> JOB_SETUP_GPU
    WF_E2E_MEG_VLLM --> JOB_SETUP_GPU
    WF_E2E_MEG_VLLM_2 --> JOB_SETUP_GPU
    WF_E2E_MEG_SGL --> JOB_SETUP_GPU
    WF_E2E_MEG_SGL_2 --> JOB_SETUP_GPU
    WF_RM_VLLM --> JOB_SETUP_GPU
    WF_RM_SGL --> JOB_SETUP_GPU

    JOB_SETUP_CPU --> RUNNER_CPU
    JOB_SETUP_GPU --> RUNNER_GPU

    RUNNER_CPU --> CMD_SANITY
    RUNNER_CPU --> CMD_CPU_UNIT
    RUNNER_GPU --> CMD_GPU_UNIT
    RUNNER_GPU --> CMD_MODEL
    RUNNER_GPU --> CMD_VLLM
    RUNNER_GPU --> CMD_SGL
    RUNNER_GPU --> CMD_E2E_MEG_VLLM_RUN
    RUNNER_GPU --> CMD_E2E_MEG_SGL_RUN
    RUNNER_GPU --> CMD_RM_VLLM
    RUNNER_GPU --> CMD_RM_SGL
```
Sources: [.github/workflows/model.yml:68-115](), [.github/workflows/vllm.yml:82-138](), [.github/workflows/sgl.yml:82-131](), [.github/workflows/e2e_ppo_trainer_megatron_vllm.yml:110-147](), [.github/workflows/e2e_ppo_trainer_megatron_sglang.yml:108-145](), [.github/workflows/cpu_unit_tests.yml:84-118](), [.github/workflows/gpu_unit_tests.yml:103-139](), [.github/workflows/reward_model_vllm.yml:88-134](), [.github/workflows/reward_model_sglang.yml:86-123]()

For details, see [GitHub Actions Workflows](#15.2).

---

## Dynamic GPU Runners

To execute resource-intensive multi-GPU workloads (such as 8x L20 GPU test jobs) without static runner overhead, `verl` integrates with VolcEngine FaaS infrastructure via the `volcengine/vemlp-github-runner` action [.github/workflows/vllm.yml:90-96](). The `setup` job dynamically provisions a runner instance using a custom container image (`verl-ci-cn-beijing.cr.volces.com/verlai/verl:uv.cu130.dev5`), while a corresponding cleanup mechanism guarantees resource teardown [.github/workflows/vllm.yml:83](), [.github/workflows/vllm.yml:87-93](), [.github/workflows/gpu_unit_tests.yml:147-153]().

Sources: [.github/workflows/vllm.yml:83-96](), [.github/workflows/gpu_unit_tests.yml:147-153]()

For details, see [Dynamic GPU Runners](#15.3).

---

## Code Quality and Style

Code formatting, linting, and structural sanity checks are enforced via `pre-commit` hooks and validation workflows [.github/workflows/vllm.yml:21-22](). The codebase uses `Ruff` for linting and formatting, combined with `uv run --frozen` checks to guarantee that locked dependency sets remain consistent and free from dependency drift across all test environments [.github/workflows/model.yml:96-99](), [.github/workflows/vllm.yml:109-112]().

Sources: [.github/workflows/model.yml:96-99](), [.github/workflows/vllm.yml:109-112]()

For details, see [Code Quality and Style](#15.4).

---

## For More Information

- [Test Organization](#15.1)
- [GitHub Actions Workflows](#15.2)
- [Dynamic GPU Runners](#15.3)
- [Code Quality and Style](#15.4)

---

