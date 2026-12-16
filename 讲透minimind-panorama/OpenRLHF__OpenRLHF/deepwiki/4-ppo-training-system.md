<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRLHF/OpenRLHF · page 4 PPO Training System · fetched 2026-11-26 -->

# PPO Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrlhf/cli/train_ppo_ray.py](openrlhf/cli/train_ppo_ray.py)
- [openrlhf/trainer/ppo_trainer.py](openrlhf/trainer/ppo_trainer.py)
- [openrlhf/trainer/ppo_trainer_async.py](openrlhf/trainer/ppo_trainer_async.py)

</details>



## Purpose and Scope

The PPO Training System is OpenRLHF's distributed reinforcement learning pipeline, implementing Proximal Policy Optimization (PPO) and its variants (such as REINFORCE++, RLOO, and GRPO) for Reinforcement Learning from Human Feedback (RLHF). It orchestrates multiple distributed model actor groups (Actor, Critic, Reward, Reference) and vLLM inference engines over a Ray cluster to execute high-throughput experience generation, advantage estimation, and gradient updates [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:151-165]().

This is a **parent page**. For detailed technical documentation on each subsystem, refer to the child pages:
- [Experience Generation and Rollout Collection](#4.1) — Explain how `SamplesGenerator` dispatches prompts to vLLM engines, processes responses into `Experience` objects, and implements dynamic filtering [openrlhf/trainer/ppo_trainer_async.py:58-64]().
- [Advantage Computation and RL Algorithms](#4.2) — Detail the `RemoteExperienceMaker`'s enrichment process, advantage estimation methods (GAE, REINFORCE, RLOO, GRPO), reward shaping strategies, and length penalty mechanisms (DAPO, ProRL) [openrlhf/trainer/ppo_trainer.py:178-181]().
- [Actor Training and Policy Optimization](#4.3) — Document the `ActorPPOTrainer` and `PolicyModelActor`, including PPO loss computation, dual-clip mechanisms, importance sampling correction, and weight synchronization with vLLM [openrlhf/cli/train_ppo_ray.py:84-91]().
- [Critic Training and Value Estimation](#4.4) — Explain the `CriticPPOTrainer` and `CriticModelActor`, including value loss computation, replay buffer management, and value clipping [openrlhf/cli/train_ppo_ray.py:119-127]().
- [Ray-based Distributed Orchestration](#4.5) — Describe how `RayActorGroup` manages model groups, placement groups for resource allocation, and distributed initialization across nodes [openrlhf/cli/train_ppo_ray.py:40-50](), [openrlhf/trainer/ray/launcher.py]().
- [vLLM Integration and Inference Acceleration](#4.6) — Detail the `LLMRayActor` and vLLM engine creation, including model weight updates, CUDA IPC optimization, prefix caching, and sleep mode [openrlhf/cli/train_ppo_ray.py:66-82]().
- [Hybrid Engine and Resource Colocation](#4.7) — Explain model colocation strategies (`colocate_actor_ref`, `colocate_critic_reward`, `colocate_all_models`), sleep mode coordination, and GPU memory sharing between training and inference [openrlhf/cli/train_ppo_ray.py:41-50](), [openrlhf/cli/train_ppo_ray.py:109-117]().

Sources: [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:148-181](), [openrlhf/trainer/ppo_trainer_async.py:58-64]()

## System Architecture

The PPO Training System uses a distributed actor model managed through Ray. The CLI entrypoint `train()` sets up placement groups (`placement_group`) and initializes the actor groups for the policy, critic, reward, and reference models [openrlhf/cli/train_ppo_ray.py:19-50]().

Title: "PPO Training System Component Hierarchy"
```mermaid
graph TB
    subgraph "CLI Entrypoint"
        CLI["openrlhf/cli/train_ppo_ray.py:train()"]
    end

    subgraph "Ray Cluster Infrastructure"
        PG["ray.util.placement_group.placement_group()"]
        VLLM["openrlhf/trainer/ray/create_vllm_engines()"]
        ActorGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(PolicyModelActor)"]
        CriticGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(CriticModelActor)"]
        RewardGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(RewardModelActor)"]
        RefGrp["openrlhf/trainer/ray/launcher.RayActorGroup<br/>(ReferenceModelActor)"]
    end

    subgraph "Trainer Orchestration"
        TrainerSync["openrlhf/trainer/ppo_trainer.PPOTrainer"]
        TrainerAsync["openrlhf/trainer/ppo_trainer_async.TrainingActor"]
    end

    CLI --> PG
    CLI --> VLLM
    CLI --> ActorGrp
    CLI --> CriticGrp
    CLI --> RewardGrp
    CLI --> RefGrp
    
    ActorGrp --> TrainerSync
    VLLM --> TrainerSync
    CriticGrp --> TrainerSync
    RewardGrp --> TrainerSync
    RefGrp --> TrainerSync

    ActorGrp --> TrainerAsync
    VLLM --> TrainerAsync
```

**Core Code Entities:**

| Component | Code Entity | File Path | Purpose |
|-----------|-------------|-----------|---------|
| CLI Entrypoint | `train()` | [openrlhf/cli/train_ppo_ray.py:19]() | Initializes Ray environment, placement groups, and actors |
| Sync Trainer | `PPOTrainer` | [openrlhf/trainer/ppo_trainer.py:151]() | Synchronous PPO training loop controller |
| Async Trainer | `TrainingActor` | [openrlhf/trainer/ppo_trainer_async.py:168]() | Asynchronous PPO training loop controller |
| Sample Generator | `SamplesGenerator` | [openrlhf/trainer/ppo_utils/samples_generator.py]() | Dispatches prompts to vLLM engines |
| Experience Maker | `RemoteExperienceMaker` | [openrlhf/trainer/ppo_utils/experience_maker.py:19]() | Computes rewards, values, and advantages |
| Actor Worker | `PolicyModelActor` | [openrlhf/trainer/ray/ppo_actor.py:37]() | Actor model worker wrapping DeepSpeed |
| Critic Worker | `CriticModelActor` | [openrlhf/trainer/ray/ppo_critic.py:24]() | Critic model worker wrapping DeepSpeed |

Sources: [openrlhf/cli/train_ppo_ray.py:19-185](), [openrlhf/trainer/ppo_trainer.py:151-186](), [openrlhf/trainer/ppo_trainer_async.py:168-178]()

## Training Loop Execution and Pipeline Subsystems

The training pipeline iterates through four distinct phases per update step: rollout generation via vLLM engines [openrlhf/cli/train_ppo_ray.py:66-82](), experience enrichment and advantage computation via `RemoteExperienceMaker` [openrlhf/trainer/ppo_trainer.py:178-181](), model optimization on training actors [openrlhf/cli/train_ppo_ray.py:84-127](), and parameter synchronization [openrlhf/trainer/ray/ppo_actor.py:105-148]().

Title: "PPO Training Loop Call Graph"
```mermaid
graph TB
    subgraph "Phase 1: Rollout"
        Gen["SamplesGenerator.generate_samples()<br/>openrlhf/trainer/ppo_utils/samples_generator.py"]
        VCall["batch_vllm_engine_call()<br/>openrlhf/trainer/ray/vllm_engine.py"]
        Gen --> VCall
    end

    subgraph "Phase 2: Experience Creation"
        ExpMake["RemoteExperienceMaker.make_experience_batch()<br/>openrlhf/trainer/ppo_utils/experience_maker.py"]
        AdvComp["compute_advantages_and_returns()"]
        ExpMake --> AdvComp
    end

    subgraph "Phase 3: Model Optimization"
        ActorTrain["ActorPPOTrainer.ppo_train()<br/>openrlhf/trainer/ray/ppo_actor.py"]
        CriticTrain["CriticPPOTrainer.ppo_train()<br/>openrlhf/trainer/ray/ppo_critic.py"]
    end

    subgraph "Phase 4: Weight Synchronization"
        Sync["ActorPPOTrainer.broadcast_to_vllm()<br/>openrlhf/trainer/ray/ppo_actor.py"]
    end

    VCall --> ExpMake
    AdvComp --> ActorTrain
    ActorTrain --> CriticTrain
    CriticTrain --> Sync
```

For detailed subsystems, see the respective child pages:
- **Experience Generation**: For rollout collection details, see [Experience Generation and Rollout Collection](#4.1).
- **Advantage Estimation**: For GAE and algorithm details, see [Advantage Computation and RL Algorithms](#4.2).
- **Actor Optimization**: For policy training details, see [Actor Training and Policy Optimization](#4.3).
- **Critic Value Estimation**: For value loss details, see [Critic Training and Value Estimation](#4.4).
- **Ray Orchestration**: For actor groups and placement groups, see [Ray-based Distributed Orchestration](#4.5).
- **vLLM Inference Acceleration**: For engine creation and weight updates, see [vLLM Integration and Inference Acceleration](#4.6).
- **Hybrid Engine Colocation**: For GPU memory sharing, see [Hybrid Engine and Resource Colocation](#4.7).

Sources: [openrlhf/cli/train_ppo_ray.py:66-127](), [openrlhf/trainer/ppo_trainer.py:178-181](), [openrlhf/trainer/ppo_utils/samples_generator.py]()

## Key Data Structure: Experience

The `Experience` dataclass acts as the primary data container transferred between rollout generation and model training [openrlhf/trainer/ppo_utils/experience.py](). It stores token sequences, attention masks, actor/reference log probabilities, value estimates, advantages, and scalar rewards. The `NaiveReplayBuffer` manages these `Experience` objects [openrlhf/trainer/ppo_utils/replay_buffer.py:17-58]().

Sources: [openrlhf/trainer/ppo_utils/experience.py](), [openrlhf/trainer/ppo_utils/replay_buffer.py:17-58]()

---

