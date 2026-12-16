<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/batch_rl · page 4 DQN Replay Dataset · fetched 2026-11-24 -->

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

