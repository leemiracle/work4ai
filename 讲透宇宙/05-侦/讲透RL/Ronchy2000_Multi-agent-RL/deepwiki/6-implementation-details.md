<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 6 Implementation Details · fetched 2026-12-07 -->

# Implementation Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HAPPO-MAPPO_Continous_Heterogeneous/.gitignore](HAPPO-MAPPO_Continous_Heterogeneous/.gitignore)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py](HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png](HAPPO-MAPPO_Continous_Heterogeneous/data/happo_learning_curve_simple_tag_v3_s23.png)
- [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py](HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py](HAPPO-MAPPO_Continous_Heterogeneous/normalization.py)
- [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py](HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py)
- [MADDPG_Continous/README.md](MADDPG_Continous/README.md)
- [MADDPG_Continous/README_EN.md](MADDPG_Continous/README_EN.md)
- [MATD3_Continous/readme.md](MATD3_Continous/readme.md)
- [MATD3_Continous/readme_en.md](MATD3_Continous/readme_en.md)
- [README.md](README.md)
- [README_en.md](README_en.md)

</details>



This page provides a technical deep-dive into the shared implementation patterns, design choices, and architectural details that are common across the multi-agent reinforcement learning algorithms in this repository. It covers neural network architectures, experience replay mechanisms, training procedures, and model persistence strategies that form the foundation of MADDPG, MATD3, MAPPO, and HAPPO implementations.

For algorithm-specific design decisions and theoretical backgrounds, see:
- MADDPG specifics: page 2.1 (MADDPG)
- MATD3 specifics: page 2.2 (MATD3)
- HAPPO specifics: page 2.3 (HAPPO)
- MAPPO specifics: page 2.4 (MAPPO)

For environment configurations and custom modifications, see page 5 (Environments).

Child sections of this page cover:
- **6.1** — Neural Network Architectures
- **6.2** — Experience Replay and Training Procedures
- **6.3** — Model Persistence and Checkpoints

## Shared Component Architecture

All multi-agent algorithms follow a consistent module structure that separates agent coordination, network definitions, memory, and training orchestration.

**Module map — off-policy (MADDPG / MATD3)**

```mermaid
graph TB
    subgraph "AgentLayer"
        MADDPG["MADDPG_agent.py\nMulti-agent coordinator"]
        MATD3["MATD3_agent.py\nMulti-agent coordinator"]
        DDPG["DDPG_agent.py / TD3_agent.py\nSingle-agent policy"]
    end
    subgraph "NetworkLayer"
        ACTOR["NN_actor.py / NN_actor_td3.py\nPolicy networks"]
        CRITIC["NN_critic.py / NN_critic_td3.py\nValue networks (twin for TD3)"]
    end
    subgraph "MemoryLayer"
        BUFFER["buffer.py  ReplayBuffer\nOff-policy transition buffer"]
    end
    subgraph "TrainingPipeline"
        PARAMS["main_parameters.py\nHyperparameter config"]
        TRAIN["main_train.py\nTraining loop"]
        EVAL["main_evaluate.py\nPolicy evaluation"]
        RUNNER["runner.py / MATD3_runner.py\nEpisode execution"]
        LOGGER["logger.py\nTraining logs"]
    end
    PARAMS --> TRAIN
    TRAIN --> MADDPG
    TRAIN --> MATD3
    MADDPG --> DDPG
    MATD3 --> DDPG
    DDPG --> ACTOR
    DDPG --> CRITIC
    DDPG --> BUFFER
    TRAIN --> RUNNER
    TRAIN --> LOGGER
    EVAL --> MADDPG
    EVAL --> MATD3
```

Sources: [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65]()

**Module map — on-policy (HAPPO / MAPPO)**

```mermaid
graph TB
    subgraph "AlgorithmLayer"
        HAPPO_MPE["HAPPO_MPE  HAPPO.py\nHeterogeneous multi-agent PPO"]
    end
    subgraph "NetworkLayer_PPO"
        ACTOR_PPO["Actor / Actor_discrete  HAPPO.py\nPer-agent stochastic policy"]
        CRITIC_PPO["Critic  HAPPO.py\nShared global-state value network"]
        AGENT_PPO["Agent  HAPPO.py\nBundles actor + critic + optimizers"]
    end
    subgraph "MemoryLayer_PPO"
        RB["ReplayBuffer  replay_buffer.py\nOn-policy episode buffer"]
    end
    subgraph "NormUtils"
        NORM["Normalization  normalization.py\nRunning mean/std reward norm"]
        RSCALE["RewardScaling  normalization.py\nDiscount-based reward scaling"]
    end
    subgraph "TrainingEntry"
        HAPPO_MAIN["Runner_MAPPO_MPE  HAPPO_main.py\nTraining + evaluation runner"]
    end
    HAPPO_MAIN --> HAPPO_MPE
    HAPPO_MPE --> AGENT_PPO
    AGENT_PPO --> ACTOR_PPO
    AGENT_PPO --> CRITIC_PPO
    HAPPO_MAIN --> RB
    HAPPO_MAIN --> NORM
    HAPPO_MAIN --> RSCALE
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:1-30](), [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-50]()

### Component Responsibility Matrix

| Component | Primary Responsibility | Algorithms | Key Symbols |
|-----------|----------------------|------------|-------------|
| `MADDPG_agent` / `MATD3_agent` | Coordinates per-agent policies; implements CTDE training | MADDPG, MATD3 | `train()`, `get_actions()` |
| `DDPG_agent` / `TD3_agent` | Single-agent actor-critic update | MADDPG, MATD3 | `select_action()`, `update()`, `save_model()` |
| `HAPPO_MPE` | Heterogeneous PPO with sequential per-agent updates and protection factor | HAPPO | `train()`, `choose_action()`, `get_value()` |
| `Agent` (HAPPO.py) | Bundles one `Actor` + one `Critic` with their Adam optimizers | HAPPO, MAPPO | `update_actor()`, `update_critic()` |
| `buffer.py` `ReplayBuffer` | Off-policy uniform transition sampling | MADDPG, MATD3 | `add()`, `sample()` |
| `replay_buffer.py` `ReplayBuffer` | On-policy episode-based storage with bootstrap value | HAPPO, MAPPO | `store_transition()`, `store_last_value()`, `get_training_data()` |
| `NN_actor` / `NN_actor_td3` | MLP policy network definition | MADDPG, MATD3 | `forward()` |
| `NN_critic` / `NN_critic_td3` | MLP value network definition (twin for TD3) | MADDPG, MATD3 | `forward()` |
| `Actor` / `Critic` (HAPPO.py) | MLP networks for stochastic policy and global state value | HAPPO, MAPPO | `forward()`, `net_init()` |
| `Normalization` / `RewardScaling` | Running stats for reward normalization | HAPPO, MAPPO | `__call__()`, `reset()` |
| `main_parameters.py` / `HAPPO_main.py` argparse | Centralized hyperparameter configuration | All | Parameter definitions |

Sources: [MADDPG_Continous/README.md:40-66](), [MATD3_Continous/readme.md:32-65](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:135-165](), [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:5-103]()

## Neural Network Implementation Patterns

For detailed architecture specifications, see page 6.1 (Neural Network Architectures). This section covers implementation conventions shared across algorithms.

### Actor-Critic Separation

All algorithms maintain separate networks for policy (actor) and value estimation (critic). Critics receive global information during training (CTDE).

**Data flow into actor and critic networks**

```mermaid
graph LR
    subgraph "Inputs"
        OBS["Local obs_i\nper-agent"]
        GLOBAL["Global state\nconcatenated obs"]
    end
    subgraph "Off-policy networks"
        ACTOR_MADDPG["NN_actor.py\nMMADDPG"]
        ACTOR_TD3["NN_actor_td3.py\nMATD3"]
        CRITIC_MADDPG["NN_critic.py\nMADDPG"]
        CRITIC_TD3["NN_critic_td3.py\nMATD3 twin critics"]
    end
    subgraph "On-policy networks (HAPPO.py)"
        ACTOR_PPO["Actor\ncontinuous"]
        ACTOR_DISC["Actor_discrete\ndiscrete"]
        CRITIC_PPO["Critic\nglobal state"]
    end
    OBS --> ACTOR_MADDPG
    OBS --> ACTOR_TD3
    OBS --> ACTOR_PPO
    OBS --> ACTOR_DISC
    GLOBAL --> CRITIC_MADDPG
    GLOBAL --> CRITIC_TD3
    GLOBAL --> CRITIC_PPO
```

Sources: [MADDPG_Continous/README.md:44-48](), [MATD3_Continous/readme.md:36-42](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:28-133]()

### Network Architecture Conventions

| Aspect | Convention | Location |
|--------|-----------|----------|
| **Hidden activations** | ReLU (hidden layers) | `NN_actor.py`, `Actor.forward()` |
| **Actor output** | `torch.tanh(mean_layer(x))` — squashes to `[-1, 1]` | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:54]() |
| **Stochastic actor** | Outputs `(mean, std)` via learnable `log_std` parameter | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:34-58]() |
| **Hidden layer sizes** | `hidden_1=128, hidden_2=128` (PPO); configurable via `main_parameters.py` (off-policy) | `Actor.__init__`, `Critic.__init__` |
| **Weight initialization** | Orthogonal init via `net_init()` / `orthogonal_init()` when `trick['orthogonal_init']` is set | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:10-26]() |
| **Critic input (off-policy)** | Concatenated `(all_observations, all_actions)` | `NN_critic.py`, `NN_critic_td3.py` |
| **Critic input (on-policy)** | Concatenated observations across all agents (`global_obs_dim = sum(agent_obs_dims)`) | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:92-96]() |
| **Optional layer norm** | Feature norm and LayerNorm enabled via `trick` dict flags | [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:45-53]() |

### MATD3 Twin Critic Architecture

MATD3 uses two independent critic networks per agent to reduce value overestimation.

**Twin-critic data flow in TD3_agent.py**

```mermaid
graph TB
    subgraph "CriticInput"
        INPUT["(global_state, all_actions)"]
    end
    subgraph "OnlineCritics (NN_critic_td3.py)"
        C1["critic_1"]
        C2["critic_2"]
        MINQ["min(Q1, Q2)\npessimistic target"]
    end
    subgraph "TargetCritics"
        TC1["target_critic_1"]
        TC2["target_critic_2"]
    end
    subgraph "TD3_agent.py"
        DELAY["Delayed policy update\nevery N critic steps"]
        SMOOTH["Target policy smoothing\nnoise added to target actions"]
    end
    INPUT --> C1
    INPUT --> C2
    C1 --> MINQ
    C2 --> MINQ
    MINQ --> DELAY
    C1 -.soft update tau.-> TC1
    C2 -.soft update tau.-> TC2
    TC1 --> SMOOTH
    TC2 --> SMOOTH
    SMOOTH --> MINQ
```

The `min(Q1, Q2)` operation during target value computation prevents the overestimation bias present in standard MADDPG.

Sources: [README.md:126-133](), [MATD3_Continous/readme.md:81-86]()

## Experience Replay Implementation

For detailed training procedures, see page 6.2 (Experience Replay and Training Procedures). This section covers both buffer types used in the repository.

### Off-policy `ReplayBuffer` (MADDPG / MATD3)

`MADDPG_Continous/agents/maddpg/buffer.py` and `MATD3_Continous/agents/buffer.py` implement uniform transition-level sampling:

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `buffer_size` | 1,000,000 | Maximum capacity |
| `batch_size` | 128–256 | Experiences sampled per update |
| Minimum fill | `batch_size` | Training withheld until buffer has enough samples |

Experiences are keyed by agent identifier, allowing heterogeneous observation/action dimensions:

```
buffer entry: {obs_i, action_i, reward_i, next_obs_i, done_i}  for each agent i
```

Sources: [MADDPG_Continous/README.md:46](), [MATD3_Continous/readme.md:37]()

### On-policy `ReplayBuffer` (HAPPO / MAPPO)

`HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py` implements episode-level storage with preallocated numpy arrays:

**ReplayBuffer fields and shapes**

| Buffer key | Shape | Description |
|------------|-------|-------------|
| `obs_n` | `(batch_size, episode_limit, N, obs_dim)` | Per-agent padded observations |
| `s` | `(batch_size, episode_limit, state_dim)` | Concatenated global state |
| `v_n` | `(batch_size, episode_limit+1, N)` | Value estimates incl. bootstrap |
| `a_n` | `(batch_size, episode_limit, N, act_dim)` | Continuous action vectors |
| `a_logprob_n` | `(batch_size, episode_limit, N)` | Log-probs from sampling |
| `r_n` | `(batch_size, episode_limit, N)` | Per-agent rewards |
| `done_n` | `(batch_size, episode_limit, N)` | Episode termination flags |

Key methods: `store_transition()`, `store_last_value()` (bootstrap), `get_training_data()` (converts to torch tensors), `reset_buffer()`.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:5-103]()

**Comparison: off-policy vs. on-policy buffers**

```mermaid
graph LR
    subgraph "Off-policy (MADDPG/MATD3)"
        OPB["buffer.py  ReplayBuffer\nTransition-level storage\nRandom uniform sampling\nPersists across episodes"]
    end
    subgraph "On-policy (HAPPO/MAPPO)"
        ONPB["replay_buffer.py  ReplayBuffer\nEpisode-level preallocated arrays\nFull-batch usage\nReset each batch cycle"]
    end
    OPB -.different semantics.-> ONPB
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/replay_buffer.py:32-56](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:109]()

## Training Loop Architecture

The training pipelines differ between off-policy and on-policy algorithms.

**Off-policy training loop (MADDPG / MATD3)**

```mermaid
sequenceDiagram
    participant "main_train.py"
    participant "MADDPG_agent / MATD3_agent"
    participant "Environment"
    participant "DDPG_agent / TD3_agent"
    participant "buffer.py ReplayBuffer"
    participant "logger.py Logger"
    "main_train.py"->>"main_train.py": Load main_parameters.py
    "main_train.py"->>"Environment": reset()
    loop "Each Episode"
        loop "Each Timestep"
            "main_train.py"->>"MADDPG_agent / MATD3_agent": get_actions(obs)
            "MADDPG_agent / MATD3_agent"->>"DDPG_agent / TD3_agent": select_action(obs_i)
            "main_train.py"->>"Environment": step(actions)
            "Environment"-->>"main_train.py": next_obs, rewards, dones
            "main_train.py"->>"buffer.py ReplayBuffer": add(transition)
            alt "buffer.size >= batch_size"
                "main_train.py"->>"MADDPG_agent / MATD3_agent": train()
                "MADDPG_agent / MATD3_agent"->>"buffer.py ReplayBuffer": sample(batch_size)
                loop "For each agent"
                    "MADDPG_agent / MATD3_agent"->>"DDPG_agent / TD3_agent": update(batch)
                end
            end
        end
        "main_train.py"->>"logger.py Logger": log_episode_metrics()
    end
    "main_train.py"->>"MADDPG_agent / MATD3_agent": save_models()
```

Sources: [MADDPG_Continous/README.md:169-180](), [MATD3_Continous/readme.md:170-192]()

**On-policy training loop (HAPPO via `Runner_MAPPO_MPE`)**

```mermaid
sequenceDiagram
    participant "Runner_MAPPO_MPE  HAPPO_main.py"
    participant "HAPPO_MPE  HAPPO.py"
    participant "replay_buffer.py ReplayBuffer"
    participant "Environment"
    "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": parse args (argparse)
    loop "Until max_train_steps"
        "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": run_episode_mpe(evaluate=False)
        loop "Each timestep"
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": choose_action(obs_dict)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": get_value(global_state)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"Environment": step(actions)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": store_transition()
        end
        "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": store_last_value()
        alt "episode_num == batch_size"
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"HAPPO_MPE  HAPPO.py": train(replay_buffer, total_steps)
            "Runner_MAPPO_MPE  HAPPO_main.py"->>"replay_buffer.py ReplayBuffer": reset_buffer()
        end
    end
    "Runner_MAPPO_MPE  HAPPO_main.py"->>"Runner_MAPPO_MPE  HAPPO_main.py": save_rewards_to_csv()
```

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:163-286](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:316-436]()

### Parameter Configuration System

| Algorithm | Configuration file | Key parameters |
|-----------|-------------------|----------------|
| MADDPG | `MADDPG_Continous/main_parameters.py` | `env_name`, `episode_num`, `batch_size`, `actor_lr`, `critic_lr` |
| MATD3 | `MATD3_Continous/main/main_parameters.py` | `env_name`, `episode_num`, `batch_size`, `actor_lr=0.0002`, `critic_lr=0.002` |
| HAPPO | `HAPPO_main.py` argparse | `max_train_steps`, `lr`, `gamma`, `lamda`, `epsilon`, `K_epochs`, `use_adv_norm`, `use_reward_norm` |

Sources: [MADDPG_Continous/README.md:149-157](), [MATD3_Continous/readme.md:160-168](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:289-321]()

## Model Persistence and Checkpointing

For detailed checkpoint formats, see page 6.3 (Model Persistence and Checkpoints). This section covers the saving/loading mechanism.

### Checkpoint File Organization

Models are saved with timestamps and agent-specific identifiers:

```mermaid
graph TB
    subgraph "Model Directory Structure"
        ROOT["models/"]
        MADDPG_DIR["maddpg_models/"]
        MATD3_DIR["matd3_models/"]
        
        ROOT --> MADDPG_DIR
        ROOT --> MATD3_DIR
        
        subgraph "MADDPG Checkpoints"
            MADDPG_A0_ACTOR["timestamp_agent_0_actor.pth"]
            MADDPG_A0_CRITIC["timestamp_agent_0_critic.pth"]
            MADDPG_A1_ACTOR["timestamp_agent_1_actor.pth"]
            MADDPG_A1_CRITIC["timestamp_agent_1_critic.pth"]
        end
        
        subgraph "MATD3 Checkpoints"
            MATD3_A0_ACTOR["timestamp_agent_0_actor.pth"]
            MATD3_A0_C1["timestamp_agent_0_critic_1.pth"]
            MATD3_A0_C2["timestamp_agent_0_critic_2.pth"]
            MATD3_A1_ACTOR["timestamp_agent_1_actor.pth"]
            MATD3_A1_C1["timestamp_agent_1_critic_1.pth"]
            MATD3_A1_C2["timestamp_agent_1_critic_2.pth"]
        end
        
        MADDPG_DIR --> MADDPG_A0_ACTOR
        MADDPG_DIR --> MADDPG_A0_CRITIC
        MADDPG_DIR --> MADDPG_A1_ACTOR
        MADDPG_DIR --> MADDPG_A1_CRITIC
        
        MATD3_DIR --> MATD3_A0_ACTOR
        MATD3_DIR --> MATD3_A0_C1
        MATD3_DIR --> MATD3_A0_C2
        MATD3_DIR --> MATD3_A1_ACTOR
        MATD3_DIR --> MATD3_A1_C1
        MATD3_DIR --> MATD3_A1_C2
    end
```

**Key Difference**: MATD3 saves two critic networks per agent (`critic_1.pth`, `critic_2.pth`) while MADDPG saves only one (`critic.pth`).

**Sources**: [MADDPG_Continous/README.md:204-211](), [MATD3_Continous/readme.md:212-220]()

### PyTorch State Dictionary Format

Model checkpoints use PyTorch's standard `state_dict` format, containing network weights and biases:

```python
# Typical checkpoint structure
checkpoint = {
    'network_state_dict': network.state_dict(),
    'optimizer_state_dict': optimizer.state_dict(),  # Optional
    'episode': episode_number,  # Optional metadata
    'total_steps': total_steps   # Optional metadata
}
```

This format enables:
- Cross-platform compatibility
- Partial loading (e.g., actor-only inference)
- Transfer learning between similar environments
- Resuming training from checkpoints

**Sources**: [MADDPG_Continous/README.md:204-211](), [MATD3_Continous/readme.md:212-220]()

## Normalization and Preprocessing

### Reward Normalization Utilities (HAPPO / MAPPO)

`normalization.py` provides two classes used in `Runner_MAPPO_MPE`:

| Class | Mechanism | Usage |
|-------|-----------|-------|
| `RunningMeanStd` | Welford online algorithm for running mean and std | Base class, not used directly |
| `Normalization` | Normalizes `x` to zero mean / unit std using running stats | `use_reward_norm=True` → `self.reward_norm = Normalization(shape=N)` |
| `RewardScaling` | Scales `x` by discounted return std (`R = gamma*R + x`) | `use_reward_scaling=True` → `self.reward_scaling = RewardScaling(shape=N, gamma=gamma)` |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/normalization.py:1-50](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:114-119]()

### Training Tricks (HAPPO / MAPPO)

The `trick` dict in `HAPPO_MPE.__init__` controls several optional improvements:

| Trick key | Effect | Default |
|-----------|--------|---------|
| `adv_norm` | Normalize advantages batch-wide | `True` |
| `orthogonal_init` | Orthogonal init of all linear layers via `net_init()` | `True` |
| `adam_eps` | Set Adam `eps=1e-5` for numerical stability | `True` |
| `lr_decay` | Linear learning rate decay to zero over `max_train_steps` | `True` |
| `ValueClip` | Clip critic updates around old values | Configurable |
| `feature_norm` | LayerNorm applied to network inputs | `False` |
| `LayerNorm` | LayerNorm after each hidden layer | `False` |
| `huber_loss` | Huber loss for critic (defined in `huber_loss()`) | `False` |

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:212-224](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:305-316]()

### Exploration Noise (MADDPG / MATD3)

MADDPG and MATD3 add Gaussian or Ornstein-Uhlenbeck noise to deterministic actor outputs:

**Noise injection in action selection**

```mermaid
graph LR
    ACTOR["NN_actor / NN_actor_td3\nDeterministic output"]
    NOISE["Exploration noise\nGaussian or OU"]
    CLIP["Action clip\nto action_bound"]
    ENV["Environment\nstep(actions)"]
    ACTOR --> NOISE
    NOISE --> CLIP
    CLIP --> ENV
```

MATD3 additionally adds noise to **target** actor outputs during critic updates (target policy smoothing), clamped to a noise bound.

Sources: [README.md:132](), [MATD3_Continous/readme.md:201-207]()

### Heterogeneous Observation Padding (HAPPO)

Because agents in `simple_tag_v3` have different observation dimensions, `Runner_MAPPO_MPE` maintains two representations:

- **`_pad_obs_to_max_dim(obs_dict)`** — pads each agent's obs to `max_obs_dim` for uniform storage in `replay_buffer.obs_n`
- **`_get_global_state(obs_dict)`** — concatenates all agents' original-dimension observations for `Critic` input

This lets each `Actor` receive its own true observation shape while the shared `Critic` sees a fixed-size global state.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:121-149](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO.py:87-97]()

## Logging and Metrics Collection

**Metrics pipeline by algorithm**

```mermaid
graph TB
    subgraph "MADDPG_Continous"
        TRAIN_MA["main_train.py"]
        LOGGER_MA["utils/logger.py  Logger\ntraining_log.json + .pkl"]
        PLOT_MA["plot/plot_rewards.py\nplot/data/*.pkl"]
    end
    subgraph "MATD3_Continous"
        TRAIN_TD3["main/main_train.py"]
        CSV_TD3["plot/matd3_data/rewards_timestamp.csv"]
        PLOT_TD3["plot/plot_rewards.py"]
    end
    subgraph "HAPPO_HAPPO_main"
        RUNNER["Runner_MAPPO_MPE\nHAPPO_main.py"]
        CSV_HAPPO["data/happo_rewards_envname_nN_sS_timestamp.csv"]
        PLOT_HAPPO["data/plot_reward.py"]
    end
    TRAIN_MA --> LOGGER_MA
    LOGGER_MA --> PLOT_MA
    TRAIN_TD3 --> CSV_TD3
    CSV_TD3 --> PLOT_TD3
    RUNNER --> CSV_HAPPO
    CSV_HAPPO --> PLOT_HAPPO
```

Sources: [MADDPG_Continous/README.md:224-233](), [MATD3_Continous/readme.md:55-65](), [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:272-286](), [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:1-50]()

### Logged Metrics by Algorithm

| Algorithm | Metric | Storage format | Key file |
|-----------|--------|---------------|----------|
| MADDPG | Episode rewards, losses, training metadata | `.json` + `.pkl` | `utils/logger.py` |
| MATD3 | Per-episode reward totals | `.csv` (`Steps`, `Reward`) | `plot/matd3_data/` |
| HAPPO | Periodic evaluation rewards (avg over `evaluate_times` episodes) | `.csv` (`Steps`, `Reward`) | `data/happo_rewards_*.csv` |

HAPPO evaluation is triggered every `evaluate_freq` total steps via `evaluate_policy()`, which calls `run_episode_mpe(evaluate=True)` without storing transitions.

Sources: [HAPPO-MAPPO_Continous_Heterogeneous/HAPPO_main.py:181-192](), [HAPPO-MAPPO_Continous_Heterogeneous/data/plot_reward.py:11-120]()

## Common Implementation Patterns

### CTDE (Centralized Training, Decentralized Execution)

All multi-agent algorithms implement the CTDE paradigm:

**Training Phase**:
- Critics observe global state (all agent observations concatenated)
- Critics observe all agent actions
- Enables learning of cooperative value functions

**Execution Phase**:
- Actors observe only local state
- Actors produce actions independently
- No communication required during deployment

This pattern is enforced through the network input structures and is consistent across MADDPG, MATD3, MAPPO, and HAPPO.

**Sources**: [README.md:86-89](), [README_en.md:88-91]()

### Target Network Updates

All actor-critic algorithms use target networks with soft updates:

```python
# Pseudo-code for soft update (tau typically 0.001-0.01)
target_params = tau * online_params + (1 - tau) * target_params
```

This stabilizes training by providing slowly-changing targets for value estimation. MATD3 additionally implements delayed policy updates where actors are updated less frequently than critics.

**Sources**: [README.md:127-133](), [MATD3_Continous/readme.md:200-207]()

---

