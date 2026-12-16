<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page Cosmos-RL Adapter Layer · fetched 2026-12-07 -->

# Cosmos-RL Adapter Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/__init__.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/__init__.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/__init__.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/__init__.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py)

</details>



The **Cosmos-RL Adapter Layer** provides the integration between the AlpaGym runtime and the [Cosmos-RL](https://github.com/NVlabs/cosmos-rl) framework. It enables AlpaGym to function as a rollout provider for Cosmos-RL training loops, handling the conversion of simulator states into RL-ready datasets and managing the lifecycle of the inference engine within a distributed `torchrun` environment.

## Overview and Entrypoint

AlpaGym is typically invoked by Cosmos-RL as a subprocess or via a distributed launcher. The primary entrypoint for the runtime data plane is `alpagym_runtime.cosmos_adapter.entrypoint`, which initializes the environment, sets up NCCL communication, and wires the `AlpagymRollout` class into the Cosmos-RL execution flow.

### System Flow: Cosmos-RL to AlpaGym
The following diagram illustrates how Cosmos-RL entities map to AlpaGym implementation classes and the data flow between them.

**Cosmos-RL to AlpaGym Mapping**
```mermaid
graph TD
    subgraph "Cosmos-RL Space"
        C_Rollout["RolloutBase"]
        C_Trainer["Trainer"]
        C_DataPacker["DataPacker"]
        C_Dataset["Dataset"]
    end

    subgraph "AlpaGym Adapter Layer"
        A_Rollout["AlpagymRollout"]
        A_Packer["AlpaQwenPacker"]
        A_Dataset["AlpagymDataset"]
    end

    subgraph "AlpaGym Runtime"
        R_Runner["StreamingRolloutWorker"]
        R_Engine["InferenceEngine"]
        R_Policy["AlpamayoPolicy"]
    end

    C_Rollout -->|Implemented by| A_Rollout
    C_DataPacker -->|Implemented by| A_Packer
    C_Dataset -->|Implemented by| A_Dataset
    
    A_Rollout -->|Triggers| R_Runner
    A_Rollout -->|Instantiates| R_Engine
    R_Engine -->|Uses| R_Policy
```
Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:18-18](), [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:28-28]()

## AlpagymRollout Class

The `AlpagymRollout` class (subclassing `RolloutBase`) is the central coordinator for the adapter. It manages the transition between the training phase (gradient updates) and the rollout phase (data collection).

### Key Responsibilities
1.  **Inference Engine Lifecycle**: Instantiates and manages the `InferenceEngine` used for generating actions during rollouts.
2.  **Policy Factory Integration**: Uses the `PolicyFactory` to create policy instances that wrap the model weights being trained.
3.  **Rollout Execution**: Interfaces with the `StreamingRolloutWorker` to execute episodes in the simulator.
4.  **Reward Function Binding**: Wires the AlpaGym reward system into the Cosmos-RL feedback loop.

### Initialization and Cleanup
The adapter ensures that distributed resources are handled correctly, particularly during the teardown of NCCL groups to prevent zombie processes or hangs in multi-node Slurm environments.

| Function | Description |
| :--- | :--- |
| `setup_rollout` | Initializes the `InferenceEngine` and `StreamingRolloutWorker`. |
| `run_rollout` | Triggers the collection of new episodes and returns them to the trainer. |
| `nccl_cleanup_hook` | A registered hook to safely close NCCL sockets and communicators. |

Sources: [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:28-50]()

## Data Packaging and Dataset Adapters

Data collected from AlpaSim must be transformed into the specific format expected by the VLM (Vision Language Model) for Supervised Fine-Tuning (SFT) or RL updates.

### AlpaQwenPacker
The `AlpaQwenPacker` is responsible for converting AlpaGym trajectory data into tokenized inputs for Qwen-based models. It handles:
*   **Chat Templates**: Applying templates via `hf_processor.apply_chat_template` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:134-141]().
*   **Tokenization**: Adding special tokens like `<i0>`...`<iN>` for trajectory indices [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:95-101]().
*   **Image Processing**: Normalizing image frames from `uint8` to `float32` [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:145-146]().
*   **Padding**: Supporting fixed-length padding to `model_max_length` to optimize GPU memory utilization during training [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:25-31]().

**Data Flow: Simulation to Training**
```mermaid
sequenceDiagram
    participant S as AlpaSim
    participant R as StreamingRolloutWorker
    participant A as AlpagymDataset
    participant P as AlpaQwenPacker
    participant T as Cosmos-RL Trainer

    S->>R: Raw Episode (States/Actions)
    R->>A: EpisodeOutput (Tensors)
    A->>P: sft_process_sample(sample)
    P->>P: apply_chat_template()
    P->>P: tokenize()
    P->>T: Collated Batch (input_ids, pixel_values)
```
Sources: [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/data/cosmos/datapacker/alpa_qwen_sft.py:112-161]()

## Distributed Execution and Torchrun Setup

The adapter layer is designed to run within a `torchrun` (DDP) environment. This is critical for synchronizing weights between the trainer and the inference engine.

### Weight Synchronization
When `AlpagymRollout` is active, it ensures that the `InferenceEngine` uses the latest weights from the model being optimized.
1.  The `Trainer` performs a gradient step.
2.  `AlpagymRollout` triggers a weight sync to the `InferenceEngine`'s local copy of the model.
3.  The `InferenceEngine` starts a new batch of rollouts using the updated policy.

### NCCL Cleanup Hooks
To ensure reliability in Slurm clusters, the adapter implements specific cleanup logic. This prevents a common issue where the trainer process exits but the rollout worker's NCCL threads keep the GPU resources locked.

Sources: [packages/runtime/src/alpagym_runtime/cosmos_adapter/rollout.py:55-70]()

---

