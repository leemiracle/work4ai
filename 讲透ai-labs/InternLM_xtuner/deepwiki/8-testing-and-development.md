<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 8 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/v1/config/sft_qwen3p5.py](examples/v1/config/sft_qwen3p5.py)
- [examples/v1/scripts/run_sft.sh](examples/v1/scripts/run_sft.sh)
- [tests/conftest.py](tests/conftest.py)
- [tests/datasets/test_openai_tokenize_fn.py](tests/datasets/test_openai_tokenize_fn.py)
- [tests/datasets/test_openai_tokenize_fn_empty.py](tests/datasets/test_openai_tokenize_fn_empty.py)
- [tests/datasets/test_qwen35_vl_tokenize_fn.py](tests/datasets/test_qwen35_vl_tokenize_fn.py)
- [tests/datasets/test_qwen3_vl_tokenize_fn.py](tests/datasets/test_qwen3_vl_tokenize_fn.py)
- [tests/loss/test_ce_loss.py](tests/loss/test_ce_loss.py)
- [tests/model/test_qwen3_5.py](tests/model/test_qwen3_5.py)
- [tests/model/test_qwen3_5_dense.py](tests/model/test_qwen3_5_dense.py)
- [tests/model/test_qwen3_tile_embedding.py](tests/model/test_qwen3_tile_embedding.py)
- [xtuner/_testing/patch_rollout_config.py](xtuner/_testing/patch_rollout_config.py)
- [xtuner/_testing/testcase.py](xtuner/_testing/testcase.py)
- [xtuner/v1/data_proto/messages/qwen35_chat.py](xtuner/v1/data_proto/messages/qwen35_chat.py)
- [xtuner/v1/loss/utils.py](xtuner/v1/loss/utils.py)
- [xtuner/v1/utils/test_utils.py](xtuner/v1/utils/test_utils.py)

</details>



This document provides a high-level overview of XTuner's testing infrastructure, test organization, and developer workflows. It covers testing strategies for Mixture-of-Experts (MoE) models, distributed training under FSDP, Float8 quantization, and checkpoint resume validation. 

For deep technical details on test suites and execution, see [Unit and Integration Tests](#8.1). For details on automated CI/CD pipelines and regression autotests, see [CI/CD and Autotest Framework](#8.2). For background on training architectures, refer to [Training Infrastructure](#2.1) and [Distributed Training and Parallelism](#2.4).

## Test Organization

XTuner's test suite is organized into modular directories under `tests/` that map directly to core system components:

| Test Category | Location | Purpose |
|--------------|----------|---------|
| **Engine Tests** | `tests/engine/` | Validate `TrainEngine` orchestration under MoE, Float8, and FSDP configurations. |
| **Model Tests** | `tests/model/` | Verify model architectures and distributed parity (e.g., `test_qwen3_5.py`, `test_qwen3_tile_embedding.py`). |
| **Trainer Tests** | `tests/train/` | Check `Trainer` loop coordination, checkpointing, and resume logic. |
| **RL Tests** | `tests/rl/` | Test reinforcement learning workflows, async rollout strategies, and replay buffers. |
| **Autotest Suite** | `autotest/` | Regression validation executed via `clusterx` against tracker baselines. |
| **Operator Tests** | `tests/ops/` | Validate specialized hardware kernels such as `k_grouped_gemm_fp8`. |

For details on local test execution and specific subdirectories, see [Unit and Integration Tests](#8.1).

Title: XTuner Test Suite Mapping to Code Entities
```mermaid
graph TB
    subgraph "Test Suite Directory Space"
        EngineDir["tests/engine/"]
        ModelDir["tests/model/"]
        TrainerDir["tests/train/"]
        RLDir["tests/rl/"]
        OpsDir["tests/ops/"]
    end

    subgraph "Code Entity Space"
        TrainEngine["TrainEngine<br/>(xtuner/v1/engine/train_engine.py)"]
        BaseModel["BaseModel<br/>(xtuner/v1/model/base.py)"]
        Trainer["Trainer<br/>(xtuner/v1/train/trainer.py)"]
        RLColocateTrainer["RLColocateTrainer<br/>(xtuner/v1/train/rl_trainer.py)"]
        GroupedGEMMOps["k_grouped_gemm_fp8<br/>(xtuner/v1/ops/)"]
    end

    EngineDir --> TrainEngine
    ModelDir --> BaseModel
    TrainerDir --> Trainer
    RLDir --> RLColocateTrainer
    OpsDir --> GroupedGEMMOps
```

Sources: [tests/ops/test_k_grouped_gemm_fp8.py:1-10](), [xtuner/v1/engine/train_engine.py:1-15](), [xtuner/v1/model/base.py:1-12]()

## Testing Infrastructure and Base Classes

XTuner provides dedicated base test classes and lightweight mocks to support deterministic distributed execution and fast unit testing without heavy hardware overhead.

* **`DeterministicDDPTestCase`**: Defined in `xtuner._testing`, this base class handles multi-process group initialization, full determinism seeding, and signal-based stack trace dumping for distributed model parity tests [xtuner/_testing/testcase.py:18-42]().
* **`DistributedTestBase`**: Utilized for standard distributed integration tests across multiple ranks [tests/model/test_qwen3_tile_embedding.py:6-34]().
* **`FakeEngine`**: A lightweight mock used in trainer unit tests to simulate `train_step()`, `save_hf()`, and `save_dcp()` without instantiating full model weights.
* **Shared Memory Utilities**: `SharedMemory` wrappers ensure safe cross-process data synchronization during parallel dataset loading tests [xtuner/v1/utils/misc.py:66-80]().

Title: Testing Base Classes and Execution Flow
```mermaid
graph TD
    subgraph "Testing Infrastructure Space"
        DetCase["DeterministicDDPTestCase<br/>(xtuner._testing.testcase)"]
        DistBase["DistributedTestBase<br/>(torch.testing)"]
        FakeEng["FakeEngine<br/>(tests/train/test_trainer.py)"]
    end

    subgraph "Runtime Execution"
        InitPG["create_pg(device)<br/>(xtuner/_testing/testcase.py)"]
        RunFunc["run_func(test_name)<br/>(xtuner/_testing/testcase.py)"]
        TrainStep["train_step()<br/>(xtuner/v1/engine/train_engine.py)"]
    end

    DetCase --> InitPG
    InitPG --> RunFunc
    DistBase --> RunFunc
    FakeEng --> TrainStep
```

Sources: [xtuner/_testing/testcase.py:18-43](), [tests/model/test_qwen3_tile_embedding.py:34-55]()

## Key Test Scenarios

### MoE and Parallelism Verification
Mixture-of-Experts and tensor/expert parallelism configurations are verified under stringent test suites:
* **Expert Parallelism (EP)**: Validates correct routing and all-to-all communications across varying `ep_size` and `tp_size` topologies [autotest/config-npu.yaml:56-71]().
* **Bitwise Parity**: Ensures numerical alignment with HuggingFace baselines using `XTUNER_DETERMINISTIC=true` and custom Triton reduction heuristics [tests/model/test_qwen3_5_dense.py:30-40](), [xtuner/v1/utils/misc.py:30-58]().

### Reinforcement Learning (RL) Tests
RL pipelines are validated for stability across distributed controller-worker architectures:
* **Inference Backend Integration**: Tests `lmdeploy` and `vllm` rollout engines within the `RLColocateTrainer` loop [autotest/config.yaml:30-35]().
* **Metric Bounds**: Asserts that policy rewards and generation metrics remain within established statistical thresholds [autotest/config.yaml:55-58]().

### Memory Profiling and Checkpoint Resume
* **Gradient Leak Detection**: The `detect_memory_upward_gradient` utility monitors memory consumption blocks to flag persistent upward drift during long-running training loops [autotest/utils/check_metric.py:181-200]().
* **Auto-Resume Logic**: Validates that trainers correctly discover the latest experiment directory and parse metadata files (e.g., `.xtuner_rl_colocate_trainer`) via `update_meta.py` to seamlessly continue training [autotest/utils/update_meta.py:9-29]().

For further details on CI/CD execution pipelines and automated test regression reporting, see [CI/CD and Autotest Framework](#8.2).

Sources: [autotest/config.yaml:30-58](), [autotest/utils/update_meta.py:9-29](), [tests/model/test_qwen3_5_dense.py:30-40]()

---

