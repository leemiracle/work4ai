<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 3 Training Pipeline · fetched 2026-12-07 -->

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [data/replays/replay_4.10.0.SC2Replay](data/replays/replay_4.10.0.SC2Replay)
- [docs/guidance_to_small_scale_training.md](docs/guidance_to_small_scale_training.md)

</details>



The DI-star training pipeline provides a comprehensive framework for developing StarCraft II AI agents. It follows a two-phase approach: first training a model using Supervised Learning (SL) from human replay data, then improving this model with Reinforcement Learning (RL) through self-play or against built-in bots. This page gives an overview of the entire training process, while detailed information on specific components can be found in their respective wiki pages: [Supervised Learning (SL)](#3.1), [Reinforcement Learning (RL)](#3.2), and [Z Data Generation](#3.3).

## Training Pipeline Overview

```mermaid
flowchart LR
    subgraph "Phase 1: Supervised Learning"
        A["Human Replays"] --> B["Replay Decoder"]
        B --> C["Z Data Generation"]
        C --> D["SL Training"]
        D --> E["SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        E --> F["RL Training"]
        F --> G["Self-Play"]
        G --> H["League System"]
        H --> I["Opponents Selection"]
        I --> G
        G --> J["RL Model"]
        J --> F
    end
    
    E -- "Evaluate" --> K["Test Against Bots"]
    J -- "Evaluate" --> K
```

Sources: [README.md:125-126](), [docs/guidance_to_small_scale_training.md:11-28]()

The training pipeline begins with supervised learning from human replays, followed by reinforcement learning to further improve the agent's performance. This approach balances learning from human expertise and discovering novel strategies through self-play.

## System Architecture

```mermaid
graph TD
    subgraph "Distributed Training System"
        A["Coordinator"] --- B["Learner"]
        A --- C["Actor"]
        A --- D["League Manager"]
        
        C -- "Trajectories" --> A
        A -- "Trajectories" --> B
        B -- "Model Updates" --> A
        A -- "Model Updates" --> C
        D -- "Opponent Selection" --> A
    end
    
    subgraph "Data Sources"
        E["Human Replays"] --> F["Replay Decoder"]
        F --> G["Training Data"]
        G --> B
    end
    
    subgraph "Evaluation"
        H["Built-in Bots"] --> I["Evaluation System"]
        J["Trained Models"] --> I
    end
```

Sources: [docs/guidance_to_small_scale_training.md:191-208](), [README.md:174-183]()

The training system consists of several key components that work together to process data, train models, and evaluate performance. The coordinator orchestrates communication between components, while the league manager handles opponent selection for reinforcement learning.

## Phase 1: Supervised Learning

Supervised Learning (SL) is the first phase of the training pipeline, which trains a model from human replays to learn basic strategies and mechanics. The trained model serves as the foundation for subsequent reinforcement learning.

### Supervised Learning Process

```mermaid
flowchart TD
    A["Human Replays"] --> B["Replay Actor"]
    B["Replay Actor"] --> C["Replay Decoding"]
    C --> D["Extract Game States\nand Actions"]
    D --> E["Coordinator"]
    E --> F["Learner"]
    F --> G["Model Training"]
    G --> H["Trained SL Model"]
    H --> I["Model Evaluation"]
    I --> J["Test Against\nBuilt-in Bots"]
```

Sources: [docs/guidance_to_small_scale_training.md:31-136](), [README.md:127-139]()

The SL training process involves:

1. **Replay Collection**: Gathering human replay data for training
2. **Replay Decoding**: Extracting game states and actions from replays
3. **Model Training**: Learning to predict human actions from game states
4. **Model Evaluation**: Testing the trained model against built-in bots

For detailed information on the SL process, see [Supervised Learning (SL)](#3.1).

### Key Components in SL Training

| Component | Purpose |
|-----------|---------|
| Replay Actor | Processes replay files and extracts training data |
| Coordinator | Orchestrates communication between components |
| Learner | Updates model parameters based on training data |
| Z Data Generator | Extracts strategic information from replays |

Sources: [README.md:134-139](), [docs/guidance_to_small_scale_training.md:127-136]()

The SL training can run in either integrated mode (single command) or remote mode (separate processes), with the latter being more efficient for large-scale training.

#### Integrated Mode
```
python -m distar.bin.sl_train --data <path>
```

#### Remote Mode
```
python -m distar.bin.sl_train --type coordinator
python -m distar.bin.sl_train --type learner --remote
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [README.md:134-139]()

## Phase 2: Reinforcement Learning

Reinforcement Learning (RL) is the second phase of the training pipeline, which refines the SL model through self-play or against built-in bots. This phase allows the agent to discover novel strategies and improve beyond human demonstrations.

### Reinforcement Learning Process

```mermaid
flowchart TD
    A["SL Model"] --> B["RL Training"]
    B --> C["League System"]
    C --> D["Self-Play"]
    C --> E["Play Against Bots"]
    
    D --> F["Game Results"]
    E --> F
    
    F --> G["Update League"]
    G --> C
    
    D --> H["Generate Trajectories"]
    E --> H
    
    H --> I["Coordinator"]
    I --> J["Learner"]
    J --> K["Update Model"]
    K --> L["New Model Checkpoint"]
    
    L --> M["Actor"]
    M --> D
    M --> E
```

Sources: [docs/guidance_to_small_scale_training.md:188-255](), [README.md:161-183]()

The RL training process involves:

1. **Initialize with SL Model**: Starting with the model trained on human replays
2. **League System**: Managing a population of agents for diverse training
3. **Self-Play or Bot Play**: Generating game experiences through play
4. **Model Updates**: Improving the model based on game outcomes

For detailed information on the RL process, see [Reinforcement Learning (RL)](#3.2).

### Key Components in RL Training

| Component | Purpose |
|-----------|---------|
| League | Manages player population and matches |
| Coordinator | Handles communication between components |
| Learner | Updates model parameters based on game experiences |
| Actor | Plays games and generates training data |

Sources: [docs/guidance_to_small_scale_training.md:191-208]()

The RL training also supports both integrated and remote modes:

#### Training against bots
```
python -m distar.bin.rl_train
```

#### Training with self-play
```
python -m distar.bin.rl_train --task selfplay
```

#### Remote mode
```
python -m distar.bin.rl_train --type league --task selfplay
python -m distar.bin.rl_train --type coordinator
python -m distar.bin.rl_train --type learner
python -m distar.bin.rl_train --type actor
```

Sources: [README.md:164-183]()

## Z Data Generation

Z data represents strategic information extracted from replays, such as build orders and unit compositions. It helps guide the agent's behavior during training and evaluation. For more details, see [Z Data Generation](#3.3).

```mermaid
flowchart LR
    A["Human Replays"] --> B["Z Data Generator"]
    B --> C["Extract Winning\nPlayer Data"]
    C --> D["Building Orders"]
    C --> E["Unit Compositions"]
    C --> F["Upgrade Timings"]
    D --> G["Z Data JSON Files"]
    E --> G
    F --> G
    G --> H["Agent Strategic Guidance"]
```

Sources: [docs/guidance_to_small_scale_training.md:127-136]()

Z data is generated using the following command:
```
python -m distar.bin.gen_z --data <replay path> --name <output file name> --num_workers <number of workers>
```

The output file will be saved at `distar/agent/default/lib`.

## Small-Scale vs. Large-Scale Training

The DI-star framework supports both small-scale training (on a single machine) and large-scale distributed training (across multiple machines).

### Small-Scale Training

| Resource | Recommendation |
|----------|----------------|
| RAM | 32GB |
| GPU | 8GB VRAM (e.g., 3070) |
| Batch size | 2 |
| Trajectory length | 32 |

Sources: [docs/guidance_to_small_scale_training.md:70-86]()

### Large-Scale Training

#### Supervised Learning
- 56 Nvidia A100 GPUs for learner
- 1792 CPU cores for replay actor
- Batch size: 336
- Trajectory length: 64
- Training time: ~2 days (165k iterations)

#### Reinforcement Learning
- 128 Nvidia A100 GPUs (32 per learner)
- ~10,000 CPU cores for 300 actors
- Batch size: 192 per learner
- Trajectory length: 64
- Training time: ~2 months (2200k iterations)

Sources: [docs/guidance_to_small_scale_training.md:177-186](), [docs/guidance_to_small_scale_training.md:279-285]()

## Configuration System

Both SL and RL training phases use YAML configuration files to control training parameters.

### SL Configuration Files
- Model: `distar/agent/default/model/actor_critic_default_config.yaml`
- Learner: `distar/ctools/worker/learner/base_learner_default_config.yaml`
- Entry: `distar/bin/sl_user_config.yaml`

### RL Configuration Files
- Entry: `distar/bin/rl_user_config.yaml`

Sources: [docs/guidance_to_small_scale_training.md:58-86](), [docs/guidance_to_small_scale_training.md:210-234]()

### Key Configuration Parameters

#### For SL Training
- `experiment_name`: Name of the experiment
- `trajectory_length`: Length of LSTM sequences
- `batch_size`: Number of trajectories per batch
- `num_workers`: Workers for data processing
- `replay_actor_num_workers`: Workers for replay decoding in remote mode
- `load_path`: Path to resume training from a previous checkpoint

#### For RL Training
- `common.experiment_name`: Name of the experiment
- `league.resume_path`: Path to resume a previous experiment
- `league.active_players`: Configuration for active players
- `league.historical_players`: Configuration for historical players
- `actor.env_num`: Number of environments to run in parallel
- `actor.gpu_batch_inference`: Whether to use GPU for model inference

Sources: [docs/guidance_to_small_scale_training.md:70-86](), [docs/guidance_to_small_scale_training.md:210-234]()

## Evaluation System

Both SL and RL models are evaluated by playing against built-in StarCraft II bots:

```
python -m distar.bin.play --game_type agent_vs_bot --model1 <model_path> --model2 bot3
```

This runs a game between the trained agent and a level-3 built-in bot, which helps assess the agent's performance.

Sources: [docs/guidance_to_small_scale_training.md:112-126]()

For distributed evaluations, the system can also be configured to run multiple evaluation games in parallel using different actors.

---

