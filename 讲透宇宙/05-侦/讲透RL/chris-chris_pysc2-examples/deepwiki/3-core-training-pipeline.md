<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 3 Core Training Pipeline · fetched 2026-11-13 -->

# Core Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_mineral_shards.py](train_mineral_shards.py)

</details>



## Purpose and Scope

The core training pipeline serves as the primary orchestrator for training reinforcement learning agents in the StarCraft II environment. This system provides a unified command-line interface for executing different RL algorithms (A2C, DeepQ variants) while handling environment configuration, logging, and model persistence. The pipeline is implemented in `train_mineral_shards.py` and acts as the main entry point for most training workflows.

For alternative training approaches, see [Alternative Main Script](#6.1) and [Defeat Zerglings Training](#6.2). For detailed algorithm implementations, see [RL Algorithms](#4).

## Command Line Interface and Configuration

The training pipeline uses the `absl.flags` system to provide comprehensive configuration options. The system supports multiple algorithms and extensive hyperparameter tuning through command-line arguments.

### Core Configuration Flags

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `map` | string | "CollectMineralShards" | StarCraft II map selection |
| `algorithm` | string | "a2c" | RL algorithm choice (a2c, deepq, deepq-4way) |
| `timesteps` | integer | 2000000 | Total training steps |
| `exploration_fraction` | float | 0.5 | DQN exploration schedule |
| `lr` | float | 0.0005 | Learning rate (randomized if 0) |
| `num_agents` | integer | 4 | Parallel agents for A2C |
| `nsteps` | integer | 20 | Batch steps for A2C |

### Training Pipeline Configuration Flow

```mermaid
flowchart TD
    CLI["Command Line Arguments"] --> FLAGS["FLAGS(sys.argv)"]
    FLAGS --> PRINT["Print Configuration"]
    PRINT --> LR_CHECK{"lr == 0?"}
    LR_CHECK -->|Yes| RANDOM_LR["Generate Random LR"]
    LR_CHECK -->|No| LR_ROUND["Round LR to 8 decimals"]
    RANDOM_LR --> LR_ROUND
    LR_ROUND --> LOGDIR_SETUP["Setup Log Directory"]
    LOGDIR_SETUP --> LOGGER_CONFIG["Configure Logger"]
    LOGGER_CONFIG --> ALGO_BRANCH["Algorithm Branch Selection"]
```

Sources: [train_mineral_shards.py:25-91]()

## Algorithm Selection and Training Branches

The pipeline implements three distinct training paths based on the `algorithm` flag. Each path configures different environment parameters, neural network architectures, and learning procedures.

### Algorithm Branching Logic

```mermaid
flowchart TD
    MAIN["main()"] --> ALGO_CHECK{"FLAGS.algorithm"}
    
    ALGO_CHECK -->|"deepq"| DEEPQ_SETUP["DeepQ Setup"]
    ALGO_CHECK -->|"deepq-4way"| DEEPQ4_SETUP["DeepQ-4way Setup"]
    ALGO_CHECK -->|"a2c"| A2C_SETUP["A2C Setup"]
    
    DEEPQ_SETUP --> SC2_ENV_16["SC2Env(screen=16, minimap=16)"]
    DEEPQ4_SETUP --> SC2_ENV_32["SC2Env(screen=32, minimap=32)"]
    A2C_SETUP --> SUBPROC_VEC["SubprocVecEnv"]
    
    SC2_ENV_16 --> CNN_MODEL_16["cnn_to_mlp model"]
    SC2_ENV_32 --> CNN_MODEL_32["cnn_to_mlp model"]
    SUBPROC_VEC --> CNN_POLICY["CnnPolicy"]
    
    CNN_MODEL_16 --> DEEPQ_LEARN["deepq_mineral_shards.learn()"]
    CNN_MODEL_32 --> DEEPQ4_LEARN["deepq_mineral_4way.learn()"]
    CNN_POLICY --> A2C_LEARN["a2c.learn()"]
    
    DEEPQ_LEARN --> DEEPQ_SAVE["Save X/Y models"]
    DEEPQ4_LEARN --> DEEPQ4_SAVE["Save single model"]
    A2C_LEARN --> A2C_CALLBACK["A2C callback handling"]
```

Sources: [train_mineral_shards.py:92-180]()

## Environment Configuration by Algorithm

Each algorithm variant requires specific environment configurations optimized for its learning characteristics.

### DeepQ Standard Configuration
- **Resolution**: 16x16 screen and minimap
- **Interface**: Single agent format with Terran race
- **Visualization**: Enabled for monitoring
- **Actions**: Dual output (X/Y coordinates) with 16 actions each

[train_mineral_shards.py:94-125]()

### DeepQ-4way Configuration  
- **Resolution**: 32x32 screen and minimap (higher fidelity)
- **Interface**: Single agent format
- **Actions**: 4 discrete directional movements
- **Model**: Single output head for action selection

[train_mineral_shards.py:128-156]()

### A2C Configuration
- **Environment**: Vectorized parallel environments via `SubprocVecEnv`
- **Agents**: Configurable number of RL and scripted agents
- **Timesteps**: Fixed at 10M timesteps with 4x division
- **Policy**: Convolutional neural network policy

[train_mineral_shards.py:158-180]()

## Model Persistence and Performance Tracking

The training pipeline implements performance-based model saving through callback functions. Models are saved only when they achieve better performance than previous iterations.

### Model Persistence System

```mermaid
sequenceDiagram
    participant Train as "Training Loop"
    participant Callback as "Callback Function"
    participant FS as "File System"
    participant Global as "Global State"
    
    Train->>Callback: "Episode completion"
    Callback->>Callback: "Check mean_100ep_reward"
    
    alt "Performance Improved"
        Callback->>Global: "Update max_mean_reward"
        Callback->>FS: "Create models directory"
        
        alt "Previous model exists"
            Callback->>FS: "Delete last_filename"
        end
        
        Callback->>FS: "Save new best model"
        Callback->>Global: "Update last_filename"
    end
```

### Callback Function Implementations

The system includes three specialized callback functions:

**`deepq_callback`**: Manages dual model persistence for X/Y coordinate prediction
- Saves separate models for X and Y coordinate prediction
- File pattern: `models/deepq/mineral_{x,y}_{score}.pkl`

**`deepq_4way_callback`**: Handles single model persistence for directional actions  
- Saves unified action model
- File pattern: `models/deepq-4way/mineral_{score}.pkl`

**`a2c_callback`**: Manages actor-critic model persistence
- Saves complete policy model
- File pattern: `models/a2c/mineral_{score}.pkl`

Sources: [train_mineral_shards.py:182-289]()

## Logging and Monitoring Integration

The pipeline integrates with TensorBoard and stdout logging systems for comprehensive training monitoring.

### Logging Configuration Matrix

| Algorithm | Log Directory Pattern | Key Metrics |
|-----------|----------------------|-------------|
| deepq | `tensorboard/mineral/deepq/{timesteps}_{exploration}_{flags}/{timestamp}` | Q-values, loss, reward |
| deepq-4way | `tensorboard/mineral/deepq-4way/{timesteps}_{exploration}_{flags}/{timestamp}` | Q-values, loss, reward |
| a2c | `tensorboard/mineral/a2c/{timesteps}_n{agents}_s{scripts}_nsteps{nsteps}/lr{lr}/{timestamp}` | Policy loss, value loss, entropy |

The logging system supports two output formats:
- **TensorBoard**: Structured logging with visualization capabilities
- **Human**: Console output for debugging and development

Sources: [train_mineral_shards.py:64-91]()

## Integration Points

The core training pipeline integrates with several key system components:

### External Dependencies
- **PySC2**: StarCraft II environment interface via `sc2_env.SC2Env`
- **Baselines**: Neural network architectures via `cnn_to_mlp`
- **Custom Components**: Algorithm implementations (`a2c.a2c`, `deepq_mineral_shards`, `deepq_mineral_4way`)

### Internal Component Relationships

```mermaid
graph TD
    TRAIN["train_mineral_shards.py"] --> SC2_ENV["sc2_env.SC2Env"]
    TRAIN --> SUBPROC["SubprocVecEnv"]
    TRAIN --> A2C_LEARN["a2c.learn"]
    TRAIN --> DEEPQ_LEARN["deepq_mineral_shards.learn"]
    TRAIN --> DEEPQ4_LEARN["deepq_mineral_4way.learn"]
    
    TRAIN --> CNN_TO_MLP["cnn_to_mlp"]
    TRAIN --> CNN_POLICY["CnnPolicy"]
    
    TRAIN --> TENSORBOARD["TensorBoardOutputFormat"]
    TRAIN --> HUMAN_LOG["HumanOutputFormat"]
    
    A2C_LEARN --> SUBPROC
    DEEPQ_LEARN --> SC2_ENV
    DEEPQ4_LEARN --> SC2_ENV
    
    CNN_POLICY --> A2C_LEARN
    CNN_TO_MLP --> DEEPQ_LEARN
    CNN_TO_MLP --> DEEPQ4_LEARN
```

Sources: [train_mineral_shards.py:1-17]()

## Execution Flow Summary

The training pipeline follows a structured execution pattern:
1. Parse command-line arguments and validate configuration
2. Setup logging infrastructure (TensorBoard or console)
3. Branch to algorithm-specific setup and environment configuration  
4. Initialize neural network architecture appropriate for chosen algorithm
5. Execute training loop with performance monitoring
6. Save best-performing models through callback mechanism
7. Clean up and terminate training process

This centralized approach provides consistent training workflows while supporting multiple RL algorithms and experimental configurations.

Sources: [train_mineral_shards.py:46-292]()

---

