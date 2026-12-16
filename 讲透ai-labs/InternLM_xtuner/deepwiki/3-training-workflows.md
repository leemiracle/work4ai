<!-- source: DeepWiki mcp.deepwiki.com · repo InternLM/xtuner · page 3 Training Workflows · fetched 2026-11-19 -->

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/rl/test_rl_colocate_trainer.py](tests/rl/test_rl_colocate_trainer.py)
- [tests/rl/test_rl_disaggregated_trainer.py](tests/rl/test_rl_disaggregated_trainer.py)
- [tests/rl/test_rl_trainer_checkpoint.py](tests/rl/test_rl_trainer_checkpoint.py)
- [xtuner/v1/rl/rollout/controller.py](xtuner/v1/rl/rollout/controller.py)
- [xtuner/v1/rl/rollout/lmdeploy.py](xtuner/v1/rl/rollout/lmdeploy.py)
- [xtuner/v1/rl/rollout/sglang.py](xtuner/v1/rl/rollout/sglang.py)
- [xtuner/v1/rl/rollout/utils.py](xtuner/v1/rl/rollout/utils.py)
- [xtuner/v1/rl/rollout/vllm.py](xtuner/v1/rl/rollout/vllm.py)
- [xtuner/v1/rl/rollout/worker.py](xtuner/v1/rl/rollout/worker.py)
- [xtuner/v1/train/cli/sft.py](xtuner/v1/train/cli/sft.py)
- [xtuner/v1/train/rl_trainer.py](xtuner/v1/train/rl_trainer.py)

</details>



Training Workflows in XTuner encompass the different training paradigms and execution patterns supported by the framework. XTuner V1 provides two primary training workflows: Supervised Fine-tuning (SFT) and Reinforcement Learning (RL). This document explains the architecture, components, and execution flow of these training workflows, including their configuration, orchestration, and distributed execution strategies.

## Overview

XTuner V1 supports two distinct training workflows, each optimized for different training paradigms and computational requirements. The framework provides unified configuration interfaces while maintaining specialized execution paths for optimal performance.

### XTuner V1 Training Workflow Architecture

```mermaid
flowchart TD
    subgraph "Configuration_Layer"
        TrainerConfig["TrainerConfig"]
        RLTrainerConfig["BaseRLTrainerConfig"]
        ModelConfig["Model Configs<br/>(TransformerConfig, MoEConfig)"]
        DataConfig["Dataset Configs<br/>(DatasetConfig, DataloaderConfig)"]
        LossConfig["Loss Configs<br/>(CELossConfig, BaseLossConfig)"]
    end
    
    subgraph "SFT_Workflow"
        Trainer["Trainer"]
        TrainEngine["TrainEngine"]
        FSDPTraining["FSDP Distributed Training"]
        DataLoader["Dataloader"]
        
        TrainerConfig --> Trainer
        Trainer --> TrainEngine
        TrainEngine --> FSDPTraining
        DataLoader --> Trainer
    end
    
    subgraph "RL_Workflow"
        RLTrainer["RLTrainer"]
        RayCluster["Ray Cluster"]
        RolloutWorkers["Rollout Workers<br/>(LMDeployWorker, vLLMWorker)"]
        TrainingWorkers["Training Workers<br/>(WorkerConfig)"]
        AgentLoopManager["AgentLoopManager"]
        ReplayBuffer["ReplayBuffer"]
        
        RLTrainerConfig --> RLTrainer
        RLTrainer --> RayCluster
        RayCluster --> RolloutWorkers
        RayCluster --> TrainingWorkers
        RayCluster --> AgentLoopManager
        AgentLoopManager --> ReplayBuffer
    end
    
    ModelConfig --> TrainerConfig
    ModelConfig --> RLTrainerConfig
    DataConfig --> TrainerConfig
    DataConfig --> RLTrainerConfig
    LossConfig --> TrainerConfig
    LossConfig --> RLTrainerConfig
```

Sources:
- [xtuner/v1/train/trainer.py:306-382]()
- [xtuner/v1/train/rl_trainer.py:186-258]()
- [xtuner/v1/engine/train_engine.py:141-168]()
- [xtuner/v1/rl/rollout/worker.py:88-142]()

## Training Execution Flow

XTuner V1 provides two distinct execution flows depending on the training paradigm. The `Trainer` class handles supervised fine-tuning with FSDP, while the `RLTrainer` class (and its disaggregated variant `RLDisaggregatedTrainer`) orchestrates distributed reinforcement learning with Ray.

### SFT Training Execution Flow

The SFT workflow utilizes `TrainEngine` to encapsulate the model, optimizer, and scheduler. The training loop is managed by `Trainer.fit()`, which handles gradient accumulation, micro-batching, and checkpointing.

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant Engine as "TrainEngine"
    participant Model as "BaseModel (Dense/MoE)"
    participant FSDP as "torch.distributed.fsdp"
    
    Trainer->>Engine: build_model()
    Engine->>Model: model_cfg.build()
    Model->>FSDP: fully_shard(fsdp_cfg)
    
    loop Training Steps
        Trainer->>Engine: train_step(data_batches)
        Engine->>Model: _maybe_precompute_float8_dynamic_scale_for_fsdp()
        loop Micro-batches
            Engine->>Model: forward(seq_ctx, loss_ctx)
            Model->>Engine: ModelOutputs (loss, logits)
            Engine->>Engine: backward()
        end
        Engine->>Engine: step_optimizer()
        Engine->>Trainer: TrainStepInfo
    end
```

Sources:
- [xtuner/v1/train/trainer.py:803-880]()
- [xtuner/v1/engine/train_engine.py:199-235]()

### RL Training Execution Flow

The RL workflow uses a multi-phase loop (generate, train, sync) orchestrated by `RLTrainer`. It leverages Ray actors to separate inference (Rollout) from training, often using disaggregated resources where rollout and training happen on different nodes.

```mermaid
sequenceDiagram
    participant RLTrainer as "RLTrainer"
    participant ALM as "AgentLoopManager"
    participant Rollout as "RolloutController"
    participant Training as "TrainingController"
    
    loop Training Epochs
        RLTrainer->>ALM: produce_batch() (Experience Generation)
        ALM->>Rollout: generate(rollout_state)
        Rollout->>ALM: RolloutState (with responses)
        ALM->>RLTrainer: ProduceBatchResult
        
        RLTrainer->>Training: fit(data_groups)
        Training->>Training: Compute RL Loss (e.g. GRPO/DAPO)
        
        RLTrainer->>Training: update_weights()
        Training->>Rollout: Synchronize Weights (NCCL/Socket)
    end
```

Sources:
- [xtuner/v1/train/rl_trainer.py:278-340]()
- [xtuner/v1/rl/agent_loop_manager/manager.py:100-145]()

## Model and Engine Architecture

XTuner V1 uses a `TrainEngine` approach that separates model management from training orchestration. Models are configured through dedicated config classes and managed by the engine.

### V1 Model Configuration Architecture

```mermaid
classDiagram
    class XTunerBaseModelConfig {
        +build()
        +hf_save_cfg: HFSaveCfg
        +compile_cfg
    }
    
    class TransformerConfig {
        +vocab_size
        +hidden_size
        +num_hidden_layers
    }
    
    class MoEConfig {
        +n_routed_experts
        +ep_size
        +router: GreedyRouterConfig | NoAuxRouterConfig
    }
    
    class TrainEngine {
        +model: BaseModel
        +optimizer: Optimizer
        +train_step(data_batches)
    }
    
    XTunerBaseModelConfig <|-- TransformerConfig
    TransformerConfig <|-- MoEConfig
    XTunerBaseModelConfig --> TrainEngine : model_cfg
```

Sources:
- [xtuner/v1/model/base.py:133-183]()
- [xtuner/v1/model/moe/moe.py:140-174]()
- [xtuner/v1/engine/train_engine.py:141-181]()

## Supervised Fine-tuning Workflow

The SFT workflow centers around the `Trainer` class. For details, see [Supervised Fine-Tuning Workflow](#3.1).

- **Loss Computation**: Uses `CELossConfig` for Cross Entropy loss with support for different reduction modes and chunking [xtuner/v1/loss/ce_loss.py:14-40]().
- **Gradient Accumulation**: Managed within `TrainEngine.train_step` based on `intra_layer_micro_batch` [xtuner/v1/engine/train_engine.py:195-210]().
- **Checkpointing**: Supports DCP (Distributed Checkpoint) for sharded saving via `save_dcp` and HF format for compatibility [xtuner/v1/engine/train_engine.py:99-106](), [xtuner/v1/train/trainer.py:120-131]().
- **Optimizers**: Supports advanced optimizers like `AdamW`, `Muon`, and `SwapAdamW` for memory efficiency.

Sources:
- [xtuner/v1/train/trainer.py:803-880]()
- [xtuner/v1/engine/train_engine.py:199-235]()

## Reinforcement Learning with Ray

The RL workflow uses `RLTrainer` or `RLDisaggregatedTrainer` to manage a distributed system of Ray actors. For details, see [Reinforcement Learning with Ray](#3.2).

- **Orchestration**: `RLTrainer` coordinates `RolloutController` for inference and `TrainingController` for policy updates [xtuner/v1/train/rl_trainer.py:278-310]().
- **Agent Loop**: `AgentLoopManager` handles the production of batches, managing the `ReplayBuffer` and interaction with the rollout system.
- **Rollout**: `RolloutWorker` (supporting `lmdeploy`, `vllm`, or `sglang` backends) runs inference servers to generate model responses [xtuner/v1/rl/rollout/worker.py:68-85]().
- **Weight Synchronization**: `TrainingController` binds to rollout targets to update weights via NCCL or other transport types.

Sources:
- [xtuner/v1/train/rl_trainer.py:186-258]()
- [xtuner/v1/rl/rollout/worker.py:88-142]()
- [xtuner/v1/rl/rollout/controller.py:30-67]()

## Configuration System and Setup

XTuner uses a Pydantic-based configuration system for strict validation and type safety. For details, see [Configuration System and Setup](#3.3).

- **Validation**: All config classes (e.g., `TrainerConfig`, `BaseRLTrainerConfig`) inherit from Pydantic's `BaseModel` [xtuner/v1/train/trainer.py:306-307]().
- **CLI Integration**: Uses `TrainingArguments` for CLI parsing and supports merging config options via `--cfg-options`.
- **HF Integration**: Models can be initialized from HuggingFace via `from_hf` and saved back using `save_hf` [xtuner/v1/model/base.py:155-180]().

Sources:
- [xtuner/v1/train/trainer.py:306-382]()
- [xtuner/v1/model/base.py:133-151]()

---

