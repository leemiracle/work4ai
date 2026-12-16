<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · extra page GRPO Training · fetched 2026-11-22 -->

# GRPO Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [char_count/README.md](char_count/README.md)
- [char_count/create_dataset.py](char_count/create_dataset.py)
- [char_count/reward_function.py](char_count/reward_function.py)
- [char_count/train_grpo.sh](char_count/train_grpo.sh)
- [char_count/train_sft.sh](char_count/train_sft.sh)

</details>



This page details the GRPO (Group Relative Policy Optimization) training phase of the `char_count` tutorial. GRPO is a simplified variant of PPO that eliminates the critic model by computing advantages through group-based comparison of multiple responses per prompt. This page covers the [char_count/train_grpo.sh]() script configuration, GRPO-specific parameters, rollout setup, and training execution.

For information about the SFT training that precedes this step, see [7.1.3](). For details about the custom reward function used during training, see [7.1.5](). For a comprehensive comparison of GRPO with other advantage estimation methods, see [5.4]().

**Sources:** [char_count/train_grpo.sh:1-45](), [char_count/README.md:60-64]()

---

## GRPO Advantage Estimation

GRPO (Group Relative Policy Optimization) differs from standard PPO by eliminating the value function (critic model) and instead computing advantages through group-based normalization. For each prompt, the algorithm generates multiple responses (controlled by the `n` parameter), computes their rewards, and normalizes advantages within the group.

### Algorithm Overview

```mermaid
graph TB
    Prompt["Single Prompt"]
    Generate["Generate n Responses<br/>(actor_rollout_ref.rollout.n=8)"]
    Rewards["Compute Rewards<br/>Using custom_reward_function"]
    GroupNorm["Group-Based<br/>Advantage Normalization<br/>(advantages = rewards - mean)"]
    PolicyUpdate["Update Actor Policy<br/>Using PPO Loss"]
    
    Prompt --> Generate
    Generate --> Rewards
    Rewards --> GroupNorm
    GroupNorm --> PolicyUpdate
    
    Note1["No Critic Model"]
    Note2["No Value Function"]
    Note3["Advantages computed<br/>within response group"]
    
    Note1 -.-> GroupNorm
    Note2 -.-> GroupNorm
    Note3 -.-> GroupNorm
```

**Diagram: GRPO Advantage Computation Flow**

The key distinction is setting `algorithm.adv_estimator=grpo` in [char_count/train_grpo.sh:5](), which triggers group-based advantage estimation instead of GAE (Generalized Advantage Estimation) used in standard PPO.

**Mathematical Formulation:**

For a prompt $p$ with $n$ responses $\{r_1, r_2, ..., r_n\}$ and corresponding rewards $\{R_1, R_2, ..., R_n\}$:

$$A_i = R_i - \frac{1}{n}\sum_{j=1}^{n}R_j$$

Where $A_i$ is the advantage for response $r_i$. This approach assumes the mean reward within the group approximates the value function, eliminating the need for a separate critic model.

**Sources:** [char_count/train_grpo.sh:5](), [char_count/README.md:60-64]()

---

## Training Script Configuration

The [char_count/train_grpo.sh]() script invokes the main PPO training entrypoint with GRPO-specific configuration. The script is organized into distinct configuration sections.

```mermaid
graph LR
    subgraph "train_grpo.sh Execution"
        Entrypoint["python3 -m verl.trainer.main_ppo"]
        AlgConfig["Algorithm Config<br/>algorithm.adv_estimator=grpo"]
        DataConfig["Data Config<br/>data.train_files, data.train_batch_size"]
        ModelConfig["Actor/Rollout/Ref Config<br/>actor_rollout_ref.model.path"]
        TrainerConfig["Trainer Config<br/>trainer.total_epochs, trainer.logger"]
        CustomReward["Custom Reward Function<br/>custom_reward_function.path"]
    end
    
    Entrypoint --> AlgConfig
    Entrypoint --> DataConfig
    Entrypoint --> ModelConfig
    Entrypoint --> TrainerConfig
    Entrypoint --> CustomReward
```

**Diagram: Configuration Sections in train_grpo.sh**

**Sources:** [char_count/train_grpo.sh:1-45]()

### Entrypoint and Algorithm Configuration

The script uses the standard PPO training entrypoint with GRPO advantage estimation:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Entrypoint | `verl.trainer.main_ppo` | Main PPO training loop |
| `algorithm.adv_estimator` | `grpo` | Enables group-based advantage estimation |
| `algorithm.use_kl_in_reward` | `False` | KL divergence not added to reward signal |

**Sources:** [char_count/train_grpo.sh:4-5](), [char_count/train_grpo.sh:32]()

### Data Configuration

The data configuration specifies training and validation datasets from the RL-formatted parquet files created by [char_count/create_dataset.py]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `data.train_files` | `~/data/char_count/rl/train.parquet` | Training prompts and ground truth |
| `data.val_files` | `~/data/char_count/rl/test.parquet` | Validation prompts and ground truth |
| `data.train_batch_size` | `128` | Number of prompts per training batch |
| `data.max_prompt_length` | `128` | Maximum prompt tokens |
| `data.max_response_length` | `128` | Maximum response tokens |
| `data.filter_overlong_prompts` | `False` | Do not filter long prompts |
| `data.truncation` | `error` | Raise error on truncation |

The RL dataset format includes:
- `prompt`: User message in list format [char_count/create_dataset.py:164]().
- `data_source`: Data provenance identifier [char_count/create_dataset.py:165]().
- `ability`: Task category [char_count/create_dataset.py:166]().
- `reward_model`: Contains `style` and `ground_truth` fields [char_count/create_dataset.py:167-169]().
- `extra_info`: Additional metadata [char_count/create_dataset.py:170]().

**Sources:** [char_count/train_grpo.sh:6-12](), [char_count/create_dataset.py:148-198]()

---

## Actor, Rollout, and Reference Model Configuration

The `actor_rollout_ref` configuration section defines the three core components: the actor (policy) model, rollout (generation) infrastructure, and reference model for KL divergence computation.

```mermaid
graph TB
    subgraph "actor_rollout_ref Configuration"
        Model["actor_rollout_ref.model.path<br/>SFT checkpoint"]
        
        subgraph "Actor (Training)"
            ActorOptim["actor.optim.lr=1e-6<br/>Low learning rate"]
            ActorBatch["actor.ppo_mini_batch_size=16<br/>actor.use_dynamic_bsz=True<br/>actor.ppo_max_token_len_per_gpu=5000"]
            ActorKL["actor.use_kl_loss=False<br/>actor.kl_loss_coef=0.0<br/>actor.entropy_coeff=0"]
            ActorMem["actor.fsdp_config.param_offload=True<br/>actor.fsdp_config.optimizer_offload=True"]
            ActorGrad["model.enable_gradient_checkpointing=True"]
        end
        
        subgraph "Rollout (Generation)"
            RolloutEngine["rollout.name=vllm"]
            RolloutTP["rollout.tensor_model_parallel_size=1"]
            RolloutN["rollout.n=8<br/>Generate 8 responses per prompt"]
            RolloutMem["rollout.gpu_memory_utilization=0.7"]
            RolloutEager["rollout.enforce_eager=True<br/>Disable CUDA graphs"]
        end
        
        subgraph "Reference (KL Baseline)"
            RefOffload["ref.fsdp_config.param_offload=True<br/>Offload to CPU"]
        end
        
        Model --> ActorOptim
        Model --> RolloutEngine
    end
```

**Diagram: Actor, Rollout, and Reference Model Configuration Hierarchy**

**Sources:** [char_count/train_grpo.sh:13-31]()

### Actor Configuration Details

The actor model is the trainable policy being optimized. Key configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `actor.optim.lr` | `1e-6` | Learning rate (10x lower than SFT) |
| `actor.ppo_mini_batch_size` | `16` | PPO mini-batch size for gradient updates |
| `actor.use_dynamic_bsz` | `True` | Enable dynamic batching based on token budget |
| `actor.ppo_max_token_len_per_gpu` | `5000` | Maximum tokens per GPU for dynamic batching |
| `actor.use_kl_loss` | `False` | Disable KL loss in policy objective |
| `actor.kl_loss_coef` | `0.0` | KL loss coefficient (disabled) |
| `actor.kl_loss_type` | `low_var_kl` | KL loss variant (not used when disabled) |
| `actor.entropy_coeff` | `0` | Entropy regularization coefficient |
| `actor.fsdp_config.param_offload` | `True` | Offload parameters to CPU |
| `actor.fsdp_config.optimizer_offload` | `True` | Offload optimizer states to CPU |

The `use_dynamic_bsz=True` setting enables token-budget-based batching where the effective batch size varies to maintain approximately `ppo_max_token_len_per_gpu` tokens per GPU, maximizing memory utilization [char_count/train_grpo.sh:17-18]().

**Sources:** [char_count/train_grpo.sh:14-25]()

### Rollout Configuration Details

The rollout component handles response generation using vLLM:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `rollout.name` | `vllm` | Use vLLM for efficient generation |
| `rollout.tensor_model_parallel_size` | `1` | No tensor parallelism (single GPU) |
| `rollout.n` | `8` | Generate 8 responses per prompt for GRPO |
| `rollout.gpu_memory_utilization` | `0.7` | Reserve 70% GPU memory for vLLM |
| `rollout.enforce_eager` | `True` | Disable CUDA graph optimization |

The `rollout.n=8` parameter is critical for GRPO—it determines the group size for advantage normalization [char_count/train_grpo.sh:29](). Larger `n` provides more stable advantage estimates but increases computational cost.

**Sources:** [char_count/train_grpo.sh:26-30]()

### Reference Model Configuration

The reference model provides the baseline log probabilities for KL divergence computation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ref.fsdp_config.param_offload` | `True` | Offload reference model to CPU to save GPU memory |

The reference model is a frozen copy of the initial actor model (SFT checkpoint). It remains unchanged throughout training and is only used for computing log probabilities during advantage estimation [char_count/train_grpo.sh:31]().

**Sources:** [char_count/train_grpo.sh:31]()

### Model Initialization

All three components (actor, rollout, reference) are initialized from the same SFT checkpoint:

```bash
actor_rollout_ref.model.path=$HOME/experiments/char_count/models/sft/megatron/global_step_140/huggingface
```

This path should point to the merged HuggingFace checkpoint created after SFT training (see [7.1.3]() for checkpoint merging instructions).

**Sources:** [char_count/train_grpo.sh:13](), [char_count/README.md:50-58]()

---

## Trainer Configuration

The trainer configuration controls the overall training loop execution:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `trainer.critic_warmup` | `0` | No critic warmup (GRPO has no critic) |
| `trainer.logger` | `["console","tensorboard"]` | Enable console and TensorBoard logging |
| `trainer.project_name` | `verl_example` | Logging project name |
| `trainer.experiment_name` | `smol135m_grpo-1128a1` | Experiment identifier |
| `trainer.val_before_train` | `True` | Run validation before first training epoch |
| `trainer.n_gpus_per_node` | `1` | Single GPU training |
| `trainer.nnodes` | `1` | Single node training |
| `trainer.save_freq` | `-1` | Disable checkpoint saving during training |
| `trainer.test_freq` | `5` | Validate every 5 training steps |
| `trainer.total_epochs` | `5` | Train for 5 epochs |
| `trainer.use_legacy_worker_impl` | `disable` | Use new worker implementation |

The `trainer.critic_warmup=0` setting is important—GRPO does not use a critic model, so critic warmup is disabled [char_count/train_grpo.sh:33](). Standard PPO typically uses critic warmup to stabilize value function learning before policy updates.

**Sources:** [char_count/train_grpo.sh:33-43]()

---

## Custom Reward Function Integration

The GRPO training script integrates the custom char_count reward function defined in [char_count/reward_function.py]():

| Parameter | Value | Description |
|-----------|-------|-------------|
| `custom_reward_function.path` | `./reward_function.py` | Path to reward function module |
| `custom_reward_function.name` | `char_count_reward_function` | Function name to import |

```mermaid
graph LR
    PromptBatch["Batch of Prompts"]
    Generate["vLLM Rollout<br/>rollout.n=8 per prompt"]
    Responses["8 Responses per Prompt"]
    RewardFunc["char_count_reward_function<br/>Extract boxed answer<br/>Compare to ground truth"]
    Rewards["Binary Rewards<br/>0 or 1 per response"]
    GRPO["GRPO Advantage<br/>Group normalization"]
    
    PromptBatch --> Generate
    Generate --> Responses
    Responses --> RewardFunc
    RewardFunc --> Rewards
    Rewards --> GRPO
```

**Diagram: Reward Function Integration in GRPO Training Loop**

The reward function is called for each generated response with the signature defined in [char_count/reward_function.py:22]():

```python
def char_count_reward_function(data_source, solution_str, ground_truth, extra_info=None):
    # Extract boxed answer from solution_str using math_reward.last_boxed_only_string
    # Compare to ground_truth using math_reward.remove_boxed
    # Return 0 or 1
```

The `ground_truth` parameter comes from the `reward_model.ground_truth` field in the RL dataset created by [char_count/create_dataset.py:168-169](). For detailed reward function implementation, see [7.1.5]().

**Sources:** [char_count/train_grpo.sh:44-45](), [char_count/reward_function.py:22-34]()

---

## Running GRPO Training

### Prerequisites

Before running GRPO training, ensure:

1. **SFT checkpoint exists**: Run [char_count/train_sft.sh]() and merge the checkpoint as described in [char_count/README.md:50-58]().
2. **RL dataset exists**: Run [char_count/create_dataset.py]() to generate training and validation datasets [char_count/README.md:37-41]().
3. **Environment setup**: Install `verl` framework as specified in [char_count/README.md:30-34]().

**Sources:** [char_count/README.md:29-64]()

### Execution

Execute the training script:

```bash
bash train_grpo.sh
```

The script runs standalone (no Ray cluster required for single-node training) and uses the following execution flow:

```mermaid
sequenceDiagram
    participant Script as train_grpo.sh
    participant MainPPO as verl.trainer.main_ppo
    participant Actor as Actor Model
    participant vLLM as vLLM Rollout
    participant Reward as char_count_reward_function
    participant Ref as Reference Model
    
    Script->>MainPPO: Launch with algorithm.adv_estimator=grpo
    MainPPO->>Actor: Load actor_rollout_ref.model.path
    MainPPO->>vLLM: Initialize with actor_rollout_ref.model.path
    MainPPO->>Ref: Load actor_rollout_ref.model.path (frozen)
    
    loop Training Epochs (5 total)
        MainPPO->>MainPPO: Load prompt batch (128 prompts)
        MainPPO->>vLLM: Generate n=8 responses per prompt
        vLLM-->>MainPPO: 1024 responses (128 * 8)
        
        MainPPO->>Reward: Compute rewards for all responses
        Reward-->>MainPPO: Binary rewards (0 or 1)
        
        MainPPO->>MainPPO: GRPO advantage estimation<br/>(group normalize within n=8)
        
        MainPPO->>Actor: Compute log probs for responses
        Actor-->>MainPPO: Actor log probs
        
        MainPPO->>Ref: Compute log probs for responses
        Ref-->>MainPPO: Reference log probs (KL baseline)
        
        MainPPO->>Actor: PPO policy update<br/>(mini_batch_size=16)
        
        alt Every 5 steps
            MainPPO->>MainPPO: Run validation on test set
        end
    end
    
    MainPPO-->>Script: Training complete
```

**Diagram: GRPO Training Execution Sequence**

**Sources:** [char_count/train_grpo.sh:1-45]()

### Expected Performance

According to [char_count/README.md:60-64](), the expected training performance is:

| Metric | Value | Context |
|--------|-------|---------|
| Training Duration | 2-5 epochs | 2 epochs in README, 5 in script |
| Final Validation Score | ~0.6 | Accuracy on test set after 2 epochs |
| SFT Baseline | ~0.435 | Pre-GRPO validation score |
| Improvement | +0.165 | Absolute accuracy gain |

The validation score represents the percentage of test prompts where the model generates a correct answer (matching the ground truth character count).

**Sources:** [char_count/README.md:48-64](), [char_count/train_grpo.sh:42]()

---

## Memory Optimization Strategies

The char_count GRPO configuration employs several memory optimization techniques to enable training on consumer GPUs:

```mermaid
graph TB
    subgraph "Memory Optimizations"
        GradCkpt["Gradient Checkpointing<br/>enable_gradient_checkpointing=True"]
        ParamOffload["Parameter Offloading<br/>actor.fsdp_config.param_offload=True"]
        OptimOffload["Optimizer Offloading<br/>actor.fsdp_config.optimizer_offload=True"]
        RefOffload["Reference Offloading<br/>ref.fsdp_config.param_offload=True"]
        RemovePad["Remove Padding<br/>model.use_remove_padding=True"]
        DynamicBatch["Dynamic Batching<br/>actor.use_dynamic_bsz=True"]
        vLLMUtil["vLLM GPU Utilization<br/>rollout.gpu_memory_utilization=0.7"]
    end
    
    GPU["GPU Memory"]
    CPU["CPU Memory"]
    
    GradCkpt -.reduces.-> GPU
    ParamOffload -.moves to.-> CPU
    OptimOffload -.moves to.-> CPU
    RefOffload -.moves to.-> CPU
    RemovePad -.reduces.-> GPU
    DynamicBatch -.optimizes.-> GPU
    vLLMUtil -.reserves.-> GPU
```

**Diagram: Memory Optimization Strategies**

### Optimization Breakdown

| Optimization | Configuration | Impact |
|--------------|---------------|--------|
| Gradient Checkpointing | `model.enable_gradient_checkpointing=True` | Trades compute for memory by recomputing activations [char_count/train_grpo.sh:23]() |
| Actor Parameter Offload | `actor.fsdp_config.param_offload=True` | Moves inactive parameters to CPU [char_count/train_grpo.sh:24]() |
| Actor Optimizer Offload | `actor.fsdp_config.optimizer_offload=True` | Moves optimizer states to CPU [char_count/train_grpo.sh:25]() |
| Reference Offload | `ref.fsdp_config.param_offload=True` | Moves reference model to CPU [char_count/train_grpo.sh:31]() |
| Remove Padding | `model.use_remove_padding=True` | Removes padding tokens from attention computation [char_count/train_grpo.sh:15]() |
| Dynamic Batching | `actor.use_dynamic_bsz=True` | Adjusts batch size based on token count [char_count/train_grpo.sh:17]() |
| vLLM Memory Reservation | `rollout.gpu_memory_utilization=0.7` | Reserves portion of GPU for vLLM cache [char_count/train_grpo.sh:28]() |

These optimizations enable training the SmolLM2-135M model on a single 8GB GPU as stated in [char_count/README.md:8]().

**Sources:** [char_count/train_grpo.sh:15-31](), [char_count/README.md:8]()

---

## Comparison with Standard PPO

GRPO differs from standard PPO in several key aspects:

| Aspect | Standard PPO | GRPO (char_count) |
|--------|-------------|-------------------|
| **Advantage Estimator** | GAE with value function | Group-based normalization |
| **Critic Model** | Required | Not used |
| **Responses per Prompt** | Typically 1 | Multiple (`rollout.n=8`) |
| **Value Function** | Learned via MSE loss | Approximated by group mean |
| **Critic Warmup** | Often used | Disabled (`trainer.critic_warmup=0`) |
| **Memory Overhead** | Higher (actor + critic) | Lower (actor only) |
| **Advantage Variance** | Lower (GAE smoothing) | Higher (empirical mean) |

The GRPO approach trades some statistical efficiency (higher variance in advantage estimates) for reduced computational cost (no critic training) and simpler implementation. This makes it well-suited for tutorial purposes and scenarios where computational resources are limited.

For a detailed comparison of GRPO with other advantage estimators (GAE, RLOO), see [5.4](). For standard PPO implementation details, see [5.1]().

**Sources:** [char_count/train_grpo.sh:5](), [char_count/train_grpo.sh:33]()

---

