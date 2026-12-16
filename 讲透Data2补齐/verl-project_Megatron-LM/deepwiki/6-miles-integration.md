<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/Megatron-LM · page 6 Miles Integration · fetched 2026-11-22 -->

# Miles Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experimental/lite/examples/miles/README.md](experimental/lite/examples/miles/README.md)
- [experimental/lite/examples/miles/REQUIRED_MILES.txt](experimental/lite/examples/miles/REQUIRED_MILES.txt)
- [experimental/lite/examples/miles/miles_mlite/__init__.py](experimental/lite/examples/miles/miles_mlite/__init__.py)
- [experimental/lite/examples/miles/miles_mlite/arguments.py](experimental/lite/examples/miles/miles_mlite/arguments.py)
- [experimental/lite/examples/miles/miles_mlite/backend_patch.py](experimental/lite/examples/miles/miles_mlite/backend_patch.py)
- [experimental/lite/examples/miles/miles_mlite/config/qwen3moe.yaml](experimental/lite/examples/miles/miles_mlite/config/qwen3moe.yaml)
- [experimental/lite/examples/miles/miles_mlite/data.py](experimental/lite/examples/miles/miles_mlite/data.py)
- [experimental/lite/examples/miles/miles_mlite/launch.py](experimental/lite/examples/miles/miles_mlite/launch.py)
- [experimental/lite/examples/miles/miles_mlite/loss.py](experimental/lite/examples/miles/miles_mlite/loss.py)
- [experimental/lite/examples/miles/miles_mlite/reward_log.py](experimental/lite/examples/miles/miles_mlite/reward_log.py)
- [experimental/lite/examples/miles/miles_mlite/weight_update.py](experimental/lite/examples/miles/miles_mlite/weight_update.py)
- [experimental/lite/examples/miles/scripts/run_qwen3moe_grpo.sh](experimental/lite/examples/miles/scripts/run_qwen3moe_grpo.sh)
- [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh](experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh)
- [experimental/lite/megatron/lite/primitive/utils/moe.py](experimental/lite/megatron/lite/primitive/utils/moe.py)
- [experimental/lite/skills/application/miles.md](experimental/lite/skills/application/miles.md)

</details>



The Miles integration enables using **Megatron Lite (mlite)** as the training backend for the [radixark/miles](https://github.com/radixark/miles) RLHF framework. This integration is implemented as a non-invasive monkey-patch that redirects Miles' native Megatron actor allocations to the `MLiteTrainRayActor`.

## Architecture Overview

The integration relies on a "Backend Patch" strategy to intercept Miles' internal actor creation. Instead of modifying the Miles source code, the integration injects `MLiteTrainRayActor` into the `miles.backends.megatron_utils.actor` namespace before the Ray actor group is initialized [experimental/lite/examples/miles/miles_mlite/backend_patch.py:1-40]().

### Data and Control Flow

The following diagram illustrates how the Miles driver interacts with the patched Megatron Lite actors during a training loop (e.g., GRPO or SFT).

**Figure 1: Miles to MLite Execution Flow**
```mermaid
graph TD
    subgraph "Miles Driver (CPU/Ray Head)"
        [Miles_Launch] --> |"patch_miles_backend()"| [Backend_Patch]
        [Miles_Launch] --> |"asyncio.run(train)"| [Miles_Train_Loop]
    end

    subgraph "Ray Actor Group (GPU Workers)"
        [Miles_Train_Loop] --> |"Ray.remote"| [MLiteTrainRayActor]
        [MLiteTrainRayActor] --> |"init_runtime()"| [MegatronLiteRuntime]
        [MLiteTrainRayActor] --> |"train()"| [MegatronLiteEngine]
    end

    subgraph "Weight Synchronization"
        [MLiteTrainRayActor] --> |"update_weights()"| [RawHFWeightUpdater]
        [RawHFWeightUpdater] --> |"IPC/Gloo"| [Rollout_Engines]
    end

    [Backend_Patch] -.-> |"Monkey-patch"| [MLiteTrainRayActor]
```
Sources: [experimental/lite/examples/miles/miles_mlite/launch.py:37-50](), [experimental/lite/examples/miles/miles_mlite/backend_patch.py:28-38](), [experimental/lite/examples/miles/miles_mlite/weight_update.py:125-145]()

## Key Components

### 1. Backend Patching Strategy
The integration is activated via the `--mlite-backend-patch` flag [experimental/lite/examples/miles/miles_mlite/arguments.py:24-29](). The function `patch_miles_backend` replaces the `MegatronTrainRayActor` symbol in Miles with `MLiteTrainRayActor`. This allows users to keep `--train-backend megatron` in the Miles CLI while actually executing the Megatron Lite runtime [experimental/lite/skills/application/miles.md:5-12]().

### 2. MLiteTrainRayActor
This class implements the `TrainRayActor` interface required by Miles. It manages the lifecycle of the `MegatronLiteRuntime` and `MegatronLiteEngine` within a Ray actor [experimental/lite/examples/miles/REQUIRED_MILES.txt:7-11]().
*   **Initialization**: Configures parallel state (TP, PP, CP, EP, ETP) and builds the model using the `lite` implementation [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:141-154]().
*   **Training**: Converts Miles rollout data into `PackedBatch` formats using `build_runtime_microbatches` [experimental/lite/examples/miles/miles_mlite/data.py:103-111]().

### 3. RawHFWeightUpdater
Located in `weight_update.py`, this component handles the synchronization of weights from the training actors back to the rollout engines (inference actors).
*   **HF-Format Resync**: Unlike standard Megatron-LM which requires a bridge for weight conversion, MLite exports weights directly in HuggingFace (HF) format [experimental/lite/examples/miles/miles_mlite/weight_update.py:149-160]().
*   **IPC Mechanism**: Uses Gloo-based groups for colocated engines and `update_weights_from_distributed` for remote engines [experimental/lite/examples/miles/miles_mlite/weight_update.py:98-105]().

### 4. Data Transformation
The `miles_mlite.data` module bridges Miles' sample format to MLite's `PackedBatch`.
*   **`RuntimeMicroBatch`**: A container holding the `PackedBatch` and a `LossContext` which carries RL-specific metadata like `advantages` and `returns` [experimental/lite/examples/miles/miles_mlite/data.py:15-26]().
*   **Dynamic Batching**: The `_group_microbatches` function aggregates samples into micro-batches based on a token budget (`max_tokens_per_gpu`) rather than a fixed sample count [experimental/lite/examples/miles/miles_mlite/data.py:42-70]().

**Figure 2: Code Entity Relationship for Weight Update**
```mermaid
classDiagram
    class RawHFWeightUpdater {
        +connect_rollout_engines()
        +update_weights()
        -_export_weight_chunks()
    }
    class MLiteTrainRayActor {
        +runtime: MegatronLiteRuntime
        +engine: MegatronLiteEngine
        +weight_updater: RawHFWeightUpdater
    }
    class PackedBatch {
        +input_ids: Tensor
        +loss_mask: Tensor
        +seq_lens: Tensor
    }
    MLiteTrainRayActor *-- RawHFWeightUpdater
    MLiteTrainRayActor ..> PackedBatch : "builds from rollout data"
```
Sources: [experimental/lite/examples/miles/miles_mlite/weight_update.py:19-35](), [experimental/lite/examples/miles/miles_mlite/data.py:152-158]()

## Launching and Recipes

The integration provides two primary recipes for Qwen3 MoE models.

### SFT (Supervised Fine-Tuning)
The `run_qwen3moe_sft.sh` script configures a standard SFT run. It supports optimizer offloading and parameter offloading to handle large models on limited GPU memory [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:148-154]().
*   **Backend Args**: Sets `--mlite-impl lite` and `--mlite-optimizer-backend dist_opt` [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:144-147]().

### GRPO (Group Relative Policy Optimization)
The `run_qwen3moe_grpo.sh` script enables RLHF training.
*   **Reward Logging**: Uses `miles_mlite.reward_log.log_rollout_data` to surface reward mean and pass-rate markers in the logs [experimental/lite/examples/miles/miles_mlite/reward_log.py:22-38]().
*   **Loss Function**: Configures `--loss-type policy_loss` and `--advantage-estimator grpo` [experimental/lite/examples/miles/README.md:58-60]().

| Feature | SFT Configuration | GRPO Configuration |
| :--- | :--- | :--- |
| **Loss Type** | `sft_loss` | `policy_loss` |
| **Weight Export** | `raw` (HF format) | `raw` (HF format) |
| **Advantage** | Disabled | `grpo` |
| **Log Probs** | Optional | Required (`use_rollout_logprobs`) |

Sources: [experimental/lite/examples/miles/scripts/run_qwen3moe_sft.sh:162-175](), [experimental/lite/examples/miles/README.md:58-62](), [experimental/lite/examples/miles/miles_mlite/reward_log.py:5-10]()

## Implementation Details

### Reward Log Utility
The `reward_log.py` utility is a hook wired through Miles' `--custom-rollout-log-function-path`. It calculates the `reward/score/mean` and `reward/passrate` metrics from the samples collected by the rollout manager before they are cleared [experimental/lite/examples/miles/miles_mlite/reward_log.py:5-11]().

### Loss Context Handling
The `LossContext` created in `data.py` ensures that RL-specific tensors (like `advantages` and `ref_log_probs`) are correctly routed to the loss functions defined in `miles_mlite/loss.py` (not shown in full, but referenced) [experimental/lite/examples/miles/miles_mlite/data.py:20-26]().

Sources:
*   `experimental/lite/examples/miles/miles_mlite/backend_patch.py`
*   `experimental/lite/examples/miles/miles_mlite/weight_update.py`
*   `experimental/lite/examples/miles/miles_mlite/data.py`
*   `experimental/lite/examples/miles/miles_mlite/launch.py`
*   `experimental/lite/examples/miles/miles_mlite/reward_log.py`
*   `experimental/lite/examples/miles/miles_mlite/arguments.py`
*   `experimental/lite/skills/application/miles.md`
*   `experimental/lite/examples/miles/README.md`

---

