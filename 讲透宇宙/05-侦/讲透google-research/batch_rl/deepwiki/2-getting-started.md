<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 2 Getting Started · fetched 2026-11-24 -->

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

