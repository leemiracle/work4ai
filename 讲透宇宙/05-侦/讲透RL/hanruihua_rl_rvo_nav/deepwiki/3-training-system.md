<!-- source: DeepWiki mcp.deepwiki.com · repo hanruihua/rl_rvo_nav · page 3 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_rvo_nav/policy_train/multi_ppo.py](rl_rvo_nav/policy_train/multi_ppo.py)
- [rl_rvo_nav/policy_train/train_process.py](rl_rvo_nav/policy_train/train_process.py)

</details>



The Training System provides the core reinforcement learning infrastructure for training multi-robot navigation policies using Proximal Policy Optimization (PPO). This system implements a progressive two-stage training approach, starting with simpler 4-robot scenarios and advancing to more complex 10-robot environments. The system manages policy networks, experience collection, and model persistence throughout the training process.

For information about the specific policy architecture being trained, see [Policy Architecture](#4). For details about the simulation environment used during training, see [Environment System](#5). For testing trained policies, see [Policy Testing and Evaluation](#6).

## Core Training Architecture

The training system centers around the `multi_ppo` class which orchestrates the entire training process, managing multiple robot experience buffers, policy updates, and model checkpointing.

```mermaid
graph TB
    subgraph "Training Entry Points"
        TP[train_process.py<br/>"Main Training Script"]
        TP_S1[train_process_s1.py<br/>"Stage 1 Training"]
    end
    
    subgraph "Core Training Engine"
        MULTI_PPO[multi_ppo<br/>"Main Training Class"]
        TRAIN_LOOP[training_loop<br/>"Experience Collection"]
        UPDATE[update<br/>"Policy Updates"]
    end
    
    subgraph "Experience Management"
        PPO_BUF[multi_PPObuf<br/>"Per-robot Buffer"]
        STORE[store<br/>"Experience Storage"]
        FINISH_PATH[finish_path<br/>"GAE Computation"]
        GET[get<br/>"Batch Preparation"]
    end
    
    subgraph "Model Persistence"
        SAVE_MODEL[save_model<br/>"Checkpoint Saving"]
        LOAD_STATE[load_state_dict<br/>"Model Loading"]
        MODEL_SAVE[model_save/<br/>"Storage Directory"]
    end
    
    TP --> MULTI_PPO
    TP_S1 --> MULTI_PPO
    MULTI_PPO --> TRAIN_LOOP
    TRAIN_LOOP --> PPO_BUF
    PPO_BUF --> STORE
    PPO_BUF --> FINISH_PATH
    PPO_BUF --> GET
    MULTI_PPO --> UPDATE
    MULTI_PPO --> SAVE_MODEL
    SAVE_MODEL --> MODEL_SAVE
    LOAD_STATE --> MODEL_SAVE
```

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:96-158](), [rl_rvo_nav/policy_train/train_process.py:1-125]()

## Training Data Flow

The training system follows a structured data flow from environment interaction through experience processing to policy updates.

```mermaid
graph LR
    subgraph "Environment Interaction"
        ENV_RESET[env.reset<br/>"Episode Initialization"]
        AC_STEP[ac.step<br/>"Action Generation"]
        ENV_STEP[env.step_ir<br/>"Environment Step"]
    end
    
    subgraph "Experience Collection"
        BUF_STORE[buf_list[i].store<br/>"Store Transition"]
        FINISH_PATH[buf_list[i].finish_path<br/>"Episode Completion"]
        BUF_GET[buf_list[i].get<br/>"Batch Retrieval"]
    end
    
    subgraph "Policy Updates"
        COMPUTE_LOSS_PI[compute_loss_pi<br/>"Policy Loss"]
        COMPUTE_LOSS_V[compute_loss_v<br/>"Value Loss"]
        PI_OPTIMIZER[pi_optimizer.step<br/>"Policy Update"]
        VF_OPTIMIZER[vf_optimizer.step<br/>"Value Update"]
    end
    
    ENV_RESET --> AC_STEP
    AC_STEP --> ENV_STEP
    ENV_STEP --> BUF_STORE
    BUF_STORE --> FINISH_PATH
    FINISH_PATH --> BUF_GET
    BUF_GET --> COMPUTE_LOSS_PI
    BUF_GET --> COMPUTE_LOSS_V
    COMPUTE_LOSS_PI --> PI_OPTIMIZER
    COMPUTE_LOSS_V --> VF_OPTIMIZER
    PI_OPTIMIZER --> AC_STEP
    VF_OPTIMIZER --> AC_STEP
```

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:159-284](), [rl_rvo_nav/policy_train/multi_ppo.py:285-318]()

## Multi-Robot Buffer Management

The system maintains separate experience buffers for each robot, implementing Generalized Advantage Estimation (GAE) for advantage computation.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `multi_PPObuf` | Per-robot experience storage | `store()`, `finish_path()`, `get()` |
| `discount_cumsum()` | Discounted reward computation | Utility function for GAE |
| GAE Calculation | Advantage estimation | Implemented in `finish_path()` |

The buffer system uses the following key data structures:

- `obs_buf`: Stores observations for each timestep
- `act_buf`: Stores actions taken
- `rew_buf`: Stores rewards received  
- `val_buf`: Stores value function estimates
- `logp_buf`: Stores action log probabilities
- `adv_buf`: Stores computed advantages
- `ret_buf`: Stores returns (targets for value function)

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:36-95](), [rl_rvo_nav/policy_train/multi_ppo.py:18-33]()

## Training Configuration System

The training system uses extensive command-line argument parsing to configure all aspects of the training process:

```mermaid
graph TB
    subgraph "Configuration Categories"
        PAR_ENV[par_env<br/>"Environment Parameters"]
        PAR_POLICY[par_policy<br/>"Policy Architecture"]
        PAR_TRAIN[par_train<br/>"Training Hyperparameters"]
    end
    
    subgraph "Environment Config"
        ENV_NAME[env_name<br/>"mrnav-v1"]
        ROBOT_NUM[robot_number<br/>"4 or 10 robots"]
        NEIGHBORS[neighbors_num<br/>"Local observation"]
        REWARD_PARAM[reward_parameter<br/>"Reward shaping"]
    end
    
    subgraph "Policy Config"
        RNN_DIM[rnn_hidden_dim<br/>"256"]
        HIDDEN_SIZES[hidden_sizes_ac<br/>"(256, 256)"]
        RNN_MODE[rnn_mode<br/>"biGRU"]
    end
    
    subgraph "Training Config"
        PI_LR[pi_lr<br/>"4e-6"]
        EPOCHS[train_epoch<br/>"250"]
        STEPS[steps_per_epoch<br/>"500"]
        CLIP_RATIO[clip_ratio<br/>"0.2"]
    end
    
    PAR_ENV --> ENV_NAME
    PAR_ENV --> ROBOT_NUM  
    PAR_ENV --> NEIGHBORS
    PAR_ENV --> REWARD_PARAM
    
    PAR_POLICY --> RNN_DIM
    PAR_POLICY --> HIDDEN_SIZES
    PAR_POLICY --> RNN_MODE
    
    PAR_TRAIN --> PI_LR
    PAR_TRAIN --> EPOCHS
    PAR_TRAIN --> STEPS
    PAR_TRAIN --> CLIP_RATIO
```

Sources: [rl_rvo_nav/policy_train/train_process.py:23-84]()

## Model Persistence and Continuity

The training system implements comprehensive model saving and loading for training continuity:

- **Checkpoint Format**: Uses PyTorch state dictionaries with optimizer states
- **Model Files**: Saves both complete models (`*.pt`) and checkpoints (`*_check_point_*.pt`)
- **Continued Training**: Supports loading previous models via `con_train` flag
- **Automatic Naming**: Generates unique model directories to prevent overwrites

The `save_model()` method creates two types of files:
1. Complete model file: `{save_name}_{epoch}.pt`
2. Checkpoint file: `{save_name}_check_point_{epoch}.pt` (includes optimizer states)

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:349-364](), [rl_rvo_nav/policy_train/multi_ppo.py:116-121](), [rl_rvo_nav/policy_train/train_process.py:87-96]()

## Distributed Training Support

The system includes optional MPI support for distributed training across multiple processes:

- **MPI Integration**: Uses `mpi4py` for process coordination
- **Model Synchronization**: Broadcasts model state across ranks in each epoch
- **Data Gathering**: Collects experience data from all processes for centralized updates
- **Rank-based Execution**: Only rank 0 performs model updates and logging

The distributed training flow synchronizes model parameters at the start of each epoch and gathers experience data for centralized policy updates.

Sources: [rl_rvo_nav/policy_train/multi_ppo.py:153-158](), [rl_rvo_nav/policy_train/multi_ppo.py:168-272]()

---

