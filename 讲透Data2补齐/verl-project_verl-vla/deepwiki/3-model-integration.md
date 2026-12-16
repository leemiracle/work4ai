<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-vla · page 3 Model Integration · fetched 2026-11-22 -->

# Model Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml](examples/fine_tuning/openvla/libero_spatial/openvla_sft.yaml)
- [examples/fine_tuning/openvla/libero_spatial/run_train.sh](examples/fine_tuning/openvla/libero_spatial/run_train.sh)
- [src/verl_vla/models/__init__.py](src/verl_vla/models/__init__.py)
- [src/verl_vla/models/builder.py](src/verl_vla/models/builder.py)
- [src/verl_vla/models/openvla_oft/adapter_config.py](src/verl_vla/models/openvla_oft/adapter_config.py)
- [src/verl_vla/models/openvla_oft/trainable_model.py](src/verl_vla/models/openvla_oft/trainable_model.py)
- [src/verl_vla/workers/config/model.py](src/verl_vla/workers/config/model.py)
- [src/verl_vla/workers/engine/fsdp/fsdp_utils.py](src/verl_vla/workers/engine/fsdp/fsdp_utils.py)
- [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py](src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py)
- [src/verl_vla/workers/engine/fsdp/vla_impl.py](src/verl_vla/workers/engine/fsdp/vla_impl.py)
- [src/verl_vla/workflows/config/model/adapter/openvla.yaml](src/verl_vla/workflows/config/model/adapter/openvla.yaml)
- [src/verl_vla/workflows/config/model/hf_model.yaml](src/verl_vla/workflows/config/model/hf_model.yaml)
- [tests/models/openvla_oft/test_sft_adapter.py](tests/models/openvla_oft/test_sft_adapter.py)
- [tests/models/test_lora.py](tests/models/test_lora.py)
- [tests/workflows/test_sft_entrypoint.py](tests/workflows/test_sft_entrypoint.py)

</details>



The `verl-vla` library provides a unified interface for integrating Vision-Language-Action (VLA) models into high-performance distributed training workflows. Rather than forcing models into a specific framework-internal format, `verl-vla` uses a **Trainable Wrapper Pattern**. This allows native policy implementations (e.g., from Hugging Face, LeRobot, or custom research code) to be used directly while exposing the necessary hooks for FSDP2 sharding, SAC reinforcement learning, and SFT.

### Core Integration Pattern

Every supported model is wrapped in a subclass of `TrainableVLAModelBase` [src/verl_vla/models/base.py:32-46](). This wrapper acts as the bridge between the `verl` execution engine and the native policy's internal logic. Integration is driven by the `VLAModelConfig`, which automatically detects the `native_architecture` from a checkpoint's `config.json` [src/verl_vla/workers/config/model.py:92-127]().

The `build_vla_model` factory function [src/verl_vla/models/builder.py:31-32]() uses this architecture identifier to instantiate the correct trainable wrapper, such as `PI0TrainableModel` [src/verl_vla/models/builder.py:41-46](), `ACTTrainableModel` [src/verl_vla/models/builder.py:86-92](), or `OpenVLATrainableModel` [src/verl_vla/models/builder.py:171-175]().

#### Model Integration Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Config (Hydra)"]
        B["HF Checkpoint"]
    end

    subgraph "Code Entity Space"
        A --> C["VLAModelConfig"]
        B --> C
        C -- "native_architecture" --> D["build_vla_model()"]
        D --> E["TrainableVLAModelBase Wrapper"]
        
        subgraph "Training Contracts"
            E -- "implements" --> F["SupportSFTTraining"]
            E -- "implements" --> G["SupportSACTraining"]
        end
        
        E --> H["Native Policy (ACT, PI0, OpenVLA, etc.)"]
    end
```
**Sources:** [src/verl_vla/models/base.py:32-46](), [src/verl_vla/models/builder.py:31-175](), [src/verl_vla/workers/config/model.py:49-156]()

---

### Trainable Wrapper and FSDP Engine

The `TrainableVLAModelBase` defines the interface for policy execution and weight management. For distributed training, `VLAFSDPEngine` [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-53]() manages the sharding of these models using PyTorch FSDP2.

A key feature of the VLA engine is its support for **LoRA (Low-Rank Adaptation)** that only targets the native policy while keeping auxiliary heads (like critics) fully trainable. The engine handles the complexity of `switch_to_rollout` and `switch_to_train` modes, ensuring that LoRA weights are merged for efficient inference during rollouts and unmerged for gradient updates during training [src/verl_vla/workers/engine/fsdp/vla_impl.py:169-178](). It also uses `NativePolicyFSDPCheckpointManager` to ensure that exported models maintain their native format (e.g., standard PEFT or Transformers structure) rather than the internal wrapper structure [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]().

For details, see [TrainableVLAModelBase and FSDP Engine](#3.1).

**Sources:** [src/verl_vla/workers/engine/fsdp/vla_impl.py:49-156](), [src/verl_vla/workers/engine/fsdp/native_policy_checkpoint_manager.py:64-126]()

---

### Supported Model Adapters

`verl-vla` includes specialized adapters for several state-of-the-art VLA architectures. Each adapter handles the specific observation processing, action chunking, and loss computation requirements of the underlying model:

| Model Architecture | Adapter Class | Training Support |
| :--- | :--- | :--- |
| **ACT** | `ACTTrainableModel` | SFT, SAC |
| **PI0 / PI0.5** | `PI0TrainableModel` | SFT, DSRL (SAC) |
| **GR00T N1.6** | `Gr00tN1d6TrainableModel` | SFT, DSRL (SAC) |
| **OpenVLA-OFT** | `OpenVLATrainableModel` | SFT |
| **Gaussian Actor** | `GaussianActorTrainableModel` | SFT, SAC |

For details, see [Supported Model Adapters](#3.2).

**Sources:** [src/verl_vla/models/builder.py:38-175](), [src/verl_vla/models/openvla_oft/trainable_model.py:98-113](), [src/verl_vla/workers/config/model.py:104-119]()

---

### DSRL: Decoupled Steering Reinforcement Learning

For large VLA models where full fine-tuning is computationally prohibitive or risks catastrophic forgetting, `verl-vla` implements **DSRL**. In this paradigm, the base VLA policy is frozen, and a lightweight actor is trained to "steer" the initial noise of a flow-matching or diffusion-based policy. 

This system allows models like PI0.5 and GR00T to be adapted to new tasks using reinforcement learning without modifying the massive pre-trained backbone. The steering is applied to the initial latent noise before the denoising or flow-matching process begins.

For details, see [DSRL: Decoupled Steering Reinforcement Learning](#3.3).

**Sources:** [src/verl_vla/models/builder.py:38-46](), [src/verl_vla/models/builder.py:141-152]()

---

### Critic Architectures

Reinforcement learning via SAC requires value functions (Critics) to estimate the expected return of state-action pairs. `verl-vla` provides several critic backends:
* **CNN Critics:** Often used in DSRL steering for visual state representation.
* **RECAP Critics:** Discretized value models like `ReCapResNet18ValueCriticTrainableModel` used for iterative post-training [src/verl_vla/workers/config/model.py:112-115]().
* **Architecture-Specific Critics:** Integrated heads for ACT and GR00T that share the backbone features of the actor to maintain efficiency.

For details, see [Critic Architectures](#3.4).

#### Critic Integration Map
```mermaid
graph LR
    subgraph "Training Workflow"
        TR["RobRaySACTrainer"]
    end

    subgraph "Code Entities"
        TR --> SM["SupportSACTraining"]
        SM -- "calls" --> GV["sac_get_critic_value()"]
        SM -- "calls" --> FC["sac_forward_critic()"]
        
        subgraph "Implementations"
            FC --> R18["ReCapResNet18ValueCritic"]
            FC --> GRT["Gr00tTransformerCritic"]
            FC --> CNN["DSRLCNNEncoder"]
        end
    end
```
**Sources:** [src/verl_vla/models/base.py:59-65](), [src/verl_vla/models/base.py:85-110](), [src/verl_vla/workers/config/model.py:112-115]()

---

