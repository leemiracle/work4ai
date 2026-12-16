<!-- source: DeepWiki mcp.deepwiki.com · repo pranz24/pytorch-soft-actor-critic · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page guides you through installation, dependency setup, and running your first SAC training session. By the end of this guide, you will have executed a complete training run and understand the initialization flow.

For detailed information about the training loop itself, see [Main Training Loop](#3). For configuration options and SAC variants, see [Configuration and Variants](#8).

---

## Prerequisites

Before installing this implementation, ensure you have the following:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Python | ≥ 3.8 | Runtime environment |
| MuJoCo | Compatible with mujoco-py | Physics simulation for environments |
| CUDA (optional) | Compatible with PyTorch 2.0+ | GPU acceleration |

**Note:** MuJoCo requires a separate installation and may require a license depending on your version. See the [mujoco-py documentation](https://github.com/openai/mujoco-py) for installation instructions specific to your platform.

**Sources:** [README.md:11-14](), [pyproject.toml:10-15]()

---

## Installation

### Option 1: Using Poetry (Recommended)

The project uses Poetry for dependency management. This ensures reproducible builds with exact dependency versions locked in `poetry.lock`.

```bash
# Clone the repository
git clone https://github.com/pranz24/pytorch-soft-actor-critic.git
cd pytorch-soft-actor-critic

# Install dependencies using Poetry
poetry install

# Activate the virtual environment
poetry shell
```

### Option 2: Using pip

If you prefer pip, install the core dependencies manually:

```bash
# Install core dependencies
pip install gym>=0.26.2 numpy>=1.24.0 torch>=2.0.0 tensorboard>=2.13.0

# Install MuJoCo bindings
pip install mujoco-py
```

### Verify Installation

```bash
# Test that core imports work
python -c "import gym, torch, numpy; print('Installation successful')"
```

**Sources:** [pyproject.toml:10-16](), [poetry.lock:1-10]()

---

## Core Dependencies

The following table describes the core dependencies and their roles:

| Package | Version | Role |
|---------|---------|------|
| `gym` | ^0.26.2 | Provides the OpenAI Gym environment interface for MuJoCo tasks |
| `torch` | ^2.0.0 | Neural network framework for policy and value function approximation |
| `numpy` | ^1.24.0 | Numerical operations and array handling |
| `tensorboard` | ^2.13.0 | Training metrics visualization and logging |

**Sources:** [pyproject.toml:10-15](), [README.md:11-14]()

---

## Quick Start: Your First Training Run

### Basic Training Command

The simplest way to start training is to run `main.py` with default parameters:

```bash
python main.py --env-name HalfCheetah-v2
```

This command will:
1. Create a `HalfCheetah-v2` MuJoCo environment
2. Initialize a SAC agent with a Gaussian stochastic policy
3. Train for 1,000,000 steps (default)
4. Log metrics to TensorBoard in the `runs/` directory
5. Print episode statistics to the console

### Example with Custom Parameters

```bash
python main.py \
    --env-name Humanoid-v2 \
    --alpha 0.05 \
    --num_steps 500000 \
    --batch_size 256 \
    --cuda
```

This trains on the Humanoid environment with a custom temperature parameter (α=0.05), runs for 500K steps, and enables CUDA for GPU acceleration.

**Sources:** [main.py:11-47](), [README.md:20-35]()

---

## System Initialization Flow

When you execute `main.py`, the following initialization sequence occurs:

```mermaid
sequenceDiagram
    participant CLI as Command Line
    participant Main as main.py
    participant Parser as ArgumentParser
    participant Env as Gym Environment
    participant Agent as SAC Agent
    participant Mem as ReplayMemory
    participant TB as TensorBoard Writer

    CLI->>Main: python main.py --args
    Main->>Parser: parse_args()
    Parser-->>Main: args object
    
    Note over Main: Seed initialization
    Main->>Main: torch.manual_seed(seed)<br/>np.random.seed(seed)
    
    Main->>Env: gym.make(env_name)
    Main->>Env: env.seed(seed)
    Env-->>Main: environment instance
    
    Main->>Agent: SAC(obs_dim, action_space, args)
    Note over Agent: Initialize networks:<br/>- Policy<br/>- Critics<br/>- Targets<br/>- Optimizers
    Agent-->>Main: agent instance
    
    Main->>TB: SummaryWriter(log_dir)
    TB-->>Main: writer instance
    
    Main->>Mem: ReplayMemory(capacity, seed)
    Mem-->>Main: memory instance
    
    Note over Main: Ready to train
    Main->>Main: Enter training loop
```

**Component Initialization Order:**

1. **Argument Parsing** [main.py:11-47](): Parse command-line arguments to configure training
2. **Random Seed Setup** [main.py:55-56](): Set PyTorch and NumPy seeds for reproducibility
3. **Environment Creation** [main.py:51-53](): Instantiate the MuJoCo Gym environment and seed it
4. **SAC Agent Initialization** [main.py:59](): Create the agent with policy and critic networks
5. **TensorBoard Writer** [main.py:62-63](): Setup logging with timestamped run directory
6. **Replay Memory** [main.py:66](): Allocate the experience replay buffer

**Sources:** [main.py:11-66]()

---

## Component Instantiation Map

This diagram shows the code entities created during initialization and their relationships:

```mermaid
graph TB
    CLI["Command: python main.py"]
    
    subgraph "Argument Configuration"
        Args["args = parser.parse_args()<br/>[main.py:47]"]
    end
    
    subgraph "Environment Setup"
        Env["env = gym.make(args.env_name)<br/>[main.py:51]"]
        EnvSeed["env.seed(args.seed)<br/>[main.py:52]"]
    end
    
    subgraph "Agent Construction"
        Agent["agent = SAC(...)<br/>[main.py:59]"]
        ObsDim["env.observation_space.shape[0]"]
        ActSpace["env.action_space"]
    end
    
    subgraph "Logging Infrastructure"
        Writer["writer = SummaryWriter(...)<br/>[main.py:62-63]"]
        RunsDir["runs/ directory"]
    end
    
    subgraph "Memory Allocation"
        Memory["memory = ReplayMemory(...)<br/>[main.py:66]"]
        Capacity["args.replay_size"]
    end
    
    CLI --> Args
    Args --> Env
    Args --> Agent
    Args --> Writer
    Args --> Memory
    
    Env --> ObsDim
    Env --> ActSpace
    Env --> EnvSeed
    
    ObsDim --> Agent
    ActSpace --> Agent
    Args --> Agent
    
    Args --> Writer
    Writer --> RunsDir
    
    Capacity --> Memory
    Args --> Memory
```

**Sources:** [main.py:11-66]()

---

## Understanding Training Output

### Console Output

During training, you will see periodic episode statistics:

```
Episode: 1, total numsteps: 231, episode steps: 231, reward: -156.43
Episode: 2, total numsteps: 489, episode steps: 258, reward: -201.67
...
Test Episodes: 10, Avg. Reward: 1234.56
----------------------------------------
```

- **Episode**: Current episode number
- **total numsteps**: Cumulative environment steps across all episodes
- **episode steps**: Steps in the current episode
- **reward**: Total episode reward

Every 10 episodes (if `--eval True`), the agent is evaluated for 10 episodes and the average reward is reported.

**Sources:** [main.py:114](), [main.py:138-139]()

### TensorBoard Logs

TensorBoard metrics are logged to a timestamped directory in `runs/`:

```bash
# View training metrics
tensorboard --logdir=runs/
```

Navigate to `http://localhost:6006` to view:

| Metric | Description | Logged At |
|--------|-------------|-----------|
| `loss/critic_1` | First critic network loss | [main.py:90]() |
| `loss/critic_2` | Second critic network loss | [main.py:91]() |
| `loss/policy` | Policy network loss | [main.py:92]() |
| `loss/entropy_loss` | Entropy regularization loss | [main.py:93]() |
| `entropy_temperature/alpha` | Current α value | [main.py:94]() |
| `reward/train` | Episode reward (training) | [main.py:113]() |
| `avg_reward/test` | Average reward (evaluation) | [main.py:135]() |

**Sources:** [main.py:62-63](), [main.py:90-95](), [main.py:113](), [main.py:135]()

---

## Common Training Configurations

### Standard SAC (Soft Target Updates)

```bash
python main.py \
    --env-name HalfCheetah-v2 \
    --policy Gaussian \
    --alpha 0.2 \
    --tau 0.005 \
    --target_update_interval 1
```

Uses continuous soft updates to target networks (τ=0.005, every step).

### SAC with Hard Updates

```bash
python main.py \
    --env-name HalfCheetah-v2 \
    --policy Gaussian \
    --alpha 0.2 \
    --tau 1.0 \
    --target_update_interval 1000
```

Uses periodic hard copies to target networks (every 1000 steps).

### Deterministic SAC (TD3-style)

```bash
python main.py \
    --env-name HalfCheetah-v2 \
    --policy Deterministic \
    --tau 1.0 \
    --target_update_interval 1000
```

Uses a deterministic policy instead of stochastic Gaussian policy.

**Sources:** [README.md:31-47](), [main.py:14-15](), [main.py:20-21](), [main.py:41-42]()

---

## Key Command-Line Arguments

The following table lists the most important arguments for getting started:

| Argument | Default | Description | Example |
|----------|---------|-------------|---------|
| `--env-name` | `HalfCheetah-v2` | MuJoCo environment name | `Humanoid-v2` |
| `--policy` | `Gaussian` | Policy type: `Gaussian` or `Deterministic` | `Deterministic` |
| `--alpha` | `0.2` | Temperature parameter α | `0.05` for Humanoid |
| `--automatic_entropy_tuning` | `False` | Auto-adjust α during training | `True` |
| `--num_steps` | `1000001` | Maximum training steps | `500000` |
| `--batch_size` | `256` | Mini-batch size for updates | `128` |
| `--cuda` | `False` | Enable GPU acceleration | (flag, no value) |
| `--eval` | `True` | Enable periodic evaluation | `False` |

For a complete list of arguments and detailed explanations, see [Command-Line Arguments](#8.1).

**Sources:** [main.py:12-46](), [README.md:49-80]()

---

## Troubleshooting Common Issues

### MuJoCo Installation Errors

If you encounter MuJoCo-related errors:

```
ImportError: No module named 'mujoco_py'
```

Ensure you have installed mujoco-py and have a valid MuJoCo installation. See the [mujoco-py repository](https://github.com/openai/mujoco-py) for platform-specific instructions.

### CUDA Errors

If `--cuda` flag causes errors:

```
RuntimeError: CUDA out of memory
```

Try reducing `--batch_size` or ensure your GPU has sufficient memory. The default batch size of 256 requires approximately 2-4 GB of GPU memory depending on the environment.

### Environment Not Found

If you see:

```
gym.error.UnregisteredEnv: No registered env with id: XYZ
```

Ensure you have the correct Gym version and MuJoCo environments installed. This implementation is tested with `gym==0.26.2`.

**Sources:** [pyproject.toml:12](), [main.py:45-46]()

---

## Next Steps

Now that you have successfully run a training session, you can:

1. **Understand the training loop** - See [Main Training Loop](#3) for details on the episode loop, action selection, and parameter updates
2. **Explore the SAC agent** - See [SAC Agent](#4) for the algorithm implementation and update rules
3. **Customize network architectures** - See [Neural Network Models](#5) for policy and critic network details
4. **Configure advanced options** - See [Configuration and Variants](#8) for automatic entropy tuning and different SAC variants
5. **Run tests** - See [Development and Testing](#9) for the test suite

**Sources:** [README.md:1-90]()

---

