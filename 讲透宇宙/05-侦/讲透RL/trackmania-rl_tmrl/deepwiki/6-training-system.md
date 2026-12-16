<!-- source: DeepWiki mcp.deepwiki.com · repo trackmania-rl/tmrl · page 6 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tmrl/custom/custom_algorithms.py](tmrl/custom/custom_algorithms.py)
- [tmrl/custom/custom_checkpoints.py](tmrl/custom/custom_checkpoints.py)
- [tmrl/custom/custom_memories.py](tmrl/custom/custom_memories.py)
- [tmrl/custom/custom_models.py](tmrl/custom/custom_models.py)
- [tmrl/training_offline.py](tmrl/training_offline.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of TMRL's training system, which orchestrates off-policy reinforcement learning using the Soft Actor-Critic (SAC) and REDQ-SAC algorithms. The training system manages the entire training pipeline from sample collection through replay buffers to policy optimization via gradient descent.

For information about the distributed infrastructure that delivers samples to the training system, see [Distributed Training Architecture](#5). For details on environment integration and reward functions, see [TrackMania Environment Integration](#7). For configuration details, see [Configuration System](#4).

## System Overview

The TMRL training system consists of five core components that work together to train reinforcement learning policies:

| Component | Primary Class | Purpose |
|-----------|---------------|---------|
| **Training Orchestrator** | `TrainingOffline`, `TorchTrainingOffline` | Manages the training loop with epochs/rounds/steps hierarchy, coordinates all training components |
| **Training Agent** | `SpinupSacAgent`, `REDQSACAgent` | Implements the RL algorithm (SAC or REDQ-SAC), performs gradient updates on batches |
| **Actor-Critic Models** | `MLPActorCritic`, `VanillaCNNActorCritic`, `REDQMLPActorCritic` | Neural network architectures for policy and value functions |
| **Replay Memory** | `TorchMemory`, `MemoryTMLidar`, `MemoryTMFull` | Stores experience tuples and samples batches for training |
| **Checkpoint Manager** | `dump_run_instance`, `load_run_instance`, `update_run_instance` | Saves/loads training state and maintains config compatibility |

Sources: [tmrl/training_offline.py:1-220](), [tmrl/custom/custom_algorithms.py:1-426](), [tmrl/custom/custom_models.py:1-827](), [tmrl/custom/custom_memories.py:1-579](), [tmrl/custom/custom_checkpoints.py:1-208]()

## Training System Architecture

```mermaid
graph TB
    subgraph TrainerComponent["Trainer Component (GPU machine)"]
        Interface["TrainerInterface<br/>retrieve_buffer()<br/>broadcast_model()"]
        
        subgraph TrainingOfflineSystem["TrainingOffline Orchestration"]
            TrainingOffline["TrainingOffline<br/>TorchTrainingOffline<br/>run_epoch()"]
            EpochLoop["Epoch/Round/Step Loop<br/>epochs: save checkpoints<br/>rounds: log statistics<br/>steps: training batches"]
            RatioControl["check_ratio()<br/>Training/Env Ratio Control<br/>max_training_steps_per_env_step"]
        end
        
        subgraph TrainingAgentSystem["Training Agent"]
            Agent["TrainingAgent<br/>SpinupSacAgent or<br/>REDQSACAgent<br/>train(batch)"]
            ActorOpt["pi_optimizer<br/>Actor Optimizer<br/>Adam"]
            CriticOpt["q_optimizer<br/>Critic Optimizer(s)<br/>Adam per Q"]
            EntropyOpt["alpha_optimizer<br/>Entropy Optimizer<br/>Adam (SAC v2)"]
        end
        
        subgraph ModelArchitecture["Actor-Critic Models"]
            ActorCritic["MLPActorCritic /<br/>VanillaCNNActorCritic /<br/>REDQMLPActorCritic"]
            Actor["self.actor<br/>SquashedGaussianActor<br/>policy π(a|s)"]
            Critics["self.q1, self.q2<br/>or self.qs<br/>Q-Networks"]
            TargetNetworks["model_target<br/>Polyak-averaged copies"]
        end
        
        subgraph MemorySystem["Replay Memory"]
            Memory["TorchMemory<br/>MemoryTMLidar<br/>MemoryTMFull<br/>sample(), append_buffer()"]
            DataStorage["self.data: List[List]<br/>decomposed storage<br/>FIFO eviction"]
            Sampling["get_transition(item)<br/>EOE handling<br/>history rebuild"]
        end
        
        subgraph CheckpointSystem["Checkpoint Management"]
            SaveLoad["dump_run_instance()<br/>load_run_instance()<br/>checkpoints/"]
            Update["update_run_instance()<br/>config compatibility<br/>optimizer reinit"]
        end
    end
    
    subgraph ExternalSystems["External Systems"]
        Server["Server<br/>tlspyo.Relay<br/>buffer aggregation"]
        Workers["RolloutWorkers<br/>sample collection"]
        ConfigSystem["config.json<br/>config_objects.py<br/>PRAGMA flags"]
        WandB["Weights & Biases<br/>logging (optional)"]
    end
    
    Interface -->|"retrieve_buffer()"| Server
    Interface -->|"broadcast_model(actor)"| Server
    Server <-->|"samples/weights"| Workers
    
    TrainingOffline -->|"uses"| Interface
    TrainingOffline -->|"orchestrates"| EpochLoop
    EpochLoop -->|"enforces"| RatioControl
    
    EpochLoop -->|"sample batch from"| Memory
    EpochLoop -->|"call train(batch) on"| Agent
    EpochLoop -->|"get_actor() and broadcast"| Interface
    
    Agent -->|"contains"| ActorOpt
    Agent -->|"contains"| CriticOpt
    Agent -->|"contains"| EntropyOpt
    Agent -->|"updates"| ActorCritic
    
    ActorCritic -->|"contains"| Actor
    ActorCritic -->|"contains"| Critics
    ActorCritic -->|"paired with"| TargetNetworks
    
    Memory -->|"stores in"| DataStorage
    Memory -->|"samples via"| Sampling
    
    Interface -->|"append_buffer() to"| Memory
    
    TrainingOffline -->|"saved/loaded by"| SaveLoad
    SaveLoad -->|"updates with"| Update
    Update -->|"reads from"| ConfigSystem
    
    EpochLoop -->|"optionally logs to"| WandB
    
    ConfigSystem -->|"instantiates"| TrainingOffline
    ConfigSystem -->|"instantiates"| Agent
    ConfigSystem -->|"instantiates"| Memory
```

**Training System Component Relationships**

This diagram shows how the training system components interact. The `TrainingOffline` class orchestrates the training loop with a three-level hierarchy: epochs (for checkpointing), rounds (for statistics logging), and steps (individual training batches). It retrieves samples from `Memory`, calls `train()` on the `TrainingAgent`, and periodically broadcasts updated models back to workers via the `TrainerInterface`.

Sources: [tmrl/training_offline.py:18-220](), [tmrl/custom/custom_algorithms.py:24-426]()

## Training Loop Flow

```mermaid
sequenceDiagram
    participant Trainer as "Trainer Process"
    participant TO as "TrainingOffline<br/>run_epoch()"
    participant Iface as "TrainerInterface"
    participant Mem as "Memory"
    participant Agent as "TrainingAgent"
    participant Server as "Server"
    
    Trainer->>TO: "Start epoch"
    
    loop "For each round in epoch"
        TO->>TO: "check_ratio()<br/>ensure train/env ratio OK"
        
        alt "Ratio exceeded or no samples"
            TO->>Iface: "retrieve_buffer()"
            Iface->>Server: "Get aggregated samples"
            Server-->>Iface: "Buffer"
            Iface-->>TO: "Buffer"
            TO->>Mem: "append(buffer)"
        end
        
        loop "For each step in round"
            
            alt "Every update_buffer_interval steps"
                TO->>Iface: "retrieve_buffer()"
                Iface->>Server: "Get samples"
                Server-->>Iface: "Buffer"
                TO->>Mem: "append(buffer)"
            end
            
            TO->>Mem: "Sample batch<br/>via __iter__()"
            Mem->>Mem: "get_transition(item)<br/>reconstruct samples"
            Mem-->>TO: "(obs, act, rew, obs2, done, info)"
            
            TO->>Agent: "train(batch)"
            Agent->>Agent: "Compute losses<br/>(actor, critic, entropy)"
            Agent->>Agent: "Backward passes"
            Agent->>Agent: "Optimizer steps"
            Agent->>Agent: "Polyak update targets"
            Agent-->>TO: "Training statistics dict"
            
            alt "Every update_model_interval steps"
                TO->>Agent: "get_actor()"
                Agent-->>TO: "Actor weights"
                TO->>Iface: "broadcast_model(actor)"
                Iface->>Server: "Broadcast weights"
                Server-->>Workers: "Updated policy"
            end
            
            TO->>TO: "check_ratio()<br/>pause if needed"
        end
        
        TO->>TO: "Aggregate statistics"
        TO->>WandB: "Log metrics (optional)"
    end
    
    TO->>Checkpoint: "dump_run_instance()"
    Trainer->>TO: "Continue next epoch"
```

**Training Loop Sequence**

This sequence diagram illustrates the execution flow during a training epoch. The `TrainingOffline.run_epoch()` method manages nested loops (rounds and steps), retrieves buffers from the server at regular intervals via `update_buffer_interval`, samples batches from memory, calls the agent's `train()` method for gradient updates, and broadcasts updated models via `update_model_interval`. The `check_ratio()` mechanism enforces the maximum training-to-environment step ratio.

Sources: [tmrl/training_offline.py:88-162](), [tmrl/training_offline.py:71-86](), [tmrl/training_offline.py:118-142]()

## Training Agent Architecture

The training agent implements the core RL algorithm. TMRL provides two implementations based on Soft Actor-Critic:

### SpinupSacAgent (SAC)

Soft Actor-Critic with two Q-networks (`self.q1`, `self.q2`) and entropy regularization. Supports both SAC v1 (fixed `alpha`) and SAC v2 (learned entropy coefficient via `log_alpha`).

**Key Components:**
- **Actor**: `self.model.actor` - `SquashedGaussianMLPActor` or other actor variant, implements stochastic policy π(a|s) using tanh-squashed Gaussian distribution
- **Critics**: `self.model.q1`, `self.model.q2` - Two Q-functions for double Q-learning and clipped target computation
- **Target Networks**: `self.model_target` - Polyak-averaged copies for stable target value computation
- **Entropy Coefficient**: Either fixed (`self.alpha_t`) or learned via `self.log_alpha` and `self.alpha_optimizer`

**Key Methods:**
- `__post_init__()` - Initializes model, target networks, optimizers
- `train(batch)` - Performs one training step, returns loss statistics
- `get_actor()` - Returns no-grad copy of actor for broadcasting

Sources: [tmrl/custom/custom_algorithms.py:24-294]()

### REDQSACAgent (REDQ-SAC)

Extends SAC with an ensemble of N Q-networks (default 10, configurable via `REDQ_N`) and samples M networks (default 2, via `REDQ_M`) for target computation. Supports higher update-to-data (UTD) ratios for improved sample efficiency.

**Key Components:**
- **Actor**: Same as SAC
- **Critics**: `self.model.qs` - `ModuleList` of N Q-functions, each with its own optimizer in `self.q_optimizer_list`
- **Target Computation**: Randomly samples M critics from the ensemble for min-target computation
- **UTD Ratio**: `q_updates_per_policy_update` parameter (default 1 in TMRL, 20 in original REDQ paper)

**Key Differences from SAC:**
- Updates all N critics simultaneously
- Actor update only occurs every `q_updates_per_policy_update` steps (controlled by `self.i_update`)
- Target computation uses `min` over random subset of M target critics instead of all

Sources: [tmrl/custom/custom_algorithms.py:298-426]()

## Training Step Breakdown

```mermaid
graph TD
    subgraph Input["Input: Batch from Memory"]
        O["o: observations"]
        A["a: actions"]
        R["r: rewards"]
        O2["o2: next_observations"]
        D["d: done flags"]
    end
    
    subgraph Phase1["Phase 1: Entropy Coefficient (SAC v2 only)"]
        ForwardActor1["π(a|o)<br/>self.model.actor(o)"]
        LogProb1["logp_pi<br/>log probability"]
        AlphaLoss["loss_alpha =<br/>-(log_alpha * (logp_pi + target_entropy))"]
        AlphaStep["alpha_optimizer.step()"]
    end
    
    subgraph Phase2["Phase 2: Critic Update"]
        ComputeQ["Q1(o,a), Q2(o,a)<br/>self.model.q1(o,a)<br/>self.model.q2(o,a)"]
        ForwardTarget["π(a2|o2)<br/>self.model.actor(o2)"]
        TargetQ["Q_target(o2, a2)<br/>min(Q1_targ, Q2_targ)"]
        Backup["backup = r + γ(1-d)(Q_targ - α*logp_a2)"]
        CriticLoss["loss_q = MSE(Q, backup)"]
        CriticStep["q_optimizer.step()"]
    end
    
    subgraph Phase3["Phase 3: Actor Update"]
        FreezeQ["requires_grad_(False)<br/>on Q networks"]
        ForwardActor2["π(a|o)<br/>self.model.actor(o)"]
        EvalQ["Q(o, π(o))<br/>min(Q1, Q2)"]
        ActorLoss["loss_pi = α*logp_pi - Q"]
        ActorStep["pi_optimizer.step()"]
        UnfreezeQ["requires_grad_(True)<br/>on Q networks"]
    end
    
    subgraph Phase4["Phase 4: Target Update"]
        PolyakStep["θ_target.mul_(polyak)<br/>θ_target.add_((1-polyak)*θ)"]
    end
    
    Input --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    
    O --> ForwardActor1
    ForwardActor1 --> LogProb1
    LogProb1 --> AlphaLoss
    AlphaLoss --> AlphaStep
    
    O --> ComputeQ
    A --> ComputeQ
    O2 --> ForwardTarget
    ForwardTarget --> TargetQ
    R --> Backup
    D --> Backup
    TargetQ --> Backup
    ComputeQ --> CriticLoss
    Backup --> CriticLoss
    CriticLoss --> CriticStep
    
    FreezeQ --> ForwardActor2
    O --> ForwardActor2
    ForwardActor2 --> EvalQ
    EvalQ --> ActorLoss
    ActorLoss --> ActorStep
    ActorStep --> UnfreezeQ
    
    UnfreezeQ --> PolyakStep
```

**SAC/REDQ Training Step Phases**

This diagram shows the four phases of a single training step in the `train(batch)` method. Phase 1 updates the entropy coefficient (if `learn_entropy_coef=True`) to maintain proper exploration-exploitation balance. Phase 2 updates critics using the Bellman backup computed with target networks. Phase 3 updates the actor to maximize expected Q-values minus entropy (critics are frozen during this phase). Phase 4 updates target networks via Polyak averaging (exponential moving average).

Sources: [tmrl/custom/custom_algorithms.py:108-193](), [tmrl/custom/custom_algorithms.py:346-425]()

## Neural Network Architectures

TMRL supports multiple actor-critic architectures selected based on PRAGMA flags in `config.json`:

| Architecture | Actor Class | Critic Class | Use Case | Observation Type |
|--------------|-------------|--------------|----------|------------------|
| **MLP** | `SquashedGaussianMLPActor` | `MLPQFunction` | LIDAR observations | Tuple of floats/vectors |
| **VanillaCNN** | `SquashedGaussianVanillaCNNActor` | `VanillaCNNQFunction` | Grayscale images | Screenshots + telemetry |
| **EfficientNetV2** | `SquashedGaussianEffNetActor` | `EffNetQFunction` | RGB images | Screenshots + telemetry |
| **RNN** | `SquashedGaussianRNNActor` | `RNNQFunction` | Sequential LIDAR | Temporal sequences |

**Common Actor Interface:**
- `forward(obs, test=False, with_logprob=True)` - Returns `(pi_action, logp_pi)`, used during training
- `act(obs, test=False)` - Inference method returning numpy actions, used by workers

**Common Critic Interface:**
- `forward(obs, act)` - Returns Q-values (scalar per sample)

**Actor-Critic Wrapper Classes:**

The wrapper classes (`MLPActorCritic`, `VanillaCNNActorCritic`, `REDQMLPActorCritic`) contain:
- `self.actor` - Policy network
- `self.q1`, `self.q2` - Two Q-networks (SAC) or `self.qs` - ModuleList of N Q-networks (REDQ)

Sources: [tmrl/custom/custom_models.py:52-149](), [tmrl/custom/custom_models.py:511-623](), [tmrl/custom/custom_models.py:404-492](), [tmrl/custom/custom_models.py:154-176]()

## Replay Memory System

```mermaid
graph TB
    subgraph MemoryHierarchy["Memory Class Hierarchy"]
        TorchMem["TorchMemory<br/>(abstract base)<br/>sample(), append_buffer()"]
        GenericMem["GenericTorchMemory<br/>general purpose<br/>simple transitions"]
        MemTM["MemoryTM<br/>base for TrackMania<br/>imgs_obs, act_buf_len<br/>history support"]
        MemLidar["MemoryTMLidar<br/>LIDAR observations<br/>speed + 19 beams"]
        MemLidarProg["MemoryTMLidarProgress<br/>LIDAR + progress %<br/>track completion"]
        MemFull["MemoryTMFull<br/>full screenshots<br/>speed + gear + RPM"]
        
        TorchMem --> GenericMem
        TorchMem --> MemTM
        MemTM --> MemLidar
        MemTM --> MemLidarProg
        MemTM --> MemFull
    end
    
    subgraph Storage["Storage Structure: self.data"]
        D0["data[0]: indexes"]
        D1["data[1]: actions"]
        D2["data[2]: speeds/telemetry"]
        D3["data[3]: images/LIDAR"]
        D4["data[4]: EOE flags"]
        D5["data[5]: rewards"]
        D6["data[6]: infos (for CRC debug)"]
        D78["data[7-10]: terminated/truncated<br/>(memory-specific)"]
    end
    
    subgraph Operations["Key Operations"]
        Append["append_buffer(buffer)<br/>parse compressed samples<br/>decompose into lists<br/>FIFO trim if > memory_size"]
        Sample["__iter__() / sample()<br/>generate random batch indices<br/>nb_steps batches per iter"]
        GetTrans["get_transition(item)<br/>reconstruct sample from item<br/>handle EOE boundaries<br/>rebuild history buffers"]
        Collate["collate_torch(batch)<br/>convert batch to PyTorch tensors<br/>move to device"]
    end
    
    TorchMem -.->|"defines interface"| Append
    TorchMem -.->|"defines interface"| Sample
    TorchMem -.->|"defines interface"| GetTrans
    
    Append -->|"stores to"| Storage
    Sample -->|"reads from"| Storage
    GetTrans -->|"reads from"| Storage
    GetTrans -->|"output"| Collate
```

**Memory Architecture**

The memory system uses a decomposed storage format where each sample component (actions, observations, rewards, EOE flags, etc.) is stored in a separate list within `self.data`. This enables efficient FIFO eviction by trimming all lists together when the memory exceeds `memory_size`. The `get_transition()` method reconstructs samples on-demand, handling episode boundaries (EOE flags) and rebuilding action/image history buffers for temporal observations.

Sources: [tmrl/custom/custom_memories.py:94-179](), [tmrl/custom/custom_memories.py:181-336]()

### Memory Lifecycle

1. **Collection**: Workers collect samples `(prev_act, obs, rew, terminated, truncated, info)` in local buffers
2. **Compression**: Compressor functions like `get_local_buffer_sample_lidar()` compress observations (e.g., keep only most recent LIDAR, convert to uint8)
3. **Network Transfer**: Compressed samples sent to server via tlspyo
4. **Aggregation**: Server forwards buffers to trainer
5. **Storage**: `append_buffer()` decomposes and appends samples to `self.data` lists
6. **Sampling**: `__iter__()` generates `nb_steps` random batch indices
7. **Reconstruction**: `get_transition()` rebuilds each sample with proper EOE handling and history
8. **Collation**: `collate_torch()` converts batches to PyTorch tensors on training device

Sources: [tmrl/custom/custom_memories.py:10-65]()

### EOE (End-of-Episode) Handling

EOE flags (`data[4]`) mark episode boundaries (terminated or truncated). During `get_transition()`, if an EOE occurred within the history window (e.g., 4 images), earlier entries are padded via `replace_hist_before_eoe()` with copies of the first post-EOE value. This prevents invalid temporal dependencies across episode boundaries.

Example: If history requires 4 images but EOE occurs at position 2, images at positions 0-1 are replaced with copies of image at position 2.

Sources: [tmrl/custom/custom_memories.py:70-89](), [tmrl/custom/custom_memories.py:222-275]()

## Checkpoint Management

```mermaid
graph LR
    subgraph Checkpoint["Checkpoint Contents"]
        TO["TrainingOffline state<br/>epoch, total_updates<br/>total_samples, rounds, steps"]
        Agent["TrainingAgent state<br/>model.state_dict()<br/>optimizer.state_dict()<br/>hyperparameters"]
        Mem["Memory state<br/>self.data lists<br/>stat_train_return<br/>stat_test_return"]
    end
    
    subgraph SaveProcess["Save Process"]
        Dump["dump_run_instance()<br/>pickle serialization<br/>checkpoints/run_name.pkl"]
        TarDataset["dump_run_instance_images_dataset()<br/>tar dataset/ for MemoryTMFull<br/>dataset.tar"]
    end
    
    subgraph LoadProcess["Load Process"]
        Load["load_run_instance()<br/>unpickle checkpoint"]
        UnTar["load_run_instance_images_dataset()<br/>extract dataset.tar"]
        Update["update_run_instance()<br/>config.json compatibility<br/>optimizer reinit if needed"]
    end
    
    subgraph ConfigUpdate["Configuration Update Types"]
        LR["Learning rates<br/>reinit pi_optimizer<br/>reinit q_optimizer<br/>reinit alpha_optimizer"]
        Hyper["Hyperparameters<br/>gamma, polyak<br/>alpha, target_entropy"]
        Loop["Loop parameters<br/>epochs, rounds, steps<br/>update_model_interval<br/>update_buffer_interval"]
        MemSize["Memory parameters<br/>memory_size, batch_size<br/>trigger FIFO trim"]
        Reset["RESET_TRAINING flag<br/>create new training instance<br/>keep only memory"]
    end
    
    Checkpoint --> SaveProcess
    SaveProcess --> Storage[("Checkpoint File<br/>TmrlData/checkpoints/")]
    Storage --> LoadProcess
    LoadProcess --> Update
    Update --> ConfigUpdate
```

**Checkpoint System**

Checkpoints preserve the entire training state for resuming interrupted runs. They are saved after each epoch using `dump_run_instance()` (or `dump_run_instance_images_dataset()` for image-based memories) and loaded with corresponding load functions. The `update_run_instance()` function ensures compatibility when resuming with modified `config.json` values, allowing you to adjust learning rates, hyperparameters, loop parameters, and memory size mid-training without losing progress.

Sources: [tmrl/custom/custom_checkpoints.py:15-52](), [tmrl/custom/custom_checkpoints.py:69-207]()

### Checkpoint Update Examples

When resuming from a checkpoint with modified `config.json`:

**Learning Rate Changes:**
- Optimizers are reinitialized with new learning rates
- `pi_optimizer = Adam(model.actor.parameters(), lr=new_lr_actor)`
- `q_optimizer = Adam(chain(q1.parameters(), q2.parameters()), lr=new_lr_critic)`
- `alpha_optimizer = Adam([log_alpha], lr=new_lr_entropy)`

**Hyperparameter Changes:**
- `gamma`, `polyak`: Updated directly in agent
- `alpha`, `target_entropy`: `alpha_t` or `log_alpha` reinitialized
- `REDQ_M`, `REDQ_Q_UPDATES_PER_POLICY_UPDATE`: Updated in REDQ agent

**Memory Size Changes:**
- `memory_size`, `batch_size`, `nb_steps` updated
- FIFO trim applied if current size exceeds new `memory_size`

**RESET_TRAINING Flag:**
- Creates new training instance from `training_cls()`
- Preserves existing replay memory (`new_run_instance.memory = run_instance.memory`)
- Resets `epoch`, `total_updates`, agent weights to initial values

Sources: [tmrl/custom/custom_checkpoints.py:104-147](), [tmrl/custom/custom_checkpoints.py:54-66](), [tmrl/custom/custom_checkpoints.py:80-86]()

## Training Flow Control

The training system implements flow control mechanisms to balance training speed with data collection:

### Training-to-Environment Ratio

The `max_training_steps_per_env_step` parameter (default 1.0) enforces a maximum ratio of training steps to environment samples collected. When this ratio is exceeded, `check_ratio()` pauses training and waits for new samples.

**Calculation:**
```
ratio = total_updates / total_samples
if ratio > max_training_steps_per_env_step (or total_samples < start_training):
    wait for more samples
```

The `start_training` parameter (default 0) specifies the minimum number of environment samples required before training begins.

Sources: [tmrl/training_offline.py:76-86]()

### Update Intervals

Two interval parameters control communication frequency with the server:

| Parameter | Default | Purpose | Code |
|-----------|---------|---------|------|
| `update_buffer_interval` | 100 | Training steps between `retrieve_buffer()` calls | `if total_updates % update_buffer_interval == 0` |
| `update_model_interval` | 100 | Training steps between `broadcast_model()` calls | `if total_updates % update_model_interval == 0` |

These intervals balance network overhead with synchronization frequency. Lower values increase network traffic but provide more frequent updates.

Sources: [tmrl/training_offline.py:118-142]()

## Integration with Distributed System

The training system integrates with the distributed architecture via the `TrainerInterface`:

**Key Methods:**
- `retrieve_buffer()` - Fetches aggregated samples from the server, called at `update_buffer_interval` and when `check_ratio()` needs more samples
- `broadcast_model(actor)` - Sends updated policy weights (from `agent.get_actor()`) to all workers via the server
- `interface.broadcast_model(self.agent.get_actor())` - Broadcasts `model_nograd.actor` copy without gradients

**Asynchronous Operation:**
Training and data collection proceed independently, coordinated by the server. Workers continue collecting samples while the trainer optimizes the policy. The server aggregates samples and distributes updated models.

For details on the distributed communication protocol and tlspyo usage, see [Distributed Training Architecture](#5).

Sources: [tmrl/training_offline.py:71-74](), [tmrl/training_offline.py:141](), [tmrl/custom/custom_algorithms.py:45](), [tmrl/custom/custom_algorithms.py:105-106]()

## Key Configuration Parameters

Training system behavior is controlled via `config.json`. Below are the key parameters:

```python
{
  "MAX_EPOCHS": 10,                    # Total epochs (checkpoint after each)
  "ROUNDS_PER_EPOCH": 50,              # Rounds per epoch (statistics logged per round)
  "TRAINING_STEPS_PER_ROUND": 2000,    # Training steps per round
  "BATCH_SIZE": 256,                   # Batch size sampled from memory
  "MEMORY_SIZE": 1000000,              # Replay buffer capacity (samples)
  "UPDATE_MODEL_INTERVAL": 100,        # Steps between broadcast_model() calls
  "UPDATE_BUFFER_INTERVAL": 100,       # Steps between retrieve_buffer() calls
  "MAX_TRAINING_STEPS_PER_ENVIRONMENT_STEP": 1.0,  # Max train/env ratio
  "ENVIRONMENT_STEPS_BEFORE_TRAINING": 0,          # Min samples before training
  "PROFILE_TRAINER": false,            # Enable pyinstrument profiling
  
  "ALG": {
    "ALGORITHM": "SAC",                # or "REDQSAC"
    "LR_ACTOR": 0.0003,
    "LR_CRITIC": 0.0003,
    "LR_ENTROPY": 0.0003,
    "GAMMA": 0.99,                     # Discount factor
    "POLYAK": 0.995,                   # Target network update coefficient
    "ALPHA": 0.2,                      # Entropy coefficient (initial if learned)
    "LEARN_ENTROPY_COEF": true,        # SAC v2 (learned) vs SAC v1 (fixed)
    "TARGET_ENTROPY": null,            # null for automatic (-action_dim)
    
    "REDQ_N": 10,                      # REDQ: ensemble size
    "REDQ_M": 2,                       # REDQ: sample size for target
    "REDQ_Q_UPDATES_PER_POLICY_UPDATE": 1  # REDQ: UTD ratio
  }
}
```

Sources: [tmrl/training_offline.py:42-52](), [tmrl/custom/custom_algorithms.py:30-44](), [tmrl/custom/custom_algorithms.py:304-314]()

## Child Pages

This overview covers the training system architecture. For detailed information on specific components:

- **[TrainingOffline Orchestration](#6.1)**: Deep dive into the training loop, epoch/round/step hierarchy, and flow control mechanisms
- **[Soft Actor-Critic (SAC) Algorithm](#6.2)**: SAC implementation details, loss functions, and hyperparameter effects
- **[REDQ-SAC Algorithm](#6.3)**: REDQ extensions, ensemble Q-networks, UTD ratios, and sample efficiency
- **[Neural Network Architectures](#6.4)**: Model implementations (MLP, VanillaCNN, EfficientNet, RNN) and their structure
- **[Memory and Replay Buffers](#6.5)**: Storage format, sampling pipeline, compression, EOE handling, and custom memories
- **[Checkpointing and Resuming Training](#6.6)**: Save/load mechanisms, configuration updates, and state management

---

