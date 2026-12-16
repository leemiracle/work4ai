<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-MARL/DexterousHands · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/image_folder/quick_demo.gif](assets/image_folder/quick_demo.gif)
- [bidexhands/train_rlgames.py](bidexhands/train_rlgames.py)
- [docs/todo.md](docs/todo.md)

</details>



This document provides installation instructions, basic usage examples, and a quick start guide for running your first training session with the Bi-DexHands framework. It covers the essential steps to get up and running with bimanual dexterous manipulation tasks using reinforcement learning.

For detailed information about specific training algorithms, see [RL Algorithms](#5). For comprehensive task documentation, see [Task Environments](#4). For advanced customization and extension, see [Customization and Extension](#6).

## Installation Process

The Bi-DexHands framework requires Isaac Gym as its foundation and supports Ubuntu 18.04/20.04 with Python 3.7/3.8. The installation process follows a specific sequence of dependencies.

### Prerequisites

| Component | Version | Notes |
|-----------|---------|-------|
| Ubuntu | 18.04/20.04 | Required for Isaac Gym compatibility |
| Python | 3.7/3.8 | Managed through Anaconda |
| NVIDIA Driver | 470.74+ | Minimum version for Isaac Gym support |
| Isaac Gym | Preview Release 3/4 | Core physics simulation engine |

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Installation"]
    CheckOS["Check Ubuntu 18.04/20.04<br/>Python 3.7/3.8"]
    InstallAnaconda["Install Anaconda<br/>Create virtual environment"]
    InstallDriver["Install NVIDIA Driver 470.74+"]
    DownloadIsaac["Download Isaac Gym<br/>Preview Release 3/4"]
    TestIsaac["Test Isaac Gym<br/>python/examples/joint_monkey.py"]
    InstallBiDex["Install Bi-DexHands<br/>pip install -e ."]
    Complete["Installation Complete"]
    
    Start --> CheckOS
    CheckOS --> InstallAnaconda
    InstallAnaconda --> InstallDriver
    InstallDriver --> DownloadIsaac
    DownloadIsaac --> TestIsaac
    TestIsaac --> InstallBiDex
    InstallBiDex --> Complete
    
    TestIsaac -.->|"Troubleshooting"| TroubleshootIsaac["Follow Isaac Gym<br/>troubleshooting guide"]
    TroubleshootIsaac -.-> TestIsaac
```

**Sources:** [README.md:63-94]()

### Installation Commands

1. **Verify Isaac Gym installation:**
```bash
# Test Isaac Gym with example
python python/examples/joint_monkey.py
```

2. **Install Bi-DexHands from source:**
```bash
pip install -e .
```

**Sources:** [README.md:89-94]()

## Core Usage Patterns

The framework provides three primary entry points for different use cases, each with specific code entities and workflows.

### Training Entry Points

```mermaid
flowchart TD
    UserInput["User Input"]
    
    subgraph "Entry Points"
        TrainPy["train.py<br/>--task --algo"]
        TrainRLG["train_rlgames.py<br/>--task --algo"]
        PythonAPI["bidexhands.make()<br/>Python API"]
    end
    
    subgraph "Algorithm Processing"
        ProcessSARL["process_sarl()<br/>PPO, TRPO, TD3, SAC, DDPG"]
        ProcessMARL["process_marl()<br/>HAPPO, HATRPO, MAPPO, IPPO, MADDPG"]
        ProcessMTRL["process_mtrl()<br/>MTPPO, MTTRPO, MTSAC"]
        ProcessMeta["process_metarl()<br/>ProMP"]
        RLGamesRunner["rl_games.Runner<br/>PPO, PPO_LSTM"]
    end
    
    subgraph "Environment Creation"
        ParseTask["parse_task()<br/>Task Resolution"]
        CreateEnv["MultiVecTaskPython<br/>Environment Factory"]
        TaskEnv["Task Environment<br/>ShadowHandOver, etc."]
    end
    
    UserInput --> TrainPy
    UserInput --> TrainRLG
    UserInput --> PythonAPI
    
    TrainPy --> ProcessSARL
    TrainPy --> ProcessMARL
    TrainPy --> ProcessMTRL
    TrainPy --> ProcessMeta
    TrainRLG --> RLGamesRunner
    
    ProcessSARL --> ParseTask
    ProcessMARL --> ParseTask
    ProcessMTRL --> ParseTask
    ProcessMeta --> ParseTask
    RLGamesRunner --> ParseTask
    PythonAPI --> ParseTask
    
    ParseTask --> CreateEnv
    CreateEnv --> TaskEnv
```

**Sources:** [README.md:132-180](), [train_rlgames.py:32-72]()

### Command Line Interface Structure

| Component | Purpose | Example Values |
|-----------|---------|----------------|
| `--task` | Specifies environment | `ShadowHandOver`, `ShadowHandCatchUnderarm` |
| `--algo` | Selects algorithm | `ppo`, `happo`, `mappo`, `ppo_lstm` |
| `--test` | Enables inference mode | Boolean flag |
| `--model_dir` | Path to trained model | `logs/shadow_hand_over/ppo/model_5000.pt` |

**Sources:** [README.md:135-301]()

## Quick Start Training

### Single-Agent Training

Train a PPO policy on the ShadowHandOver task:

```bash
python train.py --task=ShadowHandOver --algo=ppo
```

### Multi-Agent Training

Train a HAPPO policy for coordinated bimanual control:

```bash
python train.py --task=ShadowHandOver --algo=happo
```

### Alternative Training with rl_games

Use the rl_games integration for PPO training:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo
```

For LSTM-based PPO:

```bash
python train_rlgames.py --task=ShadowHandOver --algo=ppo_lstm
```

**Sources:** [README.md:132-145](), [train_rlgames.py:38-44]()

### Training Output Structure

```mermaid
flowchart TD
    Training["Training Process"]
    
    subgraph "Output Structure"
        LogDir["logs/{Task_Name}/{Algorithm_Name}/"]
        ModelFiles["model_*.pt<br/>Trained weights"]
        TensorBoard["Tensorboard logs<br/>Training metrics"]
        ConfigFiles["Configuration files<br/>Hyperparameters"]
    end
    
    subgraph "Model Organization"
        SARL["Single-Agent RL<br/>model_5000.pt"]
        MARL["Multi-Agent RL<br/>models_seed0/"]
        AgentFiles["agent_0.pt<br/>agent_1.pt"]
    end
    
    Training --> LogDir
    LogDir --> ModelFiles
    LogDir --> TensorBoard
    LogDir --> ConfigFiles
    
    ModelFiles --> SARL
    ModelFiles --> MARL
    MARL --> AgentFiles
```

**Sources:** [README.md:287-301]()

## Testing and Inference

### Single-Agent Model Testing

Load a trained PPO model for inference:

```bash
python train.py --task=ShadowHandOver --algo=ppo \
  --model_dir=logs/shadow_hand_over/ppo/ppo_seed0/model_5000.pt \
  --test
```

### Multi-Agent Model Testing

Load trained HAPPO models for coordinated inference:

```bash
python train.py --task=ShadowHandOver --algo=happo \
  --model_dir=logs/shadow_hand_over/happo/models_seed0 \
  --test
```

**Sources:** [README.md:285-301]()

### Testing Workflow

```mermaid
flowchart TD
    TestFlag["--test flag"]
    ModelDir["--model_dir specification"]
    
    subgraph "Model Loading"
        LoadSARL["Load Single Model<br/>model_5000.pt"]
        LoadMARL["Load Multi-Agent Models<br/>models_seed0/ directory"]
    end
    
    subgraph "Inference Process"
        NoTraining["Training disabled"]
        ObservationLoop["Observation → Action loop"]
        PerformanceEval["Performance evaluation"]
    end
    
    TestFlag --> ModelDir
    ModelDir --> LoadSARL
    ModelDir --> LoadMARL
    
    LoadSARL --> NoTraining
    LoadMARL --> NoTraining
    NoTraining --> ObservationLoop
    ObservationLoop --> PerformanceEval
```

**Sources:** [README.md:285-301]()

## Python API Usage

### Basic Environment Creation

The `bidexhands.make()` function provides programmatic access to environments:

```python
import bidexhands as bi
import torch

env_name = 'ShadowHandOver'
algo = "ppo"
env = bi.make(env_name, algo)

obs = env.reset()
terminated = False

while not terminated:
    act = torch.tensor(env.action_space.sample()).repeat((env.num_envs, 1))
    obs, reward, done, info = env.step(act)
```

**Sources:** [README.md:315-332]()

### Environment Interface

| Method | Purpose | Returns |
|--------|---------|---------|
| `env.reset()` | Initialize environment | Initial observations |
| `env.step(actions)` | Execute actions | `obs, reward, done, info` |
| `env.action_space.sample()` | Random action sampling | Action tensor |
| `env.num_envs` | Number of parallel environments | Integer |

**Sources:** [README.md:324-331]()

## Performance Monitoring

### Tensorboard Integration

Training metrics are automatically logged for visualization:

```bash
# Generate CSV files from tensorboard logs
python ./utils/logger/tools.py --alg-name ppo --alg-type sarl \
  --env-num 2048 --env-step 8 --root-dir ./logs/shadow_hand_over --refresh

# Generate performance plots
python ./utils/logger/plotter.py --root-dir ./logs/shadow_hand_over \
  --shaded-std --legend-pattern "\\w+" \
  --output-path=./logs/shadow_hand_over/figure.png
```

**Sources:** [README.md:305-313]()

## Next Steps

After completing this quick start guide:

1. **Explore Tasks:** See [Task Environments](#4) for detailed task specifications and reward functions
2. **Algorithm Selection:** See [RL Algorithms](#5) for comprehensive algorithm documentation
3. **Visual Observations:** See [Visual Observations](#7) for point cloud and camera setup
4. **Customization:** See [Customization and Extension](#6) for creating custom environments and adding new hardware

**Sources:** [README.md:40-57]()

---

