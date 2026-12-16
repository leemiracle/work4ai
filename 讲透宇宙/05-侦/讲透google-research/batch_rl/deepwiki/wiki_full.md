# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [batch_rl/tests/atari_init_test.py](batch_rl/tests/atari_init_test.py)

</details>



This guide provides step-by-step instructions for installing the batch_rl codebase, verifying the installation, and running your first offline reinforcement learning experiment. By the end of this guide, you will have trained a Fixed Replay DQN agent on pre-collected data from the DQN Replay Dataset.

For information about the structure and access patterns of the DQN Replay Dataset itself, see [DQN Replay Dataset](#4). For detailed information about the three operational modes (data collection, offline training, online training), see [Core Systems Architecture](#3).

---

## Prerequisites and System Requirements

### Required Dependencies

The batch_rl codebase requires the following core dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `tensorflow-gpu` or `tensorflow` | ≥1.13 | Core computation framework (TensorFlow 1.x) |
| `dopamine-rl` | Latest from GitHub | Base RL framework providing agents and runners |
| `gym` | ≤0.19.0 | OpenAI Gym interface for Atari environments |
| `atari-py` | ≤0.2.5 | Legacy Atari ROM interface (see ROM compatibility note) |
| `gin-config` | Latest | Declarative configuration framework |
| `absl-py` | Latest | Command-line flag parsing and logging |
| `opencv-python` | Latest | Image processing utilities |
| `numpy` | Latest | Numerical computation |

### System Requirements

- **Operating System**: Ubuntu 16+ (tested), Mac OS X (supported)
- **Python Version**: ≤3.7.9 (verified to work)
- **GPU**: Optional but recommended for training speed. Use `tensorflow-gpu` if available.
- **Disk Space**: Minimum 10GB per game for DQN Replay Dataset storage

### Critical: Atari ROM Version Compatibility

**Important**: The DQN Replay Dataset was generated using legacy Atari ROMs from `atari-py<=0.2.5`. Using mismatched ROM versions will cause train/evaluation discrepancies.

```mermaid
graph LR
    subgraph "Compatible Configuration"
        AP25["atari-py<=0.2.5"]
        G19["gym<=0.19.0"]
        LR["Legacy ROMs"]
        AP25 -->|"provides"| LR
        G19 -->|"supports"| AP25
    end
    
    subgraph "Incompatible Configuration"
        AP26["atari-py>=0.2.6"]
        ALE["ale-py"]
        NR["New ROMs"]
        AP26 -->|"provides"| NR
        ALE -->|"provides"| NR
    end
    
    LR -->|"matches dataset"| DS["DQN Replay Dataset<br/>gs://atari-replay-datasets"]
    NR -.->|"MISMATCH"| DS
    
    style DS fill:#f9f9f9
    style LR fill:#f9f9f9
    style NR fill:#f9f9f9
```

**Workaround for newer ale-py**: If you must use recent versions of `ale-py` and `gym`, manually download legacy ROMs from [atari-py==0.2.5](https://github.com/openai/atari-py/tree/0.2.5/atari_py/atari_roms) and override the ROM paths:

```python
import ale_py.roms
ale_py.roms.Breakout = '/path/to/legacy/breakout.bin'
```

**Warning**: This workaround is not officially supported and may break in future `ale-py` versions.

**Sources**: [README.md:23-34]()

---

## Installation

### Step 1: Install System Dependencies

**Ubuntu**:
```bash
sudo apt-get update && sudo apt-get install cmake zlib1g-dev
```

**Mac OS X**:
```bash
brew install cmake zlib
```

**Sources**: [README.md:123-139]()

### Step 2: Install Python Dependencies

For systems **with GPU** support:
```bash
pip install absl-py atari-py gin-config gym opencv-python tensorflow-gpu
```

For systems **without GPU** support:
```bash
pip install absl-py atari-py gin-config gym opencv-python tensorflow
```

### Step 3: Install Dopamine Framework

```bash
pip install git+https://github.com/google/dopamine.git
```

### Step 4: Clone batch_rl Repository

```bash
git clone https://github.com/google-research/batch_rl.git
cd batch_rl
```

### Installation Flow

```mermaid
graph TB
    START["Installation Start"]
    
    START --> SYS["Install System Libraries<br/>cmake, zlib"]
    SYS --> PY["Install Python Dependencies<br/>tensorflow, gym, atari-py, etc."]
    PY --> DOP["Install Dopamine<br/>pip install git+...dopamine"]
    DOP --> CLONE["Clone batch_rl<br/>git clone ..."]
    CLONE --> VERIFY["Verification Tests"]
    
    VERIFY -->|"Pass"| READY["Ready for Experiments"]
    VERIFY -->|"Fail"| DEBUG["Debug Installation"]
    DEBUG --> VERIFY
```

**Sources**: [README.md:109-139]()

---

## Verification

### Basic Installation Test

Verify that the Atari environment initializes correctly:

```bash
cd batch_rl
python -um batch_rl.tests.atari_init_test
```

This test:
- Creates a temporary base directory
- Loads the DQN configuration from `batch_rl/baselines/configs/dqn.gin`
- Initializes an Atari environment
- Creates a DQN agent
- Exits without running iterations (configured via `Runner.num_iterations=0`)

**Expected Output**: Test passes with no errors, temporary directory is cleaned up.

**Sources**: [batch_rl/tests/atari_init_test.py:1-54](), [README.md:147-153]()

### Fixed Replay Buffer Test

To verify offline training capabilities, test the `FixedReplayRunner` with actual replay data.

#### Step 1: Download Sample Data

Download the Pong replay dataset to a local directory:

```bash
export DATA_DIR="/path/to/data"
mkdir -p $DATA_DIR/Pong
gsutil -m cp -R gs://atari-replay-datasets/dqn/Pong/1 $DATA_DIR/Pong
```

This downloads approximately ~50M experience tuples for the Pong game.

#### Step 2: Run Fixed Replay Test

```bash
cd batch_rl
python -um batch_rl.tests.fixed_replay_runner_test \
  --replay_dir=$DATA_DIR/Pong/1
```

This test:
- Loads replay data from `$DATA_DIR/Pong/1/replay_logs`
- Creates a `FixedReplayDQNAgent`
- Runs a short training iteration
- Validates that the agent can sample from fixed replay buffers

**Expected Output**: Test passes, confirming that replay data loads correctly and the agent can train.

**Sources**: [README.md:155-171]()

---

## Your First Experiment

This section demonstrates how to train an offline RL agent using the Fixed Replay training pipeline.

### Training Pipeline Components

```mermaid
graph TB
    subgraph "Command Line Interface"
        CMD["python -um batch_rl.fixed_replay.train"]
        FLAGS["Command Flags<br/>--base_dir<br/>--replay_dir<br/>--agent_name<br/>--gin_files<br/>--gin_bindings"]
        CMD --> FLAGS
    end
    
    subgraph "Entry Point: batch_rl/fixed_replay/train.py"
        MAIN["main()"]
        LOAD["load_gin_configs()"]
        CREATE["create_agent()"]
        
        FLAGS --> MAIN
        MAIN --> LOAD
        MAIN --> CREATE
    end
    
    subgraph "Agent Factory"
        CREATE --> AGENT_SELECT{"agent_name"}
        AGENT_SELECT -->|"'dqn'"| FRDQN["FixedReplayDQNAgent"]
        AGENT_SELECT -->|"'c51'"| FRRAIN["FixedReplayRainbowAgent"]
        AGENT_SELECT -->|"'quantile'"| FRQ["FixedReplayQuantileAgent"]
        AGENT_SELECT -->|"'multi_head_dqn'"| FRMH["FixedReplayMultiHeadDQNAgent"]
    end
    
    subgraph "Execution"
        RUNNER["FixedReplayRunner"]
        FRB["FixedReplayBuffer<br/>loads from replay_dir"]
        
        CREATE --> RUNNER
        RUNNER --> FRB
        RUNNER --> RUN["run_experiment()"]
    end
```

**Sources**: [batch_rl/fixed_replay/train.py:1-95]()

### Basic Training: DQN Agent on Pong

Train a basic Fixed Replay DQN agent for 200 iterations (equivalent to 200M frames):

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin'
```

**Command Parameters**:
- `--base_dir`: Output directory for checkpoints, logs, and tensorboard files
- `--replay_dir`: Directory containing the replay dataset (must have `replay_logs/` subdirectory)
- `--gin_files`: Configuration file specifying hyperparameters

**Default Behavior** (from `dqn.gin`):
- Agent: `FixedReplayDQNAgent`
- Training iterations: 200
- Evaluation frequency: Every 10 iterations
- Network: Nature DQN architecture (3 conv layers + dense layer)

**Sources**: [README.md:173-187](), [batch_rl/fixed_replay/train.py:81-94]()

### Advanced Training: REM Agent with Custom Configuration

Train a Random Ensemble Mixture (REM) agent with extended training duration:

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --agent_name=multi_head_dqn \
  --gin_files='batch_rl/fixed_replay/configs/rem.gin' \
  --gin_bindings='FixedReplayRunner.num_iterations=1000' \
  --gin_bindings='atari_lib.create_atari_environment.game_name = "Pong"'
```

**Additional Parameters**:
- `--agent_name=multi_head_dqn`: Selects `FixedReplayMultiHeadDQNAgent` from the agent factory
- `--gin_bindings`: Runtime configuration overrides (can specify multiple)

**Gin Binding Syntax**:
- `FixedReplayRunner.num_iterations=1000`: Extends training to 1000 iterations
- `atari_lib.create_atari_environment.game_name = "Pong"`: Explicitly sets game name

**Sources**: [README.md:194-205](), [batch_rl/fixed_replay/train.py:41-76]()

### Agent Selection

The `create_agent()` factory function maps `--agent_name` flags to agent classes:

| `--agent_name` Flag | Agent Class | Algorithm |
|---------------------|-------------|-----------|
| `dqn` (default) | `FixedReplayDQNAgent` | Standard DQN |
| `c51` | `FixedReplayRainbowAgent` | Categorical DQN (C51) |
| `quantile` | `FixedReplayQuantileAgent` | Quantile Regression DQN |
| `multi_head_dqn` | `FixedReplayMultiHeadDQNAgent` | Ensemble-DQN or REM |

**Sources**: [batch_rl/fixed_replay/train.py:50-76]()

### Monitoring Training Progress

Training outputs are written to `--base_dir`:

```
/tmp/batch_rl/
├── checkpoints/        # Model weights saved periodically
├── logs/               # CSV logs with training metrics
└── tb_logs/            # TensorBoard event files
```

View training curves with TensorBoard:
```bash
tensorboard --logdir=/tmp/batch_rl/tb_logs
```

---

## Common Issues and Solutions

### Issue 1: Out of Memory (OOM) Errors with 50M Dataset

**Problem**: The full 50M transition dataset may exceed available RAM.

**Solution**: See [GitHub Issue #10](https://github.com/google-research/batch_rl/issues/10) for strategies including:
- Loading partial datasets
- Using smaller replay buffer capacities
- Distributing data across multiple files

**Sources**: [README.md:36-37]()

### Issue 2: ROM Checksum Mismatches

**Problem**: Error messages about ROM checksum validation failures when using `ale-py>=0.7.5`.

**Cause**: Dataset was generated with legacy ROMs from `atari-py<=0.2.5`, but newer `ale-py` versions use different ROMs.

**Solution**: Use `atari-py<=0.2.5` and `gym<=0.19.0`, or manually override ROM paths as described in the Prerequisites section.

**Sources**: [README.md:23-34]()

### Issue 3: Missing `gsutil` Command

**Problem**: Cannot download dataset from `gs://atari-replay-datasets`.

**Solution**: Install Google Cloud SDK:
```bash
# Follow instructions at:
# https://cloud.google.com/storage/docs/gsutil_install
```

Alternatively, download datasets through the [Google Cloud Console](https://console.cloud.google.com/storage/browser/atari-replay-datasets).

**Sources**: [README.md:50-66]()

### Issue 4: Gin Configuration Errors

**Problem**: `ValueError: No bindings found for '<class_name>.<parameter>'`

**Cause**: Typo in gin binding or attempting to configure a non-gin-configurable parameter.

**Solution**:
1. Verify parameter names in the referenced `.gin` files
2. Ensure class/function names are fully qualified (e.g., `FixedReplayRunner.num_iterations`, not `num_iterations`)
3. Check that the target class has `@gin.configurable` decorator

For more information on configuration, see [Configuration System](#8).

---

## Next Steps

After completing this guide, you can:

1. **Explore other agents**: Try `c51`, `quantile`, or `multi_head_dqn` agents with different configuration files
2. **Experiment with configurations**: Modify hyperparameters in `.gin` files or via `--gin_bindings`. See [Configuration System](#8).
3. **Train on different games**: Download additional games from the DQN Replay Dataset. See [DQN Replay Dataset](#4).
4. **Understand the architecture**: Learn about Fixed Replay training internals. See [Offline Training Pipeline](#3.2).
5. **Collect your own data**: Generate new replay datasets using logged agents. See [Data Collection Pipeline](#3.1).

**Sources**: [README.md:1-247](), [batch_rl/fixed_replay/train.py:1-95]()

---

# Page: Core Systems Architecture

# Core Systems Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/baselines/train.py](batch_rl/baselines/train.py)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [online/train.py](online/train.py)

</details>



## Purpose and Scope

This document provides an architectural overview of the three main operational pipelines in the batch_rl repository and how they interoperate. These pipelines enable the complete lifecycle of offline reinforcement learning research: collecting experience data, training agents on fixed datasets, and comparing with online baselines.

For detailed information about individual pipelines, see:
- Data collection specifics: [Data Collection Pipeline](#3.1)
- Offline training specifics: [Offline Training Pipeline](#3.2)
- Online training specifics: [Online Training Pipeline](#3.3)

For replay buffer implementations, see [Replay Buffer Infrastructure](#5).
For agent implementations, see [Agent Implementations](#6).

---

## Three Operational Modes

The batch_rl system supports three distinct operational modes, each with its own entry point, runner, and agent types:

| Mode | Entry Point | Runner | Primary Use Case |
|------|-------------|--------|------------------|
| **Data Collection** | `batch_rl/baselines/train.py` | `LoggedRunner` | Collecting replay datasets by running logged agents |
| **Offline Training** | `batch_rl/fixed_replay/train.py` | `FixedReplayRunner` | Training agents on pre-collected fixed replay data |
| **Online Training** | `online/train.py` | `Runner` (Dopamine) | Traditional online RL with live environment interaction |

All three modes share common infrastructure components (network architectures, environment interfaces, configuration system) while using specialized agents and replay buffers appropriate to their operational requirements.

**Sources:** [README.md:1-247](), [batch_rl/baselines/train.py:1-85](), [batch_rl/fixed_replay/train.py:1-95](), [online/train.py:1-86]()

---

## System Architecture Overview

```mermaid
graph TB
    subgraph DataCollection["Data Collection Mode"]
        BT["batch_rl/baselines/train.py<br/>main()"]
        BCA["create_agent()<br/>Returns LoggedDQNAgent<br/>or LoggedQuantileAgent"]
        LR["LoggedRunner<br/>(run_experiment.py)"]
        LA["Logged Agents<br/>LoggedDQNAgent<br/>LoggedQuantileAgent<br/>RandomAgent"]
        LRB["LoggedReplayBuffer<br/>OutOfGraphLoggedReplayBuffer"]
        
        BT -->|"calls"| BCA
        BCA -->|"instantiates"| LA
        BT -->|"creates"| LR
        LR -->|"orchestrates"| LA
        LA -->|"uses"| LRB
        LRB -->|"saves periodically"| DISK["Replay Logs<br/>replay_logs/ directory<br/>$checkpoint_*.gz files"]
    end
    
    subgraph OfflineTraining["Offline Training Mode"]
        DISK -->|"loads from"| FRB["FixedReplayBuffer<br/>_load_buffer_from_file()"]
        FT["batch_rl/fixed_replay/train.py<br/>main()"]
        FCA["create_agent()<br/>Returns FixedReplayDQNAgent<br/>FixedReplayRainbowAgent<br/>FixedReplayQuantileAgent<br/>FixedReplayMultiHeadDQNAgent"]
        FRU["FixedReplayRunner<br/>(run_experiment.py)"]
        FA["Fixed Replay Agents<br/>FixedReplayDQNAgent<br/>FixedReplayRainbowAgent<br/>FixedReplayQuantileAgent<br/>FixedReplayMultiHeadDQNAgent"]
        
        FT -->|"calls"| FCA
        FCA -->|"instantiates"| FA
        FT -->|"creates"| FRU
        FRU -->|"orchestrates"| FA
        FA -->|"samples from"| FRB
    end
    
    subgraph OnlineTraining["Online Training Mode"]
        OT["online/train.py<br/>main()"]
        OCA["create_agent()<br/>Returns DQNAgent<br/>RainbowAgent<br/>QuantileAgent<br/>MultiNetworkDQNAgent"]
        OR["Runner<br/>(Dopamine framework)"]
        OA["Online Agents<br/>DQNAgent<br/>RainbowAgent<br/>QuantileAgent<br/>MultiNetworkDQNAgent"]
        ORB["Standard Replay Buffers<br/>OutOfGraphReplayBuffer"]
        
        OT -->|"calls"| OCA
        OCA -->|"instantiates"| OA
        OT -->|"creates"| OR
        OR -->|"orchestrates"| OA
        OA -->|"uses"| ORB
    end
    
    subgraph SharedInfra["Shared Infrastructure"]
        ENV["atari_lib.create_atari_environment()"]
        NET["atari_helpers.py<br/>NatureDQNNetwork<br/>QuantileNetwork<br/>MultiHeadQNetwork<br/>MulitNetworkQNetwork"]
        GIN["Gin Configuration Files<br/>*.gin files in configs/"]
        
        LA -.->|"uses"| NET
        FA -.->|"uses"| NET
        OA -.->|"uses"| NET
        
        LR -.->|"interacts with"| ENV
        FRU -.->|"evaluates on"| ENV
        OR -.->|"interacts with"| ENV
        
        BT -.->|"loads"| GIN
        FT -.->|"loads"| GIN
        OT -.->|"loads"| GIN
    end
```

**System Architecture Overview**
This diagram shows the three operational modes with their concrete code entities. Each mode follows the same pattern: an entry point `train.py` calls a `create_agent()` factory function, instantiates a Runner subclass, and orchestrates training. The key difference is in the agent and buffer types: Data Collection uses `LoggedAgent` + `LoggedReplayBuffer` to write data to disk, Offline Training uses `FixedReplayAgent` + `FixedReplayBuffer` to read from disk, and Online Training uses standard Dopamine agents with in-memory buffers. All modes share network architectures, environments, and configuration infrastructure.

**Sources:** [batch_rl/baselines/train.py:44-85](), [batch_rl/fixed_replay/train.py:50-95](), [online/train.py:48-86]()

---

## Entry Point Pattern

All three modes follow a consistent entry point pattern in their respective `train.py` files:

```python
# Pattern used by all three train.py entry points
def main(unused_argv):
    tf.logging.set_verbosity(tf.logging.INFO)
    run_experiment.load_gin_configs(FLAGS.gin_files, FLAGS.gin_bindings)
    
    # Mode-specific setup (e.g., replay_log_dir, replay_data_dir)
    create_agent_fn = functools.partial(create_agent, ...)
    
    # Create appropriate runner
    runner = SomeRunner(FLAGS.base_dir, create_agent_fn)
    runner.run_experiment()
```

### Entry Point Comparison

| Pipeline | File | Gin Loading Function | Runner Class |
|----------|------|---------------------|--------------|
| Data Collection | `batch_rl/baselines/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `LoggedRunner` |
| Offline Training | `batch_rl/fixed_replay/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `FixedReplayRunner` |
| Online Training | `online/train.py` | `dopamine.discrete_domains.run_experiment.load_gin_configs` | `Runner` (from Dopamine) |

**Sources:** [batch_rl/baselines/train.py:70-80](), [batch_rl/fixed_replay/train.py:81-89](), [online/train.py:76-81]()

---

## Agent Factory Pattern

Each mode implements a `create_agent()` factory function that instantiates the appropriate agent type based on command-line flags:

```mermaid
graph TB
    subgraph BaselineFactory["batch_rl/baselines/train.py::create_agent()"]
        BCF_Input["Input: sess, environment,<br/>replay_log_dir, summary_writer"]
        BCF_Check{"FLAGS.agent_name"}
        BCF_DQN["LoggedDQNAgent<br/>(baselines/agents/dqn_agent.py)"]
        BCF_Q["LoggedQuantileAgent<br/>(baselines/agents/quantile_agent.py)"]
        BCF_R["RandomAgent<br/>(baselines/agents/random_agent.py)"]
        
        BCF_Input --> BCF_Check
        BCF_Check -->|"'dqn'"| BCF_DQN
        BCF_Check -->|"'quantile'"| BCF_Q
        BCF_Check -->|"'random'"| BCF_R
    end
    
    subgraph FixedFactory["batch_rl/fixed_replay/train.py::create_agent()"]
        FCF_Input["Input: sess, environment,<br/>replay_data_dir, summary_writer"]
        FCF_Check{"FLAGS.agent_name"}
        FCF_DQN["FixedReplayDQNAgent<br/>(fixed_replay/agents/dqn_agent.py)"]
        FCF_C51["FixedReplayRainbowAgent<br/>(fixed_replay/agents/rainbow_agent.py)"]
        FCF_Q["FixedReplayQuantileAgent<br/>(fixed_replay/agents/quantile_agent.py)"]
        FCF_MH["FixedReplayMultiHeadDQNAgent<br/>(fixed_replay/agents/multi_head_dqn_agent.py)"]
        
        FCF_Input --> FCF_Check
        FCF_Check -->|"'dqn'"| FCF_DQN
        FCF_Check -->|"'c51'"| FCF_C51
        FCF_Check -->|"'quantile'"| FCF_Q
        FCF_Check -->|"'multi_head_dqn'"| FCF_MH
    end
    
    subgraph OnlineFactory["online/train.py::create_agent()"]
        OCF_Input["Input: sess, environment,<br/>summary_writer"]
        OCF_Check{"FLAGS.agent_name"}
        OCF_DQN["DQNAgent<br/>(dopamine.agents.dqn)"]
        OCF_C51["RainbowAgent<br/>(dopamine.agents.rainbow)"]
        OCF_Q["QuantileAgent<br/>(multi_head/quantile_agent.py)"]
        OCF_REM["MultiNetworkDQNAgent<br/>(multi_head/multi_network_dqn_agent.py)"]
        
        OCF_Input --> OCF_Check
        OCF_Check -->|"'dqn'"| OCF_DQN
        OCF_Check -->|"'c51'"| OCF_C51
        OCF_Check -->|"'quantile'"| OCF_Q
        OCF_Check -->|"'rem'"| OCF_REM
    end
```

**Agent Factory Pattern**
Each mode's `create_agent()` function maps the `--agent_name` command-line flag to the appropriate agent class. The Data Collection mode supports logging variants (`LoggedDQNAgent`, `LoggedQuantileAgent`) plus a `RandomAgent` for baseline data collection. The Offline Training mode supports fixed replay variants designed for batch RL. The Online Training mode uses standard Dopamine agents or batch_rl's multi-network variants for online RL experiments.

**Sources:** [batch_rl/baselines/train.py:44-68](), [batch_rl/fixed_replay/train.py:50-77](), [online/train.py:48-74]()

---

## Runner Orchestration

```mermaid
graph LR
    subgraph RunnerTypes["Runner Class Hierarchy"]
        DR["Dopamine Runner<br/>(base class)"]
        LR["LoggedRunner<br/>baselines/run_experiment.py"]
        FRR["FixedReplayRunner<br/>fixed_replay/run_experiment.py"]
        
        DR -.->|"extends"| LR
        DR -.->|"extends"| FRR
    end
    
    subgraph RunnerLifecycle["Runner Lifecycle"]
        Init["__init__()<br/>- base_dir<br/>- create_agent_fn"]
        RunExp["run_experiment()<br/>Orchestrates training"]
        RunOne["_run_one_iteration()<br/>Single iteration"]
        RunTrain["_run_train_phase()"]
        RunEval["_run_eval_phase()"]
        
        Init --> RunExp
        RunExp -->|"loop"| RunOne
        RunOne --> RunTrain
        RunOne --> RunEval
    end
    
    subgraph SpecializedBehavior["Mode-Specific Behavior"]
        LR_Behavior["LoggedRunner:<br/>- Periodically saves replay data<br/>- Uses LoggedReplayBuffer"]
        FRR_Behavior["FixedReplayRunner:<br/>- Loads data at start<br/>- No environment interaction<br/>- Uses FixedReplayBuffer"]
        DR_Behavior["Dopamine Runner:<br/>- Standard online RL<br/>- Environment interaction<br/>- Standard replay buffer"]
        
        LR -.-> LR_Behavior
        FRR -.-> FRR_Behavior
        DR -.-> DR_Behavior
    end
```

**Runner Orchestration**
All runners inherit from Dopamine's base `Runner` class and follow its lifecycle pattern: initialization with a base directory and agent factory, then `run_experiment()` which loops through iterations of training and evaluation phases. `LoggedRunner` extends this to periodically save replay data during training. `FixedReplayRunner` modifies the pattern to skip environment interaction during training and only evaluate on the environment to measure performance.

**Sources:** [batch_rl/baselines/run_experiment.py](), [batch_rl/fixed_replay/run_experiment.py]()

---

## Data Flow Between Pipelines

The three pipelines form a data processing sequence where output from one becomes input to another:

```mermaid
graph LR
    subgraph Stage1["Stage 1: Data Collection"]
        S1_Start["Start:<br/>Random initialization"]
        S1_Agent["LoggedDQNAgent<br/>or LoggedQuantileAgent"]
        S1_Buffer["OutOfGraphLoggedReplayBuffer"]
        S1_Save["Periodic save to disk<br/>when buffer full"]
        S1_Output["Output:<br/>replay_logs/"]
        
        S1_Start --> S1_Agent
        S1_Agent --> S1_Buffer
        S1_Buffer --> S1_Save
        S1_Save --> S1_Output
    end
    
    subgraph Stage2["Stage 2: Offline Training"]
        S2_Input["Input:<br/>replay_logs/"]
        S2_Load["FixedReplayBuffer<br/>loads all checkpoints"]
        S2_Agent["FixedReplayDQNAgent<br/>or other fixed variants"]
        S2_Train["Training without<br/>environment interaction"]
        S2_Output["Output:<br/>Trained model checkpoints"]
        
        S2_Input --> S2_Load
        S2_Load --> S2_Agent
        S2_Agent --> S2_Train
        S2_Train --> S2_Output
    end
    
    subgraph Stage3["Stage 3: Evaluation/Comparison"]
        S3_Online["Online Training<br/>(for comparison)"]
        S3_Offline["Offline Models<br/>(from Stage 2)"]
        S3_Compare["Performance Comparison<br/>on Atari benchmarks"]
        
        S3_Online --> S3_Compare
        S3_Offline --> S3_Compare
    end
    
    S1_Output --> S2_Input
    S2_Output --> S3_Offline
    
    style S1_Output fill:#f9f9f9
    style S2_Input fill:#f9f9f9
```

**Data Flow Across Pipelines**
The typical research workflow starts with Data Collection (Stage 1), where logged agents save experiences to disk in the `replay_logs/` directory. These logs serve as input to Offline Training (Stage 2), where `FixedReplayBuffer` loads all checkpoints and trains agents without environment interaction. Finally, trained models are evaluated and compared against online baselines (Stage 3). This unidirectional flow enables reproducible offline RL research.

**Sources:** [README.md:44-74](), [batch_rl/baselines/train.py:74-79](), [batch_rl/fixed_replay/train.py:84-88]()

---

## Configuration System Integration

All three pipelines use Gin for configuration management, with mode-specific configuration directories:

| Pipeline | Config Directory | Example Configs | Gin Loading |
|----------|------------------|-----------------|-------------|
| Data Collection | `batch_rl/baselines/configs/` | `dqn.gin`, `quantile.gin` | [baselines/train.py:72]() |
| Offline Training | `batch_rl/fixed_replay/configs/` | `dqn.gin`, `rem.gin`, `rainbow.gin` | [fixed_replay/train.py:83]() |
| Online Training | `online/configs/` | `dqn.gin`, `c51.gin`, `rem.gin` | [online/train.py:78]() |

### Configuration Loading Flow

```mermaid
graph TB
    CLI["Command Line:<br/>--gin_files, --gin_bindings"]
    LoadGin["run_experiment.load_gin_configs()"]
    GinRegistry["Gin Registry<br/>(global configuration state)"]
    
    CLI --> LoadGin
    LoadGin --> GinRegistry
    
    subgraph ConfiguredComponents["Components Read from Gin"]
        AgentParams["Agent Parameters:<br/>learning_rate, gamma,<br/>epsilon, update_period"]
        EnvParams["Environment Parameters:<br/>game_name, sticky_actions"]
        RunnerParams["Runner Parameters:<br/>num_iterations,<br/>training_steps"]
        BufferParams["Buffer Parameters:<br/>replay_capacity,<br/>update_horizon"]
    end
    
    GinRegistry -.->|"configures"| AgentParams
    GinRegistry -.->|"configures"| EnvParams
    GinRegistry -.->|"configures"| RunnerParams
    GinRegistry -.->|"configures"| BufferParams
    
    subgraph Instantiation["Component Instantiation"]
        CreateAgent["create_agent()"]
        CreateRunner["Runner creation"]
        CreateEnv["Environment creation"]
        
        AgentParams -.-> CreateAgent
        RunnerParams -.-> CreateRunner
        EnvParams -.-> CreateEnv
        BufferParams -.-> CreateAgent
    end
```

**Configuration System Integration**
All three pipelines call `run_experiment.load_gin_configs()` early in their `main()` function to load Gin configuration files. This populates a global Gin registry that components read from during instantiation. The `--gin_files` flag specifies configuration files, while `--gin_bindings` allows command-line overrides. This declarative approach separates hyperparameters from code, enabling reproducible experiments and easy hyperparameter sweeps.

**Sources:** [batch_rl/baselines/train.py:70-79](), [batch_rl/fixed_replay/train.py:81-88](), [online/train.py:76-81](), [README.md:207-210]()

---

## Command-Line Interface

Each pipeline exposes a consistent command-line interface:

### Data Collection

```bash
python -um batch_rl.baselines.train \
  --base_dir=/tmp/batch_rl \
  --agent_name=dqn \
  --gin_files='batch_rl/baselines/configs/dqn.gin'
```

Required flags: `--base_dir`

**Sources:** [batch_rl/baselines/train.py:70-84]()

### Offline Training

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --agent_name=dqn \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin'
```

Required flags: `--base_dir`, `--replay_dir`

Optional flags: `--init_checkpoint_dir` (for loading pre-trained weights)

**Sources:** [batch_rl/fixed_replay/train.py:81-94](), [README.md:179-205]()

### Online Training

```bash
python -um online.train \
  --base_dir=/tmp/batch_rl \
  --agent_name=dqn \
  --gin_files='online/configs/dqn.gin'
```

Required flags: `--base_dir`

**Sources:** [online/train.py:76-85]()

---

## Summary

The batch_rl system provides three coordinated operational pipelines that share common infrastructure while serving distinct purposes:

1. **Data Collection** ([baselines/train.py:1-85]()): Uses `LoggedRunner` and logged agent variants to save experiences to disk via `OutOfGraphLoggedReplayBuffer`

2. **Offline Training** ([fixed_replay/train.py:1-95]()): Uses `FixedReplayRunner` and fixed replay agent variants to train on pre-collected data loaded by `FixedReplayBuffer`

3. **Online Training** ([online/train.py:1-86]()): Uses standard Dopamine `Runner` with online agents for traditional RL

All pipelines follow the same structural pattern (entry point → gin config → agent factory → runner → orchestration) and share network architectures ([atari_helpers.py]()), environment interfaces ([atari_lib]()), and configuration infrastructure. This modular design enables reproducible offline RL research and fair comparisons between batch and online methods.

**Sources:** [README.md:1-247](), [batch_rl/baselines/train.py:1-85](), [batch_rl/fixed_replay/train.py:1-95](), [online/train.py:1-86]()

---

# Page: Data Collection Pipeline

# Data Collection Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/agents/quantile_agent.py](batch_rl/baselines/agents/quantile_agent.py)
- [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py](batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py)
- [batch_rl/baselines/replay_memory/logged_replay_buffer.py](batch_rl/baselines/replay_memory/logged_replay_buffer.py)
- [batch_rl/baselines/train.py](batch_rl/baselines/train.py)

</details>



## Purpose and Scope

This document describes the **Data Collection Pipeline**, which is responsible for collecting replay datasets by executing agents in Atari environments and periodically saving their experiences to disk. This pipeline creates the DQN Replay Dataset used for offline reinforcement learning experiments.

The data collection pipeline operates independently from training. For information about training agents on pre-collected data, see [Offline Training Pipeline](#3.2). For standard online RL training, see [Online Training Pipeline](#3.3). For details about the replay buffer implementations, see [Logged Replay Buffers](#5.1).

**Sources:** README.md, Diagram 1 from high-level architecture

---

## System Overview

The Data Collection Pipeline consists of three primary components working together to collect and persist agent experiences:

```mermaid
graph TB
    subgraph "Entry Point"
        TRAIN["baselines/train.py<br/>main()"]
        CREATE["create_agent()"]
    end
    
    subgraph "Agent Layer"
        LDQN["LoggedDQNAgent"]
        LQ["LoggedQuantileAgent"]
        RAND["RandomAgent"]
    end
    
    subgraph "Buffer Layer"
        LRB["OutOfGraphLoggedReplayBuffer"]
        LPRB["OutOfGraphLoggedPrioritizedReplayBuffer"]
        WLRB["WrappedLoggedReplayBuffer"]
        WLPRB["WrappedLoggedPrioritizedReplayBuffer"]
    end
    
    subgraph "Runner"
        LRUN["LoggedRunner"]
    end
    
    subgraph "Storage"
        DISK["replay_logs/<br/>$store$_*.gz<br/>add_count_*.gz<br/>invalid_range_*.gz"]
    end
    
    TRAIN -->|"creates"| CREATE
    CREATE -->|"instantiates"| LDQN
    CREATE -->|"instantiates"| LQ
    CREATE -->|"instantiates"| RAND
    
    LDQN -->|"uses"| WLRB
    LQ -->|"uses"| WLPRB
    RAND -->|"uses"| WLRB
    
    WLRB -->|"wraps"| LRB
    WLPRB -->|"wraps"| LPRB
    
    LRUN -->|"orchestrates"| LDQN
    LRUN -->|"orchestrates"| LQ
    LRUN -->|"orchestrates"| RAND
    
    LRB -->|"saves to"| DISK
    LPRB -->|"saves to"| DISK
```

**Diagram: Data Collection Pipeline Component Relationships**

The pipeline follows this execution flow:
1. **Entry point** [`baselines/train.py`]() loads configuration and creates agents
2. **Logged agents** execute policies and collect experiences
3. **Logged replay buffers** store experiences and automatically save to disk when full
4. **LoggedRunner** orchestrates training iterations and final buffer logging

**Sources:** batch_rl/baselines/train.py, batch_rl/baselines/replay_memory/logged_replay_buffer.py, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py

---

## Entry Point: baselines/train.py

The [`baselines/train.py:16-84`]() module serves as the entry point for data collection experiments. It provides the infrastructure to create logged agents and execute the collection pipeline.

### Agent Creation

The `create_agent()` function instantiates logged agents based on the `agent_name` flag:

| Agent Name | Class | File Path |
|------------|-------|-----------|
| `dqn` | `LoggedDQNAgent` | `batch_rl/baselines/agents/dqn_agent.py` |
| `quantile` | `LoggedQuantileAgent` | `batch_rl/baselines/agents/quantile_agent.py` |
| `random` | `RandomAgent` | `batch_rl/baselines/agents/random_agent.py` |

[`baselines/train.py:44-67`]()

```python
def create_agent(sess, environment, replay_log_dir, summary_writer=None):
  """Creates a DQN agent.
  
  Args:
    sess: A `tf.Session` object for running associated ops.
    environment: An Atari 2600 environment.
    replay_log_dir: Directory to which log the replay buffers periodically.
    summary_writer: A Tensorflow summary writer to pass to the agent
      for in-agent training statistics in Tensorboard.
  
  Returns:
    A DQN agent with metrics.
  """
```

The function selects the appropriate agent class and passes `replay_log_dir` as a required parameter, enabling automatic buffer logging.

### Main Execution Flow

The `main()` function orchestrates the data collection process:

```mermaid
sequenceDiagram
    participant M as "main()"
    participant C as "create_agent()"
    participant R as "LoggedRunner"
    participant A as "LoggedAgent"
    participant B as "LoggedReplayBuffer"
    participant D as "Disk"
    
    M->>M: "load_gin_configs()"
    M->>M: "create replay_log_dir"
    M->>C: "create_agent_fn = partial(create_agent)"
    M->>R: "LoggedRunner(base_dir, create_agent_fn)"
    R->>C: "call create_agent_fn"
    C->>A: "instantiate agent with replay_log_dir"
    A->>B: "create logged buffer"
    R->>A: "run_experiment()"
    loop Training Iterations
        A->>A: "collect experiences"
        A->>B: "add(observation, action, reward, terminal)"
        alt Buffer Full
            B->>D: "_log_buffer()"
        end
    end
    R->>A: "log_final_buffer()"
    A->>B: "log_final_buffer()"
    B->>D: "save final state"
```

**Diagram: Data Collection Execution Flow**

[`baselines/train.py:70-79`]()

Key steps:
1. Load Gin configurations ([`baselines/train.py:72`]())
2. Create `replay_logs/` subdirectory ([`baselines/train.py:74`]())
3. Create `LoggedRunner` with agent factory ([`baselines/train.py:78`]())
4. Execute experiment ([`baselines/train.py:79`]())

**Sources:** batch_rl/baselines/train.py:70-79

---

## Logged Agents

Logged agents extend standard Dopamine agents by integrating logged replay buffers. They maintain the same learning behavior as their base classes while adding automatic experience persistence.

### LoggedDQNAgent

`LoggedDQNAgent` extends the standard DQN agent with buffer logging capabilities. It overrides the `_build_replay_buffer()` method to instantiate a `WrappedLoggedReplayBuffer` instead of a standard buffer.

**Key characteristics:**
- Inherits from `dqn_agent.DQNAgent` (Dopamine base class)
- Requires `replay_log_dir` parameter for buffer initialization
- Provides `log_final_buffer()` method for end-of-training persistence

**Source:** batch_rl/baselines/agents/dqn_agent.py

### LoggedQuantileAgent

`LoggedQuantileAgent` provides the same logging functionality for quantile regression (QR-DQN) agents. The implementation follows the same pattern as `LoggedDQNAgent`.

[`baselines/agents/quantile_agent.py:29-73`]()

```python
@gin.configurable
class LoggedQuantileAgent(quantile_agent.QuantileAgent):
  """An implementation of the Quantile agent with replay buffer logging to disk."""
  
  def __init__(self, sess, num_actions, replay_log_dir, **kwargs):
    assert replay_log_dir is not None
    self._replay_log_dir = replay_log_dir
    super(LoggedQuantileAgent, self).__init__(sess, num_actions, **kwargs)
```

The agent builds a prioritized logged replay buffer ([`quantile_agent.py:49-73`]()):

```python
def _build_replay_buffer(self, use_staging):
  """Creates the replay buffer used by the agent."""
  if self._replay_scheme not in ['uniform', 'prioritized']:
    raise ValueError('Invalid replay scheme: {}'.format(self._replay_scheme))
  return logged_prioritized_replay_buffer.WrappedLoggedPrioritizedReplayBuffer(
      log_dir=self._replay_log_dir,
      observation_shape=self.observation_shape,
      stack_size=self.stack_size,
      use_staging=use_staging,
      update_horizon=self.update_horizon,
      gamma=self.gamma,
      observation_dtype=self.observation_dtype.as_numpy_dtype)
```

### RandomAgent

`RandomAgent` collects experiences using a random policy, useful for creating baseline datasets without learned behavior. It follows the same logging architecture as the other logged agents.

**Source:** batch_rl/baselines/agents/random_agent.py

---

## Logged Replay Buffers

Logged replay buffers extend Dopamine's standard replay buffers with automatic disk persistence. Two variants are provided for different sampling strategies:

| Buffer Type | Base Class | Sampling Strategy | Use Case |
|------------|------------|-------------------|----------|
| `OutOfGraphLoggedReplayBuffer` | `OutOfGraphReplayBuffer` | Uniform | Standard DQN |
| `OutOfGraphLoggedPrioritizedReplayBuffer` | `OutOfGraphPrioritizedReplayBuffer` | TD-error prioritized | Rainbow, QR-DQN |

### OutOfGraphLoggedReplayBuffer

This buffer logs experiences uniformly sampled from the replay buffer.

```mermaid
graph TB
    subgraph "Buffer State"
        STORE["_store<br/>{observation, action,<br/>reward, terminal}"]
        COUNT["add_count"]
        CURSOR["cursor()"]
        CAP["_replay_capacity"]
    end
    
    subgraph "Logging State"
        LOGCOUNT["_log_count"]
        LOGDIR["_log_dir"]
    end
    
    subgraph "Operations"
        ADD["add(observation, action,<br/>reward, terminal)"]
        LOG["_log_buffer()"]
        LOGFINAL["log_final_buffer()"]
    end
    
    subgraph "Disk Storage"
        FILES["$store$_observation_*.gz<br/>$store$_action_*.gz<br/>$store$_reward_*.gz<br/>$store$_terminal_*.gz<br/>add_count_*.gz<br/>invalid_range_*.gz"]
    end
    
    ADD -->|"updates"| STORE
    ADD -->|"increments"| COUNT
    ADD -->|"checks"| CURSOR
    CURSOR -->|"if full"| LOG
    LOG -->|"uses"| LOGCOUNT
    LOG -->|"writes to"| LOGDIR
    LOGDIR -->|"creates"| FILES
    LOGFINAL -->|"forces"| LOG
```

**Diagram: OutOfGraphLoggedReplayBuffer Structure and Operations**

[`logged_replay_buffer.py:36-89`]()

**Key methods:**

- **`__init__(log_dir, *args, **kwargs)`** ([`logged_replay_buffer.py:40-44`]()): Initializes buffer with logging directory
- **`add(observation, action, reward, terminal, *args)`** ([`logged_replay_buffer.py:46-54`]()): Adds experience and triggers logging when buffer reaches capacity
- **`_log_buffer()`** ([`logged_replay_buffer.py:60-80`]()): Serializes all checkpointable elements to gzipped files
- **`log_final_buffer()`** ([`logged_replay_buffer.py:82-88`]()): Logs partial buffer at end of training

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89

### OutOfGraphLoggedPrioritizedReplayBuffer

This buffer extends prioritized experience replay with logging capabilities. It maintains the same logging behavior as `OutOfGraphLoggedReplayBuffer` while preserving priority-based sampling.

[`logged_prioritized_replay_buffer.py:39-90`]()

The implementation inherits from `OutOfGraphPrioritizedReplayBuffer` and overrides the same methods (`add()`, `_log_buffer()`, `log_final_buffer()`) to enable automatic persistence.

**Sources:** batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-90

### Wrapped Variants

Both buffer types have wrapped variants that integrate with TensorFlow's graph execution:

- **`WrappedLoggedReplayBuffer`** ([`logged_replay_buffer.py:93-136`]()): Wraps `OutOfGraphLoggedReplayBuffer`
- **`WrappedLoggedPrioritizedReplayBuffer`** ([`logged_prioritized_replay_buffer.py:94-165`]()): Wraps `OutOfGraphLoggedPrioritizedReplayBuffer`

These wrappers inherit from `WrappedReplayBuffer` and provide TensorFlow ops for in-graph sampling while maintaining out-of-graph logging.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:93-136, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:94-165

---

## Logging Mechanism

### Automatic Logging Trigger

The logging mechanism is triggered automatically in the `add()` method when the buffer reaches capacity:

[`logged_replay_buffer.py:46-54`]()

```python
def add(self, observation, action, reward, terminal, *args):
  super(OutOfGraphLoggedReplayBuffer, self).add(
      observation, action, reward, terminal, *args)
  # Log the replay buffer to a file in self._log_dir if the replay buffer
  # is full.
  cur_size = self.add_count % self._replay_capacity
  if cur_size == self._replay_capacity - 1:
    self._log_buffer()
    self._log_count += 1
```

This ensures that:
1. Every complete buffer cycle is saved to disk
2. No experiences are lost during collection
3. Logging occurs automatically without manual intervention

### Serialization Process

The `_log_buffer()` method serializes buffer state to compressed files:

```mermaid
graph LR
    subgraph "Checkpointable Elements"
        ELEM["_return_checkpointable_elements()"]
    end
    
    subgraph "Storage Arrays"
        OBS["$store$_observation"]
        ACT["$store$_action"]
        REW["$store$_reward"]
        TERM["$store$_terminal"]
    end
    
    subgraph "Metadata"
        COUNT["add_count"]
        INVAL["invalid_range"]
    end
    
    subgraph "Serialization"
        GZIP["GzipFile"]
        NPSAVE["np.save()"]
        PICKLE["pickle.dump()"]
    end
    
    subgraph "Disk Files"
        OBSFILE["$store$_observation_{log_count}.gz"]
        ACTFILE["$store$_action_{log_count}.gz"]
        REWFILE["$store$_reward_{log_count}.gz"]
        TERMFILE["$store$_terminal_{log_count}.gz"]
        COUNTFILE["add_count_{log_count}.gz"]
        INVALFILE["invalid_range_{log_count}.gz"]
    end
    
    ELEM --> OBS
    ELEM --> ACT
    ELEM --> REW
    ELEM --> TERM
    ELEM --> COUNT
    ELEM --> INVAL
    
    OBS -->|"if startswith STORE_FILENAME_PREFIX"| NPSAVE
    ACT -->|"if startswith STORE_FILENAME_PREFIX"| NPSAVE
    REW -->|"if startswith STORE_FILENAME_PREFIX"| NPSAVE
    TERM -->|"if startswith STORE_FILENAME_PREFIX"| NPSAVE
    COUNT -->|"if isinstance ndarray"| NPSAVE
    INVAL -->|"else"| PICKLE
    
    NPSAVE --> GZIP
    PICKLE --> GZIP
    
    GZIP --> OBSFILE
    GZIP --> ACTFILE
    GZIP --> REWFILE
    GZIP --> TERMFILE
    GZIP --> COUNTFILE
    GZIP --> INVALFILE
```

**Diagram: Buffer Serialization Process**

[`logged_replay_buffer.py:60-80`]()

The serialization logic distinguishes between different data types:

1. **Storage arrays** (prefixed with `$store$`): Serialized using `np.save()` for efficiency ([`logged_replay_buffer.py:71-73`]())
2. **Other numpy arrays**: Also serialized with `np.save()` ([`logged_replay_buffer.py:75-76`]())
3. **Other objects**: Serialized using `pickle.dump()` ([`logged_replay_buffer.py:77-78`]())

All files are compressed using gzip to reduce storage requirements.

### Final Buffer Logging

At the end of training, the `log_final_buffer()` method saves any remaining experiences that don't fill a complete buffer:

[`logged_replay_buffer.py:82-88`]()

```python
def log_final_buffer(self):
  """Logs the replay buffer at the end of training."""
  add_count = self.add_count
  self.add_count = np.array(self.cursor())
  self._log_buffer()
  self._log_count += 1
  self.add_count = add_count
```

This method temporarily adjusts `add_count` to match the current cursor position, ensuring only valid experiences are saved.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-88, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:51-89

---

## Output File Structure

### Directory Layout

The data collection pipeline creates the following directory structure:

```
base_dir/
├── replay_logs/
│   ├── $store$_observation_0.gz
│   ├── $store$_action_0.gz
│   ├── $store$_reward_0.gz
│   ├── $store$_terminal_0.gz
│   ├── add_count_0.gz
│   ├── invalid_range_0.gz
│   ├── $store$_observation_1.gz
│   ├── $store$_action_1.gz
│   └── ...
└── checkpoints/
    └── ... (agent checkpoints)
```

### File Naming Convention

Files follow the pattern: `{attribute_name}_{log_count}.gz`

| File Pattern | Contents | Format |
|-------------|----------|--------|
| `$store$_observation_{n}.gz` | Stacked observation frames | numpy array (uint8) |
| `$store$_action_{n}.gz` | Action indices | numpy array (int32) |
| `$store$_reward_{n}.gz` | Rewards | numpy array (float32) |
| `$store$_terminal_{n}.gz` | Terminal flags | numpy array (uint8) |
| `add_count_{n}.gz` | Total transitions added | numpy scalar |
| `invalid_range_{n}.gz` | Invalid transition indices | numpy array |

The `{n}` suffix increments each time the buffer fills to capacity. For a buffer with capacity 1,000,000, each set of files represents approximately 1 million transitions.

### File Format

Each `.gz` file contains either:
- **Numpy arrays**: Saved using `np.save()` without pickle ([`logged_replay_buffer.py:73`]())
- **Pickled objects**: For non-array metadata ([`logged_replay_buffer.py:78`]())

All files are compressed with gzip to reduce storage overhead.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80, dopamine/replay_memory/circular_replay_buffer.py (STORE_FILENAME_PREFIX)

---

## Configuration and Usage

### Running Data Collection

To execute the data collection pipeline:

```bash
python -m batch_rl.baselines.train \
  --base_dir=/path/to/experiment \
  --gin_files=batch_rl/baselines/configs/dqn.gin \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Pong'"
```

### Command-Line Flags

| Flag | Type | Description | Required |
|------|------|-------------|----------|
| `--base_dir` | string | Base directory for experiment outputs | Yes |
| `--agent_name` | string | Agent type: `dqn`, `quantile`, or `random` | No (default: `dqn`) |
| `--gin_files` | list | Gin configuration files to load | No |
| `--gin_bindings` | list | Additional Gin parameter bindings | No |

[`baselines/train.py:40-41`]() and [`baselines/train.py:83`]()

### Gin Configuration

The pipeline uses Gin for declarative configuration. Key configurable parameters include:

**Buffer Configuration:**
- `WrappedLoggedReplayBuffer.replay_capacity`: Buffer size (default: 1,000,000)
- `WrappedLoggedReplayBuffer.batch_size`: Training batch size
- `WrappedLoggedReplayBuffer.update_horizon`: n-step return horizon
- `WrappedLoggedReplayBuffer.gamma`: Discount factor

**Agent Configuration:**
- `LoggedDQNAgent.gamma`: Agent discount factor
- `LoggedDQNAgent.update_period`: Steps between Q-network updates
- `LoggedDQNAgent.target_update_period`: Steps between target network updates
- `LoggedDQNAgent.epsilon_train`: Exploration rate during training

**Environment Configuration:**
- `atari_lib.create_atari_environment.game_name`: Atari game name
- `atari_lib.create_atari_environment.sticky_actions`: Enable sticky action probability

### Integration with LoggedRunner

The `LoggedRunner` (from [`baselines/run_experiment.py`]()) orchestrates the collection process:

1. **Initialization**: Creates agent with `replay_log_dir` parameter
2. **Training**: Executes training iterations, allowing automatic buffer logging
3. **Finalization**: Calls `log_final_buffer()` to save remaining experiences

**Sources:** batch_rl/baselines/train.py:70-84, batch_rl/baselines/configs/ (configuration files)

---

## Data Collection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialization
    Initialization --> EmptyBuffer: "create agent & buffer"
    
    EmptyBuffer --> CollectingData: "start training"
    CollectingData --> CollectingData: "add experiences"
    
    CollectingData --> BufferFull: "cursor == capacity - 1"
    BufferFull --> LogToDisk: "trigger _log_buffer()"
    LogToDisk --> EmptyBuffer: "increment _log_count"
    
    CollectingData --> TrainingComplete: "finish iterations"
    TrainingComplete --> FinalLog: "call log_final_buffer()"
    FinalLog --> [*]: "save partial buffer"
    
    note right of LogToDisk
        Save all buffer arrays
        to replay_logs/ as .gz files
    end note
    
    note right of FinalLog
        Adjust add_count to cursor()
        Save remaining experiences
    end note
```

**Diagram: Data Collection State Machine**

This lifecycle ensures:
1. **Continuous logging**: Every full buffer is automatically saved
2. **No data loss**: Partial buffers are saved at end of training
3. **Incremental storage**: Files are numbered sequentially for easy loading
4. **Minimal overhead**: Logging only occurs when buffer is full

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-88, batch_rl/baselines/run_experiment.py

---

## Summary

The Data Collection Pipeline provides a robust system for collecting and persisting agent experiences:

**Core Components:**
- **Entry point** ([`baselines/train.py`]()): Orchestrates agent creation and experiment execution
- **Logged agents**: Standard agents with replay buffer logging (`LoggedDQNAgent`, `LoggedQuantileAgent`, `RandomAgent`)
- **Logged buffers**: Circular buffers that automatically save to disk when full
- **LoggedRunner**: Manages training lifecycle and final buffer logging

**Key Features:**
- Automatic logging triggered when buffer reaches capacity
- Compressed storage using gzip to minimize disk usage
- Support for both uniform and prioritized sampling
- Clean separation between collection and training phases
- Configuration via Gin for reproducible experiments

The resulting datasets can be loaded using the [Fixed Replay Buffers](#5.2) for [Offline Training](#3.2).

**Sources:** All files referenced in this document

---

# Page: Offline Training Pipeline

# Offline Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py)
- [batch_rl/fixed_replay/run_experiment.py](batch_rl/fixed_replay/run_experiment.py)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)

</details>



## Purpose and Scope

The Offline Training Pipeline enables batch reinforcement learning by training agents on fixed, pre-collected replay datasets without any environment interaction. This pipeline loads serialized replay buffers from disk and uses them to train RL agents in a purely data-driven manner.

This document covers the execution flow, components, and mechanics of offline training. For information about collecting the replay data used by this pipeline, see [Data Collection Pipeline](#3.1). For details on the replay buffer implementations, see [Fixed Replay Buffers](#5.2). For the agent implementations used in offline training, see [Fixed Replay Agent Variants](#6.4).

**Sources:** [batch_rl/fixed_replay/train.py](), [batch_rl/fixed_replay/run_experiment.py](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py]()

---

## System Overview

The offline training pipeline consists of three core components working together:

1. **Entry Point** (`train.py`) - Parses command-line flags, loads configurations, and initializes the training pipeline
2. **Fixed Replay Runner** (`FixedReplayRunner`) - Orchestrates training iterations without environment interaction
3. **Fixed Replay Buffer** (`FixedReplayBuffer`) - Loads and manages pre-collected replay data from disk

Unlike online training, this pipeline never creates or interacts with an Atari environment during training. All learning happens from static datasets.

**Sources:** [batch_rl/fixed_replay/train.py](), [batch_rl/fixed_replay/run_experiment.py](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py]()

---

## Execution Flow

### High-Level Pipeline

```mermaid
graph TB
    Start["train.py main()"]
    Flags["Parse Flags<br/>--replay_dir<br/>--base_dir<br/>--agent_name<br/>--init_checkpoint_dir"]
    Gin["Load Gin Configs<br/>load_gin_configs()"]
    CreateFn["Create Agent Factory<br/>functools.partial(create_agent)"]
    Runner["Initialize FixedReplayRunner"]
    RunExp["runner.run_experiment()"]
    
    Start --> Flags
    Flags --> Gin
    Gin --> CreateFn
    CreateFn --> Runner
    Runner --> RunExp
    
    subgraph "FixedReplayRunner.run_experiment()"
        InitCheck["_initialize_checkpointer_and_maybe_resume()"]
        Loop["for iteration in range(num_iterations)"]
        RunIter["_run_one_iteration()"]
        
        InitCheck --> Loop
        Loop --> RunIter
        RunIter --> Loop
    end
    
    RunExp --> InitCheck
```

**Execution Flow Diagram: train.py to FixedReplayRunner**

The pipeline begins at `train.py:main()` and follows this sequence:

1. Parse command-line flags including `--replay_dir` (required) and `--base_dir` (required)
2. Load Gin configuration files that specify hyperparameters
3. Create an agent factory function using `functools.partial` with the replay data directory
4. Initialize `FixedReplayRunner` with the base directory and agent factory
5. Call `runner.run_experiment()` to begin training iterations

**Sources:** [batch_rl/fixed_replay/train.py:81-88]()

---

### Agent Creation

```mermaid
graph LR
    CreateAgent["create_agent()"]
    
    CreateAgent --> DQNCheck{"agent_name == 'dqn'"}
    CreateAgent --> C51Check{"agent_name == 'c51'"}
    CreateAgent --> QuantileCheck{"agent_name == 'quantile'"}
    CreateAgent --> MultiHeadCheck{"agent_name == 'multi_head_dqn'"}
    
    DQNCheck -->|Yes| DQNAgent["FixedReplayDQNAgent"]
    C51Check -->|Yes| RainbowAgent["FixedReplayRainbowAgent"]
    QuantileCheck -->|Yes| QuantileAgent["FixedReplayQuantileAgent"]
    MultiHeadCheck -->|Yes| MultiHeadAgent["FixedReplayMultiHeadDQNAgent"]
    
    DQNAgent --> Init["Initialize with:<br/>- sess<br/>- num_actions<br/>- replay_data_dir<br/>- summary_writer<br/>- init_checkpoint_dir"]
    RainbowAgent --> Init
    QuantileAgent --> Init
    MultiHeadAgent --> Init
```

**Agent Factory Function Diagram**

The `create_agent()` function [batch_rl/fixed_replay/train.py:50-76]() is the factory that instantiates the appropriate fixed replay agent based on the `--agent_name` flag:

| Flag Value | Agent Class | Description |
|------------|-------------|-------------|
| `dqn` | `FixedReplayDQNAgent` | Standard DQN for offline training |
| `c51` | `FixedReplayRainbowAgent` | C51/Rainbow distributional agent |
| `quantile` | `FixedReplayQuantileAgent` | QR-DQN quantile regression agent |
| `multi_head_dqn` | `FixedReplayMultiHeadDQNAgent` | Multi-head ensemble agent |

All agents receive the same initialization parameters:
- `sess` - TensorFlow session
- `num_actions` - Action space size from environment
- `replay_data_dir` - Directory containing saved replay buffers
- `summary_writer` - TensorBoard summary writer
- `init_checkpoint_dir` - Optional checkpoint directory for initializing weights

**Sources:** [batch_rl/fixed_replay/train.py:50-76]()

---

## Fixed Replay Buffer

### Architecture and Loading

```mermaid
graph TB
    DataDir["Disk: replay_data_dir<br/>Contains checkpoint files:<br/>*.ckpt.*.gz"]
    
    DataDir --> FRBInit["FixedReplayBuffer.__init__()"]
    
    FRBInit --> GetSuffixes["_get_checkpoint_suffixes()<br/>Scan directory for .gz files<br/>Parse suffix numbers"]
    GetSuffixes --> Indices["_replay_indices<br/>[0, 1, 2, ...]"]
    
    Indices --> SingleCheck{"replay_suffix specified?"}
    
    SingleCheck -->|Yes| LoadSingle["load_single_buffer(suffix)"]
    SingleCheck -->|No| LoadMulti["_load_replay_buffers(num_buffers=1)"]
    
    LoadSingle --> LoadBuffer["_load_buffer(suffix)"]
    LoadMulti --> LoadBuffer
    
    LoadBuffer --> CreateBuffer["OutOfGraphReplayBuffer()"]
    CreateBuffer --> LoadData["buffer.load(data_dir, suffix)"]
    LoadData --> CopyData["Copy and trim arrays to capacity"]
    CopyData --> StoreBuffer["Store in _replay_buffers list"]
    
    StoreBuffer --> Ready["Ready for sampling"]
```

**FixedReplayBuffer Initialization Diagram**

The `FixedReplayBuffer` class [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]() manages loading and sampling from pre-collected replay data. Key aspects:

### Constructor Parameters

[batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:39-57]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `data_dir` | str | Directory containing saved replay buffer checkpoints |
| `replay_suffix` | int | If specified, loads only this checkpoint; otherwise samples randomly |
| `replay_file_start_index` | int | Starting index for checkpoint range (default: 0) |
| `replay_file_end_index` | int | Ending index for checkpoint range (default: None = all) |

### Loading Process

The buffer initialization follows this sequence:

1. **Scan Directory** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127]() - `_get_checkpoint_suffixes()` scans the data directory for checkpoint files with pattern `*.{SUFFIX}.gz` and extracts suffix numbers. Valid checkpoints contain 6 or 7 files (add_count, action, observation, reward, terminal, invalid_range, and optionally priorities).

2. **Select Checkpoints** - If `replay_suffix` is specified, load only that checkpoint. Otherwise, randomly sample from available checkpoints.

3. **Load Buffer** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:82-104]() - `_load_buffer()` creates a Dopamine `OutOfGraphReplayBuffer` and calls its `load()` method to deserialize data from disk.

4. **Memory Optimization** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:92-96]() - Arrays are copied and trimmed to `replay_capacity` to free unused RAM if the capacity is smaller than 1M.

5. **Track Maximum** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:78, 144]() - The `add_count` is tracked across all loaded buffers to maintain the maximum count.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]()

---

### Sampling Interface

```mermaid
graph LR
    Agent["Fixed Replay Agent<br/>needs batch of transitions"]
    
    Agent --> Sample["sample_transition_batch()"]
    
    Sample --> SelectBuffer["Select random buffer<br/>buffer_index = random.randint()"]
    SelectBuffer --> Delegate["Delegate to buffer:<br/>_replay_buffers[buffer_index]<br/>.sample_transition_batch()"]
    
    Delegate --> Return["Return batch with:<br/>- states<br/>- actions<br/>- rewards<br/>- next_states<br/>- terminals"]
    
    Return --> Agent
```

**Sampling Delegation Diagram**

The `FixedReplayBuffer` provides a simple sampling interface [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:152-155]():

```python
def sample_transition_batch(self, batch_size=None, indices=None):
  buffer_index = np.random.randint(self._num_replay_buffers)
  return self._replay_buffers[buffer_index].sample_transition_batch(
      batch_size=batch_size, indices=indices)
```

When multiple buffers are loaded, sampling randomly selects one buffer and delegates to its `sample_transition_batch()` method. This ensures uniform sampling across different replay buffer checkpoints.

Additional methods:
- `get_transition_elements()` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:149-150]() - Returns the transition element specification
- `reload_buffer(num_buffers)` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163]() - Reloads buffers during training (only if `replay_suffix` is not specified)
- `add()`, `save()`, `load()` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:157-169]() - No-op methods since the buffer is read-only

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:149-169]()

---

## Fixed Replay Runner

### Training Loop

```mermaid
graph TB
    RunExp["run_experiment()"]
    
    RunExp --> InitCheck["_initialize_checkpointer_and_maybe_resume()"]
    
    InitCheck --> LoadInit{"init_checkpoint_dir<br/>specified?"}
    LoadInit -->|Yes| LoadCheckpoint["Load initial checkpoint<br/>from init_checkpoint_dir"]
    LoadInit -->|No| SkipLoad["Skip initial checkpoint"]
    
    LoadCheckpoint --> StartIter["Set _start_iteration"]
    SkipLoad --> StartIter
    
    StartIter --> IterLoop["for iteration in<br/>range(_start_iteration, _num_iterations)"]
    
    IterLoop --> RunOneIter["_run_one_iteration(iteration)"]
    
    subgraph "_run_one_iteration()"
        ReloadCheck{"replay_suffix<br/>specified?"}
        ReloadCheck -->|No| ReloadBuf["Reload buffers<br/>_replay.memory.reload_buffer(5)"]
        ReloadCheck -->|Yes| SkipReload["Use existing buffer"]
        
        ReloadBuf --> Train["_run_train_phase()"]
        SkipReload --> Train
        
        Train --> Eval["_run_eval_phase()"]
        Eval --> Summary["_save_tensorboard_summaries()"]
    end
    
    RunOneIter --> ReloadCheck
    Summary --> IterLoop
```

**FixedReplayRunner Training Loop Diagram**

The `FixedReplayRunner` class [batch_rl/fixed_replay/run_experiment.py:32-107]() extends Dopamine's base `Runner` to support offline training. Key differences from online training:

### Initialization with Optional Checkpoint Loading

[batch_rl/fixed_replay/run_experiment.py:36-61]()

The `_initialize_checkpointer_and_maybe_resume()` method adds support for loading an initial checkpoint before training begins:

1. Call parent class initialization to set up standard checkpointing
2. Check if `init_checkpoint_dir` is specified in the agent
3. If at iteration 0 and no checkpoint exists yet, load from `init_checkpoint_dir`
4. Restore agent weights and optionally resume from a specific iteration

This enables transfer learning or continuing training from a pre-trained model.

### Training Phase Without Environment Interaction

[batch_rl/fixed_replay/run_experiment.py:63-71]()

```python
def _run_train_phase(self):
  """Run training phase."""
  self._agent.eval_mode = False
  start_time = time.time()
  for _ in range(self._training_steps):
    self._agent._train_step()  # pylint: disable=protected-access
  time_delta = time.time() - start_time
  tf.logging.info('Average training steps per second: %.2f',
                  self._training_steps / time_delta)
```

The training phase repeatedly calls `_agent._train_step()` which:
1. Samples a batch from the fixed replay buffer
2. Computes TD errors and loss
3. Updates network weights via gradient descent
4. Does NOT collect new experiences or interact with environment

### Iteration with Buffer Reloading

[batch_rl/fixed_replay/run_experiment.py:73-88]()

Each iteration follows this sequence:

1. **Reload Buffers** (optional) - If `replay_suffix` is not specified, reload 5 new buffer checkpoints to increase data diversity [batch_rl/fixed_replay/run_experiment.py:78-80]()
2. **Train Phase** - Execute training steps on fixed data
3. **Eval Phase** - Evaluate agent in actual environment (uses standard Dopamine evaluation)
4. **Save Summaries** - Write TensorBoard summaries for evaluation metrics

The buffer reloading mechanism allows training on a rotating set of checkpoints rather than a single fixed buffer, which can improve sample efficiency and generalization.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:32-107]()

---

## Wrapped Fixed Replay Buffer

```mermaid
graph TB
    WrapInit["WrappedFixedReplayBuffer.__init__()"]
    
    WrapInit --> CreateMem["Create FixedReplayBuffer<br/>with provided parameters"]
    CreateMem --> CallParent["Call parent WrappedReplayBuffer.__init__()<br/>with wrapped_memory=memory"]
    
    CallParent --> SetupStaging["Setup TF staging area<br/>if use_staging=True"]
    
    subgraph "TensorFlow Integration"
        SetupStaging --> CreatePlaceholders["Create placeholders for:<br/>- observations<br/>- actions<br/>- rewards<br/>- terminals"]
        CreatePlaceholders --> CreateStagingOp["Create staging ops<br/>for efficient batching"]
    end
    
    CreateStagingOp --> Ready["Ready for agent use"]
```

**WrappedFixedReplayBuffer Integration Diagram**

The `WrappedFixedReplayBuffer` class [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-218]() wraps `FixedReplayBuffer` to integrate with TensorFlow's graph execution model. This is necessary for agents that use in-graph sampling.

### Key Features

1. **Gin Configurable** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-173]() - Decorated with `@gin.configurable` to allow hyperparameter specification in Gin config files

2. **Constructor** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:177-194]() - Accepts additional parameters for TensorFlow integration:
   - `use_staging` - Whether to use TensorFlow staging area for efficient batching
   - `action_shape`, `action_dtype` - Action space specification
   - `reward_shape`, `reward_dtype` - Reward specification
   - `extra_storage_types` - Additional stored quantities

3. **Wrapping** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:197-218]() - Creates a `FixedReplayBuffer` instance and passes it to the parent `WrappedReplayBuffer` constructor, which sets up TensorFlow placeholders and staging operations

This wrapper enables fixed replay agents to use the same API as standard Dopamine agents while loading data from disk instead of collecting it online.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-218]()

---

## Command-Line Interface

### Required Flags

The `train.py` script requires these command-line flags:

| Flag | Type | Required | Description |
|------|------|----------|-------------|
| `--replay_dir` | string | Yes | Directory containing the replay logs (will look for `replay_logs/` subdirectory) |
| `--base_dir` | string | Yes | Base directory for saving checkpoints and logs |
| `--agent_name` | string | No | Agent type: `dqn`, `c51`, `quantile`, `multi_head_dqn` (default: `dqn`) |
| `--init_checkpoint_dir` | string | No | Directory for loading initial checkpoint before training |
| `--gin_files` | string list | No | Gin configuration files to load |
| `--gin_bindings` | string list | No | Gin parameter bindings to override config files |

**Sources:** [batch_rl/fixed_replay/train.py:41-46, 92-94]()

### Example Usage

```bash
# Train DQN on Pong replay data
python -m batch_rl.fixed_replay.train \
  --replay_dir=/path/to/pong/replay \
  --base_dir=/tmp/batch_rl/pong_dqn \
  --agent_name=dqn \
  --gin_files=batch_rl/fixed_replay/configs/dqn.gin

# Train REM with initial checkpoint
python -m batch_rl.fixed_replay.train \
  --replay_dir=/path/to/breakout/replay \
  --base_dir=/tmp/batch_rl/breakout_rem \
  --agent_name=multi_head_dqn \
  --init_checkpoint_dir=/path/to/pretrained/checkpoint \
  --gin_files=batch_rl/fixed_replay/configs/rem.gin
```

The script automatically constructs the replay data directory as `{replay_dir}/replay_logs/` [batch_rl/fixed_replay/train.py:84]().

**Sources:** [batch_rl/fixed_replay/train.py:81-94]()

---

## Configuration Integration

### Gin Configuration Flow

```mermaid
graph LR
    GinFiles["Gin Config Files<br/>fixed_replay/configs/*.gin"]
    
    GinFiles --> LoadGin["load_gin_configs()"]
    
    LoadGin --> AgentParams["Agent Parameters<br/>learning_rate<br/>gamma<br/>epsilon<br/>update_period"]
    LoadGin --> BufferParams["Buffer Parameters<br/>replay_capacity<br/>batch_size<br/>update_horizon"]
    LoadGin --> RunnerParams["Runner Parameters<br/>num_iterations<br/>training_steps<br/>evaluation_steps"]
    
    AgentParams --> CreateAgent["create_agent()<br/>uses @gin.configurable"]
    BufferParams --> CreateBuffer["WrappedFixedReplayBuffer<br/>uses @gin.configurable"]
    RunnerParams --> CreateRunner["FixedReplayRunner<br/>uses @gin.configurable"]
    
    CreateAgent --> AgentInit["Agent Instance"]
    CreateBuffer --> BufferInit["Buffer Instance"]
    CreateRunner --> RunnerInit["Runner Instance"]
```

**Gin Configuration Application Diagram**

The offline training pipeline uses Gin for declarative configuration [batch_rl/fixed_replay/train.py:83](). Configuration files specify all hyperparameters without modifying code. See [Configuration System](#8) for complete documentation of the Gin framework.

Key configurable components in offline training:
- Fixed replay agents via `@gin.configurable` decorators
- `WrappedFixedReplayBuffer` for buffer parameters [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-173]()
- `FixedReplayRunner` for training loop parameters [batch_rl/fixed_replay/run_experiment.py:32]()

**Sources:** [batch_rl/fixed_replay/train.py:83](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-173](), [batch_rl/fixed_replay/run_experiment.py:32]()

---

## Key Differences from Online Training

| Aspect | Online Training | Offline Training |
|--------|----------------|------------------|
| **Environment Interaction** | Creates and interacts with Atari environment during training | No environment during training; only for evaluation |
| **Data Collection** | Agent collects experiences in replay buffer | Loads pre-collected experiences from disk |
| **Replay Buffer** | `OutOfGraphReplayBuffer` or `OutOfGraphPrioritizedReplayBuffer` | `FixedReplayBuffer` wrapped in `WrappedFixedReplayBuffer` |
| **Training Loop** | Alternates between environment steps and training steps | Pure training steps on fixed data |
| **Runner Class** | `Runner` | `FixedReplayRunner` |
| **Entry Point** | `online/train.py` or `baselines/train.py` | `fixed_replay/train.py` |
| **Buffer Updates** | Continuously adds new transitions | Optionally reloads different checkpoint files |
| **Exploration** | Uses epsilon-greedy or other exploration | No exploration; evaluation only |

The offline training pipeline enables reproducible batch RL research by training exclusively on fixed datasets, eliminating environment interaction during training and ensuring consistent data across experiments.

**Sources:** [batch_rl/fixed_replay/train.py](), [batch_rl/fixed_replay/run_experiment.py](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py]()

---

# Page: Online Training Pipeline

# Online Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [online/configs/c51.gin](online/configs/c51.gin)
- [online/configs/dqn.gin](online/configs/dqn.gin)
- [online/configs/rem.gin](online/configs/rem.gin)
- [online/train.py](online/train.py)

</details>



## Purpose and Scope

The Online Training Pipeline implements traditional reinforcement learning where agents learn through live interaction with Atari environments. Unlike the Data Collection Pipeline ([3.1](#3.1)) which focuses on logging experiences to disk, or the Offline Training Pipeline ([3.2](#3.2)) which learns from fixed pre-collected datasets, this pipeline performs standard online RL with real-time environment interaction and dynamic replay buffer updates.

This pipeline is located in the `online/` directory and serves as the codebase's implementation of conventional online RL algorithms for comparison with batch RL methods.

**Sources:** online/train.py, README.md, high-level system diagrams

## System Overview

The online training pipeline consists of three main components: an entry point script, agent factory, and Gin configuration files. It leverages Dopamine's standard `Runner` class for orchestration and uses standard (non-logged) replay buffers.

### Pipeline Architecture

```mermaid
graph TB
    CLI["Command Line<br/>online/train.py"]
    GIN["Gin Configs<br/>online/configs/*.gin"]
    FACTORY["create_agent()<br/>online/train.py:48-73"]
    RUNNER["run_experiment.Runner<br/>Dopamine framework"]
    
    subgraph "Agent Options"
        DQN["dqn_agent.DQNAgent"]
        C51["rainbow_agent.RainbowAgent"]
        QUANT["quantile_agent.QuantileAgent"]
        REM["multi_network_dqn_agent.MultiNetworkDQNAgent"]
    end
    
    subgraph "Environment Interaction"
        ENV["Atari Environment<br/>atari_lib"]
        BUFFER["Standard Replay Buffer<br/>WrappedReplayBuffer"]
    end
    
    CLI -->|"loads configs"| GIN
    CLI -->|"invokes"| FACTORY
    GIN -->|"configures"| FACTORY
    FACTORY -->|"instantiates one of"| DQN
    FACTORY -->|"instantiates one of"| C51
    FACTORY -->|"instantiates one of"| QUANT
    FACTORY -->|"instantiates one of"| REM
    FACTORY -->|"returns agent to"| RUNNER
    RUNNER -->|"controls"| DQN
    RUNNER -->|"controls"| C51
    RUNNER -->|"controls"| QUANT
    RUNNER -->|"controls"| REM
    DQN -->|"interacts with"| ENV
    C51 -->|"interacts with"| ENV
    QUANT -->|"interacts with"| ENV
    REM -->|"interacts with"| ENV
    DQN -->|"samples from"| BUFFER
    C51 -->|"samples from"| BUFFER
    QUANT -->|"samples from"| BUFFER
    REM -->|"samples from"| BUFFER
    ENV -->|"stores transitions in"| BUFFER
```

**Sources:** online/train.py, online/configs/, high-level system diagrams

## Entry Point and Command-Line Interface

The pipeline entry point is [online/train.py](). It defines a standard command-line interface for launching online RL experiments.

### Command-Line Flags

| Flag | Type | Purpose | Required |
|------|------|---------|----------|
| `--agent_name` | string | Agent type: 'dqn', 'c51', 'quantile', or 'rem' | No (default: 'dqn') |
| `--base_dir` | string | Base directory for checkpoints, logs, and outputs | Yes |
| `--gin_files` | multi_string | Paths to Gin configuration files | No |
| `--gin_bindings` | multi_string | Override Gin parameters from command line | No |

The `main()` function at [online/train.py:76-80]() follows a simple execution pattern:

1. Configure TensorFlow logging verbosity
2. Load Gin configuration files
3. Create a `Runner` instance with the agent factory
4. Execute the experiment via `runner.run_experiment()`

**Sources:** online/train.py:23-45, online/train.py:76-85

## Agent Factory Pattern

The `create_agent()` function at [online/train.py:48-73]() implements a factory pattern for agent instantiation. It takes a TensorFlow session, environment, and optional summary writer, then returns the appropriate agent instance based on the `--agent_name` flag.

### Agent Factory Logic

```mermaid
graph TD
    START["create_agent(sess, environment, summary_writer)"]
    CHECK["Check FLAGS.agent_name"]
    
    DQN_CHECK{"agent_name == 'dqn'"}
    C51_CHECK{"agent_name == 'c51'"}
    QUANT_CHECK{"agent_name == 'quantile'"}
    REM_CHECK{"agent_name == 'rem'"}
    
    DQN_AGENT["agent = dqn_agent.DQNAgent"]
    C51_AGENT["agent = rainbow_agent.RainbowAgent"]
    QUANT_AGENT["agent = quantile_agent.QuantileAgent"]
    REM_AGENT["agent = multi_network_dqn_agent.MultiNetworkDQNAgent"]
    ERROR["raise ValueError"]
    
    INSTANTIATE["return agent(sess, num_actions, summary_writer)"]
    
    START --> CHECK
    CHECK --> DQN_CHECK
    DQN_CHECK -->|"yes"| DQN_AGENT
    DQN_CHECK -->|"no"| C51_CHECK
    C51_CHECK -->|"yes"| C51_AGENT
    C51_CHECK -->|"no"| QUANT_CHECK
    QUANT_CHECK -->|"yes"| QUANT_AGENT
    QUANT_CHECK -->|"no"| REM_CHECK
    REM_CHECK -->|"yes"| REM_AGENT
    REM_CHECK -->|"no"| ERROR
    
    DQN_AGENT --> INSTANTIATE
    C51_AGENT --> INSTANTIATE
    QUANT_AGENT --> INSTANTIATE
    REM_AGENT --> INSTANTIATE
```

### Agent Mapping Table

| agent_name | Agent Class | Module | Description |
|------------|-------------|--------|-------------|
| `'dqn'` | `DQNAgent` | `dopamine.agents.dqn.dqn_agent` | Standard DQN with Nature CNN |
| `'c51'` | `RainbowAgent` | `dopamine.agents.rainbow.rainbow_agent` | Categorical DQN (C51 component only) |
| `'quantile'` | `QuantileAgent` | `batch_rl.multi_head.quantile_agent` | Quantile Regression DQN |
| `'rem'` | `MultiNetworkDQNAgent` | `batch_rl.multi_head.multi_network_dqn_agent` | Random Ensemble Mixture |

**Note:** For C51, the comment at [online/train.py:63]() indicates that the Gin configuration ensures only the C51 distributional component of Rainbow is active, disabling other Rainbow features.

**Sources:** online/train.py:48-73, online/train.py:25-28

## Training Execution Flow

The training process follows Dopamine's standard `Runner` execution model. The sequence diagram below illustrates the complete training lifecycle:

```mermaid
sequenceDiagram
    participant main
    participant Runner
    participant Agent
    participant Environment
    participant ReplayBuffer
    
    main->>Runner: Runner(base_dir, create_agent)
    main->>Runner: run_experiment()
    
    loop For num_iterations
        Runner->>Runner: _run_one_iteration()
        
        loop training_steps
            Runner->>Agent: _run_one_step()
            Agent->>Environment: step(action)
            Environment-->>Agent: observation, reward, done
            Agent->>ReplayBuffer: add(observation, action, reward, done)
            
            alt Update period reached
                Agent->>ReplayBuffer: sample_transition_batch()
                ReplayBuffer-->>Agent: batch
                Agent->>Agent: _train_step(batch)
                Agent->>Agent: update Q-network
            end
            
            alt Target update period reached
                Agent->>Agent: _sync_qt_ops()
                Agent->>Agent: copy online -> target network
            end
        end
        
        loop evaluation_steps
            Runner->>Agent: _run_one_episode(evaluation=True)
            Agent->>Environment: step(action) with eval epsilon
            Environment-->>Agent: observation, reward, done
        end
        
        Runner->>Runner: log statistics
        Runner->>Runner: save checkpoint
    end
```

**Sources:** online/train.py:79-80, Dopamine framework documentation

## Configuration System

Each agent type has a dedicated Gin configuration file in `online/configs/` that specifies hyperparameters and environment settings.

### DQN Configuration

[online/configs/dqn.gin]() implements the Nature DQN hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `DQNAgent.gamma` | 0.99 | Discount factor |
| `DQNAgent.update_horizon` | 1 | n-step return horizon |
| `DQNAgent.min_replay_history` | 20000 | Minimum buffer size before training |
| `DQNAgent.update_period` | 4 | Steps between gradient updates |
| `DQNAgent.target_update_period` | 8000 | Steps between target network updates |
| `DQNAgent.epsilon_train` | 0.01 | Training epsilon (after decay) |
| `DQNAgent.epsilon_eval` | 0.001 | Evaluation epsilon |
| `DQNAgent.epsilon_decay_period` | 250000 | Steps over which epsilon decays |
| `WrappedReplayBuffer.replay_capacity` | 1000000 | Maximum replay buffer size |
| `WrappedReplayBuffer.batch_size` | 32 | Minibatch size |
| `Runner.num_iterations` | 200 | Training iterations |
| `Runner.training_steps` | 250000 | Steps per iteration |
| `Runner.evaluation_steps` | 125000 | Evaluation steps per iteration |

The optimizer is configured at [online/configs/dqn.gin:17-23]() using `tf.train.RMSPropOptimizer` with learning rate 0.00025.

**Sources:** online/configs/dqn.gin

### C51 Configuration

[online/configs/c51.gin]() configures categorical distributional RL:

Key differences from DQN:
- `RainbowAgent.num_atoms = 51` - Number of distribution atoms
- `RainbowAgent.vmax = 10.0` - Maximum value support
- `RainbowAgent.replay_scheme = 'uniform'` - Disables prioritized replay
- Uses `tf.train.AdamOptimizer` instead of RMSProp
- Uses `WrappedPrioritizedReplayBuffer` (but with uniform sampling)

**Sources:** online/configs/c51.gin

### REM Configuration

[online/configs/rem.gin]() configures Random Ensemble Mixture:

Ensemble-specific parameters:
- `MultiNetworkDQNAgent.num_networks = 4` - Number of ensemble members
- `MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'` - Random convex combination
- `MultiNetworkDQNAgent.use_deep_exploration = True` - Enables exploration bonus

Uses lower learning rate (0.00005) compared to DQN for ensemble stability.

**Sources:** online/configs/rem.gin

## Supported Agents

### Agent Implementation Matrix

```mermaid
graph LR
    subgraph "Base Implementations"
        DQN["DQNAgent<br/>Standard value-based"]
        RAINBOW["RainbowAgent<br/>Distributional (C51)"]
    end
    
    subgraph "Batch RL Extensions"
        QUANT["QuantileAgent<br/>QR-DQN"]
        REM["MultiNetworkDQNAgent<br/>Ensemble with REM"]
    end
    
    DQN -->|"Nature DQN baseline"| BASELINE[/"Baseline Comparison"\]
    RAINBOW -->|"Distributional RL"| DIST[/"Distributional Methods"\]
    QUANT -->|"Quantile regression"| DIST
    REM -->|"Ensemble diversity"| ENS[/"Ensemble Methods"\]
```

### Agent Characteristics

| Agent | Algorithm | Network Type | Replay Buffer | Primary Use Case |
|-------|-----------|--------------|---------------|------------------|
| **DQNAgent** | DQN | Single Q-network | Standard circular | Baseline comparison |
| **RainbowAgent** (C51) | Categorical DQN | Distributional (51 atoms) | Uniform sampling | Distributional baseline |
| **QuantileAgent** | QR-DQN | Quantile network | Standard circular | Quantile regression |
| **MultiNetworkDQNAgent** | REM | 4 independent networks | Standard circular | Ensemble learning |

For detailed agent implementations, see:
- DQN: [6](#6)
- Quantile: [6.3](#6.3)
- Multi-Network: [6.2](#6.2)

**Sources:** online/train.py:48-73, online/configs/

## Running Online Training Experiments

### Basic Usage

```bash
python -m batch_rl.online.train \
  --agent_name=dqn \
  --base_dir=/tmp/batch_rl/online_dqn \
  --gin_files=batch_rl/online/configs/dqn.gin \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"
```

### Multi-Game Experiments

Override the game name for different Atari environments:

```bash
# Pong
python -m batch_rl.online.train \
  --agent_name=rem \
  --base_dir=/tmp/batch_rl/rem_pong \
  --gin_files=batch_rl/online/configs/rem.gin \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Pong'"

# Breakout
python -m batch_rl.online.train \
  --agent_name=rem \
  --base_dir=/tmp/batch_rl/rem_breakout \
  --gin_files=batch_rl/online/configs/rem.gin \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"
```

### Custom Hyperparameters

Override multiple Gin parameters via command line:

```bash
python -m batch_rl.online.train \
  --agent_name=dqn \
  --base_dir=/tmp/batch_rl/custom_dqn \
  --gin_files=batch_rl/online/configs/dqn.gin \
  --gin_bindings="DQNAgent.epsilon_train=0.05" \
  --gin_bindings="DQNAgent.gamma=0.95" \
  --gin_bindings="Runner.num_iterations=100"
```

**Sources:** online/train.py:33-43

## Output Directory Structure

The `--base_dir` directory contains all experiment artifacts:

```
base_dir/
├── checkpoints/          # Model checkpoints
│   ├── tf_ckpt-0
│   ├── tf_ckpt-50
│   └── ...
├── logs/                 # Training logs
│   ├── log_0.txt
│   └── log_1.txt
└── gin/                  # Resolved Gin configuration
    └── config.gin
```

**Sources:** Dopamine framework documentation, online/train.py

## Differences from Other Pipelines

### Comparison with Data Collection Pipeline ([3.1](#3.1))

| Aspect | Online Training | Data Collection |
|--------|----------------|-----------------|
| **Primary Goal** | Train agents online | Collect datasets for offline RL |
| **Entry Point** | `online/train.py` | `baselines/train.py` |
| **Agent Types** | Standard agents | Logged agents |
| **Replay Buffers** | Standard buffers | Logged buffers (with disk persistence) |
| **Output** | Trained model checkpoints | Replay datasets on disk |

### Comparison with Offline Training Pipeline ([3.2](#3.2))

| Aspect | Online Training | Offline Training |
|--------|----------------|------------------|
| **Primary Goal** | Learn via environment interaction | Learn from fixed datasets |
| **Entry Point** | `online/train.py` | `fixed_replay/train.py` |
| **Data Source** | Live environment | Pre-collected replay datasets |
| **Replay Buffers** | Dynamic, circular | Fixed, read-only |
| **Environment Interaction** | Yes | No |

**Sources:** High-level system diagrams, README.md

## Integration with Dopamine Framework

The online training pipeline delegates most execution logic to Dopamine's `run_experiment.Runner` class. This provides:

- **Iteration Management:** Alternating training and evaluation phases
- **Checkpoint Persistence:** Automatic model saving and restoration
- **Logging Infrastructure:** Statistics collection and file I/O
- **Episode Management:** Handling environment resets and episode boundaries

The pipeline's `create_agent()` function serves as an adapter between the command-line interface and Dopamine's agent creation pattern, specified at [online/train.py:79]().

**Sources:** online/train.py:29-30, online/train.py:79-80

---

# Page: DQN Replay Dataset

# DQN Replay Dataset

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation for the DQN Replay Dataset, a publicly available collection of offline reinforcement learning data for Atari 2600 games. The dataset contains approximately 50 million experience transitions per game, collected during the training of DQN agents across 60 Atari games.

For information about how to train agents using this dataset, see [Offline Training Pipeline](#3.2). For details on the replay buffer infrastructure used to load this data, see [Fixed Replay Buffers](#5.2). For instructions on generating similar datasets, see [Data Collection Pipeline](#3.1).

**Sources:** [README.md:42-99]()

---

## Dataset Overview

The DQN Replay Dataset is a large-scale collection of logged experience tuples from Deep Q-Network (DQN) agents trained on Atari 2600 games. The dataset serves as a benchmark for offline reinforcement learning (batch RL) research, enabling reproducible evaluation of algorithms that learn from fixed, pre-collected data without additional environment interaction.

### Key Characteristics

| Property | Value |
|----------|-------|
| Number of games | 60 Atari 2600 games |
| Transitions per game | ~50 million |
| Collection method | Online DQN training |
| Training duration | 200 million frames |
| Frame skipping | 4 frames per action |
| Sticky actions | 25% probability (0.25) |
| Data format | Experience tuples: (observation, action, reward, next observation) |
| Storage location | `gs://atari-replay-datasets/dqn/` |

The dataset enables research on questions such as: Can offline RL algorithms learn effective policies from imperfect logged data? How do different algorithmic choices affect performance when environment interaction is not available?

**Sources:** [README.md:42-74]()

---

## Dataset Architecture

The following diagram shows how the DQN Replay Dataset fits into the overall data flow:

```mermaid
graph TB
    subgraph "Collection Phase"
        Train["baselines/train.py<br/>Online DQN Training"]
        LogAgent["LoggedDQNAgent<br/>LoggedQuantileAgent"]
        LogBuf["OutOfGraphLoggedReplayBuffer<br/>Periodically saves to disk"]
        
        Train -->|"creates"| LogAgent
        LogAgent -->|"writes experiences to"| LogBuf
        LogBuf -->|"saves every N transitions"| DiskSave["Checkpoint files<br/>$store$.{suffix}.gz"]
    end
    
    subgraph "Storage"
        DiskSave -->|"uploaded to"| GCS["gs://atari-replay-datasets/dqn/<br/>60 games × ~50M transitions each"]
    end
    
    subgraph "Usage Phase"
        GCS -->|"downloaded via gsutil"| LocalDir["Local data_dir/<br/>GAME_NAME/SUFFIX/replay_logs/"]
        LocalDir -->|"loaded by"| FRB["FixedReplayBuffer<br/>Manages multiple checkpoints"]
        FRB -->|"provides transitions to"| OfflineAgent["Fixed Replay Agents<br/>Train without environment"]
    end
    
    Train -.->|"200M frames"| Env["Atari Environment<br/>Sticky actions: 0.25"]
```

**Sources:** [README.md:42-74](), Diagram 1 from provided context

---

## Data Collection Process

The dataset was generated using the following protocol:

### Training Configuration

1. **Agent**: Standard DQN agent with Nature CNN architecture
2. **Training length**: 200 million frames per game (standard Atari protocol)
3. **Frame skipping**: Each selected action is repeated for 4 consecutive frames
4. **Sticky actions**: 25% probability that the environment executes the previous action instead of the new action
5. **Logging**: All experience tuples are saved during training

This results in approximately 50 million logged transitions per game (200M frames ÷ 4 frame skip = 50M transitions).

### Collection Code

The data collection uses logged replay buffers that periodically serialize experiences to disk:

```mermaid
graph LR
    Agent["DQN Agent<br/>selects actions"]
    Env["Atari Environment<br/>executes actions"]
    LogBuf["OutOfGraphLoggedReplayBuffer<br/>stores & logs"]
    Disk["Checkpoint Files<br/>replay_logs/"]
    
    Agent -->|"action"| Env
    Env -->|"observation, reward, terminal"| LogBuf
    LogBuf -->|"periodically saves"| Disk
    LogBuf -->|"samples for training"| Agent
```

The collection process can be replicated using [`batch_rl/baselines/train.py`](https://github.com/google-research/batch_rl/blob/master/batch_rl/baselines/train.py:1-200)() with logged agent variants.

**Sources:** [README.md:44-74]()

---

## Dataset Storage Organization

### Directory Structure

The dataset is organized hierarchically in Google Cloud Storage:

```
gs://atari-replay-datasets/
└── dqn/
    ├── Pong/
    │   ├── 1/
    │   │   └── replay_logs/
    │   │       ├── $store$_action_ckpt.0.gz
    │   │       ├── $store$_observation_ckpt.0.gz
    │   │       ├── $store$_reward_ckpt.0.gz
    │   │       ├── $store$_terminal_ckpt.0.gz
    │   │       ├── $store$_add_count_ckpt.0.gz
    │   │       ├── $store$_invalid_range_ckpt.0.gz
    │   │       ├── $store$_action_ckpt.1.gz
    │   │       └── ...
    │   ├── 2/
    │   └── ...
    ├── Breakout/
    │   └── 1/
    │       └── replay_logs/
    ├── SpaceInvaders/
    └── [58 other games]/
```

### Checkpoint Files

Each checkpoint (identified by a suffix number) consists of 6-7 compressed files:

| File Pattern | Content | Data Type |
|-------------|---------|-----------|
| `$store$_observation_ckpt.{N}.gz` | Game observations (84×84 grayscale images) | uint8 arrays |
| `$store$_action_ckpt.{N}.gz` | Selected actions | int32 values |
| `$store$_reward_ckpt.{N}.gz` | Received rewards | float32 values |
| `$store$_terminal_ckpt.{N}.gz` | Episode termination flags | bool values |
| `$store$_add_count_ckpt.{N}.gz` | Buffer position counter | int64 value |
| `$store$_invalid_range_ckpt.{N}.gz` | Invalid transition ranges | array of ranges |

The checkpoint suffix `{N}` typically ranges from 0 to 49, representing different stages of the 200M frame collection process.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:109-127]()

---

## Downloading the Dataset

### Prerequisites

Install Google Cloud Storage utilities:

```bash
# Installation instructions at:
# https://cloud.google.com/storage/docs/gsutil_install
```

### Download Complete Dataset

To download all games (~several TB of data):

```bash
gsutil -m cp -R gs://atari-replay-datasets/dqn ./
```

The `-m` flag enables parallel multi-threaded/multi-processing for faster downloads.

### Download Single Game

To download data for a specific game (e.g., Pong):

```bash
gsutil -m cp -R gs://atari-replay-datasets/dqn/Pong ./
```

### Download Specific Run

To download a specific checkpoint/run (e.g., run 1 of Pong):

```bash
export DATA_DIR="/path/to/data"
mkdir -p $DATA_DIR/Pong
gsutil -m cp -R gs://atari-replay-datasets/dqn/Pong/1 $DATA_DIR/Pong
```

After downloading, the data will be available at `$DATA_DIR/Pong/1/replay_logs/`.

**Sources:** [README.md:50-66]()

---

## Loading and Using the Dataset

### FixedReplayBuffer Class

The dataset is loaded using the `FixedReplayBuffer` class, which manages pre-collected replay data:

```mermaid
graph TB
    subgraph "Initialization"
        Init["FixedReplayBuffer.__init__<br/>data_dir, replay_suffix"]
        GetCkpts["_get_checkpoint_suffixes()<br/>Scans for .gz files"]
        
        Init --> GetCkpts
        GetCkpts --> CheckSuffix{"replay_suffix<br/>specified?"}
    end
    
    subgraph "Single Buffer Mode"
        CheckSuffix -->|"Yes"| LoadSingle["load_single_buffer(suffix)<br/>Loads one checkpoint"]
        LoadSingle --> Buffer1["OutOfGraphReplayBuffer<br/>Ready for sampling"]
    end
    
    subgraph "Multi Buffer Mode"
        CheckSuffix -->|"No"| LoadMulti["_load_replay_buffers(num_buffers)<br/>Random selection"]
        LoadMulti --> ThreadPool["ThreadPoolExecutor<br/>Parallel loading"]
        ThreadPool --> BufferN["Multiple OutOfGraphReplayBuffer<br/>Random sampling"]
    end
    
    Buffer1 --> Sample["sample_transition_batch()<br/>Returns training batch"]
    BufferN --> Sample
```

### Basic Usage Pattern

Loading a single checkpoint:

```python
# Configuration typically done via Gin
fixed_buffer = FixedReplayBuffer(
    data_dir="$DATA_DIR/Pong/1",
    replay_suffix=0,  # Load checkpoint 0
    observation_shape=(84, 84),
    stack_size=4,
    replay_capacity=1000000,
    batch_size=32
)

# Sample transitions for training
batch = fixed_buffer.sample_transition_batch(batch_size=32)
```

Loading multiple checkpoints for diversity:

```python
# Don't specify replay_suffix to enable multi-buffer mode
fixed_buffer = FixedReplayBuffer(
    data_dir="$DATA_DIR/Pong/1",
    replay_suffix=None,  # Random checkpoint selection
    # ... other parameters
)

# Reload different checkpoint after some iterations
fixed_buffer.reload_buffer(num_buffers=1)
```

### Checkpoint Suffix Selection

The `_get_checkpoint_suffixes()` method determines which checkpoints to load:

- Scans the `data_dir` for `.gz` files
- Validates each checkpoint has 6-7 required files (action, observation, reward, terminal, add_count, invalid_range)
- Supports `replay_file_start_index` and `replay_file_end_index` to restrict the range of checkpoints
- Returns sorted list of valid checkpoint suffixes

### Memory Optimization

The `_load_buffer()` method includes memory optimization:

```python
# From fixed_replay_buffer.py:92-96
replay_capacity = replay_buffer._replay_capacity
for name, array in replay_buffer._store.items():
    # Frees unused RAM if replay_capacity is smaller than 1M
    replay_buffer._store[name] = array[:replay_capacity + 4].copy()
```

This ensures that if you specify a smaller `replay_capacity` than the full buffer size, only the necessary data is kept in memory.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]()

---

## Integration with Training

The following diagram shows how the dataset integrates with the offline training pipeline:

```mermaid
graph LR
    subgraph "Configuration"
        GinConfig["fixed_replay/configs/dqn.gin<br/>Specifies data_dir, replay_suffix"]
    end
    
    subgraph "Training Script"
        Train["fixed_replay/train.py<br/>create_agent()"]
        Train -->|"creates"| Agent["FixedReplayDQNAgent<br/>or other variant"]
    end
    
    subgraph "Data Loading"
        Agent -->|"uses"| WrappedFRB["WrappedFixedReplayBuffer<br/>TF graph integration"]
        WrappedFRB -->|"wraps"| FRB["FixedReplayBuffer<br/>Manages checkpoints"]
        FRB -->|"loads from"| Dataset["DQN Replay Dataset<br/>$DATA_DIR/GAME/RUN/replay_logs/"]
    end
    
    subgraph "Training Loop"
        Runner["FixedReplayRunner<br/>Orchestrates training"]
        Runner -->|"_run_train_phase()"| Agent
        Agent -->|"_train_step()"| Sample["Sample batch from buffer"]
        Sample -->|"Update network"| Agent
    end
    
    GinConfig -.->|"configures"| Train
    GinConfig -.->|"configures"| WrappedFRB
```

### Example Training Command

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl \
  --replay_dir=$DATA_DIR/Pong/1 \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin'
```

The `--replay_dir` parameter specifies where the downloaded dataset is located, and the Gin config file specifies additional parameters like which checkpoint suffix to load.

**Sources:** [README.md:173-205](), Diagram 4 from provided context

---

## Important Considerations

### Atari ROM Version Compatibility

⚠️ **Critical**: The DQN Replay Dataset was generated using legacy Atari ROMs that differ from current versions.

| Requirement | Version | Reason |
|------------|---------|--------|
| `atari-py` | `<= 0.2.5` | Dataset uses legacy ROM set |
| `gym` | `<= 0.19.0` | Higher versions don't support `atari-py` |

**Problem**: Training with incompatible ROM versions creates train/evaluation mismatches, leading to incorrect performance measurements.

**Solutions**:

1. **Recommended**: Use compatible versions:
   ```bash
   pip install atari-py==0.2.5 gym==0.19.0
   ```

2. **Advanced**: Use modern `ale-py` with legacy ROMs:
   ```python
   import ale_py.roms
   # Manually download legacy ROM from atari-py==0.2.5
   ale_py.roms.Breakout = path_to_legacy_breakout_bin
   ```

   Note: This is an ad-hoc workaround that may break in future `ale-py` versions.

**Sources:** [README.md:23-35]()

### Memory Management

Loading the full 50M transition dataset can cause RAM errors. See [batch_rl issue #10](https://github.com/google-research/batch_rl/issues/10) for solutions:

1. **Use smaller replay capacity**:
   ```python
   # In Gin config or code
   replay_capacity=500000  # Instead of 1000000
   ```

2. **Load specific checkpoint ranges**:
   ```python
   FixedReplayBuffer(
       data_dir=data_dir,
       replay_file_start_index=0,
       replay_file_end_index=25  # Only load first half
   )
   ```

3. **Use single checkpoint mode**:
   ```python
   FixedReplayBuffer(
       data_dir=data_dir,
       replay_suffix=0  # Load only checkpoint 0
   )
   ```

The memory optimization in `_load_buffer()` ensures that specifying a smaller `replay_capacity` actually reduces RAM usage by truncating loaded arrays.

**Sources:** [README.md:36-37](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:92-96]()

---

## Research Applications

The DQN Replay Dataset has been used in numerous offline RL publications:

### Notable Papers

| Publication | Focus Area |
|------------|------------|
| [An Optimistic Perspective on Offline RL](https://arxiv.org/abs/1907.04543) (ICML 2020) | Original benchmark paper |
| [Conservative Q-Learning](https://arxiv.org/abs/2006.04779) | Conservative offline RL algorithms |
| [RL Unplugged](https://arxiv.org/abs/2006.13888) | Comprehensive offline RL benchmark suite |
| [Decision Transformer](https://arxiv.org/abs/2106.01345) | Sequence modeling for RL |
| [Revisiting Fundamentals of Experience Replay](https://arxiv.org/abs/2007.06700) | Replay buffer analysis |
| [DR3](https://arxiv.org/abs/2112.04716) | Value-based RL regularization |
| [Multi-Game Decision Transformers](https://arxiv.org/abs/2205.15241) | Multi-task offline RL |

### Citation

When using this dataset, please cite:

```bibtex
@inproceedings{agarwal2020optimistic,
  title={An Optimistic Perspective on Offline Reinforcement Learning},
  author={Agarwal, Rishabh and Schuurmans, Dale and Norouzi, Mohammad},
  journal={International Conference on Machine Learning},
  year={2020}
}
```

**Sources:** [README.md:76-90](), [README.md:228-239]()

---

## Dataset Statistics and Quality

### Data Distribution

The dataset represents the experience distribution of a DQN agent during its training trajectory:

```mermaid
graph LR
    Early["Early Training<br/>0-10M frames<br/>Exploratory behavior<br/>High epsilon"]
    Mid["Mid Training<br/>10M-100M frames<br/>Learning phase<br/>Decreasing epsilon"]
    Late["Late Training<br/>100M-200M frames<br/>Near-optimal behavior<br/>Low epsilon"]
    
    Early -->|"More random actions"| Mid
    Mid -->|"Improving policy"| Late
```

This creates a natural curriculum in the data, with transitions ranging from random exploration to near-optimal policy execution. The checkpoint suffixes roughly correspond to different stages of this training process.

### Performance Characteristics

The dataset enables batch RL agents to achieve performance competitive with or exceeding online DQN on many games. Key factors:

- **Data quantity**: 50M transitions provide substantial coverage
- **Data diversity**: Sticky actions and epsilon-greedy exploration ensure state-action coverage
- **Data quality**: Collected from progressively improving DQN policy
- **Reproducibility**: Fixed dataset enables fair algorithm comparisons

**Sources:** [README.md:100-107](), Provided diagrams

---

## File Format Details

### Store File Structure

Each checkpoint file follows Dopamine's `circular_replay_buffer.STORE_FILENAME_PREFIX` naming convention:

```python
# Pattern: $store$_{component}_ckpt.{suffix}.gz
STORE_FILENAME_PREFIX = '$store$'
```

### Array Shapes

For standard Atari configuration:

| Component | Shape per transition | Total array shape |
|-----------|---------------------|-------------------|
| Observation | (84, 84) | (replay_capacity, 84, 84) |
| Action | scalar | (replay_capacity,) |
| Reward | scalar | (replay_capacity,) |
| Terminal | scalar (bool) | (replay_capacity,) |

The observations are stored as uint8 grayscale images (values 0-255) and are stacked by the agent to form (84, 84, 4) inputs representing 4 consecutive frames.

### Compression

All files use gzip compression (`.gz` extension) to reduce storage requirements. The `FixedReplayBuffer` automatically handles decompression when loading.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:33](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:109-116]()

---

## Validation and Testing

### Verifying Download

After downloading, verify the checkpoint structure:

```bash
ls $DATA_DIR/Pong/1/replay_logs/
# Should see files like:
# $store$_action_ckpt.0.gz
# $store$_observation_ckpt.0.gz
# ... (6-7 files per checkpoint)
```

### Testing with Sample Code

Basic test to ensure data loads correctly:

```bash
cd batch_rl
export DATA_DIR="/path/to/data"

# Download sample data
mkdir -p $DATA_DIR/Pong
gsutil -m cp -R gs://atari-replay-datasets/dqn/Pong/1 $DATA_DIR/Pong

# Run test
python -um batch_rl.tests.fixed_replay_runner_test \
  --replay_dir=$DATA_DIR/Pong/1
```

This test verifies that:
1. Checkpoint files can be located and loaded
2. `FixedReplayBuffer` initializes correctly
3. Transitions can be sampled
4. A `FixedReplayDQNAgent` can train on the data

**Sources:** [README.md:155-171]()

---

## Summary

The DQN Replay Dataset provides:

- **Scale**: ~50M transitions × 60 games = ~3 billion total transitions
- **Accessibility**: Public GCS bucket with easy download via `gsutil`
- **Quality**: Collected from trained DQN agents with proper exploration
- **Infrastructure**: Complete loading and training infrastructure via `FixedReplayBuffer` and Fixed Replay agents
- **Research Impact**: Used in 15+ published papers on offline RL

This dataset enables reproducible offline RL research by providing standardized benchmark data that eliminates environment interaction variability.

**Sources:** [README.md:1-247](), All diagrams

---

# Page: Replay Buffer Infrastructure

# Replay Buffer Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py](batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py)
- [batch_rl/baselines/replay_memory/logged_replay_buffer.py](batch_rl/baselines/replay_memory/logged_replay_buffer.py)
- [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the replay buffer infrastructure in the batch_rl repository. It explains how different buffer types are organized, their inheritance relationships, and how they integrate with the data collection and offline training pipelines. 

For detailed implementation specifics of logged buffers used during data collection, see [Logged Replay Buffers](#5.1). For fixed replay buffer details used during offline training, see [Fixed Replay Buffers](#5.2).

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py, batch_rl/baselines/replay_memory/logged_replay_buffer.py, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py

---

## Architectural Overview

The replay buffer infrastructure implements a three-tier architecture that enables the separation of data collection from offline training:

| Tier | Component | Purpose | Key Feature |
|------|-----------|---------|-------------|
| **Base** | Dopamine buffers | Core sampling and storage | Circular buffer with uniform or prioritized sampling |
| **Logging** | Logged buffers | Data collection | Periodic serialization to disk when full |
| **Fixed** | Fixed buffers | Offline training | Load pre-collected data from disk |

Each tier builds upon the previous layer, with logged buffers extending Dopamine's base functionality to add persistence, and fixed buffers providing read-only access to the serialized data.

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170, batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89

---

## Buffer Type Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Classes"
        OGRB["OutOfGraphReplayBuffer<br/>(dopamine.replay_memory)"]
        OGPRB["OutOfGraphPrioritizedReplayBuffer<br/>(dopamine.replay_memory)"]
    end
    
    subgraph "Logging Extensions"
        OGLRB["OutOfGraphLoggedReplayBuffer<br/>logged_replay_buffer.py:36"]
        OGLPRB["OutOfGraphLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py:39"]
        
        OGRB -->|"extends"| OGLRB
        OGPRB -->|"extends"| OGLPRB
    end
    
    subgraph "Fixed Replay Infrastructure"
        FRB["FixedReplayBuffer<br/>fixed_replay_buffer.py:36"]
        
        OGRB -.->|"loads and manages"| FRB
    end
    
    subgraph "TensorFlow Integration Wrappers"
        WRB["WrappedReplayBuffer<br/>(dopamine.replay_memory)"]
        WLRB["WrappedLoggedReplayBuffer<br/>logged_replay_buffer.py:93"]
        WLPRB["WrappedLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py:94"]
        WFRB["WrappedFixedReplayBuffer<br/>fixed_replay_buffer.py:174"]
        
        WRB -->|"extends"| WLRB
        WRB -->|"extends"| WLPRB
        WRB -->|"extends"| WFRB
        
        WLRB -->|"wraps"| OGLRB
        WLPRB -->|"wraps"| OGLPRB
        WFRB -->|"wraps"| FRB
    end
    
    subgraph "Agent Integration"
        LA["Logged Agents<br/>(baselines/agents/)"]
        FA["Fixed Replay Agents<br/>(fixed_replay/agents/)"]
        
        WLRB -.->|"used by"| LA
        WLPRB -.->|"used by"| LA
        WFRB -.->|"used by"| FA
    end
```

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-137, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-165, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-219

---

## Base Dopamine Buffer Classes

All buffer implementations inherit from or utilize Dopamine's base replay buffer classes:

### OutOfGraphReplayBuffer

The foundation class implementing a circular buffer with uniform random sampling. Key characteristics:

- **Circular storage**: Overwrites oldest experiences when capacity is reached
- **Transition storage**: Stores observations, actions, rewards, terminals
- **Sampling**: Provides uniform random batch sampling
- **Checkpointing**: Can save/load buffer state

### OutOfGraphPrioritizedReplayBuffer

Extends `OutOfGraphReplayBuffer` with prioritized experience replay:

- **TD-error prioritization**: Samples transitions proportional to their TD-error
- **Priority management**: `set_priority()` and `get_priority()` methods
- **Importance sampling**: Weighted sampling with bias correction

These base classes are defined in the Dopamine framework and are not modified by batch_rl. All custom buffer types in this repository build upon these foundations.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:26-27, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:28-29

---

## Logged Replay Buffers

Logged buffers extend Dopamine's base buffers to add automatic disk serialization during data collection. They are used by logged agents in the data collection pipeline.

### Core Classes

- `OutOfGraphLoggedReplayBuffer` [batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89]()
- `OutOfGraphLoggedPrioritizedReplayBuffer` [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-90]()

### Key Behavior

Both logged buffer types implement the same persistence pattern:

1. **Automatic logging**: When the buffer reaches capacity (add_count % capacity == capacity - 1), it automatically serializes to disk
2. **Checkpoint naming**: Files are saved with incrementing suffixes in the format `STORE_FILENAME_PREFIX.{suffix}.gz`
3. **Complete state capture**: All buffer state (observations, actions, rewards, terminals, metadata) is serialized
4. **Final buffer logging**: `log_final_buffer()` method saves partial buffer at training end

The logged buffers create the DQN Replay Dataset used for offline training. For detailed implementation information, see [Logged Replay Buffers](#5.1).

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-90

---

## Fixed Replay Buffers

Fixed replay buffers load and manage pre-collected replay data for batch RL. Unlike logged buffers, they provide read-only access and never interact with the environment.

### Core Class

`FixedReplayBuffer` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]() is a composite object that manages one or more `OutOfGraphReplayBuffer` instances loaded from disk.

### Architecture Pattern

The fixed buffer uses a composition pattern rather than inheritance:

```mermaid
graph LR
    FRB["FixedReplayBuffer"]
    DS["Disk Storage<br/>(data_dir)"]
    OGRB1["OutOfGraphReplayBuffer<br/>instance 1"]
    OGRB2["OutOfGraphReplayBuffer<br/>instance 2"]
    OGRB3["OutOfGraphReplayBuffer<br/>instance N"]
    
    DS -->|"_load_buffer(suffix)"| OGRB1
    DS -->|"_load_buffer(suffix)"| OGRB2
    DS -->|"_load_buffer(suffix)"| OGRB3
    
    OGRB1 -->|"managed by"| FRB
    OGRB2 -->|"managed by"| FRB
    OGRB3 -->|"managed by"| FRB
    
    FRB -->|"sample_transition_batch()"| CLIENT["Agent"]
```

### Key Capabilities

- **Single buffer mode**: Load specific checkpoint via `replay_suffix` parameter
- **Multi-buffer mode**: Load multiple checkpoints and sample uniformly across them
- **Lazy loading**: Buffers loaded in parallel using `ThreadPoolExecutor` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:136-147]()
- **Memory optimization**: Arrays trimmed to actual capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:96]()
- **No-op mutations**: `add()`, `save()`, `load()` methods are no-ops since buffer is read-only

For detailed usage and configuration, see [Fixed Replay Buffers](#5.2).

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170

---

## TensorFlow Graph Integration: Wrapped Buffers

All buffer types provide wrapped variants that integrate with TensorFlow's computational graph via `tf.py_func` calls. This enables efficient GPU-accelerated training.

### Wrapping Pattern

Each buffer type has a corresponding wrapped variant:

| Base Buffer | Wrapped Variant |
|-------------|-----------------|
| `OutOfGraphLoggedReplayBuffer` | `WrappedLoggedReplayBuffer` |
| `OutOfGraphLoggedPrioritizedReplayBuffer` | `WrappedLoggedPrioritizedReplayBuffer` |
| `FixedReplayBuffer` | `WrappedFixedReplayBuffer` |

### Implementation Structure

```mermaid
graph TB
    subgraph "TensorFlow Graph"
        TFOps["TensorFlow Operations"]
        TFPyFunc["tf.py_func calls"]
    end
    
    subgraph "Wrapped Buffer Layer"
        WLRB["WrappedLoggedReplayBuffer<br/>logged_replay_buffer.py:93"]
        WFRB["WrappedFixedReplayBuffer<br/>fixed_replay_buffer.py:174"]
    end
    
    subgraph "Python Buffer Layer"
        OGLRB["OutOfGraphLoggedReplayBuffer"]
        FRB["FixedReplayBuffer"]
    end
    
    TFOps -->|"calls"| TFPyFunc
    TFPyFunc -->|"invokes"| WLRB
    TFPyFunc -->|"invokes"| WFRB
    
    WLRB -->|"wrapped_memory"| OGLRB
    WFRB -->|"wrapped_memory"| FRB
```

### Wrapper Responsibilities

Wrapped buffers inherit from `circular_replay_buffer.WrappedReplayBuffer` and:

1. **Create underlying buffer**: Instantiate the appropriate out-of-graph buffer with correct parameters
2. **Setup staging**: Configure optional TensorFlow staging area for batch prefetching
3. **Expose TF operations**: Provide graph operations like `sample_transition_batch` that call Python code
4. **Configure Gin bindings**: Use `@gin.configurable` with appropriate denylists for RL-specific parameters

The wrapped buffer constructor pattern is consistent across all types [batch_rl/baselines/replay_memory/logged_replay_buffer.py:96-136](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:177-218]().

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:93-137, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:94-165, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:174-219

---

## Data Flow Architecture

The following diagram illustrates how data flows through the buffer infrastructure from collection to offline training:

```mermaid
graph TB
    subgraph "Data Collection Phase"
        LA["Logged Agent<br/>(baselines/agents/)"]
        WLRB["WrappedLoggedReplayBuffer"]
        OGLRB["OutOfGraphLoggedReplayBuffer"]
        
        LA -->|"add(obs, action, reward, terminal)"| WLRB
        WLRB -->|"delegates to"| OGLRB
        OGLRB -->|"when full (capacity-1)"| LOG["_log_buffer()"]
        LOG -->|"writes checkpoints"| DISK
    end
    
    subgraph "Persistent Storage"
        DISK["Disk Storage<br/>{log_dir}/*.gz files"]
        FILES["$STORE_observation.{n}.gz<br/>$STORE_action.{n}.gz<br/>$STORE_reward.{n}.gz<br/>$STORE_terminal.{n}.gz<br/>add_count.{n}.gz<br/>invalid_range.{n}.gz"]
        
        DISK -->|"contains"| FILES
    end
    
    subgraph "Offline Training Phase"
        WFRB["WrappedFixedReplayBuffer"]
        FRB["FixedReplayBuffer"]
        OGRB["OutOfGraphReplayBuffer<br/>instances"]
        FA["Fixed Replay Agent<br/>(fixed_replay/agents/)"]
        
        DISK -->|"_load_buffer(suffix)"| FRB
        FRB -->|"manages"| OGRB
        FRB -->|"wrapped by"| WFRB
        WFRB -->|"sample_transition_batch()"| FA
    end
```

### Data Collection Flow

1. Agent calls `add()` on wrapped buffer during environment interaction
2. Wrapped buffer delegates to underlying logged buffer
3. Logged buffer maintains circular storage in memory
4. When buffer reaches capacity, `_log_buffer()` is triggered [batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80]()
5. All buffer state serialized to gzipped files with incrementing suffix
6. Process continues, creating multiple checkpoint files

### Offline Training Flow

1. `FixedReplayBuffer` initialized with `data_dir` and optional `replay_suffix`
2. `_get_checkpoint_suffixes()` scans directory for valid checkpoints [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127]()
3. One or more checkpoints loaded into `OutOfGraphReplayBuffer` instances
4. Agent samples from fixed buffer, which randomly selects among loaded buffers
5. No new data added; buffer state remains constant throughout training

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-80, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:64-148

---

## Checkpoint File Format

All buffer types use a consistent file format for persistence:

### File Naming Convention

Files follow the pattern: `{attribute_name}.{suffix}.gz`

Where `suffix` is an integer representing the checkpoint number (0, 1, 2, ...).

### Standard Files Per Checkpoint

A complete checkpoint consists of 6 or 7 files:

| Filename Pattern | Content | Format |
|-----------------|---------|--------|
| `$STORE_observation.{n}.gz` | Observation frames | NumPy array (uint8) |
| `$STORE_action.{n}.gz` | Action indices | NumPy array (int32) |
| `$STORE_reward.{n}.gz` | Reward values | NumPy array (float32) |
| `$STORE_terminal.{n}.gz` | Terminal flags | NumPy array (bool) |
| `add_count.{n}.gz` | Total transitions added | NumPy scalar |
| `invalid_range.{n}.gz` | Invalid index range | NumPy array |
| `priorities.{n}.gz` | TD-error priorities (prioritized only) | NumPy array (float) |

The `$STORE_` prefix (defined as `STORE_FILENAME_PREFIX`) indicates the attribute is stored in the buffer's `_store` dictionary [batch_rl/baselines/replay_memory/logged_replay_buffer.py:71-73]().

### Checkpoint Validation

`FixedReplayBuffer._get_checkpoint_suffixes()` validates checkpoints by counting files: a valid checkpoint has exactly 6 or 7 files (7 if prioritized) [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:116]().

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127

---

## Configuration via Gin

All wrapped buffer classes are configured via Gin with consistent parameter patterns:

### Standard Parameters

The following parameters are denylisted (cannot be set via Gin) because they're provided by the agent:

- `observation_shape`: Shape of observation space
- `stack_size`: Number of frames to stack
- `update_horizon`: N-step return horizon
- `gamma`: Discount factor

### Configurable Parameters

Common configurable parameters across all buffer types:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `replay_capacity` | 1000000 | Maximum number of transitions stored |
| `batch_size` | 32 | Number of transitions per batch |
| `use_staging` | True | Use TensorFlow staging for prefetch |
| `max_sample_attempts` | 1000 | Maximum attempts to sample valid transition |
| `observation_dtype` | np.uint8 | Data type for observations |
| `action_dtype` | np.int32 | Data type for actions |
| `reward_dtype` | np.float32 | Data type for rewards |

### Buffer-Specific Parameters

**Logged Buffers:**
- `log_dir`: Directory to save checkpoint files

**Fixed Buffers:**
- `data_dir`: Directory containing checkpoint files
- `replay_suffix`: Specific checkpoint to load (optional)
- `replay_file_start_index`: Starting checkpoint index (default: 0)
- `replay_file_end_index`: Ending checkpoint index (default: all)

Example Gin configuration:

```gin
WrappedFixedReplayBuffer.replay_capacity = 1000000
WrappedFixedReplayBuffer.batch_size = 32
WrappedFixedReplayBuffer.data_dir = '/path/to/replay/data'
```

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:91-93, batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-174

---

## Key Design Decisions

### 1. Composition Over Inheritance (Fixed Buffers)

`FixedReplayBuffer` composes multiple `OutOfGraphReplayBuffer` instances rather than inheriting from them [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-38](). This design:

- Allows loading multiple checkpoints simultaneously
- Enables uniform sampling across different training stages
- Provides flexibility to reload buffers during training
- Separates loading logic from sampling logic

### 2. Automatic Logging on Capacity

Logged buffers automatically serialize when full rather than requiring explicit save calls [batch_rl/baselines/replay_memory/logged_replay_buffer.py:52-54](). This ensures:

- No data loss during long training runs
- Consistent checkpoint intervals
- Minimal code changes to standard RL training loops

### 3. No-Op Mutations in Fixed Buffers

Fixed buffers implement `add()`, `save()`, and `load()` as no-ops [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:157-169](). This:

- Maintains interface compatibility with standard buffers
- Makes fixed replay agents drop-in replacements for online agents
- Prevents accidental buffer modification

### 4. Parallel Buffer Loading

Multiple checkpoints are loaded using `ThreadPoolExecutor` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:136-147](). This:

- Reduces startup time for multi-buffer experiments
- Leverages I/O parallelism
- Improves user experience during iterative development

### 5. Memory Optimization

Loaded arrays are copied and trimmed to actual capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:96](). This:

- Reduces memory footprint when using smaller replay capacities
- Enables loading multiple buffers on memory-constrained systems
- Improves cache efficiency during sampling

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170, batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-89

---

## Integration with Training Pipelines

### Data Collection Pipeline

1. `baselines/train.py` creates a logged agent
2. Agent receives `WrappedLoggedReplayBuffer` or `WrappedLoggedPrioritizedReplayBuffer`
3. During training, buffer automatically logs to disk when full
4. At training end, `log_final_buffer()` saves partial buffer

### Offline Training Pipeline

1. `fixed_replay/train.py` creates a fixed replay agent
2. Agent receives `WrappedFixedReplayBuffer` configured with dataset directory
3. Buffer loads specified checkpoints during initialization
4. Agent samples from fixed buffer throughout training (no environment interaction)
5. Optional: `reload_buffer()` can load different checkpoints mid-training [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163]()

**Sources:** batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163, batch_rl/baselines/replay_memory/logged_replay_buffer.py:82-88

---

# Page: Logged Replay Buffers

# Logged Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py](batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py)
- [batch_rl/baselines/replay_memory/logged_replay_buffer.py](batch_rl/baselines/replay_memory/logged_replay_buffer.py)

</details>



## Purpose and Scope

This document describes the logged replay buffer implementations that enable data collection for batch reinforcement learning. Logged replay buffers extend Dopamine's base replay buffers with automatic disk persistence, writing experiences to storage as they are collected. These buffers are used during the data collection phase to create the DQN Replay Dataset.

For information about loading and using pre-collected replay data, see [Fixed Replay Buffers](#5.2). For details on the agents that use logged buffers, see [Data Collection Pipeline](#3.1).

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py

---

## Overview

Logged replay buffers serve as the data collection mechanism for offline RL research. They intercept the standard replay buffer workflow to persistently save experiences to disk. The core behavior is simple: whenever the buffer fills to capacity, it serializes all stored experiences to the filesystem before continuing to collect new data.

Two variants exist to match Dopamine's replay buffer types:

| Buffer Type | Base Class | Purpose |
|------------|------------|---------|
| `OutOfGraphLoggedReplayBuffer` | `OutOfGraphReplayBuffer` | Standard uniform sampling with logging |
| `OutOfGraphLoggedPrioritizedReplayBuffer` | `OutOfGraphPrioritizedReplayBuffer` | Prioritized sampling with logging |

Each variant also has a `Wrapped` version that integrates with TensorFlow's graph execution model for efficient batch sampling during training.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-38, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-41

---

## Architecture

### Class Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Classes"
        OGRB["OutOfGraphReplayBuffer<br/>(dopamine.replay_memory)"]
        OGPRB["OutOfGraphPrioritizedReplayBuffer<br/>(dopamine.replay_memory)"]
        WRB["WrappedReplayBuffer<br/>(dopamine.replay_memory)"]
    end
    
    subgraph "Logged Extensions"
        OGLRB["OutOfGraphLoggedReplayBuffer<br/>logged_replay_buffer.py"]
        OGLPRB["OutOfGraphLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py"]
        
        OGRB -->|"extends"| OGLRB
        OGPRB -->|"extends"| OGLPRB
    end
    
    subgraph "Wrapped Variants"
        WLRB["WrappedLoggedReplayBuffer<br/>logged_replay_buffer.py"]
        WLPRB["WrappedLoggedPrioritizedReplayBuffer<br/>logged_prioritized_replay_buffer.py"]
        
        WRB -->|"extends"| WLRB
        WRB -->|"extends"| WLPRB
        
        WLRB -->|"wraps"| OGLRB
        WLPRB -->|"wraps"| OGLPRB
    end
    
    subgraph "Usage"
        LA["Logged Agents<br/>(baselines/agents/)"]
        LA -.->|"uses"| WLRB
        LA -.->|"uses"| WLPRB
    end
```

The architecture follows a two-tier extension pattern:
1. **OutOfGraph classes** extend Dopamine's core buffers with logging logic
2. **Wrapped classes** integrate the OutOfGraph buffers with TensorFlow operations

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-44, 93-136, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-49, 94-135

---

## Core Functionality

### Logging Trigger Mechanism

```mermaid
sequenceDiagram
    participant Agent
    participant Buffer as "OutOfGraphLogged*ReplayBuffer"
    participant Disk as "File System<br/>(log_dir)"
    
    Agent->>Buffer: "add(observation, action, reward, terminal)"
    Buffer->>Buffer: "super().add(...)"
    Note over Buffer: "cur_size = add_count % replay_capacity"
    
    alt cur_size == replay_capacity - 1
        Buffer->>Buffer: "_log_buffer()"
        Buffer->>Disk: "Save checkpointable elements"
        Note over Disk: "Files: $store$_{attr}_{log_count}.gz"
        Buffer->>Buffer: "_log_count += 1"
        Note over Buffer: "Buffer continues collecting,<br/>overwrites oldest data"
    end
    
    Buffer-->>Agent: "return"
```

The logging trigger is implemented in the `add()` method, which monitors buffer fullness and automatically logs when capacity is reached.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-54, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:51-58

### Key Methods

#### `__init__(log_dir, *args, **kwargs)`

Initializes the logged buffer with a directory for persistent storage.

```
Parameters:
  - log_dir: Directory path where buffer checkpoints will be saved
  - *args, **kwargs: Forwarded to parent replay buffer class
```

**Implementation details:**
- Creates `log_dir` if it doesn't exist [logged_replay_buffer.py:40-44]()
- Initializes `_log_count = 0` to track number of saved buffers
- Calls parent class constructor with remaining arguments

#### `add(observation, action, reward, terminal, *args)`

Adds a transition to the buffer and triggers logging when full.

**Logic flow:**
1. Call parent class `add()` to store the transition normally
2. Calculate current buffer position: `cur_size = self.add_count % self._replay_capacity`
3. If `cur_size == self._replay_capacity - 1`, buffer is full:
   - Call `_log_buffer()` to save to disk
   - Increment `_log_count`
4. Buffer continues collecting, overwriting oldest data in circular fashion

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:46-54

#### `_log_buffer()`

Serializes all checkpointable buffer state to compressed files.

**Process:**
1. Call `_return_checkpointable_elements()` to get list of savable attributes
2. For each attribute:
   - Generate filename: `{log_dir}/{attr}_{log_count}.gz`
   - Open gzip-compressed file
   - If attribute is in `self._store` (indicated by `STORE_FILENAME_PREFIX`):
     - Save as NumPy array using `np.save()` (no pickle for performance)
   - Else if attribute is a NumPy array:
     - Save with `np.save()`
   - Else:
     - Pickle the attribute
3. Log completion message

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:60-80

#### `log_final_buffer()`

Saves a partially-filled buffer at the end of training.

**Purpose:** When training ends before the buffer fills completely, this method ensures the remaining experiences are saved.

**Implementation:**
1. Store original `add_count`
2. Temporarily set `add_count = self.cursor()` (current position)
3. Call `_log_buffer()`
4. Increment `_log_count`
5. Restore original `add_count`

This trick ensures only the filled portion of the buffer is saved by temporarily adjusting the metadata.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:82-88

#### `load(checkpoint_dir, suffix)`

Loads an existing buffer checkpoint to continue data collection.

**Implementation:**
1. Call parent `load()` to restore buffer state
2. Calculate `_log_count = self.add_count // self._replay_capacity`

This ensures the log counter correctly reflects how many buffers have already been saved when resuming.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:56-58

---

## Storage Format

### File Organization

Each logged buffer creates multiple compressed files, one per checkpointable element:

```
log_dir/
├── $store$observation_0.gz
├── $store$action_0.gz
├── $store$reward_0.gz
├── $store$terminal_0.gz
├── add_count_0.gz
├── $store$observation_1.gz
├── $store$action_1.gz
├── ...
```

**Naming convention:** `{attribute_name}_{log_count}.gz`

The `STORE_FILENAME_PREFIX` (`$store$`) indicates the attribute is part of the `self._store` dictionary containing the main circular buffer arrays.

### Serialization Strategy

```mermaid
graph LR
    subgraph "Checkpointable Elements"
        OBS["observation array<br/>(self._store)"]
        ACT["action array<br/>(self._store)"]
        REW["reward array<br/>(self._store)"]
        TERM["terminal array<br/>(self._store)"]
        MISC["Other arrays<br/>(e.g., add_count)"]
        META["Scalar metadata<br/>(e.g., cursor)"]
    end
    
    OBS -->|"np.save()"| GZIP1["observation_{n}.gz"]
    ACT -->|"np.save()"| GZIP2["action_{n}.gz"]
    REW -->|"np.save()"| GZIP3["reward_{n}.gz"]
    TERM -->|"np.save()"| GZIP4["terminal_{n}.gz"]
    MISC -->|"np.save()"| GZIP5["*.gz"]
    META -->|"pickle.dump()"| GZIP6["*.gz"]
    
    subgraph "Disk Storage"
        GZIP1
        GZIP2
        GZIP3
        GZIP4
        GZIP5
        GZIP6
    end
```

**Serialization rules:**
- **NumPy arrays:** Saved with `np.save(allow_pickle=False)` for performance and security
- **Other objects:** Pickled for flexibility
- **Compression:** All files gzip-compressed to reduce storage requirements

**Performance consideration:** Using `np.save()` instead of pickling the entire `self._store` dictionary is critical for file size and I/O performance. For a 1M-capacity buffer with 84×84 observations, this saves significant disk space and load time.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:66-78

---

## Wrapped Buffer Variants

### TensorFlow Integration

The `WrappedLoggedReplayBuffer` and `WrappedLoggedPrioritizedReplayBuffer` classes integrate logged buffers with TensorFlow's execution graph. They inherit from `WrappedReplayBuffer` and wrap the `OutOfGraph` logged variants.

```mermaid
graph TB
    subgraph "TensorFlow Graph"
        SAMPLE["tf.py_func(sample_transition_batch)"]
        SETPRI["tf.py_func(set_priority)"]
        GETPRI["tf.py_func(get_priority)"]
    end
    
    subgraph "Python Memory"
        WRAPPED["WrappedLogged*ReplayBuffer"]
        OUTOFGRAPH["OutOfGraphLogged*ReplayBuffer"]
        
        WRAPPED -->|"wraps"| OUTOFGRAPH
    end
    
    SAMPLE -.->|"calls into"| WRAPPED
    SETPRI -.->|"calls into"| WRAPPED
    GETPRI -.->|"calls into"| WRAPPED
    
    WRAPPED -->|"delegates to"| OUTOFGRAPH
    OUTOFGRAPH -->|"periodically saves to"| DISK["File System"]
```

**Key features:**
- Constructor creates an `OutOfGraphLogged*ReplayBuffer` instance and passes it to parent `WrappedReplayBuffer`
- All replay operations (sampling, priority updates) delegate to the wrapped buffer
- Logging happens transparently through the wrapped buffer's `add()` method
- Gin-configurable for easy integration with experiment configuration system

**Prioritized buffer additions:**
- `tf_set_priority(indices, priorities)`: TensorFlow operation to update priorities
- `tf_get_priority(indices)`: TensorFlow operation to retrieve priorities

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:93-136, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:94-164

---

## Configuration

Both wrapped buffer classes are decorated with `@gin.configurable`, enabling declarative configuration:

### WrappedLoggedReplayBuffer

**Configurable parameters:**
```python
log_dir                  # Required: directory for saved buffers
replay_capacity=1000000  # Buffer size
batch_size=32            # Training batch size
update_horizon=1         # n-step return horizon
max_sample_attempts=1000 # Max retries for valid transitions
use_staging=True         # TensorFlow staging area for performance
extra_storage_types=None # Additional data to store
observation_dtype=np.uint8
action_shape=()
action_dtype=np.int32
reward_shape=()
reward_dtype=np.float32
```

**Denied from Gin configuration:** `observation_shape`, `stack_size`, `update_horizon`, `gamma` (provided programmatically)

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:91-112

### WrappedLoggedPrioritizedReplayBuffer

Same parameters as `WrappedLoggedReplayBuffer`, with no additional prioritization-specific configuration exposed (priorities are managed internally).

**Sources:** batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:92-113

---

## Usage Pattern

### Typical Data Collection Workflow

```mermaid
graph TB
    START["Start Data Collection"] --> INIT["Initialize LoggedReplayBuffer<br/>with log_dir"]
    INIT --> AGENT["Create Logged Agent<br/>(e.g., LoggedDQNAgent)"]
    AGENT --> TRAIN["Training Loop"]
    
    subgraph "Training Loop"
        STEP["Agent.step()<br/>Interact with environment"]
        STEP --> ADD["buffer.add()<br/>Store transition"]
        ADD --> CHECK{"Buffer<br/>full?"}
        CHECK -->|"Yes"| LOG["_log_buffer()<br/>Save to disk"]
        CHECK -->|"No"| CONT["Continue"]
        LOG --> CONT
        CONT --> UPDATE["Agent training update"]
        UPDATE --> STEP
    end
    
    TRAIN --> END{"Training<br/>complete?"}
    END -->|"No"| TRAIN
    END -->|"Yes"| FINAL["log_final_buffer()<br/>Save partial buffer"]
    FINAL --> DONE["Done"]
    
    subgraph "Disk"
        LOG -.->|"Writes"| FILES["replay_logs/*.gz"]
        FINAL -.->|"Writes"| FILES
    end
```

### Code Example Context

In the data collection pipeline, logged buffers are typically instantiated via Gin configuration and passed to logged agent variants:

```
# From baselines configuration
WrappedLoggedReplayBuffer.log_dir = '/path/to/replay_logs'
WrappedLoggedReplayBuffer.replay_capacity = 1000000

# Agent automatically uses configured buffer
create_agent() -> LoggedDQNAgent -> uses WrappedLoggedReplayBuffer
```

At the end of training, the runner typically calls:
```
agent._replay.memory.log_final_buffer()
```

This ensures any remaining experiences in a partially-filled buffer are saved.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:82-88

---

## Implementation Notes

### Buffer Fullness Detection

The condition `cur_size == self._replay_capacity - 1` triggers logging when the buffer reaches capacity. This works because:
- `add_count` increments on every `add()` call
- `cur_size = add_count % replay_capacity` gives the current circular position
- When `cur_size` reaches `replay_capacity - 1`, the buffer has been filled exactly once

**Edge case:** The first logging occurs after exactly `replay_capacity` transitions have been added.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:51-54

### Checkpoint Compatibility

The `load()` method calculates `_log_count` from `add_count` to maintain consistency when resuming data collection from a checkpoint. This ensures:
1. Log files don't overwrite existing data
2. The sequence of log counts remains monotonic
3. Dataset completeness can be verified

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:56-58

### Compression Efficiency

Using gzip compression typically achieves 3-5× size reduction for Atari observations (uint8 images). The tradeoff is slower write speed, but this is acceptable since logging happens only when the buffer fills (infrequent compared to training steps).

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:65-66

---

## Differences from Standard Buffers

| Feature | Standard Replay Buffer | Logged Replay Buffer |
|---------|----------------------|---------------------|
| **Persistence** | In-memory only | Automatic disk logging |
| **Storage trigger** | Manual checkpoint | Automatic on buffer full |
| **Use case** | Online RL training | Dataset creation |
| **Overhead** | Minimal | I/O cost when logging |
| **Checkpointing** | Standard Dopamine format | Multiple gzipped files per buffer |

The logged variants are drop-in replacements for standard buffers, requiring only the addition of a `log_dir` parameter.

**Sources:** batch_rl/baselines/replay_memory/logged_replay_buffer.py:36-44, batch_rl/baselines/replay_memory/logged_prioritized_replay_buffer.py:39-49

---

# Page: Fixed Replay Buffers

# Fixed Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py)

</details>



## Purpose and Scope

This document describes the `FixedReplayBuffer` implementation, which loads and manages pre-collected replay data for batch reinforcement learning (offline RL). Fixed replay buffers enable training agents on static datasets without environment interaction, supporting reproducible batch RL research.

Fixed replay buffers load data that was previously saved by logged replay buffers during data collection. For information about creating and saving replay data, see [Logged Replay Buffers](#5.1). For details on using fixed replay buffers with agents, see [Fixed Replay Agent Variants](#6.4).

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py]()

---

## Core Concepts

Fixed replay buffers differ fundamentally from standard replay buffers in their operational mode:

| Feature | Standard Replay Buffer | Fixed Replay Buffer |
|---------|----------------------|---------------------|
| Data Source | Live environment interaction | Pre-collected disk files |
| Write Operations | Continuously adds new transitions | Read-only (no-op `add()`) |
| Persistence | Optional periodic saves | Loads at initialization only |
| Capacity | Fixed circular buffer | One or more loaded checkpoints |
| Use Case | Online RL training | Batch RL (offline training) |

The fixed replay buffer system is designed for the offline training phase where agents learn exclusively from static datasets, enabling:
- **Reproducible experiments** across different algorithms
- **Decoupled data collection** from policy learning
- **Efficient reuse** of expensive data collection runs
- **Fair algorithm comparisons** on identical data

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]()

---

## Class Architecture

The fixed replay buffer infrastructure consists of two main classes that work together to provide TensorFlow-compatible batch sampling from pre-collected data.

### Class Hierarchy

```mermaid
graph TB
    OGR["circular_replay_buffer<br/>OutOfGraphReplayBuffer"]
    WRB["circular_replay_buffer<br/>WrappedReplayBuffer"]
    
    FRB["FixedReplayBuffer<br/>(fixed_replay_buffer.py:36)"]
    WFRB["WrappedFixedReplayBuffer<br/>(fixed_replay_buffer.py:172)"]
    
    OGR -->|"manages multiple<br/>instances"| FRB
    WRB -->|"extends"| WFRB
    FRB -->|"wrapped_memory<br/>parameter"| WFRB
    
    FRB -->|"load_single_buffer()<br/>_load_buffer()"| DISK[("Checkpoint Files<br/>$STORE_FILENAME_PREFIX$*.$suffix$.gz")]
    DISK -->|"loaded into"| OGR
    
    AGENTS["Fixed Replay Agents"] -.->|"uses"| WFRB
```

### FixedReplayBuffer Class

The `FixedReplayBuffer` class [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-170]() is the core component that loads and manages replay data from disk. It maintains a list of `OutOfGraphReplayBuffer` instances, each containing a complete checkpoint loaded from the DQN Replay Dataset.

**Key attributes:**
- `_replay_buffers`: List of loaded `OutOfGraphReplayBuffer` instances
- `_num_replay_buffers`: Number of successfully loaded buffers
- `_loaded_buffers`: Boolean flag indicating successful loading
- `add_count`: Maximum add_count across all loaded buffers

### WrappedFixedReplayBuffer Class

The `WrappedFixedReplayBuffer` class [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-219]() extends Dopamine's `WrappedReplayBuffer` to integrate `FixedReplayBuffer` with TensorFlow's graph execution. This wrapper is `@gin.configurable` and is the primary interface used by fixed replay agents.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:36-219]()

---

## Initialization and Loading

The fixed replay buffer initialization process discovers available checkpoints, selects which to load, and prepares them for sampling.

### Initialization Flow

```mermaid
graph TB
    INIT["__init__()<br/>(line 39)"]
    
    INIT --> GET_CKPT["_get_checkpoint_suffixes()<br/>(line 106)<br/>Scans data_dir for .gz files"]
    
    GET_CKPT --> FILTER["Filter checkpoints with<br/>6 or 7 files per suffix<br/>(add_count, action,<br/>observation, reward,<br/>terminal, invalid_range)"]
    
    FILTER --> SLICE["Apply replay_file_start_index<br/>and replay_file_end_index<br/>(line 122)"]
    
    SLICE --> DECISION{"replay_suffix<br/>specified?"}
    
    DECISION -->|"Yes"| SINGLE["load_single_buffer()<br/>(line 73)<br/>Load specific checkpoint"]
    DECISION -->|"No"| MULTI["_load_replay_buffers()<br/>(line 129)<br/>Load num_buffers randomly"]
    
    SINGLE --> LOAD["_load_buffer(suffix)<br/>(line 82)"]
    MULTI --> PARALLEL["ThreadPoolExecutor<br/>(line 136)<br/>Parallel loading"]
    
    PARALLEL --> LOAD
    
    LOAD --> CREATE["circular_replay_buffer<br/>OutOfGraphReplayBuffer()<br/>(line 88)"]
    
    CREATE --> DISK_LOAD["replay_buffer.load()<br/>(line 90)"]
    
    DISK_LOAD --> TRIM["Trim arrays to capacity<br/>_store[name][:capacity+4]<br/>(line 96)"]
    
    TRIM --> DONE["Set _loaded_buffers = True"]
```

### Checkpoint Discovery

The `_get_checkpoint_suffixes()` method [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:106-127]() scans the data directory to identify valid replay buffer checkpoints:

1. **List directory contents** to find all `.gz` files
2. **Extract suffixes** from filenames (format: `$STORE_FILENAME_PREFIX$.$suffix$.gz`)
3. **Validate checkpoints** by counting files per suffix (expects 6-7 files)
4. **Apply index slicing** using `replay_file_start_index` and `replay_file_end_index`

**Valid checkpoint files per suffix:**
- `$store$.observation.$suffix$.gz`
- `$store$.action.$suffix$.gz`
- `$store$.reward.$suffix$.gz`
- `$store$.terminal.$suffix$.gz`
- `$store$.add_count.$suffix$.gz`
- `$store$.invalid_range.$suffix$.gz`
- (Optional 7th file for additional storage types)

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:39-127]()

---

## Buffer Loading Modes

The fixed replay buffer supports two distinct loading modes, controlled by the `replay_suffix` parameter.

### Single Buffer Mode

When `replay_suffix` is specified [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:67-70](), the system loads exactly one checkpoint:

```mermaid
graph LR
    SUFFIX["replay_suffix parameter<br/>(e.g., 50)"]
    SINGLE["load_single_buffer(suffix)<br/>(line 73)"]
    LOAD["_load_buffer(suffix)<br/>(line 82)"]
    OGR["OutOfGraphReplayBuffer<br/>loaded from disk"]
    LIST["_replay_buffers = [buffer]<br/>_num_replay_buffers = 1"]
    
    SUFFIX --> SINGLE
    SINGLE --> LOAD
    LOAD --> OGR
    OGR --> LIST
```

**Use case:** Training on a specific checkpoint (e.g., checkpoint 50) for precise reproducibility or analyzing specific collection phases.

### Multiple Buffer Mode

When `replay_suffix` is `None` [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:70-71](), the system randomly samples from available checkpoints:

```mermaid
graph TB
    START["replay_suffix = None"]
    LOAD["_load_replay_buffers(num_buffers)<br/>(line 129)"]
    SAMPLE["np.random.choice()<br/>from _replay_indices<br/>(line 132)"]
    PARALLEL["ThreadPoolExecutor<br/>max_workers=num_buffers<br/>(line 136)"]
    FUTURES["Submit _load_buffer()<br/>for each suffix<br/>(line 138)"]
    COLLECT["Collect results<br/>f.result()<br/>(line 141)"]
    LIST["_replay_buffers list<br/>_num_replay_buffers = len(list)"]
    
    START --> LOAD
    LOAD --> SAMPLE
    SAMPLE --> PARALLEL
    PARALLEL --> FUTURES
    FUTURES --> COLLECT
    COLLECT --> LIST
```

**Use case:** Training with data diversity by sampling from different collection phases, mimicking a larger replay buffer.

The `reload_buffer()` method [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:160-163]() enables periodic reloading in multiple buffer mode, refreshing the set of loaded checkpoints during training.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:67-148]()

---

## Memory Optimization

The buffer loading process includes memory optimization to reduce RAM usage when working with large replay datasets.

### Array Trimming

After loading each checkpoint, the system trims unused array capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:94-97]():

```python
# From _load_buffer() method
replay_capacity = replay_buffer._replay_capacity
for name, array in replay_buffer._store.items():
    # This frees unused RAM if replay_capacity is smaller than 1M
    replay_buffer._store[name] = array[:replay_capacity + 4].copy()
```

**Rationale:** The standard `OutOfGraphReplayBuffer` allocates arrays for the maximum capacity (typically 1M transitions). When loading checkpoints with smaller actual capacity, this trimming operation:
- **Copies** only the used portion of each array
- **Releases** the original full-sized allocation
- **Preserves** the required padding (+4 for frame stacking)

### Parallel Loading

For multiple buffer mode, parallel loading [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:136-144]() reduces initialization time:

```python
with futures.ThreadPoolExecutor(
    max_workers=num_buffers) as thread_pool_executor:
  replay_futures = [thread_pool_executor.submit(
      self._load_buffer, suffix) for suffix in ckpt_suffixes]
```

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:82-144]()

---

## Sampling Strategy

The fixed replay buffer provides uniform sampling across its loaded buffers, with buffer selection randomized at each sample.

### Sampling Process

```mermaid
graph LR
    AGENT["Agent calls<br/>sample_transition_batch()"]
    SELECT["buffer_index = <br/>np.random.randint(<br/>_num_replay_buffers)<br/>(line 153)"]
    DELEGATE["_replay_buffers[buffer_index]<br/>.sample_transition_batch()<br/>(line 154)"]
    OGR["OutOfGraphReplayBuffer<br/>samples transitions"]
    BATCH["Return batch:<br/>states, actions,<br/>rewards, next_states,<br/>terminals, indices"]
    
    AGENT --> SELECT
    SELECT --> DELEGATE
    DELEGATE --> OGR
    OGR --> BATCH
```

The `sample_transition_batch()` method [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:152-155]() implements a two-level sampling strategy:

1. **Buffer selection:** Uniform random selection from `_num_replay_buffers` loaded buffers
2. **Transition sampling:** Delegates to the selected buffer's own sampling logic

This approach provides:
- **Diversity:** Different checkpoints represent different collection phases
- **Simplicity:** No need to merge or reindex transitions across buffers
- **Efficiency:** Each buffer maintains its own indexing and validity checks

### Transition Elements

The `get_transition_elements()` method [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:149-150]() returns the structure of sampled transitions by delegating to the first loaded buffer. All buffers are assumed to have identical schemas.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:149-155]()

---

## Read-Only Interface

Fixed replay buffers are strictly read-only, preventing any modification of the loaded data. This ensures dataset integrity and reproducibility.

### No-Op Methods

The following methods are implemented as no-ops [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:157-169]():

| Method | Line | Purpose | Implementation |
|--------|------|---------|----------------|
| `add()` | 168-169 | Would add new transitions | `pass` (no-op) |
| `save()` | 165-166 | Would checkpoint current state | `pass` (no-op) |
| `load()` | 157-158 | Standard replay buffer loading | `pass` (not needed) |

```mermaid
graph TB
    AGENT["Fixed Replay Agent"]
    
    AGENT -->|"sample_transition_batch()"| SAMPLE["✓ Implemented<br/>Returns batch data"]
    AGENT -->|"get_transition_elements()"| GET["✓ Implemented<br/>Returns schema"]
    AGENT -->|"add(observation, action, ...)"| ADD["✗ No-op<br/>pass"]
    AGENT -->|"save(checkpoint_dir, ...)"| SAVE["✗ No-op<br/>pass"]
    
    SAMPLE -.->|"reads from"| BUFFERS["Loaded _replay_buffers"]
    GET -.->|"queries"| BUFFERS
    ADD -.->|"ignores"| VOID[" "]
    SAVE -.->|"ignores"| VOID
    
    style ADD fill:#ffcccc
    style SAVE fill:#ffcccc
    style VOID fill:#ffffff
```

**Design rationale:** Fixed replay buffers represent immutable datasets. Disabling write operations:
- Prevents accidental data corruption
- Maintains dataset reproducibility
- Clarifies the batch RL paradigm (no new data collection)
- Simplifies the implementation (no concurrency concerns)

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:157-169]()

---

## TensorFlow Integration

The `WrappedFixedReplayBuffer` class provides TensorFlow graph integration, enabling efficient in-graph sampling with GPU/TPU staging.

### Wrapper Configuration

```mermaid
graph TB
    WFRB["WrappedFixedReplayBuffer<br/>__init__()<br/>(line 177)"]
    
    CREATE["Create FixedReplayBuffer<br/>(line 197)"]
    SUPER["Call super().__init__()<br/>WrappedReplayBuffer<br/>(line 203)"]
    
    WFRB --> PARAMS["Parameters:<br/>data_dir, replay_suffix<br/>observation_shape, stack_size<br/>use_staging, replay_capacity<br/>batch_size, update_horizon<br/>gamma, max_sample_attempts<br/>extra_storage_types<br/>observation/action/reward dtypes"]
    
    PARAMS --> CREATE
    CREATE --> FRB["FixedReplayBuffer instance<br/>wrapped_memory"]
    CREATE --> SUPER
    FRB --> SUPER
    
    SUPER --> STAGING{"use_staging<br/>= True?"}
    STAGING -->|"Yes"| STAGE["Create TF staging area<br/>for CPU→GPU transfer"]
    STAGING -->|"No"| DIRECT["Direct sampling<br/>from memory"]
```

### Gin Configuration

The `@gin.configurable` decorator [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-173]() enables declarative configuration:

```python
@gin.configurable(
    denylist=['observation_shape', 'stack_size', 'update_horizon', 'gamma'])
class WrappedFixedReplayBuffer(circular_replay_buffer.WrappedReplayBuffer):
```

**Denylist rationale:** The excluded parameters (`observation_shape`, `stack_size`, `update_horizon`, `gamma`) are typically set programmatically based on the environment and agent configuration, not via Gin files.

**Common Gin parameters:**
- `WrappedFixedReplayBuffer.data_dir`: Path to replay dataset directory
- `WrappedFixedReplayBuffer.replay_suffix`: Specific checkpoint to load (or None)
- `WrappedFixedReplayBuffer.replay_capacity`: Maximum transitions per buffer
- `WrappedFixedReplayBuffer.batch_size`: Batch size for training
- `WrappedFixedReplayBuffer.use_staging`: Enable TF staging area

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-219]()

---

## Usage Patterns

Fixed replay buffers are typically instantiated by the training infrastructure and used transparently by agents.

### Initialization Pattern

```mermaid
graph TB
    CONFIG["Gin Configuration<br/>fixed_replay/configs/*.gin"]
    TRAIN["fixed_replay/train.py<br/>create_runner()"]
    
    CONFIG -->|"configures"| TRAIN
    TRAIN -->|"instantiates"| RUNNER["FixedReplayRunner"]
    RUNNER -->|"creates agent with"| AGENT["Fixed Replay Agent<br/>(DQN, Rainbow, etc.)"]
    
    AGENT -->|"__init__ creates"| WFRB["WrappedFixedReplayBuffer<br/>via Gin injection"]
    
    WFRB -->|"wraps"| FRB["FixedReplayBuffer"]
    FRB -->|"loads from"| DISK[("DQN Replay Dataset<br/>gs://atari-replay-datasets")]
    
    AGENT -->|"training loop"| SAMPLE["sample_transition_batch()"]
    SAMPLE -->|"delegates to"| WFRB
    WFRB -->|"provides batches"| AGENT
```

### Agent Integration

Fixed replay agents use the buffer transparently through the standard Dopamine agent interface:

```python
# Agent training step (conceptual)
def _train_step(self):
    # Sample batch from fixed replay buffer
    # Internally calls: self._replay.sample_transition_batch()
    batch = self._replay_sample_batch()
    
    # Compute loss and update network
    loss = self._compute_loss(batch)
    self._optimizer.minimize(loss)
    
    # No add() call - fixed replay buffer is read-only
```

The agent's `_store_transition()` method attempts to call `add()`, but this is a no-op for fixed replay buffers.

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py](), Diagram 4 from high-level architecture

---

## Configuration Examples

### Single Checkpoint Loading

Load a specific checkpoint for reproducible experiments:

```gin
# Load checkpoint 50 from the Pong dataset
WrappedFixedReplayBuffer.data_dir = '/path/to/pong/replay_logs/'
WrappedFixedReplayBuffer.replay_suffix = 50
WrappedFixedReplayBuffer.replay_capacity = 1000000
WrappedFixedReplayBuffer.batch_size = 32
```

### Multiple Checkpoint Loading

Load random checkpoints for increased data diversity:

```gin
# Load from checkpoints 0-99, randomly selecting 5 at initialization
WrappedFixedReplayBuffer.data_dir = '/path/to/pong/replay_logs/'
WrappedFixedReplayBuffer.replay_suffix = None
WrappedFixedReplayBuffer.replay_file_start_index = 0
WrappedFixedReplayBuffer.replay_file_end_index = 100

# In Python code or additional Gin config:
# FixedReplayBuffer.num_buffers = 5  # passed to _load_replay_buffers()
```

### Subset Loading

Load a specific range of checkpoints:

```gin
# Load only checkpoints from the middle third of collection
WrappedFixedReplayBuffer.data_dir = '/path/to/pong/replay_logs/'
WrappedFixedReplayBuffer.replay_suffix = None
WrappedFixedReplayBuffer.replay_file_start_index = 33
WrappedFixedReplayBuffer.replay_file_end_index = 66
```

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:172-219]()

---

## Implementation Details

### Error Handling

The `_load_buffer()` method [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:82-104]() handles missing or corrupted checkpoints gracefully:

```python
try:
    # ... loading logic ...
    return replay_buffer
except tf.errors.NotFoundError:
    return None
```

When a checkpoint fails to load, the system:
1. Returns `None` from `_load_buffer()`
2. Continues attempting to load other checkpoints
3. Only marks `_loaded_buffers = True` when at least one buffer succeeds

This resilience ensures experiments can proceed even with incomplete or partially corrupted datasets.

### Add Count Tracking

The `add_count` attribute [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:62, 78, 144]() tracks the maximum number of transitions added across all loaded buffers:

```python
# Single buffer mode (line 78)
self.add_count = replay_buffer.add_count

# Multiple buffer mode (line 144)
self.add_count = max(replay_buffer.add_count, self.add_count)
```

This value represents the furthest progress in data collection across any loaded checkpoint, useful for:
- **Logging:** Reporting dataset coverage
- **Validation:** Ensuring sufficient data has been collected
- **Comparison:** Matching training steps to data collection phases

### Memory Efficiency

The system is designed to work with large datasets (50M transitions per game):

1. **Lazy loading:** Buffers loaded only at initialization
2. **Selective loading:** Load subset via index parameters
3. **Array trimming:** Reduce unused capacity [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:96]()
4. **Parallel loading:** Minimize wall-clock initialization time
5. **No duplication:** Single copy per checkpoint, randomly selected at sample time

**Sources:** [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:82-104](), [batch_rl/fixed_replay/replay_memory/fixed_replay_buffer.py:129-148]()

---

## Comparison with Other Buffers

### Fixed vs. Logged Replay Buffers

| Aspect | Fixed Replay Buffer | Logged Replay Buffer |
|--------|---------------------|----------------------|
| **Data flow** | Disk → Memory (read) | Memory → Disk (write) |
| **Operation** | Loads pre-existing data | Saves new data |
| **Mutability** | Read-only | Read-write |
| **Use phase** | Offline training | Data collection |
| **Buffer count** | Multiple loaded checkpoints | Single active buffer |
| **File format** | Reads `.gz` checkpoints | Writes `.gz` checkpoints |
| **Base class** | Composes `OutOfGraphReplayBuffer` | Extends `OutOfGraphReplayBuffer` |

### Fixed vs. Standard Replay Buffers

| Aspect | Fixed Replay Buffer | Standard Replay Buffer |
|--------|---------------------|----------------------|
| **Data source** | Pre-collected dataset | Live environment |
| **Training paradigm** | Batch RL (offline) | Online RL |
| **Add operation** | No-op | Functional |
| **Save operation** | No-op | Functional |
| **Replay capacity** | Determined by loaded files | Configured at initialization |
| **Diversity** | Multiple checkpoints | Single circular buffer |

**Sources:** All files in the repository, particularly the high-level system diagrams

---

## Related Components

- **[Logged Replay Buffers](#5.1):** Create the checkpoint files that fixed replay buffers load
- **[Fixed Replay Agent Variants](#6.4):** Agents designed to work with fixed replay buffers
- **[DQN Replay Dataset](#4):** The public dataset of replay data loaded by fixed replay buffers
- **[Offline Training Pipeline](#3.2):** The broader system context where fixed replay buffers operate

**Sources:** README.md, high-level system architecture diagrams

---

# Page: Agent Implementations

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/multi_head/multi_head_dqn_agent.py](batch_rl/multi_head/multi_head_dqn_agent.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)
- [batch_rl/multi_head/quantile_agent.py](batch_rl/multi_head/quantile_agent.py)
- [online/configs/quantile.gin](online/configs/quantile.gin)

</details>



This document provides a comprehensive reference for all agent implementations in the batch_rl repository. It covers the agent taxonomy, inheritance relationships, and how different agent variants support the three operational modes: data collection, offline training, and online training.

For detailed documentation on specific agent types, see:
- Multi-Head DQN agents: [6.1](#6.1)
- Multi-Network DQN agents: [6.2](#6.2)
- Quantile/distributional agents: [6.3](#6.3)
- Fixed replay variants for batch RL: [6.4](#6.4)

For information about network architectures used by these agents, see [Network Architectures](#7). For replay buffer integration, see [Replay Buffer Infrastructure](#5).

---

## Agent Taxonomy Overview

The repository implements a hierarchical agent taxonomy with two orthogonal extension dimensions:

1. **Algorithmic Extensions**: Add capabilities like ensemble learning (multi-head, multi-network) or distributional value estimation (quantile regression)
2. **Operational Variants**: Specialize agents for different operational modes (logged for data collection, fixed replay for batch RL)

**Agent Categories**:

| Category | Purpose | Base Class | Key Agents |
|----------|---------|------------|------------|
| Base Agents | Standard DQN/Rainbow | `dqn_agent.DQNAgent`, `rainbow_agent.RainbowAgent` | DQN, Rainbow |
| Multi-Head Agents | Multiple Q-heads sharing features | `dqn_agent.DQNAgent` | `MultiHeadDQNAgent` |
| Multi-Network Agents | Multiple independent Q-networks | `dqn_agent.DQNAgent` | `MultiNetworkDQNAgent` |
| Distributional Agents | Quantile regression | `rainbow_agent.RainbowAgent` | `QuantileAgent` |
| Fixed Replay Agents | Batch RL with frozen datasets | Various base agents | `FixedReplayDQNAgent`, `FixedReplayMultiHeadDQNAgent`, etc. |
| Logged Agents | Data collection with persistence | Various base agents | `LoggedDQNAgent`, `LoggedQuantileAgent` |

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:1-137](), [batch_rl/multi_head/multi_network_dqn_agent.py:1-212](), [batch_rl/multi_head/quantile_agent.py:1-221](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:1-83]()

---

## Agent Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Classes"
        DQNAgent["dqn_agent.DQNAgent"]
        RainbowAgent["rainbow_agent.RainbowAgent"]
    end
    
    subgraph "Algorithmic Extensions"
        MultiHeadDQNAgent["MultiHeadDQNAgent<br/>batch_rl.multi_head.multi_head_dqn_agent"]
        MultiNetworkDQNAgent["MultiNetworkDQNAgent<br/>batch_rl.multi_head.multi_network_dqn_agent"]
        QuantileAgent["QuantileAgent<br/>batch_rl.multi_head.quantile_agent"]
        
        DQNAgent -->|"extends"| MultiHeadDQNAgent
        DQNAgent -->|"extends"| MultiNetworkDQNAgent
        RainbowAgent -->|"extends"| QuantileAgent
    end
    
    subgraph "Fixed Replay Variants"
        FixedReplayDQNAgent["FixedReplayDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayMultiHeadDQNAgent["FixedReplayMultiHeadDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayMultiNetworkDQNAgent["FixedReplayMultiNetworkDQNAgent<br/>batch_rl.fixed_replay.agents"]
        FixedReplayQuantileAgent["FixedReplayQuantileAgent<br/>batch_rl.fixed_replay.agents"]
        
        DQNAgent -.->|"specializes"| FixedReplayDQNAgent
        MultiHeadDQNAgent -->|"extends"| FixedReplayMultiHeadDQNAgent
        MultiNetworkDQNAgent -->|"extends"| FixedReplayMultiNetworkDQNAgent
        QuantileAgent -->|"extends"| FixedReplayQuantileAgent
    end
    
    subgraph "Logged Variants"
        LoggedDQNAgent["LoggedDQNAgent<br/>batch_rl.baselines.agents"]
        LoggedQuantileAgent["LoggedQuantileAgent<br/>batch_rl.baselines.agents"]
        
        DQNAgent -.->|"adds logging"| LoggedDQNAgent
        QuantileAgent -.->|"adds logging"| LoggedQuantileAgent
    end
```

**Inheritance Patterns**:

- **Solid arrows**: Direct class inheritance via Python `super()`
- **Dashed arrows**: Specialization through method overrides without inheritance
- Base Dopamine agents provide core RL functionality
- Algorithmic extensions add ensemble or distributional capabilities
- Operational variants override specific methods for different data flow patterns

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:27-28](), [batch_rl/multi_head/multi_network_dqn_agent.py:29-30](), [batch_rl/multi_head/quantile_agent.py:34-35](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-27]()

---

## Core Agent Classes

### MultiHeadDQNAgent

**Purpose**: Implements ensemble learning by maintaining multiple Q-value heads that share convolutional features but have independent output layers.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/multi_head_dqn_agent.py:27-137]()
- **Base Class**: `dqn_agent.DQNAgent`
- **Network**: Uses `atari_helpers.MultiHeadQNetwork`
- **Configuration Parameters**:
  - `num_heads`: Number of Q-heads per action (default: 1)
  - `transform_strategy`: 'IDENTITY' or 'STOCHASTIC'
  - `num_convex_combinations`: Number of random combinations for REM
  - `init_checkpoint_dir`: Optional checkpoint initialization

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Builds multi-head Q-network with optional transformation matrix | [batch_rl/multi_head/multi_head_dqn_agent.py:78-101]() |
| `_build_target_q_op()` | Computes target Q-values for each head independently | [batch_rl/multi_head/multi_head_dqn_agent.py:103-116]() |
| `_build_train_op()` | Trains all heads simultaneously with Huber loss | [batch_rl/multi_head/multi_head_dqn_agent.py:118-136]() |

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:1-137]()

---

### MultiNetworkDQNAgent

**Purpose**: Implements Random Ensemble Mixture (REM) using multiple fully independent Q-networks, providing maximum diversity for ensemble learning.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/multi_network_dqn_agent.py:29-212]()
- **Base Class**: `dqn_agent.DQNAgent`
- **Network**: Uses `atari_helpers.MulitNetworkQNetwork`
- **Configuration Parameters**:
  - `num_networks`: Number of independent Q-networks
  - `transform_strategy`: 'IDENTITY' or 'STOCHASTIC'
  - `num_convex_combinations`: Number of random combinations
  - `use_deep_exploration`: Enables Bootstrapped DQN-style exploration

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Creates multiple independent networks with device placement | [batch_rl/multi_head/multi_network_dqn_agent.py:86-110]() |
| `_build_networks()` | Sets up separate Q-functions for training and evaluation | [batch_rl/multi_head/multi_network_dqn_agent.py:143-177]() |
| `begin_episode()` | Randomly selects Q-function for deep exploration | [batch_rl/multi_head/multi_network_dqn_agent.py:127-141]() |
| `_build_train_op()` | Creates separate optimizers for each network | [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]() |

**Deep Exploration**: When `use_deep_exploration=True`, the agent randomly selects one Q-network per episode for action selection during training, implementing the Bootstrapped DQN exploration strategy.

**Sources**: [batch_rl/multi_head/multi_network_dqn_agent.py:1-212]()

---

### QuantileAgent

**Purpose**: Implements distributional reinforcement learning using quantile regression (QR-DQN), modeling the full distribution of returns rather than just expected values.

**Key Characteristics**:
- **Location**: [batch_rl/multi_head/quantile_agent.py:34-221]()
- **Base Class**: `rainbow_agent.RainbowAgent`
- **Network**: Uses `atari_helpers.QuantileNetwork`
- **Configuration Parameters**:
  - `num_atoms`: Number of quantile samples (default: 200)
  - `kappa`: Huber loss cutoff (default: 1.0)
  - `replay_scheme`: 'uniform' or 'prioritized'
  - Standard DQN hyperparameters (gamma, epsilon, learning rate)

**Critical Methods**:

| Method | Purpose | Location |
|--------|---------|----------|
| `_create_network()` | Builds quantile network outputting distributions per action | [batch_rl/multi_head/quantile_agent.py:117-131]() |
| `_build_target_distribution()` | Constructs target quantile distributions using Bellman updates | [batch_rl/multi_head/quantile_agent.py:133-156]() |
| `_build_train_op()` | Implements quantile Huber loss with optional prioritized replay | [batch_rl/multi_head/quantile_agent.py:158-220]() |

**Loss Computation**: The agent implements the quantile Huber loss from "Distributional Reinforcement Learning with Quantile Regression" (Dabney et al., 2017), handling asymmetric penalties based on quantile positions.

**Sources**: [batch_rl/multi_head/quantile_agent.py:1-221]()

---

## Agent Initialization and Configuration

### Initialization Pattern

All agents follow a consistent initialization pattern inherited from Dopamine:

```mermaid
graph LR
    GinConfig["Gin Config File<br/>.gin"]
    CreateAgent["create_agent()<br/>train.py"]
    Constructor["Agent.__init__()"]
    BuildNetworks["_build_networks()"]
    BuildReplay["_build_replay_buffer()"]
    BuildTrainOp["_build_train_op()"]
    
    GinConfig -->|"@gin.configurable"| CreateAgent
    CreateAgent -->|"instantiates"| Constructor
    Constructor -->|"calls"| BuildNetworks
    Constructor -->|"calls"| BuildReplay
    Constructor -->|"calls"| BuildTrainOp
```

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:26-76](), [batch_rl/multi_head/multi_network_dqn_agent.py:28-84](), [batch_rl/multi_head/quantile_agent.py:33-115]()

---

### Configuration via Gin

Agents are configured declaratively using Gin. Example configuration for `QuantileAgent`:

**Configuration Structure** ([online/configs/quantile.gin:1-32]()):

| Parameter Category | Example Parameters | Purpose |
|-------------------|-------------------|---------|
| Network Architecture | `num_atoms = 200` | Distributional representation size |
| Learning Parameters | `gamma = 0.99`, `update_period = 4` | Temporal difference learning |
| Exploration | `epsilon_train = 0.01`, `epsilon_decay_period = 250000` | Epsilon-greedy exploration schedule |
| Replay Buffer | `replay_scheme = 'uniform'`, `min_replay_history = 20000` | Experience replay configuration |
| Optimization | `learning_rate = 0.00005`, `epsilon = 0.0003125` | Adam optimizer parameters |
| Device Placement | `tf_device = '/gpu:0'` | TensorFlow device specification |

**Sources**: [online/configs/quantile.gin:1-32]()

---

## Transform Strategies for Ensemble Agents

Multi-head and multi-network agents support different strategies for combining Q-value estimates:

```mermaid
graph TB
    subgraph "Transform Strategy Selection"
        Strategy{"transform_strategy"}
        Strategy -->|"IDENTITY"| Identity["No Transformation<br/>Independent Estimates"]
        Strategy -->|"STOCHASTIC"| Stochastic["Random Convex Combination<br/>REM Algorithm"]
    end
    
    subgraph "IDENTITY Mode"
        Identity --> ID1["Each head/network<br/>produces independent<br/>Q-values"]
        ID1 --> ID2["Action selection:<br/>Average or vote"]
        ID2 --> ID3["Training:<br/>All heads trained<br/>independently"]
    end
    
    subgraph "STOCHASTIC Mode"
        Stochastic --> ST1["Generate random<br/>stochastic matrix<br/>_q_heads_transform"]
        ST1 --> ST2["Compute convex<br/>combinations<br/>of Q-values"]
        ST2 --> ST3["Action selection:<br/>Use combined values"]
        ST3 --> ST4["Training:<br/>All heads contribute<br/>to each combination"]
    end
```

### Transform Matrix Creation

**STOCHASTIC Strategy** ([batch_rl/multi_head/multi_head_dqn_agent.py:89-92]()):
- Creates a random left stochastic matrix via `atari_helpers.random_stochastic_matrix()`
- Matrix dimensions: `[num_heads, num_convex_combinations]`
- Each column sums to 1.0, forming a convex combination
- Matrix is shared between online and target networks

**IDENTITY Strategy**:
- No transformation matrix created (`_q_heads_transform = None`)
- Each head operates independently
- Suitable for standard ensemble methods like Ensemble-DQN

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:78-101](), [batch_rl/multi_head/multi_network_dqn_agent.py:98-103]()

---

## Operational Variants

### Fixed Replay Agents

**Purpose**: Specialized agents for batch RL that train on pre-collected, frozen datasets without environment interaction.

**Key Modifications**:

| Modification | Purpose | Implementation |
|-------------|---------|----------------|
| Replay Buffer | Uses `FixedReplayBuffer` instead of standard buffers | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:71-82]() |
| `step()` Method | Only records observations, no reward processing | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:53-65]() |
| `end_episode()` | Asserts eval mode, prevents training during episodes | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:67-69]() |
| Data Loading | Loads replay data from `replay_data_dir` with optional suffix filtering | Constructor parameters |

**Example: FixedReplayMultiNetworkDQNAgent**

The fixed replay variant inherits algorithmic behavior but changes data flow:

```mermaid
graph LR
    Agent["FixedReplayMultiNetworkDQNAgent"]
    Parent["MultiNetworkDQNAgent"]
    Buffer["FixedReplayBuffer"]
    Dataset["Pre-collected Dataset<br/>replay_data_dir"]
    
    Agent -->|"extends"| Parent
    Agent -->|"uses"| Buffer
    Buffer -->|"loads from"| Dataset
    
    Agent -.->|"overrides"| StepMethod["step()<br/>No reward processing"]
    Agent -.->|"overrides"| BuildReplay["_build_replay_buffer()<br/>Creates FixedReplayBuffer"]
```

**Sources**: [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-83]()

### Logged Agents

**Purpose**: Agents for data collection that periodically persist experiences to disk for later batch RL training.

**Key Modifications**:
- Use `LoggedReplayBuffer` or `LoggedPrioritizedReplayBuffer`
- Buffers automatically save to disk when full
- Otherwise identical to base agent behavior
- Used in baseline data collection pipeline

**Data Flow**:
1. Agent interacts with environment normally
2. Transitions stored in `LoggedReplayBuffer`
3. Buffer periodically serializes to `replay_logs/` directory
4. Creates DQN Replay Dataset for offline training

For detailed information on logged replay buffers, see [Logged Replay Buffers](#5.1).

**Sources**: Architecture diagrams, repository structure

---

## Agent-Network Integration

Agents and networks have a clean separation of concerns:

```mermaid
graph TB
    subgraph "Agent Responsibilities"
        Agent["Agent Class"]
        Training["Training Logic<br/>_build_train_op()"]
        Targets["Target Computation<br/>_build_target_q_op()"]
        Action["Action Selection<br/>_select_action()"]
        
        Agent --> Training
        Agent --> Targets
        Agent --> Action
    end
    
    subgraph "Network Responsibilities"
        Network["Network Class"]
        Features["Feature Extraction<br/>Convolutional layers"]
        Heads["Value Heads<br/>Q-value outputs"]
        
        Network --> Features
        Network --> Heads
    end
    
    Agent -->|"_create_network()<br/>instantiates"| Network
    Training -->|"uses outputs"| Network
    Targets -->|"uses outputs"| Network
    Action -->|"uses outputs"| Network
```

### Network Selection by Agent Type

| Agent Type | Default Network | Network Output | Key Feature |
|-----------|----------------|----------------|-------------|
| `MultiHeadDQNAgent` | `MultiHeadQNetwork` | `q_heads: [batch, actions, heads]` | Shared features, multiple heads |
| `MultiNetworkDQNAgent` | `MulitNetworkQNetwork` | `q_networks: [batch, actions, networks]` | Independent networks |
| `QuantileAgent` | `QuantileNetwork` | `logits: [batch, actions, atoms]` | Distributional outputs |
| Fixed Replay Variants | Same as base | Same as base | No network changes |

**Network Specification**: Agents receive network class as constructor parameter, enabling flexible network swapping via Gin configuration.

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:36](), [batch_rl/multi_head/multi_network_dqn_agent.py:38](), [batch_rl/multi_head/quantile_agent.py:41]()

---

## Agent Training Flow

### Standard Training Cycle

```mermaid
graph TB
    Start["Training Iteration Starts"]
    SampleBatch["_sample_batch()<br/>Sample from replay buffer"]
    BuildTarget["_build_target_q_op()<br/>Compute target Q-values"]
    BuildTrain["_build_train_op()<br/>Compute loss and gradients"]
    UpdateWeights["optimizer.minimize()<br/>Update network weights"]
    UpdateTarget["_sync_qt_ops<br/>Periodic target network sync"]
    
    Start --> SampleBatch
    SampleBatch --> BuildTarget
    BuildTarget --> BuildTrain
    BuildTrain --> UpdateWeights
    UpdateWeights --> UpdateTarget
    UpdateTarget --> Start
```

### Multi-Head Training Details

**Target Computation** ([batch_rl/multi_head/multi_head_dqn_agent.py:103-116]()):
- Computes `max_a Q(s', a)` independently for each head
- Broadcasts rewards and terminals across head dimension
- Returns: `[batch_size, num_heads]` target tensor

**Loss Computation** ([batch_rl/multi_head/multi_head_dqn_agent.py:118-136]()):
- Gathers Q-values for chosen actions per head
- Applies Huber loss independently per head
- Final loss: mean across all heads and batch samples

### Multi-Network Training Details

**Independent Optimizer Per Network** ([batch_rl/multi_head/multi_network_dqn_agent.py:204-211]()):
```python
self.optimizers = [copy.deepcopy(self.optimizer) for _ in range(self.num_networks)]
train_ops = []
for i in range(self.num_networks):
    var_list = tf.trainable_variables(scope='Online/subnet_{}'.format(i))
    train_op = self.optimizers[i].minimize(final_loss, var_list=var_list)
    train_ops.append(train_op)
return tf.group(*train_ops, name='merged_train_op')
```

Each network maintains its own optimizer state, allowing independent learning rates and momentum.

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:103-136](), [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]()

---

## Checkpoint and Initialization

### Checkpoint Loading

Agents support initialization from pre-trained checkpoints via `init_checkpoint_dir`:

**Loading Strategy**:
1. Check if current checkpoint exists in agent directory
2. If not, and `init_checkpoint_dir` is specified, load from that location
3. Enables transfer learning and warm-starting experiments

**Configuration** ([batch_rl/multi_head/multi_head_dqn_agent.py:67-71]()):
```python
if init_checkpoint_dir is not None:
    self._init_checkpoint_dir = os.path.join(init_checkpoint_dir, 'checkpoints')
else:
    self._init_checkpoint_dir = None
```

**Use Cases**:
- Initialize fixed replay agents from logged agent checkpoints
- Transfer learning across games
- Curriculum learning scenarios

**Sources**: [batch_rl/multi_head/multi_head_dqn_agent.py:37-71](), [batch_rl/multi_head/multi_network_dqn_agent.py:39-76]()

---

## Deep Exploration Strategy

`MultiNetworkDQNAgent` supports deep exploration when `use_deep_exploration=True`:

### Exploration Mechanism

```mermaid
graph LR
    BeginEpisode["begin_episode()"]
    SelectQFunc{"use_deep_exploration?"}
    RandomSelect["Randomly select<br/>one Q-network or<br/>random combination"]
    UseAverage["Use averaged<br/>Q-values"]
    Episode["Use selected Q-function<br/>for entire episode"]
    
    BeginEpisode --> SelectQFunc
    SelectQFunc -->|"True"| RandomSelect
    SelectQFunc -->|"False"| UseAverage
    RandomSelect --> Episode
```

### Implementation Details

**STOCHASTIC Transform** ([batch_rl/multi_head/multi_network_dqn_agent.py:148-161]()):
- Generates new random convex combination each episode
- Updates `_q_episode_transform` variable
- Computes episode Q-function: `Q_episode = Σ w_i * Q_i`

**IDENTITY Transform** ([batch_rl/multi_head/multi_network_dqn_agent.py:163-175]()):
- Randomly selects one network index per episode
- Uses only that network's Q-values for action selection
- Mimics Bootstrapped DQN exploration

**Training vs Evaluation**:
- Training mode (`eval_mode=False`): Uses episode-specific Q-function
- Evaluation mode (`eval_mode=True`): Uses averaged Q-values across all networks

**Sources**: [batch_rl/multi_head/multi_network_dqn_agent.py:127-184]()

---

## Summary of Agent Capabilities

| Agent | Ensemble | Distributional | Fixed Replay | Logged | Deep Exploration | Transform Strategy |
|-------|----------|---------------|--------------|--------|------------------|-------------------|
| `MultiHeadDQNAgent` | ✓ (shared features) | ✗ | See 6.4 | ✗ | ✗ | IDENTITY, STOCHASTIC |
| `MultiNetworkDQNAgent` | ✓ (independent nets) | ✗ | See 6.4 | ✗ | ✓ | IDENTITY, STOCHASTIC |
| `QuantileAgent` | ✗ | ✓ (quantile) | See 6.4 | See 6.3 | ✗ | N/A |
| Fixed Replay Variants | Inherits from base | Inherits from base | ✓ | ✗ | N/A | Same as base |
| Logged Variants | Inherits from base | Inherits from base | ✗ | ✓ | N/A | Same as base |

For detailed information on each agent variant:
- Multi-Head agents: [6.1](#6.1)
- Multi-Network agents: [6.2](#6.2)
- Quantile agents: [6.3](#6.3)
- Fixed Replay variants: [6.4](#6.4)

**Sources**: All agent implementation files

---

# Page: Multi-Head DQN Agent

# Multi-Head DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)
- [batch_rl/multi_head/multi_head_dqn_agent.py](batch_rl/multi_head/multi_head_dqn_agent.py)

</details>



## Purpose and Scope

This page documents the `MultiHeadDQNAgent` implementation, which extends the standard DQN algorithm with multiple Q-value estimation heads. This agent supports both Ensemble-DQN (independent heads) and Random Ensemble Mixture (REM) approaches through configurable transformation strategies.

For multi-network ensemble variants with fully independent networks, see [Multi-Network DQN Agent](#6.2). For fixed replay variants of this agent, see [Fixed Replay Agent Variants](#6.4). For the network architecture details, see [Ensemble Network Architectures](#7.2).

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py, batch_rl/multi_head/atari_helpers.py

## Overview

The Multi-Head DQN agent maintains multiple Q-value estimates (heads) for each action, sharing convolutional feature extraction layers but diverging at the output layer. This ensemble approach improves learning stability and enables exploration through diversity among the heads.

The agent supports two operational modes:
- **IDENTITY transformation**: Each head learns independently, producing Ensemble-DQN behavior
- **STOCHASTIC transformation**: Heads are randomly combined via a left stochastic matrix, implementing the REM algorithm

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:26-76

## Architecture

### Network Structure

The `MultiHeadQNetwork` architecture consists of shared convolutional layers followed by a multi-head output layer:

```mermaid
graph TB
    Input["Input State<br/>(84×84×4)"]
    
    subgraph "Shared Convolutional Layers"
        Conv1["Conv2D<br/>32 filters, 8×8, stride 4"]
        Conv2["Conv2D<br/>64 filters, 4×4, stride 2"]
        Conv3["Conv2D<br/>64 filters, 3×3, stride 1"]
        Flatten["Flatten"]
        Dense1["Dense 512<br/>ReLU activation"]
    end
    
    subgraph "Multi-Head Output"
        Dense2["Dense<br/>num_actions × num_heads<br/>No activation"]
        Reshape["Reshape<br/>[-1, num_actions, num_heads]"]
    end
    
    subgraph "Transformation"
        Transform["combine_q_functions()<br/>Apply transform_strategy"]
        QHeads["q_heads<br/>(transformed)"]
        QValues["q_values<br/>(mean across heads)"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flatten
    Flatten --> Dense1
    Dense1 --> Dense2
    Dense2 --> Reshape
    Reshape --> Transform
    Transform --> QHeads
    Transform --> QValues
```

**Diagram: Multi-Head Q-Network Architecture**

The network outputs three components via `MultiHeadNetworkType`:
- `q_heads`: Transformed Q-values per head (shape: `[batch, num_actions, num_heads]`)
- `unordered_q_heads`: Original Q-values before transformation
- `q_values`: Final Q-values (mean across heads) used for action selection

**Sources:** batch_rl/multi_head/atari_helpers.py:112-211

### Head Transformation Strategies

```mermaid
graph LR
    subgraph "Input"
        UQH["unordered_q_heads<br/>[batch, actions, heads]"]
    end
    
    subgraph "IDENTITY Strategy"
        I1["No transformation"]
        I2["q_heads = unordered_q_heads"]
    end
    
    subgraph "STOCHASTIC Strategy"
        S1["Generate random<br/>stochastic matrix"]
        S2["tf.tensordot with<br/>transform_matrix"]
        S3["q_heads = transformed"]
    end
    
    subgraph "Output"
        QH["q_heads<br/>(for training)"]
        QV["q_values<br/>(mean for action selection)"]
    end
    
    UQH -->|IDENTITY| I1
    I1 --> I2
    I2 --> QH
    
    UQH -->|STOCHASTIC| S1
    S1 --> S2
    S2 --> S3
    S3 --> QH
    
    QH --> QV
```

**Diagram: Transformation Strategy Flow**

The `combine_q_functions()` function [batch_rl/multi_head/atari_helpers.py:214-243]() implements both strategies:

| Strategy | Description | Use Case | Implementation |
|----------|-------------|----------|----------------|
| `IDENTITY` | No transformation applied | Ensemble-DQN | Returns heads unchanged |
| `STOCHASTIC` | Random convex combination via left stochastic matrix | REM | Applies `tf.tensordot` with transform matrix |

**Sources:** batch_rl/multi_head/atari_helpers.py:214-243, batch_rl/multi_head/multi_head_dqn_agent.py:30-76

## Implementation Details

### Class Hierarchy

```mermaid
graph TB
    DQNAgent["dqn_agent.DQNAgent<br/>(Dopamine)"]
    MultiHeadDQNAgent["MultiHeadDQNAgent<br/>batch_rl/multi_head/"]
    
    DQNAgent -->|extends| MultiHeadDQNAgent
    
    subgraph "Key Attributes"
        NH["num_heads<br/>Number of Q-heads"]
        TS["transform_strategy<br/>IDENTITY or STOCHASTIC"]
        NC["num_convex_combinations<br/>For STOCHASTIC mode"]
        QHT["_q_heads_transform<br/>Transformation matrix"]
    end
    
    MultiHeadDQNAgent -.-> NH
    MultiHeadDQNAgent -.-> TS
    MultiHeadDQNAgent -.-> NC
    MultiHeadDQNAgent -.-> QHT
```

**Diagram: MultiHeadDQNAgent Class Structure**

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:26-76

### Key Methods

#### Network Creation

The `_create_network()` method [batch_rl/multi_head/multi_head_dqn_agent.py:78-101]() instantiates the multi-head Q-network:

```mermaid
graph TB
    Start["_create_network(name)"]
    
    CheckTransform{"_q_heads_transform<br/>is None?"}
    CheckStrategy{"transform_strategy<br/>== 'STOCHASTIC'?"}
    CreateMatrix["Generate random_stochastic_matrix()<br/>dim=num_heads<br/>cols=num_convex_combinations"]
    
    AddKwargs["Add transform_matrix<br/>to kwargs"]
    InstantiateNet["Instantiate network<br/>with num_heads, transform_strategy"]
    Return["Return network"]
    
    Start --> CheckTransform
    CheckTransform -->|Yes| CheckStrategy
    CheckStrategy -->|Yes| CreateMatrix
    CreateMatrix --> AddKwargs
    CheckTransform -->|No| AddKwargs
    CheckStrategy -->|No| AddKwargs
    AddKwargs --> InstantiateNet
    InstantiateNet --> Return
```

**Diagram: Network Creation Flow**

The transformation matrix is created once and reused for both online and target networks to ensure consistency.

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:78-101, batch_rl/multi_head/atari_helpers.py:384-389

#### Target Q-Value Computation

The `_build_target_q_op()` method [batch_rl/multi_head/multi_head_dqn_agent.py:103-116]() computes target values for each head:

```mermaid
graph TB
    NextState["_replay_next_target_net_outputs"]
    QHeads["q_heads<br/>[batch, actions, heads]"]
    
    MaxOp["tf.reduce_max(axis=1)<br/>Max Q per head"]
    NextQMax["replay_next_qt_max<br/>[batch, heads]"]
    
    Terminals["_replay.terminals<br/>[batch]"]
    IsNonTerm["is_non_terminal<br/>[batch, 1]"]
    
    Rewards["_replay.rewards<br/>[batch]"]
    ExpandRewards["Expand dims<br/>[batch, 1]"]
    
    Target["target_q_op<br/>rewards + γ × next_q × (1-terminal)<br/>[batch, heads]"]
    
    NextState --> QHeads
    QHeads --> MaxOp
    MaxOp --> NextQMax
    
    Terminals --> IsNonTerm
    Rewards --> ExpandRewards
    
    ExpandRewards --> Target
    NextQMax --> Target
    IsNonTerm --> Target
```

**Diagram: Target Q-Value Computation per Head**

Each head gets its own target value based on its maximum next-state Q-value estimate.

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:103-116

#### Training Operation

The `_build_train_op()` method [batch_rl/multi_head/multi_head_dqn_agent.py:118-136]() constructs the loss and optimization:

```mermaid
graph TB
    ReplayOuts["_replay_net_outputs.q_heads<br/>[batch, actions, heads]"]
    Actions["_replay.actions<br/>[batch]"]
    
    GatherND["tf.gather_nd()<br/>Select Q-values for taken actions"]
    ChosenQ["replay_chosen_q<br/>[batch, heads]"]
    
    Target["_build_target_q_op()<br/>[batch, heads]"]
    StopGrad["tf.stop_gradient()"]
    
    Loss["tf.losses.huber_loss()<br/>Per-sample, per-head loss<br/>[batch, heads]"]
    ReduceMean1["tf.reduce_mean(axis=0)<br/>Average over batch"]
    HeadLosses["q_head_losses<br/>[heads]"]
    ReduceMean2["tf.reduce_mean()<br/>Average over heads"]
    FinalLoss["final_loss<br/>(scalar)"]
    
    Minimize["optimizer.minimize(final_loss)"]
    TrainOp["train_op"]
    
    ReplayOuts --> GatherND
    Actions --> GatherND
    GatherND --> ChosenQ
    
    Target --> StopGrad
    StopGrad --> Loss
    ChosenQ --> Loss
    
    Loss --> ReduceMean1
    ReduceMean1 --> HeadLosses
    HeadLosses --> ReduceMean2
    ReduceMean2 --> FinalLoss
    FinalLoss --> Minimize
    Minimize --> TrainOp
```

**Diagram: Training Operation Construction**

The loss is computed independently for each head, then averaged. This allows each head to learn from its own target while maintaining computational efficiency.

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:118-136

## Training Procedure

The multi-head training procedure follows standard DQN with modifications for multiple heads:

| Training Step | Standard DQN | Multi-Head DQN |
|---------------|--------------|----------------|
| **Action Selection** | Argmax of Q-values | Argmax of mean Q-values across heads |
| **Experience Storage** | Store (s, a, r, s') | Store (s, a, r, s') (unchanged) |
| **Sample Batch** | Sample transitions | Sample transitions (unchanged) |
| **Compute Targets** | Single target per transition | One target per head per transition |
| **Compute Loss** | Single Huber loss | Huber loss per head, then average |
| **Update** | Update network | Update shared layers and all heads |

**Key Differences:**

1. **Multiple Targets**: Each transition generates `num_heads` target values [batch_rl/multi_head/multi_head_dqn_agent.py:103-116]()
2. **Per-Head Loss**: Loss is computed for each head separately before averaging [batch_rl/multi_head/multi_head_dqn_agent.py:129-132]()
3. **Shared Gradients**: All heads share convolutional layers, so gradients from all heads influence shared features

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:103-136

## Transformation Strategies

### IDENTITY Strategy (Ensemble-DQN)

With `transform_strategy='IDENTITY'`, each head learns independently:

- **No transformation** applied to Q-heads [batch_rl/multi_head/atari_helpers.py:238-239]()
- Each head maintains its own Q-value estimates
- Action selection uses the average across all heads
- Provides diversity through independent learning

**Use Case**: Standard ensemble learning where each head explores different Q-value estimates independently.

### STOCHASTIC Strategy (REM)

With `transform_strategy='STOCHASTIC'`, heads are randomly combined:

- **Random stochastic matrix** transforms Q-heads [batch_rl/multi_head/atari_helpers.py:232-237]()
- Matrix dimensions: `[num_heads, num_convex_combinations]`
- Transformation: `q_heads = tensordot(unordered_q_heads, transform_matrix, axes=[[2], [0]])`
- Creates random convex combinations of the original heads

**Matrix Generation** [batch_rl/multi_head/atari_helpers.py:384-389]():
```
Random uniform values → L1 normalization (column-wise) → Left stochastic matrix
```

Each column of the matrix is a convex combination (sums to 1, all non-negative).

**Use Case**: REM algorithm, which has been shown to improve performance by reducing overestimation bias through random ensembling.

**Sources:** batch_rl/multi_head/atari_helpers.py:214-243, batch_rl/multi_head/atari_helpers.py:384-389, batch_rl/multi_head/multi_head_dqn_agent.py:88-94

## Configuration Parameters

The agent is configured via Gin bindings. Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_heads` | int | 1 | Number of Q-value heads per action |
| `transform_strategy` | str | 'IDENTITY' | Transformation strategy: 'IDENTITY' or 'STOCHASTIC' |
| `num_convex_combinations` | int | 1 | Number of convex combinations for STOCHASTIC mode |
| `network` | class | `MultiHeadQNetwork` | Network architecture class |
| `init_checkpoint_dir` | str | None | Directory for loading initial checkpoint |

**Example Gin Configuration for Ensemble-DQN:**
```
MultiHeadDQNAgent.num_heads = 10
MultiHeadDQNAgent.transform_strategy = 'IDENTITY'
```

**Example Gin Configuration for REM:**
```
MultiHeadDQNAgent.num_heads = 10
MultiHeadDQNAgent.transform_strategy = 'STOCHASTIC'
MultiHeadDQNAgent.num_convex_combinations = 10
```

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:26-76

## Network Output Types

The agent uses named tuples for structured network outputs:

```mermaid
graph TB
    NetOut["MultiHeadNetworkType"]
    
    subgraph "Fields"
        QH["q_heads<br/>[batch, actions, heads]<br/>Transformed Q-values for training"]
        UQH["unordered_q_heads<br/>[batch, actions, heads]<br/>Original Q-values before transform"]
        QV["q_values<br/>[batch, actions]<br/>Mean Q-values for action selection"]
    end
    
    NetOut --> QH
    NetOut --> UQH
    NetOut --> QV
    
    subgraph "Usage"
        Train["Training: Uses q_heads"]
        Action["Action Selection: Uses q_values"]
        Target["Target Network: Uses q_heads"]
    end
    
    QH --> Train
    QH --> Target
    QV --> Action
```

**Diagram: MultiHeadNetworkType Named Tuple Structure**

The `MultiHeadNetworkType` namedtuple [batch_rl/multi_head/atari_helpers.py:25-26]() provides:
- `q_heads`: Used for computing losses during training
- `unordered_q_heads`: Preserved for analysis/debugging
- `q_values`: Used for epsilon-greedy action selection

**Sources:** batch_rl/multi_head/atari_helpers.py:25-26, batch_rl/multi_head/atari_helpers.py:209-211

## Integration with Fixed Replay

The multi-head agent has a fixed replay variant for batch RL:

```mermaid
graph TB
    MHDQN["MultiHeadDQNAgent<br/>batch_rl/multi_head/"]
    FRMHDQN["FixedReplayMultiHeadDQNAgent<br/>batch_rl/fixed_replay/agents/"]
    
    MHDQN -->|extends| FRMHDQN
    
    Addition["Adds:<br/>• Fixed replay buffer integration<br/>• No epsilon-greedy exploration<br/>• Batch RL specific logging"]
    
    FRMHDQN -.-> Addition
```

**Diagram: Fixed Replay Extension**

For detailed information about the fixed replay variant, see [Fixed Replay Agent Variants](#6.4).

**Sources:** batch_rl/multi_head/multi_head_dqn_agent.py:26-27

---

# Page: Multi-Network DQN Agent

# Multi-Network DQN Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)

</details>



## Purpose and Scope

This page documents the Multi-Network DQN Agent (`MultiNetworkDQNAgent`), which implements ensemble-based Deep Q-Learning with multiple independent Q-networks. Unlike the Multi-Head DQN Agent ([6.1](#6.1)) which shares convolutional layers across multiple output heads, the Multi-Network agent creates entirely separate neural networks for maximum diversity in Q-value estimation.

This agent is the primary implementation of Random Ensemble Mixture (REM) in the codebase, and also supports standard ensemble methods. For batch RL applications using pre-collected data, see the Fixed Replay variant documented in section [6.4](#6.4).

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:1-212](), [batch_rl/multi_head/atari_helpers.py:322-382]()

---

## Architectural Comparison: Multi-Head vs Multi-Network

The Multi-Network agent differs fundamentally from the Multi-Head agent in how it achieves ensemble diversity:

```mermaid
graph TB
    subgraph MultiHead["Multi-Head Architecture"]
        MH_Input["State Input<br/>(84×84×4)"]
        MH_Conv["Shared Conv Stack<br/>Conv1, Conv2, Conv3<br/>Dense 512"]
        MH_Heads["Multiple Output Heads<br/>num_actions × num_heads"]
        
        MH_Input --> MH_Conv
        MH_Conv --> MH_Heads
    end
    
    subgraph MultiNetwork["Multi-Network Architecture"]
        MN_Input["State Input<br/>(84×84×4)"]
        
        MN_Net1["Independent Network 1<br/>Full Conv + Dense Stack<br/>→ Q-values"]
        MN_Net2["Independent Network 2<br/>Full Conv + Dense Stack<br/>→ Q-values"]
        MN_NetN["Independent Network N<br/>Full Conv + Dense Stack<br/>→ Q-values"]
        
        MN_Input --> MN_Net1
        MN_Input --> MN_Net2
        MN_Input --> MN_NetN
        
        MN_Net1 --> MN_Combine["Combine via<br/>Transform Strategy"]
        MN_Net2 --> MN_Combine
        MN_NetN --> MN_Combine
    end
    
    MH_Heads -.->|"Lower diversity<br/>shared features"| Comparison
    MN_Combine -.->|"Higher diversity<br/>independent learning"| Comparison
```

**Key Differences:**

| Aspect | Multi-Head | Multi-Network |
|--------|-----------|---------------|
| Parameter sharing | Shared conv layers | No sharing |
| Diversity | Limited (same features) | Maximum (independent networks) |
| Memory footprint | Small | Large (N× base network) |
| Computation | Efficient | Expensive (N forward passes) |
| Device placement | Single device | Can distribute across GPUs |

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211](), [batch_rl/multi_head/atari_helpers.py:322-382]()

---

## Network Architecture: MulitNetworkQNetwork

The `MulitNetworkQNetwork` class creates and manages multiple independent `NatureDQNNetwork` instances:

### Class Structure

```mermaid
graph LR
    MNNQ["MulitNetworkQNetwork<br/>(tf.keras.Model)"]
    
    Net1["NatureDQNNetwork<br/>subnet_0"]
    Net2["NatureDQNNetwork<br/>subnet_1"]
    NetN["NatureDQNNetwork<br/>subnet_N"]
    
    MNNQ -->|"creates"| Net1
    MNNQ -->|"creates"| Net2
    MNNQ -->|"creates"| NetN
    
    Net1 --> Stack1["Conv Stack<br/>Dense Layers<br/>Output: num_actions"]
    Net2 --> Stack2["Conv Stack<br/>Dense Layers<br/>Output: num_actions"]
    NetN --> StackN["Conv Stack<br/>Dense Layers<br/>Output: num_actions"]
    
    Stack1 --> Combine["combine_q_functions()<br/>Transform + Average"]
    Stack2 --> Combine
    StackN --> Combine
    
    Combine --> Output["MultiNetworkNetworkType<br/>q_networks<br/>unordered_q_networks<br/>q_values"]
```

### Network Initialization

Networks are created in the `__init__` method with optional device placement:

```mermaid
graph TB
    Init["__init__()<br/>num_networks=N<br/>transform_strategy<br/>device_fn"]
    
    Loop["for i in range(num_networks)"]
    
    Device["tf.device<br/>device_fn(i)"]
    
    Create["NatureDQNNetwork<br/>name='subnet_i'"]
    
    Append["Append to<br/>self._q_networks"]
    
    Init --> Loop
    Loop --> Device
    Device --> Create
    Create --> Append
    Append -.->|"next iteration"| Loop
```

**Device Placement Strategy:** By default, networks are distributed across GPUs using `lambda i: '/gpu:{}'.format(i // 4)`, placing 4 networks per GPU. This allows scaling to large ensembles across multiple GPUs.

**Sources:** [batch_rl/multi_head/atari_helpers.py:330-361]()

### Forward Pass

The `call()` method processes state through all networks:

**Network Output Format:**
```
MultiNetworkNetworkType(
    q_networks: [batch, num_actions, num_networks]  # Transformed
    unordered_q_networks: [batch, num_actions, num_networks]  # Original
    q_values: [batch, num_actions]  # Mean across networks
)
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:363-381]()

---

## Agent Implementation: MultiNetworkDQNAgent

The `MultiNetworkDQNAgent` class extends `dqn_agent.DQNAgent` to support multiple independent Q-networks.

### Class Hierarchy

```mermaid
graph TB
    DQNAgent["dopamine.agents.dqn.DQNAgent<br/>(base class)"]
    
    MNDQN["MultiNetworkDQNAgent<br/>batch_rl.multi_head"]
    
    FRMNDQN["FixedReplayMultiNetworkDQNAgent<br/>batch_rl.fixed_replay.agents"]
    
    DQNAgent -->|"extends"| MNDQN
    MNDQN -->|"extends"| FRMNDQN
```

### Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_networks` | int | 1 | Number of independent Q-networks |
| `transform_strategy` | str | 'IDENTITY' | Transformation strategy ('IDENTITY' or 'STOCHASTIC') |
| `num_convex_combinations` | int | 1 | Number of random convex combinations for REM |
| `network` | class | `MulitNetworkQNetwork` | Network architecture class |
| `init_checkpoint_dir` | str | None | Directory for initial checkpoint loading |
| `use_deep_exploration` | bool | False | Enable Bootstrapped-DQN-style exploration |

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:32-84]()

### Network Creation

The `_create_network()` method instantiates the multi-network architecture:

```mermaid
graph TB
    Create["_create_network(name)"]
    
    CheckTransform{"transform_strategy<br/>== 'STOCHASTIC'?"}
    
    GenMatrix["random_stochastic_matrix()<br/>dim=num_networks<br/>cols=num_convex_combinations"]
    
    DeviceFn["Set device_fn<br/>lambda i: '/gpu:{}'.format(i // 4)"]
    
    Instantiate["MulitNetworkQNetwork<br/>num_networks<br/>transform_strategy<br/>transform_matrix"]
    
    Create --> CheckTransform
    CheckTransform -->|"Yes"| GenMatrix
    CheckTransform -->|"No"| DeviceFn
    GenMatrix --> DeviceFn
    DeviceFn --> Instantiate
```

**Transform Matrix Generation:** For REM (`STOCHASTIC` mode), a random left stochastic matrix is created once and reused for all network calls. This matrix has dimensions `[num_networks, num_convex_combinations]` with columns that sum to 1.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:86-110](), [batch_rl/multi_head/atari_helpers.py:384-389]()

---

## Transformation Strategies

The agent supports two strategies for combining Q-networks:

### IDENTITY Strategy (Standard Ensemble)

```mermaid
graph LR
    subgraph Networks
        Q1["Q-Network 1<br/>Q₁(s,a)"]
        Q2["Q-Network 2<br/>Q₂(s,a)"]
        QN["Q-Network N<br/>Qₙ(s,a)"]
    end
    
    subgraph Output
        Q1 --> Mean["Average<br/>Q(s,a) = Σ Qᵢ(s,a) / N"]
        Q2 --> Mean
        QN --> Mean
    end
    
    Mean --> Action["Action Selection<br/>argmax Q(s,a)"]
```

**Use Case:** Standard ensemble DQN where all networks contribute equally.

**Code Implementation:**
```python
# No transformation applied
q_values = tf.reduce_mean(q_functions, axis=-1)
```

### STOCHASTIC Strategy (REM)

```mermaid
graph TB
    subgraph Networks
        Q1["Q-Network 1"]
        Q2["Q-Network 2"]
        QN["Q-Network N"]
    end
    
    Matrix["Transform Matrix<br/>[N × K]<br/>Random left stochastic<br/>columns sum to 1"]
    
    subgraph Combinations
        C1["Combination 1<br/>Σ αᵢ₁ Qᵢ"]
        C2["Combination 2<br/>Σ αᵢ₂ Qᵢ"]
        CK["Combination K<br/>Σ αᵢₖ Qᵢ"]
    end
    
    Q1 --> Matrix
    Q2 --> Matrix
    QN --> Matrix
    
    Matrix --> C1
    Matrix --> C2
    Matrix --> CK
    
    C1 --> Avg["Average<br/>across combinations"]
    C2 --> Avg
    CK --> Avg
```

**Use Case:** Random Ensemble Mixture (REM) which creates diverse Q-function estimates through random linear combinations.

**Code Implementation:**
```python
# Apply transform matrix: [batch, actions, networks] × [networks, combinations]
q_functions = tf.tensordot(q_functions, left_stochastic_matrix, axes=[[2], [0]])
q_values = tf.reduce_mean(q_functions, axis=-1)  # Average over combinations
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:214-243](), [batch_rl/multi_head/multi_network_dqn_agent.py:99-104]()

---

## Training Mechanics

### Target Q-Value Computation

The agent computes target Q-values using all networks:

```mermaid
graph TB
    NextState["Next State<br/>s'"]
    
    TargetNet["Target Network<br/>(all N networks)"]
    
    NextState --> TargetNet
    
    TargetNet --> QNetworks["q_networks<br/>[batch, actions, N]"]
    
    QNetworks --> MaxAction["Max over actions<br/>[batch, N]"]
    
    Reward["Reward<br/>r"]
    Terminal["Terminal<br/>flag"]
    Gamma["γ"]
    
    MaxAction --> Combine["r + γ * max Q' * (1-terminal)<br/>[batch, N]"]
    Reward --> Combine
    Terminal --> Combine
    Gamma --> Combine
    
    Combine --> Target["Target for each network<br/>[batch, N]"]
```

**Key Point:** Each network in the ensemble has its own target value, maintaining diversity in learning.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:112-125]()

### Loss Computation and Optimization

The training process computes and optimizes losses for each network independently:

```mermaid
graph TB
    ReplayBatch["Replay Batch<br/>(s, a, r, s', terminal)"]
    
    OnlineNet["Online Networks<br/>(N networks)"]
    
    ReplayBatch --> OnlineNet
    
    OnlineNet --> QChosen["Q(s,a) for each network<br/>[batch, N]"]
    
    Target["Target Q-values<br/>[batch, N]"]
    
    QChosen --> Loss["Huber Loss<br/>per network"]
    Target --> Loss
    
    Loss --> HeadLosses["Per-network losses<br/>[N]"]
    
    HeadLosses --> FinalLoss["Mean loss<br/>across networks"]
    
    subgraph Optimizers
        Opt1["Optimizer 1<br/>updates subnet_0"]
        Opt2["Optimizer 2<br/>updates subnet_1"]
        OptN["Optimizer N<br/>updates subnet_N"]
    end
    
    FinalLoss --> Opt1
    FinalLoss --> Opt2
    FinalLoss --> OptN
    
    Opt1 --> Merged["Merged Train Op<br/>tf.group"]
    Opt2 --> Merged
    OptN --> Merged
```

**Independent Optimization:** Each network has its own optimizer instance and updates only its own parameters, allowing for independent learning trajectories.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]()

### Variable Scoping

Networks are scoped for independent parameter updates:

```
Online/
├── subnet_0/
│   ├── Conv/
│   ├── fully_connected/
│   └── ...
├── subnet_1/
│   ├── Conv/
│   ├── fully_connected/
│   └── ...
└── subnet_N/
    ├── Conv/
    ├── fully_connected/
    └── ...
```

Each optimizer targets only the variables in its corresponding scope: `tf.trainable_variables(scope='Online/subnet_{i}')`.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:208-209]()

---

## Deep Exploration

The agent supports an exploration strategy inspired by Bootstrapped DQN:

### Exploration Mechanism

```mermaid
graph TB
    EpisodeStart["begin_episode()"]
    
    CheckDeep{"use_deep_exploration<br/>== True?"}
    
    SelectNet["Randomly select<br/>one network or combination"]
    
    UseForEpisode["Use selected network<br/>for entire episode"]
    
    EpisodeStart --> CheckDeep
    CheckDeep -->|"Yes"| SelectNet
    SelectNet --> UseForEpisode
    CheckDeep -->|"No"| UseAverage["Use average<br/>of all networks"]
```

### Implementation Details

**For IDENTITY Strategy:**
- Randomly select one network index: `i ∈ {0, 1, ..., N-1}`
- Use only that network's Q-values for action selection during the episode
- Variable: `self._q_function_index`

**For STOCHASTIC Strategy:**
- Generate a random convex combination (single column stochastic vector)
- Use this combination for all actions in the episode
- Variable: `self._q_episode_transform`

**Action Selection Logic:**

```mermaid
graph TB
    SelectAction["_select_action()"]
    
    CheckMode{"eval_mode?"}
    
    UseEval["Use q_argmax_eval<br/>(average of all networks)"]
    
    UseTrain["Use q_argmax_train<br/>(episode-specific network)"]
    
    SelectAction --> CheckMode
    CheckMode -->|"True"| UseEval
    CheckMode -->|"False"| UseTrain
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:127-184]()

---

## Fixed Replay Variant

The `FixedReplayMultiNetworkDQNAgent` enables batch RL training with the multi-network architecture:

### Integration with Fixed Replay Buffer

```mermaid
graph TB
    FRMNDQN["FixedReplayMultiNetworkDQNAgent"]
    
    Init["__init__()<br/>replay_data_dir<br/>replay_suffix"]
    
    BuildReplay["_build_replay_buffer()"]
    
    WFRB["WrappedFixedReplayBuffer"]
    
    LoadData["Load pre-collected<br/>replay data from disk"]
    
    Train["Train multi-network<br/>without environment<br/>interaction"]
    
    FRMNDQN --> Init
    Init --> BuildReplay
    BuildReplay --> WFRB
    WFRB --> LoadData
    LoadData --> Train
```

### Key Differences from Online Variant

| Aspect | Online Variant | Fixed Replay Variant |
|--------|----------------|----------------------|
| Data source | Live environment interaction | Pre-collected replay data |
| `step()` method | Updates replay buffer | Only records observation |
| `end_episode()` | Normal operation | Requires eval mode |
| Replay buffer | Standard/Prioritized | `FixedReplayBuffer` |

### Disabled Methods

The fixed replay variant simplifies the agent for batch RL:

```python
def step(self, reward, observation):
    """No replay buffer updates."""
    self._record_observation(observation)
    self.action = self._select_action()
    return self.action

def end_episode(self, reward):
    """Must be in eval mode."""
    assert self.eval_mode, 'Eval mode is not set to be True.'
    super(FixedReplayMultiNetworkDQNAgent, self).end_episode(reward)
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:1-83]()

---

## Configuration and Usage

### Gin Configuration Parameters

Common configuration settings for the Multi-Network agent:

```
# Basic ensemble (IDENTITY strategy)
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'IDENTITY'

# REM with random convex combinations
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.num_convex_combinations = 10

# Deep exploration
MultiNetworkDQNAgent.use_deep_exploration = True

# Fixed replay variant
FixedReplayMultiNetworkDQNAgent.replay_data_dir = '/path/to/replay/data'
FixedReplayMultiNetworkDQNAgent.replay_suffix = 1
```

### Typical Configurations

| Configuration | Networks | Strategy | Convex Combos | Use Case |
|---------------|----------|----------|---------------|----------|
| Ensemble-DQN | 10 | IDENTITY | - | Standard ensemble |
| REM | 10 | STOCHASTIC | 10 | Random ensemble mixture |
| REM-Small | 4 | STOCHASTIC | 4 | Faster training |
| Deep-REM | 10 | STOCHASTIC | 1 | With `use_deep_exploration=True` |

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:28-84]()

---

## Performance Considerations

### Memory Requirements

The Multi-Network agent has significant memory overhead:

**Memory per Network:**
- Conv layers: ~2.5M parameters
- Dense layers: ~2.6M parameters
- **Total per network:** ~5.1M parameters

**Total Memory:** `N × 5.1M parameters × (online + target) × 4 bytes ≈ 40N MB`

For 10 networks: ~400 MB just for model parameters.

### Computational Cost

**Forward Pass:**
- Each network performs full forward computation
- No parameter sharing
- **Cost:** O(N × base_network_cost)

**Training:**
- N independent gradient computations
- N optimizer updates
- Overhead from device synchronization

### Device Placement Strategy

The default device placement distributes networks across GPUs:

```python
device_fn = lambda i: '/gpu:{}'.format(i // 4)
```

**Example distribution (10 networks, 3 GPUs):**
- GPU 0: networks 0-3
- GPU 1: networks 4-7  
- GPU 2: networks 8-9

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:97]()

---

## Comparison with Related Agents

### Multi-Network vs Multi-Head

```mermaid
graph TB
    subgraph Shared["Shared Characteristics"]
        Both["Both support:<br/>- IDENTITY transform<br/>- STOCHASTIC transform (REM)<br/>- Deep exploration<br/>- Fixed replay variants"]
    end
    
    subgraph MN["Multi-Network Advantages"]
        MN1["Maximum diversity<br/>(independent learning)"]
        MN2["Better for REM<br/>(more distinct functions)"]
        MN3["Scalable across GPUs"]
    end
    
    subgraph MH["Multi-Head Advantages"]
        MH1["Parameter efficient<br/>(shared conv layers)"]
        MH2["Faster training<br/>(single forward pass)"]
        MH3["Lower memory footprint"]
    end
```

### When to Use Each

**Use Multi-Network when:**
- Maximum ensemble diversity is needed
- Training REM at scale
- Multiple GPUs are available
- Memory is not a constraint

**Use Multi-Head when:**
- Memory is limited
- Faster training is required
- Single GPU setup
- Moderate ensemble size (< 10 heads)

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211](), [batch_rl/multi_head/atari_helpers.py:322-382]()

---

# Page: Quantile Agents

# Quantile Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/agents/quantile_agent.py](batch_rl/baselines/agents/quantile_agent.py)
- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)
- [batch_rl/multi_head/quantile_agent.py](batch_rl/multi_head/quantile_agent.py)
- [online/configs/quantile.gin](online/configs/quantile.gin)

</details>



This document covers the quantile regression agents that implement distributional reinforcement learning using quantile estimation. Quantile agents learn a discrete approximation of the full value distribution rather than just expected values, using the approach from "Distributional Reinforcement Learning with Quantile Regression" (Dabney et al., 2017).

For fixed replay variants of quantile agents used in batch RL, see [Fixed Replay Agent Variants](#6.4). For the network architecture implementation details, see [Network Architectures](#7).

---

## Overview

Quantile agents extend the standard DQN framework by learning distributional estimates of Q-values. Instead of learning a single expected Q-value for each action, quantile agents learn a set of quantiles that approximate the distribution of returns. This provides richer information about the uncertainty and shape of the value distribution.

**Key Characteristics:**

| Aspect | Standard DQN | Quantile Agent |
|--------|-------------|----------------|
| Q-value representation | Single scalar per action | Distribution of `num_atoms` quantiles per action |
| Network output | `num_actions` values | `num_actions × num_atoms` values |
| Loss function | TD error / Huber loss | Quantile Huber loss |
| Base class | `DQNAgent` | `RainbowAgent` |
| Action selection | argmax of Q-values | argmax of mean quantiles |

**Sources:** [batch_rl/multi_head/quantile_agent.py:1-221](), [batch_rl/multi_head/atari_helpers.py:35-109]()

---

## Agent Architecture

The quantile agent hierarchy extends Dopamine's `RainbowAgent`, reusing its infrastructure for prioritized replay and multi-step returns while replacing the distributional C51 approach with quantile regression.

```mermaid
graph TB
    subgraph "Dopamine Framework"
        DQNAgent["DQNAgent<br/>(dopamine.agents.dqn)"]
        RainbowAgent["RainbowAgent<br/>(dopamine.agents.rainbow)"]
        
        DQNAgent -->|"extends"| RainbowAgent
    end
    
    subgraph "Batch RL Framework"
        QuantileAgent["QuantileAgent<br/>(batch_rl.multi_head)"]
        LoggedQuantileAgent["LoggedQuantileAgent<br/>(batch_rl.baselines.agents)"]
        FixedReplayQuantileAgent["FixedReplayQuantileAgent<br/>(batch_rl.fixed_replay.agents)"]
        
        RainbowAgent -->|"extends<br/>replaces C51 with quantiles"| QuantileAgent
        QuantileAgent -->|"adds logging"| LoggedQuantileAgent
        QuantileAgent -->|"adds fixed replay"| FixedReplayQuantileAgent
    end
    
    subgraph "Network Architectures"
        QuantileNetwork["QuantileNetwork<br/>(atari_helpers.py)"]
        
        QuantileAgent -.->|"uses"| QuantileNetwork
        LoggedQuantileAgent -.->|"uses"| QuantileNetwork
        FixedReplayQuantileAgent -.->|"uses"| QuantileNetwork
    end
    
    subgraph "Replay Buffers"
        StandardReplay["Prioritized<br/>Replay Buffer"]
        LoggedReplay["Logged Prioritized<br/>Replay Buffer"]
        FixedReplay["Fixed<br/>Replay Buffer"]
        
        QuantileAgent -.->|"uses"| StandardReplay
        LoggedQuantileAgent -.->|"uses"| LoggedReplay
        FixedReplayQuantileAgent -.->|"uses"| FixedReplay
    end
```

**Sources:** [batch_rl/multi_head/quantile_agent.py:34-116](), [batch_rl/baselines/agents/quantile_agent.py:29-74]()

---

## QuantileAgent Implementation

The `QuantileAgent` class implements the core quantile regression algorithm. It extends `RainbowAgent` but overrides key methods to implement quantile-based value estimation.

### Class Structure

```mermaid
graph LR
    subgraph "QuantileAgent"
        Init["__init__()<br/>Lines 37-115"]
        CreateNetwork["_create_network()<br/>Lines 117-131"]
        BuildTarget["_build_target_distribution()<br/>Lines 133-156"]
        BuildTrain["_build_train_op()<br/>Lines 158-221"]
        
        Init -->|"configures"| CreateNetwork
        CreateNetwork -.->|"used by"| BuildTarget
        BuildTarget -->|"used by"| BuildTrain
    end
    
    subgraph "Key Parameters"
        NumAtoms["num_atoms<br/>Number of quantiles<br/>Default: 200"]
        Kappa["kappa<br/>Huber loss cutoff<br/>Default: 1.0"]
        ReplayScheme["replay_scheme<br/>uniform or prioritized<br/>Default: prioritized"]
    end
    
    Init -.->|"sets"| NumAtoms
    Init -.->|"sets"| Kappa
    Init -.->|"sets"| ReplayScheme
```

### Constructor Parameters

The `QuantileAgent.__init__()` method accepts the following key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_atoms` | int | 200 | Number of quantiles representing the value distribution |
| `kappa` | float | 1.0 | Huber loss cutoff for quantile regression |
| `replay_scheme` | str | 'prioritized' | Either 'uniform' or 'prioritized' replay |
| `gamma` | float | 0.99 | Discount factor |
| `update_horizon` | int | 1 | Multi-step return horizon (n-step) |
| `epsilon_train` | float | 0.1 | Exploration epsilon during training |
| `optimizer` | tf.train.Optimizer | AdamOptimizer | Optimizer with learning_rate=0.00005 |

**Sources:** [batch_rl/multi_head/quantile_agent.py:37-115]()

---

## Network Architecture

The `QuantileNetwork` outputs `num_actions × num_atoms` values representing the quantile distribution for each action. The network shares the standard Nature DQN convolutional architecture but differs in its final layer.

### QuantileNetwork Structure

```mermaid
graph TB
    Input["Input State<br/>84×84×4 frames"]
    
    subgraph "Shared Convolutional Layers"
        Conv1["conv1<br/>32 filters, 8×8, stride 4<br/>ReLU"]
        Conv2["conv2<br/>64 filters, 4×4, stride 2<br/>ReLU"]
        Conv3["conv3<br/>64 filters, 3×3, stride 1<br/>ReLU"]
        Flatten["flatten"]
        Dense1["dense1<br/>512 units, ReLU"]
    end
    
    subgraph "Quantile Output Layer"
        Dense2["dense2<br/>num_actions × num_atoms units"]
        Reshape["Reshape to<br/>[batch, num_actions, num_atoms]"]
    end
    
    subgraph "Outputs"
        Logits["logits<br/>Quantile values per action"]
        QValues["q_values<br/>Mean of quantiles<br/>argmax for action selection"]
        Probs["probabilities<br/>(uniform for quantiles)"]
    end
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flatten
    Flatten --> Dense1
    Dense1 --> Dense2
    Dense2 --> Reshape
    Reshape --> Logits
    Logits -->|"mean(axis=2)"| QValues
    Logits -.->|"softmax(zeros)"| Probs
```

The `call()` method [batch_rl/multi_head/atari_helpers.py:96-109]() returns a `QuantileNetworkType` named tuple containing:
- `q_values`: Mean of quantiles, shape `[batch, num_actions]`
- `logits`: Raw quantile values, shape `[batch, num_actions, num_atoms]`
- `probabilities`: Uniform probabilities (all quantiles equally weighted)

**Sources:** [batch_rl/multi_head/atari_helpers.py:35-109]()

---

## Quantile Huber Loss

The quantile regression loss combines Huber loss with asymmetric weighting based on quantile locations. This enables learning the full distribution rather than just the mean.

### Target Distribution Construction

The method `_build_target_distribution()` constructs quantile targets using the Bellman equation applied to each quantile:

```mermaid
graph TB
    subgraph "Input Components"
        Rewards["rewards<br/>shape: [batch, 1]"]
        Terminals["terminals<br/>shape: [batch]"]
        NextQValues["next_target_net_outputs<br/>q_values"]
        NextLogits["next_target_net_outputs<br/>logits"]
    end
    
    subgraph "Target Computation"
        NextAction["next_qt_argmax<br/>argmax(next_q_values)<br/>Best action per sample"]
        GammaTerminal["gamma_with_terminal<br/>γ × (1 - terminal)"]
        NextQuantiles["next_logits<br/>Quantiles for best action"]
        
        NextQValues --> NextAction
        Terminals --> GammaTerminal
        NextAction -->|"gather_nd"| NextQuantiles
        NextLogits --> NextQuantiles
    end
    
    subgraph "Target Distribution"
        Target["target_distribution<br/>rewards + γ × next_quantiles<br/>shape: [batch, num_atoms]"]
        
        Rewards --> Target
        GammaTerminal --> Target
        NextQuantiles --> Target
    end
```

The target for each quantile τ is: **r + γ × Z_τ(s', argmax_a Q(s', a))**

**Sources:** [batch_rl/multi_head/quantile_agent.py:133-156]()

### Loss Computation

The `_build_train_op()` method implements the quantile Huber loss from Equation 9-10 of the Dabney et al. paper:

```mermaid
graph TB
    subgraph "Bellman Errors"
        TargetDist["target_distribution<br/>[batch, num_atoms]"]
        ChosenLogits["chosen_action_logits<br/>[batch, num_atoms]"]
        BellmanErr["bellman_errors<br/>target[:, None, :] - chosen[:, :, None]<br/>[batch, atoms, atoms]"]
        
        TargetDist --> BellmanErr
        ChosenLogits --> BellmanErr
    end
    
    subgraph "Huber Loss"
        AbsErr["abs(bellman_errors)"]
        HuberCondition["abs(err) ≤ κ"]
        Huber["huber_loss<br/>0.5×err² if abs(err)≤κ<br/>κ×(abs(err)-0.5κ) else"]
        
        BellmanErr --> AbsErr
        AbsErr --> HuberCondition
        HuberCondition --> Huber
    end
    
    subgraph "Quantile Weighting"
        TauHat["τ_hat<br/>(i + 0.5) / num_atoms<br/>Quantile midpoints"]
        Indicator["indicator<br/>abs(τ - I(err < 0))"]
        QuantileLoss["quantile_huber_loss<br/>indicator × huber_loss"]
        
        TauHat --> Indicator
        BellmanErr -.->|"err < 0"| Indicator
        Indicator --> QuantileLoss
        Huber --> QuantileLoss
    end
    
    subgraph "Final Loss"
        SumLoss["Sum over τ dimension<br/>Mean over target dimension<br/>Per-sample loss"]
        
        QuantileLoss --> SumLoss
    end
```

The loss formula is:

**L = Σ_i Σ_j ρ_τ(δ_ij) where ρ_τ(u) = |τ - I(u < 0)| × L_κ(u)**

- **L_κ(u)**: Huber loss with cutoff κ
- **I(u < 0)**: Indicator function
- **τ**: Quantile level (τ_hat)
- **δ_ij**: Bellman error between quantiles

**Sources:** [batch_rl/multi_head/quantile_agent.py:158-221]()

### Prioritized Replay Integration

When `replay_scheme='prioritized'`, the loss is weighted by inverse priorities and priorities are updated based on the quantile loss:

```mermaid
graph LR
    Loss["per-sample loss"]
    
    subgraph "Prioritized Replay"
        GetPriority["tf_get_priority()<br/>Retrieve current priorities"]
        Weights["loss_weights<br/>1.0 / sqrt(priorities)"]
        WeightedLoss["weighted loss"]
        UpdatePriority["tf_set_priority()<br/>sqrt(loss + ε)"]
    end
    
    Loss --> Weights
    Loss --> UpdatePriority
    GetPriority --> Weights
    Weights --> WeightedLoss
    WeightedLoss -.->|"optimize"| UpdatePriority
```

**Sources:** [batch_rl/multi_head/quantile_agent.py:192-214]()

---

## LoggedQuantileAgent Variant

The `LoggedQuantileAgent` extends `QuantileAgent` to add replay buffer logging for data collection. This variant is used in the data collection pipeline to generate the DQN Replay Dataset.

### Class Hierarchy

```mermaid
graph TB
    QuantileAgent["QuantileAgent<br/>(multi_head)"]
    LoggedQuantileAgent["LoggedQuantileAgent<br/>(baselines.agents)"]
    
    QuantileAgent -->|"extends"| LoggedQuantileAgent
    
    subgraph "Added Functionality"
        ReplayLogDir["replay_log_dir<br/>Directory for buffer dumps"]
        LogFinal["log_final_buffer()<br/>Flush buffer to disk"]
        BuildReplay["_build_replay_buffer()<br/>Returns WrappedLoggedPrioritizedReplayBuffer"]
    end
    
    LoggedQuantileAgent --> ReplayLogDir
    LoggedQuantileAgent --> LogFinal
    LoggedQuantileAgent --> BuildReplay
    
    subgraph "Replay Buffer"
        WrappedLogged["WrappedLoggedPrioritizedReplayBuffer"]
        BuildReplay -.->|"creates"| WrappedLogged
    end
```

### Key Differences

| Aspect | QuantileAgent | LoggedQuantileAgent |
|--------|--------------|---------------------|
| Replay buffer | `WrappedPrioritizedReplayBuffer` | `WrappedLoggedPrioritizedReplayBuffer` |
| Constructor | Standard parameters | Requires `replay_log_dir` |
| Buffer persistence | In-memory only | Periodic disk writes |
| Use case | Online/offline training | Data collection |

### Usage

The `LoggedQuantileAgent` is instantiated with a `replay_log_dir` parameter specifying where to save replay data:

```python
agent = LoggedQuantileAgent(
    sess=sess,
    num_actions=num_actions,
    replay_log_dir='/path/to/replay_logs',
    num_atoms=200,
    replay_scheme='prioritized'
)
```

The `log_final_buffer()` method [batch_rl/baselines/agents/quantile_agent.py:46-47]() should be called at the end of training to ensure all buffered data is written to disk.

**Sources:** [batch_rl/baselines/agents/quantile_agent.py:29-74]()

---

## Configuration

Quantile agents are configured using Gin configuration files. The configuration system allows declarative specification of all hyperparameters.

### Standard Configuration Example

The online quantile configuration [online/configs/quantile.gin:1-32]() demonstrates typical parameter settings:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_atoms` | 200 | Number of quantiles per action |
| `gamma` | 0.99 | Discount factor |
| `update_horizon` | 1 | Single-step TD updates |
| `min_replay_history` | 20000 | Steps before training begins |
| `update_period` | 4 | Agent steps between updates |
| `target_update_period` | 8000 | Steps between target network updates |
| `epsilon_train` | 0.01 | Training exploration rate |
| `epsilon_eval` | 0.001 | Evaluation exploration rate |
| `epsilon_decay_period` | 250000 | Steps to decay epsilon |
| `replay_scheme` | 'uniform' | Uniform vs prioritized replay |
| `learning_rate` | 0.00005 | Adam optimizer learning rate |
| `optimizer.epsilon` | 0.0003125 | Adam epsilon parameter |

### Replay Buffer Configuration

```python
WrappedPrioritizedReplayBuffer.replay_capacity = 1000000
WrappedPrioritizedReplayBuffer.batch_size = 32
```

### Environment Configuration

```python
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

**Sources:** [online/configs/quantile.gin:1-32]()

---

## Summary

The quantile agent implementation provides:

1. **Distributional RL**: Learns full value distributions via quantile regression
2. **Flexible Architecture**: Extends RainbowAgent with quantile-specific loss
3. **Robust Loss Function**: Quantile Huber loss with asymmetric weighting
4. **Multiple Variants**: Base, logged, and fixed-replay versions
5. **Prioritized Replay**: Optional prioritized experience replay integration
6. **Gin Configuration**: Declarative hyperparameter specification

The agent can be used in three operational modes:
- **Online training**: Standard online RL with environment interaction
- **Data collection**: LoggedQuantileAgent for building replay datasets
- **Batch RL**: FixedReplayQuantileAgent for offline training (see [Fixed Replay Agent Variants](#6.4))

**Sources:** [batch_rl/multi_head/quantile_agent.py:1-221](), [batch_rl/baselines/agents/quantile_agent.py:1-74](), [batch_rl/multi_head/atari_helpers.py:35-109]()

---

# Page: Fixed Replay Agent Variants

# Fixed Replay Agent Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/agents/dqn_agent.py](batch_rl/fixed_replay/agents/dqn_agent.py)
- [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py](batch_rl/fixed_replay/agents/multi_head_dqn_agent.py)
- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/fixed_replay/agents/quantile_agent.py](batch_rl/fixed_replay/agents/quantile_agent.py)
- [batch_rl/fixed_replay/agents/rainbow_agent.py](batch_rl/fixed_replay/agents/rainbow_agent.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)

</details>



## Purpose and Scope

This document describes the specialized agent implementations designed for **batch reinforcement learning** (offline RL) using pre-collected replay data. Fixed replay agents learn exclusively from fixed datasets without environment interaction during training, enabling reproducible batch RL research.

For information about the replay buffers these agents use, see [Fixed Replay Buffers](#5.2). For the base agent implementations they extend, see [Agent Implementations](#6). For multi-head and multi-network architectures, see [Multi-Head DQN Agent](#6.1) and [Multi-Network DQN Agent](#6.2).

## Overview

Fixed replay agent variants are adaptations of standard RL agents that operate on pre-collected datasets rather than collecting new data during training. All variants follow a consistent design pattern: they extend their corresponding base agent class and replace the replay buffer construction to load fixed data from disk.

The repository provides five fixed replay agent variants:

| Agent Class | Base Class | Network Architecture | File Path |
|------------|------------|---------------------|-----------|
| `FixedReplayDQNAgent` | `dqn_agent.DQNAgent` | `NatureDQNNetwork` | [batch_rl/fixed_replay/agents/dqn_agent.py]() |
| `FixedReplayRainbowAgent` | `rainbow_agent.RainbowAgent` | Rainbow components | [batch_rl/fixed_replay/agents/rainbow_agent.py]() |
| `FixedReplayQuantileAgent` | `quantile_agent.QuantileAgent` | `QuantileNetwork` | [batch_rl/fixed_replay/agents/quantile_agent.py]() |
| `FixedReplayMultiHeadDQNAgent` | `multi_head_dqn_agent.MultiHeadDQNAgent` | `MultiHeadQNetwork` | [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py]() |
| `FixedReplayMultiNetworkDQNAgent` | `multi_network_dqn_agent.MultiNetworkDQNAgent` | `MulitNetworkQNetwork` | [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py]() |

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py](), [batch_rl/fixed_replay/agents/rainbow_agent.py](), [batch_rl/fixed_replay/agents/quantile_agent.py](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py]()

## Agent Inheritance Hierarchy

```mermaid
graph TB
    subgraph "Dopamine Base Agents"
        DQN["dqn_agent.DQNAgent<br/>(Dopamine)"]
        RAIN["rainbow_agent.RainbowAgent<br/>(Dopamine)"]
    end
    
    subgraph "Multi-Head Extensions"
        MHDQN["multi_head_dqn_agent<br/>.MultiHeadDQNAgent"]
        MNDQN["multi_network_dqn_agent<br/>.MultiNetworkDQNAgent"]
        QUANT["quantile_agent<br/>.QuantileAgent"]
        
        DQN -->|"extends"| MHDQN
        DQN -->|"extends"| MNDQN
        RAIN -->|"extends"| QUANT
    end
    
    subgraph "Fixed Replay Variants"
        FRDQN["FixedReplayDQNAgent<br/>batch_rl/fixed_replay/agents/dqn_agent.py"]
        FRRAIN["FixedReplayRainbowAgent<br/>batch_rl/fixed_replay/agents/rainbow_agent.py"]
        FRMHDQN["FixedReplayMultiHeadDQNAgent<br/>batch_rl/fixed_replay/agents/multi_head_dqn_agent.py"]
        FRMNDQN["FixedReplayMultiNetworkDQNAgent<br/>batch_rl/fixed_replay/agents/multi_network_dqn_agent.py"]
        FRQUANT["FixedReplayQuantileAgent<br/>batch_rl/fixed_replay/agents/quantile_agent.py"]
        
        DQN -.->|"specializes"| FRDQN
        RAIN -.->|"specializes"| FRRAIN
        MHDQN -->|"extends"| FRMHDQN
        MNDQN -->|"extends"| FRMNDQN
        QUANT -->|"extends"| FRQUANT
    end
    
    subgraph "Replay Buffer Integration"
        FRB["WrappedFixedReplayBuffer"]
        
        FRDQN -->|"uses"| FRB
        FRRAIN -->|"uses"| FRB
        FRMHDQN -->|"uses"| FRB
        FRMNDQN -->|"uses"| FRB
        FRQUANT -->|"uses"| FRB
    end
```

**Inheritance Pattern:** All fixed replay agents extend their corresponding base agent classes through inheritance. The dotted arrows indicate specialization where the fixed replay variant overrides specific methods to enable batch RL operation, while solid arrows show direct inheritance relationships.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:32](), [batch_rl/fixed_replay/agents/rainbow_agent.py:31](), [batch_rl/fixed_replay/agents/quantile_agent.py:31](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:30](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-27]()

## Common Fixed Replay Pattern

All fixed replay agents follow a consistent implementation pattern that adapts base agents for batch RL:

```mermaid
graph TB
    subgraph "Initialization Phase"
        INIT["__init__()"]
        PARAMS["replay_data_dir<br/>replay_suffix<br/>init_checkpoint_dir"]
        STORE["Store as instance variables:<br/>self._replay_data_dir<br/>self._replay_suffix<br/>self._init_checkpoint_dir"]
        SUPER["super().__init__()"]
        
        INIT --> PARAMS
        PARAMS --> STORE
        STORE --> SUPER
    end
    
    subgraph "Replay Buffer Construction"
        BUILD["_build_replay_buffer(use_staging)"]
        CREATE["Create WrappedFixedReplayBuffer"]
        LOAD["Load data from:<br/>self._replay_data_dir"]
        
        SUPER -.->|"calls during init"| BUILD
        BUILD --> CREATE
        CREATE --> LOAD
    end
    
    subgraph "Training Loop Modifications"
        STEP["step(reward, observation)"]
        RECORD["_record_observation()"]
        SELECT["_select_action()"]
        
        STEP --> RECORD
        RECORD --> SELECT
        SELECT --> RETURN["return action"]
    end
    
    subgraph "Episode Boundary"
        END["end_episode(reward)"]
        ASSERT["assert self.eval_mode"]
        SUPEREND["super().end_episode(reward)"]
        
        END --> ASSERT
        ASSERT --> SUPEREND
    end
```

**Common Pattern:** The diagram shows the four key modification points: (1) initialization parameters for data loading, (2) replay buffer construction using fixed data, (3) simplified step function without reward processing, and (4) episode termination with eval mode assertion.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:35-63](), [batch_rl/fixed_replay/agents/dqn_agent.py:65-77](), [batch_rl/fixed_replay/agents/dqn_agent.py:79-81](), [batch_rl/fixed_replay/agents/dqn_agent.py:83-94]()

### Initialization Parameters

All fixed replay agents extend their base class constructor with three additional parameters:

| Parameter | Type | Required | Purpose |
|-----------|------|----------|---------|
| `replay_data_dir` | `str` | Yes | Directory path containing pre-collected replay data files |
| `replay_suffix` | `int` or `None` | No | If specified, loads only the replay buffer with this suffix; otherwise loads all available buffers |
| `init_checkpoint_dir` | `str` or `None` | No | Directory containing initial checkpoint for warm-start training |

**Example initialization pattern** from [batch_rl/fixed_replay/agents/dqn_agent.py:35-63]():

```python
def __init__(self, sess, num_actions, replay_data_dir, replay_suffix=None,
             init_checkpoint_dir=None, **kwargs):
    assert replay_data_dir is not None
    self._replay_data_dir = replay_data_dir
    self._replay_suffix = replay_suffix
    if init_checkpoint_dir is not None:
        self._init_checkpoint_dir = os.path.join(
            init_checkpoint_dir, 'checkpoints')
    else:
        self._init_checkpoint_dir = None
    super(FixedReplayDQNAgent, self).__init__(sess, num_actions, **kwargs)
```

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:35-63](), [batch_rl/fixed_replay/agents/rainbow_agent.py:34-63](), [batch_rl/fixed_replay/agents/quantile_agent.py:34-63](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:33-54](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:30-51]()

### Replay Buffer Construction Override

The critical modification is the `_build_replay_buffer()` method override, which replaces standard replay buffers with `WrappedFixedReplayBuffer`:

```mermaid
graph LR
    METHOD["_build_replay_buffer(use_staging)"]
    CREATE["WrappedFixedReplayBuffer()"]
    PARAMS["data_dir=self._replay_data_dir<br/>replay_suffix=self._replay_suffix<br/>observation_shape<br/>stack_size<br/>use_staging<br/>update_horizon<br/>gamma<br/>observation_dtype"]
    
    METHOD --> CREATE
    CREATE --> PARAMS
```

**Implementation** from [batch_rl/fixed_replay/agents/dqn_agent.py:83-94]():

```python
def _build_replay_buffer(self, use_staging):
    """Creates the replay buffer used by the agent."""
    return fixed_replay_buffer.WrappedFixedReplayBuffer(
        data_dir=self._replay_data_dir,
        replay_suffix=self._replay_suffix,
        observation_shape=self.observation_shape,
        stack_size=self.stack_size,
        use_staging=use_staging,
        update_horizon=self.update_horizon,
        gamma=self.gamma,
        observation_dtype=self.observation_dtype.as_numpy_dtype)
```

This method is identical across all fixed replay agent variants, passing agent-specific parameters to the fixed replay buffer for data loading.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:83-94](), [batch_rl/fixed_replay/agents/rainbow_agent.py:83-94](), [batch_rl/fixed_replay/agents/quantile_agent.py:83-94](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:74-85](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:71-82]()

### Simplified Step Function

Fixed replay agents override `step()` to eliminate data collection mechanics, retaining only observation recording and action selection:

```mermaid
graph TB
    STEP["step(reward, observation)"]
    RECORD["self._record_observation(observation)"]
    SELECT["self.action = self._select_action()"]
    RETURN["return self.action"]
    
    STEP --> RECORD
    RECORD --> SELECT
    SELECT --> RETURN
    
    NOTE["Note: No reward storage<br/>No environment interaction<br/>No replay buffer updates"]
    
    STEP -.-> NOTE
```

**Implementation** from [batch_rl/fixed_replay/agents/dqn_agent.py:65-77]():

```python
def step(self, reward, observation):
    """Records the most recent transition and returns the agent's next action.
    
    Args:
        reward: float, the reward received from the agent's most recent action.
        observation: numpy array, the most recent observation.
        
    Returns:
        int, the selected action.
    """
    self._record_observation(observation)
    self.action = self._select_action()
    return self.action
```

This simplified implementation contrasts with online agents that process rewards and store transitions for training. Fixed replay agents use pre-collected data exclusively, so runtime transitions are only needed for evaluation.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:65-77](), [batch_rl/fixed_replay/agents/rainbow_agent.py:65-77](), [batch_rl/fixed_replay/agents/quantile_agent.py:65-77](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:56-68](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:53-65]()

### Episode Termination with Eval Mode Enforcement

The `end_episode()` override enforces that fixed replay agents only operate in evaluation mode:

**Implementation** from [batch_rl/fixed_replay/agents/dqn_agent.py:79-81]():

```python
def end_episode(self, reward):
    assert self.eval_mode, 'Eval mode is not set to be True.'
    super(FixedReplayDQNAgent, self).end_episode(reward)
```

This assertion ensures fixed replay agents are never used for online data collection, preventing accidental corruption of the batch RL experimental setup.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:79-81](), [batch_rl/fixed_replay/agents/rainbow_agent.py:79-81](), [batch_rl/fixed_replay/agents/quantile_agent.py:79-81](), [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:70-72](), [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:67-69]()

## Individual Agent Variants

### FixedReplayDQNAgent

The base fixed replay agent implementing standard DQN for batch RL.

**Class:** `FixedReplayDQNAgent`  
**Location:** [batch_rl/fixed_replay/agents/dqn_agent.py:32]()  
**Extends:** `dqn_agent.DQNAgent` (Dopamine)  
**Network:** `NatureDQNNetwork`

**Key characteristics:**
- Standard Q-learning with single Q-network
- Supports warm-start via `init_checkpoint_dir`
- Loads pre-collected DQN replay data

**Gin configuration:**
```python
@gin.configurable
class FixedReplayDQNAgent(dqn_agent.DQNAgent):
```

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:31-94]()

### FixedReplayRainbowAgent

Rainbow/C51 distributional agent for batch RL.

**Class:** `FixedReplayRainbowAgent`  
**Location:** [batch_rl/fixed_replay/agents/rainbow_agent.py:31]()  
**Extends:** `rainbow_agent.RainbowAgent` (Dopamine)  
**Network:** Rainbow network components

**Key characteristics:**
- Categorical distributional Q-learning (C51)
- Includes Rainbow improvements (dueling, noisy nets, multi-step, prioritization)
- Supports checkpoint initialization

**Sources:** [batch_rl/fixed_replay/agents/rainbow_agent.py:30-94]()

### FixedReplayQuantileAgent

Quantile regression DQN agent for batch RL.

**Class:** `FixedReplayQuantileAgent`  
**Location:** [batch_rl/fixed_replay/agents/quantile_agent.py:31]()  
**Extends:** `quantile_agent.QuantileAgent`  
**Network:** `QuantileNetwork`

**Key characteristics:**
- Distributional RL using quantile regression (QR-DQN)
- Outputs quantile distributions instead of point estimates
- Supports warm-start initialization

**Sources:** [batch_rl/fixed_replay/agents/quantile_agent.py:30-95]()

### FixedReplayMultiHeadDQNAgent

Multi-head ensemble agent for batch RL, supporting Ensemble-DQN and REM.

**Class:** `FixedReplayMultiHeadDQNAgent`  
**Location:** [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:30]()  
**Extends:** `multi_head_dqn_agent.MultiHeadDQNAgent`  
**Network:** `MultiHeadQNetwork`

**Key characteristics:**
- Multiple Q-value heads sharing convolutional layers
- Supports IDENTITY (ensemble) and STOCHASTIC (REM) transform strategies
- Inherited parameters: `num_heads`, `transform_strategy`, `num_convex_combinations`

**Note:** Does not support `init_checkpoint_dir` parameter (inherited from base multi-head agent).

**Sources:** [batch_rl/fixed_replay/agents/multi_head_dqn_agent.py:29-86]()

### FixedReplayMultiNetworkDQNAgent

Multi-network ensemble agent for batch RL with independent Q-networks.

**Class:** `FixedReplayMultiNetworkDQNAgent`  
**Location:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-27]()  
**Extends:** `multi_network_dqn_agent.MultiNetworkDQNAgent`  
**Network:** `MulitNetworkQNetwork`

**Key characteristics:**
- Multiple completely independent Q-networks (no shared layers)
- Greater network diversity than multi-head variant
- Supports IDENTITY and STOCHASTIC transformations
- Inherited parameters: `num_networks`, `transform_strategy`, `num_convex_combinations`, `use_deep_exploration`

**Network placement:** Uses GPU placement strategy defined in base class: [batch_rl/multi_head/multi_network_dqn_agent.py:97]()
```python
kwargs = {'device_fn': lambda i: '/gpu:{}'.format(i // 4)}
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:25-83](), [batch_rl/multi_head/multi_network_dqn_agent.py:29-211]()

## Key Differences from Base Agents

```mermaid
graph TB
    subgraph "Base Agent (Online RL)"
        BASE_INIT["Initialize with<br/>environment interaction"]
        BASE_BUFFER["OutOfGraphReplayBuffer<br/>(circular buffer)"]
        BASE_STEP["step(): Process reward<br/>Store transition<br/>Trigger training"]
        BASE_DATA["Collect new data<br/>during training"]
        
        BASE_INIT --> BASE_BUFFER
        BASE_BUFFER --> BASE_STEP
        BASE_STEP --> BASE_DATA
    end
    
    subgraph "Fixed Replay Agent (Batch RL)"
        FR_INIT["Initialize with<br/>replay_data_dir"]
        FR_BUFFER["WrappedFixedReplayBuffer<br/>(loads from disk)"]
        FR_STEP["step(): Record observation<br/>Select action<br/>(no reward processing)"]
        FR_DATA["Use only pre-collected<br/>fixed dataset"]
        
        FR_INIT --> FR_BUFFER
        FR_BUFFER --> FR_STEP
        FR_STEP --> FR_DATA
    end
    
    BASE_INIT -.->|"specialized by"| FR_INIT
    BASE_BUFFER -.->|"replaced by"| FR_BUFFER
    BASE_STEP -.->|"simplified to"| FR_STEP
    BASE_DATA -.->|"constrained to"| FR_DATA
```

### Comparison Table

| Aspect | Base Agent | Fixed Replay Agent |
|--------|-----------|-------------------|
| **Data Source** | Live environment interaction | Pre-collected replay files |
| **Replay Buffer** | `OutOfGraphReplayBuffer` | `WrappedFixedReplayBuffer` |
| **Data Collection** | Continuous during training | None (fixed dataset) |
| **step() Method** | Processes rewards, stores transitions | Only records observations |
| **Training Mode** | Train and eval modes | Eval mode only (enforced) |
| **Reproducibility** | Stochastic (varies with RNG seed) | Deterministic (fixed data) |
| **Required Parameters** | Standard agent params | + `replay_data_dir`, `replay_suffix` |
| **Initialization** | Random or from checkpoint | + Optional `init_checkpoint_dir` |

**Sources:** All agent files in [batch_rl/fixed_replay/agents/]()

### Method Override Summary

Fixed replay agents override exactly three methods from their base classes:

```mermaid
graph LR
    subgraph "Overridden Methods"
        INIT["__init__()<br/>(add replay params)"]
        BUILD["_build_replay_buffer()<br/>(use WrappedFixedReplayBuffer)"]
        STEP["step()<br/>(simplified action selection)"]
        END["end_episode()<br/>(enforce eval mode)"]
    end
    
    subgraph "Inherited Methods (Unchanged)"
        TRAIN["_train_step()"]
        TARGET["_build_target_q_op()"]
        SELECT["_select_action()"]
        NETWORK["_create_network()"]
        SYNC["_sync_qt_ops()"]
    end
    
    INIT -.->|"calls"| BUILD
    
    NOTE["All training logic, network<br/>construction, and Q-learning<br/>updates remain unchanged"]
    INHERITED -.-> NOTE
```

**Unchanged functionality:** Training algorithms, network architectures, loss functions, target network synchronization, and all other RL mechanics remain identical to base agents. The only modifications enable loading and using fixed data instead of collecting new experiences.

**Sources:** All agent files in [batch_rl/fixed_replay/agents/]()

## Usage Pattern

### Basic Instantiation

```python
# Example: Creating a FixedReplayDQNAgent
import tensorflow.compat.v1 as tf
from batch_rl.fixed_replay.agents import dqn_agent

sess = tf.Session()
agent = dqn_agent.FixedReplayDQNAgent(
    sess=sess,
    num_actions=18,  # Atari action space
    replay_data_dir='/path/to/replay_logs',
    replay_suffix=None,  # Load all available buffers
    init_checkpoint_dir=None  # Start from scratch
)
```

### Configuration via Gin

Fixed replay agents are typically configured through Gin configuration files:

```python
# Example Gin configuration snippet
import batch_rl.fixed_replay.agents.dqn_agent
FixedReplayRunner.agent_class = @dqn_agent.FixedReplayDQNAgent

dqn_agent.FixedReplayDQNAgent.replay_data_dir = '/path/to/data'
dqn_agent.FixedReplayDQNAgent.gamma = 0.99
dqn_agent.FixedReplayDQNAgent.update_horizon = 1
```

### Checkpoint Initialization

For transfer learning or continuation experiments:

```python
agent = dqn_agent.FixedReplayDQNAgent(
    sess=sess,
    num_actions=18,
    replay_data_dir='/path/to/replay_logs',
    init_checkpoint_dir='/path/to/pretrained_model'  # Warm-start
)
```

The checkpoint is loaded from `{init_checkpoint_dir}/checkpoints` during initialization.

**Sources:** [batch_rl/fixed_replay/agents/dqn_agent.py:35-63](), [batch_rl/fixed_replay/agents/quantile_agent.py:34-63]()

## Integration with Fixed Replay Runner

Fixed replay agents are designed to work with `FixedReplayRunner` from the offline training pipeline:

```mermaid
graph TB
    RUNNER["FixedReplayRunner"]
    AGENT["FixedReplayAgent"]
    BUFFER["WrappedFixedReplayBuffer"]
    ENV["Atari Environment<br/>(eval only)"]
    
    RUNNER -->|"creates"| AGENT
    AGENT -->|"uses"| BUFFER
    RUNNER -->|"evaluates on"| ENV
    BUFFER -->|"loads from"| DISK["Disk Storage<br/>(replay_logs/)"]
    
    TRAIN["Training Loop:<br/>1. Sample from buffer<br/>2. Update networks<br/>3. No data collection"]
    EVAL["Evaluation Loop:<br/>1. Reset environment<br/>2. Run episodes<br/>3. Record metrics"]
    
    AGENT --> TRAIN
    RUNNER --> EVAL
```

**Runner responsibilities:**
- Creates agent instance with proper configuration
- Orchestrates training iterations using fixed data
- Periodically evaluates agent performance in environment
- Saves checkpoints and metrics

**Agent responsibilities:**
- Loads fixed replay data on initialization
- Performs training updates on pre-collected transitions
- Executes evaluation episodes when requested
- Maintains network parameters and optimizer state

**Sources:** See [Offline Training Pipeline](#3.2) for complete runner documentation

---

# Page: Network Architectures

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)

</details>



This page documents the Q-network implementations in `batch_rl/multi_head/atari_helpers.py`. All network architectures share a common convolutional feature extraction stack but differ in their value head implementations and output structures. The four primary network classes are `NatureDQNNetwork`, `QuantileNetwork`, `MultiHeadQNetwork`, and `MulitNetworkQNetwork`.

For information about how agents use these networks, see [Agent Implementations](#6). For details on the individual network variants used by specific agent types, see [Base Network Architectures](#7.1) and [Ensemble Network Architectures](#7.2).

**Sources:** [batch_rl/multi_head/atari_helpers.py:1-390]()

---

## Network Class Overview

The following table summarizes the four network implementations and their characteristics:

| Network Class | Output Dimensionality | Convolutional Sharing | Use Case | Return Type |
|--------------|---------------------|---------------------|----------|-------------|
| `NatureDQNNetwork` | `[batch, num_actions]` | N/A (single network) | Standard DQN | `DQNNetworkType` |
| `QuantileNetwork` | `[batch, num_actions, num_atoms]` | N/A (single network) | Distributional RL (QR-DQN) | `QuantileNetworkType` |
| `MultiHeadQNetwork` | `[batch, num_actions, num_heads]` | Shared across heads | Ensemble-DQN, REM | `MultiHeadNetworkType` |
| `MulitNetworkQNetwork` | `[batch, num_actions, num_networks]` | Independent per network | Multi-network REM | `MultiNetworkNetworkType` |

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-32](), [batch_rl/multi_head/atari_helpers.py:246-381]()

---

## Shared Convolutional Architecture

All networks implement the Nature DQN convolutional stack for visual feature extraction from Atari frames. This architecture is standardized across the codebase to ensure consistent feature representations.

### Architecture Specification

```mermaid
graph TB
    Input["Input State<br/>[batch, 84, 84, 4]"]
    Norm["Normalization<br/>divide by 255.0"]
    Conv1["Conv2D Layer<br/>32 filters, 8x8 kernel<br/>stride 4, ReLU"]
    Conv2["Conv2D Layer<br/>64 filters, 4x4 kernel<br/>stride 2, ReLU"]
    Conv3["Conv2D Layer<br/>64 filters, 3x3 kernel<br/>stride 1, ReLU"]
    Flat["Flatten Layer"]
    Dense1["Dense Layer<br/>512 units, ReLU"]
    Features["Shared Features<br/>[batch, 512]"]
    
    Input --> Norm
    Norm --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flat
    Flat --> Dense1
    Dense1 --> Features
```

### Implementation Details

Each network class defines identical convolutional layers with specific configuration:

- **Kernel Initializer**: `VarianceScaling(scale=1.0/sqrt(3.0), mode='fan_in', distribution='uniform')`
- **Activation Function**: ReLU (`tf.keras.activations.relu`)
- **Input Preprocessing**: Division by 255.0 to normalize pixel values to [0, 1]

The convolutional stack transforms 84×84×4 Atari frames (4 stacked grayscale frames) into a 512-dimensional feature vector. This feature vector then feeds into network-specific value heads.

**Sources:** [batch_rl/multi_head/atari_helpers.py:64-95](), [batch_rl/multi_head/atari_helpers.py:147-185](), [batch_rl/multi_head/atari_helpers.py:270-294]()

---

## NatureDQNNetwork

The `NatureDQNNetwork` class implements the standard Nature DQN architecture, outputting a single Q-value for each action.

### Network Structure

```mermaid
graph LR
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions units<br/>no activation"]
    Return["DQNNetworkType<br/>q_values: [batch, num_actions]"]
    
    Features --> Output
    Output --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:246-319]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions in the environment
  - `name`: Optional name for TensorFlow variable scoping

- **Return Type**: `DQNNetworkType` namedtuple containing:
  - `q_values`: Tensor of shape `[batch_size, num_actions]`

### Usage Pattern

```python
# Network instantiation
network = NatureDQNNetwork(num_actions=18, name='Online')

# Forward pass
state = tf.placeholder(tf.uint8, [None, 84, 84, 4])
network_output = network(state)
q_values = network_output.q_values  # Shape: [batch_size, 18]
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:246-319](), [batch_rl/multi_head/atari_helpers.py:27]()

---

## QuantileNetwork

The `QuantileNetwork` class implements distributional value estimation using quantile regression, outputting multiple quantile estimates per action.

### Network Structure

```mermaid
graph LR
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions × num_atoms units<br/>no activation"]
    Reshape["Reshape<br/>[batch, num_actions, num_atoms]"]
    Process["Processing"]
    Return["QuantileNetworkType<br/>q_values: mean over atoms<br/>logits: raw quantiles<br/>probabilities: softmax"]
    
    Features --> Output
    Output --> Reshape
    Reshape --> Process
    Process --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:35-109]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_atoms`: Number of quantiles for distributional estimation (typically 200)
  - `name`: Optional name for variable scoping

- **Return Type**: `QuantileNetworkType` namedtuple containing:
  - `q_values`: Mean Q-values, shape `[batch_size, num_actions]`
  - `logits`: Raw quantile estimates, shape `[batch_size, num_actions, num_atoms]`
  - `probabilities`: Uniform probabilities (placeholder), shape `[batch_size, num_actions, num_atoms]`

### Output Processing

The network applies the following transformations:
1. Reshape dense layer output to `[batch, num_actions, num_atoms]`
2. Compute Q-values as mean over the atom dimension: `q_values = tf.reduce_mean(logits, axis=2)`
3. Generate uniform probabilities via softmax of zeros

**Sources:** [batch_rl/multi_head/atari_helpers.py:35-109](), [batch_rl/multi_head/atari_helpers.py:31-32]()

---

## MultiHeadQNetwork

The `MultiHeadQNetwork` class implements multiple Q-value heads sharing the same convolutional feature extractor, enabling ensemble methods like Ensemble-DQN and REM.

### Network Structure

```mermaid
graph TB
    Features["Shared Features<br/>[batch, 512]"]
    Output["Dense Layer<br/>num_actions × num_heads units<br/>no activation"]
    Reshape["Reshape<br/>[batch, num_actions, num_heads]"]
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    Return["MultiHeadNetworkType<br/>q_heads: transformed heads<br/>unordered_q_heads: original heads<br/>q_values: mean over heads"]
    
    Features --> Output
    Output --> Reshape
    Reshape --> Transform
    Transform --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:112-211]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_heads`: Number of Q-value heads
  - `transform_strategy`: Optional strategy for combining heads (`'IDENTITY'` or `'STOCHASTIC'`)
  - `name`: Optional name for variable scoping
  - `**kwargs`: Additional arguments, including `transform_matrix` for stochastic transformation

- **Return Type**: `MultiHeadNetworkType` namedtuple containing:
  - `q_heads`: Transformed Q-heads, shape `[batch_size, num_actions, num_heads]`
  - `unordered_q_heads`: Original Q-heads before transformation
  - `q_values`: Mean Q-values across heads, shape `[batch_size, num_actions]`

### Transformation Strategies

The `combine_q_functions` helper function at [batch_rl/multi_head/atari_helpers.py:214-243]() applies transformations:

| Strategy | Behavior | Use Case |
|----------|----------|----------|
| `'IDENTITY'` | No transformation of Q-heads | Ensemble-DQN (simple averaging) |
| `'STOCHASTIC'` | Random convex combination via matrix multiplication | REM (Random Ensemble Mixture) |

For `'STOCHASTIC'` strategy, the transformation is:
```python
q_heads = tf.tensordot(q_functions, transform_matrix, axes=[[2], [0]])
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211](), [batch_rl/multi_head/atari_helpers.py:214-243](), [batch_rl/multi_head/atari_helpers.py:25-26]()

---

## MulitNetworkQNetwork

The `MulitNetworkQNetwork` class implements multiple independent convolutional networks, each with its own parameters, providing maximum diversity for ensemble methods.

### Network Structure

```mermaid
graph TB
    State["Input State<br/>[batch, 84, 84, 4]"]
    
    subgraph Networks["num_networks Independent Networks"]
        Net0["NatureDQNNetwork<br/>subnet_0"]
        Net1["NatureDQNNetwork<br/>subnet_1"]
        NetN["NatureDQNNetwork<br/>subnet_N"]
    end
    
    Stack["Stack Outputs<br/>[batch, num_actions, num_networks]"]
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    Return["MultiNetworkNetworkType<br/>q_networks: transformed<br/>unordered_q_networks: original<br/>q_values: mean"]
    
    State --> Net0
    State --> Net1
    State --> NetN
    
    Net0 --> Stack
    Net1 --> Stack
    NetN --> Stack
    
    Stack --> Transform
    Transform --> Return
```

### Class Definition

The class is defined at [batch_rl/multi_head/atari_helpers.py:322-381]() and includes:

- **Constructor Parameters**:
  - `num_actions`: Number of discrete actions
  - `num_networks`: Number of independent Q-networks
  - `transform_strategy`: Optional strategy (`'IDENTITY'` or `'STOCHASTIC'`)
  - `name`: Optional name for variable scoping
  - `**kwargs`: Additional arguments including `transform_matrix` and `device_fn` for GPU placement

- **Return Type**: `MultiNetworkNetworkType` namedtuple containing:
  - `q_networks`: Transformed network outputs, shape `[batch_size, num_actions, num_networks]`
  - `unordered_q_networks`: Original network outputs before transformation
  - `q_values`: Mean Q-values across networks, shape `[batch_size, num_actions]`

### Device Placement

The class supports custom device placement via the `device_fn` parameter:

```python
device_fn = lambda i: f'/gpu:{i % num_gpus}'
network = MulitNetworkQNetwork(
    num_actions=18,
    num_networks=4,
    device_fn=device_fn
)
```

Each subnet is instantiated as a complete `NatureDQNNetwork` with independent parameters, stored in `self._q_networks` list.

**Sources:** [batch_rl/multi_head/atari_helpers.py:322-381](), [batch_rl/multi_head/atari_helpers.py:28-30](), [batch_rl/multi_head/atari_helpers.py:355-361]()

---

## Network Return Types

All networks return structured namedtuples for type safety and clear API contracts. These types are defined at [batch_rl/multi_head/atari_helpers.py:25-32]().

### Return Type Mapping

```mermaid
graph TB
    DQN["NatureDQNNetwork.call()"]
    Quant["QuantileNetwork.call()"]
    Multi["MultiHeadQNetwork.call()"]
    MultiNet["MulitNetworkQNetwork.call()"]
    
    DQNT["DQNNetworkType<br/>namedtuple"]
    QuantT["QuantileNetworkType<br/>namedtuple"]
    MultiT["MultiHeadNetworkType<br/>namedtuple"]
    MultiNetT["MultiNetworkNetworkType<br/>namedtuple"]
    
    DQN -->|returns| DQNT
    Quant -->|returns| QuantT
    Multi -->|returns| MultiT
    MultiNet -->|returns| MultiNetT
    
    DQNT -->|fields| F1["q_values"]
    QuantT -->|fields| F2["q_values<br/>logits<br/>probabilities"]
    MultiT -->|fields| F3["q_heads<br/>unordered_q_heads<br/>q_values"]
    MultiNetT -->|fields| F4["q_networks<br/>unordered_q_networks<br/>q_values"]
```

### Field Descriptions

**DQNNetworkType** [batch_rl/multi_head/atari_helpers.py:27]():
- `q_values`: Q-value estimates for each action

**QuantileNetworkType** [batch_rl/multi_head/atari_helpers.py:31-32]():
- `q_values`: Mean Q-values (averaged over quantiles)
- `logits`: Raw quantile estimates before averaging
- `probabilities`: Probability distribution over quantiles (uniform)

**MultiHeadNetworkType** [batch_rl/multi_head/atari_helpers.py:25-26]():
- `q_heads`: Q-value heads after transformation strategy
- `unordered_q_heads`: Original Q-value heads before transformation
- `q_values`: Final Q-values (mean across heads)

**MultiNetworkNetworkType** [batch_rl/multi_head/atari_helpers.py:28-30]():
- `q_networks`: Network outputs after transformation strategy
- `unordered_q_networks`: Original network outputs before transformation
- `q_values`: Final Q-values (mean across networks)

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-32]()

---

## Transformation Strategy Implementation

The `combine_q_functions` utility function at [batch_rl/multi_head/atari_helpers.py:214-243]() implements ensemble combination strategies for multi-head and multi-network architectures.

### Strategy Behavior

```mermaid
graph TB
    Input["Q-functions<br/>[batch, num_actions, K]<br/>K = num_heads or num_networks"]
    Mean["Compute Mean<br/>q_values = mean(Q-functions)"]
    Check{transform_strategy?}
    Identity["IDENTITY:<br/>No transformation"]
    Stochastic["STOCHASTIC:<br/>Apply transform_matrix<br/>tensordot operation"]
    Error["ValueError:<br/>Invalid strategy"]
    Output["Return:<br/>q_functions (transformed)<br/>q_values (mean)"]
    
    Input --> Mean
    Input --> Check
    Check -->|"'IDENTITY'"| Identity
    Check -->|"'STOCHASTIC'"| Stochastic
    Check -->|other| Error
    Identity --> Output
    Stochastic --> Output
    Mean --> Output
```

### STOCHASTIC Transformation Details

For REM (Random Ensemble Mixture), the transformation applies a random left-stochastic matrix:

1. **Matrix Generation**: `random_stochastic_matrix(dim)` at [batch_rl/multi_head/atari_helpers.py:384-389]() creates a matrix where each column sums to 1:
   ```
   mat = tf.random.uniform(shape=(dim, dim))
   mat = mat / tf.norm(mat, ord=1, axis=0, keepdims=True)
   ```

2. **Application**: The matrix is applied via tensor dot product:
   ```
   q_functions = tf.tensordot(q_functions, transform_matrix, axes=[[2], [0]])
   ```

3. **Result**: Each output head becomes a random convex combination of all input heads.

### Usage Example

```python
# Multi-head with REM
transform_matrix = random_stochastic_matrix(num_heads)
network = MultiHeadQNetwork(
    num_actions=18,
    num_heads=4,
    transform_strategy='STOCHASTIC',
    transform_matrix=transform_matrix
)

# Multi-head with Ensemble-DQN
network = MultiHeadQNetwork(
    num_actions=18,
    num_heads=4,
    transform_strategy='IDENTITY'
)
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:214-243](), [batch_rl/multi_head/atari_helpers.py:384-389]()

---

## Network Initialization

All networks use consistent parameter initialization to ensure stable training.

### Kernel Initialization

The variance scaling initializer is defined identically across all network classes:

```python
self._kernel_initializer = tf.keras.initializers.VarianceScaling(
    scale=1.0 / np.sqrt(3.0),
    mode='fan_in',
    distribution='uniform'
)
```

This configuration:
- Uses uniform distribution
- Scales variance based on input dimensions (`fan_in` mode)
- Applies a factor of `1/sqrt(3)` to the variance

### Layer Configuration

All convolutional and dense layers use:
- **Activation**: ReLU for hidden layers, none for output layers
- **Padding**: `'same'` for convolutional layers
- **Kernel Initializer**: Shared `_kernel_initializer` instance

**Sources:** [batch_rl/multi_head/atari_helpers.py:65-66](), [batch_rl/multi_head/atari_helpers.py:152-153]()

---

## Code Entity Reference

### Primary Classes

| Class Name | Location | Purpose |
|-----------|----------|---------|
| `NatureDQNNetwork` | [batch_rl/multi_head/atari_helpers.py:246-319]() | Standard Nature DQN Q-network |
| `QuantileNetwork` | [batch_rl/multi_head/atari_helpers.py:35-109]() | Distributional Q-network with quantile regression |
| `MultiHeadQNetwork` | [batch_rl/multi_head/atari_helpers.py:112-211]() | Multi-head Q-network with shared convolutions |
| `MulitNetworkQNetwork` | [batch_rl/multi_head/atari_helpers.py:322-381]() | Multiple independent Q-networks |

### Helper Functions

| Function Name | Location | Purpose |
|--------------|----------|---------|
| `combine_q_functions` | [batch_rl/multi_head/atari_helpers.py:214-243]() | Apply transformation strategies to ensemble outputs |
| `random_stochastic_matrix` | [batch_rl/multi_head/atari_helpers.py:384-389]() | Generate random left-stochastic matrix for REM |

### Named Tuples

| Type Name | Location | Purpose |
|-----------|----------|---------|
| `DQNNetworkType` | [batch_rl/multi_head/atari_helpers.py:27]() | Return type for `NatureDQNNetwork` |
| `QuantileNetworkType` | [batch_rl/multi_head/atari_helpers.py:31-32]() | Return type for `QuantileNetwork` |
| `MultiHeadNetworkType` | [batch_rl/multi_head/atari_helpers.py:25-26]() | Return type for `MultiHeadQNetwork` |
| `MultiNetworkNetworkType` | [batch_rl/multi_head/atari_helpers.py:28-30]() | Return type for `MulitNetworkQNetwork` |

**Sources:** [batch_rl/multi_head/atari_helpers.py:1-390]()

---

# Page: Base Network Architectures

# Base Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)

</details>



## Purpose and Scope

This page documents the base Q-network implementations used for standard DQN and distributional RL agents. These networks implement the Nature DQN convolutional architecture with variations in their output layers to support different value function representations.

For multi-head and multi-network ensemble architectures (Ensemble-DQN, REM), see [Ensemble Network Architectures](#7.2).

**Sources:** [batch_rl/multi_head/atari_helpers.py]()

## Overview

The base network architectures share a common design philosophy centered on the Nature DQN convolutional backbone. All networks process 84×84×4 Atari frames through identical convolutional and dense layers, differing only in their final output layers.

```mermaid
graph TB
    Input["State Input<br/>84×84×4 frames"]
    
    subgraph "Shared Feature Extractor"
        Norm["Normalize ÷ 255"]
        Conv1["Conv2D: 32×8×8, stride=4"]
        Conv2["Conv2D: 64×4×4, stride=2"]
        Conv3["Conv2D: 64×3×3, stride=1"]
        Flat["Flatten"]
        Dense1["Dense: 512 units"]
    end
    
    subgraph "Value Head Variants"
        NatureDense["NatureDQNNetwork<br/>Dense: num_actions"]
        QuantileDense["QuantileNetwork<br/>Dense: num_actions × num_atoms"]
    end
    
    subgraph "Outputs"
        NatureOut["DQNNetworkType<br/>q_values"]
        QuantileOut["QuantileNetworkType<br/>q_values, logits, probabilities"]
    end
    
    Input --> Norm
    Norm --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flat
    Flat --> Dense1
    
    Dense1 -.->|"NatureDQNNetwork"| NatureDense
    Dense1 -.->|"QuantileNetwork"| QuantileDense
    
    NatureDense --> NatureOut
    QuantileDense --> QuantileOut
```

The two base network classes are:
- **`NatureDQNNetwork`**: Outputs scalar Q-values per action
- **`QuantileNetwork`**: Outputs quantile distribution estimates per action

**Sources:** [batch_rl/multi_head/atari_helpers.py:246-320](), [batch_rl/multi_head/atari_helpers.py:35-110]()

## Common Architectural Patterns

### Shared Convolutional Feature Extractor

All base networks implement the same convolutional backbone derived from the Nature DQN paper:

| Layer | Type | Filters/Units | Kernel Size | Stride | Padding | Activation |
|-------|------|---------------|-------------|--------|---------|------------|
| conv1 | Conv2D | 32 | 8×8 | 4 | same | ReLU |
| conv2 | Conv2D | 64 | 4×4 | 2 | same | ReLU |
| conv3 | Conv2D | 64 | 3×3 | 1 | same | ReLU |
| flatten | Flatten | - | - | - | - | - |
| dense1 | Dense | 512 | - | - | - | ReLU |

This architecture processes 84×84×4 Atari frames through three convolutional layers, followed by flattening and a 512-unit fully-connected layer. The output of `dense1` serves as a shared representation for different value head types.

**Sources:** [batch_rl/multi_head/atari_helpers.py:68-90](), [batch_rl/multi_head/atari_helpers.py:273-293]()

### Input Preprocessing

All networks apply identical preprocessing in their `call` method:

```python
net = tf.cast(state, tf.float32)  # Cast to float32
net = tf.div(net, 255.)           # Normalize to [0, 1]
```

This normalization converts pixel values from the [0, 255] range to [0, 1] before passing through the convolutional layers.

**Sources:** [batch_rl/multi_head/atari_helpers.py:98-99](), [batch_rl/multi_head/atari_helpers.py:312-313]()

### Kernel Initialization

Both base networks use variance scaling initialization for all layers:

```python
tf.keras.initializers.VarianceScaling(
    scale=1.0 / np.sqrt(3.0), 
    mode='fan_in', 
    distribution='uniform'
)
```

This initialization strategy helps with training stability by scaling weights based on the number of input units.

**Sources:** [batch_rl/multi_head/atari_helpers.py:65-66](), [batch_rl/multi_head/atari_helpers.py:152-153]()

## NatureDQNNetwork

### Architecture

The `NatureDQNNetwork` class implements the standard Nature DQN architecture. It extends the shared convolutional backbone with a single linear output layer producing Q-values for each action.

```mermaid
graph LR
    State["state<br/>input tensor"]
    Cast["tf.cast to float32"]
    Div["tf.div by 255"]
    C1["self.conv1<br/>32 filters"]
    C2["self.conv2<br/>64 filters"]
    C3["self.conv3<br/>64 filters"]
    F["self.flatten"]
    D1["self.dense1<br/>512 units"]
    D2["self.dense2<br/>num_actions units"]
    Out["DQNNetworkType<br/>q_values"]
    
    State --> Cast --> Div --> C1 --> C2 --> C3 --> F --> D1 --> D2 --> Out
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:246-320]()

### Layer Specifications

The final output layer is defined as:

```python
self.dense2 = tf.keras.layers.Dense(num_actions, name='fully_connected')
```

This produces a single Q-value for each of the `num_actions` possible actions (typically 18 for Atari games).

**Sources:** [batch_rl/multi_head/atari_helpers.py:294]()

### Output Format

The `call` method returns a `DQNNetworkType` named tuple:

```python
DQNNetworkType = collections.namedtuple('dqn_network', ['q_values'])
```

| Field | Shape | Description |
|-------|-------|-------------|
| `q_values` | `[batch_size, num_actions]` | Scalar Q-value estimates for each action |

**Sources:** [batch_rl/multi_head/atari_helpers.py:27](), [batch_rl/multi_head/atari_helpers.py:319]()

### Usage Context

`NatureDQNNetwork` is used by:
- DQN agents (online and fixed replay variants)
- Base components of `MulitNetworkQNetwork` (as independent subnets)
- Any agent requiring single Q-value estimates per action

Instantiation example:
```python
network = NatureDQNNetwork(num_actions=18, name='online_network')
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:259-266](), [batch_rl/multi_head/atari_helpers.py:360]()

## QuantileNetwork

### Architecture

The `QuantileNetwork` class implements quantile regression for distributional reinforcement learning (QR-DQN). It uses the same convolutional backbone but outputs multiple quantile estimates per action.

```mermaid
graph LR
    State["state<br/>input tensor"]
    Cast["tf.cast to float32"]
    Div["tf.div by 255"]
    C1["self.conv1<br/>32 filters"]
    C2["self.conv2<br/>64 filters"]
    C3["self.conv3<br/>64 filters"]
    F["self.flatten"]
    D1["self.dense1<br/>512 units"]
    D2["self.dense2<br/>num_actions × num_atoms"]
    Reshape["tf.reshape<br/>[-1, actions, atoms]"]
    Out["QuantileNetworkType<br/>q_values, logits, probabilities"]
    
    State --> Cast --> Div --> C1 --> C2 --> C3 --> F --> D1 --> D2 --> Reshape --> Out
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:35-110]()

### Distributional Output

The key difference from `NatureDQNNetwork` is the final layer size and output processing:

```python
self.dense2 = tf.keras.layers.Dense(
    units=num_actions * num_atoms,
    kernel_initializer=self._kernel_initializer,
    activation=None
)
```

The output is reshaped to `[batch_size, num_actions, num_atoms]` where:
- `num_actions`: Number of discrete actions
- `num_atoms`: Number of quantile samples (typically 200)

**Sources:** [batch_rl/multi_head/atari_helpers.py:91-94](), [batch_rl/multi_head/atari_helpers.py:106]()

### Output Computation

The `call` method computes three outputs from the reshaped logits:

| Output | Computation | Shape | Description |
|--------|-------------|-------|-------------|
| `logits` | Reshaped dense2 output | `[batch, actions, atoms]` | Raw quantile values |
| `probabilities` | `softmax(zeros_like(logits))` | `[batch, actions, atoms]` | Uniform probabilities (1/atoms) |
| `q_values` | `reduce_mean(logits, axis=2)` | `[batch, actions]` | Expected Q-values |

The scalar Q-values are computed by averaging the quantile estimates:
```python
q_values = tf.reduce_mean(logits, axis=2)
```

This provides Q-values for action selection while preserving distributional information for training.

**Sources:** [batch_rl/multi_head/atari_helpers.py:106-109]()

### Output Format

The `call` method returns a `QuantileNetworkType` named tuple:

```python
QuantileNetworkType = collections.namedtuple(
    'qr_dqn_network', ['q_values', 'logits', 'probabilities']
)
```

| Field | Shape | Description |
|-------|-------|-------------|
| `q_values` | `[batch, actions]` | Mean Q-values (averaged over quantiles) |
| `logits` | `[batch, actions, atoms]` | Raw quantile values for each action |
| `probabilities` | `[batch, actions, atoms]` | Uniform probabilities (currently always 1/atoms) |

**Sources:** [batch_rl/multi_head/atari_helpers.py:31-32](), [batch_rl/multi_head/atari_helpers.py:109]()

### Usage Context

`QuantileNetwork` is used by:
- Quantile agents (online, logged, and fixed replay variants)
- Distributional RL agents implementing quantile regression
- Agents requiring risk-sensitive policies based on value distributions

Instantiation example:
```python
network = QuantileNetwork(
    num_actions=18, 
    num_atoms=200, 
    name='quantile_network'
)
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:50-60]()

## Network Output Types

### Named Tuple Definitions

Both base networks return specialized named tuples defined at module level:

```mermaid
graph TB
    subgraph "Named Tuple Definitions"
        DQN["DQNNetworkType<br/>collections.namedtuple"]
        Quantile["QuantileNetworkType<br/>collections.namedtuple"]
    end
    
    subgraph "Field Structure"
        DQNFields["• q_values"]
        QuantileFields["• q_values<br/>• logits<br/>• probabilities"]
    end
    
    subgraph "Network Classes"
        NatureDQN["NatureDQNNetwork"]
        QNet["QuantileNetwork"]
        MultiNet["MulitNetworkQNetwork"]
    end
    
    DQN --> DQNFields
    Quantile --> QuantileFields
    
    NatureDQN -.->|"returns"| DQN
    QNet -.->|"returns"| Quantile
    MultiNet -.->|"returns via subnets"| DQN
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-32]()

### Field Access Patterns

Agents access network outputs using named tuple fields:

```python
# NatureDQNNetwork usage
net_output = network(state)
q_values = net_output.q_values  # Shape: [batch, actions]

# QuantileNetwork usage
net_output = network(state)
q_values = net_output.q_values      # Shape: [batch, actions]
logits = net_output.logits          # Shape: [batch, actions, atoms]
probs = net_output.probabilities    # Shape: [batch, actions, atoms]
```

The structured outputs allow agents to access both scalar Q-values (for action selection) and distributional information (for training with quantile regression loss).

**Sources:** [batch_rl/multi_head/atari_helpers.py:319](), [batch_rl/multi_head/atari_helpers.py:109]()

## Instantiation Parameters

### NatureDQNNetwork Constructor

```python
def __init__(self, num_actions: int, name: typing.Optional[str] = None)
```

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `num_actions` | `int` | Yes | - | Number of discrete actions in the environment |
| `name` | `str` | No | `None` | Scope name for network parameters |

**Sources:** [batch_rl/multi_head/atari_helpers.py:259]()

### QuantileNetwork Constructor

```python
def __init__(self, 
             num_actions: int, 
             num_atoms: int, 
             name: str = 'quantile_network')
```

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `num_actions` | `int` | Yes | - | Number of discrete actions in the environment |
| `num_atoms` | `int` | Yes | - | Number of quantile samples for the value distribution |
| `name` | `str` | No | `'quantile_network'` | Scope name for network parameters |

**Sources:** [batch_rl/multi_head/atari_helpers.py:50-53]()

## Implementation Details

### TensorFlow Keras Model Integration

Both networks inherit from `tf.keras.Model`:

```python
class NatureDQNNetwork(tf.keras.Model):
    ...

class QuantileNetwork(tf.keras.Model):
    ...
```

This provides:
- Automatic variable tracking and initialization
- Built-in training utilities (`fit`, `predict`, etc.)
- Model saving/loading via `save_weights` and `load_weights`
- Integration with TensorFlow's graph and eager execution modes

The `call` method is automatically wrapped by `__call__` in `tf.keras.Model`, handling name scope management and automatic differentiation.

**Sources:** [batch_rl/multi_head/atari_helpers.py:35](), [batch_rl/multi_head/atari_helpers.py:246]()

### Compatibility with Dopamine Framework

These networks follow Dopamine's conventions:
- All layers are created in `__init__` constructor
- Computation occurs in `call` method
- Outputs use named tuples for structured returns
- Layer naming (`name='Conv'`, `name='fully_connected'`) matches tf.slim conventions for checkpoint compatibility

The layer naming convention is explicitly mentioned in the code:

```python
# Setting names of the layers manually to make variable names more similar
# with tf.slim variable names/checkpoints.
```

This ensures compatibility with Dopamine checkpoints and standard DQN implementations.

**Sources:** [batch_rl/multi_head/atari_helpers.py:271-272]()

## Summary Comparison

| Feature | NatureDQNNetwork | QuantileNetwork |
|---------|------------------|-----------------|
| **Base Class** | `tf.keras.Model` | `tf.keras.Model` |
| **Conv Layers** | 3 layers (32, 64, 64 filters) | 3 layers (32, 64, 64 filters) |
| **Dense Layers** | 2 layers (512, num_actions) | 2 layers (512, num_actions × num_atoms) |
| **Output Units** | `num_actions` | `num_actions × num_atoms` |
| **Output Shape** | `[batch, actions]` | `[batch, actions, atoms]` |
| **Return Type** | `DQNNetworkType` | `QuantileNetworkType` |
| **Use Case** | Standard value-based RL | Distributional RL with quantile regression |
| **Agents** | DQN, Rainbow (non-distributional) | Quantile agents, QR-DQN |

Both networks share identical feature extraction and differ only in their output layers, enabling consistent representation learning across different value function approximation schemes.

**Sources:** [batch_rl/multi_head/atari_helpers.py:246-320](), [batch_rl/multi_head/atari_helpers.py:35-110]()

---

# Page: Ensemble Network Architectures

# Ensemble Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/multi_head/atari_helpers.py](batch_rl/multi_head/atari_helpers.py)
- [batch_rl/multi_head/multi_head_dqn_agent.py](batch_rl/multi_head/multi_head_dqn_agent.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)

</details>



## Purpose and Scope

This document details the ensemble Q-network architectures used for multi-head and multi-network Q-learning algorithms. These networks extend the standard DQN architecture to produce multiple Q-value estimates, enabling ensemble methods like Ensemble-DQN and Random Ensemble Mixture (REM).

For standard single-head networks (Nature DQN and Quantile networks), see [Base Network Architectures](#7.1). For the agents that use these ensemble architectures, see [Multi-Head DQN Agent](#6.1) and [Multi-Network DQN Agent](#6.2).

---

## Overview of Ensemble Architectures

The repository implements two distinct ensemble network architectures, each with different trade-offs between computational efficiency and ensemble diversity:

| Architecture | Feature Sharing | Output Structure | Diversity | Primary Use Case |
|--------------|----------------|------------------|-----------|------------------|
| `MultiHeadQNetwork` | Shared convolutional layers | Multiple heads on single network | Moderate | Ensemble-DQN, REM (efficient) |
| `MulitNetworkQNetwork` | No sharing | Multiple independent networks | Maximum | REM (maximum diversity) |

Both architectures support **transformation strategies** that control how the multiple Q-value estimates are combined:
- **IDENTITY**: No transformation, outputs are used directly (Ensemble-DQN)
- **STOCHASTIC**: Random convex combination of outputs (REM)

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211](), [batch_rl/multi_head/atari_helpers.py:322-381]()

---

## Network Output Types

All ensemble networks return specialized `namedtuple` types that package multiple Q-value representations:

```python
# Multi-head network output
MultiHeadNetworkType(
    q_heads,           # Transformed Q-values [batch, actions, num_heads]
    unordered_q_heads, # Original Q-values before transformation
    q_values           # Mean Q-values across heads [batch, actions]
)

# Multi-network output
MultiNetworkNetworkType(
    q_networks,           # Transformed Q-values [batch, actions, num_networks]
    unordered_q_networks, # Original Q-values before transformation
    q_values              # Mean Q-values across networks [batch, actions]
)
```

The `q_values` field provides the averaged Q-values used for action selection during evaluation, while `q_heads`/`q_networks` contain the transformed values used for training.

**Sources:** [batch_rl/multi_head/atari_helpers.py:25-30]()

---

## MultiHeadQNetwork Architecture

### Design Philosophy

`MultiHeadQNetwork` extends the Nature DQN architecture by adding multiple output heads while sharing all convolutional feature extraction layers. This design provides ensemble diversity through multiple value estimates while maintaining computational efficiency.

### Architecture Diagram

```mermaid
graph TB
    Input["Input State<br/>[batch, 84, 84, 4]"]
    
    subgraph Shared["Shared Convolutional Layers"]
        Conv1["conv1<br/>Conv2D: 32 filters, 8x8, stride 4"]
        Conv2["conv2<br/>Conv2D: 64 filters, 4x4, stride 2"]
        Conv3["conv3<br/>Conv2D: 64 filters, 3x3, stride 1"]
        Flatten["flatten"]
        Dense1["dense1<br/>Dense: 512 units"]
    end
    
    Dense2["dense2<br/>Dense: num_actions * num_heads units"]
    Reshape["Reshape to<br/>[batch, num_actions, num_heads]"]
    
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    
    Output["MultiHeadNetworkType<br/>q_heads, unordered_q_heads, q_values"]
    
    Input --> Conv1
    Conv1 --> Conv2
    Conv2 --> Conv3
    Conv3 --> Flatten
    Flatten --> Dense1
    Dense1 --> Dense2
    Dense2 --> Reshape
    Reshape --> Transform
    Transform --> Output
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-211]()

### Implementation Details

The network is implemented as a `tf.keras.Model` subclass:

```python
class MultiHeadQNetwork(tf.keras.Model):
  def __init__(self,
               num_actions: int,
               num_heads: int,
               transform_strategy: typing.Optional[str] = None,
               name: typing.Optional[str] = None,
               **kwargs):
```

**Key Parameters:**
- `num_actions`: Number of discrete actions
- `num_heads`: Number of Q-value heads (ensemble size)
- `transform_strategy`: `'IDENTITY'` or `'STOCHASTIC'`
- `transform_matrix`: Passed via `kwargs` when using `STOCHASTIC` strategy

**Layer Construction:**
- Convolutional layers use the same architecture as Nature DQN
- Kernel initializer: `VarianceScaling(scale=1.0/√3, mode='fan_in', distribution='uniform')`
- Final dense layer outputs `num_actions * num_heads` units
- Output is reshaped to `[batch, num_actions, num_heads]`

**Sources:** [batch_rl/multi_head/atari_helpers.py:126-151]()

### Forward Pass

The `call()` method processes states through the network:

1. **Normalization**: Input states are cast to `float32` and divided by 255
2. **Feature extraction**: Three convolutional layers with ReLU activations
3. **Flattening**: Spatial dimensions collapsed
4. **Dense processing**: Two fully-connected layers
5. **Reshaping**: Output reshaped to `[batch, num_actions, num_heads]`
6. **Transformation**: Q-functions combined via `combine_q_functions()`

**Sources:** [batch_rl/multi_head/atari_helpers.py:187-211]()

---

## MulitNetworkQNetwork Architecture

### Design Philosophy

`MulitNetworkQNetwork` creates multiple completely independent Nature DQN networks, each with its own convolutional layers and parameters. This architecture maximizes ensemble diversity at the cost of increased memory and computation.

### Architecture Diagram

```mermaid
graph TB
    Input["Input State<br/>[batch, 84, 84, 4]"]
    
    subgraph Network0["NatureDQNNetwork subnet_0"]
        Conv1_0["Conv2D layers"]
        Dense_0["Dense layers"]
        Out_0["Q-values"]
    end
    
    subgraph Network1["NatureDQNNetwork subnet_1"]
        Conv1_1["Conv2D layers"]
        Dense_1["Dense layers"]
        Out_1["Q-values"]
    end
    
    subgraph NetworkN["NatureDQNNetwork subnet_N"]
        Conv1_N["Conv2D layers"]
        Dense_N["Dense layers"]
        Out_N["Q-values"]
    end
    
    Stack["Stack along last dimension<br/>[batch, actions, num_networks]"]
    Transform["combine_q_functions()<br/>Apply transformation strategy"]
    Output["MultiNetworkNetworkType<br/>q_networks, unordered_q_networks, q_values"]
    
    Input --> Network0
    Input --> Network1
    Input --> NetworkN
    
    Out_0 --> Stack
    Out_1 --> Stack
    Out_N --> Stack
    
    Stack --> Transform
    Transform --> Output
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:322-381]()

### Implementation Details

Each sub-network is an independent `NatureDQNNetwork` instance:

```python
class MulitNetworkQNetwork(tf.keras.Model):
  def __init__(self,
               num_actions: int,
               num_networks: int,
               transform_strategy: typing.Optional[str] = None,
               name: typing.Optional[str] = None,
               **kwargs):
    # ...
    self._q_networks = []
    for i in range(self.num_networks):
      with tf.device(self._device_fn(i)):
        q_net = NatureDQNNetwork(num_actions, name='subnet_{}'.format(i))
      self._q_networks.append(q_net)
```

**Key Design Choices:**
- Each network is created with a unique name (`subnet_0`, `subnet_1`, etc.)
- Networks can be placed on different devices via `device_fn`
- Default device function: `lambda i: '/gpu:{}'.format(i // 4)` (4 networks per GPU)
- Complete parameter independence between networks

**Sources:** [batch_rl/multi_head/atari_helpers.py:330-361]()

### Forward Pass

The `call()` method processes states through all networks in parallel:

1. Each `NatureDQNNetwork` processes the input state independently
2. Q-values from all networks are collected into a list
3. List is stacked along the last dimension: `[batch, num_actions, num_networks]`
4. Stacked Q-values passed to `combine_q_functions()` for transformation

**Sources:** [batch_rl/multi_head/atari_helpers.py:363-381]()

---

## Transformation Strategies

The `combine_q_functions()` utility implements transformation strategies that modify how ensemble Q-values are used during training.

### Function Signature

```python
def combine_q_functions(q_functions, transform_strategy, **kwargs):
  """
  Args:
    q_functions: Q-functions with shape [batch, actions, ensemble_size]
    transform_strategy: 'IDENTITY' or 'STOCHASTIC'
    **kwargs: Contains 'transform_matrix' for STOCHASTIC strategy
  
  Returns:
    q_functions: Transformed Q-functions
    q_values: Mean Q-values for action selection
  """
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:214-243]()

### IDENTITY Strategy

```mermaid
graph LR
    QFuncs["Q-functions<br/>[batch, actions, K]"]
    Mean["Mean across ensemble<br/>q_values = mean(axis=-1)"]
    Identity["No transformation<br/>q_functions unchanged"]
    
    QFuncs --> Mean
    QFuncs --> Identity
    
    Mean --> Output["q_values<br/>[batch, actions]"]
    Identity --> Output2["q_functions<br/>[batch, actions, K]"]
```

The IDENTITY strategy implements standard Ensemble-DQN:
- Q-values are averaged across heads for action selection
- Each head is trained independently against its own target
- No mixing of Q-functions during training

**Implementation:**
```python
if transform_strategy == 'IDENTITY':
  tf.logging.info('Identity transformation Q-function heads')
  # q_functions unchanged
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:238-239]()

### STOCHASTIC Strategy

```mermaid
graph LR
    QFuncs["Q-functions<br/>[batch, actions, K]"]
    Mean["Mean for action selection"]
    Matrix["Transform Matrix<br/>[K, M]<br/>Random left-stochastic"]
    Transform["Matrix multiplication<br/>tensordot on last axis"]
    
    QFuncs --> Mean
    QFuncs --> Transform
    Matrix --> Transform
    
    Mean --> Output["q_values<br/>[batch, actions]"]
    Transform --> Output2["q_functions<br/>[batch, actions, M]"]
```

The STOCHASTIC strategy implements Random Ensemble Mixture (REM):
- A random left-stochastic matrix transforms the Q-functions
- Each column is a random convex combination of the original heads
- Creates `num_convex_combinations` new Q-functions for training
- Action selection still uses the mean of original (untransformed) Q-values

**Implementation:**
```python
if transform_strategy == 'STOCHASTIC':
  left_stochastic_matrix = kwargs.get('transform_matrix')
  if left_stochastic_matrix is None:
    raise ValueError('None value provided for stochastic matrix')
  q_functions = tf.tensordot(
      q_functions, left_stochastic_matrix, axes=[[2], [0]])
```

**Matrix Properties:**
- Each column sums to 1.0 (left-stochastic property)
- Generated via `random_stochastic_matrix()` function
- Dimensions: `[num_heads, num_convex_combinations]`

**Sources:** [batch_rl/multi_head/atari_helpers.py:232-237](), [batch_rl/multi_head/atari_helpers.py:384-389]()

---

## Random Stochastic Matrix Generation

The `random_stochastic_matrix()` function generates transformation matrices for the STOCHASTIC strategy:

```python
def random_stochastic_matrix(dim, num_cols=None, dtype=tf.float32):
  """Generates a random left stochastic matrix."""
  mat_shape = (dim, dim) if num_cols is None else (dim, num_cols)
  mat = tf.random.uniform(shape=mat_shape, dtype=dtype)
  mat /= tf.norm(mat, ord=1, axis=0, keepdims=True)
  return mat
```

**Process:**
1. Generate uniform random matrix of shape `[dim, num_cols]`
2. Normalize each column using L1 norm (sum of absolute values)
3. Result: each column sums to 1.0, representing a convex combination

**Usage in Agents:**
- Generated once during network creation
- Stored as part of network state
- Applied during every forward pass in training

**Sources:** [batch_rl/multi_head/atari_helpers.py:384-389]()

---

## Integration with Agents

### Multi-Head Agent Integration

```mermaid
graph TB
    Agent["MultiHeadDQNAgent"]
    CreateNet["_create_network()"]
    GenMatrix["random_stochastic_matrix()"]
    Network["MultiHeadQNetwork instance"]
    Forward["Network forward pass"]
    Combine["combine_q_functions()"]
    
    Agent --> CreateNet
    CreateNet --> GenMatrix
    GenMatrix --> Network
    Network --> Forward
    Forward --> Combine
    
    Combine --> QHeads["q_heads:<br/>Used in training"]
    Combine --> QValues["q_values:<br/>Used for action selection"]
```

The `MultiHeadDQNAgent` creates the network with transformation strategy:

```python
def _create_network(self, name):
  kwargs = {}
  if self._q_heads_transform is None:
    if self.transform_strategy == 'STOCHASTIC':
      self._q_heads_transform = atari_helpers.random_stochastic_matrix(
          self.num_heads, num_cols=self._num_convex_combinations)
  if self._q_heads_transform is not None:
    kwargs.update({'transform_matrix': self._q_heads_transform})
  
  network = self.network(
      num_actions=self.num_actions,
      num_heads=self.num_heads,
      transform_strategy=self.transform_strategy,
      name=name,
      **kwargs)
  return network
```

**Training Process:**
- Target Q-values computed using `q_heads` from target network
- Loss computed separately for each head
- Mean loss across heads optimized

**Sources:** [batch_rl/multi_head/multi_head_dqn_agent.py:78-101](), [batch_rl/multi_head/multi_head_dqn_agent.py:103-136]()

### Multi-Network Agent Integration

```mermaid
graph TB
    Agent["MultiNetworkDQNAgent"]
    CreateNet["_create_network()"]
    GenMatrix["random_stochastic_matrix()"]
    Network["MulitNetworkQNetwork instance"]
    
    subgraph "Multiple Optimizers"
        Opt0["Optimizer for subnet_0"]
        Opt1["Optimizer for subnet_1"]
        OptN["Optimizer for subnet_N"]
    end
    
    Agent --> CreateNet
    CreateNet --> GenMatrix
    GenMatrix --> Network
    
    Network --> Train["_build_train_op()"]
    Train --> Opt0
    Train --> Opt1
    Train --> OptN
```

The `MultiNetworkDQNAgent` creates independent networks and optimizers:

**Network Creation:**
- Transform matrix generated if using STOCHASTIC strategy
- Device placement function distributes networks across GPUs
- Each subnet created as independent `NatureDQNNetwork`

**Training Strategy:**
- Separate optimizer for each sub-network
- Each optimizer minimizes the mean loss across all networks
- Variable list restricted to specific subnet: `'Online/subnet_{i}'`
- All training ops grouped into single merged operation

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:86-110](), [batch_rl/multi_head/multi_network_dqn_agent.py:186-211]()

---

## Comparison Table

| Aspect | MultiHeadQNetwork | MulitNetworkQNetwork |
|--------|-------------------|----------------------|
| **Parameter Sharing** | Shared convolutional layers | No sharing, fully independent |
| **Memory Usage** | ~1× base network + K heads | K× base network |
| **Computational Cost** | Single forward pass | K forward passes |
| **Ensemble Diversity** | Moderate (shared features) | Maximum (independent features) |
| **Training Complexity** | Single optimizer | K separate optimizers |
| **Device Placement** | Single device | Distributed across GPUs |
| **Variable Scope** | Single scope with multi-head output | Multiple scopes (`subnet_0`, etc.) |
| **Best For** | Efficient REM, Ensemble-DQN | Maximum diversity REM |

**Sources:** [batch_rl/multi_head/atari_helpers.py:112-381](), [batch_rl/multi_head/multi_head_dqn_agent.py:26-137](), [batch_rl/multi_head/multi_network_dqn_agent.py:28-211]()

---

## Code Entity Map

```mermaid
graph TB
    subgraph "Network Classes"
        MHNet["MultiHeadQNetwork<br/>atari_helpers.py:112"]
        MNNet["MulitNetworkQNetwork<br/>atari_helpers.py:322"]
        BaseNet["NatureDQNNetwork<br/>atari_helpers.py:246"]
    end
    
    subgraph "Agent Classes"
        MHAgent["MultiHeadDQNAgent<br/>multi_head_dqn_agent.py:27"]
        MNAgent["MultiNetworkDQNAgent<br/>multi_network_dqn_agent.py:29"]
        FixedMN["FixedReplayMultiNetworkDQNAgent<br/>fixed_replay/agents/multi_network_dqn_agent.py:26"]
    end
    
    subgraph "Utility Functions"
        Combine["combine_q_functions()<br/>atari_helpers.py:214"]
        RandMatrix["random_stochastic_matrix()<br/>atari_helpers.py:384"]
    end
    
    subgraph "Output Types"
        MHType["MultiHeadNetworkType<br/>atari_helpers.py:25"]
        MNType["MultiNetworkNetworkType<br/>atari_helpers.py:28"]
    end
    
    MHAgent --> MHNet
    MNAgent --> MNNet
    FixedMN --> MNAgent
    
    MNNet --> BaseNet
    
    MHNet --> Combine
    MNNet --> Combine
    
    MHAgent --> RandMatrix
    MNAgent --> RandMatrix
    
    Combine --> MHType
    Combine --> MNType
```

**Sources:** [batch_rl/multi_head/atari_helpers.py:1-389](), [batch_rl/multi_head/multi_head_dqn_agent.py:1-137](), [batch_rl/multi_head/multi_network_dqn_agent.py:1-211]()

---

## Configuration Examples

### Multi-Head Network Configuration

```gin
# Ensemble-DQN with 10 heads (IDENTITY strategy)
MultiHeadDQNAgent.num_heads = 10
MultiHeadDQNAgent.transform_strategy = 'IDENTITY'

# REM with 10 heads, 4 convex combinations (STOCHASTIC strategy)  
MultiHeadDQNAgent.num_heads = 10
MultiHeadDQNAgent.transform_strategy = 'STOCHASTIC'
MultiHeadDQNAgent.num_convex_combinations = 4
```

### Multi-Network Configuration

```gin
# REM with 4 independent networks
MultiNetworkDQNAgent.num_networks = 4
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.num_convex_combinations = 4

# Deep exploration variant
MultiNetworkDQNAgent.use_deep_exploration = True
```

For complete configuration examples, see [Configuration System](#8) and [Configuration Files Reference](#8.1).

**Sources:** Configuration patterns based on [batch_rl/multi_head/multi_head_dqn_agent.py:26-76](), [batch_rl/multi_head/multi_network_dqn_agent.py:28-84]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/baselines/train.py](batch_rl/baselines/train.py)
- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [online/configs/c51.gin](online/configs/c51.gin)
- [online/configs/dqn.gin](online/configs/dqn.gin)
- [online/configs/rem.gin](online/configs/rem.gin)
- [online/train.py](online/train.py)

</details>



## Purpose and Scope

This document covers the configuration system used throughout the batch_rl codebase. The system uses Google's Gin configuration framework to manage hyperparameters and experiment settings declaratively. This enables reproducible experiments and easy parameter sweeps without code modifications.

For information about specific agent parameters, see [Agent Implementations](#6). For replay buffer parameters, see [Replay Buffer Infrastructure](#5). For complete configuration file listings, see [Configuration Files Reference](#8.1).

---

## Overview of Gin Configuration Framework

The batch_rl codebase uses **Gin-config** (https://github.com/google/gin-config) as its configuration management system. Gin provides a declarative approach to configuring Python functions and classes through external files and command-line overrides.

### Key Benefits

| Feature | Description |
|---------|-------------|
| **Declarative Configuration** | Specify parameters in `.gin` files separate from code |
| **Type Safety** | Parameters are bound to function/class signatures, preventing typos |
| **Composition** | Import and extend base configurations |
| **Command-Line Overrides** | Override any parameter via `--gin_bindings` flag |
| **Reproducibility** | Complete experiment specification in a single configuration file |

**Sources:** All train.py files, .gin configuration files

---

## Configuration Loading Flow

All three training pipelines (data collection, offline training, online training) follow the same configuration loading pattern:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--gin_files<br/>--gin_bindings<br/>--base_dir<br/>--agent_name"]
    
    MAIN["main() function<br/>(train.py)"]
    
    LOAD["load_gin_configs()<br/>dopamine.discrete_domains.run_experiment"]
    
    GINREG["Gin Registry<br/>Binds parameters to<br/>Python classes/functions"]
    
    CREATE["create_agent()<br/>Factory function"]
    
    AGENT["Agent Instance<br/>Parameters from Gin"]
    
    RUNNER["Runner Instance<br/>Parameters from Gin"]
    
    ENV["Environment Instance<br/>Parameters from Gin"]
    
    CLI --> MAIN
    MAIN --> LOAD
    LOAD --> GINREG
    GINREG --> CREATE
    CREATE --> AGENT
    GINREG --> RUNNER
    GINREG --> ENV
    
    MAIN --> CREATE
    MAIN --> RUNNER
    
    LOAD -.->|"reads"| GFILE[".gin files"]
    LOAD -.->|"applies"| GBIND["gin_bindings list"]
```

### Loading Process

The configuration loading process occurs in three stages:

**Stage 1: Command-Line Parsing**
- [online/train.py:33-43]() defines flags for `--gin_files`, `--gin_bindings`, `--agent_name`, and `--base_dir`
- [batch_rl/fixed_replay/train.py:41-46]() additionally defines `--replay_dir` and `--init_checkpoint_dir` for fixed replay
- [batch_rl/baselines/train.py:40-41]() uses standard flags for data collection

**Stage 2: Gin Configuration Loading**
- [online/train.py:78]() calls `run_experiment.load_gin_configs(FLAGS.gin_files, FLAGS.gin_bindings)`
- [batch_rl/fixed_replay/train.py:83]() and [batch_rl/baselines/train.py:72]() use the same pattern
- This function parses all `.gin` files and applies command-line overrides

**Stage 3: Instance Creation**
- Agent, runner, and environment instances are created after Gin configuration is loaded
- Gin automatically injects configured parameters into constructors via the `@gin.configurable` decorator
- [online/train.py:48-73](), [batch_rl/fixed_replay/train.py:50-76](), [batch_rl/baselines/train.py:44-67]()

**Sources:** online/train.py, batch_rl/fixed_replay/train.py, batch_rl/baselines/train.py

---

## Configuration File Structure

Configuration files use Gin's declarative syntax to bind parameters to Python classes and functions.

### Basic Syntax

```
# Import statements - make Python modules available to Gin
import dopamine.agents.dqn.dqn_agent
import dopamine.discrete_domains.atari_lib

# Parameter binding - ClassName.parameter = value
DQNAgent.gamma = 0.99
DQNAgent.update_period = 4
DQNAgent.epsilon_train = 0.01

# Scoped bindings - applies to specific function calls
create_agent.agent_name = 'dqn'

# Object references - use @ClassName() to pass object instances
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()
tf.train.RMSPropOptimizer.learning_rate = 0.00025
```

### Configuration File Locations

```mermaid
graph TB
    subgraph "Online Training Configs"
        ODQN["online/configs/dqn.gin<br/>Standard DQN"]
        OC51["online/configs/c51.gin<br/>Distributional DQN (C51)"]
        OREM["online/configs/rem.gin<br/>Random Ensemble Mixture"]
        OQUANT["online/configs/quantile.gin<br/>Quantile Regression DQN"]
    end
    
    subgraph "Fixed Replay Configs"
        FRDQN["batch_rl/fixed_replay/configs/dqn.gin<br/>Offline DQN"]
        FRRAIN["batch_rl/fixed_replay/configs/rainbow.gin<br/>Offline Rainbow"]
        FRREM["batch_rl/fixed_replay/configs/rem.gin<br/>Offline REM"]
        FRMH["batch_rl/fixed_replay/configs/multi_head_dqn.gin<br/>Offline Multi-Head"]
    end
    
    subgraph "Baseline Configs"
        BDQN["batch_rl/baselines/configs/dqn.gin<br/>Data Collection DQN"]
        BQUANT["batch_rl/baselines/configs/quantile.gin<br/>Data Collection Quantile"]
    end
    
    TRAIN["train.py --gin_files"]
    
    TRAIN -.->|"--gin_files online/configs/dqn.gin"| ODQN
    TRAIN -.->|"--gin_files batch_rl/fixed_replay/configs/dqn.gin"| FRDQN
    TRAIN -.->|"--gin_files batch_rl/baselines/configs/dqn.gin"| BDQN
```

**Sources:** online/configs/, batch_rl/fixed_replay/configs/, batch_rl/baselines/configs/

---

## Configurable Components

The configuration system manages four primary component categories:

### Agent Parameters

Agent parameters control the learning algorithm and neural network training.

```mermaid
graph LR
    subgraph "DQN Agent Configuration"
        GAMMA["DQNAgent.gamma<br/>Discount factor"]
        UPDATE_HOR["DQNAgent.update_horizon<br/>n-step return"]
        MIN_REPLAY["DQNAgent.min_replay_history<br/>Replay warmup"]
        UPDATE_PER["DQNAgent.update_period<br/>Steps between updates"]
        TARGET_PER["DQNAgent.target_update_period<br/>Target network sync"]
        EPS_TRAIN["DQNAgent.epsilon_train<br/>Training exploration"]
        EPS_EVAL["DQNAgent.epsilon_eval<br/>Evaluation exploration"]
        EPS_DECAY["DQNAgent.epsilon_decay_period<br/>Epsilon annealing"]
        OPT["DQNAgent.optimizer<br/>@tf.train.RMSPropOptimizer()"]
        DEVICE["DQNAgent.tf_device<br/>'/gpu:0' or '/cpu:*'"]
    end
    
    subgraph "Optimizer Configuration"
        LR["tf.train.RMSPropOptimizer.learning_rate"]
        DECAY["tf.train.RMSPropOptimizer.decay"]
        MOM["tf.train.RMSPropOptimizer.momentum"]
        EPS["tf.train.RMSPropOptimizer.epsilon"]
    end
    
    OPT --> LR
    OPT --> DECAY
    OPT --> MOM
    OPT --> EPS
```

**Example: DQN Configuration** [online/configs/dqn.gin:8-23]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `gamma` | 0.99 | Discount factor for future rewards |
| `update_horizon` | 1 | Number of steps for n-step returns |
| `min_replay_history` | 20000 | Steps before training begins |
| `update_period` | 4 | Train every 4 agent steps |
| `target_update_period` | 8000 | Sync target network every 8000 steps |
| `epsilon_train` | 0.01 | ε-greedy exploration during training |
| `epsilon_eval` | 0.001 | ε-greedy exploration during evaluation |
| `epsilon_decay_period` | 250000 | Steps to decay epsilon |
| `tf_device` | '/gpu:0' | TensorFlow device placement |

**Example: REM Configuration** [online/configs/rem.gin:7-19]()

Additional parameters for multi-network agents:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_networks` | 4 | Number of Q-networks in ensemble |
| `transform_strategy` | 'STOCHASTIC' | Random convex combination (REM) |
| `use_deep_exploration` | True | Exploration based on ensemble variance |

**Sources:** online/configs/dqn.gin:8-23, online/configs/rem.gin:7-19, online/configs/c51.gin:10-22

---

### Environment Parameters

Environment parameters configure the Atari game and preprocessing.

```mermaid
graph TB
    subgraph "Environment Configuration"
        CREATE["atari_lib.create_atari_environment"]
        
        GAME["game_name<br/>'Pong', 'Breakout', etc."]
        STICKY["sticky_actions<br/>True/False"]
        
        CREATE --> GAME
        CREATE --> STICKY
    end
    
    subgraph "Common Settings"
        GAME_VAL["'Pong'<br/>Default game"]
        STICKY_VAL["True<br/>0.25 probability<br/>(Machado et al., 2017)"]
    end
    
    GAME -.-> GAME_VAL
    STICKY -.-> STICKY_VAL
```

**Example Configuration** [online/configs/dqn.gin:25-27]()

```
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

The `sticky_actions` parameter implements the "sticky action" variant from Machado et al. (2017), where actions repeat with 0.25 probability for more realistic stochasticity.

**Sources:** online/configs/dqn.gin:25-27, online/configs/c51.gin:27-29, online/configs/rem.gin:24-26

---

### Runner Parameters

Runner parameters control the training and evaluation schedule.

```mermaid
graph TB
    subgraph "Runner Configuration"
        RUNNER["Runner"]
        
        NUM_ITER["num_iterations<br/>Number of train/eval cycles"]
        TRAIN_STEPS["training_steps<br/>Steps per training iteration"]
        EVAL_STEPS["evaluation_steps<br/>Steps per evaluation"]
        MAX_STEPS["max_steps_per_episode<br/>Episode truncation"]
        
        RUNNER --> NUM_ITER
        RUNNER --> TRAIN_STEPS
        RUNNER --> EVAL_STEPS
        RUNNER --> MAX_STEPS
    end
    
    subgraph "Standard Values"
        ITER_VAL["200<br/>iterations"]
        TRAIN_VAL["250000<br/>agent steps"]
        EVAL_VAL["125000<br/>agent steps"]
        MAX_VAL["27000<br/>agent steps"]
    end
    
    NUM_ITER -.-> ITER_VAL
    TRAIN_STEPS -.-> TRAIN_VAL
    EVAL_STEPS -.-> EVAL_VAL
    MAX_STEPS -.-> MAX_VAL
```

**Example Configuration** [online/configs/dqn.gin:29-32]()

| Parameter | Value | Description |
|-----------|-------|-------------|
| `num_iterations` | 200 | Total training/evaluation cycles |
| `training_steps` | 250000 | Agent steps per training phase |
| `evaluation_steps` | 125000 | Agent steps per evaluation phase |
| `max_steps_per_episode` | 27000 | Maximum steps before episode truncation |

**Sources:** online/configs/dqn.gin:29-32, online/configs/c51.gin:31-34, online/configs/rem.gin:27-30

---

### Replay Buffer Parameters

Replay buffer parameters control memory capacity and batch sampling.

```mermaid
graph TB
    subgraph "Standard Replay Buffer"
        WRB["WrappedReplayBuffer"]
        
        CAP1["replay_capacity<br/>1000000"]
        BATCH1["batch_size<br/>32"]
        
        WRB --> CAP1
        WRB --> BATCH1
    end
    
    subgraph "Prioritized Replay Buffer"
        WPRB["WrappedPrioritizedReplayBuffer"]
        
        CAP2["replay_capacity<br/>1000000"]
        BATCH2["batch_size<br/>32"]
        
        WPRB --> CAP2
        WPRB --> BATCH2
    end
    
    subgraph "Usage"
        DQN["DQN, REM<br/>Use standard buffer"]
        C51["C51, Rainbow<br/>Use prioritized buffer"]
    end
    
    WRB -.-> DQN
    WPRB -.-> C51
```

**Example: Standard Buffer** [online/configs/dqn.gin:34-35]()

```
WrappedReplayBuffer.replay_capacity = 1000000
WrappedReplayBuffer.batch_size = 32
```

**Example: Prioritized Buffer** [online/configs/c51.gin:36-37]()

```
WrappedPrioritizedReplayBuffer.replay_capacity = 1000000
WrappedPrioritizedReplayBuffer.batch_size = 32
```

**Sources:** online/configs/dqn.gin:34-35, online/configs/c51.gin:36-37, online/configs/rem.gin:32-33

---

## Command-Line Overrides

Gin supports command-line overrides via the `--gin_bindings` flag, enabling parameter changes without modifying configuration files.

### Override Syntax

```bash
# Override a single parameter
python -um batch_rl.fixed_replay.train \
  --gin_files=batch_rl/fixed_replay/configs/dqn.gin \
  --gin_bindings="DQNAgent.gamma=0.95"

# Override multiple parameters
python -um batch_rl.fixed_replay.train \
  --gin_files=batch_rl/fixed_replay/configs/dqn.gin \
  --gin_bindings="DQNAgent.gamma=0.95" \
  --gin_bindings="DQNAgent.epsilon_train=0.05" \
  --gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"
```

### Priority Order

Configuration values are resolved in the following priority order (highest to lowest):

1. **Command-line bindings** (`--gin_bindings`)
2. **Configuration files** (`.gin` files, in order specified)
3. **Default values** (in Python function/class definitions)

```mermaid
graph TB
    subgraph "Configuration Resolution"
        DEF["Default Values<br/>@gin.configurable<br/>def func(param=default)"]
        
        GIN["Configuration Files<br/>.gin files<br/>func.param = value"]
        
        CLI["Command-Line Overrides<br/>--gin_bindings<br/>'func.param=override'"]
        
        FINAL["Final Parameter Value"]
        
        DEF -->|"Lowest priority"| FINAL
        GIN -->|"Medium priority"| FINAL
        CLI -->|"Highest priority"| FINAL
    end
    
    style CLI fill:#f9f9f9
    style FINAL fill:#f9f9f9
```

### Common Override Patterns

| Use Case | Command |
|----------|---------|
| Change game | `--gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"` |
| Adjust learning rate | `--gin_bindings="tf.train.AdamOptimizer.learning_rate=0.0001"` |
| Change discount factor | `--gin_bindings="DQNAgent.gamma=0.95"` |
| Modify batch size | `--gin_bindings="WrappedReplayBuffer.batch_size=64"` |
| Change exploration | `--gin_bindings="DQNAgent.epsilon_train=0.05"` |

**Sources:** All train.py files, Gin framework documentation

---

## Configuration Binding Flow

The following diagram shows how Gin bindings are applied to Python code:

```mermaid
graph TB
    subgraph "Python Code"
        DEC["@gin.configurable<br/>decorator"]
        
        CLASS["class DQNAgent:<br/>def __init__(self,<br/>  gamma=0.99,<br/>  epsilon_train=0.01,<br/>  optimizer=None)"]
        
        DEC --> CLASS
    end
    
    subgraph "Gin Configuration"
        GINFILE[".gin file:<br/>DQNAgent.gamma = 0.95<br/>DQNAgent.epsilon_train = 0.05<br/>DQNAgent.optimizer = @AdamOptimizer()"]
        
        GINBIND["--gin_bindings:<br/>'DQNAgent.gamma=0.90'"]
    end
    
    subgraph "Gin Registry"
        REG["Gin Parameter Registry"]
        
        GINFILE --> REG
        GINBIND --> REG
    end
    
    subgraph "Runtime"
        INST["DQNAgent() instantiation"]
        
        FINAL["gamma=0.90<br/>epsilon_train=0.05<br/>optimizer=AdamOptimizer()"]
    end
    
    CLASS -.->|"registered with"| REG
    REG --> INST
    INST --> FINAL
```

**Key Points:**

1. The `@gin.configurable` decorator registers classes/functions with Gin
2. `.gin` files and `--gin_bindings` populate the Gin parameter registry
3. When instances are created, Gin automatically injects configured parameters
4. Command-line bindings override file-based configurations

**Sources:** online/train.py:76-80, batch_rl/fixed_replay/train.py:81-88, batch_rl/baselines/train.py:70-79

---

## Multi-File Configuration Composition

Gin supports loading multiple configuration files, enabling configuration composition and reuse.

### Example: Base + Experiment Configuration

```bash
# Load base configuration, then override with experiment-specific config
python -um online.train \
  --gin_files=online/configs/base.gin \
  --gin_files=online/configs/dqn.gin \
  --base_dir=/tmp/experiments/dqn_pong
```

Files are processed in order, with later files overriding earlier ones.

### Example: Hyperparameter Sweep

```bash
# Sweep over different learning rates
for lr in 0.0001 0.00025 0.0005; do
  python -um online.train \
    --gin_files=online/configs/dqn.gin \
    --gin_bindings="tf.train.RMSPropOptimizer.learning_rate=$lr" \
    --base_dir=/tmp/sweep/dqn_lr_$lr
done
```

**Sources:** All train.py main() functions

---

## Agent Name Configuration

Each training script uses the `--agent_name` flag to select which agent to instantiate, while Gin configurations provide the agent's hyperparameters.

```mermaid
graph LR
    subgraph "Agent Selection"
        FLAG["--agent_name flag"]
        
        FACTORY["create_agent()<br/>factory function"]
        
        FLAG --> FACTORY
    end
    
    subgraph "Agent Mapping"
        DQN["'dqn'<br/>→ DQNAgent"]
        C51["'c51'<br/>→ RainbowAgent"]
        QUANT["'quantile'<br/>→ QuantileAgent"]
        REM["'rem'<br/>→ MultiNetworkDQNAgent"]
        
        FACTORY --> DQN
        FACTORY --> C51
        FACTORY --> QUANT
        FACTORY --> REM
    end
    
    subgraph "Gin Configuration"
        GINCONF["DQNAgent.gamma = 0.99<br/>DQNAgent.epsilon_train = 0.01<br/>..."]
        
        DQN -.->|"configured by"| GINCONF
    end
```

**Online Training Agent Names** [online/train.py:60-70]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.DQNAgent` | Standard DQN |
| `'c51'` | `rainbow_agent.RainbowAgent` | Distributional DQN (C51) |
| `'quantile'` | `quantile_agent.QuantileAgent` | Quantile Regression DQN |
| `'rem'` | `multi_network_dqn_agent.MultiNetworkDQNAgent` | Random Ensemble Mixture |

**Fixed Replay Agent Names** [batch_rl/fixed_replay/train.py:63-72]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.FixedReplayDQNAgent` | Offline DQN |
| `'c51'` | `rainbow_agent.FixedReplayRainbowAgent` | Offline C51 |
| `'quantile'` | `quantile_agent.FixedReplayQuantileAgent` | Offline Quantile |
| `'multi_head_dqn'` | `multi_head_dqn_agent.FixedReplayMultiHeadDQNAgent` | Offline Multi-Head |

**Baseline Agent Names** [batch_rl/baselines/train.py:57-64]()

| `--agent_name` | Agent Class | Description |
|----------------|-------------|-------------|
| `'dqn'` | `dqn_agent.LoggedDQNAgent` | Data collection DQN |
| `'quantile'` | `quantile_agent.LoggedQuantileAgent` | Data collection Quantile |
| `'random'` | `random_agent.RandomAgent` | Random policy baseline |

**Sources:** online/train.py:48-73, batch_rl/fixed_replay/train.py:50-76, batch_rl/baselines/train.py:44-67

---

## Complete Configuration Example

The following example demonstrates a complete training command with all configuration components:

```bash
python -um batch_rl.fixed_replay.train \
  --agent_name='dqn' \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin' \
  --gin_bindings='atari_lib.create_atari_environment.game_name="Breakout"' \
  --gin_bindings='DQNAgent.gamma=0.95' \
  --gin_bindings='FixedReplayDQNAgent.replay_capacity=500000' \
  --base_dir='/tmp/batch_rl/breakout/dqn' \
  --replay_dir='/path/to/replay_logs'
```

This command:
1. Selects the `FixedReplayDQNAgent` via `--agent_name='dqn'`
2. Loads base configuration from `batch_rl/fixed_replay/configs/dqn.gin`
3. Overrides the game to Breakout
4. Overrides the discount factor to 0.95
5. Overrides the replay capacity to 500,000
6. Saves results to `/tmp/batch_rl/breakout/dqn`
7. Loads replay data from `/path/to/replay_logs`

**Sources:** batch_rl/fixed_replay/train.py:81-94

---

## Summary

The configuration system provides a flexible, reproducible approach to experiment management through:

1. **Gin Framework Integration** - Declarative parameter binding to Python classes
2. **Hierarchical Configuration** - File-based configs with command-line overrides
3. **Component Coverage** - Configures agents, environments, runners, and buffers
4. **Composition Support** - Multiple configuration files can be composed
5. **Type Safety** - Parameters are validated against function signatures

For specific configuration file details and parameter listings, see [Configuration Files Reference](#8.1).

**Sources:** All train.py files, all .gin configuration files

---

# Page: Configuration Files Reference

# Configuration Files Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/multi_head/quantile_agent.py](batch_rl/multi_head/quantile_agent.py)
- [online/configs/c51.gin](online/configs/c51.gin)
- [online/configs/dqn.gin](online/configs/dqn.gin)
- [online/configs/quantile.gin](online/configs/quantile.gin)
- [online/configs/rem.gin](online/configs/rem.gin)

</details>



## Purpose and Scope

This document provides a complete reference for all Gin configuration files (`.gin`) available in the batch_rl repository. These files provide declarative hyperparameter specifications for agents, environments, replay buffers, optimizers, and training runners. Each configuration file sets up a complete experimental setup without requiring code modifications.

For guidance on creating custom configurations or modifying existing ones, see [Creating Custom Configurations](#8.2). For architectural context on how the Gin framework integrates with the codebase, see [Configuration System](#8).

---

## Configuration File Structure

The repository organizes configuration files by operational pipeline, with each pipeline having its own `configs/` directory:

```
batch_rl/
├── baselines/configs/          # Data collection configurations
│   ├── dqn.gin
│   ├── quantile.gin
│   └── random.gin
├── fixed_replay/configs/       # Offline training configurations
│   ├── dqn.gin
│   ├── rem.gin
│   ├── multi_head.gin
│   ├── quantile.gin
│   └── rainbow.gin
└── online/configs/             # Online training configurations
    ├── dqn.gin
    ├── c51.gin
    ├── rem.gin
    └── quantile.gin
```

Each directory contains agent-specific configuration files that configure the complete training pipeline including agents, environments, runners, and replay buffers.

**Sources:** Repository structure, Diagram 4 and 6 from system architecture

---

## Configuration File Organization

```mermaid
graph TB
    subgraph "Configuration Structure"
        GF["Gin Configuration File<br/>(*.gin)"]
        
        GF -->|imports| MOD["Python Modules<br/>import statements"]
        GF -->|configures| AG["Agent Parameters"]
        GF -->|configures| OPT["Optimizer Parameters"]
        GF -->|configures| ENV["Environment Parameters"]
        GF -->|configures| RUN["Runner Parameters"]
        GF -->|configures| BUF["Buffer Parameters"]
    end
    
    subgraph "Code Integration"
        MOD -->|references| AGC["Agent Classes<br/>DQNAgent, QuantileAgent<br/>MultiNetworkDQNAgent"]
        AG -->|initializes| AGC
        
        MOD -->|references| OPTC["Optimizer Classes<br/>tf.train.AdamOptimizer<br/>tf.train.RMSPropOptimizer"]
        OPT -->|initializes| OPTC
        
        MOD -->|references| ENVC["Environment Factory<br/>atari_lib.create_atari_environment"]
        ENV -->|configures| ENVC
        
        MOD -->|references| RUNC["Runner Classes<br/>Runner, FixedReplayRunner<br/>LoggedRunner"]
        RUN -->|configures| RUNC
        
        MOD -->|references| BUFC["Buffer Classes<br/>WrappedReplayBuffer<br/>WrappedPrioritizedReplayBuffer<br/>WrappedFixedReplayBuffer"]
        BUF -->|configures| BUFC
    end
    
    style GF fill:#f0f0f0
    style AGC fill:#e1f5ff
    style OPTC fill:#ffe1e1
    style ENVC fill:#e1ffe1
    style RUNC fill:#fff4e1
    style BUFC fill:#f0e1ff
```

**Sources:** [online/configs/dqn.gin:1-36](), [online/configs/quantile.gin:1-32](), [online/configs/c51.gin:1-38](), [online/configs/rem.gin:1-34]()

---

## Common Configuration Parameters

### Import Statements

All configuration files begin with Python module imports that make classes and functions available for Gin configuration:

```gin
import dopamine.discrete_domains.atari_lib
import dopamine.discrete_domains.run_experiment
import dopamine.replay_memory.circular_replay_buffer
import gin.tf.external_configurables
```

| Module | Purpose |
|--------|---------|
| `dopamine.discrete_domains.atari_lib` | Atari environment creation |
| `dopamine.discrete_domains.run_experiment` | Runner infrastructure |
| `dopamine.replay_memory.circular_replay_buffer` | Standard replay buffers |
| `dopamine.replay_memory.prioritized_replay_buffer` | Prioritized replay buffers |
| `gin.tf.external_configurables` | TensorFlow optimizer configuration |
| `batch_rl.multi_head.*` | Multi-head and distributional agents |

**Sources:** [online/configs/dqn.gin:1-6](), [online/configs/quantile.gin:1-5](), [online/configs/c51.gin:1-8](), [online/configs/rem.gin:1-5]()

---

## Agent Configuration Parameters

### DQN Agent Parameters

The base DQN agent configuration provides standard deep Q-learning hyperparameters:

```gin
DQNAgent.gamma = 0.99
DQNAgent.update_horizon = 1
DQNAgent.min_replay_history = 20000
DQNAgent.update_period = 4
DQNAgent.target_update_period = 8000
DQNAgent.epsilon_train = 0.01
DQNAgent.epsilon_eval = 0.001
DQNAgent.epsilon_decay_period = 250000
DQNAgent.tf_device = '/gpu:0'
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `gamma` | Float | Discount factor for future rewards |
| `update_horizon` | Int | Number of steps for n-step returns (1 = standard Q-learning) |
| `min_replay_history` | Int | Minimum transitions before training starts |
| `update_period` | Int | Frequency of training updates (in agent steps) |
| `target_update_period` | Int | Frequency of target network updates (in agent steps) |
| `epsilon_train` | Float | Final epsilon value for ε-greedy exploration during training |
| `epsilon_eval` | Float | Epsilon value during evaluation |
| `epsilon_decay_period` | Int | Number of steps for epsilon to linearly decay |
| `tf_device` | String | TensorFlow device for computation (`'/gpu:0'` or `'/cpu:*'`) |
| `optimizer` | Reference | TensorFlow optimizer instance (configured separately) |

**Sources:** [online/configs/dqn.gin:8-17](), [batch_rl/multi_head/quantile_agent.py:37-57]()

---

### Quantile Agent Parameters

Quantile agents extend Rainbow with quantile regression for distributional RL:

```gin
batch_rl.multi_head.quantile_agent.QuantileAgent.num_atoms = 200
batch_rl.multi_head.quantile_agent.QuantileAgent.gamma = 0.99
batch_rl.multi_head.quantile_agent.QuantileAgent.update_horizon = 1
batch_rl.multi_head.quantile_agent.QuantileAgent.min_replay_history = 20000
batch_rl.multi_head.quantile_agent.QuantileAgent.update_period = 4
batch_rl.multi_head.quantile_agent.QuantileAgent.target_update_period = 8000
batch_rl.multi_head.quantile_agent.QuantileAgent.epsilon_train = 0.01
batch_rl.multi_head.quantile_agent.QuantileAgent.epsilon_eval = 0.001
batch_rl.multi_head.quantile_agent.QuantileAgent.epsilon_decay_period = 250000
batch_rl.multi_head.quantile_agent.QuantileAgent.replay_scheme = 'uniform'
batch_rl.multi_head.quantile_agent.QuantileAgent.tf_device = '/gpu:0'
batch_rl.multi_head.quantile_agent.QuantileAgent.optimizer = @tf.train.AdamOptimizer()
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_atoms` | Int | Number of quantile atoms for value distribution (typically 200) |
| `replay_scheme` | String | Replay buffer sampling: `'uniform'` or `'prioritized'` |
| `kappa` | Float | Huber loss cutoff (default: 1.0, set in code) |

All other parameters inherited from DQN agent (see above).

**Sources:** [online/configs/quantile.gin:7-18](), [batch_rl/multi_head/quantile_agent.py:37-95]()

---

### Rainbow/C51 Agent Parameters

C51 (Categorical DQN) uses categorical distributions for value functions:

```gin
RainbowAgent.num_atoms = 51
RainbowAgent.vmax = 10.
RainbowAgent.gamma = 0.99
RainbowAgent.update_horizon = 1
RainbowAgent.min_replay_history = 20000
RainbowAgent.update_period = 4
RainbowAgent.target_update_period = 8000
RainbowAgent.epsilon_train = 0.01
RainbowAgent.epsilon_eval = 0.001
RainbowAgent.epsilon_decay_period = 250000
RainbowAgent.replay_scheme = 'uniform'
RainbowAgent.tf_device = '/gpu:0'
RainbowAgent.optimizer = @tf.train.AdamOptimizer()
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_atoms` | Int | Number of categorical atoms (typically 51 for C51) |
| `vmax` | Float | Maximum value for categorical distribution support |
| `replay_scheme` | String | Replay buffer sampling: `'uniform'` or `'prioritized'` |

**Sources:** [online/configs/c51.gin:10-22]()

---

### Multi-Network DQN Agent Parameters (REM)

Multi-network agents implement Random Ensemble Mixture (REM) with multiple independent Q-networks:

```gin
MultiNetworkDQNAgent.gamma = 0.99
MultiNetworkDQNAgent.update_horizon = 1
MultiNetworkDQNAgent.min_replay_history = 20000
MultiNetworkDQNAgent.update_period = 4
MultiNetworkDQNAgent.target_update_period = 8000
MultiNetworkDQNAgent.epsilon_train = 0.01
MultiNetworkDQNAgent.epsilon_eval = 0.001
MultiNetworkDQNAgent.epsilon_decay_period = 250000
MultiNetworkDQNAgent.tf_device = '/gpu:0'
MultiNetworkDQNAgent.num_networks = 4
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.use_deep_exploration = True
MultiNetworkDQNAgent.optimizer = @tf.train.AdamOptimizer()
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_networks` | Int | Number of independent Q-networks in ensemble (typically 4) |
| `transform_strategy` | String | Q-value transformation: `'IDENTITY'` (no transformation) or `'STOCHASTIC'` (random convex combination for REM) |
| `use_deep_exploration` | Bool | Enable deep exploration using ensemble variance |

**Sources:** [online/configs/rem.gin:7-19]()

---

## Optimizer Configuration Parameters

### RMSProp Optimizer

Default optimizer for DQN agents:

```gin
tf.train.RMSPropOptimizer.learning_rate = 0.00025
tf.train.RMSPropOptimizer.decay = 0.95
tf.train.RMSPropOptimizer.momentum = 0.0
tf.train.RMSPropOptimizer.epsilon = 0.00001
tf.train.RMSPropOptimizer.centered = True
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `learning_rate` | Float | Step size for gradient updates (typically 0.00025) |
| `decay` | Float | Decay rate for moving average of squared gradients (typically 0.95) |
| `momentum` | Float | Momentum term (typically 0.0 for RMSProp without momentum) |
| `epsilon` | Float | Small constant to prevent division by zero (typically 0.00001) |
| `centered` | Bool | Use centered RMSProp variant (typically True) |

**Sources:** [online/configs/dqn.gin:19-23]()

---

### Adam Optimizer

Default optimizer for Rainbow, Quantile, and REM agents:

```gin
tf.train.AdamOptimizer.learning_rate = 0.00005
tf.train.AdamOptimizer.epsilon = 0.0003125
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `learning_rate` | Float | Step size for gradient updates (0.00005 for multi-head/distributional, 0.00025 for C51) |
| `epsilon` | Float | Small constant for numerical stability (0.0003125 or 0.00003125) |

**Sources:** [online/configs/quantile.gin:20-21](), [online/configs/c51.gin:24-25](), [online/configs/rem.gin:21-22]()

---

## Environment Configuration Parameters

All configurations use the Atari environment factory from Dopamine:

```gin
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `game_name` | String | Name of Atari game (e.g., `'Pong'`, `'Breakout'`, `'Seaquest'`) |
| `sticky_actions` | Bool | Enable sticky actions with 0.25 probability as per Machado et al. (2017) |

**Sources:** [online/configs/dqn.gin:25-27](), [online/configs/quantile.gin:23-24](), [online/configs/c51.gin:27-29](), [online/configs/rem.gin:24-26]()

---

## Runner Configuration Parameters

Runner parameters control the training and evaluation schedule:

```gin
Runner.num_iterations = 200
Runner.training_steps = 250000
Runner.evaluation_steps = 125000
Runner.max_steps_per_episode = 27000
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_iterations` | Int | Number of training iterations (train-eval cycles) |
| `training_steps` | Int | Number of environment steps per training iteration |
| `evaluation_steps` | Int | Number of environment steps per evaluation iteration |
| `max_steps_per_episode` | Int | Maximum steps per episode before forced termination |

**Sources:** [online/configs/dqn.gin:29-32](), [online/configs/quantile.gin:25-28](), [online/configs/c51.gin:31-34](), [online/configs/rem.gin:27-30]()

---

## Replay Buffer Configuration Parameters

### Standard Replay Buffer

Used with DQN and REM agents:

```gin
WrappedReplayBuffer.replay_capacity = 1000000
WrappedReplayBuffer.batch_size = 32
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `replay_capacity` | Int | Maximum number of transitions stored (typically 1M) |
| `batch_size` | Int | Number of transitions sampled per training update (typically 32) |

**Sources:** [online/configs/dqn.gin:34-35](), [online/configs/rem.gin:32-33]()

---

### Prioritized Replay Buffer

Used with Rainbow, C51, and Quantile agents when `replay_scheme='prioritized'`:

```gin
WrappedPrioritizedReplayBuffer.replay_capacity = 1000000
WrappedPrioritizedReplayBuffer.batch_size = 32
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `replay_capacity` | Int | Maximum number of transitions stored (typically 1M) |
| `batch_size` | Int | Number of transitions sampled per training update (typically 32) |

**Sources:** [online/configs/quantile.gin:30-31](), [online/configs/c51.gin:36-37]()

---

## Configuration Parameter Flow

```mermaid
graph TB
    subgraph "Configuration File"
        GF["*.gin File"]
    end
    
    subgraph "Agent Initialization"
        GF -->|"gamma, update_horizon<br/>epsilon_*, target_update_period"| AGINIT["Agent.__init__()"]
        GF -->|"optimizer reference"| AGINIT
        GF -->|"num_atoms, num_networks<br/>transform_strategy"| AGINIT
    end
    
    subgraph "Environment Creation"
        GF -->|"game_name, sticky_actions"| ENVINIT["atari_lib.create_atari_environment()"]
        ENVINIT -->|"returns"| ENVOBJ["Atari Environment Instance"]
    end
    
    subgraph "Runner Initialization"
        GF -->|"num_iterations, training_steps<br/>evaluation_steps"| RUNINIT["Runner.__init__()"]
        ENVOBJ -->|"passed to"| RUNINIT
        AGINIT -->|"passed to"| RUNINIT
    end
    
    subgraph "Replay Buffer Creation"
        GF -->|"replay_capacity, batch_size"| BUFINIT["ReplayBuffer.__init__()"]
        BUFINIT -->|"returns"| BUFOBJ["Buffer Instance"]
        BUFOBJ -->|"used by"| AGINIT
    end
    
    subgraph "Optimizer Creation"
        GF -->|"learning_rate, epsilon<br/>decay, momentum"| OPTINIT["tf.train.Optimizer()"]
        OPTINIT -->|"returns"| OPTOBJ["Optimizer Instance"]
        OPTOBJ -->|"used by"| AGINIT
    end
    
    subgraph "Training Execution"
        RUNINIT -->|"orchestrates"| TRAIN["Training Loop"]
        TRAIN -->|"calls"| AGTRAIN["Agent.train_step()"]
        TRAIN -->|"calls"| AGEVAL["Agent.eval_step()"]
    end
    
    style GF fill:#f0f0f0
    style AGINIT fill:#e1f5ff
    style ENVINIT fill:#e1ffe1
    style RUNINIT fill:#fff4e1
    style BUFINIT fill:#f0e1ff
    style OPTINIT fill:#ffe1e1
```

**Sources:** [online/configs/dqn.gin:1-36](), [online/configs/quantile.gin:1-32](), [online/configs/c51.gin:1-38](), [online/configs/rem.gin:1-34](), [batch_rl/multi_head/quantile_agent.py:37-115]()

---

## Configuration File Comparison

### Online Training Configurations

| Parameter | DQN | C51 | Quantile | REM |
|-----------|-----|-----|----------|-----|
| **Agent Type** | `DQNAgent` | `RainbowAgent` | `QuantileAgent` | `MultiNetworkDQNAgent` |
| **Optimizer** | RMSProp | Adam | Adam | Adam |
| **Learning Rate** | 0.00025 | 0.00025 | 0.00005 | 0.00005 |
| **Replay Buffer** | Standard | Prioritized | Standard/Prioritized | Standard |
| **Distributional** | No | Yes (51 atoms) | Yes (200 quantiles) | No |
| **Ensemble** | No | No | No | Yes (4 networks) |
| **Transform Strategy** | N/A | N/A | N/A | STOCHASTIC |
| **Epsilon Train** | 0.01 | 0.01 | 0.01 | 0.01 |
| **Target Update Period** | 8000 | 8000 | 8000 | 8000 |

**Sources:** [online/configs/dqn.gin:8-35](), [online/configs/c51.gin:10-37](), [online/configs/quantile.gin:7-31](), [online/configs/rem.gin:7-33]()

---

## Agent-Specific Configuration Mapping

```mermaid
graph LR
    subgraph "Configuration Files"
        DQNCFG["dqn.gin"]
        C51CFG["c51.gin"]
        QCFG["quantile.gin"]
        REMCFG["rem.gin"]
    end
    
    subgraph "Agent Classes"
        DQNCFG -->|configures| DQNAG["DQNAgent<br/>dopamine.agents.dqn.dqn_agent"]
        C51CFG -->|configures| C51AG["RainbowAgent<br/>dopamine.agents.rainbow.rainbow_agent"]
        QCFG -->|configures| QAG["QuantileAgent<br/>batch_rl.multi_head.quantile_agent"]
        REMCFG -->|configures| REMAG["MultiNetworkDQNAgent<br/>batch_rl.multi_head.multi_network_dqn_agent"]
    end
    
    subgraph "Network Architectures"
        DQNAG -->|uses| DQNNET["NatureDQNNetwork"]
        C51AG -->|uses| C51NET["RainbowNetwork"]
        QAG -->|uses| QNET["QuantileNetwork"]
        REMAG -->|uses| REMNET["MulitNetworkQNetwork"]
    end
    
    subgraph "Optimizers"
        DQNAG -->|uses| RMSPROP["RMSPropOptimizer<br/>lr=0.00025"]
        C51AG -->|uses| ADAM1["AdamOptimizer<br/>lr=0.00025"]
        QAG -->|uses| ADAM2["AdamOptimizer<br/>lr=0.00005"]
        REMAG -->|uses| ADAM3["AdamOptimizer<br/>lr=0.00005"]
    end
    
    style DQNCFG fill:#f0f0f0
    style C51CFG fill:#f0f0f0
    style QCFG fill:#f0f0f0
    style REMCFG fill:#f0f0f0
```

**Sources:** [online/configs/dqn.gin:1-36](), [online/configs/c51.gin:1-38](), [online/configs/quantile.gin:1-32](), [online/configs/rem.gin:1-34]()

---

## Standard Hyperparameter Values

### Training Schedule

All online configurations use consistent training schedules:

- **Total iterations:** 200
- **Training steps per iteration:** 250,000 (agent steps)
- **Evaluation steps per iteration:** 125,000 (agent steps)
- **Total training steps:** 50M (200 × 250,000)
- **Maximum episode length:** 27,000 steps

### Exploration Parameters

All online configurations use consistent ε-greedy exploration:

- **Training epsilon (final):** 0.01
- **Evaluation epsilon:** 0.001
- **Epsilon decay period:** 250,000 steps

### Update Frequencies

All online configurations use consistent update frequencies:

- **Agent update period:** 4 steps
- **Target network update period:** 8,000 steps
- **Minimum replay history:** 20,000 transitions

### Replay Buffer

All online configurations use consistent buffer parameters:

- **Capacity:** 1,000,000 transitions
- **Batch size:** 32 transitions

**Sources:** [online/configs/dqn.gin:8-35](), [online/configs/c51.gin:10-37](), [online/configs/quantile.gin:7-31](), [online/configs/rem.gin:7-33]()

---

## Configuration Patterns by Pipeline

### Baseline/Data Collection Configurations

Located in `baselines/configs/`, these configurations are used with logged agents to collect the DQN Replay Dataset:

- Use `LoggedDQNAgent` or `LoggedQuantileAgent`
- Configure `OutOfGraphLoggedReplayBuffer` or `OutOfGraphLoggedPrioritizedReplayBuffer`
- Include buffer serialization parameters for periodic saving
- Often train for longer durations (e.g., 200M steps for dataset collection)

### Fixed Replay/Offline Training Configurations

Located in `fixed_replay/configs/`, these configurations train agents on pre-collected datasets:

- Use `FixedReplayDQNAgent`, `FixedReplayRainbowAgent`, or other fixed-replay variants
- Configure `WrappedFixedReplayBuffer` with dataset paths
- Disable environment interaction (no epsilon-greedy exploration)
- May use different learning rates or update schedules for batch RL

### Online Training Configurations

Located in `online/configs/`, these configurations perform standard online RL:

- Use standard Dopamine agents (`DQNAgent`, `RainbowAgent`) or multi-head variants
- Configure `WrappedReplayBuffer` or `WrappedPrioritizedReplayBuffer`
- Enable environment interaction with ε-greedy exploration
- Use standard DQN/Rainbow hyperparameters from literature

**Sources:** Repository structure, Diagram 1 and 4 from system architecture

---

## Configuration File Loading

Configuration files are loaded by the training scripts using Gin's parsing functionality:

1. **Command-line specification:**
   ```bash
   python -um fixed_replay.train \
     --gin_files=fixed_replay/configs/dqn.gin \
     --base_dir=/tmp/experiments
   ```

2. **Multiple file support:**
   ```bash
   python -um online.train \
     --gin_files=online/configs/quantile.gin \
     --gin_files=custom_overrides.gin \
     --base_dir=/tmp/experiments
   ```

3. **Parameter overrides:**
   ```bash
   python -um online.train \
     --gin_files=online/configs/dqn.gin \
     --gin_bindings='DQNAgent.gamma=0.95' \
     --gin_bindings='atari_lib.create_atari_environment.game_name="Breakout"'
   ```

Configuration files are processed in order, with later files overriding earlier values. Command-line `--gin_bindings` take precedence over all files.

**Sources:** [online/configs/dqn.gin:1-36](), [online/configs/quantile.gin:1-32]()

---

# Page: Creating Custom Configurations

# Creating Custom Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/fixed_replay/train.py](batch_rl/fixed_replay/train.py)
- [batch_rl/tests/atari_init_test.py](batch_rl/tests/atari_init_test.py)
- [online/configs/c51.gin](online/configs/c51.gin)
- [online/configs/dqn.gin](online/configs/dqn.gin)
- [online/configs/rem.gin](online/configs/rem.gin)

</details>



## Purpose and Scope

This guide explains how to create and modify Gin configuration files for custom experiments in the batch_rl framework. It covers the structure of `.gin` files, how to override parameters, and best practices for configuration management.

For a complete reference of existing configuration files and their parameters, see [Configuration Files Reference](#8.1). For general information about the configuration system architecture, see [Configuration System](#8).

---

## Gin Configuration Flow

The following diagram illustrates how Gin configurations flow through the system from file specification to agent instantiation:

**Configuration Loading Pipeline**

```mermaid
graph TB
    CLI["Command Line Arguments<br/>--gin_files<br/>--gin_bindings"]
    
    CLI -->|passed to| LOAD["load_gin_configs()<br/>dopamine.discrete_domains.run_experiment"]
    
    LOAD -->|parses| GINFILE["Gin Configuration Files<br/>.gin files"]
    LOAD -->|parses| GINBIND["Gin Bindings<br/>key=value strings"]
    
    GINBIND -->|overrides| GINFILE
    
    GINFILE -->|configures| COMP["Configurable Components"]
    
    subgraph "Configurable Components"
        AGENT["Agent Classes<br/>DQNAgent<br/>RainbowAgent<br/>MultiNetworkDQNAgent"]
        ENV["Environment Creation<br/>atari_lib.create_atari_environment"]
        RUNNER["Runner Parameters<br/>Runner.num_iterations<br/>Runner.training_steps"]
        BUFFER["Replay Buffer<br/>WrappedReplayBuffer<br/>WrappedPrioritizedReplayBuffer"]
        OPT["Optimizer<br/>tf.train.RMSPropOptimizer<br/>tf.train.AdamOptimizer"]
    end
    
    COMP -->|instantiated by| FACTORY["create_agent() factory function<br/>train.py"]
    FACTORY -->|creates| RUNTIME["Runtime Objects"]
```

**Sources:** [batch_rl/fixed_replay/train.py:83](), [online/configs/dqn.gin](), [online/configs/c51.gin](), [online/configs/rem.gin]()

---

## Configuration File Structure

A Gin configuration file consists of three main sections:

**Anatomy of a Gin Configuration File**

```mermaid
graph TB
    GINFILE["myconfig.gin"]
    
    GINFILE --> IMP["Import Section"]
    GINFILE --> AGENT["Agent Configuration"]
    GINFILE --> ENV["Environment Configuration"]
    GINFILE --> TRAIN["Training Configuration"]
    
    IMP --> IMP1["import dopamine.discrete_domains.atari_lib"]
    IMP --> IMP2["import dopamine.agents.dqn.dqn_agent"]
    IMP --> IMP3["import gin.tf.external_configurables"]
    
    AGENT --> AGENT1["DQNAgent.gamma = 0.99"]
    AGENT --> AGENT2["DQNAgent.epsilon_train = 0.01"]
    AGENT --> AGENT3["DQNAgent.optimizer = @tf.train.RMSPropOptimizer()"]
    
    ENV --> ENV1["atari_lib.create_atari_environment.game_name = 'Pong'"]
    ENV --> ENV2["atari_lib.create_atari_environment.sticky_actions = True"]
    
    TRAIN --> TRAIN1["Runner.num_iterations = 200"]
    TRAIN --> TRAIN2["WrappedReplayBuffer.replay_capacity = 1000000"]
```

**Sources:** [online/configs/dqn.gin](), [online/configs/c51.gin](), [online/configs/rem.gin]()

### Import Statements

Import statements make Python modules available to Gin's configuration system. These should appear at the top of the file:

```python
import dopamine.discrete_domains.atari_lib
import dopamine.agents.dqn.dqn_agent
import dopamine.replay_memory.circular_replay_buffer
import gin.tf.external_configurables
```

The `gin.tf.external_configurables` import is required to configure TensorFlow components like optimizers.

**Sources:** [online/configs/dqn.gin:1-6]()

### Parameter Bindings

Parameters use dot notation to bind values to configurable class attributes or function parameters:

```
ClassName.parameter_name = value
module.function_name.parameter_name = value
```

**Sources:** [online/configs/dqn.gin:8-23]()

### Scoped Configurables

The `@` symbol creates scoped references to configurable objects, allowing composition:

```python
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()

tf.train.RMSPropOptimizer.learning_rate = 0.00025
tf.train.RMSPropOptimizer.decay = 0.95
```

**Sources:** [online/configs/dqn.gin:17-23]()

---

## Common Configuration Parameters

The following table lists frequently customized parameters organized by component:

### Agent Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `DQNAgent.gamma` | float | Discount factor | `0.99` |
| `DQNAgent.update_horizon` | int | N-step return horizon | `1` |
| `DQNAgent.min_replay_history` | int | Steps before training starts | `20000` |
| `DQNAgent.update_period` | int | Steps between updates | `4` |
| `DQNAgent.target_update_period` | int | Steps between target network updates | `8000` |
| `DQNAgent.epsilon_train` | float | Exploration rate during training | `0.01` |
| `DQNAgent.epsilon_eval` | float | Exploration rate during evaluation | `0.001` |
| `DQNAgent.epsilon_decay_period` | int | Steps over which epsilon decays | `250000` |
| `DQNAgent.tf_device` | string | TensorFlow device placement | `'/gpu:0'` or `'/cpu:*'` |

**Sources:** [online/configs/dqn.gin:8-16]()

### Multi-Network Agent Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `MultiNetworkDQNAgent.num_networks` | int | Number of Q-networks in ensemble | `4` |
| `MultiNetworkDQNAgent.transform_strategy` | string | Combination strategy | `'STOCHASTIC'` or `'IDENTITY'` |
| `MultiNetworkDQNAgent.use_deep_exploration` | bool | Enable exploration bonus | `True` |

**Sources:** [online/configs/rem.gin:16-18]()

### Environment Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `atari_lib.create_atari_environment.game_name` | string | Atari game to run | `'Pong'`, `'Breakout'` |
| `atari_lib.create_atari_environment.sticky_actions` | bool | Enable sticky actions | `True` |

**Sources:** [online/configs/dqn.gin:25-27]()

### Runner Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `Runner.num_iterations` | int | Number of training iterations | `200` |
| `Runner.training_steps` | int | Steps per training iteration | `250000` |
| `Runner.evaluation_steps` | int | Steps per evaluation iteration | `125000` |
| `Runner.max_steps_per_episode` | int | Maximum episode length | `27000` |

**Sources:** [online/configs/dqn.gin:29-32]()

### Replay Buffer Parameters

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `WrappedReplayBuffer.replay_capacity` | int | Maximum buffer size | `1000000` |
| `WrappedReplayBuffer.batch_size` | int | Batch size for training | `32` |

**Sources:** [online/configs/dqn.gin:34-35]()

### Optimizer Parameters

| Parameter | Type | Description | Example Value (RMSProp) | Example Value (Adam) |
|-----------|------|-------------|------------------------|---------------------|
| Learning rate | float | Step size | `0.00025` | `0.00025` |
| Epsilon | float | Numerical stability | `0.00001` | `0.0003125` |
| Decay | float | RMSProp decay rate | `0.95` | N/A |
| Momentum | float | RMSProp momentum | `0.0` | N/A |

**Sources:** [online/configs/dqn.gin:19-23](), [online/configs/c51.gin:24-25]()

---

## Creating a Custom Configuration File

### Step 1: Choose a Base Configuration

Start by identifying which existing configuration file is closest to your needs:

- `dqn.gin` - Standard DQN with RMSProp optimizer
- `c51.gin` - Categorical DQN (C51) with distributional RL
- `rem.gin` - Random Ensemble Mixture with multiple networks
- `quantile.gin` - Quantile Regression DQN

**Sources:** [online/configs/dqn.gin](), [online/configs/c51.gin](), [online/configs/rem.gin]()

### Step 2: Create Your Configuration File

Create a new `.gin` file in the appropriate directory:

- `batch_rl/baselines/configs/` - For data collection experiments
- `batch_rl/fixed_replay/configs/` - For offline training experiments
- `batch_rl/online/configs/` - For online training experiments

### Step 3: Add Required Imports

Include all necessary imports for the components you'll configure:

```python
import dopamine.discrete_domains.atari_lib
import dopamine.discrete_domains.run_experiment
import dopamine.agents.dqn.dqn_agent
import dopamine.replay_memory.circular_replay_buffer
import gin.tf.external_configurables
```

For multi-head agents, add:
```python
import batch_rl.multi_head.multi_network_dqn_agent
```

For fixed replay agents, add:
```python
import batch_rl.fixed_replay.agents.dqn_agent
```

**Sources:** [online/configs/dqn.gin:1-6](), [online/configs/rem.gin:1-5]()

### Step 4: Configure Parameters

Set parameters according to your experimental requirements. Here's an example custom configuration:

```python
# Custom DQN configuration for fast prototyping
import dopamine.discrete_domains.atari_lib
import dopamine.agents.dqn.dqn_agent
import dopamine.replay_memory.circular_replay_buffer
import gin.tf.external_configurables

# Agent hyperparameters
DQNAgent.gamma = 0.99
DQNAgent.update_horizon = 3  # Custom: 3-step returns
DQNAgent.min_replay_history = 5000  # Custom: reduced for faster start
DQNAgent.update_period = 4
DQNAgent.target_update_period = 2000  # Custom: more frequent updates
DQNAgent.epsilon_train = 0.05  # Custom: more exploration
DQNAgent.epsilon_eval = 0.001
DQNAgent.epsilon_decay_period = 100000  # Custom: faster decay
DQNAgent.tf_device = '/gpu:0'
DQNAgent.optimizer = @tf.train.AdamOptimizer()  # Custom: using Adam

# Optimizer configuration
tf.train.AdamOptimizer.learning_rate = 0.0001  # Custom: higher learning rate
tf.train.AdamOptimizer.epsilon = 0.00003125

# Environment
atari_lib.create_atari_environment.game_name = 'Breakout'  # Custom game
atari_lib.create_atari_environment.sticky_actions = True

# Training schedule
Runner.num_iterations = 50  # Custom: shorter training
Runner.training_steps = 100000  # Custom: fewer steps per iteration
Runner.evaluation_steps = 50000
Runner.max_steps_per_episode = 27000

# Replay buffer
WrappedReplayBuffer.replay_capacity = 500000  # Custom: smaller buffer
WrappedReplayBuffer.batch_size = 64  # Custom: larger batches
```

**Sources:** [online/configs/dqn.gin](), [online/configs/c51.gin](), [online/configs/rem.gin]()

---

## Command-Line Parameter Overrides

The `--gin_bindings` flag allows overriding any configuration parameter at runtime without modifying the configuration file.

**Parameter Override Flow**

```mermaid
graph LR
    FILE["Configuration File<br/>myconfig.gin<br/>Runner.num_iterations = 200"]
    
    BINDING["Command Line Override<br/>--gin_bindings<br/>'Runner.num_iterations=10'"]
    
    FILE -->|base values| MERGE["Gin Configuration Merger"]
    BINDING -->|override values| MERGE
    
    MERGE -->|final values| RUNTIME["Runtime Configuration<br/>Runner.num_iterations = 10"]
```

**Sources:** [batch_rl/fixed_replay/train.py:83](), [batch_rl/tests/atari_init_test.py:40-42]()

### Single Override

Override a single parameter:

```bash
python -m batch_rl.fixed_replay.train \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin' \
  --gin_bindings='Runner.num_iterations=50'
```

### Multiple Overrides

Pass multiple `--gin_bindings` flags:

```bash
python -m batch_rl.fixed_replay.train \
  --gin_files='batch_rl/fixed_replay/configs/dqn.gin' \
  --gin_bindings='Runner.num_iterations=50' \
  --gin_bindings='DQNAgent.epsilon_train=0.1' \
  --gin_bindings='WrappedReplayBuffer.batch_size=64'
```

**Sources:** [batch_rl/tests/atari_init_test.py:40-42]()

### String Values

Use quotes carefully for string values:

```bash
--gin_bindings="atari_lib.create_atari_environment.game_name='Breakout'"
```

### Nested Configuration

Override nested configurables:

```bash
--gin_bindings='DQNAgent.optimizer=@tf.train.AdamOptimizer()' \
--gin_bindings='tf.train.AdamOptimizer.learning_rate=0.0001'
```

**Sources:** [online/configs/dqn.gin:17-23]()

---

## Configuration Composition

Multiple configuration files can be combined to create modular, reusable configurations.

**Configuration Composition Pattern**

```mermaid
graph TB
    BASE["base_agent.gin<br/>Common agent parameters"]
    ENV["environment.gin<br/>Game and environment settings"]
    TRAIN["training_schedule.gin<br/>Iteration and step counts"]
    
    BASE -->|combined with| MERGED["Merged Configuration"]
    ENV -->|combined with| MERGED
    TRAIN -->|combined with| MERGED
    
    MERGED -->|loaded by| RUNTIME["Runtime System"]
```

### Multiple Gin Files

Specify multiple files in order (later files override earlier ones):

```bash
python -m batch_rl.fixed_replay.train \
  --gin_files='configs/base_dqn.gin' \
  --gin_files='configs/breakout_env.gin' \
  --gin_files='configs/fast_training.gin'
```

### Base Configuration Pattern

Create a base configuration with common settings:

**`configs/base_dqn.gin`:**
```python
import dopamine.agents.dqn.dqn_agent
import gin.tf.external_configurables

# Common DQN settings
DQNAgent.gamma = 0.99
DQNAgent.update_horizon = 1
DQNAgent.update_period = 4
DQNAgent.target_update_period = 8000
DQNAgent.tf_device = '/gpu:0'
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()

tf.train.RMSPropOptimizer.learning_rate = 0.00025
tf.train.RMSPropOptimizer.decay = 0.95
tf.train.RMSPropOptimizer.momentum = 0.0
tf.train.RMSPropOptimizer.epsilon = 0.00001
tf.train.RMSPropOptimizer.centered = True
```

**`configs/pong_env.gin`:**
```python
import dopamine.discrete_domains.atari_lib

atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

**`configs/quick_test.gin`:**
```python
import dopamine.discrete_domains.run_experiment

# Quick testing configuration
Runner.num_iterations = 5
Runner.training_steps = 10000
Runner.evaluation_steps = 5000
WrappedReplayBuffer.replay_capacity = 100000
```

Then combine them:

```bash
python -m batch_rl.fixed_replay.train \
  --gin_files='configs/base_dqn.gin' \
  --gin_files='configs/pong_env.gin' \
  --gin_files='configs/quick_test.gin'
```

**Sources:** [batch_rl/fixed_replay/train.py:83](), [online/configs/dqn.gin]()

---

## Agent-Specific Configuration

Different agent types require specific imports and parameters.

**Agent Configuration Requirements**

```mermaid
graph TB
    AGENT["Agent Type Selection"]
    
    AGENT -->|"--agent_name=dqn"| DQN["DQN Configuration"]
    AGENT -->|"--agent_name=c51"| C51["C51/Rainbow Configuration"]
    AGENT -->|"--agent_name=quantile"| QUANT["Quantile Configuration"]
    AGENT -->|"--agent_name=multi_head_dqn"| MH["MultiHead Configuration"]
    
    DQN --> DQNREQ["Requires:<br/>dopamine.agents.dqn.dqn_agent<br/>circular_replay_buffer"]
    
    C51 --> C51REQ["Requires:<br/>dopamine.agents.rainbow.rainbow_agent<br/>prioritized_replay_buffer<br/>RainbowAgent.num_atoms<br/>RainbowAgent.vmax"]
    
    QUANT --> QUANTREQ["Requires:<br/>batch_rl.quantile_agent<br/>QuantileAgent.kappa"]
    
    MH --> MHREQ["Requires:<br/>batch_rl.multi_head_dqn_agent<br/>MultiHeadDQNAgent.num_heads<br/>MultiHeadDQNAgent.transform_strategy"]
```

**Sources:** [batch_rl/fixed_replay/train.py:63-72]()

### DQN Configuration

```python
import dopamine.agents.dqn.dqn_agent
import dopamine.replay_memory.circular_replay_buffer

DQNAgent.gamma = 0.99
DQNAgent.optimizer = @tf.train.RMSPropOptimizer()
# ... other DQN parameters

WrappedReplayBuffer.replay_capacity = 1000000
WrappedReplayBuffer.batch_size = 32
```

**Sources:** [online/configs/dqn.gin]()

### C51/Rainbow Configuration

```python
import dopamine.agents.rainbow.rainbow_agent
import dopamine.replay_memory.prioritized_replay_buffer

RainbowAgent.num_atoms = 51  # Required for distributional RL
RainbowAgent.vmax = 10.  # Required for distributional RL
RainbowAgent.gamma = 0.99
RainbowAgent.replay_scheme = 'uniform'
RainbowAgent.optimizer = @tf.train.AdamOptimizer()
# ... other Rainbow parameters

WrappedPrioritizedReplayBuffer.replay_capacity = 1000000
WrappedPrioritizedReplayBuffer.batch_size = 32
```

**Sources:** [online/configs/c51.gin:10-37]()

### Multi-Network (REM) Configuration

```python
import batch_rl.multi_head.multi_network_dqn_agent
import dopamine.replay_memory.circular_replay_buffer

MultiNetworkDQNAgent.num_networks = 4  # Required for ensemble
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'  # Required
MultiNetworkDQNAgent.use_deep_exploration = True
MultiNetworkDQNAgent.gamma = 0.99
MultiNetworkDQNAgent.optimizer = @tf.train.AdamOptimizer()
# ... other parameters

WrappedReplayBuffer.replay_capacity = 1000000
WrappedReplayBuffer.batch_size = 32
```

**Sources:** [online/configs/rem.gin]()

---

## Fixed Replay Specific Configuration

For batch RL experiments using pre-collected datasets, additional parameters are required.

### Fixed Replay Buffer Configuration

```python
import batch_rl.fixed_replay.agents.dqn_agent

# Standard agent parameters
FixedReplayDQNAgent.gamma = 0.99
FixedReplayDQNAgent.update_horizon = 1
# ... other parameters

# Fixed replay specific - set via command line
# --replay_dir='/path/to/replay_logs'
# --init_checkpoint_dir='/path/to/initial_checkpoint'  # Optional
```

The `--replay_dir` flag is required and should point to a directory containing `replay_logs/` subdirectory with the pre-collected dataset.

**Sources:** [batch_rl/fixed_replay/train.py:42-45](), [batch_rl/fixed_replay/train.py:84]()

### Fixed Replay Runner Configuration

```python
import batch_rl.fixed_replay.run_experiment

# These are used for evaluation only, not data collection
Runner.num_iterations = 200
Runner.training_steps = 250000  # Number of gradient updates
Runner.evaluation_steps = 125000  # Evaluation frequency
```

Note: In fixed replay mode, `training_steps` refers to the number of gradient updates (batch samples from the fixed dataset), not environment interaction steps.

**Sources:** [batch_rl/fixed_replay/train.py:87-88]()

---

## Testing Custom Configurations

Before running full experiments, validate your configuration:

### Minimal Test Configuration

Create a test configuration that runs briefly:

```python
# test_config.gin
import dopamine.agents.dqn.dqn_agent
import dopamine.discrete_domains.atari_lib
import dopamine.replay_memory.circular_replay_buffer

# Inherit from base config...
DQNAgent.gamma = 0.99
# ... other parameters

# Override for testing
Runner.num_iterations = 1  # Just one iteration
Runner.training_steps = 1000  # Minimal training
Runner.evaluation_steps = 500  # Minimal evaluation
WrappedReplayBuffer.replay_capacity = 10000  # Small buffer to save memory
WrappedReplayBuffer.batch_size = 32
```

**Sources:** [batch_rl/tests/atari_init_test.py:39-42]()

### Dry Run Command

Test configuration loading without running the full experiment:

```bash
python -m batch_rl.fixed_replay.train \
  --gin_files='my_custom_config.gin' \
  --gin_bindings='Runner.num_iterations=0' \
  --base_dir='/tmp/test_run'
```

Setting `Runner.num_iterations=0` prevents the runner from executing, but still validates configuration loading and agent initialization.

**Sources:** [batch_rl/tests/atari_init_test.py:41]()

---

## Best Practices

### Organization

| Practice | Description | Example |
|----------|-------------|---------|
| **Modular files** | Separate concerns into different files | `base_agent.gin`, `environment.gin`, `schedule.gin` |
| **Descriptive names** | Use clear, descriptive file names | `dqn_fast_exploration.gin` not `config1.gin` |
| **Version control** | Track configuration changes | Commit `.gin` files with code changes |
| **Comments** | Document non-obvious parameter choices | `# Using 3-step returns for better credit assignment` |

### Parameter Selection

| Practice | Description | Rationale |
|----------|-------------|-----------|
| **Start from baselines** | Begin with proven configurations | Reduces debugging time |
| **Change one thing** | Modify single parameters at a time | Isolates effects of changes |
| **Document deviations** | Note why you deviated from defaults | Aids future debugging |
| **Log configurations** | Save active config with experiment results | Ensures reproducibility |

### Performance Optimization

| Practice | Description | When to Use |
|----------|-------------|-------------|
| **Reduce buffer size** | Lower `replay_capacity` for testing | Limited memory environments |
| **Increase batch size** | Larger `batch_size` for GPUs | When GPU memory allows |
| **Adjust update periods** | Lower `update_period` for faster training | When samples are cheap |
| **Device placement** | Use `tf_device='/cpu:*'` when needed | No GPU available |

**Sources:** [online/configs/dqn.gin](), [batch_rl/tests/atari_init_test.py]()

### Common Pitfalls

| Pitfall | Problem | Solution |
|---------|---------|----------|
| **Missing imports** | Gin can't find configurable | Add required import statement |
| **Typos in parameters** | Silent failure, uses defaults | Verify parameter names exactly |
| **Wrong buffer type** | C51 needs prioritized buffer | Match buffer to agent requirements |
| **String quoting** | Parameter parsing errors | Use proper quote nesting: `"param='value'"` |
| **Override order** | Later gin files override earlier ones | Be aware of file order |

---

## Configuration Validation

After creating a custom configuration, validate it systematically:

**Configuration Validation Workflow**

```mermaid
graph TB
    CREATE["Create Custom Config"]
    
    CREATE --> SYNTAX["Syntax Check:<br/>No Python import errors"]
    SYNTAX --> PARAMS["Parameter Check:<br/>All required parameters set"]
    PARAMS --> DRY["Dry Run:<br/>num_iterations=0"]
    DRY --> SHORT["Short Run:<br/>1-2 iterations"]
    SHORT --> FULL["Full Experiment"]
    
    SYNTAX -->|error| FIX1["Fix import statements"]
    PARAMS -->|error| FIX2["Add missing parameters"]
    DRY -->|error| FIX3["Check agent/buffer compatibility"]
    SHORT -->|error| FIX4["Verify hyperparameter ranges"]
    
    FIX1 --> SYNTAX
    FIX2 --> PARAMS
    FIX3 --> DRY
    FIX4 --> SHORT
```

**Sources:** [batch_rl/tests/atari_init_test.py](), [batch_rl/fixed_replay/train.py]()

---

## Example: Complete Custom Configuration

Here's a complete example of a custom configuration for rapid prototyping with REM:

**`custom_rem_prototype.gin`:**

```python
# Custom REM configuration for fast prototyping
# Based on standard REM but optimized for quick iteration

import dopamine.discrete_domains.atari_lib
import dopamine.discrete_domains.run_experiment
import dopamine.replay_memory.circular_replay_buffer
import batch_rl.multi_head.multi_network_dqn_agent
import gin.tf.external_configurables

# REM ensemble configuration
MultiNetworkDQNAgent.num_networks = 2  # Reduced for faster training
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.use_deep_exploration = False  # Disabled for simplicity
MultiNetworkDQNAgent.gamma = 0.99
MultiNetworkDQNAgent.update_horizon = 1
MultiNetworkDQNAgent.min_replay_history = 5000  # Start training earlier
MultiNetworkDQNAgent.update_period = 4
MultiNetworkDQNAgent.target_update_period = 4000  # More frequent updates
MultiNetworkDQNAgent.epsilon_train = 0.05  # More exploration
MultiNetworkDQNAgent.epsilon_eval = 0.001
MultiNetworkDQNAgent.epsilon_decay_period = 50000  # Faster decay
MultiNetworkDQNAgent.tf_device = '/gpu:0'
MultiNetworkDQNAgent.optimizer = @tf.train.AdamOptimizer()

# Adam optimizer (better for prototyping)
tf.train.AdamOptimizer.learning_rate = 0.0001
tf.train.AdamOptimizer.epsilon = 0.00003125

# Environment setup
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True

# Short training schedule for prototyping
Runner.num_iterations = 20  # Much shorter than default 200
Runner.training_steps = 50000  # Half of standard
Runner.evaluation_steps = 25000
Runner.max_steps_per_episode = 27000

# Smaller buffer to save memory
WrappedReplayBuffer.replay_capacity = 250000  # Quarter of standard size
WrappedReplayBuffer.batch_size = 32
```

**Usage:**

```bash
# Run with custom configuration
python -m batch_rl.online.train \
  --gin_files='custom_rem_prototype.gin' \
  --base_dir='/tmp/rem_prototype_experiments'

# Override for even faster testing
python -m batch_rl.online.train \
  --gin_files='custom_rem_prototype.gin' \
  --gin_bindings='Runner.num_iterations=5' \
  --gin_bindings='MultiNetworkDQNAgent.num_networks=2' \
  --base_dir='/tmp/quick_test'
```

**Sources:** [online/configs/rem.gin](), [online/configs/dqn.gin](), [batch_rl/fixed_replay/train.py]()

---

This guide provides the foundation for creating custom configurations. Experiment with different parameter combinations while maintaining reproducibility through version-controlled configuration files and comprehensive documentation of your choices.

---

# Page: Testing and Validation

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [batch_rl/tests/atari_init_test.py](batch_rl/tests/atari_init_test.py)
- [batch_rl/tests/fixed_replay_runner_test.py](batch_rl/tests/fixed_replay_runner_test.py)

</details>



## Purpose and Scope

This document describes the testing infrastructure and validation procedures for the batch_rl repository. It covers running automated tests, validating system components, and debugging common issues during installation and execution.

For information about configuring experiments, see [Configuration System](#8). For information about the execution pipelines being tested, see [Core Systems Architecture](#3).

---

## Test Infrastructure Overview

The batch_rl repository uses TensorFlow's testing framework (`tf.test.TestCase`) to validate system components. Tests are located in the `batch_rl/tests/` directory and verify:

- Environment initialization and ROM compatibility
- Agent creation and configuration
- Runner execution pipelines
- File I/O operations (checkpoints, logs, replay data)

### Test Framework Architecture

```mermaid
graph TB
    subgraph "Test Base Infrastructure"
        TFTest["tf.test.TestCase<br/>TensorFlow test base class"]
    end
    
    subgraph "Test Classes"
        AtariTest["AtariInitTest<br/>tests/atari_init_test.py"]
        FRTest["FixedReplayRunnerIntegrationTest<br/>tests/fixed_replay_runner_test.py"]
        
        TFTest -->|"extends"| AtariTest
        TFTest -->|"extends"| FRTest
    end
    
    subgraph "Test Setup"
        AtariTest -->|"setUp()"| AtariSetup["Configure FLAGS<br/>Set base_dir<br/>Set gin_files<br/>Set gin_bindings"]
        FRTest -->|"setUp()"| FRSetup["Configure FLAGS<br/>Set base_dir<br/>Create checkpoint/log dirs"]
    end
    
    subgraph "Test Execution"
        AtariSetup -->|"test_atari_init()"| TrainMain["train.main([])"]
        FRSetup -->|"testIntegrationFixedReplayREM()"| FRTrainMain["fixed_replay.train.main([])"]
        
        TrainMain -->|"cleanup"| Cleanup1["shutil.rmtree(base_dir)"]
        FRTrainMain -->|"verifyFilesCreated()"| Verify["Check checkpoints<br/>Check logs"]
        Verify -->|"cleanup"| Cleanup2["shutil.rmtree(base_dir)"]
    end
    
    subgraph "System Under Test"
        TrainMain -.->|"invokes"| BaseTrain["baselines/train.py<br/>create_agent()<br/>create_runner()"]
        FRTrainMain -.->|"invokes"| FRTrain["fixed_replay/train.py<br/>create_agent()<br/>create_runner()"]
    end
```

**Sources:** [batch_rl/tests/atari_init_test.py:1-54](), [batch_rl/tests/fixed_replay_runner_test.py:1-85]()

---

## Available Tests

### Atari Initialization Test

The `AtariInitTest` validates that the system can properly initialize an Atari environment and create a DQN agent without runtime errors.

| Test Component | Configuration | Purpose |
|----------------|---------------|---------|
| **Test Class** | `AtariInitTest` | Validates baseline agent initialization |
| **Configuration File** | `batch_rl/baselines/configs/dqn.gin` | Standard DQN configuration |
| **Key Bindings** | `Runner.num_iterations=0` | Prevents actual training execution |
| | `WrappedReplayBuffer.replay_capacity=100` | Reduces memory requirements |
| **Execution** | `train.main([])` | Invokes baseline training entry point |

**Test Implementation:**
```
Location: batch_rl/tests/atari_init_test.py:46-49
Method: test_atari_init()
Validates: Agent initialization completes without errors
```

This test uses minimal configuration to verify the core initialization path works correctly. By setting `num_iterations=0`, it skips the training loop and only validates that:
- Gin configuration parsing succeeds
- Atari environment can be created
- Agent instantiation completes
- Replay buffer allocation succeeds

**Sources:** [batch_rl/tests/atari_init_test.py:31-49]()

### Fixed Replay Runner Integration Test

The `FixedReplayRunnerIntegrationTest` performs end-to-end validation of the offline training pipeline with the REM agent.

| Test Component | Configuration | Purpose |
|----------------|---------------|---------|
| **Test Class** | `FixedReplayRunnerIntegrationTest` | Validates fixed replay training |
| **Configuration File** | `batch_rl/fixed_replay/configs/rem.gin` | REM agent configuration |
| **Key Bindings** | `create_runner.schedule='continuous_train_and_eval'` | Run mode selection |
| | `FixedReplayRunner.training_steps=100` | Minimal training steps |
| | `FixedReplayRunner.evaluation_steps=10` | Minimal evaluation steps |
| | `FixedReplayRunner.num_iterations=1` | Single iteration |
| **Agent Type** | `multi_head_dqn` | REM uses multi-head architecture |

**Test Flow:**

```mermaid
graph LR
    subgraph "Test Setup Phase"
        SetupFlags["quickFixedReplayREMFlags()<br/>Configure gin_files, bindings<br/>Set agent_name"]
        SetupDirs["setUp()<br/>Create base_dir<br/>Define checkpoint_dir<br/>Define logging_dir"]
    end
    
    subgraph "Execution Phase"
        RunTrain["fixed_replay.train.main([])<br/>Load replay_dir<br/>Create FixedReplayBuffer<br/>Create MultiHeadDQNAgent<br/>Run FixedReplayRunner"]
    end
    
    subgraph "Verification Phase"
        CheckCkpt["Verify checkpoint files:<br/>ckpt.0<br/>checkpoint<br/>sentinel_checkpoint_complete.0"]
        CheckLogs["Verify log files:<br/>log_0"]
    end
    
    subgraph "Cleanup Phase"
        Remove["shutil.rmtree(base_dir)"]
    end
    
    SetupDirs --> SetupFlags
    SetupFlags --> RunTrain
    RunTrain --> CheckCkpt
    RunTrain --> CheckLogs
    CheckCkpt --> Remove
    CheckLogs --> Remove
```

**File Verification Logic:**
The test validates that the training process creates expected artifacts:
- **Checkpoint files:** [batch_rl/tests/fixed_replay_runner_test.py:61-68]()
  - `ckpt.0` - TensorFlow checkpoint data
  - `checkpoint` - Checkpoint metadata
  - `sentinel_checkpoint_complete.0` - Completion marker
- **Log files:** [batch_rl/tests/fixed_replay_runner_test.py:70]()
  - `log_0` - Training/evaluation statistics

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:32-82]()

---

## Running Tests

### Command-Line Execution

Tests can be executed using Python's test framework or TensorFlow's test runner:

```bash
# Run all tests
python -m pytest batch_rl/tests/

# Run specific test file
python -m tensorflow.test.main batch_rl/tests/atari_init_test.py

# Run with TensorFlow test command
python batch_rl/tests/atari_init_test.py
```

### Test Requirements

**For Atari Initialization Test:**
- Atari ROM files installed (see [Getting Started](#2))
- TensorFlow 1.x environment
- Dopamine framework

**For Fixed Replay Runner Test:**
- All requirements from Atari Initialization Test
- Pre-collected replay data directory
- Must set `FLAGS.replay_dir` to valid replay dataset

```bash
# Example: Run Fixed Replay test with replay data
python batch_rl/tests/fixed_replay_runner_test.py \
  --replay_dir=/path/to/replay/dataset/Pong/1
```

### Test Configuration via Flags

Both tests use `absl.flags.FLAGS` for configuration:

| Flag | Purpose | Set By |
|------|---------|--------|
| `base_dir` | Test output directory | `setUp()` - auto-generated timestamp path |
| `gin_files` | Configuration files | Test-specific (dqn.gin or rem.gin) |
| `gin_bindings` | Runtime parameter overrides | Test-specific constraints |
| `alsologtostderr` | Enable console logging | Set to `True` for test visibility |
| `replay_dir` | Path to replay dataset | User-provided (FixedReplay tests only) |
| `agent_name` | Agent type identifier | Test-specific (e.g., 'multi_head_dqn') |

**Sources:** [batch_rl/tests/atari_init_test.py:33-44](), [batch_rl/tests/fixed_replay_runner_test.py:37-56]()

---

## Validation Strategies

### Component Initialization Validation

The test suite validates that system components initialize correctly in isolation:

```mermaid
graph TB
    subgraph "Validation Chain"
        GinParse["Gin Configuration Parsing<br/>gin_files loaded<br/>gin_bindings applied"]
        EnvCreate["Environment Creation<br/>atari_lib.create_atari_environment()<br/>ROM loading<br/>Wrapper application"]
        AgentCreate["Agent Instantiation<br/>Network creation<br/>Optimizer setup<br/>Variable initialization"]
        BufferCreate["Replay Buffer Creation<br/>Memory allocation<br/>Data structure setup"]
        RunnerCreate["Runner Initialization<br/>Agent-environment binding<br/>Checkpoint restoration"]
    end
    
    GinParse --> EnvCreate
    EnvCreate --> AgentCreate
    AgentCreate --> BufferCreate
    BufferCreate --> RunnerCreate
    
    GinParse -.->|"Failure"| ConfigError["Configuration Error:<br/>Invalid parameters<br/>Missing bindings"]
    EnvCreate -.->|"Failure"| EnvError["Environment Error:<br/>Missing ROMs<br/>ALE initialization"]
    AgentCreate -.->|"Failure"| AgentError["Agent Error:<br/>Network build failure<br/>TensorFlow errors"]
    BufferCreate -.->|"Failure"| BufferError["Buffer Error:<br/>OOM<br/>Invalid capacity"]
```

### End-to-End Pipeline Validation

The `FixedReplayRunnerIntegrationTest` validates complete execution flow:

1. **Configuration Loading:** Gin files parse successfully
2. **Data Loading:** Fixed replay buffer loads from `replay_dir`
3. **Training Execution:** Agent performs training steps
4. **Checkpoint Persistence:** Checkpoint files written to disk
5. **Logging Persistence:** Training logs written to disk
6. **Cleanup:** Temporary directories removed

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:72-81]()

### File System Validation

The `verifyFilesCreated()` method validates output artifacts:

```mermaid
graph TB
    subgraph "Checkpoint Verification"
        CheckBase["os.path.exists(checkpoint_dir)"]
        CheckCkpt["os.path.exists('ckpt.0')"]
        CheckMeta["os.path.exists('checkpoint')"]
        CheckSent["os.path.exists('sentinel_checkpoint_complete.0')"]
        
        CheckBase --> CheckCkpt
        CheckBase --> CheckMeta
        CheckBase --> CheckSent
    end
    
    subgraph "Log Verification"
        CheckLogBase["os.path.exists(logging_dir)"]
        CheckLog0["os.path.exists('log_0')"]
        
        CheckLogBase --> CheckLog0
    end
    
    CheckCkpt -.->|"Assert"| Pass1["Checkpoint data exists"]
    CheckMeta -.->|"Assert"| Pass2["Metadata exists"]
    CheckSent -.->|"Assert"| Pass3["Completion marker exists"]
    CheckLog0 -.->|"Assert"| Pass4["Training log exists"]
```

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:58-70]()

---

## Common Issues and Debugging

### Missing Atari ROMs

**Symptom:** Tests fail with ALE initialization errors

**Solution:**
```bash
# Install ROMs using ale-py
pip install ale-py
ale-import-roms /path/to/ROMS/

# Or use AutoROM
pip install autorom[accept-rom-license]
```

See [Getting Started](#2) for detailed ROM installation instructions.

### Memory Issues

**Symptom:** OOM (Out of Memory) errors during test execution

**Configuration Fix:**
```python
# Reduce replay buffer capacity in test
FLAGS.gin_bindings = [
    'WrappedReplayBuffer.replay_capacity=100'
]
```

This is already implemented in [batch_rl/tests/atari_init_test.py:42]()

### Replay Directory Not Found

**Symptom:** FixedReplayRunnerTest fails with directory access errors

**Diagnosis:**
```python
# Test requires replay_dir flag
assert FLAGS.replay_dir is not None, 'Please provide a replay directory'
```

**Solution:**
```bash
# Provide valid replay directory
python batch_rl/tests/fixed_replay_runner_test.py \
  --replay_dir=/path/to/DQN/replay/dataset/GameName/1
```

**Sources:** [batch_rl/tests/fixed_replay_runner_test.py:74]()

### TensorFlow Compatibility Issues

**Symptom:** Import errors or deprecation warnings

**Validation:**
```python
import tensorflow.compat.v1 as tf
# All tests use TF 1.x compatibility mode
```

The repository requires TensorFlow 1.x API. Ensure you're using the compatibility interface.

### Temporary Directory Cleanup

**Expected Behavior:**
Tests create timestamped directories in `/tmp/batch_rl_tests/` and automatically clean them up after execution:

```python
# Automatic cleanup
shutil.rmtree(FLAGS.base_dir)
```

If tests fail mid-execution, manual cleanup may be required:
```bash
rm -rf /tmp/batch_rl_tests/
```

**Sources:** [batch_rl/tests/atari_init_test.py:35-37](), [batch_rl/tests/atari_init_test.py:49](), [batch_rl/tests/fixed_replay_runner_test.py:81]()

---

## Test Execution Patterns

### Minimal Configuration Pattern

Tests use minimal configurations to reduce execution time and resource requirements:

```mermaid
graph LR
    subgraph "Production Configuration"
        ProdIter["num_iterations=200"]
        ProdSteps["training_steps=250000"]
        ProdCap["replay_capacity=1000000"]
    end
    
    subgraph "Test Configuration"
        TestIter["num_iterations=0-1"]
        TestSteps["training_steps=100"]
        TestCap["replay_capacity=100"]
    end
    
    ProdIter -.->|"Reduced"| TestIter
    ProdSteps -.->|"Reduced"| TestSteps
    ProdCap -.->|"Reduced"| TestCap
```

This pattern ensures tests:
- Execute quickly (seconds instead of hours)
- Use minimal memory
- Validate initialization without full training

**Sources:** [batch_rl/tests/atari_init_test.py:40-42](), [batch_rl/tests/fixed_replay_runner_test.py:47-53]()

### Flag-Based Configuration Pattern

All tests follow the same configuration pattern:

```python
# 1. Set base output directory
FLAGS.base_dir = os.path.join('/tmp/batch_rl_tests', timestamp)

# 2. Specify gin configuration files
FLAGS.gin_files = ['path/to/config.gin']

# 3. Override specific parameters
FLAGS.gin_bindings = [
    'Parameter1=value1',
    'Parameter2=value2'
]

# 4. Enable logging
FLAGS.alsologtostderr = True
```

This pattern separates base configuration (gin files) from test-specific overrides (gin bindings), enabling reuse of production configurations with test-appropriate constraints.

**Sources:** [batch_rl/tests/atari_init_test.py:33-44](), [batch_rl/tests/fixed_replay_runner_test.py:45-56]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py](batch_rl/fixed_replay/agents/multi_network_dqn_agent.py)
- [batch_rl/fixed_replay/run_experiment.py](batch_rl/fixed_replay/run_experiment.py)
- [batch_rl/multi_head/multi_network_dqn_agent.py](batch_rl/multi_head/multi_network_dqn_agent.py)

</details>



This page covers advanced techniques and considerations for extending and optimizing the batch_rl framework. Topics include deep exploration strategies, ROM compatibility, memory optimization, checkpoint initialization, and framework extension patterns.

For basic usage patterns, see [Getting Started](#2). For standard agent and buffer implementations, see [Agent Implementations](#6) and [Replay Buffer Infrastructure](#5).

---

## Deep Exploration with Multi-Network Agents

The `MultiNetworkDQNAgent` supports a deep exploration strategy inspired by Bootstrapped DQN, which improves exploration by maintaining diversity across ensemble members during data collection.

### Exploration Mechanism

When `use_deep_exploration=True`, the agent randomly selects one Q-function from the ensemble at the beginning of each episode and uses it consistently for action selection throughout that episode. This creates temporally-extended exploration behavior.

```mermaid
graph TB
    subgraph "Episode Start"
        BE["begin_episode()"]
        BE --> SELECT["Select Random Q-function"]
    end
    
    subgraph "STOCHASTIC Transform Strategy"
        SELECT --> GEN["Generate random stochastic matrix"]
        GEN --> ASSIGN["Assign to _q_episode_transform"]
        ASSIGN --> COMPUTE["Compute episode_q_function via tensordot"]
        COMPUTE --> ARGMAX1["argmax → _q_argmax_train"]
    end
    
    subgraph "IDENTITY Transform Strategy"
        SELECT --> RAND["Random index in [0, num_networks)"]
        RAND --> INDEX["Assign to _q_function_index"]
        INDEX --> SLICE["Slice unordered_q_networks"]
        SLICE --> ARGMAX2["argmax → _q_argmax_train"]
    end
    
    subgraph "Episode Execution"
        ARGMAX1 --> ACTION["_select_action()"]
        ARGMAX2 --> ACTION
        ACTION --> ENV["Environment Interaction"]
        ENV --> ACTION
    end
    
    subgraph "Evaluation Mode"
        EVAL["eval_mode=True"]
        EVAL --> AVGQ["Use averaged Q-values"]
        AVGQ --> EVALACT["_q_argmax_eval"]
    end
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:136-177]()

### Implementation Details

The agent maintains separate argmax operations for training and evaluation modes:

| Mode | Q-Function Selection | Variable |
|------|---------------------|----------|
| Training (IDENTITY) | Random network index per episode | `_q_function_index` |
| Training (STOCHASTIC) | Random convex combination per episode | `_q_episode_transform` |
| Evaluation | Averaged Q-values across all networks | `_q_argmax_eval` |

The selection logic is implemented in `_build_networks()`:

- **STOCHASTIC strategy**: [batch_rl/multi_head/multi_network_dqn_agent.py:148-161]() creates a random stochastic matrix and computes a convex combination of Q-networks.
- **IDENTITY strategy**: [batch_rl/multi_head/multi_network_dqn_agent.py:162-175]() randomly samples an integer index to select one complete network.

During episode execution, `_select_action()` [batch_rl/multi_head/multi_network_dqn_agent.py:179-184]() switches between `_q_argmax_train` and `_q_argmax_eval` based on `eval_mode`.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:127-184]()

---

## Atari ROM Version Compatibility

### Critical Compatibility Issue

The DQN Replay Dataset was generated using **legacy Atari ROMs from `atari-py<=0.2.5`**, which differ from ROMs in `atari-py>=0.2.6` and `ale-py`. Using mismatched ROM versions creates train/evaluation discrepancies that invalidate experimental results.

```mermaid
graph LR
    subgraph "Correct Setup (Recommended)"
        L1["atari-py==0.2.5"]
        L2["gym<=0.19.0"]
        L3["Legacy ROMs"]
        L1 --> L3
        L2 --> L3
        L3 --> MATCH["✓ Train/Eval Match"]
    end
    
    subgraph "Incorrect Setup"
        N1["atari-py>=0.2.6 or ale-py"]
        N2["gym>=0.20.0"]
        N3["New ROMs"]
        N1 --> N3
        N2 --> N3
        N3 --> MISMATCH["✗ Train/Eval Mismatch"]
    end
    
    subgraph "Alternative Setup (Advanced)"
        A1["ale-py (any version)"]
        A2["gym (any version)"]
        A3["Manually downloaded<br/>legacy ROMs"]
        A4["ale_py.roms.Breakout =<br/>atari_py_rom_breakout"]
        A1 --> A4
        A2 --> A4
        A3 --> A4
        A4 --> WORKAROUND["⚠ Workaround"]
    end
```

**Sources:** [README.md:23-34]()

### Required Dependencies

For reliable reproduction of published results:

```
atari-py<=0.2.5
gym<=0.19.0
```

These versions ensure access to the legacy ROM set used during dataset collection.

**Sources:** [README.md:24-25]()

### Advanced Workaround (Not Recommended)

If you must use modern `ale-py` and `gym` versions, you can manually override ROM paths:

1. Download legacy ROMs from [https://github.com/openai/atari-py/tree/0.2.5/atari_py/atari_roms](https://github.com/openai/atari-py/tree/0.2.5/atari_py/atari_roms)
2. Before creating the gym environment, override the ROM path:

```python
import ale_py.roms
ale_py.roms.Breakout = path_to_legacy_breakout_bin
```

This bypasses md5 checksum validation in `ale-py<=0.7.5` but may break in future versions. **This approach is fragile and only recommended for experts who understand the implications.**

**Sources:** [README.md:27-34]()

---

## Memory Management for Large Datasets

### The 50M Transition Challenge

Loading the full DQN Replay Dataset (~50 million transitions per game) into memory can cause RAM exhaustion on systems with limited memory.

### Buffer Reloading Strategy

The `FixedReplayRunner` implements a buffer reloading mechanism that loads subsets of the dataset during training:

```mermaid
graph TB
    START["Iteration Start"] --> CHECK{"replay_suffix<br/>specified?"}
    CHECK -->|Yes| SKIP["Use single buffer<br/>No reloading"]
    CHECK -->|No| RELOAD["reload_buffer(num_buffers=5)"]
    
    RELOAD --> LOAD["Load 5 checkpoint files<br/>from replay_data_dir"]
    LOAD --> MERGE["Merge into single buffer"]
    MERGE --> TRAIN["Training Phase"]
    
    SKIP --> TRAIN
    TRAIN --> NEXT["Next Iteration"]
    NEXT --> CHECK
```

**Sources:** [batch_rl/fixed_replay/run_experiment.py:76-81]()

### Implementation in FixedReplayRunner

The reload logic is executed at the start of each iteration:

```python
if not self._agent._replay_suffix:
    # Reload the replay buffer
    self._agent._replay.memory.reload_buffer(num_buffers=5)
```

This approach:
- Loads a subset of checkpoint files (default: 5) from `replay_data_dir`
- Keeps memory usage manageable
- Provides sufficient data diversity across iterations
- Only activates when `replay_suffix=None` (multi-buffer mode)

When `replay_suffix` is specified, the agent loads a single fixed buffer and reuses it throughout training, avoiding reload overhead.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:78-80](), [README.md:36-37]()

### Memory Optimization Recommendations

| Approach | Memory Usage | Training Speed | Implementation |
|----------|--------------|----------------|----------------|
| Single buffer (`replay_suffix` set) | Low | Fast | Set `replay_suffix` to specific checkpoint index |
| Multi-buffer reload | Medium | Moderate | Use `reload_buffer(num_buffers=N)` with small N |
| Full dataset | High | Fastest | Not recommended without ample RAM |

For detailed discussion, see [GitHub issue #10](https://github.com/google-research/batch_rl/issues/10).

**Sources:** [batch_rl/fixed_replay/run_experiment.py:76-81](), [README.md:36-37]()

---

## Checkpoint Initialization and Transfer Learning

### Initialization from Pre-trained Checkpoints

All fixed replay agents support loading initial weights from a pre-trained checkpoint via the `init_checkpoint_dir` parameter. This enables transfer learning and warm-starting batch RL experiments.

```mermaid
graph TB
    subgraph "Checkpoint Initialization Flow"
        START["Agent Initialization"]
        START --> PARAM["init_checkpoint_dir<br/>parameter"]
        PARAM --> CHECK{"Checkpoint exists<br/>in current dir?"}
        
        CHECK -->|Yes| SKIP["Skip initialization<br/>Resume training"]
        CHECK -->|No| SEARCH["Search init_checkpoint_dir"]
        
        SEARCH --> FIND{"Latest checkpoint<br/>found?"}
        FIND -->|No| RANDOM["Random initialization"]
        FIND -->|Yes| LOAD["load_checkpoint()"]
        
        LOAD --> UNBUNDLE["agent.unbundle()"]
        UNBUNDLE --> RESTORE["Restore weights and logs"]
        RESTORE --> START_ITER["Set _start_iteration"]
        
        SKIP --> TRAIN["Begin Training"]
        RANDOM --> TRAIN
        START_ITER --> TRAIN
    end
```

**Sources:** [batch_rl/fixed_replay/run_experiment.py:40-61]()

### Implementation in FixedReplayRunner

The checkpoint initialization logic is in `_initialize_checkpointer_and_maybe_resume()`:

1. **Check current checkpoint directory**: [batch_rl/fixed_replay/run_experiment.py:43]()
2. **Evaluate init conditions**: Only initialize if `_start_iteration == 0` and `init_checkpoint_dir` is not None
3. **Load from init directory**: Create a separate `Checkpointer` for the init directory
4. **Unbundle experiment data**: Restore agent parameters, logger data, and iteration count
5. **Update starting iteration**: Continue from where the pre-trained agent left off

**Sources:** [batch_rl/fixed_replay/run_experiment.py:36-61]()

### Configuration Example

To initialize a REM agent from a pre-trained DQN checkpoint:

```bash
python -um batch_rl.fixed_replay.train \
  --base_dir=/tmp/batch_rl/rem_experiment \
  --replay_dir=$DATA_DIR/Pong/1 \
  --gin_files='batch_rl/fixed_replay/configs/rem.gin' \
  --gin_bindings='FixedReplayMultiNetworkDQNAgent.init_checkpoint_dir="/tmp/pretrained_dqn"'
```

The agent will load weights from `/tmp/pretrained_dqn/checkpoints/` if no checkpoint exists in `/tmp/batch_rl/rem_experiment/checkpoints/`.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:69-76](), [batch_rl/fixed_replay/run_experiment.py:40-61]()

---

## Multi-GPU Device Placement

### Automatic Device Distribution

The `MultiNetworkDQNAgent` distributes Q-networks across multiple GPUs to parallelize computation. Each network in the ensemble can be placed on a different device.

```mermaid
graph TB
    subgraph "Network Creation"
        CREATE["_create_network()"]
        CREATE --> DEVICE["device_fn = lambda i: '/gpu:{}'.format(i // 4)"]
    end
    
    subgraph "Device Assignment (num_networks=8)"
        DEVICE --> N0["Network 0-3<br/>/gpu:0"]
        DEVICE --> N1["Network 4-7<br/>/gpu:1"]
    end
    
    subgraph "Training Operations"
        N0 --> T0["Optimizer 0-3<br/>var_list: Online/subnet_0 - Online/subnet_3"]
        N1 --> T1["Optimizer 4-7<br/>var_list: Online/subnet_4 - Online/subnet_7"]
        
        T0 --> MERGE["tf.group(*train_ops)"]
        T1 --> MERGE
    end
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:86-110]()

### Device Function

The device placement strategy is defined at network creation:

```python
kwargs = {'device_fn': lambda i: '/gpu:{}'.format(i // 4)}
```

This places:
- Networks 0-3 on GPU 0
- Networks 4-7 on GPU 1
- Networks 8-11 on GPU 2
- And so on...

Each group of 4 networks shares a GPU device. This balancing strategy prevents memory overflow on individual GPUs while maximizing parallelism.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:97]()

### Per-Network Optimization

Training operations are parallelized by creating separate optimizers for each network:

```python
self.optimizers = [copy.deepcopy(self.optimizer) for _ in range(self.num_networks)]
train_ops = []
for i in range(self.num_networks):
    var_list = tf.trainable_variables(scope='Online/subnet_{}'.format(i))
    train_op = self.optimizers[i].minimize(final_loss, var_list=var_list)
    train_ops.append(train_op)
return tf.group(*train_ops, name='merged_train_op')
```

Each optimizer updates only the variables in its corresponding subnet scope, allowing true parallel gradient updates across devices.

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:204-211]()

---

## Extending the Framework

### Adding Custom Agents

To implement a new agent type, follow the inheritance pattern:

```mermaid
graph TB
    subgraph "Base Agent Hierarchy"
        DQN["dopamine.agents.dqn.DQNAgent"]
        MHDQN["batch_rl.multi_head.MultiHeadDQNAgent"]
        MNDQN["batch_rl.multi_head.MultiNetworkDQNAgent"]
        
        DQN --> MHDQN
        DQN --> MNDQN
    end
    
    subgraph "Fixed Replay Variants"
        FRDQN["batch_rl.fixed_replay.agents.FixedReplayDQNAgent"]
        FRMHDQN["batch_rl.fixed_replay.agents.FixedReplayMultiHeadDQNAgent"]
        FRMNDQN["batch_rl.fixed_replay.agents.FixedReplayMultiNetworkDQNAgent"]
        
        DQN -.->|"+ _build_replay_buffer()<br/>+ step()<br/>+ end_episode()"| FRDQN
        MHDQN --> FRMHDQN
        MNDQN --> FRMNDQN
    end
    
    subgraph "Custom Agent Pattern"
        CUSTOM["YourCustomAgent"]
        FRCUSTOM["FixedReplayYourCustomAgent"]
        
        DQN -.->|"Override methods"| CUSTOM
        CUSTOM -.->|"+ _build_replay_buffer()<br/>+ step()<br/>+ end_episode()"| FRCUSTOM
    end
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:26-83]()

### Required Method Overrides for Fixed Replay

A fixed replay variant must override three key methods:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__` | Accept `replay_data_dir` and `replay_suffix` parameters | Store as instance variables before calling super() |
| `_build_replay_buffer()` | Return `WrappedFixedReplayBuffer` instead of standard buffer | Create with data_dir and replay_suffix |
| `step()` | Remove experience storage logic | Only record observation and select action |
| `end_episode()` | Assert eval_mode | Ensure buffer isn't modified during episodes |

**Example implementation pattern:**

```python
@gin.configurable
class FixedReplayYourAgent(YourAgent):
    def __init__(self, sess, num_actions, replay_data_dir, replay_suffix=None, **kwargs):
        self._replay_data_dir = replay_data_dir
        self._replay_suffix = replay_suffix
        super(FixedReplayYourAgent, self).__init__(sess, num_actions, **kwargs)
    
    def _build_replay_buffer(self, use_staging):
        return fixed_replay_buffer.WrappedFixedReplayBuffer(
            data_dir=self._replay_data_dir,
            replay_suffix=self._replay_suffix,
            # ... other parameters
        )
    
    def step(self, reward, observation):
        self._record_observation(observation)
        self.action = self._select_action()
        return self.action
    
    def end_episode(self, reward):
        assert self.eval_mode
        super(FixedReplayYourAgent, self).end_episode(reward)
```

**Sources:** [batch_rl/fixed_replay/agents/multi_network_dqn_agent.py:25-83]()

### Gin Configuration for Custom Agents

Register your custom agent in a `.gin` file:

```gin
import batch_rl.fixed_replay.agents.your_custom_agent

fixed_replay.train.agent_name = 'your_custom'
FixedReplayRunner.create_agent_fn = @your_custom_agent.FixedReplayYourAgent
```

Then specify the config file during training:

```bash
python -um batch_rl.fixed_replay.train \
  --gin_files='your_configs/your_custom.gin'
```

**Sources:** [README.md:207-209]()

---

## Transform Strategy Selection

### Available Strategies

The multi-head and multi-network agents support two transformation strategies that determine how Q-values are combined:

| Strategy | Description | Use Case | Configuration |
|----------|-------------|----------|---------------|
| `IDENTITY` | No transformation; use Q-values directly | Ensemble-DQN | `transform_strategy='IDENTITY'` |
| `STOCHASTIC` | Random convex combinations of Q-networks | REM (Random Ensemble Mixture) | `transform_strategy='STOCHASTIC'` |

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:48-50]()

### IDENTITY Strategy

Returns Q-values from each network independently. During action selection, the agent uses the average across all heads (evaluation) or a randomly selected head (training with deep exploration).

No transformation matrix is created:
- `_q_networks_transform` remains `None`
- Q-networks maintain their individual identities
- Ensemble aggregation happens at action selection time

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:98-110]()

### STOCHASTIC Strategy (REM)

Creates random convex combinations by multiplying Q-networks with a left stochastic matrix:

```mermaid
graph LR
    Q["Q-networks<br/>[batch, actions, num_networks]"]
    T["Stochastic Matrix<br/>[num_networks, num_convex_combinations]"]
    R["Transformed Q-values<br/>[batch, actions, num_convex_combinations]"]
    
    Q --> DOT["tf.tensordot"]
    T --> DOT
    DOT --> R
```

The stochastic matrix is generated by `atari_helpers.random_stochastic_matrix()`:
- Each column sums to 1.0 (convexity constraint)
- Entries are sampled uniformly from [0, 1] and normalized
- Matrix is fixed during training (not a learned parameter)

The number of output combinations is controlled by `num_convex_combinations`:
- If `None`, defaults to `num_networks`
- Smaller values reduce computational cost
- Larger values increase diversity

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:99-104]()

### Configuration Examples

**Ensemble-DQN with 10 heads:**
```gin
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'IDENTITY'
```

**REM with 10 networks, 5 random combinations:**
```gin
MultiNetworkDQNAgent.num_networks = 10
MultiNetworkDQNAgent.transform_strategy = 'STOCHASTIC'
MultiNetworkDQNAgent.num_convex_combinations = 5
```

**Sources:** [batch_rl/multi_head/multi_network_dqn_agent.py:32-64]()

---

## Performance Tuning

### Training Speed Optimization

The `FixedReplayRunner` reports training steps per second at each iteration:

```python
time_delta = time.time() - start_time
tf.logging.info('Average training steps per second: %.2f',
                self._training_steps / time_delta)
```

This metric helps identify performance bottlenecks.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:69-71]()

### Optimization Strategies

| Bottleneck | Solution | Configuration |
|-----------|----------|---------------|
| Disk I/O | Use local SSD for `replay_data_dir` | Mount dataset on fast storage |
| CPU sampling | Enable TF staging | `use_staging=True` in buffer creation |
| GPU memory | Reduce batch size | `Runner.training_steps` and agent batch_size |
| Multi-network overhead | Adjust device placement | Modify device_fn in network creation |
| Buffer reloading | Increase reload interval | Modify iteration structure in runner |

**Sources:** [batch_rl/fixed_replay/run_experiment.py:63-71]()

### Monitoring Guidelines

Monitor these metrics during training:
- Training steps per second (logged automatically)
- Eval/AverageReturns (TensorBoard)
- Eval/NumEpisodes (TensorBoard)
- HuberLoss per Q-head (TensorBoard, multi-head agents only)

Low training steps per second (<50 steps/sec on modern GPUs) suggests I/O or computational bottlenecks requiring optimization.

**Sources:** [batch_rl/fixed_replay/run_experiment.py:90-106]()