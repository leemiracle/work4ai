<!-- source: DeepWiki mcp.deepwiki.com · repo hiyouga/EasyR1 · page 6 Training Pipeline · fetched 2026-11-13 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [verl/trainer/core_algos.py](verl/trainer/core_algos.py)
- [verl/trainer/ray_trainer.py](verl/trainer/ray_trainer.py)
- [verl/utils/torch_functional.py](verl/utils/torch_functional.py)
- [verl/workers/critic/config.py](verl/workers/critic/config.py)

</details>



## Overview

The Training Pipeline in EasyR1 orchestrates the complete reinforcement learning workflow from data generation to model updates. The pipeline is implemented in the `RayPPOTrainer` class, which coordinates distributed workers to execute the PPO training algorithm across multiple phases: **rollout generation**, **reward evaluation**, **advantage computation**, and **policy/value updates**.

This page provides a high-level overview of the training pipeline architecture and data flow. For implementation details, see:
- [Training Loop Overview (6.1)](#) - Detailed breakdown of the main training loop
- [RL Algorithms (6.2)](#) - Supported RL algorithms and their configurations
- [Actor-Critic Implementation (6.3)](#) - Worker implementations for policy and value updates
- [Sequence Generation with vLLM (6.4)](#) - Rollout generation using vLLM inference engine

## Training Pipeline Architecture

The training pipeline consists of four main phases executed in each training step:

```mermaid
graph TB
    subgraph "Phase 1: Rollout Generation"
        LoadPrompts["Load Prompts<br/>train_dataloader"]
        GenerateSeqs["Generate Sequences<br/>actor_rollout_ref_wg.generate_sequences()"]
        FilterSeqs["Optional: Online Filtering<br/>Filter by reward threshold"]
        LoadPrompts --> GenerateSeqs
        GenerateSeqs --> FilterSeqs
    end
    
    subgraph "Phase 2: Evaluation"
        ComputeReward["Compute Rewards<br/>reward_fn.compute_reward()"]
        ComputeOldLogProbs["Compute Old Log Probs<br/>actor_rollout_ref_wg.compute_log_probs()"]
        ComputeRefLogProbs["Compute Ref Log Probs<br/>actor_rollout_ref_wg.compute_ref_log_probs()"]
        ComputeValues["Compute Values<br/>critic_wg.compute_values()"]
        
        ComputeReward --> ComputeOldLogProbs
        ComputeOldLogProbs --> ComputeRefLogProbs
        ComputeRefLogProbs --> ComputeValues
    end
    
    subgraph "Phase 3: Advantage Computation"
        ApplyKL["Apply KL Penalty<br/>apply_kl_penalty()"]
        ComputeAdv["Compute Advantages<br/>compute_advantage()"]
        
        ApplyKL --> ComputeAdv
    end
    
    subgraph "Phase 4: Model Updates"
        UpdateCritic["Update Critic<br/>critic_wg.update_critic()"]
        UpdateActor["Update Actor<br/>actor_rollout_ref_wg.update_actor()"]
        
        UpdateCritic --> UpdateActor
    end
    
    FilterSeqs --> ComputeReward
    ComputeValues --> ApplyKL
    ComputeAdv --> UpdateCritic
    UpdateActor --> LoadPrompts
```

**Training Loop Phases:**
- **Phase 1 (Rollout)**: Generate sequences from prompts using the current policy via vLLM inference
- **Phase 2 (Evaluation)**: Compute rewards, log probabilities, reference log probabilities, and values
- **Phase 3 (Advantage)**: Apply KL penalty and compute advantage estimates using configured estimator
- **Phase 4 (Updates)**: Update critic and actor models using PPO loss functions

Sources: [verl/trainer/ray_trainer.py:561-704]()

## Data Flow Through Pipeline

The training pipeline processes data through a series of transformations, managed primarily on the driver process using the `DataProto` protocol:

**Data Flow Diagram:**
```mermaid
flowchart LR
    subgraph "Input Data"
        Dataset["RLHFDataset<br/>prompts + ground_truth"]
        Iterator["StatefulDataLoader<br/>Batched iteration"]
    end
    
    subgraph "Rollout Phase"
        GenBatch["DataProto<br/>input_ids, attention_mask, position_ids"]
        vLLMGen["vLLMRollout<br/>Generate n responses per prompt"]
        GenOutput["DataProto<br/>responses, prompts, response_mask"]
    end
    
    subgraph "Evaluation Phase"
        RewardComp["reward_fn<br/>Compute token_level_scores"]
        LogProbsComp["Actor/Ref Models<br/>Compute log_probs"]
        ValuesComp["Critic Model<br/>Compute values"]
        EvalData["DataProto<br/>rewards, old_log_probs, ref_log_probs, values"]
    end
    
    subgraph "Advantage Phase"
        KLPenalty["apply_kl_penalty()<br/>token_level_rewards = scores - kl*coef"]
        AdvComp["compute_advantage()<br/>GAE/GRPO/RLOO/ReMax"]
        AdvData["DataProto<br/>advantages, returns"]
    end
    
    subgraph "Update Phase"
        CriticUpdate["critic_wg.update_critic()<br/>Value loss backprop"]
        ActorUpdate["actor_rollout_ref_wg.update_actor()<br/>Policy loss backprop"]
        Metrics["Metrics<br/>Loss values, KL, clipfrac"]
    end
    
    Dataset --> Iterator
    Iterator --> GenBatch
    GenBatch --> vLLMGen
    vLLMGen --> GenOutput
    
    GenOutput --> RewardComp
    GenOutput --> LogProbsComp
    GenOutput --> ValuesComp
    RewardComp --> EvalData
    LogProbsComp --> EvalData
    ValuesComp --> EvalData
    
    EvalData --> KLPenalty
    KLPenalty --> AdvComp
    AdvComp --> AdvData
    
    AdvData --> CriticUpdate
    AdvData --> ActorUpdate
    CriticUpdate --> Metrics
    ActorUpdate --> Metrics
```

**Key Data Structures:**
- **DataProto**: Container for batched tensor and non-tensor data, used to pass data between components
- **Batch Keys**: `input_ids`, `attention_mask`, `position_ids`, `prompts`, `responses`, `response_mask`, `token_level_scores`, `old_log_probs`, `ref_log_probs`, `values`, `advantages`, `returns`
- **Non-Tensor Batch**: `uid`, `raw_prompt_ids`, `multi_modal_data`, `ground_truth`
- **Meta Info**: `min_pixels`, `max_pixels`, `video_fps`, `temperature`, `n` (samples per prompt)

Sources: [verl/trainer/ray_trainer.py:466-648](), [verl/protocol.py]()

## Training Loop Control Flow

The main training loop in `RayPPOTrainer.fit()` executes for a configured number of steps:

**Main Loop Structure:**
```mermaid
flowchart TD
    Start["Start Training<br/>global_step = 0"] --> LoadCkpt["_load_checkpoint()<br/>Resume from checkpoint if exists"]
    LoadCkpt --> PreVal{"val_before_train?"}
    PreVal -->|Yes| PreValidate["_validate()<br/>Compute validation metrics"]
    PreVal -->|No| LoopCheck
    PreValidate --> LoopCheck
    
    LoopCheck{"global_step <<br/>training_steps?"} -->|Yes| StepStart["global_step += 1"]
    LoopCheck -->|No| FinalVal
    
    StepStart --> MakeBatch["_make_batch_data()<br/>Generate rollout batch"]
    MakeBatch --> Balance["_balance_batch()<br/>Balance seqlen across GPUs"]
    Balance --> RewardCheck{"Rewards<br/>computed?"}
    RewardCheck -->|No| ComputeReward["reward_fn.compute_reward()"]
    RewardCheck -->|Yes| OldLogProbs
    ComputeReward --> OldLogProbs["compute_log_probs()<br/>Actor model forward"]
    
    OldLogProbs --> RefCheck{"use_reference<br/>_policy?"}
    RefCheck -->|Yes| RefLogProbs["compute_ref_log_probs()<br/>Reference model forward"]
    RefCheck -->|No| CriticCheck
    RefLogProbs --> CriticCheck{"use_critic?"}
    CriticCheck -->|Yes| ComputeVals["compute_values()<br/>Critic model forward"]
    CriticCheck -->|No| AdvPhase
    ComputeVals --> AdvPhase["compute_advantage()<br/>Apply KL, compute adv/returns"]
    
    AdvPhase --> UpdateCriticCheck{"use_critic?"}
    UpdateCriticCheck -->|Yes| UpdateCrit["update_critic()<br/>Critic gradient update"]
    UpdateCriticCheck -->|No| UpdateActorCheck
    UpdateCrit --> UpdateActorCheck{"global_step ><br/>critic_warmup?"}
    UpdateActorCheck -->|Yes| UpdateAct["update_actor()<br/>Actor gradient update"]
    UpdateActorCheck -->|No| ValFreq
    UpdateAct --> ValFreq{"val_freq > 0 &&<br/>step % val_freq == 0?"}
    
    ValFreq -->|Yes| Validate["_validate()<br/>Run validation"]
    ValFreq -->|No| SaveFreq
    Validate --> SaveFreq{"save_freq > 0 &&<br/>step % save_freq == 0?"}
    SaveFreq -->|Yes| SaveCkpt["_save_checkpoint()<br/>Save model state"]
    SaveFreq -->|No| LogMetrics
    SaveCkpt --> LogMetrics["logger.log()<br/>Log step metrics"]
    
    LogMetrics --> LoopCheck
    
    FinalVal["_validate()<br/>Final validation"] --> FinalSave["_save_checkpoint()<br/>Final checkpoint"]
    FinalSave --> End["Training Complete"]
```

**Training Step Count:**
The total number of training steps is computed based on configuration:
- If `config.trainer.max_steps` is set, use that value directly
- Otherwise: `total_steps = (dataset_size / rollout_batch_size) * total_epochs`
- The optimizer learning rate schedule uses this count for warmup and decay

Sources: [verl/trainer/ray_trainer.py:561-704](), [verl/trainer/ray_trainer.py:238-248]()

## Batch Generation and Online Filtering

The `_make_batch_data()` method handles rollout generation with optional online filtering:

**Batch Generation Flow:**
```mermaid
flowchart TD
    Start["Start _make_batch_data()"] --> InitVars["Initialize batch = None<br/>all_metrics = defaultdict(list)<br/>num_try_make_batch = 0"]
    InitVars --> LoopStart["Enter while True loop"]
    
    LoopStart --> NextBatch["Get next batch from<br/>train_dataloader iterator"]
    NextBatch --> CreateProto["DataProto.from_single_dict()<br/>Add unique UIDs"]
    CreateProto --> PopKeys["Pop generation keys<br/>input_ids, attention_mask, position_ids"]
    PopKeys --> Generate["actor_rollout_ref_wg<br/>.generate_sequences()"]
    
    Generate --> ReMaXCheck{"adv_estimator<br/>== remax?"}
    ReMaXCheck -->|Yes| GenBaseline["Generate baseline with temp=0<br/>Compute reward_baselines"]
    ReMaXCheck -->|No| RepeatBatch
    GenBaseline --> RepeatBatch["Repeat batch n times<br/>Align with n responses"]
    
    RepeatBatch --> FilterCheck{"online_filtering<br/>enabled?"}
    FilterCheck -->|Yes| ComputeRewards["reward_fn.compute_reward()<br/>Get filter_scores"]
    ComputeRewards --> GroupScores["Group scores by UID<br/>Compute mean per group"]
    GroupScores --> FilterThreshold["Keep groups where<br/>filter_low < mean < filter_high"]
    FilterThreshold --> EmptyCheck{"Any samples<br/>kept?"}
    EmptyCheck -->|No| RaiseError["RuntimeError<br/>No samples after filtering"]
    EmptyCheck -->|Yes| ConcatBatch
    
    FilterCheck -->|No| ConcatBatch["Concat to existing batch"]
    ConcatBatch --> SizeCheck{"current_batch_size<br/>>= rollout_batch_size?"}
    
    SizeCheck -->|No| TryCheck{"num_try_make_batch<br/>< max_try_make_batch?"}
    TryCheck -->|Yes| LoopStart
    TryCheck -->|No| RaiseError
    
    SizeCheck -->|Yes| Truncate["Truncate to rollout_batch_size * n"]
    Truncate --> Return["Return batch"]
```

**Online Filtering:**
When `config.algorithm.online_filtering` is enabled, the pipeline filters rollout samples based on reward thresholds before using them for training. This allows the model to focus on high-quality samples and avoid learning from poor responses.

Sources: [verl/trainer/ray_trainer.py:466-559]()

## Advantage Estimation and KL Control

The pipeline supports multiple advantage estimation algorithms and KL divergence control strategies:

**Advantage Estimation Methods:**

| Estimator | Description | Requirements | Use Case |
|-----------|-------------|--------------|----------|
| `GAE` | Generalized Advantage Estimation | Requires critic model | Actor-critic with value function |
| `GRPO` | Group Relative Policy Optimization | `rollout.n > 1` | Outcome-based rewards with groups |
| `GRPO_PASSK` | Pass@k variant of GRPO | `rollout.n > 1` | Best-of-n sampling optimization |
| `RLOO` | Reward Leave-One-Out | `rollout.n > 1` | Outcome-based with self-baseline |
| `ReMax` | ReMax algorithm | Baseline generation | Outcome-based with greedy baseline |
| `REINFORCE_PLUS_PLUS` | REINFORCE++ | None | Token-level advantages |

**KL Penalty Application:**
```mermaid
flowchart LR
    TokenScores["token_level_scores<br/>From reward function"] --> KLComp["compute_kl()<br/>old_log_probs - ref_log_probs"]
    KLComp --> Multiply["kld * kl_coef"]
    Multiply --> Subtract["token_level_rewards =<br/>scores - kld * kl_coef"]
    Subtract --> KLUpdate["kl_ctrl.update()<br/>Adaptive KL adjustment"]
    
    KLUpdate --> AdvEst["compute_advantage()<br/>Use configured estimator"]
    AdvEst --> Output["advantages, returns"]
```

**KL Controller Types:**
- **Fixed**: `kl_coef` remains constant throughout training
- **Adaptive**: `kl_coef` adjusts based on actual KL divergence vs target KL
  - Increases if `current_kl > target_kl`
  - Decreases if `current_kl < target_kl`

Sources: [verl/trainer/ray_trainer.py:117-156](), [verl/trainer/core_algos.py:37-123]()

## Execution Patterns

### Command Line Usage

The training pipeline supports flexible configuration through command line overrides:

```bash
python3 -m verl.trainer.main \
    config=examples/config.yaml \
    data.train_files=dataset@train \
    data.val_files=dataset@test \
    worker.actor.model.model_path=${MODEL_PATH} \
    trainer.experiment_name=experiment_name \
    trainer.n_gpus_per_node=8
```

This pattern allows base configuration files to be extended with experiment-specific parameters without modifying the base configuration.

Sources: [examples/baselines/qwen2_5_vl_3b_clevr.sh:9-19](), [examples/baselines/qwen2_5_vl_3b_geoqa8k.sh:9-19]()

### Configuration Hierarchy

The training pipeline merges configuration from three sources in order of precedence:

1. **Default Configuration**: `OmegaConf.structured(PPOConfig())`
2. **File Configuration**: YAML file specified by `config=path/to/file.yaml`
3. **CLI Arguments**: Command line overrides with dot notation

This allows for flexible configuration management while maintaining sensible defaults and enabling experiment reproducibility.

Sources: [verl/trainer/main.py:97-108]()

---

