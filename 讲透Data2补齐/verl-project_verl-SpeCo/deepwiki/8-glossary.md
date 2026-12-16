<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 8 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tests/integration/test_domino_backend_contract.py](tests/integration/test_domino_backend_contract.py)
- [tests/integration/test_lossless_sd_guard.py](tests/integration/test_lossless_sd_guard.py)
- [tests/integration/test_peagle_backend_contract.py](tests/integration/test_peagle_backend_contract.py)
- [tests/integration/test_sglang_last_layer_norm_guard.py](tests/integration/test_sglang_last_layer_norm_guard.py)
- [tests/special_standalone/peagle_gpu_smoke.py](tests/special_standalone/peagle_gpu_smoke.py)
- [verl_speco/backends/domino_trainer_backend.py](verl_speco/backends/domino_trainer_backend.py)
- [verl_speco/backends/dspark_trainer_backend.py](verl_speco/backends/dspark_trainer_backend.py)
- [verl_speco/backends/peagle_trainer_backend.py](verl_speco/backends/peagle_trainer_backend.py)
- [verl_speco/config/speco_base.yaml](verl_speco/config/speco_base.yaml)
- [verl_speco/integration/vllm_runtime.py](verl_speco/integration/vllm_runtime.py)
- [verl_speco/models/domino/__init__.py](verl_speco/models/domino/__init__.py)
- [verl_speco/models/domino/configuration_domino.py](verl_speco/models/domino/configuration_domino.py)
- [verl_speco/models/domino/modeling_domino.py](verl_speco/models/domino/modeling_domino.py)
- [verl_speco/models/peagle/modeling_peagle.py](verl_speco/models/peagle/modeling_peagle.py)
- [verl_speco/trainer/speco_ray_trainer.py](verl_speco/trainer/speco_ray_trainer.py)

</details>



This page provides technical definitions and implementation details for the core concepts, algorithms, and components within the `verl-SpeCo` codebase. It serves as a bridge between high-level domain concepts and the specific classes and functions that implement them.

## System Orchestration and Core Concepts

The system follows a triangular data-flow architecture where the Actor, Rollout, and Drafter Trainer components interact to enable online co-training of speculative models.

### SpecoTaskRunner
The main entry point for the training loop, responsible for wiring together the distributed workers and engines. It orchestrates the flow between the RL training (Actor/Critic) and the speculative drafter training by initializing the trainer.
*   **Implementation:** `verl_speco.integration.task_runner.SpecoTaskRunner` [verl_speco/config/speco_base.yaml:21-21]().
*   **Role:** Acts as the Hydra task runner that wires the `SpecoRayPPOTrainer`.

### SpecoRayPPOTrainer
An extension of the standard `RayPPOTrainer` from `verl`. It manages the state machine for drafter collection, training, and weight publishing.
*   **Implementation:** `SpecoRayPPOTrainer` [verl_speco/trainer/speco_ray_trainer.py:30-30]().
*   **Key Functions:**
    *   `_speco_publish_drafter_weights()`: Synchronizes updated weights to the rollout engines [verl_speco/trainer/speco_ray_trainer.py:206-206]().
    *   `_speco_move_drafter_timing_next_to_update_actor()`: Adjusts timing metrics to account for drafter overhead [verl_speco/trainer/speco_ray_trainer.py:177-177]().

### SpecoWorker
A Ray actor dedicated to distributed drafter training. It handles specific speculative backends (EAGLE3, DFLASH, DSPARK, etc.) and manages the device mesh for training.
*   **Implementation:** `SpecoWorker` [verl_speco/trainer/speco_ray_trainer.py:76-76]().
*   **Data Flow:** Receives `DataProto` samples, resolves hidden state `ObjectRef` side-channels, and executes the backend training loop.

### Triangular Data Flow Architecture
The relationship between the three primary compute roles in the system.

Title: "Natural Language Space to Code Entity Space: Triangular Flow"
```mermaid
graph TD
    subgraph "Actor Engine (FSDP)"
        A["SpecoRayPPOTrainer"] -- "Weight Sync" --> R["Rollout Engine (vLLM/SGLang)"]
        A -- "Old Logprob Hidden States" --> D["SpecoWorker (Drafter Trainer)"]
    end

    subgraph "Rollout Engine"
        R -- "Drafter Samples" --> D
    end

    subgraph "Drafter Trainer"
        D -- "resolve_drafter_publish_payload" --> R
    end

    %% Code Pointers
    style A stroke-dasharray: 5 5
    style R stroke-dasharray: 5 5
    style D stroke-dasharray: 5 5
```
**Sources:** [verl_speco/trainer/speco_ray_trainer.py:30-76](), [verl_speco/integration/rollout_publish.py:38-38](), [README.md:28-30]()

---

## Speculative Decoding Algorithms

### EAGLE3
A speculative algorithm that predicts future hidden states using a multi-step loop.
*   **Backend:** `Eagle3TrainerBackend` [verl_speco/backends/peagle_trainer_backend.py:40-40]().
*   **Config:** Includes `ttt_length` (Time-to-Token) and `vocab_mapping_path` [verl_speco/config/speco_base.yaml:99-100]().

### DFLASH
A block-based speculative algorithm using anchor sampling and restricted cross-entropy loss.
*   **Backend:** `DFlashTrainerBackend` [verl_speco/backends/dspark_trainer_backend.py:24-25]().
*   **Key Logic:** Uses `_create_dflash_mask_mod` for block attention masking [verl_speco/backends/dspark_trainer_backend.py:28-28]().

### DSPARK
An evolution of DFLASH introducing Markov heads and confidence heads.
*   **Model:** `DSparkDraftModel` [verl_speco/backends/dspark_trainer_backend.py:31-31]().
*   **Backend:** `DSparkTrainingModel` (wrapper around `DSparkDraftModel`) [verl_speco/backends/dspark_trainer_backend.py:39-39]().
*   **Architectures:** `DSparkDraftModel`, `Qwen3DSparkModel`, `DeepSeekDSparkModel` [verl_speco/integration/vllm_runtime.py:67-71]().

### P-EAGLE
Parallel-drafting EAGLE that predicts multiple depths in a single forward pass using Constrained Online Drafting (COD) sampling.
*   **Model:** `LlamaForCausalLMPeagle` [verl_speco/models/peagle/modeling_peagle.py:118-118]().
*   **Backend:** `PEagleTrainerBackend` [verl_speco/backends/peagle_trainer_backend.py:40-40]().
*   **Sampling:** `generate_cod_sample_indices` [verl_speco/models/peagle/cod_sampling.py:50-50]().

### Domino
A DFlash variant featuring a causal GRU correction head and a base-anchor curriculum loss.
*   **Model:** `DominoDraftModel` [verl_speco/backends/domino_trainer_backend.py:57-57]().
*   **Backend:** `DominoTrainingModel` [verl_speco/backends/domino_trainer_backend.py:71-71]().
*   **Curriculum:** `get_lambda_base` linearly decays the backbone-only loss weight [verl_speco/backends/domino_trainer_backend.py:64-64]().

---

## Integration and Runtime Terms

### Old-Logprob Hidden State Collection
Capturing target model hidden states during the PPO `old_logprob` phase to avoid redundant forward passes.
*   **Implementation:** `install_oldlogprob_hidden_runtime_patch` [verl_speco/integration/oldlogprob_runtime.py]() (referenced in [verl_speco/trainer/speco_ray_trainer.py:39-39]()).
*   **Keys:** Uses `OLD_LOGPROB_HIDDEN_STATES_KEY` for storage in `DataProto` [verl_speco/trainer/speco_ray_trainer.py:51-51]().

### SpecoVLLMColocateWorkerExtension
Injects weight-sync and metric-logging logic into vLLM worker processes.
*   **Implementation:** [verl_speco/integration/vllm_runtime.py:51-52]() (referenced as `SPECO_VLLM_WORKER_EXTENSION_CLS`).

### DataBuffer
Accumulates samples across RL steps to ensure stable drafter training batches.
*   **Config:** `use_data_buffer`, `data_buffer_max_size` [verl_speco/config/speco_base.yaml:57-171]().

Title: "Code Entity Space: Hidden State Collection and Runtime Patching"
```mermaid
graph LR
    subgraph "verl_speco/integration"
        P["oldlogprob_runtime.py"] -- "patch" --> F["FSDPEngineWithLMHead"]
        V["vllm_runtime.py"] -- "extension" --> W["SpecoVLLMColocateWorkerExtension"]
    end

    subgraph "verl_speco/trainer"
        T["SpecoRayPPOTrainer"] -- "calls" --> R["resolve_oldlogprob_aux_layer_ids"]
    end

    subgraph "verl_speco/backends"
        B["peagle_trainer_backend.py"] -- "loss" --> K["_kl_div_loss"]
        D["domino_trainer_backend.py"] -- "schedule" --> L["get_lambda_base"]
    end

    F -- "captures" --> H["OLD_LOGPROB_HIDDEN_STATES_KEY"]
    H -- "processed by" --> T
```
**Sources:** [verl_speco/integration/vllm_runtime.py:47-52](), [verl_speco/trainer/speco_ray_trainer.py:51-59](), [verl_speco/backends/peagle_trainer_backend.py:62-62](), [verl_speco/backends/domino_trainer_backend.py:64-64]()

---

## Glossary Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Acceptance Length** | Mean number of tokens accepted per speculative step. | `SPECO_VLLM_SPEC_DECODE_MEAN_ACCEPTANCE_METRIC` [verl_speco/trainer/speco_ray_trainer.py:82-84]() |
| **Aux Layer IDs** | Target model layer indices used as input features for the drafter. | `resolve_oldlogprob_aux_layer_ids` [verl_speco/integration/oldlogprob_layer_ids.py:58-58]() |
| **COD Sampling** | Constrained Online Drafting; subsampling strategy for P-EAGLE training. | `generate_cod_sample_indices` [verl_speco/models/peagle/cod_sampling.py:50-50]() |
| **FlexAttention** | PyTorch's efficient attention used with custom block masks in DFlash/P-EAGLE. | `create_block_mask` [verl_speco/models/peagle/modeling_peagle.py:34-34]() |
| **Lambda Base** | Curriculum weight in Domino training for the backbone-only loss. | `get_lambda_base` [verl_speco/backends/domino_trainer_backend.py:64-64]() |
| **NPU Staging** | Mechanism for staging weight updates on Ascend NPU hardware. | `SPECO_VLLM_NPU_STAGING_ENV` [verl_speco/integration/vllm_runtime.py:58-58]() |
| **Shifted Labels** | Training alignment where token `x[i]` predicts `x[i+1]` using features from `x[i]`. | `domino_shift_label` [verl_speco/config/speco_base.yaml:161-161]() |

**Sources:** [verl_speco/trainer/speco_ray_trainer.py:82-84](), [verl_speco/integration/vllm_runtime.py:58-58](), [verl_speco/backends/domino_trainer_backend.py:64-64](), [verl_speco/config/speco_base.yaml:161-161]()