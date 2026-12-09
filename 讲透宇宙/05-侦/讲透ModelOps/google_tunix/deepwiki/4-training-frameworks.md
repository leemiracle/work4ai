<!-- source: DeepWiki mcp.deepwiki.com · repo google/tunix · page 4 Training Frameworks · fetched 2026-11-28 -->

# Training Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/reliability.md](docs/reliability.md)
- [tests/distillation/distillation_trainer_test.py](tests/distillation/distillation_trainer_test.py)
- [tests/distillation/strategies/logit_test.py](tests/distillation/strategies/logit_test.py)
- [tests/rl/grpo/grpo_learner_test.py](tests/rl/grpo/grpo_learner_test.py)
- [tests/rl/ppo/ppo_helpers_test.py](tests/rl/ppo/ppo_helpers_test.py)
- [tests/rl/ppo/ppo_learner_test.py](tests/rl/ppo/ppo_learner_test.py)
- [tests/rl/rl_cluster_test.py](tests/rl/rl_cluster_test.py)
- [tests/rl/rl_learner_test.py](tests/rl/rl_learner_test.py)
- [tests/rl/rl_utils_test.py](tests/rl/rl_utils_test.py)
- [tests/sft/checkpoint_manager_test.py](tests/sft/checkpoint_manager_test.py)
- [tests/sft/peft_trainer_test.py](tests/sft/peft_trainer_test.py)
- [tests/sft/sharding_utils_test.py](tests/sft/sharding_utils_test.py)
- [tunix/distillation/distillation_trainer.py](tunix/distillation/distillation_trainer.py)
- [tunix/distillation/strategies/base_strategy.py](tunix/distillation/strategies/base_strategy.py)
- [tunix/distillation/strategies/logit.py](tunix/distillation/strategies/logit.py)
- [tunix/rl/grpo/grpo_learner.py](tunix/rl/grpo/grpo_learner.py)
- [tunix/rl/ppo/ppo_learner.py](tunix/rl/ppo/ppo_learner.py)
- [tunix/rl/rl_cluster.py](tunix/rl/rl_cluster.py)
- [tunix/rl/rl_learner.py](tunix/rl/rl_learner.py)
- [tunix/rl/trainer.py](tunix/rl/trainer.py)
- [tunix/rl/utils.py](tunix/rl/utils.py)
- [tunix/sft/checkpoint_manager.py](tunix/sft/checkpoint_manager.py)
- [tunix/sft/peft_trainer.py](tunix/sft/peft_trainer.py)
- [tunix/sft/sharding_utils.py](tunix/sft/sharding_utils.py)

</details>



Tunix provides a unified post-training framework built on JAX and Flax NNX, supporting three primary training methodologies: Supervised Fine-Tuning (SFT), Reinforcement Learning (RL) including experimental agentic workflows, and Knowledge Distillation. All frameworks share a common infrastructure foundation centered around `PeftTrainer`, Orbax checkpointing, JAX mesh sharding (`jax.sharding.Mesh`), and metrics logging. 

This page provides a high-level overview of Tunix's training infrastructure and methodologies. For comprehensive technical details, see the child pages:
- [Supervised Fine-Tuning (SFT)](#4.1)
- [Reinforcement Learning (RL)](#4.2)
- [Agentic RL (Experimental)](#4.3)
- [Knowledge Distillation](#4.4)

**Sources:** [tunix/sft/peft_trainer.py:167-206](), [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/grpo/grpo_learner.py:133-153]()

## Framework Overview and Architecture

All training frameworks in Tunix leverage `PeftTrainer` as their core execution engine or base class. This ensures consistent gradient accumulation, compiled training steps via `nnx.jit`, memory management, and distributed sharding across multi-device TPU/GPU topologies.

```mermaid
graph TB
    subgraph "Base Infrastructure"
        PeftTrainer["peft_trainer.PeftTrainer"]
        TrainingConfig["configs.TrainingConfig"]
        CheckpointManager["checkpoint_manager.CheckpointManager"]
        MetricsLogger["metrics_logger.MetricsLogger"]
    end
    
    subgraph "Supervised Fine-Tuning [4.1]"
        PeftTrainer
        DPOTrainer["DPOTrainer"]
        ORPOTrainer["ORPOTrainer"]
    end
    
    subgraph "Reinforcement Learning [4.2]"
        RLCluster["rl_cluster.RLEngine / RLCluster"]
        RLLearner["rl_learner.RLLearner"]
        GRPOLearner["grpo_learner.GRPOLearner"]
        PPOLearner["ppo_learner.PPOLearner"]
    end
    
    subgraph "Agentic RL [4.3]"
        AgenticRLLearner["AgenticRLLearner"]
        RolloutOrchestrator["RolloutOrchestrator"]
    end
    
    subgraph "Knowledge Distillation [4.4]"
        DistillationTrainer["DistillationTrainer"]
        LogitStrategy["strategies.LogitStrategy"]
    end
    
    PeftTrainer --> DPOTrainer
    PeftTrainer --> ORPOTrainer
    PeftTrainer --> DistillationTrainer
    
    RLLearner --> GRPOLearner
    RLLearner --> PPOLearner
    RLLearner --> AgenticRLLearner
    
    RLCluster --> RLLearner
    PeftTrainer --> TrainingConfig
    PeftTrainer --> CheckpointManager
    PeftTrainer --> MetricsLogger
    
    style PeftTrainer stroke-width:3px
    style RLCluster stroke-width:3px
```

**Sources:** [tunix/sft/peft_trainer.py:167-241](), [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/rl_learner.py:54-106]()

## Supervised Fine-Tuning (SFT)

The Supervised Fine-Tuning framework enables full fine-tuning and Parameter-Efficient Fine-Tuning (PEFT) such as LoRA and QLoRA, alongside preference optimization techniques like Direct Preference Optimization (DPO) and Odds Ratio Preference Optimization (ORPO). 

The core execution is managed by `PeftTrainer`, which handles gradient computation, micro-batching via `GradientAccumulator`, and optimizer integration with `nnx.Optimizer`.

For complete details on full fine-tuning, PEFT configuration, preference losses, and the training lifecycle, see [Supervised Fine-Tuning (SFT)](#4.1).

**Sources:** [tunix/sft/peft_trainer.py:167-210](), [tests/sft/peft_trainer_test.py:175-196]()

## Reinforcement Learning (RL)

Tunix provides a distributed Reinforcement Learning training stack centered around `RLEngine` (aliased as `RLCluster`) and `RLLearner` subclasses like `GRPOLearner` and `PPOLearner`. The architecture separates responsibilities across model roles (Actor, Critic, Reference, Reward, and Rollout) mapped across distributed JAX meshes.

Algorithms such as Group Relative Policy Optimization (GRPO) and Proximal Policy Optimization (PPO) compute group advantages or GAE estimates, coordinating trajectory rollouts and policy gradient updates.

For in-depth coverage of cluster configuration, advantage estimation algorithms, loss functions, and orchestration, see [Reinforcement Learning (RL)](#4.2).

**Sources:** [tunix/rl/rl_cluster.py:73-158](), [tunix/rl/grpo/grpo_learner.py:133-153](), [tunix/rl/ppo/ppo_learner.py:118-141]()

## Agentic RL (Experimental)

The experimental agentic RL framework extends standard reinforcement learning to multi-turn interactions, tool use, and asynchronous trajectory collection. It introduces components like `AgenticRLLearner`, `RolloutOrchestrator`, and `TrajectoryCollectEngine` utilizing a producer-consumer asynchronous pattern.

This framework supports complex reasoning tasks and tool-use environments with versioned policies and off-policy filtering.

For detailed documentation on multi-turn episode handling, tool integration, and agentic GRPO, see [Agentic RL (Experimental)](#4.3).

**Sources:** [tunix/rl/grpo/grpo_learner.py:48-110](), [tunix/rl/rl_cluster.py:73-95]()

## Knowledge Distillation

Knowledge Distillation enables efficient model compression by transferring capabilities from a large teacher model to a smaller student model. The `DistillationTrainer` coordinates teacher-student forward passes, extracting features or logit distributions to guide student parameter updates.

Tunix supports strategies such as `LogitStrategy` with temperature scaling and KL divergence loss combination alongside standard cross-entropy task loss.

For implementation specifics, feature pooling, and distillation strategies, see [Knowledge Distillation](#4.4).

**Sources:** [tunix/distillation/distillation_trainer.py]()

---

