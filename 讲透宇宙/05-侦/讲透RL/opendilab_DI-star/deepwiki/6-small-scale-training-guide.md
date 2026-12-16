<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 6 Small-Scale Training Guide · fetched 2026-12-07 -->

# Small-Scale Training Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [data/replays/replay_4.10.0.SC2Replay](data/replays/replay_4.10.0.SC2Replay)
- [docs/guidance_to_small_scale_training.md](docs/guidance_to_small_scale_training.md)

</details>



## Purpose and Scope

This guide provides practical instructions for training DI-star agents on a single machine with limited computational resources. While the DI-star platform is designed to scale to large distributed systems (see [Distributed Training](#7)), this guide focuses on how to achieve reasonable results using modest hardware (single PC with 32GB RAM and 8GB GPU). We'll cover both supervised learning (SL) from replay data and reinforcement learning (RL) through self-play.

## Overview of Small-Scale Training Pipeline

DI-star follows a two-phase training approach similar to AlphaStar:
1. **Supervised Learning (SL)**: Training initial models using human replay data
2. **Reinforcement Learning (RL)**: Refining models through self-play or against built-in bots

The small-scale approach focuses on a single race (Zerg) and uses a limited set of replay data to make the process feasible on consumer hardware.

```mermaid
flowchart TD
    subgraph "Phase 1: Supervised Learning"
        A["Human Replays (Limited Dataset)"] --> B["Replay Decoder"]
        B --> C["Z Data Generation"]
        C --> D["Supervised Learning Training"]
        D --> E["Initial SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        E --> F["RL Training"]
        F --> G["Self-Play"]
        G --> H["League System (Simplified)"]
        H --> I["Opponent Selection"]
        I --> G
        G --> J["Refined RL Model"]
    end
    
    E -- "Evaluate" --> K["Test Against Built-in Bots"]
    J -- "Evaluate" --> K
```

Sources: [docs/guidance_to_small_scale_training.md:19-28](), [docs/guidance_to_small_scale_training.md:31-137](), [docs/guidance_to_small_scale_training.md:187-209]()

## Hardware Requirements

For small-scale training, the following minimum specifications are recommended:

| Component | Minimum Requirement | Recommended |
|-----------|---------------------|-------------|
| RAM | 32GB | 64GB or more |
| GPU | 8GB VRAM (e.g., RTX 3070) | 12GB+ VRAM |
| CPU | 8 cores | 16+ cores |
| Storage | 50GB free space | 100GB+ free space |

Sources: [docs/guidance_to_small_scale_training.md:84-86]()

## Phase 1: Supervised Learning

### Obtaining Replay Data

For small-scale training, you don't need a massive dataset. Approximately 9,000 Zerg-vs-Zerg replays (about 276MB) are sufficient.

```bash
# Download the replays from the provided link or use your own collection
# Place them in a directory that you'll reference in the training command
```

#### Setting Up StarCraft II Client Versions

Each replay requires a specific SC2 client version. The system uses environment variables to locate different SC2 versions:

```bash
# On Linux (versions 3.16 - 4.10 are supported)
export SC2PATH4_8_3=</your/4.8.3/path/of/StarCraft II>
export SC2PATH4_8_4=</your/4.8.4/path/of/StarCraft II>

# On Windows (version 4.10.0 and newer)
# Double click the replays and the system will download the required version
```

Sources: [docs/guidance_to_small_scale_training.md:32-55]()

### Configuration

The supervised learning configuration is controlled by several YAML files, with the main entry point being `sl_user_config.yaml`:

```mermaid
flowchart TD
    A["sl_user_config.yaml<br>(Main Configuration)"] --> B["actor_critic_default_config.yaml<br>(Model Configuration)"]
    A --> C["base_learner_default_config.yaml<br>(Learner Configuration)"]
    A -- "overrides" --> B
    A -- "overrides" --> C
```

Key configuration parameters:

| Parameter | Description | Default | Recommendation |
|-----------|-------------|---------|---------------|
| `experiment_name` | Name for logs and checkpoints | `sl_train` | Any descriptive name |
| `trajectory_length` | Length of sequences for LSTM training | 32 | 32-64 (higher if RAM allows) |
| `batch_size` | Number of trajectories per update | 2 | 2-4 (higher if RAM allows) |
| `num_workers` | Workers for decoding replay data | 4 | At least batch_size |
| `load_path` | Path to resume from checkpoint | `''` (disabled) | Path to checkpoint if resuming |

Sources: [docs/guidance_to_small_scale_training.md:58-86]()

### Training Process

To start supervised training:

```bash
python -m distar.bin.sl_train --data <abs/path/of/replay/paths>
```

This command will:
1. Process the replay data
2. Train the model according to the configuration
3. Generate output files in the experiment directory

The training progress can be monitored via TensorBoard logs located in the `default_tb_logger` directory.

#### Remote Mode

For slightly larger setups that still fit on a single machine but benefit from process separation:

```bash
python -m distar.bin.sl_train --type coordinator
python -m distar.bin.sl_train --type learner --remote
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [docs/guidance_to_small_scale_training.md:90-110]()

### Evaluating the Supervised Model

While loss and accuracy are tracked during training, the true measure of agent performance is gameplay. To evaluate the model:

```bash
python -m distar.bin.play --game_type agent_vs_bot --model1 <abs/path/of/checkpoint/paths> --model2 bot3
```

This command pits your model against the level-3 built-in StarCraft II bot.

#### Generating Strategy Files

The system uses statistical strategy information ("Z data") to guide the agent's play:

```bash
python -m distar.bin.gen_z --data <replay path> --name <output file name> --num_workers <number of workers>
```

This generates strategy files in the `distar/agent/default/lib` directory.

Sources: [docs/guidance_to_small_scale_training.md:112-136]()

### Tips for SL Training

1. **Learning Rate Warm-up**: Use learning rate warm-up to avoid local minima during early training.
2. **Temperature Setting**: Use temperature 1.0 for initial evaluation, 0.8 after fine-tuning.
3. **Resource Allocation**: If you have more resources, increase both batch_size and trajectory_length for better performance.

Sources: [docs/guidance_to_small_scale_training.md:170-176](), [docs/guidance_to_small_scale_training.md:137-169]()

## Phase 2: Reinforcement Learning

After obtaining a decent supervised model, you can improve it through reinforcement learning.

### Key Components

```mermaid
graph TD
    subgraph "RL System Components"
        A["League"] -- "Distributes jobs" --> B["Actor"]
        A -- "Sends reset flags" --> C["Learner"]
        B -- "Game results" --> A
        B -- "Trajectories" --> D["Coordinator"]
        D -- "Data" --> C
        C -- "Model updates" --> D
        D -- "Updates" --> B
    end
    
    E["SL Model"] -- "Initial model" --> C
    F["Historical Models"] -- "Stored in" --> A
```

| Component | Role | Script to Run |
|-----------|------|--------------|
| League | Central controller that manages players, distributes jobs, and tracks statistics | First |
| Coordinator | Handles efficient data transfer between components | Second |
| Learner | Updates model weights based on trajectories | Third |
| Actor | Runs games between players and collects trajectories | Fourth |

Sources: [docs/guidance_to_small_scale_training.md:190-208]()

### Configuration

The main configuration file for RL is `rl_user_config.yaml`. Key parameters include:

| Parameter | Description | Notes |
|-----------|-------------|-------|
| `common.experiment_name` | Name of the experiment | Default: `rl_train` |
| `league.resume_path` | Path to resume training | For continuing previous experiments |
| `league.active_players` | List of players to actively train | Length determines number of learners |
| `league.historical_players` | Fixed players (from SL or prior RL) | Used as opponents |
| `actor.env_num` | Number of parallel SC2 environments | Higher is better, limited by CPU |
| `actor.gpu_batch_inference` | Whether to use GPU for inference | Default: `False` (CPU) |

Sources: [docs/guidance_to_small_scale_training.md:211-233]()

### Training Process

Start RL training by running the following commands in separate terminal windows:

```bash
python -m distar.bin.rl_train --type league --task selfplay
python -m distar.bin.rl_train --type coordinator
python -m distar.bin.rl_train --type learner
python -m distar.bin.rl_train --type actor
```

For multiple active players (e.g., MP0 and MP1), run multiple learners:

```bash
python -m distar.bin.rl_train --type learner --player_id MP0
python -m distar.bin.rl_train --type learner --player_id MP1
```

Sources: [docs/guidance_to_small_scale_training.md:234-254]()

### Tips for RL Training

1. **Value Pretraining**: Initially fix the policy model and only train the value network to prevent policy from updating in wrong directions.

2. **Map Reduction**: Start with more maps for diversity, then reduce the number to focus training.

3. **Active Player Management**: If using multiple active players, consider periodic resets to supervised or historical checkpoints to maintain diversity.

Sources: [docs/guidance_to_small_scale_training.md:270-277]()

## Modifications from AlphaStar

DI-star's small-scale implementation includes several modifications to make it feasible on limited hardware:

### Supervised Learning Modifications

- Keeping spatial features at original map size for more precise building placement
- Adding effects like corrosive bile to spatial features
- Simplified feature sets to reduce complexity
- Boolean vectors for unit types and order types
- Optimizations for Zerg-specific play patterns

### Reinforcement Learning Modifications

- Critical information extraction instead of full opponent observation
- Modified player roles in league training
- Strategic reset of exploiter agents to historical checkpoints

Sources: [docs/guidance_to_small_scale_training.md:144-168](), [docs/guidance_to_small_scale_training.md:261-267]()

## Experimental Results

The repository includes experimental results showing:

1. **Supervised Learning**: Larger batch size × trajectory length significantly improves training efficiency.

2. **Reinforcement Learning**: Increasing the number of environments in actor components improves sample efficiency.

These results suggest that even with limited resources, you can achieve reasonable performance by optimizing these key parameters.

Sources: [docs/guidance_to_small_scale_training.md:136-141](), [docs/guidance_to_small_scale_training.md:255-259]()

## Directory Structure

After running training, the following directories are created:

### Supervised Learning
- `checkpoint/`: Contains model checkpoints
- `sl_user_config.yaml`: Backup of training config
- `default_tb_logger/`: TensorBoard logs (loss/accuracy/lr)
- `default_logger.txt`: Learner log

### Reinforcement Learning
- `actor_log/`: Actor logs
- `league_models/`: League model backups
- `league_resume/`: League state for resuming
- `config/`: Config backups
- `log/`: League logs
- `tb_log/`: TensorBoard logs for league
- `default_tb_logger/`: TensorBoard logs for learner
- `default_logger.txt`: Learner logs
- `MP*/`: Logs for specific player learners
- `tmp/successive_model/`: Backup of successive models

Sources: [docs/guidance_to_small_scale_training.md:94-99](), [docs/guidance_to_small_scale_training.md:243-254]()

---

