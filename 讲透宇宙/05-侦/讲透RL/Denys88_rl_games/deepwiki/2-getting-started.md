<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/ATARI_ENVPOOL.md](docs/ATARI_ENVPOOL.md)
- [docs/BRAX.md](docs/BRAX.md)
- [docs/MUJOCO_ENVPOOL.md](docs/MUJOCO_ENVPOOL.md)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



This page provides a step-by-step guide to installing RL Games and running your first reinforcement learning training session. It covers installation, basic usage patterns, and understanding the core workflow components.

For information about the overall framework architecture, see [Core Architecture](#3). For detailed algorithm documentation, see [Algorithms](#4).

## Installation

RL Games requires Python 3.7+ and supports both CPU and GPU environments. For optimal performance, PyTorch 2.2+ with CUDA 12.1+ is recommended.

### Basic Installation

Install RL Games via pip:

```bash
pip install rl-games
```

For maximum training performance, install PyTorch with CUDA support first:

```bash
# Conda installation
conda install pytorch torchvision pytorch-cuda=12.1 -c pytorch -c nvidia

# Or pip installation  
pip install torch torchvision
```

### Environment-Specific Dependencies

Additional packages are required depending on your target environments:

| Environment Type | Installation Command |
|------------------|---------------------|
| CPU Environments | `pip install ray` or `pip install envpool` |
| Atari Games | `pip install gym[atari] opencv-python envpool` |
| MuJoCo | `pip install gym[mujoco]` |
| Box2D | `pip install gym[box2d]` |

**Getting Started Workflow**
```mermaid
graph TD
    Install["pip install rl-games"] --> GetConfig["Obtain YAML config file"]
    GetConfig --> RunTraining["python runner.py --train --file config.yaml"]
    RunTraining --> Monitor["Monitor via TensorBoard/WandB"]
    Monitor --> Evaluate["python runner.py --play --checkpoint model.pth"]
    
    GetConfig --> ConfigSources["Config Sources"]
    ConfigSources --> Colab["Colab Notebooks"]
    ConfigSources --> Examples["rl_games/configs/"]
    ConfigSources --> Custom["Create Custom Config"]
```

Sources: [README.md:68-83](), [pyproject.toml:11-37](), [setup.py:36-48]()

## Core Components and Workflow

RL Games follows a configuration-driven approach where training and inference are orchestrated through a central `Runner` class and YAML configuration files.

**Core Training Components**
```mermaid
graph LR
    CLI[runner.py] --> RunnerClass[torch_runner.Runner]
    ConfigYAML[config.yaml] --> RunnerClass
    RunnerClass --> AlgoFactory[algo_factory]
    RunnerClass --> PlayerFactory[player_factory]
    
    AlgoFactory --> A2CAgent[a2c_continuous.A2CAgent]
    AlgoFactory --> SACAgent[sac_agent.SACAgent]
    PlayerFactory --> A2CPlayer[players.PpoPlayerContinuous]
    PlayerFactory --> SACPlayer[players.SACPlayer]
    
    A2CAgent --> Training[agent.train]
    A2CPlayer --> Inference[player.run]
```

The workflow involves these key code entities:

- **`runner.py`**: Main CLI entry point that parses arguments and loads configurations
- **`torch_runner.Runner`**: Central orchestrator that manages algorithm and player factories
- **Algorithm Agents**: Implement training logic (`A2CAgent`, `SACAgent`)
- **Players**: Handle inference and evaluation (`PpoPlayerContinuous`, `SACPlayer`)
- **YAML Configs**: Define hyperparameters, network architectures, and environment settings

Sources: [runner.py:7-70](), [torch_runner.py:37-182]()

## Running Your First Training

### Quick Start with Colab

The fastest way to get started is using the provided Colab notebooks:

- [MuJoCo Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/mujoco_envpool_training.ipynb)
- [Brax Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/brax_training.ipynb)  
- [Atari Training](https://colab.research.google.com/github/Denys88/rl_games/blob/master/notebooks/train_and_export_onnx_example_discrete.ipynb)

### Local Training Example

For local training, use the command-line interface provided by `runner.py`:

```bash
# Basic training command
python runner.py --train --file rl_games/configs/atari/ppo_pong.yaml

# Training with custom parameters
python runner.py --train --file config.yaml --seed 42 --num_actors 16

# Enable experiment tracking
python runner.py --train --file config.yaml --track --wandb-project-name my-project
```

### Training Command Arguments

| Argument | Description | Example |
|----------|-------------|---------|
| `--train` | Enable training mode | Required for training |
| `--play` | Enable inference mode | Use with trained checkpoints |
| `--file` | YAML configuration file path | `--file config.yaml` |
| `--checkpoint` | Model checkpoint path | `--checkpoint nn/model.pth` |
| `--seed` | Random seed override | `--seed 42` |
| `--num_actors` | Environment count override | `--num_actors 32` |
| `--track` | Enable W&B tracking | `--track` |

**Training Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as runner.py
    participant Runner as torch_runner.Runner
    participant Factory as algo_factory
    participant Agent as Algorithm Agent
    participant Env as Environment
    
    CLI->>Runner: load(yaml_config)
    Runner->>Runner: load_config(params)
    CLI->>Runner: run(args)
    Runner->>Factory: create(algo_name, params)
    Factory->>Agent: Algorithm instantiation
    Agent->>Env: Environment setup
    Agent->>Agent: train() loop
    Agent->>Agent: Save checkpoints
```

Sources: [runner.py:8-70](), [torch_runner.py:138-149]()

## Understanding Training Output

During training, RL Games provides several types of output and monitoring:

### Console Output
Training progress appears in the console with metrics like:
- Episode rewards and lengths
- Learning rates and loss values  
- Environment interaction statistics
- FPS and performance metrics

### Checkpoint Saving
Model checkpoints are automatically saved to the `nn/` directory:
- `nn/<experiment_name>.pth`: Latest model checkpoint
- Checkpoints include both actor and critic networks
- Best performing models are saved separately

### Experiment Tracking
Enable experiment tracking with `--track`:
- **TensorBoard**: Automatic logging to `runs/` directory
- **Weights & Biases**: Cloud-based experiment tracking
- Logged metrics include rewards, losses, and custom diagnostics

### Directory Structure
```
project/
├── nn/                    # Model checkpoints
├── runs/                  # TensorBoard logs  
├── rl_games/configs/      # Example configurations
└── runner.py             # Main entry point
```

Sources: [runner.py:25-26](), [torch_runner.py:145-149](), [README.md:149-159]()

## Next Steps

After successfully running your first training:

1. **Evaluate Your Model**: Use `--play` mode to test trained policies
   ```bash
   python runner.py --play --file config.yaml --checkpoint nn/model.pth
   ```

2. **Explore Configurations**: Examine config files in `rl_games/configs/` for different environments and algorithms

3. **Understand Algorithms**: Learn about supported algorithms in [Algorithms](#4)

4. **Configure Environments**: Set up different environment types covered in [Environments](#6)

5. **Advanced Features**: Explore multi-GPU training, self-play, and custom networks

For comprehensive configuration options, see [Configuration System](#7). For algorithm-specific details, refer to [A2C](#4.1) and [SAC](#4.2) documentation.

Sources: [README.md:109-169](), [torch_runner.py:151-182]()

---

