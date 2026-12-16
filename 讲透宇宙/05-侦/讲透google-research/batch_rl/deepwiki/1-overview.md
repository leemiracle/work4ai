<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level introduction to the `batch_rl` repository, its purpose for offline reinforcement learning research, and the DQN Replay Dataset. For detailed instructions on installation and running experiments, see [Getting Started](#2). For in-depth documentation on specific subsystems, refer to sections [3](#3) through [10](#10).

## Purpose and Scope

The `batch_rl` repository is an open-source implementation for training reinforcement learning agents in an **offline setting** (also known as **batch RL**), where agents learn exclusively from pre-collected datasets without any new environment interaction during training. This codebase accompanies the ICML 2020 paper "An Optimistic Perspective on Offline Reinforcement Learning" and is built on top of the [Dopamine](https://github.com/google/dopamine) framework.

The repository provides:
1. **DQN Replay Dataset** - A public dataset containing ~50 million experience tuples per game across 60 Atari 2600 games
2. **Data Collection Infrastructure** - Tools for generating new replay datasets using logged agents
3. **Offline Training Framework** - Agents and runners for training on fixed replay buffers
4. **Online Training Baseline** - Traditional online RL implementations for comparison

**Sources:** [README.md:1-15]()

## What is Offline Reinforcement Learning?

In traditional reinforcement learning, agents continuously interact with an environment, collecting new experiences and updating their policies in an online fashion. In contrast, **offline RL** (or **batch RL**) trains agents on a fixed dataset of pre-collected experiences without any additional environment interaction during training.

This approach enables:
- **Reproducibility** - All agents train on identical datasets
- **Safety** - No risk of exploration in real-world systems during training
- **Sample Efficiency Research** - Analysis of how agents learn from fixed data distributions
- **Benchmarking** - Standardized evaluation across different algorithms

The offline RL setting presents unique challenges, including distribution shift and overestimation bias, which this repository addresses through various algorithmic approaches.

**Sources:** [README.md:10-14]()

## Repository Operational Modes

The `batch_rl` codebase supports three distinct operational pipelines, each with its own entry point and purpose:

| Mode | Entry Point | Purpose | Key Components |
|------|-------------|---------|----------------|
| **Data Collection** | `batch_rl/baselines/train.py` | Generate replay datasets by running logged agents | `LoggedDQNAgent`, `LoggedQuantileAgent`, `OutOfGraphLoggedReplayBuffer` |
| **Offline Training** | `batch_rl/fixed_replay/train.py` | Train agents on fixed, pre-collected datasets | `FixedReplayDQNAgent`, `FixedReplayRainbowAgent`, `FixedReplayBuffer` |
| **Online Training** | `batch_rl/online/train.py` | Standard online RL with live environment interaction | Standard Dopamine agents, `OutOfGraphReplayBuffer` |

The data collection mode produces the datasets that the offline training mode consumes, creating a complete pipeline from data generation to batch RL training.

**Sources:** [README.md:69-74](), [README.md:173-205]()

## System Architecture Overview

The following diagram illustrates how the three operational modes relate to each other and to the shared infrastructure:

```mermaid
graph TB
    subgraph DataCollection["Data Collection Phase"]
        BT["baselines/train.py"]
        LA["LoggedDQNAgent<br/>LoggedQuantileAgent"]
        LRB["OutOfGraphLoggedReplayBuffer<br/>OutOfGraphLoggedPrioritizedReplayBuffer"]
        
        BT -->|"creates"| LA
        LA -->|"writes to"| LRB
        LRB -->|"saves periodically"| DS[("DQN Replay Dataset<br/>gs://atari-replay-datasets<br/>~50M transitions per game")]
    end
    
    subgraph OfflineTraining["Offline Training Phase"]
        FT["fixed_replay/train.py"]
        FA["FixedReplayDQNAgent<br/>FixedReplayRainbowAgent<br/>FixedReplayMultiHeadDQNAgent<br/>FixedReplayQuantileAgent"]
        FRB["FixedReplayBuffer"]
        
        DS -->|"loads from"| FRB
        FRB -->|"provides data to"| FA
        FT -->|"creates"| FA
        FA -->|"samples from"| FRB
    end
    
    subgraph OnlineTraining["Online Training Phase"]
        OT["online/train.py"]
        OA["DQNAgent<br/>C51Agent<br/>QuantileAgent<br/>RainbowAgent"]
        ORB["OutOfGraphReplayBuffer"]
        
        OT -->|"creates"| OA
        OA -->|"uses"| ORB
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        ENV["atari_lib.create_atari_environment"]
        NET["atari_helpers.py<br/>NatureDQNNetwork<br/>MultiHeadQNetwork<br/>QuantileNetwork"]
        GIN["Gin Configuration System<br/>.gin config files"]
        
        LA -.->|"uses"| NET
        FA -.->|"uses"| NET
        OA -.->|"uses"| NET
        
        BT -.->|"creates"| ENV
        OT -.->|"creates"| ENV
        
        GIN -.->|"configures"| BT
        GIN -.->|"configures"| FT
        GIN -.->|"configures"| OT
    end
```

**Diagram: High-Level System Architecture and Operational Modes**

**Sources:** [README.md:10-15](), [README.md:69-74](), [README.md:173-205]()

## The DQN Replay Dataset

The **DQN Replay Dataset** is a public collection of logged experiences from DQN agents trained on 60 Atari 2600 games. This dataset forms the foundation for offline RL research using this codebase.

### Dataset Characteristics

| Property | Value |
|----------|-------|
| **Games** | 60 Atari 2600 titles |
| **Frames per Game** | 200 million (training duration) |
| **Experience Tuples** | ~50 million per game |
| **Tuple Format** | (observation, action, reward, next_observation) |
| **Frame Skipping** | 4 (action repeated for 4 consecutive frames) |
| **Sticky Actions** | 25% probability of repeating previous action |
| **Storage Location** | `gs://atari-replay-datasets/dqn` |
| **Size** | Multiple gigabytes per game |

### Collection Protocol

The dataset was generated using the following protocol:

1. Train a standard [Nature DQN](https://www.nature.com/articles/nature14236) agent on each Atari game
2. Enable sticky actions with 25% stickiness parameter
3. Log all experience tuples during 200 million frames of training
4. Store experiences in replay buffer format compatible with `FixedReplayBuffer`

**Sources:** [README.md:42-74]()

### Accessing the Dataset

The dataset is publicly available via Google Cloud Storage and can be downloaded using `gsutil`:

```bash
# Download entire dataset
gsutil -m cp -R gs://atari-replay-datasets/dqn ./

# Download specific game (e.g., Pong)
gsutil -m cp -R gs://atari-replay-datasets/dqn/Pong ./
```

For complete access instructions and usage guidelines, see [DQN Replay Dataset](#4).

**Sources:** [README.md:50-66]()

### Important ROM Version Compatibility

The dataset was generated using legacy Atari ROMs from `atari-py<=0.2.5`. To avoid train/evaluation mismatches, you must:

- Use `atari-py<=0.2.5` and `gym<=0.19.0`, OR
- Manually configure `ale-py` to use the legacy ROM versions

For detailed compatibility information, see [Advanced Topics](#10).

**Sources:** [README.md:23-34]()

## Key Code Entry Points

The following diagram maps high-level operations to specific code entities and file paths:

```mermaid
graph LR
    subgraph Operations["User Operations"]
        DC["Collect New<br/>Replay Data"]
        OT["Train Offline<br/>on Fixed Data"]
        ON["Train Online<br/>with Environment"]
        TEST["Run Tests"]
    end
    
    subgraph EntryPoints["Entry Point Files"]
        DC --> BTP["batch_rl/baselines/train.py<br/>create_agent()"]
        OT --> FTP["batch_rl/fixed_replay/train.py<br/>create_agent()"]
        ON --> ONT["batch_rl/online/train.py<br/>create_agent()"]
        TEST --> TESTS["batch_rl/tests/"]
    end
    
    subgraph Configs["Configuration Files"]
        BTP -.->|"loads"| BCF["baselines/configs/<br/>dqn.gin, quantile.gin"]
        FTP -.->|"loads"| FCF["fixed_replay/configs/<br/>dqn.gin, rem.gin, rainbow.gin"]
        ONT -.->|"loads"| OCF["online/configs/<br/>dqn.gin, c51.gin, rem.gin"]
    end
    
    subgraph Agents["Agent Implementations"]
        BTP --> LA["baselines/agents/<br/>logged_dqn_agent.py<br/>logged_quantile_agent.py"]
        FTP --> FA["fixed_replay/agents/<br/>fixed_replay_dqn_agent.py<br/>fixed_replay_rainbow_agent.py"]
        ONT --> OA["Dopamine agents<br/>+ REM variants"]
    end
    
    subgraph Buffers["Replay Buffer Implementations"]
        LA --> LB["logged_replay_buffer.py<br/>logged_prioritized_replay_buffer.py"]
        FA --> FB["fixed_replay_buffer.py"]
        OA --> OB["Dopamine buffers"]
    end
```

**Diagram: Code Entry Points and Component Relationships**

**Sources:** [README.md:69-74](), [README.md:156-171](), [README.md:173-205]()

## Training Command Examples

### Data Collection

```bash
python -um batch_rl.baselines.train \
  --base_dir=/tmp/logged_agent \
  --gin_files='batch_rl/baselines/configs/dqn.gin' \
  --gin_bindings='atari_lib.create_atari_environment.game_name="Pong"'
```

This creates logged replay data in `$base_dir/replay_logs/`.

### Offline Training

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin'
```

This trains a `FixedReplayDQNAgent` on pre-collected data.

### Online Training

```bash
python -um batch_rl.online.train \
  --base_dir=/tmp/online_rl \
  --gin_files='batch_rl/online/configs/dqn.gin' \
  --gin_bindings='atari_lib.create_atari_environment.game_name="Pong"'
```

This runs standard online RL with environment interaction.

For complete training instructions, see [Core Systems Architecture](#3) and its subsections.

**Sources:** [README.md:173-205]()

## Framework Dependencies

The `batch_rl` repository is built on top of several key frameworks and libraries:

```mermaid
graph TB
    BATCHRL["batch_rl Repository"]
    
    BATCHRL -->|"extends"| DOP["Google Dopamine Framework<br/>dopamine.discrete_domains"]
    BATCHRL -->|"uses"| TF["TensorFlow 1.x<br/>tensorflow.compat.v1"]
    BATCHRL -->|"uses"| GIN["Gin Configuration<br/>gin-config"]
    
    DOP -->|"provides"| AGENTS["Base Agent Classes<br/>DQNAgent, RainbowAgent"]
    DOP -->|"provides"| RUNNERS["Runner Infrastructure<br/>run_experiment.py"]
    DOP -->|"uses"| ALE["Atari Learning Environment<br/>atari-py or ale-py"]
    DOP -->|"uses"| GYM["OpenAI Gym<br/>gym"]
    
    ALE -->|"provides"| ROMS["Atari 2600 ROMs<br/>60 games"]
```

**Diagram: Framework and Library Dependencies**

### Core Dependencies

| Dependency | Version Constraint | Purpose |
|------------|-------------------|---------|
| `tensorflow-gpu` | >=1.13 | Neural network training and inference |
| `dopamine-rl` | Latest from git | Base RL framework and agent implementations |
| `gin-config` | - | Declarative configuration management |
| `atari-py` | <=0.2.5 | Atari 2600 emulator (legacy ROMs) |
| `gym` | <=0.19.0 | Environment interface |
| `absl-py` | - | Command-line flag parsing |
| `opencv-python` | - | Image processing |
| `numpy` | - | Numerical operations |

**Note:** Python version 3.7.9 or earlier is recommended for compatibility.

For installation instructions, see [Getting Started](#2).

**Sources:** [README.md:109-139](), [README.md:212-224]()

## Research Context and Applications

This codebase has been used in numerous offline RL research publications. The DQN Replay Dataset has become a standard benchmark for evaluating batch RL algorithms. Key research areas enabled by this repository include:

- **Conservative Q-Learning** - Learning policies that avoid overestimation
- **Representation Learning** - Pretraining representations from offline data
- **Model-Based Offline RL** - Planning with learned models from fixed datasets
- **Multi-Task Learning** - Training across multiple games simultaneously
- **Sequence Modeling** - Decision Transformers and related approaches

For a complete list of publications using this dataset, see [README.md:76-89]().

**Sources:** [README.md:76-89](), [README.md:100-107]()

## Navigation to Subsystems

This overview provides a high-level understanding of the `batch_rl` repository. For detailed information on specific subsystems:

- **Installation and Quick Start** - [Getting Started](#2)
- **Data Collection Details** - [Data Collection Pipeline](#3.1)
- **Offline Training Details** - [Offline Training Pipeline](#3.2)
- **Dataset Documentation** - [DQN Replay Dataset](#4)
- **Replay Buffer Implementation** - [Replay Buffer Infrastructure](#5)
- **Agent Implementations** - [Agent Implementations](#6)
- **Network Architectures** - [Network Architectures](#7)
- **Configuration System** - [Configuration System](#8)
- **Testing and Debugging** - [Testing and Validation](#9)
- **Advanced Topics** - [Advanced Topics](#10)

**Sources:** All sections referenced in table of contents

---

