<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 6 Additional Training Scripts · fetched 2026-11-13 -->

# Additional Training Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [mineral_shards.pkl](mineral_shards.pkl)
- [train_defeat_zerglings.py](train_defeat_zerglings.py)

</details>



This document covers the alternative training entry points available in the pysc2-examples framework beyond the primary training pipeline. These scripts provide specialized training configurations for different scenarios and algorithmic approaches.

For information about the primary training system, see [Core Training Pipeline](#3). For details about the specific algorithms implemented, see [RL Algorithms](#4).

## Overview

The framework provides two additional training scripts that serve as alternatives to the main training pipeline:

- **Alternative Main Script** (`main.py`) - A comprehensive training script supporting multiple algorithms with NSML integration
- **Defeat Zerglings Training** (`train_defeat_zerglings.py`) - A specialized script for training agents on the DefeatZerglingsAndBanelings scenario

These scripts offer different environmental configurations, algorithm combinations, and training parameters compared to the core training system.

## Training Scripts Architecture

```mermaid
graph TB
    subgraph "Training Entry Points"
        MAIN["main.py<br/>Multi-Algorithm Training"]
        ZERG["train_defeat_zerglings.py<br/>Zerglings Scenario"]
        CORE["train_mineral_shards.py<br/>Primary Training"]
    end
    
    subgraph "Algorithm Support"
        A2C_ALG["A2C Algorithm"]
        DQN_ALG["DeepQ Networks"]
        DQFD_ALG["DQfD Algorithm"]
        ACKTR_ALG["ACKTR Algorithm"]
    end
    
    subgraph "Environment Configurations"
        MINERAL_ENV["CollectMineralShards<br/>16x16 / 32x32"]
        ZERGLING_ENV["DefeatZerglingsAndBanelings<br/>Default Resolution"]
        VEC_ENV["SubprocVecEnv<br/>Parallel Environments"]
    end
    
    subgraph "Integration Systems"
        NSML_SYS["NSML Integration"]
        TB_LOG["TensorBoard Logging"]
        MODEL_SAVE["Model Checkpointing"]
    end
    
    MAIN --> A2C_ALG
    MAIN --> DQN_ALG
    MAIN --> MINERAL_ENV
    MAIN --> VEC_ENV
    MAIN --> NSML_SYS
    
    ZERG --> DQN_ALG
    ZERG --> DQFD_ALG
    ZERG --> ACKTR_ALG
    ZERG --> ZERGLING_ENV
    
    CORE --> A2C_ALG
    CORE --> DQN_ALG
    CORE --> MINERAL_ENV
    
    A2C_ALG --> TB_LOG
    DQN_ALG --> TB_LOG
    DQFD_ALG --> TB_LOG
    
    MAIN --> MODEL_SAVE
    ZERG --> MODEL_SAVE
    CORE --> MODEL_SAVE
```

Sources: [main.py:1-285](), [train_defeat_zerglings.py:1-174]()

## Script Comparison

| Feature | main.py | train_defeat_zerglings.py |
|---------|---------|---------------------------|
| **Primary Map** | CollectMineralShards | DefeatZerglingsAndBanelings |
| **Algorithms** | deepq, deepq-4way, a2c | deepq, acktr |
| **Screen Resolution** | 16x16 (deepq), 32x32 (deepq-4way) | Default resolution |
| **Parallel Environments** | Yes (A2C via SubprocVecEnv) | No |
| **NSML Integration** | Yes | No |
| **DQfD Support** | No | Yes |
| **Random Learning Rate** | Yes | No |
| **Model Directory** | `/home/nsml/models/` | `./models/` |

Sources: [main.py:37-53](), [main.py:108-191](), [train_defeat_zerglings.py:23-30](), [train_defeat_zerglings.py:74-103]()

## Alternative Main Script Flow

```mermaid
flowchart TD
    START["main.py Execution"] --> FLAGS["Parse Command Flags"]
    FLAGS --> LR_CHECK{"Learning Rate == 0?"}
    
    LR_CHECK -->|Yes| RANDOM_LR["Generate Random LR<br/>0.00001 to 0.001"]
    LR_CHECK -->|No| ALG_SELECT["Algorithm Selection"]
    RANDOM_LR --> ALG_SELECT
    
    ALG_SELECT --> DEEPQ_CHECK{"Algorithm == 'deepq'?"}
    ALG_SELECT --> DEEPQ4_CHECK{"Algorithm == 'deepq-4way'?"}
    ALG_SELECT --> A2C_CHECK{"Algorithm == 'a2c'?"}
    
    DEEPQ_CHECK -->|Yes| DEEPQ_ENV["SC2Env Setup<br/>16x16 resolution<br/>CollectMineralShards"]
    DEEPQ4_CHECK -->|Yes| DEEPQ4_ENV["SC2Env Setup<br/>32x32 resolution<br/>CollectMineralShards"]
    A2C_CHECK -->|Yes| A2C_ENV["SubprocVecEnv Setup<br/>Multiple Agents"]
    
    DEEPQ_ENV --> DEEPQ_MODEL["CNN-to-MLP Model<br/>16 Actions (X,Y coordinates)"]
    DEEPQ4_ENV --> DEEPQ4_MODEL["CNN-to-MLP Model<br/>4 Actions (Directional)"]
    A2C_ENV --> A2C_MODEL["CnnPolicy Model<br/>Actor-Critic"]
    
    DEEPQ_MODEL --> DEEPQ_LEARN["deepq_mineral_shards.learn"]
    DEEPQ4_MODEL --> DEEPQ4_LEARN["deepq_mineral_4way.learn"]
    A2C_MODEL --> A2C_LEARN["a2c.learn"]
    
    DEEPQ_LEARN --> DEEPQ_CB["deepq_callback<br/>Model Saving"]
    DEEPQ4_LEARN --> DEEPQ4_CB["deepq_4way_callback<br/>Model Saving"]
    A2C_LEARN --> A2C_CB["a2c_callback<br/>NSML Integration"]
    
    DEEPQ_CB --> SAVE_MODEL["Save mineral_shards.pkl"]
    DEEPQ4_CB --> SAVE_MODEL
    A2C_CB --> NSML_SAVE["nsml.save()"]
```

Sources: [main.py:62-191](), [main.py:195-283]()

## Defeat Zerglings Training Flow

```mermaid
flowchart TD
    START["train_defeat_zerglings.py"] --> FLAGS["Parse Command Flags"]
    FLAGS --> LOG_SETUP["Setup Logging<br/>TensorBoard or Stdout"]
    
    LOG_SETUP --> ENV_SETUP["SC2Env Setup<br/>DefeatZerglingsAndBanelings<br/>visualize=True"]
    
    ENV_SETUP --> MODEL_CREATE["Create CNN Model<br/>convs=[(32,8,4), (64,4,2), (64,3,1)]<br/>hiddens=[256]<br/>dueling=True"]
    
    MODEL_CREATE --> DQFD_LEARN["dqfd.learn<br/>num_actions=3<br/>buffer_size=100000<br/>prioritized_replay=True"]
    
    DQFD_LEARN --> CALLBACK["deepq_callback<br/>Performance Monitoring"]
    
    CALLBACK --> PERF_CHECK{"Performance > Max?"}
    PERF_CHECK -->|Yes| SAVE_BEST["Save Best Model<br/>models/deepq/zergling_X.pkl"]
    PERF_CHECK -->|No| CONTINUE["Continue Training"]
    
    SAVE_BEST --> DELETE_OLD["Delete Previous Model"]
    DELETE_OLD --> CONTINUE
    CONTINUE --> DQFD_LEARN
    
    DQFD_LEARN --> FINAL_SAVE["Save Final Model<br/>defeat_zerglings.pkl"]
```

Sources: [train_defeat_zerglings.py:39-103](), [train_defeat_zerglings.py:105-137]()

## Configuration Differences

### Environment Configuration

The scripts differ significantly in their environment setup:

**main.py Environment Setup:**
- Uses different screen resolutions based on algorithm: 16x16 for `deepq`, 32x32 for `deepq-4way`
- Supports parallel environments through `SubprocVecEnv` for A2C training
- Configurable step multiplier (`step_mul = 8`)

**train_defeat_zerglings.py Environment Setup:**
- Fixed to DefeatZerglingsAndBanelings map
- Uses visualization by default (`visualize=True`)
- Lower step multiplier (`step_mul = 1`) for more precise control
- Fixed episode length (`steps = 2000`)

Sources: [main.py:108-176](), [train_defeat_zerglings.py:74-78]()

### Algorithm-Specific Parameters

```mermaid
graph LR
    subgraph "main.py Algorithms"
        MAIN_DQN["DeepQ<br/>16 actions<br/>buffer_size=10000<br/>train_freq=4"]
        MAIN_DQN4["DeepQ-4way<br/>4 actions<br/>buffer_size=10000<br/>train_freq=4"]
        MAIN_A2C["A2C<br/>parallel environments<br/>configurable agents"]
    end
    
    subgraph "train_defeat_zerglings.py"
        ZERG_DQN["DQfD<br/>3 actions<br/>buffer_size=100000<br/>train_freq=2"]
        ZERG_ACKTR["ACKTR<br/>supported but not implemented"]
    end
    
    subgraph "Common Parameters"
        GAMMA["gamma=0.99"]
        PRIORITY["prioritized_replay=True"]
        TARGET_UPDATE["target_network_update_freq=1000"]
    end
    
    MAIN_DQN --> GAMMA
    MAIN_DQN4 --> GAMMA
    ZERG_DQN --> GAMMA
    
    MAIN_DQN --> PRIORITY
    MAIN_DQN4 --> PRIORITY
    ZERG_DQN --> PRIORITY
    
    MAIN_DQN --> TARGET_UPDATE
    MAIN_DQN4 --> TARGET_UPDATE
    ZERG_DQN --> TARGET_UPDATE
```

Sources: [main.py:120-134](), [main.py:149-163](), [train_defeat_zerglings.py:86-101]()

### Callback System Differences

Both scripts implement performance-based model saving but with different approaches:

**main.py Callbacks:**
- Separate callbacks for each algorithm (`deepq_callback`, `deepq_4way_callback`, `a2c_callback`)
- Saves models with performance scores in filenames
- A2C callback integrates with NSML for experiment tracking
- Supports dual model saving for coordinate-based DQN (X and Y networks)

**train_defeat_zerglings.py Callbacks:**
- Single callback function with conditional logic
- Creates algorithm-specific directory structure
- Implements file cleanup (removes previous best models)
- Uses ActWrapper for model serialization

Sources: [main.py:195-283](), [train_defeat_zerglings.py:105-170]()

## Integration with Main System

These additional training scripts complement the main training pipeline by providing:

1. **Specialized Scenarios** - Different maps and objectives for diverse training experiences
2. **Algorithm Variations** - Support for DQfD and different DQN variants not available in the main pipeline
3. **Development Flexibility** - Alternative configurations for experimentation and research
4. **Platform Integration** - NSML support for cloud-based training and experiment management

The scripts share common components with the main system including neural network architectures, environment wrappers, and logging infrastructure, ensuring consistency across the training ecosystem.

Sources: [main.py:1-28](), [train_defeat_zerglings.py:1-12]()

---

