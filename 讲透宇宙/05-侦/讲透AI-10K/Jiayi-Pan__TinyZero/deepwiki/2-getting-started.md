<!-- source: DeepWiki mcp.deepwiki.com · repo Jiayi-Pan/TinyZero · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/start/install.rst](docs/start/install.rst)
- [docs/start/quickstart.rst](docs/start/quickstart.rst)
- [docs/workers/ray_trainer.rst](docs/workers/ray_trainer.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [verl/version/version](verl/version/version)
- [verl/workers/critic/megatron_critic.py](verl/workers/critic/megatron_critic.py)

</details>



This page provides an overview of setting up and running TinyZero, a reproduction of DeepSeek R1 Zero capabilities using the veRL framework for countdown and mathematical reasoning tasks. For a general overview of TinyZero, see [Overview](#1).

## System Architecture Overview

TinyZero leverages the veRL framework's distributed PPO training system. The architecture consists of three main components that work together through Ray's distributed computing framework:

**Core Training Components and Code Entities**
```mermaid
graph TB
    subgraph "verl.trainer.main_ppo Entry Point"
        MainPPO["main_ppo.py"] --> RayPPOTrainer["RayPPOTrainer"]
        RayPPOTrainer --> RewardManager["RewardManager"]
    end
    
    subgraph "Distributed Worker System"
        ActorRolloutRefWorker["ActorRolloutRefWorker<br/>verl.workers.fsdp_workers"] 
        CriticWorker["CriticWorker<br/>verl.workers.critic"]
        RewardModelWorker["RewardModelWorker<br/>verl.workers.reward_model"]
    end
    
    subgraph "TinyZero Demo Implementation"
        CountdownReward["countdown.py<br/>reward scoring"]
        DataPreprocess["data_preprocess/<br/>countdown.py"]
        TrainScript["scripts/<br/>train_tiny_zero.sh"]
    end
    
    RayPPOTrainer --> ActorRolloutRefWorker
    RayPPOTrainer --> CriticWorker
    RayPPOTrainer --> RewardModelWorker
    
    RewardManager --> CountdownReward
    DataPreprocess --> RayPPOTrainer
    TrainScript --> MainPPO
```

Sources: [verl/trainer/main_ppo.py](), [verl/workers/fsdp_workers.py](), [verl/workers/critic/megatron_critic.py:1-230](), [examples/data_preprocess/countdown.py](), [scripts/train_tiny_zero.sh]()

## Prerequisites

TinyZero requires the following system components:

- Python ≥ 3.9 
- CUDA ≥ 12.1
- GPU memory: 24GB+ for 1.5B models, 40GB+ for 3B models
- Dependencies: PyTorch 2.4.0, vLLM ≤ 0.6.3, Ray, transformers < 4.48

Sources: [requirements.txt:1-15](), [pyproject.toml:24-44](), [docs/start/install.rst:4-10]()

## High-Level Workflow

The TinyZero training workflow follows a standard reinforcement learning pattern with distributed execution:

**PPO Training Flow with Code Components**
```mermaid
sequenceDiagram
    participant MainPPO as "main_ppo.py"
    participant RayPPOTrainer as "RayPPOTrainer"
    participant ActorWorker as "ActorRolloutRefWorker"
    participant CriticWorker as "CriticWorker"
    participant RewardManager as "RewardManager"
    
    MainPPO->>RayPPOTrainer: Initialize with config
    RayPPOTrainer->>ActorWorker: generate_sequences(batch)
    ActorWorker->>RayPPOTrainer: Return generated responses
    RayPPOTrainer->>CriticWorker: compute_values(batch)
    CriticWorker->>RayPPOTrainer: Return value predictions
    RayPPOTrainer->>RewardManager: compute rewards
    RewardManager->>RayPPOTrainer: Return reward scores
    RayPPOTrainer->>CriticWorker: update_critic(batch)
    RayPPOTrainer->>ActorWorker: update_actor(batch)
```

Sources: [verl/trainer/main_ppo.py](), [docs/workers/ray_trainer.rst:100-244]()

## Getting Started Steps

1. **Installation and Setup**: Install dependencies and configure environment
   - See [Installation and Setup](#2.1) for detailed instructions

2. **Quick Start Guide**: Run your first TinyZero training
   - See [Quick Start Guide](#2.2) for step-by-step tutorial

## Key Configuration Components

TinyZero uses Hydra configuration management with several key configuration files:

| Configuration File | Purpose | Key Settings |
|-------------------|---------|--------------|
| `ppo_trainer.yaml` | Core PPO training parameters | Batch sizes, learning rates, epochs |
| `countdown` reward config | Countdown task reward function | Target validation, equation scoring |
| Environment variables | Runtime configuration | Model paths, GPU allocation |

The main entry point `verl.trainer.main_ppo` accepts configuration overrides for all training parameters.

Sources: [verl/trainer/config/ppo_trainer.yaml](), [verl/trainer/main_ppo.py]()

## Understanding the Training Flow

The PPO training flow in TinyZero consists of several key steps that form a reinforcement learning cycle:

```mermaid
sequenceDiagram
    participant Driver as Driver Process
    participant ActorWG as Actor/Rollout Worker Group
    participant CriticWG as Critic Worker Group
    participant RefWG as Reference Policy Worker Group
    
    Driver->>Driver: Load batch from dataloader
    Driver->>ActorWG: Send batch for generation
    ActorWG->>ActorWG: Generate sequences
    ActorWG->>Driver: Return generation results
    
    Driver->>RefWG: Compute reference log probabilities
    RefWG->>Driver: Return reference log probs
    
    Driver->>CriticWG: Compute values
    CriticWG->>Driver: Return values
    
    Driver->>Driver: Compute rewards
    Driver->>Driver: Apply KL penalty
    Driver->>Driver: Compute advantages
    
    Driver->>CriticWG: Update critic model
    CriticWG->>Driver: Return critic metrics
    
    Driver->>ActorWG: Update actor model
    ActorWG->>Driver: Return actor metrics
    
    Driver->>Driver: Log metrics
    Driver->>Driver: Periodically save checkpoints
```

Sources: [docs/workers/ray_trainer.rst:100-244]()

## Key Training Parameters

The training process can be customized through various parameters in the training script:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `data.train_files` | Path to training dataset | `$DATA_DIR/train.parquet` |
| `data.val_files` | Path to validation dataset | `$DATA_DIR/test.parquet` |
| `data.train_batch_size` | Training batch size | 256 |
| `data.val_batch_size` | Validation batch size | 1312 |
| `data.max_prompt_length` | Maximum prompt length | 256 |
| `data.max_response_length` | Maximum response length | 1024 |
| `actor_rollout_ref.model.path` | Path to base model | `$BASE_MODEL` |
| `actor_rollout_ref.actor.optim.lr` | Actor learning rate | 1e-6 |
| `critic.optim.lr` | Critic learning rate | 1e-5 |
| `algorithm.kl_ctrl.kl_coef` | KL penalty coefficient | 0.001 |
| `trainer.n_gpus_per_node` | GPUs per node | `$N_GPUS` |
| `trainer.total_epochs` | Total training epochs | 15 |

Sources: [scripts/train_tiny_zero.sh:1-32]()

## Reward System

The reward system is a critical component of reinforcement learning in TinyZero. For the countdown task, the reward function:

1. Extracts the solution equation from the model's output
2. Validates that the equation only uses available numbers once
3. Evaluates the equation to check if it equals the target number
4. Assigns a score based on correctness

```mermaid
flowchart TD
    subgraph "Countdown Task Reward System"
        ModelOutput["Model Output"] --> ExtractSolution["extract_solution()"]
        ExtractSolution --> ValidateEquation["validate_equation()"]
        ValidateEquation --> EvaluateEquation["evaluate_equation()"]
        EvaluateEquation --> ComputeScore["compute_score()"]
        
        TargetNumber["Target Number"] --> ComputeScore
        AvailableNumbers["Available Numbers"] --> ComputeScore
        
        ComputeScore --> RewardScore["Final Reward Score"]
    end
```

Sources: [verl/utils/reward_score/countdown.py:1-111]()

## Experiment Tracking

TinyZero integrates with Weights & Biases (wandb) for experiment tracking. Training progress, metrics, and results are automatically logged when configured:

```bash
# Add to your training script or command
trainer.logger=['wandb']
trainer.project_name=TinyZero
trainer.experiment_name=$EXPERIMENT_NAME
```

You can view the experiment logs at: https://wandb.ai/jiayipan/TinyZero

Sources: [README.md:11-12](), [scripts/train_tiny_zero.sh:22-30]()

## Troubleshooting

### Out-of-Memory Issues

If you encounter out-of-memory errors, try these solutions:

1. Enable gradient checkpointing:
   ```bash
   critic.model.enable_gradient_checkpointing=True
   ```
   
2. Reduce batch sizes:
   ```bash
   actor_rollout_ref.actor.ppo_mini_batch_size=32  # Default is 64
   actor_rollout_ref.actor.ppo_micro_batch_size=4  # Default is 8
   ```

3. Increase GPU count or use a model with fewer parameters

Sources: [README.md:47-47](), [docs/start/quickstart.rst:132-138]()

## Next Steps

After successfully setting up and running TinyZero, you might want to:

1. Explore the [Core Training System](#3) to understand the PPO training architecture in more depth
2. Learn about the [Reward System](#5) to customize rewards for your specific tasks
3. Experiment with different models and tasks by modifying the configuration
4. Contribute to the TinyZero project by adding new features or fixing issues

Sources: [README.md:1-113]()

---

