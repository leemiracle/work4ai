# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [model.py](model.py)
- [sac.py](sac.py)

</details>



This document provides a high-level introduction to the PyTorch implementation of Soft Actor-Critic (SAC) located at https://github.com/pranz24/pytorch-soft-actor-critic. It explains what SAC is, what this repository provides, and how the major system components are organized and interact.

For specific implementation details, see: [Main Training Loop](#3) for orchestration logic, [SAC Agent](#4) for the learning algorithm, [Neural Network Models](#5) for function approximators, and [Configuration and Variants](#8) for the different SAC variants supported.

**Note**: This is an archived, unmaintained repository as stated in [README.md:1]().

## What is Soft Actor-Critic?

Soft Actor-Critic (SAC) is an off-policy deep reinforcement learning algorithm that combines maximum entropy reinforcement learning with actor-critic methods. The algorithm learns a stochastic policy that maximizes both expected return and entropy, promoting exploration while learning effective behaviors.

This implementation is based on two papers:
1. "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor" (original SAC)
2. "Soft Actor-Critic Algorithms and Applications" (improved SAC with automatic temperature tuning)

**Sources**: [README.md:3-9]()

## Repository Scope

This repository provides three configurable variants of the SAC algorithm:

| Variant | Policy Type | Update Strategy | Configuration |
|---------|-------------|-----------------|---------------|
| **Standard SAC** | Gaussian (stochastic) | Soft target updates | `--policy Gaussian --tau 0.005 --target_update_interval 1` |
| **SAC with Hard Updates** | Gaussian (stochastic) | Hard target updates | `--policy Gaussian --tau 1 --target_update_interval 1000` |
| **Deterministic SAC** | Deterministic | Hard target updates | `--policy Deterministic --tau 1 --target_update_interval 1000` |

All variants support automatic entropy tuning via the `--automatic_entropy_tuning` flag, which dynamically adjusts the temperature parameter α during training.

**Sources**: [README.md:31-47](), [sac.py:28-42]()

## High-Level System Architecture

The system follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Entry Point"
        MainPy["main.py<br/>Training orchestration"]
    end
    
    subgraph "Core RL Components"
        SACClass["SAC class<br/>(sac.py)"]
        ModelsPy["Neural Networks<br/>(model.py)"]
        ReplayMem["ReplayMemory class<br/>(replay_memory.py)"]
    end
    
    subgraph "Supporting Utilities"
        UtilsPy["utils.py<br/>soft_update()<br/>hard_update()"]
    end
    
    subgraph "External Systems"
        GymEnv["gym.make()<br/>OpenAI Gym"]
        TBoard["SummaryWriter<br/>TensorBoard logging"]
    end
    
    MainPy -->|"instantiates"| SACClass
    MainPy -->|"instantiates"| ReplayMem
    MainPy -->|"creates"| GymEnv
    MainPy -->|"creates"| TBoard
    
    SACClass -->|"uses"| ModelsPy
    SACClass -->|"samples from"| ReplayMem
    SACClass -->|"calls"| UtilsPy
    
    MainPy -->|"env.step()"| GymEnv
    MainPy -->|"memory.push()"| ReplayMem
    MainPy -->|"writer.add_scalar()"| TBoard
```

**Sources**: [main.py:1-143](), [sac.py:1-139]()

## Core Components

### SAC Agent (sac.py)

The `SAC` class implements the core learning algorithm. It maintains:
- **Policy network**: Either `GaussianPolicy` or `DeterministicPolicy` [sac.py:28-42]()
- **Dual Q-networks**: Two `QNetwork` instances to mitigate overestimation bias [sac.py:22]()
- **Target Q-networks**: Soft-updated copies for stable learning [sac.py:25-26]()
- **Entropy coefficient**: Temperature parameter α (fixed or learned) [sac.py:14-33]()

Key methods:
- `select_action()`: Samples actions from the policy [sac.py:44-50]()
- `update_parameters()`: Performs gradient updates on all networks [sac.py:52-104]()
- `save_checkpoint()` / `load_checkpoint()`: Model persistence [sac.py:107-138]()

```mermaid
graph LR
    subgraph "SAC Class Components"
        Policy["self.policy<br/>(GaussianPolicy or<br/>DeterministicPolicy)"]
        Critic["self.critic<br/>(QNetwork)"]
        CriticTarget["self.critic_target<br/>(QNetwork)"]
        LogAlpha["self.log_alpha<br/>(learnable parameter)"]
    end
    
    subgraph "Optimizers"
        PolicyOpt["self.policy_optim<br/>(Adam)"]
        CriticOpt["self.critic_optim<br/>(Adam)"]
        AlphaOpt["self.alpha_optim<br/>(Adam)"]
    end
    
    PolicyOpt -.optimizes.-> Policy
    CriticOpt -.optimizes.-> Critic
    AlphaOpt -.optimizes.-> LogAlpha
    
    Critic -->|"soft_update() or<br/>hard_update()"| CriticTarget
```

**Sources**: [sac.py:9-139]()

### Neural Network Models (model.py)

The `model.py` module defines four neural network architectures:

| Class | Purpose | Input | Output | Lines |
|-------|---------|-------|--------|-------|
| `ValueNetwork` | State value function V(s) | State | Scalar value | [17-31]() |
| `QNetwork` | Dual Q-functions Q₁(s,a), Q₂(s,a) | State + Action | Two Q-values | [34-61]() |
| `GaussianPolicy` | Stochastic policy π(a\|s) | State | Mean, log_std | [64-112]() |
| `DeterministicPolicy` | Deterministic policy μ(s) | State | Action | [114-153]() |

All networks use:
- Two hidden layers with ReLU activation
- Xavier uniform initialization via `weights_init_()` [model.py:11-14]()
- Action rescaling to match environment bounds [model.py:76-84](), [model.py:125-133]()

```mermaid
graph TB
    subgraph "Policy Networks"
        GP["GaussianPolicy<br/>- forward(state) → mean, log_std<br/>- sample(state) → action, log_prob, mean<br/>- Uses reparameterization trick"]
        DP["DeterministicPolicy<br/>- forward(state) → mean<br/>- sample(state) → action + noise<br/>- Fixed exploration noise"]
    end
    
    subgraph "Value Networks"
        QN["QNetwork<br/>- forward(state, action) → q1, q2<br/>- Dual architecture for bias reduction<br/>- Concatenates state and action"]
        VN["ValueNetwork<br/>- forward(state) → value<br/>- Single output<br/>- Not used in main implementation"]
    end
    
    GP -->|"instantiated when<br/>--policy Gaussian"| SACAgent["SAC agent"]
    DP -->|"instantiated when<br/>--policy Deterministic"| SACAgent
    QN -->|"used for critic<br/>and critic_target"| SACAgent
```

**Sources**: [model.py:1-153]()

### Replay Memory (replay_memory.py)

The `ReplayMemory` class implements a circular buffer for storing experience tuples (state, action, reward, next_state, mask). It provides:
- `push()`: Adds new transitions
- `sample()`: Randomly samples batches for training
- `save_buffer()` / `load_buffer()`: Persistence (referenced but not shown in provided files)

**Sources**: Referenced in [main.py:9](), [main.py:66](), [main.py:106]()

### Utilities (utils.py)

The `utils.py` module provides network update functions:
- `soft_update(target, source, tau)`: Smoothly updates target networks: θ' ← τθ + (1-τ)θ' [sac.py:102]()
- `hard_update(target, source)`: Directly copies parameters: θ' ← θ [sac.py:26]()

**Sources**: [sac.py:5](), [sac.py:26](), [sac.py:102]()

## Training Loop Overview

The main training loop in [main.py:68-141]() follows this structure:

```mermaid
graph TD
    Init["Initialization<br/>- Parse arguments<br/>- Create gym environment<br/>- Instantiate SAC agent<br/>- Create ReplayMemory<br/>- Setup TensorBoard"]
    
    EpisodeStart["Episode Start<br/>state = env.reset()"]
    
    ActionSelect{"total_numsteps <<br/>start_steps<br/>(10000)?"}
    
    RandomAction["action = env.action_space.sample()"]
    PolicyAction["action = agent.select_action(state)"]
    
    EnvStep["next_state, reward, done = env.step(action)<br/>memory.push(...)"]
    
    BufferCheck{"len(memory) ><br/>batch_size?"}
    
    Update["for i in range(updates_per_step):<br/>    agent.update_parameters(memory, batch_size)<br/>    Log losses to TensorBoard"]
    
    EvalCheck{"Episode % 10 == 0<br/>and eval == True?"}
    
    Evaluate["Run 10 evaluation episodes<br/>with evaluate=True<br/>Log avg_reward"]
    
    Continue{"total_numsteps <<br/>num_steps?"}
    
    Init --> EpisodeStart
    EpisodeStart --> ActionSelect
    ActionSelect -->|"Yes"| RandomAction
    ActionSelect -->|"No"| PolicyAction
    RandomAction --> EnvStep
    PolicyAction --> EnvStep
    EnvStep --> BufferCheck
    BufferCheck -->|"Yes"| Update
    BufferCheck -->|"No"| Continue
    Update --> Continue
    Continue -->|"No (done)"| EvalCheck
    Continue -->|"Yes"| ActionSelect
    EvalCheck -->|"Yes"| Evaluate
    EvalCheck -->|"No"| EpisodeStart
    Evaluate --> EpisodeStart
```

**Sources**: [main.py:49-141]()

## Key Configuration Parameters

The system is configured via command-line arguments defined in [main.py:11-47](). Critical parameters include:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--env-name` | "HalfCheetah-v2" | OpenAI Gym environment |
| `--policy` | "Gaussian" | Policy type: Gaussian or Deterministic |
| `--gamma` | 0.99 | Discount factor γ |
| `--tau` | 0.005 | Target network smoothing coefficient τ |
| `--alpha` | 0.2 | Entropy temperature α |
| `--automatic_entropy_tuning` | False | Enable learned α |
| `--batch_size` | 256 | Training batch size |
| `--num_steps` | 1000000 | Total training steps |
| `--start_steps` | 10000 | Random exploration steps |
| `--target_update_interval` | 1 | Frequency of target updates |
| `--replay_size` | 1000000 | Replay buffer capacity |

For detailed configuration guidance, see [Configuration and Variants](#8).

**Sources**: [main.py:11-47](), [README.md:49-89]()

## System Data Flow

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant agent as "SAC.select_action()"
    participant env as "gym environment"
    participant memory as "ReplayMemory"
    participant update as "SAC.update_parameters()"
    
    Note over main,update: Training Step
    
    alt total_numsteps < start_steps
        main->>env: action_space.sample()
    else
        main->>agent: select_action(state, evaluate=False)
        agent->>main: action (from policy.sample())
    end
    
    main->>env: step(action)
    env->>main: next_state, reward, done
    main->>memory: push(state, action, reward, next_state, mask)
    
    alt len(memory) > batch_size
        loop updates_per_step times
            main->>memory: sample(batch_size)
            memory->>main: batch
            main->>update: update_parameters(memory, batch_size, updates)
            update->>update: Update critic networks
            update->>update: Update policy network
            update->>update: Update α if automatic_entropy_tuning
            update->>update: Soft/hard update target networks
            update->>main: losses
            main->>main: Log to TensorBoard
        end
    end
```

**Sources**: [main.py:78-108](), [sac.py:44-104]()

## Next Steps

- For installation and running your first training session, see [Getting Started](#2)
- For detailed training loop mechanics, see [Main Training Loop](#3)
- For SAC algorithm implementation details, see [SAC Agent](#4)
- For neural network architectures, see [Neural Network Models](#5)
- For configuring different SAC variants, see [Configuration and Variants](#8)

---

# Page: Getting Started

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

# Page: Main Training Loop

# Main Training Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



The main training loop in [main.py]() serves as the orchestration layer for the entire SAC training process. This module coordinates environment interaction, agent action selection, experience storage, parameter updates, and performance logging. It implements the outer control flow that drives the learning process from initialization through termination.

For detailed information about specific argument configurations and SAC variants, see [Configuration and Variants](#8). For implementation details of the SAC agent's internal update mechanisms, see [SAC Agent](#4).

## Overview

The [main.py]() file implements a standard off-policy reinforcement learning training loop with the following responsibilities:

- **Initialization**: Parse command-line arguments, create the Gym environment, instantiate the SAC agent and replay memory, set up TensorBoard logging
- **Experience Collection**: Interact with the environment to collect state transitions and store them in replay memory
- **Learning**: Sample batches from replay memory and trigger agent parameter updates
- **Evaluation**: Periodically evaluate the current policy's performance without exploration
- **Logging**: Track training metrics and evaluation results via TensorBoard

The training loop continues until `total_numsteps` exceeds `args.num_steps` (default: 1,000,000 steps).

Sources: [main.py:1-143]()

## System Architecture

### Component Instantiation and Dependencies

```mermaid
graph TB
    subgraph "Command-Line Interface"
        Parser["argparse.ArgumentParser<br/>(main.py:11)"]
        Args["args<br/>(main.py:47)"]
    end
    
    subgraph "External Systems"
        GymEnv["gym.make(args.env_name)<br/>env variable<br/>(main.py:51)"]
        TBWriter["SummaryWriter<br/>writer variable<br/>(main.py:62-63)"]
    end
    
    subgraph "Core RL Components"
        SACAgent["SAC(obs_dim, action_space, args)<br/>agent variable<br/>(main.py:59)"]
        Memory["ReplayMemory(replay_size, seed)<br/>memory variable<br/>(main.py:66)"]
    end
    
    subgraph "Random Seeds"
        Seeds["torch.manual_seed<br/>np.random.seed<br/>env.seed<br/>(main.py:52-56)"]
    end
    
    Parser -->|"parse_args()"| Args
    Args -->|"env_name, seed"| GymEnv
    Args -->|"all hyperparameters"| SACAgent
    Args -->|"replay_size, seed"| Memory
    Args -->|"seed"| Seeds
    Args -->|"env_name, policy, etc."| TBWriter
    
    Seeds -.->|"initialize"| GymEnv
    Seeds -.->|"initialize"| Memory
```

**Diagram: Component Creation Flow in main.py**

This diagram maps the initialization sequence in [main.py]() to specific code entities. The `parser` object ([main.py:11]()) processes command-line arguments into an `args` namespace ([main.py:47]()), which then configures all major components: the `env` Gym environment ([main.py:51]()), the `agent` SAC instance ([main.py:59]()), the `memory` replay buffer ([main.py:66]()), and the `writer` TensorBoard logger ([main.py:62-63]()).

Sources: [main.py:11-66]()

### Training Loop Structure

```mermaid
graph TB
    Start["Program Start"] --> Init["Initialization Phase<br/>(main.py:11-66)"]
    
    Init --> LoopVars["total_numsteps = 0<br/>updates = 0<br/>(main.py:69-70)"]
    
    LoopVars --> EpisodeLoop["for i_episode in itertools.count(1):<br/>(main.py:72)"]
    
    EpisodeLoop --> ResetEnv["state = env.reset()<br/>episode_reward = 0<br/>episode_steps = 0<br/>(main.py:73-76)"]
    
    ResetEnv --> StepLoop["while not done:<br/>(main.py:78)"]
    
    StepLoop --> ActionSelect{"total_numsteps < start_steps?<br/>(main.py:79)"}
    
    ActionSelect -->|"Yes"| RandomAction["action = env.action_space.sample()<br/>(main.py:80)"]
    ActionSelect -->|"No"| PolicyAction["action = agent.select_action(state)<br/>(main.py:82)"]
    
    RandomAction --> CheckMemory{"len(memory) > batch_size?<br/>(main.py:84)"}
    PolicyAction --> CheckMemory
    
    CheckMemory -->|"Yes"| UpdateLoop["for i in range(updates_per_step):<br/>(main.py:86)"]
    CheckMemory -->|"No"| EnvStep
    
    UpdateLoop --> AgentUpdate["agent.update_parameters<br/>(memory, batch_size, updates)<br/>(main.py:88)"]
    AgentUpdate --> LogLosses["writer.add_scalar(...)<br/>(main.py:90-94)"]
    LogLosses --> IncrementUpdates["updates += 1<br/>(main.py:95)"]
    IncrementUpdates --> EnvStep
    
    EnvStep["next_state, reward, done, _ = env.step(action)<br/>(main.py:97)"]
    EnvStep --> MemoryPush["memory.push(state, action, reward, next_state, mask)<br/>(main.py:106)"]
    
    MemoryPush --> UpdateCounters["episode_steps += 1<br/>total_numsteps += 1<br/>episode_reward += reward<br/>(main.py:98-100)"]
    
    UpdateCounters --> UpdateState["state = next_state<br/>(main.py:108)"]
    UpdateState --> StepLoop
    
    StepLoop --> CheckTermination{"total_numsteps > num_steps?<br/>(main.py:110)"}
    
    CheckTermination -->|"Yes"| End["break<br/>(main.py:111)"]
    CheckTermination -->|"No"| LogEpisode["writer.add_scalar('reward/train', ...)<br/>(main.py:113)"]
    
    LogEpisode --> CheckEval{"i_episode % 10 == 0 and args.eval?<br/>(main.py:116)"}
    
    CheckEval -->|"Yes"| EvalLoop["Evaluation Loop<br/>(main.py:119-135)"]
    CheckEval -->|"No"| EpisodeLoop
    
    EvalLoop --> EpisodeLoop
    
    End --> CloseEnv["env.close()<br/>(main.py:141)"]
```

**Diagram: Complete Training Loop Control Flow**

This flowchart illustrates the nested loop structure in [main.py](), showing the episode loop ([main.py:72]()), step loop ([main.py:78]()), and update loop ([main.py:86]()). Key decision points include the random exploration phase ([main.py:79]()), memory size check ([main.py:84]()), termination condition ([main.py:110]()), and evaluation trigger ([main.py:116]()).

Sources: [main.py:68-141]()

## Training Phases

The training loop operates in two distinct phases based on `total_numsteps`:

### Phase 1: Random Exploration (Steps 0 to `start_steps`)

During the first `args.start_steps` steps (default: 10,000), actions are sampled uniformly from the environment's action space to provide diverse initial experiences:

```python
if args.start_steps > total_numsteps:
    action = env.action_space.sample()  # Sample random action
```

This phase populates the replay buffer with exploratory data before policy-guided learning begins. The agent's parameters are still updated during this phase if `len(memory) > args.batch_size`.

Sources: [main.py:79-80]()

### Phase 2: Policy-Guided Exploration (Steps `start_steps` to `num_steps`)

After the initial exploration phase, actions are selected by the SAC agent's policy:

```python
else:
    action = agent.select_action(state)  # Sample action from policy
```

The `select_action()` method uses the current policy network to produce actions with exploration noise (for Gaussian policies) or deterministically (for evaluation).

Sources: [main.py:81-82]()

## Core Training Loop Components

### Episode Loop

The outer loop iterates over episodes using `itertools.count(1)`, which generates an infinite sequence starting from 1. Each episode begins with `env.reset()` and continues until the environment signals `done` or `total_numsteps` exceeds `args.num_steps`:

| Variable | Purpose | Initialization |
|----------|---------|----------------|
| `i_episode` | Episode counter | `itertools.count(1)` |
| `episode_reward` | Cumulative reward for current episode | 0.0 |
| `episode_steps` | Steps taken in current episode | 0 |
| `state` | Current environment state | `env.reset()` |

Sources: [main.py:72-76]()

### Step Loop

Within each episode, a `while not done` loop executes environment steps:

1. **Action Selection**: Choose action via random sampling or policy
2. **Parameter Updates**: If memory contains enough samples, update agent parameters `updates_per_step` times
3. **Environment Step**: Execute action and receive next state, reward, and done signal
4. **Memory Storage**: Store transition in replay buffer
5. **State Update**: Set `state = next_state` for next iteration

Sources: [main.py:78-108]()

### Update Loop

The parameter update loop executes `args.updates_per_step` times (default: 1) per environment step, but only when `len(memory) > args.batch_size`:

```mermaid
sequenceDiagram
    participant Main as "main.py:86-95"
    participant Agent as "agent.update_parameters()"
    participant Memory as "memory variable"
    participant Writer as "writer variable"
    
    Main->>Memory: "Sample batch_size experiences"
    Memory-->>Agent: "Batch of transitions"
    Agent->>Agent: "Compute losses and update networks"
    Agent-->>Main: "critic_1_loss, critic_2_loss, policy_loss, ent_loss, alpha"
    Main->>Writer: "add_scalar('loss/critic_1', critic_1_loss, updates)"
    Main->>Writer: "add_scalar('loss/critic_2', critic_2_loss, updates)"
    Main->>Writer: "add_scalar('loss/policy', policy_loss, updates)"
    Main->>Writer: "add_scalar('loss/entropy_loss', ent_loss, updates)"
    Main->>Writer: "add_scalar('entropy_temprature/alpha', alpha, updates)"
    Main->>Main: "updates += 1"
```

**Diagram: Parameter Update and Logging Sequence**

The update loop in [main.py:86-95]() samples a batch from `memory`, calls `agent.update_parameters()`, receives loss values, logs them to `writer`, and increments the `updates` counter. This sequence repeats `updates_per_step` times per environment step.

Sources: [main.py:84-95]()

## Experience Storage

After each environment step, a transition tuple is stored in the replay buffer:

```python
memory.push(state, action, reward, next_state, mask)
```

The `mask` variable implements a special handling for time limit terminations:

```python
mask = 1 if episode_steps == env._max_episode_steps else float(not done)
```

This follows the Spinning Up implementation to distinguish between "true" terminal states and artificial terminations due to time limits. When an episode ends due to time limits (`episode_steps == env._max_episode_steps`), `mask=1` signals to the agent that this is not a terminal state for value function updates.

Sources: [main.py:102-106]()

## Global Counters

The training loop maintains several global counters:

| Counter | Scope | Purpose | Incremented At |
|---------|-------|---------|----------------|
| `total_numsteps` | Entire training run | Total environment steps across all episodes | After each `env.step()` ([main.py:99]()) |
| `updates` | Entire training run | Number of gradient updates performed | After each `update_parameters()` call ([main.py:95]()) |
| `episode_steps` | Single episode | Steps in current episode | After each `env.step()` ([main.py:98]()) |
| `episode_reward` | Single episode | Cumulative reward in current episode | After each `env.step()` ([main.py:100]()) |
| `i_episode` | Entire training run | Episode number | Automatically by `itertools.count()` |

The training terminates when `total_numsteps > args.num_steps`, checked at [main.py:110]().

Sources: [main.py:69-70, 72, 73-74, 98-100, 110]()

## Logging Strategy

The training loop logs metrics to TensorBoard through the `writer` variable:

### Training Metrics (Logged Every Episode)

- `reward/train`: Episode reward, logged after each episode completes ([main.py:113]())
- Printed to console: Episode number, total steps, episode steps, and reward ([main.py:114]())

### Loss Metrics (Logged Every Update)

When `len(memory) > args.batch_size`, losses are logged after each `update_parameters()` call:

- `loss/critic_1`: Critic network 1 loss ([main.py:90]())
- `loss/critic_2`: Critic network 2 loss ([main.py:91]())
- `loss/policy`: Policy network loss ([main.py:92]())
- `loss/entropy_loss`: Entropy tuning loss (if `automatic_entropy_tuning=True`) ([main.py:93]())
- `entropy_temprature/alpha`: Current alpha value ([main.py:94]())

### Evaluation Metrics (Logged Every 10 Episodes)

When `i_episode % 10 == 0` and `args.eval=True`, the agent is evaluated for 10 episodes without exploration, and the average reward is logged as `avg_reward/test` ([main.py:116-135]()).

Sources: [main.py:90-94, 113, 135]()

## Evaluation Protocol

The evaluation procedure at [main.py:116-139]() differs from training in several key ways:

| Aspect | Training | Evaluation |
|--------|----------|------------|
| Action Selection | `agent.select_action(state)` | `agent.select_action(state, evaluate=True)` |
| Exploration | Stochastic (for Gaussian policy) | Deterministic (mean action) |
| Memory Storage | Yes (`memory.push()`) | No |
| Parameter Updates | Yes (if conditions met) | No |
| Number of Episodes | Until `total_numsteps > num_steps` | Fixed 10 episodes |
| Metric Logged | `reward/train` per episode | `avg_reward/test` (average over 10) |

The `evaluate=True` parameter passed to `select_action()` at [main.py:124]() signals the agent to use deterministic action selection (mean of Gaussian policy or direct deterministic output).

Sources: [main.py:116-139]()

## TensorBoard Writer Initialization

The TensorBoard `SummaryWriter` is initialized with a timestamped directory name that includes key configuration information:

```python
writer = SummaryWriter('runs/{}_SAC_{}_{}_{}'.format(
    datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S"), 
    args.env_name,
    args.policy, 
    "autotune" if args.automatic_entropy_tuning else ""))
```

This creates a log directory path like: `runs/2024-01-15_14-30-45_SAC_HalfCheetah-v2_Gaussian_autotune/`

The directory name encodes:
- Timestamp for run identification
- Environment name
- Policy type (Gaussian or Deterministic)
- Whether automatic entropy tuning is enabled

Sources: [main.py:61-63]()

## Relationship to Other Components

```mermaid
graph LR
    MainLoop["main.py<br/>Training Loop"]
    
    subgraph "Instantiated Objects"
        EnvObj["env<br/>(Gym environment)"]
        AgentObj["agent<br/>(SAC instance)"]
        MemoryObj["memory<br/>(ReplayMemory instance)"]
        WriterObj["writer<br/>(SummaryWriter instance)"]
    end
    
    subgraph "Calls to Other Modules"
        SelectAction["agent.select_action(state)<br/>(main.py:82, 124)"]
        UpdateParams["agent.update_parameters(memory, batch_size, updates)<br/>(main.py:88)"]
        MemPush["memory.push(state, action, reward, next_state, mask)<br/>(main.py:106)"]
        TBLog["writer.add_scalar(...)<br/>(main.py:90-94, 113, 135)"]
    end
    
    MainLoop -->|"creates"| EnvObj
    MainLoop -->|"creates"| AgentObj
    MainLoop -->|"creates"| MemoryObj
    MainLoop -->|"creates"| WriterObj
    
    MainLoop -->|"invokes"| SelectAction
    MainLoop -->|"invokes"| UpdateParams
    MainLoop -->|"invokes"| MemPush
    MainLoop -->|"invokes"| TBLog
    
    SelectAction -.->|"defined in"| AgentObj
    UpdateParams -.->|"defined in"| AgentObj
    MemPush -.->|"defined in"| MemoryObj
    TBLog -.->|"defined in"| WriterObj
```

**Diagram: main.py's Role as Orchestrator**

The [main.py]() module serves as a thin orchestration layer. It creates instances of external components (Gym environment, SAC agent, ReplayMemory, TensorBoard writer) and coordinates their interaction through method calls. The actual implementation logic resides in the instantiated objects.

For detailed information about:
- Initialization logic and argument parsing: See [Initialization and Setup](#3.1)
- Step-by-step training loop mechanics: See [Training Loop Flow](#3.2)
- Evaluation and logging implementation: See [Evaluation and Logging](#3.3)
- SAC agent's internal methods: See [SAC Agent](#4)
- ReplayMemory implementation: See [Replay Memory](#6)

Sources: [main.py:1-143]()

---

# Page: Initialization and Setup

# Initialization and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the initialization phase that occurs before the training loop begins in `main.py`. This phase includes argument parsing, environment creation, random seed configuration, and instantiation of the core components (SAC agent, replay memory, and TensorBoard writer).

For details about the training loop itself, see [Training Loop Flow](#3.2). For configuration options and their effects on the algorithm, see [Command-Line Arguments](#8.1).

---

## Overview of Initialization Process

The initialization process in [main.py:1-70]() sets up all components required for training. This includes parsing command-line arguments, creating the Gym environment, initializing random seeds for reproducibility, instantiating the SAC agent with policy and critic networks, setting up TensorBoard logging, and creating the replay memory buffer.

**Initialization Flow**

```mermaid
flowchart TD
    Start["main.py execution"]
    Parse["argparse.ArgumentParser<br/>(lines 11-47)"]
    Env["gym.make(args.env_name)<br/>(line 51)"]
    Seeds["Set random seeds<br/>(lines 52-56)"]
    Agent["SAC(obs_space, action_space, args)<br/>(line 59)"]
    Writer["SummaryWriter(runs/...)<br/>(lines 62-63)"]
    Memory["ReplayMemory(replay_size, seed)<br/>(line 66)"]
    Init["Initialize counters<br/>(lines 69-70)"]
    Loop["Enter training loop<br/>(line 72)"]
    
    Start --> Parse
    Parse --> Env
    Env --> Seeds
    Seeds --> Agent
    Agent --> Writer
    Writer --> Memory
    Memory --> Init
    Init --> Loop
```

**Sources:** [main.py:1-72]()

---

## Argument Parsing

The script uses Python's `argparse` module to define and parse command-line arguments. The parser is created at [main.py:11]() and configured with 15 different arguments that control every aspect of training.

**Argument Parser Configuration**

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--env-name` | str | "HalfCheetah-v2" | Mujoco Gym environment name |
| `--policy` | str | "Gaussian" | Policy type: Gaussian or Deterministic |
| `--eval` | bool | True | Enable periodic evaluation |
| `--gamma` | float | 0.99 | Discount factor (γ) |
| `--tau` | float | 0.005 | Target smoothing coefficient (τ) |
| `--lr` | float | 0.0003 | Learning rate for all optimizers |
| `--alpha` | float | 0.2 | Temperature parameter (α) |
| `--automatic_entropy_tuning` | bool | False | Enable automatic α tuning |
| `--seed` | int | 123456 | Random seed for reproducibility |
| `--batch_size` | int | 256 | Batch size for updates |
| `--num_steps` | int | 1000001 | Maximum training steps |
| `--hidden_size` | int | 256 | Hidden layer size for networks |
| `--updates_per_step` | int | 1 | Network updates per environment step |
| `--start_steps` | int | 10000 | Random exploration steps before using policy |
| `--target_update_interval` | int | 1 | Target network update frequency |
| `--replay_size` | int | 1000000 | Replay buffer capacity |
| `--cuda` | flag | False | Enable CUDA acceleration |

The parser is invoked at [main.py:47]() with `args = parser.parse_args()`, returning an `args` namespace object that is passed to various components during initialization.

**Sources:** [main.py:11-47](), [README.md:49-80]()

---

## Environment Creation and Seeding

The Gym environment is created at [main.py:51]() using the environment name specified in `args.env_name`. The default environment is `"HalfCheetah-v2"`, a continuous control task from the MuJoCo physics simulator.

```mermaid
flowchart LR
    Args["args.env_name<br/>(default: 'HalfCheetah-v2')"]
    Make["gym.make(args.env_name)<br/>(line 51)"]
    Env["env object<br/>(OpenAI Gym environment)"]
    EnvSeed["env.seed(args.seed)<br/>(line 52)"]
    ActionSeed["env.action_space.seed(args.seed)<br/>(line 53)"]
    
    Args --> Make
    Make --> Env
    Env --> EnvSeed
    EnvSeed --> ActionSeed
```

The environment is seeded twice:
1. **Environment seed** [main.py:52](): Seeds the environment's internal random number generator, ensuring reproducible state transitions and reset states
2. **Action space seed** [main.py:53](): Seeds the action space's random sampling, ensuring reproducible random actions during exploration

**Sources:** [main.py:49-53]()

---

## Random Seed Configuration

To ensure full reproducibility, three different random number generators are seeded with `args.seed` (default: 123456):

**Random Seed Initialization Points**

```mermaid
graph TD
    Seed["args.seed<br/>(line 29, default: 123456)"]
    EnvRNG["env.seed(args.seed)<br/>Environment RNG<br/>(line 52)"]
    ActionRNG["env.action_space.seed(args.seed)<br/>Action space RNG<br/>(line 53)"]
    TorchRNG["torch.manual_seed(args.seed)<br/>PyTorch RNG<br/>(line 55)"]
    NumpyRNG["np.random.seed(args.seed)<br/>NumPy RNG<br/>(line 56)"]
    
    Seed --> EnvRNG
    Seed --> ActionRNG
    Seed --> TorchRNG
    Seed --> NumpyRNG
```

| RNG | Line | Purpose |
|-----|------|---------|
| `env.seed()` | 52 | Environment dynamics and resets |
| `env.action_space.seed()` | 53 | Random action sampling |
| `torch.manual_seed()` | 55 | Neural network weight initialization and training |
| `np.random.seed()` | 56 | NumPy operations (e.g., replay buffer sampling) |

**Sources:** [main.py:52-56]()

---

## SAC Agent Instantiation

The SAC agent is created at [main.py:59]() by instantiating the `SAC` class from [sac.py](). The agent constructor receives three arguments:

```python
agent = SAC(env.observation_space.shape[0], env.action_space, args)
```

**Agent Initialization Parameters**

```mermaid
flowchart LR
    ObsSpace["env.observation_space.shape[0]<br/>State dimension<br/>(e.g., 17 for HalfCheetah)"]
    ActionSpace["env.action_space<br/>Box(low, high, shape)<br/>(e.g., 6-dim for HalfCheetah)"]
    Args["args<br/>Namespace object<br/>with all parsed arguments"]
    
    Constructor["SAC(__init__)<br/>(sac.py)"]
    
    ObsSpace --> Constructor
    ActionSpace --> Constructor
    Args --> Constructor
    
    Constructor --> Policy["Policy network<br/>(Gaussian or Deterministic)"]
    Constructor --> Critics["Dual Q-networks<br/>(QNetwork)"]
    Constructor --> Targets["Target Q-networks"]
    Constructor --> Optimizers["Adam optimizers"]
```

The `SAC` class constructor internally:
1. Determines the policy type from `args.policy` ("Gaussian" or "Deterministic")
2. Initializes policy, critic, and target networks
3. Creates optimizers for each network
4. Sets up automatic entropy tuning if `args.automatic_entropy_tuning` is True
5. Moves networks to CUDA if `args.cuda` is True

For details on the agent's internal structure, see [Agent Architecture](#4.1).

**Sources:** [main.py:59]()

---

## TensorBoard Writer Setup

TensorBoard logging is configured at [main.py:62-63]() by creating a `SummaryWriter` instance:

```python
writer = SummaryWriter('runs/{}_SAC_{}_{}_{}'.format(
    datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S"), 
    args.env_name,
    args.policy, 
    "autotune" if args.automatic_entropy_tuning else ""))
```

**TensorBoard Directory Naming Convention**

```mermaid
flowchart LR
    Timestamp["datetime.now()<br/>e.g., '2024-01-15_14-30-45'"]
    EnvName["args.env_name<br/>e.g., 'HalfCheetah-v2'"]
    Policy["args.policy<br/>'Gaussian' or 'Deterministic'"]
    Autotune["args.automatic_entropy_tuning<br/>'autotune' or ''"]
    
    DirName["runs/2024-01-15_14-30-45_SAC_HalfCheetah-v2_Gaussian_autotune"]
    
    Timestamp --> DirName
    EnvName --> DirName
    Policy --> DirName
    Autotune --> DirName
    
    DirName --> LogFiles["TensorBoard event files"]
```

The directory name encodes:
- **Timestamp**: When training started (for organizing multiple runs)
- **Environment**: Which task is being solved
- **Policy type**: Stochastic (Gaussian) or deterministic
- **Auto-tuning status**: Whether automatic entropy tuning is enabled

This naming scheme allows easy identification and comparison of different experimental configurations. The `writer` object is used throughout training to log losses, rewards, and hyperparameters (see [Evaluation and Logging](#3.3)).

**Sources:** [main.py:61-63]()

---

## Replay Memory Instantiation

The replay buffer is created at [main.py:66]():

```python
memory = ReplayMemory(args.replay_size, args.seed)
```

**ReplayMemory Initialization**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `capacity` | `args.replay_size` (default: 1,000,000) | Maximum number of transitions stored |
| `seed` | `args.seed` (default: 123456) | Random seed for reproducible sampling |

```mermaid
graph TD
    Capacity["args.replay_size<br/>(line 43, default: 1000000)"]
    Seed["args.seed<br/>(line 29, default: 123456)"]
    Constructor["ReplayMemory.__init__<br/>(replay_memory.py)"]
    
    Capacity --> Constructor
    Seed --> Constructor
    
    Constructor --> Buffer["self.buffer = []<br/>Empty list (circular buffer)"]
    Constructor --> Position["self.position = 0<br/>Current write index"]
    Constructor --> RNG["random.seed(seed)<br/>For sampling"]
    
    Buffer --> Ready["Ready to store transitions<br/>via memory.push()"]
```

The `ReplayMemory` instance implements a circular buffer that stores transitions `(state, action, reward, next_state, mask)`. It provides two key methods:
- `push()`: Adds a transition to the buffer [main.py:106]()
- `sample()`: Returns a random batch for training [main.py:88]()

For implementation details, see [Replay Memory](#6).

**Sources:** [main.py:66](), [replay_memory.py]()

---

## Training Loop Counters Initialization

Before entering the training loop, two counters are initialized at [main.py:69-70]():

```python
total_numsteps = 0
updates = 0
```

**Counter Variables**

| Variable | Initial Value | Purpose |
|----------|---------------|---------|
| `total_numsteps` | 0 | Total environment steps across all episodes |
| `updates` | 0 | Total network update iterations |

```mermaid
flowchart TD
    Init["Initialization<br/>(lines 69-70)"]
    TotalSteps["total_numsteps = 0<br/>Counts env.step() calls"]
    Updates["updates = 0<br/>Counts agent.update_parameters() calls"]
    
    Init --> TotalSteps
    Init --> Updates
    
    TotalSteps --> CheckTermination["Used to check<br/>total_numsteps > args.num_steps<br/>(line 110)"]
    TotalSteps --> LogProgress["Used in console output<br/>(line 114)"]
    
    Updates --> LogLosses["Used as TensorBoard x-axis<br/>for loss curves<br/>(lines 90-94)"]
    Updates --> PassToAgent["Passed to<br/>agent.update_parameters()<br/>(line 88)"]
```

These counters serve distinct purposes:
- **`total_numsteps`**: Determines when to stop training (`args.num_steps` limit), when to switch from random to policy actions (`args.start_steps`), and provides progress information in logs
- **`updates`**: Provides the x-axis for TensorBoard scalar logging and is passed to the agent for target network update scheduling

**Sources:** [main.py:69-70]()

---

## Initialization Sequence Summary

The complete initialization sequence produces the following system state:

```mermaid
flowchart TB
    subgraph "Initialized Components (Ready for Training Loop)"
        E["env<br/>Gym environment<br/>(seeded)"]
        A["agent<br/>SAC instance<br/>(networks + optimizers)"]
        M["memory<br/>ReplayMemory<br/>(empty buffer)"]
        W["writer<br/>SummaryWriter<br/>(logging directory)"]
        Counters["total_numsteps = 0<br/>updates = 0"]
    end
    
    subgraph "Configuration"
        Args["args<br/>Parsed arguments"]
    end
    
    Args -.configures.-> E
    Args -.configures.-> A
    Args -.configures.-> M
    Args -.configures.-> W
    
    LoopEntry["for i_episode in itertools.count(1):<br/>(line 72)"]
    
    E --> LoopEntry
    A --> LoopEntry
    M --> LoopEntry
    W --> LoopEntry
    Counters --> LoopEntry
```

At this point (after [main.py:70]()), all components are ready and the execution proceeds to the main training loop at [main.py:72](). The loop begins with episode 1 and continues until `total_numsteps` exceeds `args.num_steps`.

**Sources:** [main.py:1-72]()

---

## Key Initialization Characteristics

### Modularity
Each component is initialized independently with its own configuration parameters. The `args` namespace serves as a centralized configuration object passed to constructors that need it.

### Reproducibility
All random number generators (environment, action space, PyTorch, NumPy) are seeded with the same value, ensuring deterministic behavior when running with the same `--seed` argument.

### Extensibility
The initialization process follows a straightforward linear sequence without complex dependencies, making it easy to add new components or modify existing ones.

### Lazy Initialization
The neural network weights inside the `SAC` agent are not initialized until the first forward pass. The replay memory buffer is empty and will be filled during training. This defers expensive operations until they are actually needed.

**Sources:** [main.py:11-70](), [pyproject.toml:10-15]()

---

# Page: Training Loop Flow

# Training Loop Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [replay_memory.py](replay_memory.py)

</details>



## Purpose and Scope

This page details the core training loop implementation in [main.py:68-141](), explaining the nested episode and step loops, action selection logic, parameter update timing, and experience collection mechanism. This page focuses specifically on the loop structure and execution flow during training.

For information about initialization that occurs before the training loop, see [Initialization and Setup](#3.1). For details about the periodic evaluation mechanism and logging, see [Evaluation and Logging](#3.3). For the internal update mechanics of the SAC agent, see [Parameter Updates](#4.3).

---

## Loop Structure Overview

The training loop consists of two nested loops with a total step budget controlled by `--num_steps` (default: 1,000,000 steps):

| Loop Level | Variable | Purpose | Termination Condition |
|------------|----------|---------|----------------------|
| Outer | `i_episode` | Iterates through episodes | `total_numsteps > args.num_steps` |
| Inner | implicit (`while not done`) | Steps within an episode | Episode terminates (`done=True`) |

```mermaid
graph TD
    Init["Initialization Phase<br/>(lines 49-66)"]
    EpisodeStart["Episode Loop Start<br/>i_episode in itertools.count(1)<br/>(line 72)"]
    Reset["env.reset()<br/>(line 76)"]
    StepLoop["Step Loop<br/>while not done<br/>(line 78)"]
    ActionSelect["Action Selection<br/>(lines 79-82)"]
    Update["Parameter Updates<br/>(lines 84-95)"]
    EnvStep["env.step(action)<br/>(line 97)"]
    MemoryPush["memory.push(...)<br/>(line 106)"]
    StateUpdate["state = next_state<br/>(line 108)"]
    CheckDone{{"done?"}}
    CheckSteps{{"total_numsteps ><br/>args.num_steps?"}}
    LogReward["Log Episode Reward<br/>(line 113)"]
    Eval["Evaluation<br/>(lines 116-139)"]
    Break["Break from Loop<br/>(line 111)"]
    
    Init --> EpisodeStart
    EpisodeStart --> Reset
    Reset --> StepLoop
    StepLoop --> ActionSelect
    ActionSelect --> Update
    Update --> EnvStep
    EnvStep --> MemoryPush
    MemoryPush --> StateUpdate
    StateUpdate --> CheckDone
    CheckDone -->|"not done"| StepLoop
    CheckDone -->|"done"| CheckSteps
    CheckSteps -->|"yes"| Break
    CheckSteps -->|"no"| LogReward
    LogReward --> Eval
    Eval --> EpisodeStart
```

**Diagram: Overall Training Loop Structure**

The training loop uses `itertools.count(1)` to generate an unbounded sequence of episode numbers, with explicit breaking logic based on the total step count [main.py:72]().

**Sources:** [main.py:68-141]()

---

## Episode Loop

Each episode begins with an environment reset and continues until the episode terminates naturally or the maximum episode length is reached.

### Episode Initialization

```mermaid
graph LR
    EpisodeStart["Episode Start<br/>(line 72)"]
    InitVars["Initialize:<br/>episode_reward = 0<br/>episode_steps = 0<br/>done = False<br/>(lines 73-75)"]
    Reset["state = env.reset()<br/>(line 76)"]
    
    EpisodeStart --> InitVars --> Reset
```

**Diagram: Episode Initialization Sequence**

At the start of each episode [main.py:72-76]():
- `episode_reward`: Accumulates rewards within the episode
- `episode_steps`: Counts steps taken in the episode
- `done`: Boolean flag indicating episode termination
- `state`: Initial observation from `env.reset()`

### Episode Termination

After each episode completes, the system:
1. Checks if total step budget is exhausted [main.py:110-111]()
2. Logs episode reward to TensorBoard [main.py:113]()
3. Prints episode summary [main.py:114]()
4. Conditionally triggers evaluation (every 10 episodes) [main.py:116]()

**Sources:** [main.py:72-114]()

---

## Step Loop

The inner step loop executes actions, collects experiences, and updates the agent until the episode terminates.

### Action Selection Logic

The implementation uses a two-phase exploration strategy:

```mermaid
graph TD
    Start["Action Selection<br/>(lines 79-82)"]
    CheckSteps{{"total_numsteps <<br/>args.start_steps?"}}
    Random["action =<br/>env.action_space.sample()<br/>(line 80)"]
    Policy["action =<br/>agent.select_action(state)<br/>(line 82)"]
    
    Start --> CheckSteps
    CheckSteps -->|"yes<br/>(< 10,000 by default)"| Random
    CheckSteps -->|"no"| Policy
```

**Diagram: Action Selection Decision Flow**

| Phase | Condition | Action Source | Purpose |
|-------|-----------|---------------|---------|
| **Warmup** | `total_numsteps < args.start_steps` | `env.action_space.sample()` | Fill replay buffer with diverse experiences |
| **Training** | `total_numsteps >= args.start_steps` | `agent.select_action(state)` | Policy-guided exploration |

The warmup phase defaults to 10,000 steps (`--start_steps 10000`) [main.py:39-40](). During this phase, random actions ensure the replay buffer contains diverse transitions before policy training begins.

**Sources:** [main.py:79-82](), [main.py:39-40]()

### Parameter Update Timing

Parameter updates occur conditionally based on replay buffer size:

```mermaid
graph TD
    CheckMemory{{"len(memory) ><br/>args.batch_size?"}}
    Skip["Skip Updates"]
    UpdateLoop["for i in range<br/>(args.updates_per_step):<br/>(line 86)"]
    Update["critic_1_loss,<br/>critic_2_loss,<br/>policy_loss,<br/>ent_loss,<br/>alpha =<br/>agent.update_parameters<br/>(memory, args.batch_size, updates)<br/>(line 88)"]
    Log["Log Losses to<br/>TensorBoard<br/>(lines 90-94)"]
    IncrementUpdates["updates += 1<br/>(line 95)"]
    
    CheckMemory -->|"no"| Skip
    CheckMemory -->|"yes<br/>(> 256 by default)"| UpdateLoop
    UpdateLoop --> Update
    Update --> Log
    Log --> IncrementUpdates
    IncrementUpdates -->|"repeat<br/>updates_per_step times"| Update
```

**Diagram: Parameter Update Execution Flow**

The update mechanism [main.py:84-95]() has the following characteristics:

| Aspect | Implementation | Default Value |
|--------|----------------|---------------|
| **Trigger Condition** | `len(memory) > args.batch_size` | 256 samples |
| **Updates Per Step** | `args.updates_per_step` iterations | 1 |
| **Update Counter** | `updates` variable tracks total updates | Starts at 0 |
| **Return Values** | Five scalars: two critic losses, policy loss, entropy loss, alpha | - |

The `updates` variable [main.py:70]() serves as a global counter for TensorBoard logging, tracking the total number of parameter updates across all episodes. The `updates_per_step` argument [main.py:37-38]() allows multiple gradient steps per environment step for improved sample efficiency.

**Sources:** [main.py:84-95](), [main.py:37-38](), [main.py:70]()

### Environment Interaction

After action selection and optional parameter updates, the system interacts with the environment:

```mermaid
sequenceDiagram
    participant Loop as "Step Loop"
    participant Env as "gym.Env"
    participant Memory as "ReplayMemory"
    
    Loop->>Env: "env.step(action)"
    Note over Env: "Execute action<br/>Simulate physics"
    Env->>Loop: "next_state, reward, done, _"
    Note over Loop: "episode_steps += 1<br/>total_numsteps += 1<br/>episode_reward += reward<br/>(lines 98-100)"
    
    Note over Loop: "Compute mask:<br/>mask = 1 if episode_steps == env._max_episode_steps<br/>else float(not done)<br/>(line 104)"
    
    Loop->>Memory: "memory.push(state, action,<br/>reward, next_state, mask)"
    Note over Loop: "state = next_state<br/>(line 108)"
```

**Diagram: Environment Interaction and Experience Storage**

#### Step Execution

The `env.step(action)` call [main.py:97]() returns:
- `next_state`: Next observation from the environment
- `reward`: Scalar reward signal
- `done`: Boolean indicating episode termination
- `_`: Info dictionary (unused in this implementation)

#### Counter Updates

Three counters are updated after each step [main.py:98-100]():
- `episode_steps`: Local episode step counter
- `total_numsteps`: Global step counter (used for termination)
- `episode_reward`: Cumulative reward for the episode

#### Mask Computation

The mask computation [main.py:104]() handles time-limit-based termination:

```python
mask = 1 if episode_steps == env._max_episode_steps else float(not done)
```

| Condition | Mask Value | Meaning |
|-----------|------------|---------|
| `episode_steps == env._max_episode_steps` | `1.0` | Time limit reached, not a true terminal state |
| `done == True` (natural termination) | `0.0` | True terminal state |
| `done == False` (ongoing) | `1.0` | Non-terminal state |

This follows the recommendation from OpenAI Spinning Up to ignore artificial "done" signals from time limits, as these don't represent true terminal states in the MDP. The mask is stored in the replay buffer and used during Q-value updates to compute the target correctly.

**Sources:** [main.py:97-108](), [main.py:102-104]()

---

## Complete Step Execution Sequence

The following diagram shows the complete sequence of operations within a single environment step:

```mermaid
graph TD
    StepStart["Step Start<br/>(line 78: while not done)"]
    ActionSelect{{"total_numsteps <<br/>args.start_steps?"}}
    RandomAction["action = env.action_space.sample()"]
    PolicyAction["action = agent.select_action(state)"]
    
    CheckMemory{{"len(memory) ><br/>args.batch_size?"}}
    UpdatesLoop["for i in range(updates_per_step):"]
    UpdateParams["agent.update_parameters<br/>(memory, batch_size, updates)"]
    LogLosses["Log losses to TensorBoard"]
    
    EnvStep["next_state, reward,<br/>done, _ = env.step(action)"]
    UpdateCounters["episode_steps += 1<br/>total_numsteps += 1<br/>episode_reward += reward"]
    ComputeMask["mask = 1 if episode_steps == max_steps<br/>else float(not done)"]
    MemoryPush["memory.push(state, action,<br/>reward, next_state, mask)"]
    StateTransition["state = next_state"]
    
    CheckDone{{"done?"}}
    
    StepStart --> ActionSelect
    ActionSelect -->|"yes"| RandomAction
    ActionSelect -->|"no"| PolicyAction
    RandomAction --> CheckMemory
    PolicyAction --> CheckMemory
    
    CheckMemory -->|"no"| EnvStep
    CheckMemory -->|"yes"| UpdatesLoop
    UpdatesLoop --> UpdateParams
    UpdateParams --> LogLosses
    LogLosses -->|"repeat<br/>updates_per_step times"| UpdateParams
    LogLosses -->|"done"| EnvStep
    
    EnvStep --> UpdateCounters
    UpdateCounters --> ComputeMask
    ComputeMask --> MemoryPush
    MemoryPush --> StateTransition
    StateTransition --> CheckDone
    
    CheckDone -->|"not done"| StepStart
    CheckDone -->|"done"| EpisodeEnd["Episode End"]
```

**Diagram: Complete Single-Step Execution Flow**

**Sources:** [main.py:78-108]()

---

## Loop Control Variables

The training loop maintains several state variables:

| Variable | Scope | Purpose | Initialization | Update Location |
|----------|-------|---------|----------------|-----------------|
| `i_episode` | Episode loop | Episode counter | `itertools.count(1)` | Implicit (iterator) |
| `total_numsteps` | Global | Total environment steps across all episodes | `0` [line 69]() | `+= 1` per step [line 99]() |
| `updates` | Global | Total parameter updates | `0` [line 70]() | `+= 1` per update [line 95]() |
| `episode_reward` | Episode | Cumulative reward for current episode | `0` [line 73]() | `+= reward` per step [line 100]() |
| `episode_steps` | Episode | Steps taken in current episode | `0` [line 74]() | `+= 1` per step [line 98]() |
| `done` | Episode | Episode termination flag | `False` [line 75]() | From `env.step()` [line 97]() |
| `state` | Episode | Current environment state | `env.reset()` [line 76]() | `= next_state` [line 108]() |

### Termination Logic

The training loop terminates when [main.py:110-111]():

```python
if total_numsteps > args.num_steps:
    break
```

This check occurs after each episode completes, meaning the actual step count may exceed `args.num_steps` by at most one episode's length.

**Sources:** [main.py:69-76](), [main.py:97-100](), [main.py:108](), [main.py:110-111]()

---

## Memory Management

### Experience Storage

Each step's transition is stored in the replay buffer [main.py:106]():

```python
memory.push(state, action, reward, next_state, mask)
```

The `ReplayMemory` class implements a circular buffer with capacity `args.replay_size` (default: 1,000,000). See [Replay Memory](#6) for implementation details.

### Sampling for Updates

When updates occur, experiences are sampled uniformly [main.py:88]():

```python
agent.update_parameters(memory, args.batch_size, updates)
```

The `agent.update_parameters()` method internally calls `memory.sample(args.batch_size)` to retrieve a random batch of transitions. The default batch size is 256 [main.py:31-32]().

**Sources:** [main.py:106](), [main.py:88](), [main.py:31-32](), [replay_memory.py:19-22]()

---

## Key Configuration Parameters

The following command-line arguments directly control the training loop behavior:

| Argument | Default | Effect on Training Loop |
|----------|---------|------------------------|
| `--num_steps` | 1,000,001 | Total step budget before termination |
| `--start_steps` | 10,000 | Duration of random exploration phase |
| `--batch_size` | 256 | Minimum buffer size before updates begin |
| `--updates_per_step` | 1 | Number of gradient steps per environment step |
| `--seed` | 123456 | Random seed for environment and numpy |

These parameters are parsed at [main.py:11-47]() and affect the control flow throughout [main.py:68-141]().

**Sources:** [main.py:11-47](), [main.py:33-40](), [main.py:79-82](), [main.py:84-95]()

---

# Page: Evaluation and Logging

# Evaluation and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This page documents the evaluation and logging mechanisms in the main training loop. It covers the TensorBoard integration for metrics visualization, the logged metrics during training, and the periodic evaluation protocol that assesses policy performance with deterministic actions. For details about the overall training loop flow and action selection during training, see [Training Loop Flow](#3.2).

## TensorBoard Setup

The TensorBoard writer is initialized at the start of the training process to enable real-time monitoring of training metrics and evaluation results.

### Writer Initialization

The `SummaryWriter` is created with a timestamped directory path that includes the environment name, policy type, and entropy tuning mode:

[main.py:61-63]()

The directory structure follows this pattern:
```
runs/YYYY-MM-DD_HH-MM-SS_<env-name>_SAC_<policy-type>_<autotune|>
```

For example: `runs/2023-01-15_14-30-45_HalfCheetah-v2_SAC_Gaussian_autotune`

This naming convention allows for easy comparison of different training runs with different hyperparameters or configurations.

**Sources:** [main.py:61-63]()

## Training Metrics Logging

During the training phase, metrics are logged continuously as the agent updates its parameters. These metrics provide insight into the learning process and help diagnose training issues.

### Loss Components

After each parameter update, four loss components and the entropy temperature are logged to TensorBoard:

[main.py:90-94]()

The following diagram shows the flow of metric logging during parameter updates:

```mermaid
graph TD
    UpdateParams["agent.update_parameters()"]
    Returns["Returns: critic_1_loss, critic_2_loss,<br/>policy_loss, ent_loss, alpha"]
    
    Log1["writer.add_scalar('loss/critic_1', ...)"]
    Log2["writer.add_scalar('loss/critic_2', ...)"]
    Log3["writer.add_scalar('loss/policy', ...)"]
    Log4["writer.add_scalar('loss/entropy_loss', ...)"]
    Log5["writer.add_scalar('entropy_temprature/alpha', ...)"]
    
    Counter["updates counter<br/>(x-axis)"]
    
    UpdateParams --> Returns
    Returns --> Log1
    Returns --> Log2
    Returns --> Log3
    Returns --> Log4
    Returns --> Log5
    
    Counter --> Log1
    Counter --> Log2
    Counter --> Log3
    Counter --> Log4
    Counter --> Log5
    
    style UpdateParams fill:#f9f9f9
    style Returns fill:#f9f9f9
    style Counter fill:#f0f0f0
```

**Metrics Logged During Training Updates:**

| Metric Name | TensorBoard Path | Description | X-Axis Counter |
|-------------|------------------|-------------|----------------|
| Critic 1 Loss | `loss/critic_1` | Loss for first Q-network | `updates` |
| Critic 2 Loss | `loss/critic_2` | Loss for second Q-network | `updates` |
| Policy Loss | `loss/policy` | Policy network loss | `updates` |
| Entropy Loss | `loss/entropy_loss` | Loss for entropy tuning (when enabled) | `updates` |
| Alpha | `entropy_temprature/alpha` | Current entropy temperature coefficient | `updates` |

The `updates` counter increments after each call to `update_parameters`, which may occur multiple times per environment step depending on `args.updates_per_step`.

**Sources:** [main.py:86-95]()

### Episode Reward Logging

At the end of each training episode, the cumulative episode reward is logged:

[main.py:113-114]()

This metric uses the episode number (`i_episode`) as the x-axis, providing a different temporal resolution than the update-based metrics.

**Sources:** [main.py:113-114]()

## Periodic Evaluation Mechanism

The evaluation mechanism runs periodically to assess policy performance in a controlled setting that differs from the training mode.

### Evaluation Trigger Condition

Evaluation is triggered when two conditions are met:

[main.py:116]()

1. The episode number is a multiple of 10
2. The `args.eval` flag is set to `True` (default: `True`)

### Evaluation Protocol

The evaluation protocol consists of the following steps:

```mermaid
flowchart TD
    Start["i_episode % 10 == 0<br/>AND args.eval == True"]
    Init["Initialize:<br/>avg_reward = 0<br/>episodes = 10"]
    LoopStart["For each of 10 episodes"]
    Reset["state = env.reset()"]
    InnerLoop["Episode loop:<br/>while not done"]
    SelectAction["action = agent.select_action(state, evaluate=True)"]
    Step["next_state, reward, done = env.step(action)"]
    Accumulate["episode_reward += reward"]
    NextState["state = next_state"]
    AddToAvg["avg_reward += episode_reward"]
    CalcAvg["avg_reward /= episodes"]
    Log["writer.add_scalar('avg_reward/test', avg_reward, i_episode)"]
    Print["Print test results"]
    
    Start -->|Yes| Init
    Init --> LoopStart
    LoopStart --> Reset
    Reset --> InnerLoop
    InnerLoop --> SelectAction
    SelectAction --> Step
    Step --> Accumulate
    Accumulate --> NextState
    NextState --> InnerLoop
    InnerLoop -->|done| AddToAvg
    AddToAvg --> LoopStart
    LoopStart -->|All 10 done| CalcAvg
    CalcAvg --> Log
    Log --> Print
    
    style Start fill:#f9f9f9
    style SelectAction fill:#f0f0f0
    style Log fill:#f0f0f0
```

**Evaluation Characteristics:**

| Aspect | Training Mode | Evaluation Mode |
|--------|--------------|-----------------|
| Action Selection | `agent.select_action(state)` | `agent.select_action(state, evaluate=True)` |
| Stochasticity | Stochastic (Gaussian) or deterministic | Deterministic (mean action for Gaussian) |
| Number of Episodes | Continuous until done | Fixed at 10 episodes |
| Memory Storage | Transitions stored in replay buffer | No storage |
| Parameter Updates | Yes | No |

The key difference is the `evaluate=True` parameter passed to `select_action` [main.py:124](), which instructs the agent to use deterministic action selection. For Gaussian policies, this returns the mean action without sampling; for Deterministic policies, it suppresses exploration noise.

**Sources:** [main.py:116-139]()

### Evaluation Metrics

The evaluation results are logged and printed:

[main.py:135-139]()

The metric `avg_reward/test` represents the average reward across 10 evaluation episodes, using the episode number as the x-axis (same scale as training rewards for easy comparison).

**Sources:** [main.py:135-139]()

## Metrics Organization

The following table summarizes all logged metrics, their update frequencies, and their purposes:

| Metric Path | Update Frequency | X-Axis | Purpose | Lines |
|-------------|------------------|--------|---------|-------|
| `loss/critic_1` | Every parameter update | `updates` | Monitor first critic learning | [main.py:90]() |
| `loss/critic_2` | Every parameter update | `updates` | Monitor second critic learning | [main.py:91]() |
| `loss/policy` | Every parameter update | `updates` | Monitor policy learning | [main.py:92]() |
| `loss/entropy_loss` | Every parameter update | `updates` | Monitor entropy tuning | [main.py:93]() |
| `entropy_temprature/alpha` | Every parameter update | `updates` | Track entropy coefficient | [main.py:94]() |
| `reward/train` | Every training episode | `i_episode` | Monitor training performance | [main.py:113]() |
| `avg_reward/test` | Every 10 episodes | `i_episode` | Evaluate policy performance | [main.py:135]() |

### Update Frequency Considerations

The `updates` counter progresses at a different rate than `i_episode`:
- `updates` increments by `args.updates_per_step` (default: 1) for each environment step after the replay buffer has sufficient samples
- `i_episode` increments once per complete episode

This means that loss metrics and episode rewards have different temporal resolutions and cannot be directly correlated without accounting for the number of environment steps per episode.

**Sources:** [main.py:86-95](), [main.py:113](), [main.py:135]()

## Code Entity Reference

The following code entities are directly involved in evaluation and logging:

```mermaid
graph LR
    Writer["writer: SummaryWriter<br/>(initialized at main.py:62)"]
    Agent["agent: SAC<br/>(initialized at main.py:59)"]
    
    AddScalar1["writer.add_scalar()<br/>(training losses)"]
    AddScalar2["writer.add_scalar()<br/>(episode rewards)"]
    AddScalar3["writer.add_scalar()<br/>(test rewards)"]
    
    SelectAction1["agent.select_action(state)<br/>(training)"]
    SelectAction2["agent.select_action(state, evaluate=True)<br/>(evaluation)"]
    
    UpdateParams["agent.update_parameters()<br/>(returns losses and alpha)"]
    
    Writer --> AddScalar1
    Writer --> AddScalar2
    Writer --> AddScalar3
    
    Agent --> SelectAction1
    Agent --> SelectAction2
    Agent --> UpdateParams
    
    UpdateParams --> AddScalar1
    SelectAction2 --> AddScalar3
    
    style Writer fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Key Variables:**

- `writer`: `torch.utils.tensorboard.SummaryWriter` instance [main.py:62]()
- `updates`: Global counter for parameter updates [main.py:70](), [main.py:95]()
- `i_episode`: Episode counter from `itertools.count(1)` [main.py:72]()
- `total_numsteps`: Global step counter [main.py:69](), [main.py:99]()

**Sources:** [main.py:62](), [main.py:59](), [main.py:69-70](), [main.py:72]()

## Console Output

In addition to TensorBoard logging, the training loop prints progress information to the console:

**Training Progress** [main.py:114]():
```
Episode: {i_episode}, total numsteps: {total_numsteps}, episode steps: {episode_steps}, reward: {episode_reward}
```

**Evaluation Results** [main.py:137-139]():
```
----------------------------------------
Test Episodes: {episodes}, Avg. Reward: {avg_reward}
----------------------------------------
```

These console outputs provide immediate feedback during training without requiring TensorBoard to be running.

**Sources:** [main.py:114](), [main.py:137-139]()

---

# Page: SAC Agent

# SAC Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page documents the `SAC` class implementation in [sac.py](), which serves as the core learning algorithm in this repository. The `SAC` class encapsulates the Soft Actor-Critic algorithm, managing the policy network, critic networks, target networks, optimizers, and the complete training loop for the agent.

For details on the neural network architectures used by the SAC agent (GaussianPolicy, DeterministicPolicy, QNetwork), see [Neural Network Models](#5). For information about the training orchestration and environment interaction, see [Main Training Loop](#3).

## Class Overview

The `SAC` class is defined in [sac.py:9-138]() and implements the Soft Actor-Critic algorithm. It serves as the central learning component that:

- Maintains policy and critic networks with their corresponding target networks
- Implements the SAC update equations for policy improvement and value estimation
- Manages automatic entropy tuning when enabled
- Provides action selection for both training and evaluation
- Handles model checkpointing for persistence

```mermaid
graph TB
    subgraph "SAC Class Components"
        Init["__init__()<br/>sac.py:10-42"]
        SelectAction["select_action()<br/>sac.py:44-50"]
        UpdateParams["update_parameters()<br/>sac.py:52-104"]
        SaveCkpt["save_checkpoint()<br/>sac.py:107-117"]
        LoadCkpt["load_checkpoint()<br/>sac.py:120-137"]
    end
    
    subgraph "Managed Networks"
        Policy["self.policy<br/>GaussianPolicy or<br/>DeterministicPolicy"]
        Critic["self.critic<br/>QNetwork (dual Q)"]
        CriticTarget["self.critic_target<br/>QNetwork (target)"]
    end
    
    subgraph "Optimizers"
        PolicyOpt["self.policy_optim<br/>Adam"]
        CriticOpt["self.critic_optim<br/>Adam"]
        AlphaOpt["self.alpha_optim<br/>Adam (if auto-tune)"]
    end
    
    Init -->|creates| Policy
    Init -->|creates| Critic
    Init -->|creates| CriticTarget
    Init -->|creates| PolicyOpt
    Init -->|creates| CriticOpt
    Init -->|creates| AlphaOpt
    
    SelectAction -->|uses| Policy
    UpdateParams -->|updates| Policy
    UpdateParams -->|updates| Critic
    UpdateParams -->|soft_update| CriticTarget
    
    SaveCkpt -->|saves| Policy
    SaveCkpt -->|saves| Critic
    SaveCkpt -->|saves| CriticTarget
    
    LoadCkpt -->|restores| Policy
    LoadCkpt -->|restores| Critic
    LoadCkpt -->|restores| CriticTarget
```

**Sources:** [sac.py:1-138]()

## Initialization

The `SAC` class constructor [sac.py:10-42]() accepts three parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `action_space` | gym.Space | Action space object from the environment |
| `args` | Namespace | Configuration arguments from argparse |

### Key Initialization Steps

The constructor performs the following initialization sequence:

1. **Hyperparameter Assignment** [sac.py:12-18]():
   - `self.gamma`: Discount factor for future rewards
   - `self.tau`: Soft update coefficient for target networks
   - `self.alpha`: Entropy regularization coefficient
   - `self.policy_type`: Either "Gaussian" or "Deterministic"
   - `self.target_update_interval`: Frequency of target network updates
   - `self.automatic_entropy_tuning`: Boolean flag for adaptive entropy

2. **Device Configuration** [sac.py:20]():
   - `self.device`: Set to CUDA if available and requested, otherwise CPU

3. **Critic Networks** [sac.py:22-26]():
   - `self.critic`: Main QNetwork with dual Q-functions
   - `self.critic_optim`: Adam optimizer for critic
   - `self.critic_target`: Target network initialized via `hard_update()`

4. **Policy Network** [sac.py:28-42]():
   - Conditional initialization based on `self.policy_type`
   - For "Gaussian": Creates `GaussianPolicy` with optional automatic entropy tuning
   - For "Deterministic": Creates `DeterministicPolicy` with `alpha=0`

```mermaid
flowchart TD
    Start["SAC.__init__()"]
    Start --> Hyperparams["Store hyperparameters<br/>gamma, tau, alpha, etc."]
    Hyperparams --> Device["Set device<br/>CUDA or CPU"]
    Device --> Critic["Create critic networks<br/>QNetwork + target"]
    Critic --> PolicyCheck{"policy_type?"}
    
    PolicyCheck -->|"Gaussian"| GaussianBranch["Create GaussianPolicy"]
    GaussianBranch --> EntropyCheck{"automatic_entropy_tuning?"}
    EntropyCheck -->|True| AutoEntropy["Setup auto-tuning<br/>target_entropy = -dim(A)<br/>log_alpha + optimizer"]
    EntropyCheck -->|False| CreateOptim["Create policy_optim"]
    AutoEntropy --> CreateOptim
    
    PolicyCheck -->|"Deterministic"| DetBranch["Create DeterministicPolicy<br/>Set alpha=0<br/>Disable auto-tuning"]
    DetBranch --> CreateOptim
    
    CreateOptim --> End["Initialization complete"]
```

**Sources:** [sac.py:10-42](), [model.py:64-112](), [model.py:114-152]()

## Core Components

The SAC agent maintains several key components that work together to implement the algorithm:

### Network Architecture

| Component | Class | Parameters | Purpose |
|-----------|-------|------------|---------|
| `self.policy` | `GaussianPolicy` or `DeterministicPolicy` | `num_inputs`, `action_dim`, `hidden_size` | Generates actions from states |
| `self.critic` | `QNetwork` | `num_inputs`, `action_dim`, `hidden_size` | Outputs dual Q-values Q1(s,a) and Q2(s,a) |
| `self.critic_target` | `QNetwork` | Same as critic | Stabilizes learning via soft updates |

### Optimizers

All networks use the Adam optimizer [sac.py:23,36,42]():
- `self.critic_optim`: Updates `self.critic` parameters
- `self.policy_optim`: Updates `self.policy` parameters  
- `self.alpha_optim`: Updates `self.log_alpha` (only when automatic entropy tuning is enabled)

### Hyperparameters

| Parameter | Typical Value | Role |
|-----------|---------------|------|
| `self.gamma` | 0.99 | Discount factor for future rewards in Bellman backup |
| `self.tau` | 0.005 (soft) or 1.0 (hard) | Target network update coefficient |
| `self.alpha` | 0.2 (fixed) or learned | Entropy regularization weight |
| `self.target_update_interval` | 1 (soft) or 1000 (hard) | Steps between target updates |

**Sources:** [sac.py:10-42]()

## Action Selection

The `select_action()` method [sac.py:44-50]() provides action selection for both training and evaluation modes:

```python
def select_action(self, state, evaluate=False):
    state = torch.FloatTensor(state).to(self.device).unsqueeze(0)
    if evaluate is False:
        action, _, _ = self.policy.sample(state)
    else:
        _, _, action = self.policy.sample(state)
    return action.detach().cpu().numpy()[0]
```

The method delegates to `self.policy.sample()`, which returns a 3-tuple:
- For `GaussianPolicy` [model.py:94-106](): `(action, log_prob, mean)`
  - Training mode: Uses stochastic action (first element)
  - Evaluation mode: Uses mean action (third element)
- For `DeterministicPolicy` [model.py:141-146](): `(action+noise, 0, mean)`
  - Training mode: Adds exploration noise
  - Evaluation mode: Returns deterministic mean

For detailed action selection mechanics, see [Action Selection](#4.2).

**Sources:** [sac.py:44-50](), [model.py:94-106](), [model.py:141-146]()

## Parameter Updates

The `update_parameters()` method [sac.py:52-104]() implements the core SAC learning algorithm. It performs a complete training step using a batch of experiences sampled from replay memory.

### Update Flow

```mermaid
flowchart TD
    Start["update_parameters(memory, batch_size, updates)"]
    Start --> Sample["Sample batch from memory<br/>states, actions, rewards, next_states, masks"]
    Sample --> ToTensor["Convert to FloatTensor<br/>Move to device"]
    
    ToTensor --> CriticUpdate["Critic Update"]
    CriticUpdate --> ComputeTarget["Compute Q-targets<br/>with target network"]
    ComputeTarget --> CriticLoss["Compute MSE loss<br/>qf1_loss + qf2_loss"]
    CriticLoss --> BackwardCritic["Backward + optimize<br/>critic_optim.step()"]
    
    BackwardCritic --> PolicyUpdate["Policy Update"]
    PolicyUpdate --> SamplePolicy["Sample actions from policy<br/>pi, log_pi = policy.sample()"]
    SamplePolicy --> PolicyLoss["Compute policy loss<br/>(alpha * log_pi - min_Q)"]
    PolicyLoss --> BackwardPolicy["Backward + optimize<br/>policy_optim.step()"]
    
    BackwardPolicy --> EntropyCheck{"automatic_entropy_tuning?"}
    EntropyCheck -->|True| AlphaUpdate["Update alpha<br/>alpha_loss computation<br/>alpha_optim.step()"]
    EntropyCheck -->|False| IntervalCheck{"updates % target_update_interval == 0?"}
    AlphaUpdate --> IntervalCheck
    
    IntervalCheck -->|True| TargetUpdate["soft_update()<br/>critic_target <- critic"]
    IntervalCheck -->|False| Return["Return losses"]
    TargetUpdate --> Return
```

### Update Equations

The implementation follows the SAC algorithm with these key equations:

**Critic Loss** [sac.py:62-74]():
```
Target: y = r + γ(1-done) * [min(Q1_target, Q2_target) - α * log_π(a'|s')]
Loss: JQ = MSE(Q1(s,a), y) + MSE(Q2(s,a), y)
```

**Policy Loss** [sac.py:76-85]():
```
Jπ = E[α * log_π(a|s) - min(Q1(s,a), Q2(s,a))]
```

**Entropy Loss** [sac.py:87-94]() (when automatic tuning enabled):
```
Jα = E[-log(α) * (log_π(a|s) + target_entropy)]
```

The method returns a 5-tuple of loss values for logging: `(qf1_loss, qf2_loss, policy_loss, alpha_loss, alpha_value)`.

For detailed explanation of the update equations and their derivation, see [Parameter Updates](#4.3).

**Sources:** [sac.py:52-104](), [utils.py:22-28]()

## Target Network Updates

Target networks stabilize learning by providing slowly-changing Q-value estimates. The SAC agent supports two update strategies:

### Soft Updates

When `tau` is small (e.g., 0.005) and `target_update_interval=1`, the agent performs soft updates every step [sac.py:101-102]():

```python
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```

The `soft_update()` function [utils.py:22-24]() blends target and current parameters:
```
θ_target = (1 - τ) * θ_target + τ * θ_current
```

### Hard Updates

When `tau=1.0` and `target_update_interval` is large (e.g., 1000), the agent performs periodic hard copies [utils.py:26-28]():
```
θ_target = θ_current
```

| Update Type | `tau` | `target_update_interval` | Behavior |
|-------------|-------|--------------------------|----------|
| Soft | 0.005 | 1 | Continuous smooth updates every step |
| Hard | 1.0 | 1000 | Full copy every 1000 steps |

**Sources:** [sac.py:101-102](), [utils.py:22-28]()

## Model Persistence

The SAC agent provides checkpoint saving and loading functionality for model persistence.

### Saving Checkpoints

The `save_checkpoint()` method [sac.py:107-117]() saves all network parameters and optimizer states:

```python
def save_checkpoint(self, env_name, suffix="", ckpt_path=None):
    if ckpt_path is None:
        ckpt_path = "checkpoints/sac_checkpoint_{}_{}".format(env_name, suffix)
    torch.save({
        'policy_state_dict': self.policy.state_dict(),
        'critic_state_dict': self.critic.state_dict(),
        'critic_target_state_dict': self.critic_target.state_dict(),
        'critic_optimizer_state_dict': self.critic_optim.state_dict(),
        'policy_optimizer_state_dict': self.policy_optim.state_dict()
    }, ckpt_path)
```

**Saved Components:**
- Policy network parameters
- Critic network parameters (including both Q1 and Q2)
- Target critic parameters
- Critic optimizer state (Adam momentum buffers)
- Policy optimizer state

### Loading Checkpoints

The `load_checkpoint()` method [sac.py:120-137]() restores a saved checkpoint:

| Parameter | Purpose |
|-----------|---------|
| `ckpt_path` | Path to the checkpoint file |
| `evaluate` | If True, sets networks to eval mode; if False, sets to train mode |

The method restores all network parameters and optimizer states, then sets the appropriate mode (training or evaluation) for all networks.

For checkpoint usage in the training pipeline, see [Model Persistence](#4.4).

**Sources:** [sac.py:107-137]()

## Algorithm Variants

The SAC class supports multiple algorithmic variants based on initialization parameters:

```mermaid
graph LR
    subgraph "Configuration Space"
        PolicyType["policy_type<br/>args.policy"]
        Tau["tau<br/>args.tau"]
        Interval["target_update_interval<br/>args.target_update_interval"]
        AutoTune["automatic_entropy_tuning<br/>args.automatic_entropy_tuning"]
    end
    
    subgraph "Variant 1: Standard SAC"
        V1Policy["GaussianPolicy"]
        V1Update["Soft Updates<br/>tau=0.005, interval=1"]
        V1Entropy["Auto-tuned α"]
    end
    
    subgraph "Variant 2: SAC Hard Updates"
        V2Policy["GaussianPolicy"]
        V2Update["Hard Updates<br/>tau=1.0, interval=1000"]
        V2Entropy["Fixed or auto-tuned α"]
    end
    
    subgraph "Variant 3: Deterministic SAC"
        V3Policy["DeterministicPolicy"]
        V3Update["Hard Updates<br/>tau=1.0, interval=1000"]
        V3Entropy["α = 0 (disabled)"]
    end
    
    PolicyType -->|Gaussian| V1Policy
    PolicyType -->|Gaussian| V2Policy
    PolicyType -->|Deterministic| V3Policy
    
    Tau --> V1Update
    Interval --> V1Update
    Tau --> V2Update
    Interval --> V2Update
    Tau --> V3Update
    Interval --> V3Update
```

### Variant Comparison

| Variant | Policy Type | Target Updates | Entropy | Use Case |
|---------|-------------|----------------|---------|----------|
| Standard SAC | Gaussian | Soft (τ=0.005) | Auto-tuned | Default, best for most tasks |
| SAC Hard Updates | Gaussian | Hard (every 1000 steps) | Fixed or auto-tuned | Alternative stability approach |
| Deterministic SAC | Deterministic | Hard (every 1000 steps) | Disabled (α=0) | Similar to TD3/DDPG |

The variant is determined by the combination of:
- `args.policy`: "Gaussian" or "Deterministic" [sac.py:16]()
- `args.tau`: Controls blend rate [sac.py:13]()
- `args.target_update_interval`: Steps between updates [sac.py:17]()
- `args.automatic_entropy_tuning`: Enables adaptive entropy [sac.py:18]()

For detailed configuration options and their effects, see [Configuration and Variants](#8).

**Sources:** [sac.py:10-42](), [sac.py:101-102]()

## Integration with Training Loop

The SAC agent integrates into the main training loop as follows:

```mermaid
sequenceDiagram
    participant Main as main.py
    participant SAC as SAC Agent
    participant Memory as ReplayMemory
    participant Env as Gym Environment
    
    Main->>SAC: __init__(num_inputs, action_space, args)
    Note over SAC: Initialize networks, optimizers
    
    loop Training Episode
        Main->>Env: reset()
        Env->>Main: state
        
        loop Episode Steps
            Main->>SAC: select_action(state, evaluate=False)
            SAC->>Main: action
            Main->>Env: step(action)
            Env->>Main: next_state, reward, done
            Main->>Memory: push(state, action, reward, next_state, done)
            
            alt len(memory) > batch_size
                Main->>SAC: update_parameters(memory, batch_size, updates)
                SAC->>Memory: sample(batch_size)
                Memory->>SAC: batch
                Note over SAC: Update critics<br/>Update policy<br/>Update α (if enabled)<br/>Update targets
                SAC->>Main: losses (qf1, qf2, policy, alpha, alpha_value)
            end
        end
    end
    
    Main->>SAC: save_checkpoint(env_name, suffix)
    Note over SAC: Save all networks + optimizers
```

The main training loop (see [Main Training Loop](#3)) creates the SAC agent during initialization, calls `select_action()` for action selection, and calls `update_parameters()` to perform learning updates using batches sampled from replay memory.

**Sources:** [sac.py:1-138]()

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)

</details>



## Purpose and Scope

This document describes the internal structure and components of the SAC agent class. It covers the neural networks, optimizers, hyperparameters, and configuration that comprise the agent's architecture. For information about how the agent selects actions, see [Action Selection](#4.2). For details on the parameter update logic, see [Parameter Updates](#4.3). For model persistence mechanisms, see [Model Persistence](#4.4).

## Overview

The SAC agent is implemented in the `SAC` class [sac.py:9-138](). The agent's architecture consists of four main neural network components and their associated optimizers, configured during initialization based on command-line arguments.

## Core Components

The SAC agent maintains the following components:

| Component | Type | Purpose | Trainable |
|-----------|------|---------|-----------|
| `self.critic` | `QNetwork` | Dual Q-functions for state-action value estimation | Yes |
| `self.critic_target` | `QNetwork` | Target Q-networks for stable TD learning | No (soft-updated) |
| `self.policy` | `GaussianPolicy` or `DeterministicPolicy` | Action selection network | Yes |
| `self.log_alpha` | `torch.Tensor` | Log of entropy coefficient (optional) | Yes (if auto-tuned) |

Each trainable component has an associated Adam optimizer stored in `self.critic_optim`, `self.policy_optim`, and optionally `self.alpha_optim`.

Sources: [sac.py:22-42]()

## Initialization Architecture

The agent is initialized through the `__init__` method, which takes three parameters: `num_inputs` (state dimension), `action_space` (Gym action space), and `args` (configuration object).

### SAC Agent Component Initialization

```mermaid
graph TB
    Init["SAC.__init__()<br/>(num_inputs, action_space, args)"]
    
    subgraph "Configuration Parameters"
        Gamma["self.gamma = args.gamma"]
        Tau["self.tau = args.tau"]
        Alpha["self.alpha = args.alpha"]
        PolicyType["self.policy_type = args.policy"]
        TargetInterval["self.target_update_interval"]
        AutoTune["self.automatic_entropy_tuning"]
        Device["self.device = cuda or cpu"]
    end
    
    subgraph "Critic Networks"
        Critic["self.critic = QNetwork()<br/>num_inputs, action_dim, hidden_size"]
        CriticOpt["self.critic_optim = Adam(lr=args.lr)"]
        CriticTarget["self.critic_target = QNetwork()"]
        HardUpdate["hard_update(critic_target, critic)"]
    end
    
    subgraph "Policy Selection"
        CondPolicy{"policy_type == 'Gaussian'?"}
        GaussPath["GaussianPolicy Path"]
        DetermPath["DeterministicPolicy Path"]
    end
    
    subgraph "Gaussian Configuration"
        GaussPolicy["self.policy = GaussianPolicy()"]
        GaussPolicyOpt["self.policy_optim = Adam(lr=args.lr)"]
        CondAuto{"automatic_entropy_tuning?"}
        TargetEnt["self.target_entropy = -dim(A)"]
        LogAlpha["self.log_alpha = zeros(1, grad=True)"]
        AlphaOpt["self.alpha_optim = Adam(lr=args.lr)"]
    end
    
    subgraph "Deterministic Configuration"
        DetPolicy["self.policy = DeterministicPolicy()"]
        DetPolicyOpt["self.policy_optim = Adam(lr=args.lr)"]
        AlphaZero["self.alpha = 0"]
        AutoFalse["self.automatic_entropy_tuning = False"]
    end
    
    Init --> Gamma
    Init --> Tau
    Init --> Alpha
    Init --> PolicyType
    Init --> TargetInterval
    Init --> AutoTune
    Init --> Device
    
    Init --> Critic
    Critic --> CriticOpt
    Critic --> CriticTarget
    CriticTarget --> HardUpdate
    
    Init --> CondPolicy
    CondPolicy -->|Yes| GaussPath
    CondPolicy -->|No| DetermPath
    
    GaussPath --> GaussPolicy
    GaussPolicy --> GaussPolicyOpt
    GaussPath --> CondAuto
    CondAuto -->|Yes| TargetEnt
    TargetEnt --> LogAlpha
    LogAlpha --> AlphaOpt
    
    DetermPath --> DetPolicy
    DetPolicy --> DetPolicyOpt
    DetermPath --> AlphaZero
    DetermPath --> AutoFalse
```

Sources: [sac.py:10-42]()

## Network Architecture Details

### Critic Network Structure

The agent uses a single `QNetwork` instance that internally implements dual Q-functions (Q1 and Q2) to mitigate overestimation bias. The critic and its target are initialized identically:

- **Input**: State dimension (`num_inputs`) + action dimension (`action_space.shape[0]`)
- **Hidden layers**: Two layers of size `args.hidden_size` (default 256)
- **Output**: Two separate Q-values (one from each Q-function)
- **Initialization**: Xavier uniform for weights, zero for biases [model.py:11-14]()

The target network `self.critic_target` is created as a copy of `self.critic` using `hard_update()` [sac.py:25-26](). This ensures both networks start with identical parameters.

Sources: [sac.py:22-26](), [model.py:34-61]()

### Policy Network Structure

The policy network architecture depends on the `args.policy` configuration:

#### Gaussian Policy

When `policy_type == "Gaussian"` [sac.py:28]():

- **Network**: `GaussianPolicy(num_inputs, action_dim, hidden_size, action_space)`
- **Architecture**: Two hidden layers of size `args.hidden_size`, followed by separate heads for mean and log standard deviation
- **Output**: Stochastic actions via reparameterization trick
- **Action space**: Automatically rescales actions to match environment bounds using `action_scale` and `action_bias` [model.py:81-84]()

Sources: [sac.py:35-36](), [model.py:64-111]()

#### Deterministic Policy

When `policy_type == "Deterministic"` [sac.py:38]():

- **Network**: `DeterministicPolicy(num_inputs, action_dim, hidden_size, action_space)`
- **Architecture**: Two hidden layers of size `args.hidden_size`, followed by a mean head
- **Output**: Deterministic actions with additive Gaussian noise
- **Alpha**: Automatically set to 0 [sac.py:39]() since entropy regularization is not used
- **Action space**: Rescales actions similarly to Gaussian policy [model.py:130-133]()

Sources: [sac.py:38-42](), [model.py:114-152]()

## Configuration Parameters

The agent stores several hyperparameters that control its behavior:

| Parameter | Source | Default | Purpose |
|-----------|--------|---------|---------|
| `self.gamma` | `args.gamma` | 0.99 | Discount factor for future rewards |
| `self.tau` | `args.tau` | 0.005 | Soft update coefficient for target networks |
| `self.alpha` | `args.alpha` | 0.2 | Entropy regularization coefficient |
| `self.policy_type` | `args.policy` | "Gaussian" | Policy network type |
| `self.target_update_interval` | `args.target_update_interval` | 1 | Steps between target network updates |
| `self.automatic_entropy_tuning` | `args.automatic_entropy_tuning` | False | Whether to automatically tune alpha |
| `self.device` | `args.cuda` | "cuda" if available | Device for tensor operations |

Sources: [sac.py:12-20]()

## Automatic Entropy Tuning Architecture

When `automatic_entropy_tuning` is enabled with a Gaussian policy, the agent adds three additional components:

1. **`self.target_entropy`** [sac.py:31](): Target entropy value set to `-dim(A)` (negative action dimension)
2. **`self.log_alpha`** [sac.py:32](): Learnable log of entropy coefficient, initialized to zero (α = 1.0)
3. **`self.alpha_optim`** [sac.py:33](): Adam optimizer for `log_alpha`

The use of `log_alpha` instead of `alpha` directly ensures that the entropy coefficient remains positive during optimization.

Sources: [sac.py:30-33]()

## Component Relationships

### SAC Agent Internal Dependencies

```mermaid
graph TB
    subgraph "SAC Agent (sac.py)"
        Agent["SAC instance"]
        
        subgraph "Hyperparameters"
            Gamma["self.gamma"]
            Tau["self.tau"]
            Alpha["self.alpha"]
            TargetInterval["self.target_update_interval"]
        end
        
        subgraph "Networks"
            Policy["self.policy<br/>(GaussianPolicy or<br/>DeterministicPolicy)"]
            Critic["self.critic<br/>(QNetwork with Q1 and Q2)"]
            CriticTarget["self.critic_target<br/>(QNetwork copy)"]
            LogAlpha["self.log_alpha<br/>(optional)"]
        end
        
        subgraph "Optimizers"
            PolicyOpt["self.policy_optim<br/>(Adam)"]
            CriticOpt["self.critic_optim<br/>(Adam)"]
            AlphaOpt["self.alpha_optim<br/>(Adam, optional)"]
        end
        
        subgraph "External Dependencies"
            QNet["QNetwork<br/>(model.py)"]
            GaussPol["GaussianPolicy<br/>(model.py)"]
            DetPol["DeterministicPolicy<br/>(model.py)"]
            SoftUpd["soft_update<br/>(utils.py)"]
            HardUpd["hard_update<br/>(utils.py)"]
        end
    end
    
    Agent --> Gamma
    Agent --> Tau
    Agent --> Alpha
    Agent --> TargetInterval
    
    Agent --> Policy
    Agent --> Critic
    Agent --> CriticTarget
    Agent --> LogAlpha
    
    Agent --> PolicyOpt
    Agent --> CriticOpt
    Agent --> AlphaOpt
    
    Critic -.instantiated from.-> QNet
    CriticTarget -.instantiated from.-> QNet
    Policy -.instantiated from.-> GaussPol
    Policy -.instantiated from.-> DetPol
    
    CriticTarget -.initialized via.-> HardUpd
    CriticTarget -.updated via.-> SoftUpd
    
    PolicyOpt -.optimizes.-> Policy
    CriticOpt -.optimizes.-> Critic
    AlphaOpt -.optimizes.-> LogAlpha
```

Sources: [sac.py:9-42]()

## Device Management

All networks and tensors are moved to the appropriate device (`self.device`) during initialization:

- **CUDA**: Used if `args.cuda` is True and GPU is available
- **CPU**: Fallback if CUDA is unavailable or disabled

The device selection occurs at [sac.py:20](), and each network is moved to the device using `.to(device=self.device)` or `.to(self.device)` [sac.py:22,25,35,41]().

Sources: [sac.py:20-42]()

## Architecture Variants

The SAC agent supports two primary architectural configurations:

### Variant 1: Gaussian SAC (Default)

```mermaid
graph LR
    subgraph "Gaussian SAC Configuration"
        Config["args.policy = 'Gaussian'"]
        
        subgraph "Components"
            GP["GaussianPolicy"]
            Q["QNetwork (dual Q)"]
            QT["QNetwork target"]
            Alpha["α (fixed or learned)"]
        end
        
        subgraph "Optional: Automatic Entropy Tuning"
            AutoTune["args.automatic_entropy_tuning = True"]
            LogAlpha["log_alpha (learnable)"]
            TargetEnt["target_entropy = -dim(A)"]
            AlphaOpt["alpha_optim"]
        end
    end
    
    Config --> GP
    Config --> Q
    Config --> QT
    Config --> Alpha
    
    AutoTune --> LogAlpha
    AutoTune --> TargetEnt
    AutoTune --> AlphaOpt
```

**Characteristics**:
- Stochastic exploration via sampling from Gaussian distribution
- Entropy regularization term in loss function
- Supports automatic entropy coefficient tuning
- Used for continuous control tasks requiring exploration

Sources: [sac.py:28-36]()

### Variant 2: Deterministic SAC

```mermaid
graph LR
    subgraph "Deterministic SAC Configuration"
        Config["args.policy = 'Deterministic'"]
        
        subgraph "Components"
            DP["DeterministicPolicy"]
            Q["QNetwork (dual Q)"]
            QT["QNetwork target"]
            AlphaZero["α = 0 (hardcoded)"]
            NoAuto["automatic_entropy_tuning = False"]
        end
        
        subgraph "Exploration"
            Noise["Additive Gaussian noise<br/>std=0.1, clipped to [-0.25, 0.25]"]
        end
    end
    
    Config --> DP
    Config --> Q
    Config --> QT
    Config --> AlphaZero
    Config --> NoAuto
    
    DP --> Noise
```

**Characteristics**:
- Deterministic actions with additive noise for exploration
- No entropy regularization (`alpha = 0`)
- Similar to TD3/DDPG algorithms
- Typically paired with hard target updates

Sources: [sac.py:38-42](), [model.py:141-146]()

## Network Parameter Counts

The total number of trainable parameters depends on the state/action dimensions and hidden layer size:

**Critic Network** (`QNetwork`):
- Q1: `(num_inputs + num_actions) * hidden_size + hidden_size * hidden_size + hidden_size * 1`
- Q2: Same as Q1
- Total (single QNetwork): `2 * [(num_inputs + num_actions + 1) * hidden_size + hidden_size^2]`

**Gaussian Policy**:
- Shared layers: `num_inputs * hidden_size + hidden_size * hidden_size`
- Mean head: `hidden_size * num_actions`
- Log std head: `hidden_size * num_actions`
- Total: `(num_inputs + 1) * hidden_size + hidden_size^2 + 2 * hidden_size * num_actions`

**Deterministic Policy**:
- Similar to Gaussian but without log_std head, so fewer parameters

With default `hidden_size=256`, the agent typically has several hundred thousand parameters.

Sources: [model.py:34-61](), [model.py:64-111](), [model.py:114-152]()

## Initialization Summary

The complete initialization sequence:

1. **Store hyperparameters** from `args` [sac.py:12-20]()
2. **Create critic network** and optimizer [sac.py:22-23]()
3. **Create target critic** and initialize with hard update [sac.py:25-26]()
4. **Branch based on policy type** [sac.py:28]()
   - **If Gaussian**: Create `GaussianPolicy`, check for automatic entropy tuning [sac.py:28-36]()
     - If auto-tuning: Create `target_entropy`, `log_alpha`, and `alpha_optim` [sac.py:30-33]()
   - **If Deterministic**: Create `DeterministicPolicy`, set `alpha=0` and disable auto-tuning [sac.py:38-42]()
5. **Create policy optimizer** [sac.py:36,42]()

All components are ready for training after initialization completes.

Sources: [sac.py:10-42]()

---

# Page: Action Selection

# Action Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)

</details>



## Purpose and Scope

This page explains how the SAC agent selects actions for execution in the environment. It covers the `select_action` method in the SAC class and the underlying policy network `sample` methods that implement stochastic and deterministic action selection strategies.

For information about the policy network architectures themselves, see [Policy Networks](#5.2). For information about how actions are used during parameter updates, see [Parameter Updates](#4.3).

---

## Overview

Action selection in the SAC agent is handled by the `select_action` method [sac.py:44-50](), which serves as the interface between the agent and the environment. This method delegates to the underlying policy network's `sample` method, which differs depending on whether a `GaussianPolicy` or `DeterministicPolicy` is used.

The key distinction in action selection is between **training mode** (exploration) and **evaluation mode** (exploitation):

| Mode | Purpose | Action Source | Exploration Strategy |
|------|---------|---------------|---------------------|
| Training | Learning optimal policy | Stochastic samples from policy | GaussianPolicy: entropy-regularized sampling<br>DeterministicPolicy: Gaussian noise |
| Evaluation | Assessing policy performance | Deterministic mean action | No randomness |

---

## The select_action Method

The `select_action` method [sac.py:44-50]() is the main entry point for action selection:

```python
def select_action(self, state, evaluate=False):
    state = torch.FloatTensor(state).to(self.device).unsqueeze(0)
    if evaluate is False:
        action, _, _ = self.policy.sample(state)
    else:
        _, _, action = self.policy.sample(state)
    return action.detach().cpu().numpy()[0]
```

### Method Behavior

1. **Input processing**: Converts the numpy state array to a PyTorch tensor and adds a batch dimension via `unsqueeze(0)` [sac.py:45]()
2. **Action selection logic**: 
   - Training mode (`evaluate=False`): Uses the first output from `policy.sample()` [sac.py:47]()
   - Evaluation mode (`evaluate=True`): Uses the third output from `policy.sample()` [sac.py:49]()
3. **Output processing**: Detaches the tensor from the computation graph, moves to CPU, converts to numpy, and removes batch dimension [sac.py:50]()

### The sample Method Return Tuple

Both `GaussianPolicy.sample` [model.py:94-106]() and `DeterministicPolicy.sample` [model.py:141-146]() return a three-element tuple:

```
(action, log_prob, mean)
```

- **Element 0 (action)**: Stochastic action for training
- **Element 1 (log_prob)**: Log probability of the action (used for entropy calculation)
- **Element 2 (mean)**: Deterministic mean action for evaluation

**Sources:** [sac.py:44-50](), [model.py:94-106](), [model.py:141-146]()

---

## Action Selection Flow

```mermaid
flowchart TD
    Start["select_action(state, evaluate)"]
    Convert["Convert state to tensor<br/>[sac.py:45]"]
    CheckMode{"evaluate<br/>flag?"}
    TrainPath["Use element 0: stochastic action<br/>[sac.py:47]"]
    EvalPath["Use element 2: mean action<br/>[sac.py:49]"]
    PolicySample["policy.sample(state)<br/>Returns (action, log_prob, mean)"]
    Output["Detach, move to CPU,<br/>convert to numpy<br/>[sac.py:50]"]
    Return["Return action array"]
    
    Start --> Convert
    Convert --> CheckMode
    CheckMode -->|False| TrainPath
    CheckMode -->|True| EvalPath
    TrainPath --> PolicySample
    EvalPath --> PolicySample
    PolicySample --> Output
    Output --> Return
```

**Sources:** [sac.py:44-50]()

---

## Gaussian Policy Action Selection

The `GaussianPolicy` [model.py:64-112]() implements stochastic action selection using a diagonal Gaussian distribution with learned mean and standard deviation.

### Sample Method Walkthrough

[model.py:94-106]()

1. **Forward pass**: Computes mean μ and log_std from the state [model.py:95]()
2. **Distribution creation**: Constructs a `Normal(mean, std)` distribution [model.py:97]()
3. **Stochastic sampling**: Uses `rsample()` for the reparameterization trick [model.py:98]()
4. **Action transformation**: Applies `tanh` squashing and rescales to action space bounds [model.py:99-100]()
5. **Log probability computation**: Adjusts for the `tanh` transformation [model.py:101-104]()
6. **Mean action**: Computes deterministic mean by applying `tanh` to μ [model.py:105]()

### Reparameterization Trick

The key line [model.py:98]() uses `normal.rsample()` instead of `normal.sample()`:

```python
x_t = normal.rsample()  # for reparameterization trick (mean + std * N(0,1))
```

This enables gradients to flow through the stochastic sampling operation by expressing it as:
```
x_t = μ + σ * ε, where ε ~ N(0,1)
```

### Action Rescaling

Actions are rescaled from the `tanh` output range [-1, 1] to the environment's action space [model.py:81-84](), [model.py:100]():

```python
action = y_t * action_scale + action_bias
```

Where:
- `action_scale = (high - low) / 2`
- `action_bias = (high + low) / 2`

**Sources:** [model.py:64-112]()

---

## Deterministic Policy Action Selection

The `DeterministicPolicy` [model.py:114-152]() implements a deterministic policy with additive exploration noise for training.

### Sample Method Walkthrough

[model.py:141-146]()

1. **Forward pass**: Computes deterministic mean action [model.py:142]()
2. **Noise generation**: Samples Gaussian noise and clips it [model.py:143-144]()
3. **Training action**: Adds noise to mean for exploration [model.py:145]()
4. **Return structure**: Returns `(action, 0, mean)` where log_prob is zero [model.py:146]()

### Exploration Noise

During training, Gaussian noise is added to the deterministic mean [model.py:143-145]():

```python
noise = self.noise.normal_(0., std=0.1)
noise = noise.clamp(-0.25, 0.25)
action = mean + noise
```

This noise is **not used during evaluation** since `select_action` uses the third return element (mean) when `evaluate=True`.

### Log Probability

The deterministic policy returns `torch.tensor(0.)` for log probability [model.py:146]() because deterministic policies have no entropy term in the SAC objective.

**Sources:** [model.py:114-152]()

---

## Code Entity Mapping

```mermaid
flowchart LR
    subgraph SAC["SAC class [sac.py]"]
        SelectAction["select_action()<br/>[lines 44-50]"]
        PolicyAttr["self.policy<br/>[line 35 or 41]"]
    end
    
    subgraph GaussianPolicyClass["GaussianPolicy [model.py:64-112]"]
        GSample["sample(state)<br/>[lines 94-106]"]
        GForward["forward(state)<br/>[lines 86-92]"]
        GRsample["normal.rsample()<br/>[line 98]"]
    end
    
    subgraph DeterministicPolicyClass["DeterministicPolicy [model.py:114-152]"]
        DSample["sample(state)<br/>[lines 141-146]"]
        DForward["forward(state)<br/>[lines 135-139]"]
        DNoise["noise.normal_(0., 0.1)<br/>[line 143]"]
    end
    
    SelectAction -->|"calls"| PolicyAttr
    PolicyAttr -->|"if policy_type=='Gaussian'"| GSample
    PolicyAttr -->|"if policy_type=='Deterministic'"| DSample
    
    GSample -->|"calls"| GForward
    GSample -->|"uses"| GRsample
    
    DSample -->|"calls"| DForward
    DSample -->|"uses"| DNoise
```

**Sources:** [sac.py:44-50](), [sac.py:28-42](), [model.py:64-112](), [model.py:114-152]()

---

## Training vs Evaluation Comparison

The following table summarizes the action selection behavior based on policy type and evaluation mode:

| Policy Type | Training Mode (`evaluate=False`) | Evaluation Mode (`evaluate=True`) |
|-------------|----------------------------------|-----------------------------------|
| **GaussianPolicy** | Stochastic sample from learned distribution<br/>• Uses `rsample()` for gradients<br/>• Entropy-regularized exploration<br/>• Different action each time | Deterministic mean action<br/>• Uses transformed mean μ<br/>• No randomness<br/>• Consistent action for same state |
| **DeterministicPolicy** | Mean + clipped Gaussian noise<br/>• Noise std=0.1, clipped to [-0.25, 0.25]<br/>• Additive exploration<br/>• Different action each time | Pure mean action<br/>• No noise added<br/>• No randomness<br/>• Consistent action for same state |

### When Training Mode is Used

Training mode action selection [sac.py:47]() is used in:
- The main training loop [main.py]() after initial random exploration
- During experience collection for the replay buffer
- When the agent needs to explore the state-action space

### When Evaluation Mode is Used

Evaluation mode action selection [sac.py:49]() is used in:
- Periodic evaluation runs to assess learning progress [main.py]()
- Final policy evaluation after training
- When deploying the learned policy in production

**Sources:** [sac.py:44-50]()

---

## Policy Type Selection

The policy type is determined during agent initialization [sac.py:28-42]():

| Policy Type | Instantiation | Alpha Behavior | Typical Use Case |
|-------------|---------------|----------------|------------------|
| `"Gaussian"` | [sac.py:35]() | Can be auto-tuned [sac.py:30-33]() | Standard SAC with entropy regularization |
| `"Deterministic"` | [sac.py:41]() | Set to 0 [sac.py:39]() | SAC variant similar to TD3/DDPG |

The policy type is specified via command-line argument `--policy` (see [Configuration and Variants](#8) for details).

**Sources:** [sac.py:16](), [sac.py:28-42]()

---

## Action Tensor Devices and Shapes

### Device Management

The `select_action` method handles device placement transparently [sac.py:45]():
1. Input state is moved to the appropriate device (`cuda` or `cpu`)
2. Policy forward pass executes on that device
3. Output action is moved back to CPU [sac.py:50]()

### Shape Transformations

| Stage | Shape | Description |
|-------|-------|-------------|
| Input state | `(state_dim,)` | Numpy array from environment |
| After `unsqueeze(0)` | `(1, state_dim)` | Batch dimension added [sac.py:45]() |
| Policy output | `(1, action_dim)` | Batched action tensor |
| After `[0]` | `(action_dim,)` | Batch dimension removed [sac.py:50]() |
| Return value | `(action_dim,)` | Numpy array for environment |

**Sources:** [sac.py:44-50]()

---

## Summary

The action selection mechanism in this SAC implementation provides a clean separation between training exploration and evaluation exploitation:

- **Interface**: The `select_action` method [sac.py:44-50]() provides a unified interface regardless of policy type
- **Flexibility**: Supports both Gaussian (stochastic) and Deterministic policies through polymorphism
- **Mode switching**: The `evaluate` flag enables easy switching between exploration and exploitation
- **Consistency**: All policies return a three-element tuple from `sample()`, ensuring uniform handling

The design allows the main training loop to remain agnostic to the specific policy implementation while providing appropriate exploration during training and deterministic behavior during evaluation.

**Sources:** [sac.py:44-50](), [model.py:64-112](), [model.py:114-152]()

---

# Page: Parameter Updates

# Parameter Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This document details the `update_parameters` method in the SAC agent, which implements the core learning algorithm of Soft Actor-Critic. This method performs gradient descent updates on the critic networks, policy network, and (optionally) the entropy coefficient. It is invoked during the training loop to learn from sampled experiences.

For information about the agent's architecture and network initialization, see [Agent Architecture](#4.1). For action selection logic during training and evaluation, see [Action Selection](#4.2). For target network update utilities, see [Utility Functions](#7).

Sources: [sac.py:52-104]()

## Method Overview

The `update_parameters` method in the `SAC` class accepts a memory buffer, batch size, and update counter. It returns five loss values for logging purposes. The method performs the following operations in sequence:

1. Sample a batch of experiences from replay memory
2. Update critic networks (Q-functions) using Bellman backup
3. Update policy network using reparameterization trick
4. Update entropy coefficient (if automatic tuning is enabled)
5. Update target networks (periodically)

```mermaid
flowchart TD
    Start["update_parameters(memory, batch_size, updates)"]
    Sample["Sample batch from memory<br/>state, action, reward, next_state, mask"]
    Convert["Convert to torch.FloatTensor<br/>Move to device"]
    
    CriticUpdate["Critic Update Phase"]
    ComputeTarget["Compute target Q-value<br/>with target networks"]
    CriticLoss["Compute MSE loss<br/>qf1_loss + qf2_loss"]
    CriticBackprop["Backward pass<br/>self.critic_optim.step()"]
    
    PolicyUpdate["Policy Update Phase"]
    SamplePolicy["Sample actions from policy<br/>policy.sample(state_batch)"]
    PolicyLoss["Compute policy loss<br/>alpha * log_pi - min_qf_pi"]
    PolicyBackprop["Backward pass<br/>self.policy_optim.step()"]
    
    EntropyCheck{"automatic_entropy_tuning?"}
    AlphaUpdate["Compute alpha_loss<br/>Update self.log_alpha"]
    AlphaSkip["alpha_loss = 0"]
    
    TargetCheck{"updates % target_update_interval == 0?"}
    TargetUpdate["soft_update(critic_target, critic, tau)"]
    TargetSkip["Skip target update"]
    
    Return["Return losses for logging"]
    
    Start --> Sample
    Sample --> Convert
    Convert --> CriticUpdate
    CriticUpdate --> ComputeTarget
    ComputeTarget --> CriticLoss
    CriticLoss --> CriticBackprop
    CriticBackprop --> PolicyUpdate
    PolicyUpdate --> SamplePolicy
    SamplePolicy --> PolicyLoss
    PolicyLoss --> PolicyBackprop
    PolicyBackprop --> EntropyCheck
    EntropyCheck -->|Yes| AlphaUpdate
    EntropyCheck -->|No| AlphaSkip
    AlphaUpdate --> TargetCheck
    AlphaSkip --> TargetCheck
    TargetCheck -->|Yes| TargetUpdate
    TargetCheck -->|No| TargetSkip
    TargetUpdate --> Return
    TargetSkip --> Return
```

**Diagram: Control flow of the `update_parameters` method**

Sources: [sac.py:52-104]()

## Batch Sampling and Preparation

The method begins by sampling a batch of experiences and converting them to PyTorch tensors on the appropriate device (CPU or CUDA).

```mermaid
flowchart LR
    Memory["memory.sample(batch_size)"]
    Tuples["(state_batch, action_batch,<br/>reward_batch, next_state_batch,<br/>mask_batch)"]
    Convert["torch.FloatTensor(...).to(device)"]
    Unsqueeze["reward_batch.unsqueeze(1)<br/>mask_batch.unsqueeze(1)"]
    Ready["Batches ready for<br/>gradient computation"]
    
    Memory --> Tuples
    Tuples --> Convert
    Convert --> Unsqueeze
    Unsqueeze --> Ready
```

**Diagram: Batch preparation pipeline**

The `mask_batch` contains values of `1 - done`, where `done` indicates episode termination. This mask ensures that the bootstrapped Q-value is zero for terminal states.

| Variable | Shape | Description |
|----------|-------|-------------|
| `state_batch` | `(batch_size, num_inputs)` | Current states |
| `action_batch` | `(batch_size, action_dim)` | Actions taken |
| `reward_batch` | `(batch_size, 1)` | Rewards received |
| `next_state_batch` | `(batch_size, num_inputs)` | Next states |
| `mask_batch` | `(batch_size, 1)` | Terminal mask (1 - done) |

Sources: [sac.py:54-60]()

## Critic Update

The critic update implements the soft Bellman backup equation with clipped double Q-learning to mitigate overestimation bias. The implementation uses two Q-networks (`qf1` and `qf2`) and maintains target networks for stability.

### Target Q-Value Computation

The target Q-value is computed using the target critic networks within a `torch.no_grad()` context to prevent gradient propagation:

```mermaid
flowchart TB
    NextState["next_state_batch"]
    Policy["self.policy.sample(next_state_batch)"]
    Actions["next_state_action, next_state_log_pi, _"]
    
    TargetCritic["self.critic_target(next_state_batch, next_state_action)"]
    QValues["qf1_next_target, qf2_next_target"]
    
    MinQ["min_qf_next_target =<br/>min(qf1_next_target, qf2_next_target)<br/>- alpha * next_state_log_pi"]
    
    Backup["next_q_value =<br/>reward_batch + mask_batch * gamma * min_qf_next_target"]
    
    NextState --> Policy
    Policy --> Actions
    Actions --> TargetCritic
    TargetCritic --> QValues
    QValues --> MinQ
    MinQ --> Backup
    
    Reward["reward_batch"] --> Backup
    Mask["mask_batch"] --> Backup
```

**Diagram: Target Q-value computation with entropy regularization**

The key aspects of the target computation are:

1. **Sample next action**: Sample an action from the policy at the next state
2. **Double Q-learning**: Compute Q-values from both target networks
3. **Minimum operator**: Take the minimum to reduce overestimation
4. **Entropy regularization**: Subtract `alpha * log_pi` to encourage exploration
5. **Bellman backup**: Add reward and discounted future value

Sources: [sac.py:62-66]()

### Critic Loss and Optimization

The critic networks are trained using mean squared error (MSE) between predicted Q-values and target Q-values:

```mermaid
flowchart LR
    Current["self.critic(state_batch, action_batch)"]
    QVals["qf1, qf2"]
    
    Target["next_q_value<br/>(computed earlier)"]
    
    Loss1["qf1_loss = MSE(qf1, next_q_value)"]
    Loss2["qf2_loss = MSE(qf2, next_q_value)"]
    Total["qf_loss = qf1_loss + qf2_loss"]
    
    Backward["self.critic_optim.zero_grad()<br/>qf_loss.backward()<br/>self.critic_optim.step()"]
    
    Current --> QVals
    QVals --> Loss1
    QVals --> Loss2
    Target --> Loss1
    Target --> Loss2
    Loss1 --> Total
    Loss2 --> Total
    Total --> Backward
```

**Diagram: Critic loss computation and backward pass**

The loss function implements the soft Q-learning objective:

**JQ = 𝔼(st,at)~D[0.5(Q(st,at) - r(st,at) - γ(𝔼st+1~p[V(st+1)]))²]**

Where V(st+1) is implicitly defined as: **V(st+1) = 𝔼a~π[Q(st+1,a) - α log π(a|st+1)]**

Sources: [sac.py:67-74]()

## Policy Update

The policy update maximizes the expected Q-value while minimizing entropy, using the reparameterization trick for low-variance gradients.

```mermaid
flowchart TB
    StateB["state_batch"]
    
    Sample["self.policy.sample(state_batch)"]
    Outputs["pi, log_pi, _"]
    
    Critic["self.critic(state_batch, pi)"]
    QVals["qf1_pi, qf2_pi"]
    
    MinQ["min_qf_pi = min(qf1_pi, qf2_pi)"]
    
    Loss["policy_loss =<br/>((alpha * log_pi) - min_qf_pi).mean()"]
    
    Backward["self.policy_optim.zero_grad()<br/>policy_loss.backward()<br/>self.policy_optim.step()"]
    
    StateB --> Sample
    Sample --> Outputs
    Outputs --> Critic
    StateB --> Critic
    Critic --> QVals
    QVals --> MinQ
    MinQ --> Loss
    Outputs --> Loss
    Loss --> Backward
```

**Diagram: Policy gradient computation using reparameterization trick**

The policy loss implements the maximum entropy reinforcement learning objective:

**Jπ = 𝔼st∼D,εt∼N[α * log π(f(εt;st)|st) − Q(st,f(εt;st))]**

Key implementation details:

1. **Reparameterization**: The policy samples actions using `policy.sample()`, which uses the reparameterization trick for differentiability
2. **Double Q-learning**: Use minimum of two Q-values to reduce bias
3. **Entropy regularization**: The term `alpha * log_pi` balances exploration and exploitation
4. **Gradient ascent**: Minimizing `(alpha * log_pi) - min_qf_pi` is equivalent to maximizing `min_qf_pi - alpha * log_pi`

Sources: [sac.py:76-85]()

## Automatic Entropy Tuning

When `self.automatic_entropy_tuning` is enabled, the entropy coefficient `alpha` is learned to match a target entropy.

```mermaid
flowchart TB
    Check{"self.automatic_entropy_tuning?"}
    
    Compute["alpha_loss =<br/>-(log_alpha * (log_pi + target_entropy).detach()).mean()"]
    
    Backward["self.alpha_optim.zero_grad()<br/>alpha_loss.backward()<br/>self.alpha_optim.step()"]
    
    UpdateAlpha["self.alpha = self.log_alpha.exp()"]
    
    ZeroLoss["alpha_loss = torch.tensor(0.)"]
    FixedAlpha["alpha remains self.alpha"]
    
    Log["alpha_tlogs = self.alpha.clone()<br/>or torch.tensor(self.alpha)"]
    
    Check -->|True| Compute
    Check -->|False| ZeroLoss
    Compute --> Backward
    Backward --> UpdateAlpha
    UpdateAlpha --> Log
    ZeroLoss --> FixedAlpha
    FixedAlpha --> Log
```

**Diagram: Automatic entropy tuning logic**

### Entropy Tuning Details

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| `self.target_entropy` | Target entropy value, set to `-dim(A)` | [sac.py:31]() |
| `self.log_alpha` | Log of entropy coefficient (learnable parameter) | [sac.py:32]() |
| `self.alpha_optim` | Adam optimizer for `log_alpha` | [sac.py:33]() |
| `alpha_loss` | Dual objective: matches entropy to target | [sac.py:88]() |

The loss function constrains the policy entropy to be greater than the target entropy:

**Jα = 𝔼at∼πt[-α log πt(at|st;α) - α H̄]**

Where:
- **H̄** is the target entropy (`self.target_entropy`)
- **log πt(at|st;α)** is the log probability (`log_pi`)
- The `.detach()` prevents gradients from flowing into the policy

The exponential parameterization (`self.alpha = self.log_alpha.exp()`) ensures `alpha` remains positive.

Sources: [sac.py:87-98]()

## Target Network Updates

Target networks are updated using either soft updates (continuous exponential moving average) or hard updates (periodic copy), depending on configuration.

```mermaid
flowchart LR
    Check{"updates % target_update_interval == 0?"}
    
    SoftUpdate["soft_update(critic_target, critic, tau)"]
    Details["For each parameter:<br/>θ' = (1 - τ)θ' + τθ"]
    
    Skip["Skip update"]
    
    Check -->|True| SoftUpdate
    Check -->|False| Skip
    SoftUpdate --> Details
```

**Diagram: Target network update logic**

### Update Strategies

The implementation supports two target update strategies controlled by `self.target_update_interval` and `self.tau`:

| Strategy | `target_update_interval` | `tau` | Description |
|----------|--------------------------|-------|-------------|
| Soft Update | 1 | 0.005 | Update every step with small coefficient |
| Hard Update | 1000 | 1.0 | Copy parameters every N steps |

The `soft_update` function is implemented in `utils.py`:

**θ'target = (1 - τ) * θ'target + τ * θsource**

This polyak averaging stabilizes training by slowly tracking the current networks.

Sources: [sac.py:101-102](), [utils.py:22-24]()

## Return Values

The `update_parameters` method returns five scalar values for monitoring training progress:

```mermaid
flowchart LR
    Return["return"]
    
    QF1["qf1_loss.item()"]
    QF2["qf2_loss.item()"]
    Policy["policy_loss.item()"]
    Alpha["alpha_loss.item()"]
    AlphaLog["alpha_tlogs.item()"]
    
    Return --> QF1
    Return --> QF2
    Return --> Policy
    Return --> Alpha
    Return --> AlphaLog
```

**Diagram: Returned loss values for logging**

| Return Value | Type | Description |
|--------------|------|-------------|
| `qf1_loss.item()` | float | MSE loss for first Q-network |
| `qf2_loss.item()` | float | MSE loss for second Q-network |
| `policy_loss.item()` | float | Policy gradient loss |
| `alpha_loss.item()` | float | Entropy coefficient loss (0 if not auto-tuning) |
| `alpha_tlogs.item()` | float | Current alpha value for logging |

These values are logged to TensorBoard by the main training loop. See [Evaluation and Logging](#3.3) for how these values are used.

Sources: [sac.py:104]()

## Parameter Update Summary

The complete parameter update process can be summarized as follows:

```mermaid
graph TB
    subgraph "Input"
        Memory["ReplayMemory"]
        BatchSize["batch_size"]
        Updates["updates counter"]
    end
    
    subgraph "Phase 1: Critic Update"
        Sample["Sample batch"]
        ComputeTarget["Compute target Q-values<br/>with target networks"]
        CriticLoss["Compute MSE loss<br/>for both Q-networks"]
        CriticGrad["Backward + optimizer step<br/>self.critic_optim"]
    end
    
    subgraph "Phase 2: Policy Update"
        PolicySample["Sample actions<br/>from current policy"]
        PolicyLoss["Compute policy loss<br/>using Q-networks"]
        PolicyGrad["Backward + optimizer step<br/>self.policy_optim"]
    end
    
    subgraph "Phase 3: Alpha Update (Optional)"
        AlphaCheck{"automatic_entropy_tuning?"}
        AlphaLoss["Compute entropy loss"]
        AlphaGrad["Backward + optimizer step<br/>self.alpha_optim"]
    end
    
    subgraph "Phase 4: Target Update (Periodic)"
        TargetCheck{"Time to update?"}
        TargetUpdate["soft_update or hard_update<br/>critic_target"]
    end
    
    subgraph "Output"
        Losses["Return 5 loss values<br/>for logging"]
    end
    
    Memory --> Sample
    BatchSize --> Sample
    Sample --> ComputeTarget
    ComputeTarget --> CriticLoss
    CriticLoss --> CriticGrad
    
    CriticGrad --> PolicySample
    PolicySample --> PolicyLoss
    PolicyLoss --> PolicyGrad
    
    PolicyGrad --> AlphaCheck
    AlphaCheck -->|Yes| AlphaLoss
    AlphaLoss --> AlphaGrad
    AlphaCheck -->|No| TargetCheck
    AlphaGrad --> TargetCheck
    
    Updates --> TargetCheck
    TargetCheck -->|Yes| TargetUpdate
    TargetCheck -->|No| Losses
    TargetUpdate --> Losses
```

**Diagram: Complete parameter update pipeline**

Sources: [sac.py:52-104]()

## Computational Considerations

### Gradient Isolation

The implementation uses `torch.no_grad()` when computing target values to prevent gradient propagation through the target networks, which is essential for training stability.

### Batch Tensors

All batch tensors are moved to the configured device (CPU or CUDA) at the beginning of the method, ensuring efficient GPU utilization if available.

### Optimizer State

Each optimizer (`critic_optim`, `policy_optim`, `alpha_optim`) maintains its own state including momentum buffers, which are preserved across updates for faster convergence.

Sources: [sac.py:52-104]()

---

# Page: Model Persistence

# Model Persistence

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sac.py](sac.py)

</details>



This document explains the checkpoint saving and loading mechanisms for the SAC agent. The persistence system allows trained models to be saved to disk and later restored for continued training or evaluation. This includes saving network parameters and optimizer states for the policy network, critic networks, and target critic network.

For information about the SAC agent's overall architecture and component initialization, see [Agent Architecture](#4.1). For details on using loaded models for action selection during evaluation, see [Action Selection](#4.2).

## Scope and Components

The SAC agent implements two methods for model persistence:
- `save_checkpoint()` [sac.py:107-117]() - Saves network and optimizer state dictionaries to disk
- `load_checkpoint()` [sac.py:120-137]() - Restores network and optimizer states from a checkpoint file

The persistence system stores five key components:
1. Policy network parameters (`policy_state_dict`)
2. Critic network parameters (`critic_state_dict`)
3. Target critic network parameters (`critic_target_state_dict`)
4. Critic optimizer state (`critic_optimizer_state_dict`)
5. Policy optimizer state (`policy_optimizer_state_dict`)

## Checkpoint Architecture

The following diagram shows the structure of a saved checkpoint file and which agent components contribute to it:

```mermaid
graph TB
    subgraph "SAC Agent Components"
        Policy["self.policy<br/>(GaussianPolicy or DeterministicPolicy)"]
        Critic["self.critic<br/>(QNetwork)"]
        CriticTarget["self.critic_target<br/>(QNetwork)"]
        CriticOptim["self.critic_optim<br/>(Adam optimizer)"]
        PolicyOptim["self.policy_optim<br/>(Adam optimizer)"]
    end
    
    subgraph "Checkpoint Dictionary"
        Dict["torch.save() dictionary"]
        Key1["'policy_state_dict'"]
        Key2["'critic_state_dict'"]
        Key3["'critic_target_state_dict'"]
        Key4["'critic_optimizer_state_dict'"]
        Key5["'policy_optimizer_state_dict'"]
    end
    
    Policy -->|"state_dict()"| Key1
    Critic -->|"state_dict()"| Key2
    CriticTarget -->|"state_dict()"| Key3
    CriticOptim -->|"state_dict()"| Key4
    PolicyOptim -->|"state_dict()"| Key5
    
    Key1 --> Dict
    Key2 --> Dict
    Key3 --> Dict
    Key4 --> Dict
    Key5 --> Dict
```

**Sources:** [sac.py:113-117]()

## Saving Checkpoints

### Method Signature

The `save_checkpoint()` method has the following signature:

```python
def save_checkpoint(self, env_name, suffix="", ckpt_path=None)
```

**Parameters:**
- `env_name` (str) - Name of the environment, used in default checkpoint filename
- `suffix` (str) - Optional suffix appended to checkpoint filename (default: empty string)
- `ckpt_path` (str or None) - Full path where checkpoint should be saved; if None, uses default naming convention

**Sources:** [sac.py:107]()

### Save Operation Flow

```mermaid
sequenceDiagram
    participant Caller as "Training Script"
    participant Method as "save_checkpoint()"
    participant FS as "File System"
    participant Torch as "torch.save()"
    
    Caller->>Method: "save_checkpoint(env_name, suffix, ckpt_path)"
    
    alt ckpt_path is None
        Method->>Method: "Generate default path:<br/>'checkpoints/sac_checkpoint_{env}_{suffix}'"
    end
    
    Method->>FS: "Check if 'checkpoints/' exists"
    alt Directory does not exist
        Method->>FS: "os.makedirs('checkpoints/')"
    end
    
    Method->>Method: "Build checkpoint dictionary:<br/>- policy_state_dict<br/>- critic_state_dict<br/>- critic_target_state_dict<br/>- critic_optimizer_state_dict<br/>- policy_optimizer_state_dict"
    
    Method->>Torch: "torch.save(checkpoint_dict, ckpt_path)"
    Torch->>FS: "Write checkpoint file"
    Method->>Caller: "Print 'Saving models to {ckpt_path}'"
```

**Sources:** [sac.py:107-117]()

### Checkpoint Directory and Naming

The save operation ensures a `checkpoints/` directory exists in the current working directory [sac.py:108-109](). If no explicit path is provided, checkpoints follow this naming convention:

```
checkpoints/sac_checkpoint_{env_name}_{suffix}
```

For example:
- `checkpoints/sac_checkpoint_HalfCheetah-v2_final`
- `checkpoints/sac_checkpoint_Hopper-v2_episode_1000`

**Sources:** [sac.py:108-111]()

### What Is Not Saved

The checkpoint does **not** include:
- The `log_alpha` parameter (used for automatic entropy tuning) [sac.py:32]()
- The `alpha_optim` optimizer (for automatic entropy tuning) [sac.py:33]()
- Replay memory contents
- Training step counters or episode statistics
- Random number generator states

This means that when using automatic entropy tuning, the alpha parameter will be reset to its initial state after loading a checkpoint. The alpha optimizer will also be reinitialized.

**Sources:** [sac.py:113-117](), [sac.py:32-33]()

## Loading Checkpoints

### Method Signature

The `load_checkpoint()` method has the following signature:

```python
def load_checkpoint(self, ckpt_path, evaluate=False)
```

**Parameters:**
- `ckpt_path` (str or None) - Path to the checkpoint file to load
- `evaluate` (bool) - If True, sets networks to evaluation mode; if False, sets to training mode (default: False)

**Sources:** [sac.py:120]()

### Load Operation Flow

```mermaid
sequenceDiagram
    participant Caller as "Script/User"
    participant Method as "load_checkpoint()"
    participant Torch as "torch.load()"
    participant Networks as "Networks & Optimizers"
    
    Caller->>Method: "load_checkpoint(ckpt_path, evaluate)"
    Method->>Caller: "Print 'Loading models from {ckpt_path}'"
    
    alt ckpt_path is not None
        Method->>Torch: "torch.load(ckpt_path)"
        Torch->>Method: "Return checkpoint dictionary"
        
        Method->>Networks: "policy.load_state_dict(checkpoint['policy_state_dict'])"
        Method->>Networks: "critic.load_state_dict(checkpoint['critic_state_dict'])"
        Method->>Networks: "critic_target.load_state_dict(checkpoint['critic_target_state_dict'])"
        Method->>Networks: "critic_optim.load_state_dict(checkpoint['critic_optimizer_state_dict'])"
        Method->>Networks: "policy_optim.load_state_dict(checkpoint['policy_optimizer_state_dict'])"
        
        alt evaluate is True
            Method->>Networks: "policy.eval()"
            Method->>Networks: "critic.eval()"
            Method->>Networks: "critic_target.eval()"
        else evaluate is False
            Method->>Networks: "policy.train()"
            Method->>Networks: "critic.train()"
            Method->>Networks: "critic_target.train()"
        end
    end
```

**Sources:** [sac.py:120-137]()

### Network Mode Setting

After loading, the method sets all networks to either evaluation or training mode based on the `evaluate` parameter:

| Mode | Networks Affected | State |
|------|------------------|-------|
| **Evaluation** (`evaluate=True`) | `policy`, `critic`, `critic_target` | `.eval()` - disables dropout, batch norm uses running statistics |
| **Training** (`evaluate=False`) | `policy`, `critic`, `critic_target` | `.train()` - enables dropout, batch norm tracks statistics |

This mode setting is particularly important when using the loaded checkpoint for policy evaluation versus continued training.

**Sources:** [sac.py:130-137]()

## State Dictionary Contents

Each component's `state_dict()` contains different information:

### Network State Dictionaries

For the policy and critic networks, the state dictionaries contain:
- All learnable parameters (weights and biases) for each layer
- Layer names as keys (e.g., `linear1.weight`, `linear1.bias`, `mean_linear.weight`)

### Optimizer State Dictionaries

For the Adam optimizers, the state dictionaries contain:
- Per-parameter momentum buffers (first moment estimates)
- Per-parameter variance buffers (second moment estimates)
- Step counters
- Hyperparameters (learning rate, betas, epsilon)

This allows training to resume with the exact optimizer state, maintaining momentum information from the previous training session.

**Sources:** [sac.py:113-117](), [sac.py:23](), [sac.py:36]()

## Usage Examples

### Saving During Training

In a typical training loop, checkpoints might be saved periodically:

```python
# After N episodes or steps
if episode % save_interval == 0:
    agent.save_checkpoint(env_name="HalfCheetah-v2", suffix=f"episode_{episode}")
```

### Loading for Continued Training

To resume training from a checkpoint:

```python
agent = SAC(num_inputs, action_space, args)
agent.load_checkpoint(ckpt_path="checkpoints/sac_checkpoint_HalfCheetah-v2_episode_500", evaluate=False)
# Continue training...
```

### Loading for Evaluation

To load a trained model for evaluation only:

```python
agent = SAC(num_inputs, action_space, args)
agent.load_checkpoint(ckpt_path="checkpoints/sac_checkpoint_HalfCheetah-v2_final", evaluate=True)
# Run evaluation episodes...
```

**Sources:** [sac.py:107-137]()

## Checkpoint Compatibility Considerations

### Architecture Consistency

Checkpoints can only be loaded into an SAC agent with matching network architectures. The following must match between save and load:

| Parameter | Initialization Argument | Must Match |
|-----------|------------------------|------------|
| State dimension | `num_inputs` | ✓ |
| Action dimension | `action_space.shape[0]` | ✓ |
| Hidden layer size | `args.hidden_size` | ✓ |
| Policy type | `args.policy` | ✓ |

If these parameters don't match, `load_state_dict()` will raise an error due to tensor shape mismatches.

**Sources:** [sac.py:22](), [sac.py:28-42]()

### Device Compatibility

Checkpoints saved on GPU can be loaded on CPU and vice versa. PyTorch automatically handles device mapping when calling `torch.load()`. However, the agent's device setting (`self.device`) is determined at initialization [sac.py:20]() and is independent of the checkpoint's original device.

**Sources:** [sac.py:20](), [sac.py:123]()

## Checkpoint File Format

Checkpoints are saved using PyTorch's `torch.save()` function, which uses Python's pickle protocol. The resulting files:
- Are binary files
- Contain Python object serialization
- Typically have no file extension (though `.pt` or `.pth` could be added)
- Can be large (tens to hundreds of MB depending on network size)

The checkpoint dictionary structure:

```python
{
    'policy_state_dict': OrderedDict(...),           # Policy network parameters
    'critic_state_dict': OrderedDict(...),           # Critic network parameters
    'critic_target_state_dict': OrderedDict(...),    # Target network parameters
    'critic_optimizer_state_dict': dict(...),        # Critic optimizer state
    'policy_optimizer_state_dict': dict(...)         # Policy optimizer state
}
```

**Sources:** [sac.py:113-117]()

## Integration with Training Loop

The model persistence system is typically invoked from the main training script (see [Main Training Loop](#3)). Common integration patterns include:

1. **Periodic checkpointing** - Save every N episodes or steps
2. **Best model saving** - Save when evaluation performance improves
3. **Final checkpoint** - Save at the end of training
4. **Resume training** - Load checkpoint at start of script

The persistence methods are independent of the training loop but complement the evaluation mechanism documented in [Evaluation and Logging](#3.3).

**Sources:** [sac.py:107-137]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [sac.py](sac.py)

</details>



## Purpose and Scope

This page documents the neural network architectures defined in [model.py](). The implementation provides four distinct network types that serve as function approximators in the Soft Actor-Critic algorithm:

- **ValueNetwork**: State value function V(s) (legacy, not used in current SAC implementation)
- **QNetwork**: Dual Q-functions Q₁(s,a) and Q₂(s,a) for action-value estimation
- **GaussianPolicy**: Stochastic policy π(a|s) with entropy regularization
- **DeterministicPolicy**: Deterministic policy μ(s) with exploration noise

For details on how the SAC agent instantiates and updates these networks, see [SAC Agent](#4). For training loop integration, see [Main Training Loop](#3). For the update strategies (soft/hard target updates), see [Utility Functions](#7).

## Architecture Overview

All networks share a common design pattern: two hidden layers with ReLU activations and Xavier uniform weight initialization. They differ in their inputs, outputs, and specific architectural choices based on their role in the SAC algorithm.

**Network Type Hierarchy and Usage**

```mermaid
graph TB
    subgraph "model.py"
        VN["ValueNetwork<br/>(lines 17-31)<br/>Not used in current SAC"]
        QN["QNetwork<br/>(lines 34-61)<br/>Dual Q-functions"]
        GP["GaussianPolicy<br/>(lines 64-111)<br/>Stochastic policy"]
        DP["DeterministicPolicy<br/>(lines 114-152)<br/>Deterministic policy"]
    end
    
    subgraph "SAC Agent Instantiation (sac.py)"
        Critic["self.critic = QNetwork(...)<br/>(line 22)"]
        CriticTarget["self.critic_target = QNetwork(...)<br/>(line 25)"]
        PolicyG["self.policy = GaussianPolicy(...)<br/>(line 35)<br/>if policy_type == 'Gaussian'"]
        PolicyD["self.policy = DeterministicPolicy(...)<br/>(line 41)<br/>else"]
    end
    
    QN -.instantiated as.-> Critic
    QN -.instantiated as.-> CriticTarget
    GP -.instantiated as.-> PolicyG
    DP -.instantiated as.-> PolicyD
    
    Critic -->|"forward(state, action)"| Q1Q2["Returns: (Q1, Q2)"]
    PolicyG -->|"sample(state)"| GOut["Returns: (action, log_prob, mean)"]
    PolicyD -->|"sample(state)"| DOut["Returns: (action, 0, mean)"]
```

Sources: [model.py:1-153](), [sac.py:22-42]()

## Network Input/Output Specifications

| Network | Input Dimensions | Output Dimensions | Purpose |
|---------|-----------------|-------------------|---------|
| `ValueNetwork` | `num_inputs` (state dim) | 1 (scalar value) | State value V(s) estimation |
| `QNetwork` | `num_inputs + num_actions` | 2 scalars (Q₁, Q₂) | Action-value Q(s,a) estimation with dual networks |
| `GaussianPolicy` | `num_inputs` (state dim) | `num_actions` (mean, log_std) | Stochastic action distribution π(a\|s) |
| `DeterministicPolicy` | `num_inputs` (state dim) | `num_actions` (deterministic action) | Deterministic policy μ(s) |

Sources: [model.py:17-152]()

## Common Network Architecture Pattern

All networks follow a shared architectural template with minor variations:

```mermaid
graph LR
    Input["Input Layer<br/>(state or state-action)"]
    H1["Hidden Layer 1<br/>Linear + ReLU<br/>hidden_dim units"]
    H2["Hidden Layer 2<br/>Linear + ReLU<br/>hidden_dim units"]
    Output["Output Layer<br/>Linear (no activation)<br/>task-specific dim"]
    
    Input --> H1
    H1 --> H2
    H2 --> Output
    
    Init["weights_init_<br/>(lines 11-14)<br/>Xavier uniform initialization"]
    Init -.applies to.-> H1
    Init -.applies to.-> H2
    Init -.applies to.-> Output
```

The `hidden_dim` parameter (typically 256) controls network capacity and is passed as `args.hidden_size` during instantiation.

Sources: [model.py:11-14](), [model.py:21-30](), [model.py:38-48](), [model.py:68-72](), [model.py:117-120]()

## QNetwork: Dual Q-Function Architecture

The `QNetwork` class implements two independent Q-functions within a single `nn.Module` to reduce overestimation bias, a key component of SAC.

**Dual Q-Function Structure**

```mermaid
graph TB
    subgraph "QNetwork forward pass"
        StateAction["Input: torch.cat([state, action], dim=1)<br/>(line 51)"]
        
        subgraph "Q1 Network"
            L1["self.linear1<br/>(input+action → hidden)"]
            L2["self.linear2<br/>(hidden → hidden)"]
            L3["self.linear3<br/>(hidden → 1)"]
        end
        
        subgraph "Q2 Network"
            L4["self.linear4<br/>(input+action → hidden)"]
            L5["self.linear5<br/>(hidden → hidden)"]
            L6["self.linear6<br/>(hidden → 1)"]
        end
        
        StateAction --> L1
        StateAction --> L4
        L1 --> L2
        L2 --> L3
        L4 --> L5
        L5 --> L6
        
        L3 --> Q1["x1 (Q1 value)"]
        L6 --> Q2["x2 (Q2 value)"]
    end
    
    Q1 --> Return["return x1, x2<br/>(line 61)"]
    Q2 --> Return
```

**Key Implementation Details:**
- **Input concatenation**: State and action tensors are concatenated along dimension 1 [model.py:51]()
- **Independent networks**: Q1 uses `linear1-3`, Q2 uses `linear4-6` [model.py:38-46]()
- **ReLU activations**: Applied to both hidden layers [model.py:53-54, 57-58]()
- **No output activation**: Raw Q-value estimates for MSE loss computation

**Usage in SAC:**
```python
# Critic update (sac.py:67)
qf1, qf2 = self.critic(state_batch, action_batch)

# Target Q-value computation (sac.py:64)
qf1_next_target, qf2_next_target = self.critic_target(next_state_batch, next_state_action)
min_qf_next_target = torch.min(qf1_next_target, qf2_next_target)  # Take minimum to reduce bias
```

Sources: [model.py:34-61](), [sac.py:64-70]()

## GaussianPolicy: Stochastic Policy with Reparameterization

The `GaussianPolicy` implements a stochastic policy that outputs a Gaussian distribution over actions, enabling entropy-regularized exploration.

**Architecture and Sampling Flow**

```mermaid
graph TB
    State["Input: state tensor"]
    
    subgraph "forward method (lines 86-92)"
        L1["self.linear1 + ReLU"]
        L2["self.linear2 + ReLU"]
        Mean["self.mean_linear<br/>(outputs mean)"]
        LogStd["self.log_std_linear<br/>(outputs log_std)"]
        Clamp["torch.clamp(log_std,<br/>LOG_SIG_MIN, LOG_SIG_MAX)<br/>(line 91)"]
    end
    
    subgraph "sample method (lines 94-106)"
        Std["std = log_std.exp()"]
        Normal["normal = Normal(mean, std)<br/>(line 97)"]
        Rsample["x_t = normal.rsample()<br/>reparameterization trick<br/>(line 98)"]
        Tanh["y_t = torch.tanh(x_t)<br/>(line 99)"]
        Scale["action = y_t * action_scale + action_bias<br/>(line 100)"]
        LogProb["Compute log_prob with<br/>change-of-variables correction<br/>(lines 101-104)"]
    end
    
    State --> L1
    L1 --> L2
    L2 --> Mean
    L2 --> LogStd
    LogStd --> Clamp
    
    Mean --> Std
    Clamp --> Std
    Std --> Normal
    Normal --> Rsample
    Rsample --> Tanh
    Tanh --> Scale
    Rsample --> LogProb
    Tanh --> LogProb
    
    Scale --> Output["Returns:<br/>(action, log_prob, mean)"]
    LogProb --> Output
```

**Critical Implementation Details:**

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| **Log std clamping** | Prevents numerical instability by bounding variance | [model.py:91]() `torch.clamp(log_std, min=-20, max=2)` |
| **Reparameterization trick** | `rsample()` enables gradient flow through sampling | [model.py:98]() `x_t = normal.rsample()` |
| **Tanh squashing** | Bounds actions to finite range before rescaling | [model.py:99]() `y_t = torch.tanh(x_t)` |
| **Action rescaling** | Maps from [-1, 1] to environment's action bounds | [model.py:100]() using `action_scale` and `action_bias` |
| **Log probability correction** | Accounts for tanh transformation in entropy computation | [model.py:103]() `log_prob -= torch.log(action_scale * (1 - y_t.pow(2)) + epsilon)` |

**Action Space Rescaling:**

The policy learns in a normalized [-1, 1] action space and rescales to the environment's bounds:

```python
# Computed in __init__ (lines 81-84)
action_scale = (action_space.high - action_space.low) / 2.0
action_bias = (action_space.high + action_space.low) / 2.0

# Applied in sample (line 100)
action = tanh(x_t) * action_scale + action_bias
```

Sources: [model.py:64-111](), [sac.py:35-36, 47-49, 63, 76]()

## DeterministicPolicy: Exploration via Action Noise

The `DeterministicPolicy` provides a deterministic mapping from states to actions, adding Gaussian noise for exploration. This policy type is used when `--policy Deterministic` is specified.

**Architecture and Sampling**

```mermaid
graph TB
    State["Input: state tensor"]
    
    subgraph "forward method (lines 135-139)"
        L1["self.linear1 + ReLU"]
        L2["self.linear2 + ReLU"]
        MeanLayer["self.mean layer"]
        Tanh["torch.tanh(...)"]
        Rescale["* action_scale + action_bias<br/>(line 138)"]
    end
    
    subgraph "sample method (lines 141-146)"
        Forward["mean = self.forward(state)<br/>(line 142)"]
        Noise["noise = self.noise.normal_(0, 0.1)<br/>(line 143)"]
        Clip["noise.clamp(-0.25, 0.25)<br/>(line 144)"]
        Add["action = mean + noise<br/>(line 145)"]
    end
    
    State --> L1
    L1 --> L2
    L2 --> MeanLayer
    MeanLayer --> Tanh
    Tanh --> Rescale
    
    Rescale --> Forward
    Forward --> Add
    Noise --> Clip
    Clip --> Add
    
    Add --> Output["Returns:<br/>(action, 0, mean)<br/>log_prob is 0 for deterministic<br/>(line 146)"]
```

**Key Differences from GaussianPolicy:**

| Aspect | GaussianPolicy | DeterministicPolicy |
|--------|----------------|---------------------|
| **Exploration** | Inherent via stochastic sampling | External via added noise |
| **Entropy term** | Non-zero, used in loss | Zero (α = 0 in SAC) [sac.py:39]() |
| **Output distribution** | Gaussian with learned std | Deterministic + clipped noise |
| **Log probability** | Computed with change-of-variables | Returns `torch.tensor(0.)` [model.py:146]() |
| **Noise generation** | Reparameterized sampling | `self.noise.normal_(0., std=0.1)` [model.py:143]() |
| **Noise bounds** | Controlled by learned std | Hard clipped to [-0.25, 0.25] [model.py:144]() |

**Noise Mechanism:**
- Noise tensor initialized in `__init__`: `self.noise = torch.Tensor(num_actions)` [model.py:121]()
- Sampling generates noise in-place: `noise.normal_(0., std=0.1)` [model.py:143]()
- Clipping prevents extreme exploration: `noise.clamp(-0.25, 0.25)` [model.py:144]()

Sources: [model.py:114-152](), [sac.py:38-42]()

## Weight Initialization Strategy

All networks apply the `weights_init_` function during construction via `self.apply(weights_init_)`.

**Initialization Function**

```python
# model.py:11-14
def weights_init_(m):
    if isinstance(m, nn.Linear):
        torch.nn.init.xavier_uniform_(m.weight, gain=1)
        torch.nn.init.constant_(m.bias, 0)
```

**Application in Each Network:**

```mermaid
graph LR
    subgraph "Network Construction"
        VN["ValueNetwork.__init__"]
        QN["QNetwork.__init__"]
        GP["GaussianPolicy.__init__"]
        DP["DeterministicPolicy.__init__"]
    end
    
    subgraph "Weight Initialization"
        Apply["self.apply(weights_init_)"]
        Xavier["Xavier uniform for weights<br/>gain=1"]
        Zero["Constant 0 for biases"]
    end
    
    VN --> Apply
    QN --> Apply
    GP --> Apply
    DP --> Apply
    
    Apply --> Xavier
    Apply --> Zero
```

**Rationale:**
- **Xavier uniform initialization**: Maintains variance of activations across layers, preventing vanishing/exploding gradients
- **Zero bias initialization**: Standard practice, allows network to learn bias values from data
- **Gain of 1**: Appropriate for ReLU activations (though gain=√2 is sometimes used for ReLU)

Applied at lines: [model.py:25]() (ValueNetwork), [model.py:48]() (QNetwork), [model.py:74]() (GaussianPolicy), [model.py:123]() (DeterministicPolicy)

Sources: [model.py:11-14](), [model.py:25](), [model.py:48](), [model.py:74](), [model.py:123]()

## Network Device Management

Both policy network types override the `to(device)` method to ensure action rescaling parameters are moved to the correct device (CPU/CUDA).

**Device Transfer for GaussianPolicy**

```python
# model.py:108-111
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    return super(GaussianPolicy, self).to(device)
```

**Device Transfer for DeterministicPolicy**

```python
# model.py:148-152
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    self.noise = self.noise.to(device)
    return super(DeterministicPolicy, self).to(device)
```

**Why This Is Necessary:**
- `action_scale` and `action_bias` are created as regular `torch.Tensor` or `torch.FloatTensor` objects, not `nn.Parameter`
- They are not automatically moved by PyTorch when `.to(device)` is called on the module
- The noise tensor in `DeterministicPolicy` also requires explicit device transfer
- SAC agent calls `.to(device=self.device)` after instantiation [sac.py:22, 25, 35, 41]()

Sources: [model.py:108-111](), [model.py:148-152](), [sac.py:20-42]()

## Constants and Numerical Stability

Several module-level constants ensure numerical stability during training:

| Constant | Value | Purpose | Usage |
|----------|-------|---------|-------|
| `LOG_SIG_MAX` | 2 | Upper bound for log standard deviation | Prevents extreme variance in GaussianPolicy [model.py:91]() |
| `LOG_SIG_MIN` | -20 | Lower bound for log standard deviation | Prevents numerical underflow in GaussianPolicy [model.py:91]() |
| `epsilon` | 1e-6 | Small constant for numerical stability | Added to log probability correction to avoid log(0) [model.py:103]() |

**Log Standard Deviation Bounds:**
- `exp(LOG_SIG_MIN) = exp(-20) ≈ 2e-9`: Minimum standard deviation
- `exp(LOG_SIG_MAX) = exp(2) ≈ 7.4`: Maximum standard deviation
- Range chosen to prevent both near-deterministic policies and excessively random exploration

**Epsilon in Change-of-Variables:**
```python
# model.py:103
log_prob -= torch.log(self.action_scale * (1 - y_t.pow(2)) + epsilon)
```
The `epsilon` term prevents `log(0)` when `tanh(x_t)` approaches ±1.

Sources: [model.py:6-8](), [model.py:91](), [model.py:103]()

## Integration with SAC Agent

The following diagram shows how the SAC agent instantiates and uses these network models during training:

```mermaid
graph TB
    subgraph "SAC.__init__ (sac.py:10-42)"
        Args["Input: num_inputs, action_space, args"]
        
        CreateCritic["self.critic = QNetwork(<br/>num_inputs, action_dim, hidden_size)<br/>.to(device)<br/>(line 22)"]
        CreateTarget["self.critic_target = QNetwork(...)<br/>.to(device)<br/>(line 25)"]
        HardUpdate["hard_update(self.critic_target, self.critic)<br/>(line 26)"]
        
        PolicyBranch{"args.policy ==<br/>'Gaussian'?"}
        CreateGP["self.policy = GaussianPolicy(...)<br/>.to(device)<br/>(line 35)"]
        CreateDP["self.policy = DeterministicPolicy(...)<br/>.to(device)<br/>(line 41)"]
    end
    
    subgraph "Training Usage"
        SelectAction["select_action(state)<br/>→ policy.sample(state)<br/>(lines 44-50)"]
        UpdateParams["update_parameters(memory, batch_size)<br/>(lines 52-104)"]
        
        CriticForward["critic.forward(state, action)<br/>→ (Q1, Q2)<br/>(line 67)"]
        TargetForward["critic_target.forward(...)<br/>→ (Q1_target, Q2_target)<br/>(line 64)"]
        PolicySample["policy.sample(state)<br/>→ (action, log_prob, mean)<br/>(lines 63, 76)"]
    end
    
    Args --> CreateCritic
    Args --> CreateTarget
    CreateCritic --> HardUpdate
    CreateTarget --> HardUpdate
    
    Args --> PolicyBranch
    PolicyBranch -->|Yes| CreateGP
    PolicyBranch -->|No| CreateDP
    
    CreateCritic --> CriticForward
    CreateTarget --> TargetForward
    CreateGP --> PolicySample
    CreateDP --> PolicySample
    
    SelectAction --> PolicySample
    UpdateParams --> CriticForward
    UpdateParams --> TargetForward
    UpdateParams --> PolicySample
```

**Key Instantiation Parameters:**
- `num_inputs`: State dimension from environment
- `action_space.shape[0]`: Action dimension from environment
- `args.hidden_size`: Hidden layer dimension (default 256)
- `action_space`: OpenAI Gym action space object for rescaling bounds

**Network Roles:**
- `self.critic`: Primary Q-network, updated every training step
- `self.critic_target`: Target Q-network, soft-updated periodically for stability
- `self.policy`: Either Gaussian (stochastic) or Deterministic, selected via `args.policy`

Sources: [sac.py:10-42](), [sac.py:44-50](), [sac.py:52-104]()

## Summary

The four network architectures in `model.py` provide the function approximation foundation for the SAC algorithm:

1. **QNetwork**: Dual Q-functions reduce overestimation bias, implemented as parallel networks in a single module
2. **GaussianPolicy**: Stochastic policy with reparameterization trick enables gradient-based entropy maximization
3. **DeterministicPolicy**: Deterministic policy with exploration noise, similar to DDPG/TD3 approaches
4. **ValueNetwork**: Legacy implementation, not used in modern SAC (which uses Q-functions directly)

All networks share a consistent 2-hidden-layer architecture with Xavier initialization, making the codebase modular and maintainable. The policy networks handle action space rescaling automatically, allowing the learning algorithm to operate in normalized action spaces.

For detailed explanations of value/Q-network usage, see [Value and Q-Networks](#5.1). For policy network internals, see [Policy Networks](#5.2). For initialization details, see [Weight Initialization](#5.3).

Sources: [model.py:1-153](), [sac.py:1-139]()

---

# Page: Value and Q-Networks

# Value and Q-Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



## Purpose and Scope

This page documents the value function and Q-function neural network architectures implemented in [model.py](). These networks serve as the critic components in the SAC algorithm, providing value estimates for state-action pairs. 

The `ValueNetwork` and `QNetwork` classes define the function approximators that estimate state values and action-values respectively. This page covers their architectures, forward passes, and their role in the SAC training process.

For information about the policy networks that select actions, see [Policy Networks](#5.2). For details on how these networks are used during SAC parameter updates, see [Parameter Updates](#4.3).

---

## Overview of Critic Networks in SAC

The SAC algorithm uses critic networks to estimate the expected return of states and state-action pairs. This implementation provides two types of critic networks:

| Network Type | Class Name | Input | Output | Primary Use |
|--------------|-----------|-------|--------|-------------|
| State Value Function | `ValueNetwork` | State | Scalar value V(s) | Target value for Q-function updates (deprecated in modern SAC) |
| State-Action Value Function | `QNetwork` | State + Action | Two Q-values: Q₁(s,a), Q₂(s,a) | Current Q-value estimates with overestimation bias reduction |

The dual Q-network architecture (`QNetwork`) is the primary critic mechanism, implementing the "clipped double Q-learning" technique to mitigate overestimation bias.

**Sources:** [model.py:17-61]()

---

## ValueNetwork Architecture

### Class Definition

The `ValueNetwork` class implements a simple feedforward neural network that maps states to scalar value estimates.

```mermaid
graph LR
    State["State Input<br/>(num_inputs)"]
    L1["linear1<br/>Linear(num_inputs, hidden_dim)<br/>+ ReLU"]
    L2["linear2<br/>Linear(hidden_dim, hidden_dim)<br/>+ ReLU"]
    L3["linear3<br/>Linear(hidden_dim, 1)"]
    Output["Value Output<br/>V(s)"]
    
    State --> L1
    L1 --> L2
    L2 --> L3
    L3 --> Output
```

### Network Structure

The `ValueNetwork` consists of three fully-connected layers:

1. **Input Layer** (`self.linear1`): Maps state vector to hidden dimension
2. **Hidden Layer** (`self.linear2`): Processes hidden representations
3. **Output Layer** (`self.linear3`): Produces single scalar value

Each hidden layer applies ReLU activation. The output layer produces an unbounded scalar representing V(s).

### Constructor Parameters

```python
ValueNetwork(num_inputs, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `hidden_dim` | int | Number of neurons in each hidden layer |

**Sources:** [model.py:17-26]()

### Forward Pass

The forward method implements the value function computation:

```mermaid
sequenceDiagram
    participant Input as "state"
    participant L1 as "linear1"
    participant L2 as "linear2"
    participant L3 as "linear3"
    participant Output as "value"
    
    Input->>L1: state
    L1->>L1: ReLU activation
    L1->>L2: hidden features
    L2->>L2: ReLU activation
    L2->>L3: hidden features
    L3->>Output: scalar value
```

The implementation at [model.py:27-31]():
1. Applies first linear layer + ReLU: `F.relu(self.linear1(state))`
2. Applies second linear layer + ReLU: `F.relu(self.linear2(x))`
3. Applies output layer (no activation): `self.linear3(x)`

**Sources:** [model.py:27-31]()

---

## QNetwork Architecture

### Dual Q-Network Design

The `QNetwork` class implements two separate Q-functions (Q₁ and Q₂) within a single module. This dual architecture is a key component of SAC's stability mechanism.

```mermaid
graph TB
    subgraph "QNetwork Module"
        Input["State + Action<br/>torch.cat([state, action], 1)"]
        
        subgraph "Q1 Network"
            Q1L1["linear1<br/>Linear(num_inputs+num_actions, hidden_dim)"]
            Q1L2["linear2<br/>Linear(hidden_dim, hidden_dim)"]
            Q1L3["linear3<br/>Linear(hidden_dim, 1)"]
            
            Q1L1 --> Q1L2
            Q1L2 --> Q1L3
        end
        
        subgraph "Q2 Network"
            Q2L1["linear4<br/>Linear(num_inputs+num_actions, hidden_dim)"]
            Q2L2["linear5<br/>Linear(hidden_dim, hidden_dim)"]
            Q2L3["linear6<br/>Linear(hidden_dim, 1)"]
            
            Q2L1 --> Q2L2
            Q2L2 --> Q2L3
        end
        
        Input --> Q1L1
        Input --> Q2L1
        
        Q1L3 --> Output1["Q1(s,a)"]
        Q2L3 --> Output2["Q2(s,a)"]
    end
```

### Architecture Details

The `QNetwork` maintains two independent Q-function approximators, each with identical architecture:

**Q1 Network Layers:**
- `self.linear1`: First layer (concatenated state-action → hidden_dim)
- `self.linear2`: Hidden layer (hidden_dim → hidden_dim)
- `self.linear3`: Output layer (hidden_dim → 1)

**Q2 Network Layers:**
- `self.linear4`: First layer (concatenated state-action → hidden_dim)
- `self.linear5`: Hidden layer (hidden_dim → hidden_dim)
- `self.linear6`: Output layer (hidden_dim → 1)

Both networks use ReLU activations on hidden layers and produce unbounded scalar outputs.

**Sources:** [model.py:34-48]()

### Constructor Parameters

```python
QNetwork(num_inputs, num_actions, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `num_actions` | int | Dimensionality of the action space |
| `hidden_dim` | int | Number of neurons in each hidden layer |

The input dimension for both Q-networks is `num_inputs + num_actions` because states and actions are concatenated before processing.

**Sources:** [model.py:35-36]()

### Forward Pass Implementation

The forward method processes state-action pairs through both Q-networks in parallel:

```mermaid
flowchart TD
    State["state tensor"]
    Action["action tensor"]
    Concat["torch.cat([state, action], 1)<br/>xu = concatenated input"]
    
    State --> Concat
    Action --> Concat
    
    Concat --> Q1Path["Q1 Path"]
    Concat --> Q2Path["Q2 Path"]
    
    Q1Path --> Q1L1["F.relu(linear1(xu))"]
    Q1L1 --> Q1L2["F.relu(linear2(x1))"]
    Q1L2 --> Q1L3["linear3(x1)"]
    
    Q2Path --> Q2L1["F.relu(linear4(xu))"]
    Q2L1 --> Q2L2["F.relu(linear5(x2))"]
    Q2L2 --> Q2L3["linear6(x2)"]
    
    Q1L3 --> Return["return x1, x2"]
    Q2L3 --> Return
```

The implementation at [model.py:50-61]():

1. **Input Concatenation** (line 51): `xu = torch.cat([state, action], 1)`
   - Combines state and action vectors along dimension 1 (batch dimension is 0)

2. **Q1 Forward Pass** (lines 53-55):
   - First layer + ReLU: `F.relu(self.linear1(xu))`
   - Second layer + ReLU: `F.relu(self.linear2(x1))`
   - Output layer: `self.linear3(x1)`

3. **Q2 Forward Pass** (lines 57-59):
   - First layer + ReLU: `F.relu(self.linear4(xu))`
   - Second layer + ReLU: `F.relu(self.linear5(x2))`
   - Output layer: `self.linear6(x2)`

4. **Return Both Values** (line 61): `return x1, x2`

The method returns a tuple `(Q1_value, Q2_value)` where both are tensors of shape `(batch_size, 1)`.

**Sources:** [model.py:50-61]()

---

## Role in SAC Algorithm

### Dual Q-Learning for Bias Reduction

The dual Q-network architecture serves a critical algorithmic purpose in SAC:

```mermaid
graph TB
    Policy["Policy Network<br/>π(a|s)"]
    Q1["Q1 Network"]
    Q2["Q2 Network"]
    
    MinQ["min(Q1, Q2)<br/>Pessimistic Estimate"]
    
    Target["Target Value<br/>r + γ(min(Q1', Q2') - α log π)"]
    
    Loss1["Q1 Loss<br/>MSE(Q1, target)"]
    Loss2["Q2 Loss<br/>MSE(Q2, target)"]
    
    Policy --> Q1
    Policy --> Q2
    
    Q1 --> MinQ
    Q2 --> MinQ
    
    MinQ --> Target
    Target --> Loss1
    Target --> Loss2
```

**Overestimation Bias Mitigation:**

Traditional Q-learning tends to overestimate action values due to maximization bias. The dual Q-network approach addresses this by:

1. Computing Q-values from both networks: `Q1(s,a)` and `Q2(s,a)`
2. Taking the minimum: `min(Q1(s,a), Q2(s,a))` 
3. Using the minimum for target value computation

This "clipped double Q-learning" provides a pessimistic estimate that counteracts overestimation.

### Usage Pattern in SAC Agent

In the SAC implementation, the critic networks are used as follows:

| Operation | Networks Used | Purpose |
|-----------|---------------|---------|
| **Critic Update** | `self.critic` (QNetwork) | Compute current Q-values Q₁(s,a), Q₂(s,a) for sampled experiences |
| **Target Computation** | `self.critic_target` (QNetwork) | Compute target Q-values Q₁'(s',a'), Q₂'(s',a') for next states |
| **Policy Update** | `self.critic` (QNetwork) | Evaluate Q(s, π(s)) for policy gradient |
| **Minimum Selection** | Both Q₁ and Q₂ | Take `min(Q₁, Q₂)` to reduce overestimation |

The `ValueNetwork` is not used in modern SAC implementations, as the algorithm has evolved to compute target values directly from the dual Q-networks.

**Sources:** [model.py:34-61]()

---

## Network Initialization

Both `ValueNetwork` and `QNetwork` apply Xavier uniform initialization to their parameters:

```mermaid
graph LR
    Network["Network Instance<br/>(ValueNetwork or QNetwork)"]
    Apply["self.apply(weights_init_)"]
    WeightsInit["weights_init_(m)"]
    
    Linear["if isinstance(m, nn.Linear)"]
    Xavier["torch.nn.init.xavier_uniform_(m.weight, gain=1)"]
    Bias["torch.nn.init.constant_(m.bias, 0)"]
    
    Network --> Apply
    Apply --> WeightsInit
    WeightsInit --> Linear
    Linear --> Xavier
    Linear --> Bias
```

### Initialization Function

The `weights_init_` function at [model.py:11-14]() implements the initialization strategy:

```python
def weights_init_(m):
    if isinstance(m, nn.Linear):
        torch.nn.init.xavier_uniform_(m.weight, gain=1)
        torch.nn.init.constant_(m.bias, 0)
```

**Initialization Details:**

| Component | Method | Parameters | Rationale |
|-----------|--------|------------|-----------|
| **Weights** | Xavier Uniform | gain=1 | Maintains variance across layers, suitable for networks with ReLU/tanh |
| **Biases** | Constant | value=0 | Standard practice for bias initialization |

This initialization is applied automatically in the constructors:
- `ValueNetwork.__init__()` at [model.py:25](): `self.apply(weights_init_)`
- `QNetwork.__init__()` at [model.py:48](): `self.apply(weights_init_)`

For more details on the initialization strategy and its rationale, see [Weight Initialization](#5.3).

**Sources:** [model.py:11-14](), [model.py:25](), [model.py:48]()

---

## Code Entity Reference

### ValueNetwork Class

**Location:** [model.py:17-31]()

**Constructor Signature:**
```python
ValueNetwork(num_inputs: int, hidden_dim: int)
```

**Methods:**
- `forward(state) -> Tensor`: Computes V(s) for input state

**Attributes:**
- `linear1`: `nn.Linear(num_inputs, hidden_dim)`
- `linear2`: `nn.Linear(hidden_dim, hidden_dim)`
- `linear3`: `nn.Linear(hidden_dim, 1)`

### QNetwork Class

**Location:** [model.py:34-61]()

**Constructor Signature:**
```python
QNetwork(num_inputs: int, num_actions: int, hidden_dim: int)
```

**Methods:**
- `forward(state, action) -> Tuple[Tensor, Tensor]`: Returns (Q1(s,a), Q2(s,a))

**Q1 Network Attributes:**
- `linear1`: `nn.Linear(num_inputs + num_actions, hidden_dim)`
- `linear2`: `nn.Linear(hidden_dim, hidden_dim)`
- `linear3`: `nn.Linear(hidden_dim, 1)`

**Q2 Network Attributes:**
- `linear4`: `nn.Linear(num_inputs + num_actions, hidden_dim)`
- `linear5`: `nn.Linear(hidden_dim, hidden_dim)`
- `linear6`: `nn.Linear(hidden_dim, 1)`

**Sources:** [model.py:17-61]()

---

## Summary

The value and Q-network implementations in [model.py]() provide the critic function approximators for the SAC algorithm:

- **ValueNetwork**: Simple 3-layer feedforward network for state value estimation (V(s))
- **QNetwork**: Dual Q-network architecture implementing two independent 3-layer networks for state-action value estimation (Q₁(s,a), Q₂(s,a))

The dual Q-network design is critical for SAC's stability, using the minimum of two Q-estimates to mitigate overestimation bias. Both networks use Xavier uniform initialization and ReLU activations, with configurable hidden layer dimensions.

---

# Page: Policy Networks

# Policy Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



## Purpose and Scope

This page documents the policy network implementations in the SAC algorithm. Policy networks map states to actions and are the core decision-making components of the agent. This implementation provides two policy types: `GaussianPolicy` for stochastic exploration with entropy regularization, and `DeterministicPolicy` for deterministic action selection with exploration noise.

For information about value and Q-networks, see [Value and Q-Networks](#5.1). For details on how these policies are used by the SAC agent, see [SAC Agent](#4).

**Sources:** [model.py:64-152]()

---

## Overview

The policy networks are implemented in `model.py` and serve as function approximators that map states to actions. The choice between `GaussianPolicy` and `DeterministicPolicy` determines the exploration strategy and whether entropy regularization is used in the SAC algorithm.

**Policy Network Types:**

| Policy Type | Exploration Method | Entropy Term | Primary Use Case |
|-------------|-------------------|--------------|------------------|
| `GaussianPolicy` | Stochastic sampling from learned distribution | Yes | Standard SAC with maximum entropy RL |
| `DeterministicPolicy` | Deterministic output with additive noise | No | TD3-style SAC variant |

**Sources:** [model.py:64-152]()

---

## GaussianPolicy

### Architecture

The `GaussianPolicy` class implements a stochastic policy that learns a Gaussian distribution over actions. The network outputs both the mean and log standard deviation of the action distribution.

```mermaid
graph TB
    State["State Input<br/>(num_inputs)"]
    Linear1["self.linear1<br/>Linear(num_inputs, hidden_dim)"]
    ReLU1["F.relu"]
    Linear2["self.linear2<br/>Linear(hidden_dim, hidden_dim)"]
    ReLU2["F.relu"]
    MeanLinear["self.mean_linear<br/>Linear(hidden_dim, num_actions)"]
    LogStdLinear["self.log_std_linear<br/>Linear(hidden_dim, num_actions)"]
    Mean["Mean μ"]
    LogStd["Log Std log(σ)<br/>Clamped [LOG_SIG_MIN, LOG_SIG_MAX]"]
    
    State --> Linear1
    Linear1 --> ReLU1
    ReLU1 --> Linear2
    Linear2 --> ReLU2
    ReLU2 --> MeanLinear
    ReLU2 --> LogStdLinear
    MeanLinear --> Mean
    LogStdLinear --> LogStd
```

**Network Layers:**
- Two hidden layers with ReLU activations ([model.py:68-69]())
- Parallel output heads for mean and log standard deviation ([model.py:71-72]())
- Xavier uniform initialization via `weights_init_` ([model.py:74]())

**Sources:** [model.py:64-93]()

---

### Forward Method

The `forward` method computes the mean and log standard deviation of the action distribution for a given state.

**Key Operations:**
1. Pass state through two hidden layers with ReLU activations ([model.py:87-88]())
2. Compute mean and log std from parallel output heads ([model.py:89-90]())
3. Clamp log std to range `[LOG_SIG_MIN, LOG_SIG_MAX]` for numerical stability ([model.py:91]())

The clamping bounds are defined as constants:
- `LOG_SIG_MAX = 2` ([model.py:6]())
- `LOG_SIG_MIN = -20` ([model.py:7]())

This prevents extremely large or small standard deviations that could cause numerical instability.

**Sources:** [model.py:86-92](), [model.py:6-7]()

---

### Sample Method with Reparameterization

The `sample` method generates actions using the reparameterization trick, which is essential for backpropagating gradients through the sampling operation.

```mermaid
graph TB
    State["Input: state"]
    Forward["forward(state)<br/>Returns: mean, log_std"]
    Exp["std = log_std.exp()"]
    Normal["normal = Normal(mean, std)"]
    RSample["x_t = normal.rsample()<br/>(Reparameterization trick)"]
    Tanh["y_t = torch.tanh(x_t)<br/>(Squash to [-1, 1])"]
    Scale["action = y_t * action_scale + action_bias<br/>(Rescale to action space)"]
    LogProb["log_prob = normal.log_prob(x_t)<br/>- log(action_scale * (1 - y_t^2) + ε)"]
    MeanAction["mean = tanh(mean) * action_scale + action_bias"]
    Return["Return: action, log_prob, mean"]
    
    State --> Forward
    Forward --> Exp
    Exp --> Normal
    Normal --> RSample
    RSample --> Tanh
    Tanh --> Scale
    RSample --> LogProb
    Tanh --> LogProb
    Forward --> MeanAction
    Scale --> Return
    LogProb --> Return
    MeanAction --> Return
```

**Reparameterization Trick:**

The reparameterization trick transforms sampling from a distribution into a deterministic function of the distribution parameters and a noise variable:
- Instead of `action ~ N(μ, σ)`, compute `action = μ + σ * ε` where `ε ~ N(0,1)`
- In PyTorch: `normal.rsample()` implements this ([model.py:98]())
- This allows gradients to flow through the mean and std parameters

**Tanh Squashing:**

Actions are squashed through `tanh` to enforce bounded action spaces ([model.py:99]()). This requires a change-of-variables correction to the log probability:

```
log π(y_t|s) = log π(x_t|s) - log|∂y_t/∂x_t|
             = log π(x_t|s) - log(action_scale * (1 - y_t²) + ε)
```

The correction is applied at [model.py:103](), with `epsilon = 1e-6` for numerical stability ([model.py:8]()).

**Return Values:**
1. `action`: Sampled action scaled to the environment's action space ([model.py:100]())
2. `log_prob`: Log probability of the action under the current policy ([model.py:101-104]())
3. `mean`: Deterministic mean action (used during evaluation) ([model.py:105]())

**Sources:** [model.py:94-106](), [model.py:8]()

---

### Action Rescaling

Both policy networks implement action rescaling to map network outputs to the environment's action space bounds.

**Initialization:**

During `__init__`, action rescaling parameters are computed from the environment's action space:

```
action_scale = (action_space.high - action_space.low) / 2
action_bias = (action_space.high + action_space.low) / 2
```

This allows converting from `[-1, 1]` (after tanh) to `[action_space.low, action_space.high]`:

```
scaled_action = tanh_output * action_scale + action_bias
```

**Implementation Details:**
- If `action_space=None`, uses identity scaling: scale=1, bias=0 ([model.py:77-79]())
- Otherwise, computes scale and bias from action space bounds ([model.py:81-84]())
- Parameters are stored as `torch.Tensor` to enable device transfer ([model.py:78-84]())

**Sources:** [model.py:76-84]()

---

## DeterministicPolicy

### Architecture

The `DeterministicPolicy` class implements a deterministic policy that outputs a single action value for each state, with exploration handled by additive Gaussian noise.

```mermaid
graph TB
    State["State Input<br/>(num_inputs)"]
    Linear1["self.linear1<br/>Linear(num_inputs, hidden_dim)"]
    ReLU1["F.relu"]
    Linear2["self.linear2<br/>Linear(hidden_dim, hidden_dim)"]
    ReLU2["F.relu"]
    Mean["self.mean<br/>Linear(hidden_dim, num_actions)"]
    Tanh["torch.tanh"]
    Scale["* action_scale + action_bias"]
    Action["Deterministic Action"]
    
    State --> Linear1
    Linear1 --> ReLU1
    ReLU1 --> Linear2
    Linear2 --> ReLU2
    ReLU2 --> Mean
    Mean --> Tanh
    Tanh --> Scale
    Scale --> Action
```

**Network Layers:**
- Two hidden layers with ReLU activations ([model.py:117-118]())
- Single output head for mean action ([model.py:120]())
- Noise tensor for exploration ([model.py:121]())
- Xavier uniform initialization via `weights_init_` ([model.py:123]())

**Sources:** [model.py:114-134]()

---

### Forward Method

The `forward` method computes a deterministic action for a given state.

**Key Operations:**
1. Pass state through two hidden layers with ReLU activations ([model.py:136-137]())
2. Compute mean action ([model.py:138]())
3. Apply tanh squashing ([model.py:138]())
4. Rescale to action space bounds ([model.py:138]())

Unlike `GaussianPolicy`, the forward method directly returns the action (not a distribution):

```python
mean = torch.tanh(self.mean(x)) * self.action_scale + self.action_bias
```

**Sources:** [model.py:135-139]()

---

### Sample Method with Exploration Noise

The `sample` method adds Gaussian exploration noise to the deterministic action.

**Noise Generation:**
- Sample from `N(0, 0.1)` ([model.py:143]())
- Clamp noise to `[-0.25, 0.25]` to prevent excessive exploration ([model.py:144]())
- Add noise to mean action: `action = mean + noise` ([model.py:145]())

**Return Values:**
1. `action`: Deterministic action plus clipped exploration noise ([model.py:145]())
2. `log_prob`: Always returns 0 (no entropy term) ([model.py:146]())
3. `mean`: Deterministic action without noise ([model.py:146]())

The zero log probability reflects that deterministic policies do not have an entropy term in their objective.

**Sources:** [model.py:141-146]()

---

## Policy Network Comparison

```mermaid
graph TB
    subgraph GaussianPolicy["GaussianPolicy"]
        GP_Forward["forward()<br/>Returns: mean, log_std"]
        GP_Sample["sample()<br/>1. rsample() with reparam trick<br/>2. tanh squashing<br/>3. log_prob correction"]
        GP_Entropy["Entropy regularization:<br/>log_prob used in policy loss"]
    end
    
    subgraph DeterministicPolicy["DeterministicPolicy"]
        DP_Forward["forward()<br/>Returns: deterministic action"]
        DP_Sample["sample()<br/>1. Add Gaussian noise N(0,0.1)<br/>2. Clamp noise to [-0.25, 0.25]"]
        DP_NoEntropy["No entropy term:<br/>log_prob always 0"]
    end
    
    Usage["Usage in SAC Agent"]
    
    GP_Forward --> GP_Sample
    GP_Sample --> GP_Entropy
    GP_Entropy --> Usage
    
    DP_Forward --> DP_Sample
    DP_Sample --> DP_NoEntropy
    DP_NoEntropy --> Usage
```

| Feature | GaussianPolicy | DeterministicPolicy |
|---------|---------------|---------------------|
| **Output Type** | Gaussian distribution (mean, log_std) | Deterministic action |
| **Sampling Method** | Reparameterization trick | Additive noise |
| **Exploration** | Stochastic sampling from learned distribution | Fixed Gaussian noise N(0, 0.1) clipped to [-0.25, 0.25] |
| **Entropy** | Yes, computed from log probability | No, log_prob always 0 |
| **Gradient Flow** | Through mean and std via rsample() | Through deterministic action only |
| **Use Case** | Standard SAC with maximum entropy | TD3-style SAC variant |
| **Network Heads** | Two (mean and log_std) | One (mean) |
| **Code** | [model.py:64-112]() | [model.py:114-152]() |

**Sources:** [model.py:64-152]()

---

## Device Management

Both policy classes implement custom `to()` methods to ensure action scaling parameters are moved to the correct device along with the network parameters.

**GaussianPolicy Device Transfer:**
```python
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    return super(GaussianPolicy, self).to(device)
```

**DeterministicPolicy Device Transfer:**
```python
def to(self, device):
    self.action_scale = self.action_scale.to(device)
    self.action_bias = self.action_bias.to(device)
    self.noise = self.noise.to(device)
    return super(DeterministicPolicy, self).to(device)
```

The `DeterministicPolicy` additionally transfers the noise tensor ([model.py:151]()) since it's reused across samples.

**Why This Matters:**
- Action scale/bias tensors are created in `__init__` and stored as attributes
- Without explicit device transfer, they remain on CPU while network parameters move to GPU
- This would cause device mismatch errors during forward pass
- The custom `to()` method ensures all tensors move together

**Sources:** [model.py:108-111](), [model.py:148-152]()

---

## Integration with SAC Agent

The policy networks are instantiated by the SAC agent based on the `--policy` command-line argument:

```mermaid
graph LR
    Args["--policy argument<br/>(Gaussian or Deterministic)"]
    SAC["SAC Agent Initialization"]
    
    Args -->|"Gaussian"| GP["GaussianPolicy<br/>Stochastic sampling<br/>Entropy regularization"]
    Args -->|"Deterministic"| DP["DeterministicPolicy<br/>Noise-based exploration<br/>No entropy term"]
    
    GP --> SAC
    DP --> SAC
    
    SAC --> SelectAction["select_action(state, evaluate)<br/>evaluate=False: call policy.sample()<br/>evaluate=True: use mean action"]
    
    SelectAction --> Update["update_parameters()<br/>Policy loss uses log_prob<br/>(0 for Deterministic)"]
```

**Key Integration Points:**

1. **Instantiation**: The SAC agent creates the policy in its `__init__` method based on the `policy` argument (see [SAC Agent](#4))

2. **Action Selection**: The agent's `select_action` method calls `policy.sample()` during training and uses the mean action during evaluation (see [Action Selection](#4.2))

3. **Policy Updates**: The `update_parameters` method computes policy loss using the log probabilities returned by `sample()` (see [Parameter Updates](#4.3))

4. **Entropy Tuning**: For `GaussianPolicy`, the automatic entropy tuning mechanism adjusts the temperature parameter α based on entropy measured from log probabilities (see [Automatic Entropy Tuning](#8.3))

**Sources:** [model.py:64-152]()

---

# Page: Weight Initialization

# Weight Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



## Purpose and Scope

This page documents the weight initialization strategy used across all neural network models in the SAC implementation. The initialization approach is consistent across all network architectures and is designed to provide stable starting points for gradient-based learning.

For information about the network architectures themselves, see [Value and Q-Networks](#5.1) and [Policy Networks](#5.2).

## Overview

All neural networks in this implementation use a centralized initialization function called `weights_init_` that applies Xavier uniform initialization to linear layer weights and zero initialization to biases. This function is automatically applied to all layers during network construction.

Sources: [model.py:11-14]()

## The weights_init_ Function

The `weights_init_` function is defined at the module level in `model.py` and serves as a callback for PyTorch's `apply()` method:

```python
def weights_init_(m):
    if isinstance(m, nn.Linear):
        torch.nn.init.xavier_uniform_(m.weight, gain=1)
        torch.nn.init.constant_(m.bias, 0)
```

### Function Behavior

| Component | Initialization Method | Parameters |
|-----------|----------------------|------------|
| Linear layer weights | Xavier uniform | `gain=1` |
| Linear layer biases | Constant | `value=0` |
| Other layer types | No initialization | N/A |

The function only applies initialization when the module is an instance of `nn.Linear`, leaving other layer types (if any were added) untouched.

Sources: [model.py:11-14]()

## Application Flow

### Network Construction Pattern

All four network classes in the codebase follow the same initialization pattern:

```mermaid
graph TD
    Constructor["Network __init__()"]
    DefLayers["Define nn.Linear layers"]
    ApplyInit["self.apply(weights_init_)"]
    XavierWeight["Xavier uniform init<br/>for each Linear.weight"]
    ZeroBias["Constant 0 init<br/>for each Linear.bias"]
    
    Constructor --> DefLayers
    DefLayers --> ApplyInit
    ApplyInit --> XavierWeight
    ApplyInit --> ZeroBias
```

Sources: [model.py:11-48](), [model.py:64-74](), [model.py:114-123]()

### Networks Using weights_init_

```mermaid
graph LR
    subgraph "weights_init_ function"
        Init["weights_init_(m)<br/>Lines 11-14"]
    end
    
    subgraph "Value Networks"
        VN["ValueNetwork<br/>Line 25"]
    end
    
    subgraph "Critic Networks"
        QN["QNetwork<br/>Line 48"]
    end
    
    subgraph "Policy Networks"
        GP["GaussianPolicy<br/>Line 74"]
        DP["DeterministicPolicy<br/>Line 123"]
    end
    
    Init -.applied to.-> VN
    Init -.applied to.-> QN
    Init -.applied to.-> GP
    Init -.applied to.-> DP
```

Sources: [model.py:25](), [model.py:48](), [model.py:74](), [model.py:123]()

## Network-Specific Application

### ValueNetwork

The `ValueNetwork` applies initialization to three linear layers:

- `linear1`: `num_inputs → hidden_dim`
- `linear2`: `hidden_dim → hidden_dim`  
- `linear3`: `hidden_dim → 1`

Initialization occurs at [model.py:25]() via `self.apply(weights_init_)`.

### QNetwork

The `QNetwork` applies initialization to six linear layers (dual Q-function architecture):

**Q1 branch:**
- `linear1`: `(num_inputs + num_actions) → hidden_dim`
- `linear2`: `hidden_dim → hidden_dim`
- `linear3`: `hidden_dim → 1`

**Q2 branch:**
- `linear4`: `(num_inputs + num_actions) → hidden_dim`
- `linear5`: `hidden_dim → hidden_dim`
- `linear6`: `hidden_dim → 1`

Initialization occurs at [model.py:48]() via `self.apply(weights_init_)`.

### GaussianPolicy

The `GaussianPolicy` applies initialization to four linear layers:

- `linear1`: `num_inputs → hidden_dim`
- `linear2`: `hidden_dim → hidden_dim`
- `mean_linear`: `hidden_dim → num_actions`
- `log_std_linear`: `hidden_dim → num_actions`

Initialization occurs at [model.py:74]() via `self.apply(weights_init_)`.

### DeterministicPolicy

The `DeterministicPolicy` applies initialization to three linear layers:

- `linear1`: `num_inputs → hidden_dim`
- `linear2`: `hidden_dim → hidden_dim`
- `mean`: `hidden_dim → num_actions`

Initialization occurs at [model.py:123]() via `self.apply(weights_init_)`.

Sources: [model.py:17-31](), [model.py:34-61](), [model.py:64-112](), [model.py:114-152]()

## Initialization Strategy Details

### Xavier Uniform Initialization

The implementation uses `torch.nn.init.xavier_uniform_` with `gain=1`, which samples weights from a uniform distribution:

$$W \sim U\left[-\sqrt{\frac{6}{n_{in} + n_{out}}}, \sqrt{\frac{6}{n_{in} + n_{out}}}\right]$$

where:
- $n_{in}$ is the number of input units
- $n_{out}$ is the number of output units

### Parameter Summary

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| Distribution | Uniform | Xavier/Glorot initialization standard |
| Gain | 1 | Suitable for ReLU and Tanh activations |
| Bias initialization | 0 | Standard practice for network initialization |

### Benefits for SAC

This initialization strategy provides several advantages for the SAC algorithm:

1. **Variance Preservation**: Xavier initialization maintains activation variance across layers during forward passes, preventing gradient vanishing or explosion during early training.

2. **Consistent Initialization**: All networks (critics and policy) start with the same initialization scheme, ensuring no systematic bias in initial value estimates or policy outputs.

3. **ReLU Compatibility**: While Xavier was originally designed for sigmoid/tanh activations, `gain=1` works well with ReLU activations used in the hidden layers [model.py:28-29](), [model.py:53-54](), [model.py:87-88](), [model.py:136-137]().

4. **Tanh Output Layers**: The gain value is appropriate for tanh activation used in policy output layers [model.py:99](), [model.py:138]().

Sources: [model.py:11-14](), [model.py:27-30](), [model.py:50-59](), [model.py:86-92](), [model.py:135-139]()

## Implementation Details

### PyTorch's apply() Method

The `apply()` method recursively traverses all modules and submodules, calling the provided function on each:

```mermaid
sequenceDiagram
    participant Net as "Network Instance"
    participant Apply as "apply() method"
    participant InitFunc as "weights_init_"
    participant Linear as "nn.Linear layers"
    
    Net->>Apply: self.apply(weights_init_)
    Apply->>Apply: Traverse module tree
    loop For each module
        Apply->>InitFunc: weights_init_(module)
        alt module is nn.Linear
            InitFunc->>Linear: xavier_uniform_(weight, gain=1)
            InitFunc->>Linear: constant_(bias, 0)
        else
            InitFunc->>InitFunc: Skip (no action)
        end
    end
```

Sources: [model.py:25](), [model.py:48](), [model.py:74](), [model.py:123]()

### Type Checking

The initialization function uses `isinstance(m, nn.Linear)` to ensure it only modifies linear layers. This design allows for potential future extensions with other layer types (e.g., convolutional layers, normalization layers) without accidentally reinitializing them.

Sources: [model.py:12]()

## Comparison with Alternative Approaches

### Why Not He Initialization?

He initialization (`torch.nn.init.kaiming_uniform_` or `kaiming_normal_`) is often preferred for ReLU networks. However, this implementation uses Xavier for several reasons:

1. **Mixed Activations**: Networks use both ReLU (hidden layers) and Tanh (output layers)
2. **Historical Choice**: Xavier is the standard in many RL implementations
3. **Empirical Performance**: The choice works well for SAC's learning dynamics

### Why Gain=1?

The gain parameter is set to 1 rather than using PyTorch's default (`gain=1` for Xavier, `gain=sqrt(2)` for He). This conservative choice:

- Prevents initial output magnitudes from being too large
- Works reasonably well for both ReLU and Tanh activations
- Maintains consistency across all network types

Sources: [model.py:13]()

## Module-Level Constants

The initialization function is defined alongside other module-level constants at the top of `model.py`:

| Constant | Value | Purpose |
|----------|-------|---------|
| `LOG_SIG_MAX` | 2 | Maximum log standard deviation |
| `LOG_SIG_MIN` | -20 | Minimum log standard deviation |
| `epsilon` | 1e-6 | Numerical stability constant |
| `weights_init_` | Function | Initialization callback |

These constants are all used within the policy network implementations but `weights_init_` is unique in being applied to all network types.

Sources: [model.py:6-14]()

---

# Page: Replay Memory

# Replay Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [replay_memory.py](replay_memory.py)

</details>



## Purpose and Scope

This page documents the `ReplayMemory` class, which provides off-policy experience storage for the SAC algorithm. Replay memory enables the agent to learn from past experiences by storing state transitions and sampling them randomly during training, breaking temporal correlations in the data. For information about how the SAC agent uses sampled batches to update its parameters, see [SAC Agent](#4). For details on the main training loop that collects experiences, see [Main Training Loop](#3).

The replay memory implementation is located in [replay_memory.py:1-44]() and provides:
- Circular buffer storage for fixed-capacity experience retention
- Uniform random sampling for batch creation
- Persistence mechanisms for saving and loading buffers

## Architecture Overview

The `ReplayMemory` class implements a simple but effective circular buffer that stores tuples of `(state, action, reward, next_state, done)` representing environment transitions.

**Diagram: ReplayMemory Class Structure**
```mermaid
classDiagram
    class ReplayMemory {
        +int capacity
        +list buffer
        +int position
        +__init__(capacity, seed)
        +push(state, action, reward, next_state, done)
        +sample(batch_size) tuple
        +__len__() int
        +save_buffer(env_name, suffix, save_path)
        +load_buffer(save_path)
    }
    
    class Transition {
        <<tuple>>
        state: ndarray
        action: ndarray
        reward: float
        next_state: ndarray
        done: float
    }
    
    ReplayMemory "1" *-- "*" Transition : stores
    
    note for ReplayMemory "Circular buffer implementation\nOverwrites oldest experiences\nwhen capacity is reached"
    note for Transition "Done is a mask:\n1.0 if episode continues\n0.0 if episode terminates"
```

Sources: [replay_memory.py:6-25](), [main.py:102-107]()

## Implementation Details

### Initialization and Capacity

The `ReplayMemory` class is initialized with two parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `capacity` | int | Maximum number of transitions to store (default: 1,000,000) |
| `seed` | int | Random seed for reproducible sampling |

[replay_memory.py:7-11]() shows the initialization:
- `self.buffer` starts as an empty list
- `self.position` tracks where to write the next transition
- The random seed ensures deterministic sampling behavior across runs

### Circular Buffer Mechanics

The replay memory uses a circular buffer strategy for efficient memory management:

**Diagram: Circular Buffer Operation**
```mermaid
flowchart TB
    subgraph "Buffer States"
        Init["Initial State<br/>buffer=[]<br/>position=0"]
        Filling["Filling Phase<br/>len(buffer) < capacity<br/>Appends None placeholders"]
        Full["Full Buffer<br/>len(buffer) = capacity<br/>Overwrites oldest data"]
    end
    
    subgraph "Push Operation"
        CheckLen{"len(buffer)<br/>< capacity?"}
        AppendNone["buffer.append(None)"]
        WriteData["buffer[position] = tuple"]
        UpdatePos["position = (position + 1)<br/>% capacity"]
    end
    
    Init --> Filling
    Filling --> Full
    
    CheckLen -->|Yes| AppendNone
    CheckLen -->|No| WriteData
    AppendNone --> WriteData
    WriteData --> UpdatePos
```

Sources: [replay_memory.py:13-17]()

The modulo operation `(self.position + 1) % self.capacity` [replay_memory.py:17]() ensures that when the buffer is full, the position wraps around to overwrite the oldest experiences. This implements a FIFO (First-In-First-Out) eviction policy without requiring expensive list operations.

### Push Operation

The `push` method stores a single transition in the buffer:

```python
def push(self, state, action, reward, next_state, done):
```

**Key behaviors:**
1. If buffer is not at capacity, appends `None` as a placeholder [replay_memory.py:14-15]()
2. Writes the transition tuple at the current position [replay_memory.py:16]()
3. Increments position with wrap-around [replay_memory.py:17]()

**Transition format:**
- `state`: Environment observation (numpy array)
- `action`: Action taken (numpy array)
- `reward`: Scalar reward received
- `next_state`: Resulting observation
- `done`: Termination mask (1.0 for non-terminal, 0.0 for terminal)

The `done` parameter is actually a mask that handles episode boundaries. In [main.py:104](), the training loop computes:
```python
mask = 1 if episode_steps == env._max_episode_steps else float(not done)
```
This distinguishes between true episode termination and artificial time limits.

Sources: [replay_memory.py:13-17](), [main.py:102-107]()

### Sample Operation

The `sample` method returns a uniformly random batch of transitions:

**Diagram: Sampling Process**
```mermaid
flowchart LR
    Buffer["self.buffer<br/>(list of tuples)"]
    RandomSample["random.sample()<br/>Uniform sampling<br/>without replacement"]
    Unzip["zip(*batch)<br/>Transpose tuples<br/>to separate arrays"]
    Stack["np.stack()<br/>Stack arrays<br/>for each component"]
    Return["Return:<br/>state, action,<br/>reward, next_state,<br/>done arrays"]
    
    Buffer --> RandomSample
    RandomSample --> Unzip
    Unzip --> Stack
    Stack --> Return
```

Sources: [replay_memory.py:19-22]()

The implementation [replay_memory.py:19-22]() performs:
1. **Random sampling**: Uses `random.sample(self.buffer, batch_size)` for uniform sampling without replacement
2. **Unpacking**: `zip(*batch)` transposes the list of tuples into separate lists per component
3. **Stacking**: `np.stack()` converts each list into a numpy array for batching
4. **Return format**: Five numpy arrays of shape `(batch_size, *)` where `*` depends on the dimensionality of states/actions

This format is compatible with PyTorch tensor conversion in the SAC agent.

### Length and Capacity Check

The `__len__` method [replay_memory.py:24-25]() returns the current number of stored transitions, enabling the training loop to check if enough experiences exist before sampling:

```python
if len(memory) > args.batch_size:
    # Sample and update
```
[main.py:84]()

This prevents sampling errors during the initial experience collection phase.

### Persistence Mechanisms

The `ReplayMemory` class supports saving and loading buffers for experiment resumption or transfer learning.

**Save Buffer**

The `save_buffer` method [replay_memory.py:27-36]() provides:

| Feature | Implementation |
|---------|---------------|
| Directory creation | Creates `checkpoints/` if not exists |
| Default naming | `checkpoints/sac_buffer_{env_name}_{suffix}` |
| Custom paths | Optional `save_path` parameter |
| Format | Python pickle for serialization |

**Load Buffer**

The `load_buffer` method [replay_memory.py:38-43]() restores a saved buffer and correctly sets the position:

```python
self.position = len(self.buffer) % self.capacity
```

This ensures that subsequent `push` operations continue from the correct position in the circular buffer, maintaining the FIFO property even after loading.

Sources: [replay_memory.py:27-43]()

## Integration with Training Loop

The replay memory integrates with the main training loop as a critical component of the off-policy learning process.

**Diagram: Memory Lifecycle in Training**
```mermaid
sequenceDiagram
    participant Main as main.py
    participant Env as gym.Environment
    participant Memory as ReplayMemory
    participant Agent as SAC
    
    Note over Main,Agent: Initialization
    Main->>Memory: ReplayMemory(args.replay_size, args.seed)
    
    Note over Main,Agent: Episode Loop
    loop Each Step
        Main->>Env: step(action)
        Env-->>Main: next_state, reward, done
        Main->>Main: Compute mask from done signal
        Main->>Memory: push(state, action, reward, next_state, mask)
        
        alt len(memory) > batch_size
            loop updates_per_step times
                Main->>Memory: sample(batch_size)
                Memory-->>Main: state, action, reward, next_state, done
                Main->>Agent: update_parameters(memory, batch_size, updates)
                Note over Agent: Agent internally calls memory.sample()
            end
        end
    end
```

Sources: [main.py:65-108]()

**Key integration points:**

1. **Initialization** [main.py:66](): Created with capacity from `args.replay_size` (default: 1,000,000)

2. **Experience collection** [main.py:106](): After each environment step, the transition is pushed to memory

3. **Sampling control** [main.py:84](): Training only begins when `len(memory) > args.batch_size` ensures sufficient data

4. **Batch retrieval**: The SAC agent's `update_parameters` method receives the memory object and samples from it internally

## Configuration and Usage

### Command-Line Configuration

The replay memory capacity is configured via the `--replay_size` argument:

```bash
python main.py --env-name Humanoid-v2 --replay_size 1000000
```

Default value: 1,000,000 transitions [main.py:43-44]()

For memory-constrained environments, reduce this value:
```bash
python main.py --env-name HalfCheetah-v2 --replay_size 100000
```

Sources: [README.md:78](), [main.py:43-44]()

### Memory Requirements

**Storage per transition:**
- State array: `state_dim * 4` bytes (float32)
- Action array: `action_dim * 4` bytes (float32)
- Reward: 4 bytes (float32)
- Next state: `state_dim * 4` bytes (float32)
- Done mask: 4 bytes (float32)

**Example calculation for HalfCheetah-v2:**
- State dimension: 17
- Action dimension: 6
- Bytes per transition: `(17 + 6 + 1 + 17 + 1) * 4 = 168 bytes`
- Total for 1M capacity: `168 MB` (plus Python overhead)

### Sampling Strategy

The implementation uses **uniform random sampling** without prioritization. Key characteristics:

| Property | Value | Rationale |
|----------|-------|-----------|
| Sampling method | Uniform random | Simplicity and unbiased updates |
| Replacement | Without | Avoids duplicate experiences in a batch |
| Batch size | 256 (default) | Balances gradient quality and compute |

Uniform sampling works well for SAC, which is an off-policy algorithm. More sophisticated prioritized experience replay is not implemented but could be added as an extension.

Sources: [replay_memory.py:19-22](), [main.py:31-32]()

## Technical Specifications

### Class Definition Summary

```
Class: ReplayMemory
Location: replay_memory.py:6-44
Dependencies: random, numpy, os, pickle
```

**Public Methods:**

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__init__` | `capacity: int, seed: int` | None | Initialize buffer |
| `push` | `state, action, reward, next_state, done` | None | Store transition |
| `sample` | `batch_size: int` | `tuple[np.ndarray, ...]` | Get random batch |
| `__len__` | None | `int` | Current buffer size |
| `save_buffer` | `env_name: str, suffix: str, save_path: str` | None | Serialize to disk |
| `load_buffer` | `save_path: str` | None | Deserialize from disk |

**Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `capacity` | int | Maximum buffer size |
| `buffer` | list | Storage for transitions |
| `position` | int | Current write index (0 to capacity-1) |

Sources: [replay_memory.py:6-44]()

### Thread Safety

The current implementation is **not thread-safe**. Concurrent `push` or `sample` operations from multiple threads could cause race conditions on `self.position` and `self.buffer`. For multi-threaded training, synchronization mechanisms would need to be added.

### Random Seed Behavior

The random seed [replay_memory.py:8]() only affects the `sample` method's randomness, not the `push` order. Two memory instances with the same seed will produce identical sample sequences if they contain the same data, enabling reproducible experiments.

Sources: [replay_memory.py:7-8]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



## Purpose and Scope

This page documents the utility functions provided in [utils.py:1-29](). These are low-level helper functions that support the SAC agent's operation, primarily focused on target network updates and numerical stability. The utilities module provides essential operations used during the training loop but does not contain agent logic or neural network definitions.

For information about how these utilities are used within the SAC agent, see [SAC Agent](#4). For details on the neural network models that are updated using these functions, see [Neural Network Models](#5).

**Sources:** [utils.py:1-29](), [sac.py:1-139]()

---

## Overview

The `utils.py` module contains four core functions organized into two categories:

| Category | Function | Primary Use |
|----------|----------|-------------|
| **Target Network Updates** | `soft_update(target, source, tau)` | Continuous blending of target network parameters |
| | `hard_update(target, source)` | Direct copying of network parameters |
| **Numerical Stability** | `create_log_gaussian(mean, log_std, t)` | Compute log probability of Gaussian distribution |
| | `logsumexp(inputs, dim, keepdim)` | Numerically stable log-sum-exp operation |

The target network update functions are critical to the SAC algorithm's stability and are invoked during every training update. The numerical stability functions support mathematical operations in policy networks, though they are not directly called by the current implementation.

**Sources:** [utils.py:1-29]()

---

## Target Network Update Functions

Target networks are a key component of off-policy reinforcement learning algorithms. The SAC agent maintains a separate target Q-network (`critic_target`) that is updated more slowly than the main Q-network (`critic`) to provide stable learning targets.

### Function Architecture

```mermaid
graph TB
    subgraph "SAC Agent Networks"
        Critic["critic<br/>(QNetwork)"]
        CriticTarget["critic_target<br/>(QNetwork)"]
    end
    
    subgraph "Update Functions (utils.py)"
        SoftUpdate["soft_update(target, source, tau)<br/>Line 22-24"]
        HardUpdate["hard_update(target, source)<br/>Line 26-28"]
    end
    
    subgraph "Update Parameters"
        Tau["tau parameter<br/>(e.g., 0.005)"]
        Interval["target_update_interval<br/>(e.g., 1 or 1000)"]
    end
    
    Critic -->|"source parameters"| SoftUpdate
    CriticTarget -->|"target parameters"| SoftUpdate
    Tau -->|"blending coefficient"| SoftUpdate
    SoftUpdate -->|"θ' ← τθ + (1-τ)θ'"| CriticTarget
    
    Critic -->|"source parameters"| HardUpdate
    CriticTarget -->|"target parameters"| HardUpdate
    HardUpdate -->|"θ' ← θ"| CriticTarget
    
    Interval -.controls.-> SoftUpdate
    Interval -.controls.-> HardUpdate
```

**Sources:** [utils.py:22-28](), [sac.py:101-102](), [sac.py:26]()

### soft_update

The `soft_update` function performs exponential moving average updates of target network parameters, gradually blending the target network weights toward the current network weights.

**Function signature:**
```python
soft_update(target, source, tau)
```

**Implementation:** [utils.py:22-24]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | `torch.nn.Module` | The target network to be updated |
| `source` | `torch.nn.Module` | The source network providing updated parameters |
| `tau` | `float` | Blending coefficient in range (0, 1), typically 0.001-0.01 |

**Update Rule:**

For each parameter pair:
```
θ_target ← (1 - τ) * θ_target + τ * θ_source
```

This smoothly interpolates between the old target parameters and the new source parameters, where smaller `tau` values result in slower updates.

**Usage in SAC:**

The SAC agent calls `soft_update` conditionally based on the update counter:

[sac.py:101-102]()
```python
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```

**Typical Configuration:**
- Standard SAC: `tau=0.005`, `target_update_interval=1` (update every step)
- Hard update variant: Not used when using hard updates

**Sources:** [utils.py:22-24](), [sac.py:101-102]()

### hard_update

The `hard_update` function performs a complete parameter copy from the source network to the target network, replacing all target parameters at once.

**Function signature:**
```python
hard_update(target, source)
```

**Implementation:** [utils.py:26-28]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | `torch.nn.Module` | The target network to be updated |
| `source` | `torch.nn.Module` | The source network providing parameters to copy |

**Update Rule:**

For each parameter pair:
```
θ_target ← θ_source
```

This creates an exact copy of the source network parameters in the target network.

**Usage in SAC:**

1. **Initialization:** [sac.py:26]()
   ```python
   hard_update(self.critic_target, self.critic)
   ```
   Called once during SAC agent initialization to synchronize the target network with the critic.

2. **Periodic Updates (Variant):** When using `tau=1.0` and a larger `target_update_interval` (e.g., 1000), the conditional update at [sac.py:101-102]() effectively performs hard updates periodically:
   ```python
   if updates % self.target_update_interval == 0:
       soft_update(self.critic_target, self.critic, self.tau)  # With tau=1.0, this is a hard update
   ```

**Sources:** [utils.py:26-28](), [sac.py:26](), [sac.py:101-102]()

### Update Strategy Comparison

```mermaid
graph LR
    subgraph "Soft Update Strategy"
        S1["Update Counter"] -->|"Every step"| S2["soft_update"]
        S2 -->|"τ = 0.005"| S3["Smooth blend<br/>θ' ← 0.995θ' + 0.005θ"]
    end
    
    subgraph "Hard Update Strategy"
        H1["Update Counter"] -->|"Every 1000 steps"| H2["soft_update<br/>(with τ=1.0)"]
        H2 -->|"τ = 1.0"| H3["Complete copy<br/>θ' ← θ"]
    end
```

| Strategy | `tau` | `target_update_interval` | Behavior | Use Case |
|----------|-------|-------------------------|----------|----------|
| **Continuous Soft Updates** | 0.001-0.01 | 1 | Smooth, gradual updates every step | Standard SAC, improved stability |
| **Periodic Hard Updates** | 1.0 | 100-1000 | Sudden, complete replacement | Similar to TD3/DDPG, reduced computation |

**Sources:** [sac.py:12-13](), [sac.py:17](), [sac.py:101-102]()

---

## Numerical Stability Functions

These functions provide numerically stable implementations of mathematical operations used in probabilistic computations. While defined in the utilities module, they are not directly invoked by the current SAC implementation but are available for use in policy network implementations or extensions.

### create_log_gaussian

Computes the log probability of a value under a Gaussian (normal) distribution with given mean and log standard deviation.

**Function signature:**
```python
create_log_gaussian(mean, log_std, t)
```

**Implementation:** [utils.py:4-10]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `mean` | `torch.Tensor` | Mean of the Gaussian distribution |
| `log_std` | `torch.Tensor` | Log of the standard deviation |
| `t` | `torch.Tensor` | Value(s) to evaluate probability at |

**Mathematical Operation:**

Computes: log p(t | μ, σ) = -0.5 * [(t - μ) / σ]² - log σ - 0.5 * log(2π) * dim

**Key Features:**
- Uses log space for numerical stability (avoids underflow)
- Accepts log of standard deviation directly (common in neural networks)
- Vectorized for batch processing

**Sources:** [utils.py:4-10]()

### logsumexp

Computes the logarithm of the sum of exponentials in a numerically stable manner.

**Function signature:**
```python
logsumexp(inputs, dim=None, keepdim=False)
```

**Implementation:** [utils.py:12-20]()

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | `torch.Tensor` | Input tensor |
| `dim` | `int` or `None` | Dimension along which to compute (default: flatten all) |
| `keepdim` | `bool` | Whether to retain the reduced dimension |

**Mathematical Operation:**

Computes: log(Σᵢ exp(xᵢ)) = max(x) + log(Σᵢ exp(xᵢ - max(x)))

**Numerical Stability:**
The standard computation `log(sum(exp(inputs)))` can overflow or underflow. By subtracting the maximum value before exponentiation and adding it back after the logarithm, this function avoids numerical issues:

```
log(Σ exp(x)) = log(Σ exp(x - max(x)) * exp(max(x)))
               = max(x) + log(Σ exp(x - max(x)))
```

**Sources:** [utils.py:12-20]()

---

## Integration with SAC Training Loop

The following diagram illustrates how the utility functions integrate into the SAC agent's training flow:

```mermaid
sequenceDiagram
    participant Init as "SAC.__init__"
    participant Update as "SAC.update_parameters"
    participant Critic as "critic (QNetwork)"
    participant Target as "critic_target (QNetwork)"
    participant Utils as "utils.py"
    
    Note over Init,Utils: Initialization Phase
    Init->>Critic: Create QNetwork
    Init->>Target: Create QNetwork (copy architecture)
    Init->>Utils: hard_update(target, critic)
    Utils->>Target: θ_target ← θ_critic
    
    Note over Init,Utils: Training Loop (每 update)
    Update->>Critic: Compute Q-values, gradients
    Update->>Critic: optimizer.step() updates parameters
    
    alt updates % target_update_interval == 0
        Note over Update,Utils: Conditional Target Update
        Update->>Utils: soft_update(target, critic, tau)
        Utils->>Target: θ_target ← (1-τ)θ_target + τθ_critic
    end
    
    Note over Update,Target: Target used for next iteration
    Update->>Target: Compute stable Q-value targets
```

**Sources:** [sac.py:22-26](), [sac.py:52-104]()

### Usage Patterns

**Initialization Pattern:**
```python
# Create networks
self.critic = QNetwork(...)
self.critic_target = QNetwork(...)

# Synchronize target with source
hard_update(self.critic_target, self.critic)
```
[sac.py:22-26]()

**Training Loop Pattern:**
```python
# Update critic network
critic_optim.step()

# Conditionally update target network
if updates % self.target_update_interval == 0:
    soft_update(self.critic_target, self.critic, self.tau)
```
[sac.py:72-74](), [sac.py:101-102]()

**Sources:** [sac.py:22-26](), [sac.py:52-104]()

---

## Configuration Impact

The behavior of target network updates is controlled by command-line arguments that are passed to the SAC agent:

| Argument | Default | Effect on Utils |
|----------|---------|-----------------|
| `--tau` | 0.005 | Controls blending coefficient in `soft_update` |
| `--target_update_interval` | 1 | Controls frequency of target network updates |

**Configuration Scenarios:**

```mermaid
graph TD
    Config["Command-line Arguments"]
    
    Config -->|"--tau 0.005<br/>--target_update_interval 1"| V1["Standard SAC<br/>Frequent soft updates"]
    Config -->|"--tau 1.0<br/>--target_update_interval 1000"| V2["Hard Update Variant<br/>Periodic full copy"]
    
    V1 -->|"Every step"| SU1["soft_update called<br/>Small changes accumulated"]
    V2 -->|"Every 1000 steps"| SU2["soft_update acts as hard_update<br/>Large periodic changes"]
    
    SU1 --> R1["More stable<br/>Higher computational cost"]
    SU2 --> R2["Less stable<br/>Lower computational cost"]
```

For more information on how these configurations affect different SAC variants, see [SAC Variants](#8.2).

**Sources:** [sac.py:12-13](), [sac.py:17](), [sac.py:101-102]()

---

## Implementation Details

### Parameter Iteration

Both update functions iterate through paired parameters using Python's `zip` function:

```python
for target_param, param in zip(target.parameters(), source.parameters()):
    # Update operation
```

This pattern assumes:
- Both networks have identical architectures
- Parameters are returned in the same order
- All parameters should be updated (no selective updating)

**Sources:** [utils.py:23-24](), [utils.py:27-28]()

### In-Place Operations

Both functions use in-place tensor operations (`.data.copy_()`) to modify parameters directly without creating new tensors:

```python
target_param.data.copy_(new_value)
```

This approach:
- Avoids unnecessary memory allocation
- Preserves gradient computation graphs
- Operates efficiently on GPU tensors

**Sources:** [utils.py:24](), [utils.py:28]()

### No Return Values

Neither update function returns a value. They modify the target network's parameters in-place as a side effect.

**Sources:** [utils.py:22-28]()

---

## Summary

The utility functions provide essential low-level operations for the SAC algorithm:

- **`soft_update`**: Enables smooth target network updates for stable learning (most commonly used)
- **`hard_update`**: Provides initialization and periodic synchronization of target networks
- **`create_log_gaussian`**: Supports numerically stable probability computations
- **`logsumexp`**: Provides overflow-safe log-sum-exp operations

The target network update functions are invoked hundreds of thousands of times during a typical training run, making their efficiency and correctness critical to the SAC algorithm's performance. The choice between soft and hard update strategies significantly impacts training stability and computational cost.

**Sources:** [utils.py:1-29](), [sac.py:1-139]()

---

# Page: Configuration and Variants

# Configuration and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [model.py](model.py)
- [sac.py](sac.py)

</details>



This page documents the configuration system that controls training behavior and algorithm variants in the PyTorch Soft Actor-Critic implementation. The system supports multiple SAC variants through command-line arguments that modify network architectures, update strategies, and entropy tuning mechanisms.

For detailed documentation on individual arguments, see [Command-Line Arguments](#8.1). For the three specific SAC variants and when to use them, see [SAC Variants](#8.2). For automatic entropy tuning configuration, see [Automatic Entropy Tuning](#8.3).

## Configuration System Overview

The configuration system is implemented through Python's `argparse` module in [main.py:11-47](). All configuration parameters are exposed as command-line arguments, parsed into an `args` object, and passed to the SAC agent during initialization. This design allows complete control over algorithm behavior without modifying code.

The configuration parameters control three primary aspects:
1. **Algorithm variant selection** - Policy type, update strategy, entropy tuning
2. **Hyperparameters** - Learning rates, discount factors, network sizes
3. **Training logistics** - Environment selection, random seeds, GPU usage, logging

**Configuration Flow Through System**

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--policy<br/>--tau<br/>--target_update_interval<br/>--automatic_entropy_tuning<br/>etc."]
    
    Parser["argparse.ArgumentParser<br/>main.py:11-47"]
    ArgsObj["args object<br/>Contains all parsed values"]
    
    subgraph "Initialization (main.py:49-66)"
        EnvSetup["Environment Setup<br/>env = gym.make(args.env_name)<br/>line 51"]
        AgentInit["SAC Agent Initialization<br/>agent = SAC(..., args)<br/>line 59"]
        MemoryInit["ReplayMemory Initialization<br/>memory = ReplayMemory(args.replay_size, args.seed)<br/>line 66"]
    end
    
    subgraph "SAC Agent (sac.py:10-42)"
        PolicyChoice{"args.policy"}
        GaussianPath["GaussianPolicy<br/>model.py:64-112"]
        DeterministicPath["DeterministicPolicy<br/>model.py:114-153"]
        CriticSetup["QNetwork (dual critics)<br/>model.py:34-61"]
        EntropySetup["Entropy tuning setup<br/>if args.automatic_entropy_tuning"]
    end
    
    subgraph "Training Loop (main.py:72-141)"
        ActionSelection["Action Selection<br/>Uses args.start_steps<br/>line 79-82"]
        UpdateLogic["Parameter Updates<br/>Uses args.updates_per_step<br/>Uses args.batch_size<br/>line 84-95"]
        TargetUpdate["Target Network Update<br/>Uses args.tau<br/>Uses args.target_update_interval<br/>sac.py:101-102"]
    end
    
    CLI --> Parser
    Parser --> ArgsObj
    ArgsObj --> EnvSetup
    ArgsObj --> AgentInit
    ArgsObj --> MemoryInit
    
    AgentInit --> PolicyChoice
    PolicyChoice -->|"Gaussian"| GaussianPath
    PolicyChoice -->|"Deterministic"| DeterministicPath
    AgentInit --> CriticSetup
    AgentInit --> EntropySetup
    
    ArgsObj --> ActionSelection
    ArgsObj --> UpdateLogic
    UpdateLogic --> TargetUpdate
```

Sources: [main.py:11-47](), [main.py:51](), [main.py:59](), [main.py:66](), [sac.py:10-42](), [sac.py:101-102]()

## SAC Variants Overview

The implementation supports three distinct SAC algorithm variants by combining different policy types and target network update strategies. Each variant trades off exploration, stability, and computational efficiency differently.

| Variant | Policy Type | Target Update | Key Arguments | Use Case |
|---------|-------------|---------------|---------------|----------|
| **Standard SAC** | Gaussian | Soft (continuous) | `--policy Gaussian` (default) | Maximum exploration, entropy regularization |
| **SAC with Hard Updates** | Gaussian | Hard (periodic) | `--tau 1 --target_update_interval 1000` | Stable learning, reduced computation |
| **Deterministic SAC** | Deterministic | Hard (periodic) | `--policy Deterministic --tau 1 --target_update_interval 1000` | Similar to TD3/DDPG, noise-based exploration |

**Variant Selection Decision Tree**

```mermaid
graph TD
    Start["Select SAC Variant"]
    
    Q1{"Need stochastic<br/>exploration with<br/>entropy regularization?"}
    Q2{"Computational<br/>budget allows<br/>per-step updates?"}
    Q3{"Need continuous<br/>blending of<br/>target networks?"}
    
    V1["Standard SAC<br/>--policy Gaussian<br/>Default settings"]
    V2["SAC with Hard Updates<br/>--policy Gaussian<br/>--tau 1<br/>--target_update_interval 1000"]
    V3["Deterministic SAC<br/>--policy Deterministic<br/>--tau 1<br/>--target_update_interval 1000"]
    
    Start --> Q1
    Q1 -->|Yes| Q2
    Q1 -->|No| V3
    
    Q2 -->|Yes| Q3
    Q2 -->|No| V2
    
    Q3 -->|Yes| V1
    Q3 -->|No| V2
```

Sources: [README.md:31-47](), [sac.py:16](), [sac.py:17](), [sac.py:28-42]()

## Key Configuration Parameters

The following parameters have the most significant impact on algorithm behavior:

### Policy Type (`--policy`)

Controls which neural network architecture implements the policy.

```mermaid
graph LR
    PolicyArg["--policy argument<br/>main.py:14-15"]
    
    PolicyType["args.policy<br/>stored in SAC agent<br/>sac.py:16"]
    
    Conditional{"Policy Type Check<br/>sac.py:28"}
    
    Gaussian["GaussianPolicy instantiation<br/>sac.py:35<br/>Outputs: action, log_prob, mean<br/>Stochastic sampling<br/>Reparameterization trick"]
    
    Deterministic["DeterministicPolicy instantiation<br/>sac.py:41<br/>Outputs: action, 0, mean<br/>Deterministic + Gaussian noise<br/>No entropy term (alpha=0)"]
    
    PolicyArg --> PolicyType
    PolicyType --> Conditional
    Conditional -->|"Gaussian"| Gaussian
    Conditional -->|"Deterministic"| Deterministic
```

**Code mapping:**
- `"Gaussian"` → [sac.py:28-36]() → Uses `GaussianPolicy` from [model.py:64-112]()
- `"Deterministic"` → [sac.py:38-42]() → Uses `DeterministicPolicy` from [model.py:114-153]()
- Deterministic mode forces `self.alpha = 0` [sac.py:39]() and disables automatic entropy tuning [sac.py:40]()

Sources: [main.py:14-15](), [sac.py:16](), [sac.py:28-42](), [model.py:64-112](), [model.py:114-153]()

### Target Update Strategy (`--tau` and `--target_update_interval`)

Controls how target networks are synchronized with online networks.

| Parameter | Default | SAC Standard | SAC Hard Update | Effect |
|-----------|---------|--------------|-----------------|--------|
| `--tau` | 0.005 | 0.005 | 1.0 | Blending coefficient: `θ_target = τ*θ + (1-τ)*θ_target` |
| `--target_update_interval` | 1 | 1 | 1000 | Update frequency (every N gradient steps) |

**Update mechanism in code:**

```mermaid
graph TB
    UpdateCall["update_parameters()<br/>called from main.py:88"]
    
    CheckInterval{"updates %<br/>target_update_interval<br/>== 0?<br/>sac.py:101"}
    
    SoftUpdate["soft_update(target, source, tau)<br/>sac.py:102<br/>θ_target = τ*θ + (1-τ)*θ_target"]
    
    NoUpdate["Skip update"]
    
    TauValue{"tau value"}
    
    Continuous["Continuous blending<br/>Small changes each step<br/>tau=0.005, interval=1"]
    
    Periodic["Periodic copy<br/>Large jump every N steps<br/>tau=1.0, interval=1000"]
    
    UpdateCall --> CheckInterval
    CheckInterval -->|Yes| SoftUpdate
    CheckInterval -->|No| NoUpdate
    
    SoftUpdate --> TauValue
    TauValue -->|"tau << 1"| Continuous
    TauValue -->|"tau = 1"| Periodic
```

**Implementation details:**
- The `soft_update` function is defined in [utils.py:1-5]()
- Update check occurs in [sac.py:101-102]()
- When `tau=1.0` and `target_update_interval=1000`, the soft update becomes a hard copy every 1000 steps
- When `tau=0.005` and `target_update_interval=1`, targets are smoothly blended every step

Sources: [main.py:20-21](), [main.py:41-42](), [sac.py:101-102](), [utils.py:1-5](), [README.md:37-47]()

### Entropy Tuning (`--alpha` and `--automatic_entropy_tuning`)

Controls the entropy regularization strength and whether it's learned or fixed.

| Mode | Arguments | Behavior | Code Path |
|------|-----------|----------|-----------|
| **Fixed α** | `--alpha 0.2 --automatic_entropy_tuning False` (default) | α is constant throughout training | [sac.py:14](), no optimizer created |
| **Auto-tuned α** | `--automatic_entropy_tuning True` | α is learned to match target entropy | [sac.py:30-33](), [sac.py:87-94]() |
| **No entropy** | `--policy Deterministic` | α forced to 0 | [sac.py:39]() |

**Automatic entropy tuning implementation:**

```mermaid
graph TB
    Init["SAC Initialization<br/>sac.py:10"]
    
    CheckPolicy{"Policy Type<br/>sac.py:28"}
    
    CheckAuto{"automatic_entropy_tuning<br/>sac.py:30"}
    
    SetupAuto["Setup auto-tuning:<br/>target_entropy = -dim(A)<br/>log_alpha = torch.zeros(1, grad=True)<br/>alpha_optim = Adam([log_alpha])<br/>sac.py:31-33"]
    
    FixedAlpha["Use fixed alpha<br/>from args.alpha<br/>sac.py:14"]
    
    ForceZero["Force alpha = 0<br/>automatic_entropy_tuning = False<br/>sac.py:39-40"]
    
    UpdateLoop["update_parameters()<br/>sac.py:52"]
    
    AutoUpdate["Compute alpha_loss:<br/>-(log_alpha * (log_pi + target_entropy))<br/>Update alpha via gradient<br/>sac.py:87-94"]
    
    NoUpdate["alpha_loss = 0<br/>alpha unchanged<br/>sac.py:97-98"]
    
    Init --> CheckPolicy
    CheckPolicy -->|Gaussian| CheckAuto
    CheckPolicy -->|Deterministic| ForceZero
    
    CheckAuto -->|True| SetupAuto
    CheckAuto -->|False| FixedAlpha
    
    SetupAuto --> UpdateLoop
    FixedAlpha --> UpdateLoop
    ForceZero --> UpdateLoop
    
    UpdateLoop --> AutoUpdate
    UpdateLoop --> NoUpdate
```

Sources: [main.py:24-28](), [sac.py:14](), [sac.py:28-33](), [sac.py:39-40](), [sac.py:87-98]()

## Configuration Example Commands

The following table shows complete command-line invocations for each variant with recommended hyperparameters for different environments:

```mermaid
graph TD
    subgraph "Standard SAC Configuration"
        S1["python main.py --env-name Humanoid-v2 --alpha 0.05"]
        S2["Uses GaussianPolicy (default)<br/>Soft updates: tau=0.005, interval=1<br/>Fixed alpha=0.05<br/>Full entropy regularization"]
    end
    
    subgraph "SAC Hard Update Configuration"
        H1["python main.py --env-name Humanoid-v2 --alpha 0.05 --tau 1 --target_update_interval 1000"]
        H2["Uses GaussianPolicy (default)<br/>Hard updates: tau=1.0, interval=1000<br/>Fixed alpha=0.05<br/>Reduced computational cost"]
    end
    
    subgraph "Deterministic SAC Configuration"
        D1["python main.py --env-name Humanoid-v2 --policy Deterministic --tau 1 --target_update_interval 1000"]
        D2["Uses DeterministicPolicy<br/>Hard updates: tau=1.0, interval=1000<br/>Alpha forced to 0<br/>Noise-based exploration only"]
    end
    
    S1 -.-> S2
    H1 -.-> H2
    D1 -.-> D2
```

**Recommended α values by environment** (from [README.md:82-89]()):

| Environment | Recommended `--alpha` |
|-------------|----------------------|
| HalfCheetah-v2 | 0.2 |
| Hopper-v2 | 0.2 |
| Walker2d-v2 | 0.2 |
| Ant-v2 | 0.2 |
| Humanoid-v2 | 0.05 |

Sources: [README.md:31-47](), [README.md:82-89]()

## Configuration Validation

The implementation performs minimal validation on configuration parameters. Key constraints:

1. **Policy type must be valid:** Only `"Gaussian"` or `"Deterministic"` are accepted [sac.py:28]()
2. **Automatic entropy tuning requires Gaussian policy:** Deterministic policy forces `automatic_entropy_tuning = False` [sac.py:40]()
3. **Tau must be in (0, 1]:** While not explicitly validated, values outside this range will cause incorrect behavior
4. **Target update interval must be ≥ 1:** Checked implicitly via modulo operation [sac.py:101]()

**Configuration interactions:**

```mermaid
graph TD
    Config["Configuration Parameters"]
    
    subgraph "Interactions"
        I1["Policy=Deterministic<br/>→ Forces alpha=0<br/>→ Disables automatic_entropy_tuning"]
        
        I2["tau=1 + large interval<br/>→ Equivalent to hard update<br/>→ More stable but less smooth"]
        
        I3["automatic_entropy_tuning=True<br/>→ Requires Policy=Gaussian<br/>→ Ignores --alpha argument"]
        
        I4["start_steps parameter<br/>→ Affects random exploration<br/>→ Independent of policy type"]
    end
    
    Config --> I1
    Config --> I2
    Config --> I3
    Config --> I4
```

Sources: [sac.py:28-42](), [sac.py:101]()

## Configuration Storage

Configuration is not persisted by default. The implementation does not save configuration parameters in checkpoints [sac.py:107-117](). When loading a checkpoint, users must ensure the same configuration is provided via command-line arguments to recreate the correct network architectures.

**Note:** The [README.md:29]() explicitly states that the `--alpha` argument is not needed when `--automatic_entropy_tuning` is `True`, though the value is still stored internally and ignored during training.

Sources: [sac.py:107-117](), [README.md:29]()

---

# Page: Command-Line Arguments

# Command-Line Arguments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This page documents all command-line arguments accepted by the main training script [main.py](). These arguments control every aspect of the SAC training process, including environment selection, algorithm hyperparameters, network architecture, and training configuration. For information about how these arguments create different SAC variants, see [SAC Variants](#8.2). For details on how arguments affect the SAC agent initialization, see [SAC Agent](#4).

**Sources:** [main.py:11-47](), [README.md:16-89]()

## Argument Parser Structure

The argument parser is defined at the module level in [main.py:11-47]() using Python's `argparse.ArgumentParser`. Arguments are parsed immediately after definition via `parser.parse_args()` at [main.py:47](), making the `args` object available throughout the training script.

```mermaid
graph TB
    Parser["argparse.ArgumentParser<br/>main.py:11"]
    
    subgraph "Argument Categories"
        Env["Environment Arguments<br/>--env-name<br/>--seed"]
        Policy["Policy Arguments<br/>--policy<br/>--automatic_entropy_tuning<br/>--alpha"]
        Training["Training Arguments<br/>--num_steps<br/>--start_steps<br/>--batch_size<br/>--updates_per_step"]
        RL["RL Hyperparameters<br/>--gamma<br/>--tau<br/>--lr<br/>--target_update_interval"]
        Network["Network Arguments<br/>--hidden_size"]
        Memory["Memory Arguments<br/>--replay_size"]
        System["System Arguments<br/>--cuda<br/>--eval"]
    end
    
    Args["args object<br/>main.py:47"]
    
    subgraph "System Components"
        GymEnv["gym.make(args.env_name)<br/>main.py:51"]
        SACAgent["SAC(state_dim, action_space, args)<br/>main.py:59"]
        ReplayMem["ReplayMemory(args.replay_size, args.seed)<br/>main.py:66"]
        Loop["Training Loop Logic<br/>main.py:72-141"]
    end
    
    Parser --> Env
    Parser --> Policy
    Parser --> Training
    Parser --> RL
    Parser --> Network
    Parser --> Memory
    Parser --> System
    
    Env --> Args
    Policy --> Args
    Training --> Args
    RL --> Args
    Network --> Args
    Memory --> Args
    System --> Args
    
    Args --> GymEnv
    Args --> SACAgent
    Args --> ReplayMem
    Args --> Loop
```

**Sources:** [main.py:11-47]()

## Complete Argument Reference

The following table lists all 17 command-line arguments in the order they are defined in [main.py:11-47]():

| Argument | Type | Default | Metavar | Description |
|----------|------|---------|---------|-------------|
| `--env-name` | str | `"HalfCheetah-v2"` | - | Mujoco Gym environment name |
| `--policy` | str | `"Gaussian"` | - | Policy type: `Gaussian` or `Deterministic` |
| `--eval` | bool | `True` | - | Evaluates policy every 10 episodes |
| `--gamma` | float | `0.99` | `G` | Discount factor for rewards (γ) |
| `--tau` | float | `0.005` | `G` | Target smoothing coefficient (τ) |
| `--lr` | float | `0.0003` | `G` | Learning rate for all optimizers |
| `--alpha` | float | `0.2` | `G` | Temperature parameter (α) for entropy term |
| `--automatic_entropy_tuning` | bool | `False` | `G` | Automatically adjust α during training |
| `--seed` | int | `123456` | `N` | Random seed for reproducibility |
| `--batch_size` | int | `256` | `N` | Minibatch size for network updates |
| `--num_steps` | int | `1000001` | `N` | Maximum number of environment steps |
| `--hidden_size` | int | `256` | `N` | Hidden layer size for all networks |
| `--updates_per_step` | int | `1` | `N` | Network updates per environment step |
| `--start_steps` | int | `10000` | `N` | Steps of random exploration before policy use |
| `--target_update_interval` | int | `1` | `N` | Update frequency for target networks |
| `--replay_size` | int | `1000000` | `N` | Replay buffer capacity |
| `--cuda` | bool (flag) | `False` | - | Enable GPU acceleration |

**Sources:** [main.py:11-47](), [README.md:49-80]()

## Environment and Seeding Arguments

### --env-name

**Location:** [main.py:12-13]()  
**Usage:** [main.py:51]()

Specifies the OpenAI Gym environment name. The environment is instantiated via `gym.make(args.env_name)` at [main.py:51](). The implementation is designed for continuous control Mujoco environments.

**Recommended environments with their alpha values:**

| Environment | Recommended `--alpha` |
|-------------|----------------------|
| `HalfCheetah-v2` | 0.2 |
| `Hopper-v2` | 0.2 |
| `Walker2d-v2` | 0.2 |
| `Ant-v2` | 0.2 |
| `Humanoid-v2` | 0.05 |

**Sources:** [README.md:82-89](), [main.py:51-53]()

### --seed

**Location:** [main.py:29-30]()  
**Usage:** [main.py:52-56](), [main.py:66]()

Sets random seeds for reproducibility across:
- Environment: `env.seed(args.seed)` at [main.py:52]()
- Action space: `env.action_space.seed(args.seed)` at [main.py:53]()
- PyTorch: `torch.manual_seed(args.seed)` at [main.py:55]()
- NumPy: `np.random.seed(args.seed)` at [main.py:56]()
- Replay memory: Passed to `ReplayMemory(args.replay_size, args.seed)` at [main.py:66]()

**Sources:** [main.py:29-30](), [main.py:52-56](), [main.py:66]()

## Policy Configuration Arguments

### --policy

**Location:** [main.py:14-15]()  
**Usage:** [main.py:59]()

Selects the policy network type, passed to the SAC agent constructor at [main.py:59](). Valid values:
- `"Gaussian"`: Stochastic policy using reparameterization trick (default)
- `"Deterministic"`: Deterministic policy similar to TD3/DDPG

This argument directly determines which policy class is instantiated within the SAC agent. See [Policy Networks](#5.2) for implementation details and [SAC Variants](#8.2) for usage patterns.

**Sources:** [main.py:14-15](), [README.md:57-58]()

### --alpha

**Location:** [main.py:24-26]()  
**Usage:** [main.py:59]()

Temperature parameter (α) that controls the relative importance of entropy maximization versus reward maximization in the SAC objective. Higher values encourage more exploration. Passed to SAC constructor at [main.py:59]().

**Note:** This parameter is ignored when `--automatic_entropy_tuning` is `True`, as stated in [README.md:29](). See [Automatic Entropy Tuning](#8.3) for details.

**Sources:** [main.py:24-26](), [README.md:64-66](), [README.md:29]()

### --automatic_entropy_tuning

**Location:** [main.py:27-28]()  
**Usage:** [main.py:59]()

Enables automatic adjustment of the entropy coefficient (α) during training. When `True`, the SAC agent learns α as a trainable parameter instead of using the fixed `--alpha` value. This is passed to the SAC constructor at [main.py:59]() and affects the agent's internal optimization.

See [Automatic Entropy Tuning](#8.3) for detailed mechanism.

**Sources:** [main.py:27-28](), [README.md:67-68]()

## Training Configuration Arguments

```mermaid
graph LR
    subgraph "Training Timeline"
        Start["Training Start<br/>total_numsteps = 0"]
        Random["Random Exploration Phase<br/>total_numsteps < start_steps"]
        Policy["Policy-Guided Phase<br/>total_numsteps >= start_steps"]
        End["Training Complete<br/>total_numsteps > num_steps"]
    end
    
    StartSteps["--start_steps<br/>default: 10000"]
    NumSteps["--num_steps<br/>default: 1000001"]
    BatchSize["--batch_size<br/>default: 256"]
    UpdatesPerStep["--updates_per_step<br/>default: 1"]
    
    Start --> Random
    Random --> Policy
    Policy --> End
    
    StartSteps -.controls.-> Random
    NumSteps -.controls.-> End
    
    subgraph "Update Logic"
        MemCheck["len(memory) > batch_size?"]
        Updates["for i in range(updates_per_step):<br/>agent.update_parameters()"]
    end
    
    BatchSize -.enables.-> MemCheck
    UpdatesPerStep -.controls.-> Updates
```

**Sources:** [main.py:31-44](), [main.py:79-89]()

### --num_steps

**Location:** [main.py:33-34]()  
**Usage:** [main.py:110]()

Maximum number of environment steps (interactions) before training terminates. The training loop at [main.py:72-141]() breaks when `total_numsteps > args.num_steps` at [main.py:110-111]().

**Note:** The default value is `1000001` (not `1000000`) at [main.py:33]().

**Sources:** [main.py:33-34](), [main.py:110-111]()

### --start_steps

**Location:** [main.py:39-40]()  
**Usage:** [main.py:79]()

Number of initial steps during which actions are sampled uniformly at random from the action space (`env.action_space.sample()`) rather than from the policy. This enables initial exploration before the policy has learned anything useful. The condition `args.start_steps > total_numsteps` at [main.py:79]() controls when to switch from random to policy-based action selection.

**Sources:** [main.py:39-40](), [main.py:79-82]()

### --batch_size

**Location:** [main.py:31-32]()  
**Usage:** [main.py:84](), [main.py:88]()

Minibatch size for sampling from replay memory. The training loop checks `len(memory) > args.batch_size` at [main.py:84]() before performing updates, then passes `args.batch_size` to `agent.update_parameters()` at [main.py:88]().

**Sources:** [main.py:31-32](), [main.py:84-88]()

### --updates_per_step

**Location:** [main.py:37-38]()  
**Usage:** [main.py:86]()

Number of gradient update iterations per environment step. The loop at [main.py:86]() performs `args.updates_per_step` calls to `agent.update_parameters()` for each environment transition. Setting this to values >1 can improve sample efficiency at the cost of computational time.

**Sources:** [main.py:37-38](), [main.py:86-95]()

### --eval

**Location:** [main.py:16-17]()  
**Usage:** [main.py:116]()

Enables periodic policy evaluation. When `True`, every 10 episodes the script evaluates the current policy deterministically over 10 test episodes at [main.py:116-139](). Results are logged to TensorBoard as `avg_reward/test`.

**Sources:** [main.py:16-17](), [main.py:116-139]()

## Reinforcement Learning Hyperparameters

```mermaid
graph TB
    subgraph "RL Hyperparameters in SAC Agent"
        Gamma["--gamma (γ)<br/>Discount factor<br/>default: 0.99"]
        Tau["--tau (τ)<br/>Target smoothing<br/>default: 0.005"]
        LR["--lr<br/>Learning rate<br/>default: 0.0003"]
        TargetInterval["--target_update_interval<br/>Update frequency<br/>default: 1"]
    end
    
    subgraph "SAC Constructor Usage"
        SACInit["SAC(__init__)<br/>sac.py"]
        Optimizers["Adam Optimizers<br/>lr=args.lr"]
        TargetInit["Target Networks<br/>hard_update()"]
    end
    
    subgraph "Update Parameters Usage"
        UpdateMethod["update_parameters()<br/>sac.py"]
        CriticLoss["Critic Loss<br/>Q - (r + γ * V_target)"]
        TargetUpdate["Target Update<br/>if updates % interval == 0:<br/>soft_update(τ)"]
    end
    
    Gamma --> SACInit
    LR --> SACInit
    Tau --> SACInit
    TargetInterval --> SACInit
    
    LR --> Optimizers
    SACInit --> UpdateMethod
    
    Gamma --> CriticLoss
    Tau --> TargetUpdate
    TargetInterval --> TargetUpdate
```

**Sources:** [main.py:18-23](), [main.py:41-42](), [main.py:59]()

### --gamma

**Location:** [main.py:18-19]()  
**Usage:** [main.py:59]()

Discount factor (γ) for future rewards in the Bellman equation. Determines how much the agent values future rewards relative to immediate rewards. A value of `0.99` means future rewards are discounted by 1% per time step. Passed to the SAC agent at [main.py:59]() and used in computing critic targets. See [Parameter Updates](#4.3) for usage in loss computation.

**Sources:** [main.py:18-19](), [README.md:61]()

### --tau

**Location:** [main.py:20-21]()  
**Usage:** [main.py:59]()

Target network smoothing coefficient (τ) for soft updates. Controls the rate at which target networks track the online networks using the update rule: `θ_target = τ * θ_online + (1 - τ) * θ_target`. A smaller value (default `0.005`) results in smoother, more stable updates. 

**Special case:** Setting `--tau 1` with appropriate `--target_update_interval` implements hard (periodic) updates instead of soft updates, creating the "SAC with Hard Updates" variant. See [SAC Variants](#8.2).

**Sources:** [main.py:20-21](), [README.md:62]()

### --lr

**Location:** [main.py:22-23]()  
**Usage:** [main.py:59]()

Learning rate for all Adam optimizers (policy, critic, and alpha optimizers). A single learning rate is used for all networks for simplicity. Passed to SAC constructor at [main.py:59]().

**Sources:** [main.py:22-23](), [README.md:63]()

### --target_update_interval

**Location:** [main.py:41-42]()  
**Usage:** [main.py:59]()

Frequency (in number of gradient updates) at which target networks are updated. With default value `1`, targets are updated after every gradient step. Setting higher values (e.g., `1000`) with `--tau 1` creates periodic hard updates.

The update counter is tracked by the `updates` variable at [main.py:88]() and controls target update frequency within the SAC agent.

**Sources:** [main.py:41-42](), [README.md:75-77]()

## Network Architecture Arguments

### --hidden_size

**Location:** [main.py:35-36]()  
**Usage:** [main.py:59]()

Hidden layer size for all neural networks (policy network, Q-networks, and value network). All networks use the same hidden size for consistency. Passed to SAC constructor at [main.py:59](), which then uses it to initialize all network architectures. See [Neural Network Models](#5) for network architecture details.

**Sources:** [main.py:35-36](), [README.md:72]()

## Memory and System Arguments

### --replay_size

**Location:** [main.py:43-44]()  
**Usage:** [main.py:66]()

Capacity of the replay buffer. Determines how many transitions can be stored before old transitions are overwritten in the circular buffer. Passed directly to `ReplayMemory` constructor at [main.py:66]().

**Sources:** [main.py:43-44](), [README.md:78]()

### --cuda

**Location:** [main.py:45-46]()  
**Usage:** [main.py:59]()

Flag to enable GPU acceleration. When provided (no value needed due to `action="store_true"`), PyTorch tensors and models are moved to CUDA device. Passed to SAC constructor at [main.py:59](). Default is CPU-only execution.

**Sources:** [main.py:45-46](), [README.md:79]()

## Argument Flow Through System

The following diagram shows how command-line arguments are consumed by different system components:

```mermaid
graph TB
    CLI["Command Line<br/>python main.py [args]"]
    
    subgraph "Parsing - main.py:11-47"
        Parser["ArgumentParser"]
        ArgsObj["args object<br/>Namespace"]
    end
    
    subgraph "Environment Setup - main.py:49-56"
        EnvName["args.env_name"]
        SeedArg["args.seed"]
        GymEnv["gym.make()"]
        Seeds["Seeding:<br/>env.seed()<br/>torch.manual_seed()<br/>np.random.seed()"]
    end
    
    subgraph "SAC Agent - main.py:59"
        SACCons["SAC Constructor"]
        AgentArgs["Uses:<br/>policy, eval, gamma, tau,<br/>lr, alpha, automatic_entropy_tuning,<br/>seed, batch_size, hidden_size,<br/>updates_per_step, target_update_interval,<br/>cuda"]
    end
    
    subgraph "Replay Memory - main.py:66"
        MemCons["ReplayMemory Constructor"]
        MemArgs["Uses:<br/>replay_size, seed"]
    end
    
    subgraph "Training Loop - main.py:72-141"
        LoopArgs["Uses:<br/>start_steps, num_steps,<br/>batch_size, updates_per_step,<br/>eval"]
    end
    
    CLI --> Parser
    Parser --> ArgsObj
    
    ArgsObj --> EnvName
    ArgsObj --> SeedArg
    ArgsObj --> AgentArgs
    ArgsObj --> MemArgs
    ArgsObj --> LoopArgs
    
    EnvName --> GymEnv
    SeedArg --> Seeds
    
    AgentArgs --> SACCons
    MemArgs --> MemCons
```

**Sources:** [main.py:11-141]()

## Common Usage Patterns

The following table shows recommended argument combinations for the three main SAC variants documented in [README.md:31-47]():

| Variant | Arguments | Purpose |
|---------|-----------|---------|
| **Standard SAC** | `--env-name Humanoid-v2 --alpha 0.05` | Gaussian policy with soft updates every step (τ=0.005, interval=1) |
| **SAC with Hard Updates** | `--env-name Humanoid-v2 --alpha 0.05 --tau 1 --target_update_interval 1000` | Gaussian policy with periodic hard target updates |
| **Deterministic SAC** | `--env-name Humanoid-v2 --policy Deterministic --tau 1 --target_update_interval 1000` | Deterministic policy with hard updates (similar to TD3) |

**Sources:** [README.md:31-47]()

## Argument Validation and Dependencies

### Important Notes

1. **Alpha ignored with automatic tuning:** When `--automatic_entropy_tuning` is `True`, the `--alpha` value is only used for initialization and is subsequently learned. From [README.md:29](): "There is no need for setting Temperature(`--alpha`) if `--automatic_entropy_tuning` is True."

2. **Tau and target_update_interval interaction:** These two arguments work together to control target network updates:
   - `τ=0.005, interval=1`: Soft updates every step (default)
   - `τ=1.0, interval=1000`: Hard updates every 1000 steps

3. **Start steps must be less than num_steps:** The random exploration phase (`--start_steps`) should be smaller than the total training duration (`--num_steps`), otherwise the policy will never be used.

4. **Batch size must be less than replay size:** The buffer must be able to hold at least one batch before training begins.

**Sources:** [README.md:29](), [README.md:37-47](), [main.py:79-111]()

## Environment-Specific Recommendations

The following alpha values are recommended for standard SAC (from [README.md:82-89]()):

```mermaid
graph LR
    subgraph "Low Complexity Environments"
        HC["HalfCheetah-v2<br/>alpha=0.2"]
        Hop["Hopper-v2<br/>alpha=0.2"]
        Walk["Walker2d-v2<br/>alpha=0.2"]
        Ant["Ant-v2<br/>alpha=0.2"]
    end
    
    subgraph "High Complexity Environment"
        Human["Humanoid-v2<br/>alpha=0.05"]
    end
    
    Note["Lower alpha (0.05)<br/>for complex<br/>high-dimensional tasks"]
    
    Human -.uses.-> Note
```

**Sources:** [README.md:82-89]()

---

# Page: SAC Variants

# SAC Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [model.py](model.py)

</details>



## Purpose and Scope

This document explains the three SAC algorithm variants supported by this implementation. Each variant differs in its policy type (stochastic vs deterministic) and target network update strategy (soft vs hard), resulting in different exploration-exploitation trade-offs and training stability characteristics.

For information about the command-line arguments that control these variants, see [Command-Line Arguments](#8.1). For details about the automatic entropy tuning mechanism available in stochastic variants, see [Automatic Entropy Tuning](#8.3).

## Overview

The implementation supports three documented SAC variants by combining two key configuration dimensions:

1. **Policy Type**: Gaussian (stochastic) or Deterministic
2. **Target Network Update Strategy**: Soft updates (continuous blending) or Hard updates (periodic copying)

These combinations produce three distinct algorithm variants, each suited to different requirements for exploration, stability, and computational efficiency.

**Variant Architecture Mapping**

```mermaid
graph TD
    Config["Configuration<br/>Arguments"]
    
    PolicyChoice{"--policy<br/>argument"}
    UpdateChoice{"--tau and<br/>--target_update_interval"}
    
    Gaussian["GaussianPolicy<br/>(model.py:64-112)"]
    Deterministic["DeterministicPolicy<br/>(model.py:114-152)"]
    
    SoftUpdate["Soft Updates<br/>tau=0.005<br/>interval=1"]
    HardUpdate["Hard Updates<br/>tau=1.0<br/>interval=1000"]
    
    V1["Variant 1:<br/>Standard SAC"]
    V2["Variant 2:<br/>SAC Hard Update"]
    V3["Variant 3:<br/>Deterministic SAC"]
    
    Config --> PolicyChoice
    Config --> UpdateChoice
    
    PolicyChoice -->|"Gaussian"| Gaussian
    PolicyChoice -->|"Deterministic"| Deterministic
    
    UpdateChoice -->|"tau=0.005<br/>interval=1"| SoftUpdate
    UpdateChoice -->|"tau=1.0<br/>interval=1000"| HardUpdate
    
    Gaussian --> V1
    SoftUpdate --> V1
    
    Gaussian --> V2
    HardUpdate --> V2
    
    Deterministic --> V3
    HardUpdate --> V3
```

**Sources:** [README.md:31-47](), [main.py:14-42](), [model.py:64-152]()

## Variant 1: Standard SAC

Standard SAC is the default configuration implementing the algorithm from "Soft Actor-Critic Algorithms and Applications" (Haarnoja et al., 2019).

### Configuration

```bash
python main.py --env-name Humanoid-v2 --alpha 0.05
```

**Key Parameters:**
- `--policy`: `Gaussian` (default, [main.py:14-15]())
- `--tau`: `0.005` (default, [main.py:20-21]())
- `--target_update_interval`: `1` (default, [main.py:41-42]())
- `--alpha`: Environment-specific (e.g., 0.2 for most, 0.05 for Humanoid)

### Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Policy Network** | `GaussianPolicy` - outputs mean and log_std for action distribution |
| **Action Selection** | Stochastic sampling via reparameterization trick ([model.py:94-106]()) |
| **Exploration** | Entropy-regularized exploration through stochastic policy |
| **Target Updates** | Soft updates every step: θ' ← τθ + (1-τ)θ' |
| **Update Frequency** | Continuous blending with small τ (0.005) |

### Policy Network Behavior

The `GaussianPolicy` provides stochastic action selection:

```mermaid
graph LR
    State["state<br/>(observation)"]
    Forward["GaussianPolicy.forward()<br/>model.py:86-92"]
    Sample["GaussianPolicy.sample()<br/>model.py:94-106"]
    
    Mean["mean"]
    LogStd["log_std<br/>(clamped)"]
    
    Normal["Normal(mean, std)"]
    Rsample["x_t = normal.rsample()<br/>(reparameterization)"]
    Tanh["y_t = tanh(x_t)"]
    Rescale["action = y_t * scale + bias"]
    LogProb["log_prob with<br/>change-of-variables"]
    
    State --> Forward
    Forward --> Mean
    Forward --> LogStd
    
    Mean --> Normal
    LogStd --> Normal
    
    Normal --> Rsample
    Rsample --> Tanh
    Tanh --> Rescale
    Tanh --> LogProb
    
    Sample --> Rescale
    Sample --> LogProb
```

**Sources:** [model.py:64-112](), [README.md:31-35]()

### Use Cases

Standard SAC is appropriate when:
- Maximum exploration is desired through stochastic policies
- Training stability is prioritized (soft updates prevent abrupt changes)
- The environment benefits from entropy regularization
- Computational cost of continuous target updates is acceptable

## Variant 2: SAC with Hard Updates

This variant uses hard target network updates instead of soft updates, reducing computational overhead while maintaining stochastic exploration.

### Configuration

```bash
python main.py --env-name Humanoid-v2 --alpha 0.05 --tau 1 --target_update_interval 1000
```

**Key Parameters:**
- `--policy`: `Gaussian` (default)
- `--tau`: `1.0` (full copy)
- `--target_update_interval`: `1000` (update every 1000 gradient steps)
- `--alpha`: Environment-specific

### Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Policy Network** | `GaussianPolicy` (same as Variant 1) |
| **Action Selection** | Stochastic sampling (same as Variant 1) |
| **Exploration** | Entropy-regularized exploration |
| **Target Updates** | Hard updates every 1000 steps: θ' ← θ |
| **Update Frequency** | Periodic full copy instead of continuous blending |

### Target Update Mechanism

```mermaid
graph TD
    UpdateCall["agent.update_parameters()<br/>sac.py"]
    
    IncrementCounter["updates counter<br/>incremented"]
    
    CheckInterval{"updates %<br/>target_update_interval<br/>== 0?"}
    
    TauCheck{"tau == 1.0?"}
    
    HardUpdate["hard_update()<br/>utils.py<br/>θ' ← θ"]
    
    SoftUpdate["soft_update()<br/>utils.py<br/>θ' ← τθ + (1-τ)θ'"]
    
    UpdateCall --> IncrementCounter
    IncrementCounter --> CheckInterval
    
    CheckInterval -->|"Yes (every 1000)"| TauCheck
    CheckInterval -->|"No"| Skip["Skip update"]
    
    TauCheck -->|"Yes (Hard Update)"| HardUpdate
    TauCheck -->|"No (Soft Update)"| SoftUpdate
```

**Sources:** [README.md:37-41](), [main.py:20-21, 41-42]()

### Differences from Standard SAC

| Feature | Standard SAC | SAC with Hard Updates |
|---------|-------------|---------------------|
| Update Mechanism | Soft (continuous blending) | Hard (periodic copy) |
| Updates per Training Step | Every step | Every 1000 steps |
| Computational Cost | Higher (continuous updates) | Lower (periodic updates) |
| Stability | Smoother target values | Potential for abrupt changes |
| Target-Policy Lag | Minimal (τ=0.005) | Larger (1000 steps) |

### Use Cases

SAC with hard updates is appropriate when:
- Computational efficiency is important (fewer target network updates)
- The environment has stable dynamics
- Slight reduction in stability is acceptable for performance gains
- Memory and time constraints favor periodic updates

## Variant 3: Deterministic SAC

This variant replaces the stochastic Gaussian policy with a deterministic policy, making it similar to TD3/DDPG but retaining SAC's dual Q-network architecture.

### Configuration

```bash
python main.py --env-name Humanoid-v2 --policy Deterministic --tau 1 --target_update_interval 1000
```

**Key Parameters:**
- `--policy`: `Deterministic`
- `--tau`: `1.0` (hard updates)
- `--target_update_interval`: `1000`
- Note: `--alpha` is not used (no entropy term)

### Characteristics

| Aspect | Implementation |
|--------|----------------|
| **Policy Network** | `DeterministicPolicy` - outputs deterministic action with exploration noise |
| **Action Selection** | Deterministic with additive Gaussian noise during training |
| **Exploration** | Noise-based exploration (std=0.1, clamped to ±0.25) |
| **Target Updates** | Hard updates every 1000 steps |
| **Entropy Term** | Not applicable (deterministic policy has no entropy) |

### Policy Network Behavior

The `DeterministicPolicy` provides deterministic action selection with optional noise:

```mermaid
graph LR
    State["state"]
    
    Forward["DeterministicPolicy.forward()<br/>model.py:135-139"]
    
    Linear1["linear1 + ReLU"]
    Linear2["linear2 + ReLU"]
    MeanLayer["mean layer"]
    Tanh["tanh activation"]
    Rescale["* action_scale<br/>+ action_bias"]
    
    Sample["DeterministicPolicy.sample()<br/>model.py:141-146"]
    Noise["noise ~ N(0, 0.1)<br/>clamped to [-0.25, 0.25]"]
    Add["action = mean + noise"]
    
    State --> Forward
    Forward --> Linear1
    Linear1 --> Linear2
    Linear2 --> MeanLayer
    MeanLayer --> Tanh
    Tanh --> Rescale
    
    State --> Sample
    Sample --> Noise
    Rescale --> Add
    Noise --> Add
```

**Sources:** [model.py:114-152](), [README.md:43-47]()

### Relationship to TD3/DDPG

Deterministic SAC shares characteristics with TD3 and DDPG:

| Feature | TD3/DDPG | Deterministic SAC |
|---------|----------|-------------------|
| Policy Type | Deterministic | Deterministic |
| Q-Networks | Dual Q-networks (TD3) / Single (DDPG) | Dual Q-networks |
| Exploration | Action noise | Action noise |
| Target Updates | Hard or soft | Hard (in this variant) |
| Entropy Regularization | No | No |

The key difference is that Deterministic SAC retains SAC's dual Q-network architecture and training procedure, while using a deterministic policy.

### Use Cases

Deterministic SAC is appropriate when:
- Deterministic policies are preferred for deployment
- The environment has continuous action spaces with smooth dynamics
- Entropy regularization is not needed or desired
- Compatibility with TD3/DDPG-style algorithms is beneficial

## Variant Comparison

### Summary Table

| Feature | Standard SAC | SAC Hard Update | Deterministic SAC |
|---------|-------------|-----------------|-------------------|
| **Policy Type** | `GaussianPolicy` | `GaussianPolicy` | `DeterministicPolicy` |
| **Exploration** | Stochastic sampling + entropy | Stochastic sampling + entropy | Gaussian noise |
| **Target Update τ** | 0.005 | 1.0 | 1.0 |
| **Update Interval** | 1 (every step) | 1000 | 1000 |
| **Update Type** | Soft | Hard | Hard |
| **Entropy Term** | Yes (α-weighted) | Yes (α-weighted) | No |
| **Computational Cost** | Highest | Medium | Medium |
| **Training Stability** | Highest | Medium | Medium |
| **Exploration Strategy** | Entropy-regularized | Entropy-regularized | Noise-based |

**Sources:** [README.md:31-47](), [main.py:14-42]()

### Command-Line Configuration Matrix

```mermaid
graph TD
    Args["Command-line Arguments"]
    
    subgraph "Variant 1: Standard SAC"
        V1Args["--policy Gaussian (default)<br/>--tau 0.005 (default)<br/>--target_update_interval 1 (default)<br/>--alpha 0.2 or 0.05"]
    end
    
    subgraph "Variant 2: SAC Hard Update"
        V2Args["--policy Gaussian (default)<br/>--tau 1<br/>--target_update_interval 1000<br/>--alpha 0.2 or 0.05"]
    end
    
    subgraph "Variant 3: Deterministic SAC"
        V3Args["--policy Deterministic<br/>--tau 1<br/>--target_update_interval 1000<br/>(--alpha not used)"]
    end
    
    Args --> V1Args
    Args --> V2Args
    Args --> V3Args
    
    V1Args --> V1Impl["Uses:<br/>- GaussianPolicy.sample()<br/>- soft_update() every step<br/>- entropy regularization"]
    V2Args --> V2Impl["Uses:<br/>- GaussianPolicy.sample()<br/>- hard_update() every 1000 steps<br/>- entropy regularization"]
    V3Args --> V3Impl["Uses:<br/>- DeterministicPolicy.sample()<br/>- hard_update() every 1000 steps<br/>- no entropy term"]
```

**Sources:** [README.md:16-80](), [main.py:11-47]()

## Decision Guide

### Choosing a Variant

Use this decision tree to select the appropriate variant:

```mermaid
graph TD
    Start["Choose SAC Variant"]
    
    Q1{"Need deterministic<br/>policy for deployment?"}
    Q2{"Computational resources<br/>constrained?"}
    Q3{"Environment benefits from<br/>maximum exploration?"}
    
    Start --> Q1
    
    Q1 -->|"Yes"| V3["Variant 3:<br/>Deterministic SAC"]
    Q1 -->|"No"| Q2
    
    Q2 -->|"Yes"| V2["Variant 2:<br/>SAC Hard Update"]
    Q2 -->|"No"| Q3
    
    Q3 -->|"Yes"| V1A["Variant 1:<br/>Standard SAC"]
    Q3 -->|"No"| V2A["Variant 2:<br/>SAC Hard Update"]
    
    V1A --> V1Use["Use when:<br/>- Max exploration needed<br/>- Stability is critical<br/>- Soft updates preferred"]
    V2A --> V2Use["Use when:<br/>- Balance efficiency/exploration<br/>- Periodic updates acceptable<br/>- Stable environment"]
    V2 --> V2Use2["Use when:<br/>- Need faster training<br/>- Hard updates acceptable<br/>- Still want stochastic policy"]
    V3 --> V3Use["Use when:<br/>- Deterministic deployment<br/>- Similar to TD3/DDPG<br/>- No entropy needed"]
```

**Sources:** [README.md:31-89]()

### Parameter Recommendations

For each variant, recommended α (temperature) values by environment:

| Environment | Standard SAC α | SAC Hard Update α | Deterministic SAC α |
|-------------|----------------|-------------------|---------------------|
| HalfCheetah-v2 | 0.2 | 0.2 | N/A (no entropy) |
| Hopper-v2 | 0.2 | 0.2 | N/A |
| Walker2d-v2 | 0.2 | 0.2 | N/A |
| Ant-v2 | 0.2 | 0.2 | N/A |
| Humanoid-v2 | 0.05 | 0.05 | N/A |

**Note:** The `--automatic_entropy_tuning` flag can be used with Gaussian policies (Variants 1 and 2) to automatically adjust α during training. See [Automatic Entropy Tuning](#8.3) for details.

**Sources:** [README.md:82-89]()

## Implementation Details

### How Variants are Instantiated

The SAC agent creation in [main.py:59]() uses the `args` object to determine which variant to instantiate:

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant SAC as "SAC.__init__()<br/>(sac.py)"
    participant Model as "model.py"
    
    Main->>SAC: "SAC(obs_dim, action_space, args)"
    
    Note over SAC: Check args.policy
    
    alt args.policy == "Gaussian"
        SAC->>Model: "GaussianPolicy(...)"
        Model-->>SAC: policy instance
    else args.policy == "Deterministic"
        SAC->>Model: "DeterministicPolicy(...)"
        Model-->>SAC: policy instance
    end
    
    Note over SAC: Store args.tau<br/>Store args.target_update_interval
    
    SAC-->>Main: agent instance
    
    Note over Main: During training loop:<br/>agent.update_parameters()
    
    Main->>SAC: "update_parameters(memory, batch_size, updates)"
    
    Note over SAC: Check if updates % target_update_interval == 0
    
    alt tau == 1.0 and interval reached
        SAC->>SAC: "hard_update(critic_target, critic)"
    else tau < 1.0 and interval reached
        SAC->>SAC: "soft_update(critic_target, critic, tau)"
    end
```

**Sources:** [main.py:59](), [sac.py (referenced but not provided)]()

### Variant-Specific Code Paths

Each variant exercises different code paths:

| Code Path | Variant 1 | Variant 2 | Variant 3 |
|-----------|-----------|-----------|-----------|
| `GaussianPolicy.sample()` | ✓ | ✓ | ✗ |
| `DeterministicPolicy.sample()` | ✗ | ✗ | ✓ |
| `soft_update()` called every step | ✓ | ✗ | ✗ |
| `hard_update()` called periodically | ✗ | ✓ | ✓ |
| Entropy loss computation | ✓ | ✓ | ✗ |
| α (temperature) learning | ✓ (if enabled) | ✓ (if enabled) | ✗ |

**Sources:** [model.py:94-152](), [utils.py (referenced)]()

---

# Page: Automatic Entropy Tuning

# Automatic Entropy Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [sac.py](sac.py)

</details>



## Purpose and Scope

This document explains the automatic entropy tuning mechanism in the SAC agent implementation. Automatic entropy tuning dynamically adjusts the temperature parameter α during training to maintain a target level of policy entropy, rather than using a fixed α value. This page covers the mathematical formulation, implementation details, configuration options, and guidance on when to use automatic tuning versus manual tuning.

For information about the SAC agent architecture and its components, see [SAC Agent](#4). For details on the policy networks that produce entropy values, see [Policy Networks](#5.2). For general configuration options, see [Command-Line Arguments](#8.1).

---

## Overview

The temperature parameter α in SAC controls the tradeoff between entropy maximization and reward maximization. Higher α values encourage exploration by favoring high-entropy policies, while lower α values prioritize reward exploitation. Automatic entropy tuning treats α as a learnable parameter that is adjusted during training to maintain a target entropy level.

### Fixed vs Automatic Entropy Tuning

| Approach | Configuration | Behavior | When to Use |
|----------|--------------|----------|-------------|
| **Fixed α** | `--automatic_entropy_tuning False`<br/>`--alpha <value>` | α remains constant throughout training | When you know the appropriate α value for your environment |
| **Automatic α** | `--automatic_entropy_tuning True` | α is learned to maintain target entropy | Default for most applications; robust across environments |

**Sources:** [README.md:29](), [README.md:64-68](), [main.py:27-28]()

---

## Mathematical Formulation

### Target Entropy

When automatic entropy tuning is enabled, the algorithm learns α to maintain a target entropy. The target entropy is set to the negative of the action space dimensionality:

```
H_target = -dim(A)
```

For example, in HalfCheetah-v2 with 6-dimensional actions, the target entropy is -6.

### Entropy Loss Function

The temperature parameter α is optimized using the following loss function:

```
J(α) = E[−α · (log π(a|s) + H_target)]
```

Where:
- `log π(a|s)` is the log probability of the sampled action
- `H_target` is the target entropy
- The expectation is over states from the replay buffer

The algorithm learns `log(α)` rather than α directly to ensure α remains positive.

**Sources:** [sac.py:29-33](), [sac.py:87-94]()

---

## Implementation Architecture

### Initialization Phase

```mermaid
flowchart TD
    Init["SAC.__init__()"] --> CheckPolicy{"policy_type == 'Gaussian'?"}
    CheckPolicy -->|Yes| CheckAuto{"automatic_entropy_tuning == True?"}
    CheckPolicy -->|No| SetZero["Set alpha = 0<br/>automatic_entropy_tuning = False"]
    
    CheckAuto -->|Yes| CalcTarget["target_entropy = -dim(action_space)<br/>sac.py:31"]
    CheckAuto -->|No| UseFixed["Use fixed alpha from args<br/>sac.py:14"]
    
    CalcTarget --> InitParam["log_alpha = torch.zeros(1, requires_grad=True)<br/>sac.py:32"]
    InitParam --> CreateOpt["alpha_optim = Adam([log_alpha], lr)<br/>sac.py:33"]
    
    UseFixed --> Done["Initialization Complete"]
    SetZero --> Done
    CreateOpt --> Done
```

**Diagram: Automatic Entropy Tuning Initialization Flow**

The automatic entropy tuning mechanism is only available when using the Gaussian policy. For deterministic policies, α is set to 0 and automatic tuning is disabled.

**Sources:** [sac.py:10-42]()

---

## Update Mechanism

### Training Loop Integration

```mermaid
sequenceDiagram
    participant M as main.py
    participant S as SAC.update_parameters()
    participant P as policy
    participant AO as alpha_optim
    
    M->>S: update_parameters(memory, batch_size, updates)
    
    Note over S: Update Critics (lines 62-74)
    
    S->>P: sample(state_batch)
    P->>S: pi, log_pi, _
    
    Note over S: Update Policy (lines 76-85)
    
    alt automatic_entropy_tuning == True
        S->>S: alpha_loss = -(log_alpha * (log_pi + target_entropy).detach()).mean()
        Note over S: sac.py:88
        S->>AO: zero_grad()
        S->>AO: backward() & step()
        S->>S: alpha = log_alpha.exp()
        Note over S: sac.py:94
    else automatic_entropy_tuning == False
        S->>S: alpha_loss = 0.0
        Note over S: sac.py:97
        S->>S: alpha remains fixed
    end
    
    S->>M: return losses including alpha_loss, alpha
```

**Diagram: Entropy Tuning Update Flow**

**Sources:** [sac.py:52-104](), [main.py:84-95]()

---

## Code Entity Mapping

### Key Classes and Variables

| Code Entity | Location | Purpose |
|-------------|----------|---------|
| `automatic_entropy_tuning` | [sac.py:18]() | Boolean flag controlling whether α is learned |
| `target_entropy` | [sac.py:31]() | Target entropy value: `-dim(A)` |
| `log_alpha` | [sac.py:32]() | Learnable parameter representing log(α) |
| `alpha_optim` | [sac.py:33]() | Adam optimizer for `log_alpha` |
| `alpha` | [sac.py:14](), [sac.py:94]() | Temperature parameter (learned or fixed) |
| `alpha_loss` | [sac.py:88]() | Loss for updating `log_alpha` |

**Sources:** [sac.py:10-42](), [sac.py:87-98]()

---

## Configuration

### Command-Line Arguments

The automatic entropy tuning feature is controlled by the following command-line arguments:

```bash
# Enable automatic entropy tuning (α will be learned)
python main.py --env-name Humanoid-v2 --automatic_entropy_tuning True

# Disable automatic tuning and use fixed α
python main.py --env-name Humanoid-v2 --alpha 0.05 --automatic_entropy_tuning False
```

**Important:** When `--automatic_entropy_tuning True` is set, the `--alpha` argument is ignored. The initial α value is set to the value from `--alpha` (default 0.2), but it will be adjusted during training.

### Default Values

| Parameter | Default Value | Description |
|-----------|--------------|-------------|
| `--automatic_entropy_tuning` | `False` | Whether to enable automatic tuning |
| `--alpha` | `0.2` | Initial/fixed temperature parameter |
| `--lr` | `0.0003` | Learning rate (used for α optimizer) |

**Sources:** [main.py:24-28](), [README.md:64-68]()

---

## Usage Examples

### Example 1: Standard SAC with Automatic Tuning

```bash
python main.py --env-name HalfCheetah-v2 --automatic_entropy_tuning True
```

This configuration:
- Uses Gaussian policy (default)
- Sets target entropy to -6 (negative of action dimension for HalfCheetah-v2)
- Learns α starting from initial value 0.2
- Updates α every training step

### Example 2: Standard SAC with Fixed α

```bash
python main.py --env-name Humanoid-v2 --alpha 0.05
```

This configuration:
- Uses Gaussian policy (default)
- Keeps α fixed at 0.05 throughout training
- Does not compute α loss or update α

### Example 3: Deterministic SAC (No Entropy)

```bash
python main.py --env-name Humanoid-v2 --policy Deterministic
```

This configuration:
- Uses deterministic policy
- Automatically sets α = 0
- Disables automatic entropy tuning regardless of argument
- Behaves like TD3/DDPG

**Sources:** [README.md:31-47]()

---

## Implementation Details

### Logarithmic Parameterization

The implementation learns `log(α)` rather than α directly:

```python
# From sac.py:32
self.log_alpha = torch.zeros(1, requires_grad=True, device=self.device)

# From sac.py:94
self.alpha = self.log_alpha.exp()
```

This ensures that α remains positive throughout training, as `exp(x) > 0` for all real x.

### Gradient Detachment

The entropy loss computation uses `.detach()` on the entropy term:

```python
# From sac.py:88
alpha_loss = -(self.log_alpha * (log_pi + self.target_entropy).detach()).mean()
```

This prevents gradients from flowing back through the policy when updating α. The α parameter is updated to match the policy's current entropy level, not to change the policy itself.

### Loss Return Values

The `update_parameters` method returns the α loss and current α value for logging:

```python
# From sac.py:104
return qf1_loss.item(), qf2_loss.item(), policy_loss.item(), alpha_loss.item(), alpha_tlogs.item()
```

These values are logged to TensorBoard to monitor the entropy tuning process:

```python
# From main.py:93-94
writer.add_scalar('loss/entropy_loss', ent_loss, updates)
writer.add_scalar('entropy_temprature/alpha', alpha, updates)
```

**Sources:** [sac.py:32](), [sac.py:88](), [sac.py:94](), [sac.py:104](), [main.py:93-94]()

---

## Policy Type Constraints

### Gaussian Policy Only

Automatic entropy tuning is only supported with Gaussian policies. The implementation enforces this constraint:

```python
# From sac.py:28-42
if self.policy_type == "Gaussian":
    if self.automatic_entropy_tuning is True:
        self.target_entropy = -torch.prod(torch.Tensor(action_space.shape).to(self.device)).item()
        self.log_alpha = torch.zeros(1, requires_grad=True, device=self.device)
        self.alpha_optim = Adam([self.log_alpha], lr=args.lr)
    # ...
else:
    self.alpha = 0
    self.automatic_entropy_tuning = False
```

### Constraint Diagram

```mermaid
flowchart LR
    Policy{"Policy Type"}
    Policy -->|"Gaussian"| EntOpt["Entropy tuning available<br/>--automatic_entropy_tuning flag respected"]
    Policy -->|"Deterministic"| NoEnt["No entropy regularization<br/>alpha = 0 (forced)<br/>automatic_entropy_tuning = False (forced)"]
    
    EntOpt -->|"auto=True"| Learn["α learned during training"]
    EntOpt -->|"auto=False"| Fixed["α fixed from --alpha arg"]
```

**Diagram: Policy Type and Entropy Tuning Constraints**

**Sources:** [sac.py:28-42]()

---

## Practical Considerations

### When to Use Automatic Tuning

**Advantages:**
- **Robustness:** Automatically adapts to different environments without manual tuning
- **Simplicity:** One less hyperparameter to tune manually
- **Theoretically grounded:** Based on maximum entropy RL principles
- **Dynamic adaptation:** α adjusts as the policy improves

**Recommended for:**
- First experiments with a new environment
- When environment-specific α values are unknown
- Production systems requiring robustness

### When to Use Fixed α

**Advantages:**
- **Reproducibility:** Easier to reproduce exact results
- **Simplicity:** One fewer learnable parameter
- **Known optima:** When optimal α is known from prior work

**Recommended for:**
- Replicating published results with specific α values
- Environments with well-established α values (see table below)
- When automatic tuning shows instability

### Environment-Specific α Values

From the original SAC paper and this implementation's README:

| Environment | Recommended α | Action Dimension | Target Entropy (if auto) |
|-------------|--------------|------------------|-------------------------|
| HalfCheetah-v2 | 0.2 | 6 | -6 |
| Hopper-v2 | 0.2 | 3 | -3 |
| Walker2d-v2 | 0.2 | 6 | -6 |
| Ant-v2 | 0.2 | 8 | -8 |
| Humanoid-v2 | 0.05 | 17 | -17 |

**Sources:** [README.md:82-88]()

---

## Monitoring and Debugging

### TensorBoard Logging

The main training loop logs both the entropy loss and current α value:

```python
# From main.py:93-94
writer.add_scalar('loss/entropy_loss', ent_loss, updates)
writer.add_scalar('entropy_temprature/alpha', alpha, updates)
```

**Key metrics to monitor:**
1. **`entropy_temprature/alpha`:** Should stabilize after initial training phase
2. **`loss/entropy_loss`:** Should converge to small magnitude
3. **Policy entropy (implicit):** Reflected in `log_pi` during training

### Expected Behavior

```mermaid
graph LR
    subgraph "Training Progress"
        T0["Early Training<br/>α explores widely"] --> T1["Mid Training<br/>α adjusts to policy"]
        T1 --> T2["Late Training<br/>α stabilizes"]
    end
    
    subgraph "Alpha Evolution"
        A0["α ≈ initial value<br/>(e.g., 0.2)"] --> A1["α increases if<br/>H > H_target"]
        A1 --> A2["α decreases if<br/>H < H_target"]
        A2 --> A3["α converges near<br/>optimal value"]
    end
    
    T0 -.corresponds to.-> A0
    T1 -.corresponds to.-> A1
    T1 -.corresponds to.-> A2
    T2 -.corresponds to.-> A3
```

**Diagram: Expected α Trajectory During Training**

**Sources:** [main.py:88-95]()

---

## Related Components

The automatic entropy tuning mechanism interacts with several other components:

- **GaussianPolicy** ([model.py]()): Produces the `log_pi` values used in entropy loss computation. See [Policy Networks](#5.2) for details.
- **SAC.update_parameters** ([sac.py:52-104]()): Integrates α updates into the main training loop. See [Parameter Updates](#4.3) for the full update procedure.
- **Command-line arguments** ([main.py:11-47]()): Configure automatic tuning behavior. See [Command-Line Arguments](#8.1) for all options.

**Sources:** [sac.py:52-104](), [model.py](), [main.py:11-47]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_infrastructure.py](tests/test_infrastructure.py)

</details>



## Purpose and Scope

This page provides an overview of the development and testing infrastructure for the PyTorch Soft Actor-Critic implementation. It covers the testing framework setup, available fixtures, development toolchain, and workflows for developers contributing to the codebase.

For detailed information about the test infrastructure components (pytest configuration, fixtures, test discovery), see [Test Infrastructure](#9.1). For information about the development environment setup (Poetry, virtual environments, IDE configuration), see [Development Environment](#9.2).

## Testing Approach

The codebase uses `pytest` as its testing framework, with `pytest-cov` for coverage reporting and `pytest-mock` for mocking capabilities. Tests are organized into three categories using markers:

| Marker | Purpose | Usage |
|--------|---------|-------|
| `@pytest.mark.unit` | Unit tests for individual components | Fast, isolated tests |
| `@pytest.mark.integration` | Integration tests across modules | Tests component interactions |
| `@pytest.mark.slow` | Long-running tests | Expensive computations or training |

**Sources:** [pyproject.toml:44-48]()

## Quick Start for Developers

### Running Tests

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov

# Run specific test markers
poetry run pytest -m unit
poetry run pytest -m "not slow"

# Run specific test file
poetry run pytest tests/test_infrastructure.py
```

### Development Setup

```bash
# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Run tests with verbose output
pytest -vv
```

**Sources:** [pyproject.toml:22-24](), [pyproject.toml:28-39]()

## Testing Infrastructure Overview

### Test Organization

```mermaid
graph TB
    subgraph "Test Directory Structure"
        TestsDir["tests/"]
        Conftest["conftest.py<br/>Shared fixtures"]
        TestInfra["test_infrastructure.py<br/>Infrastructure validation"]
    end
    
    subgraph "Source Files"
        Main["main.py"]
        SAC["sac.py"]
        Model["model.py"]
        Memory["replay_memory.py"]
        Utils["utils.py"]
    end
    
    subgraph "Configuration"
        PyProject["pyproject.toml<br/>[tool.pytest.ini_options]<br/>[tool.coverage.run]<br/>[tool.coverage.report]"]
    end
    
    TestsDir --> Conftest
    TestsDir --> TestInfra
    
    Conftest -.provides fixtures.-> TestInfra
    
    TestInfra -.validates.-> Main
    TestInfra -.validates.-> SAC
    TestInfra -.validates.-> Model
    TestInfra -.validates.-> Memory
    TestInfra -.validates.-> Utils
    
    PyProject -.configures.-> TestsDir
    PyProject -.configures coverage for.-> Main
    PyProject -.configures coverage for.-> SAC
    PyProject -.configures coverage for.-> Model
    PyProject -.configures coverage for.-> Memory
    PyProject -.configures coverage for.-> Utils
```

**Sources:** [pyproject.toml:26-53](), [tests/conftest.py:1-125](), [tests/test_infrastructure.py:1-130]()

### Pytest Configuration

The `pyproject.toml` file contains comprehensive pytest configuration in the `[tool.pytest.ini_options]` section:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `minversion` | `"8.0"` | Minimum pytest version required |
| `testpaths` | `["tests"]` | Directory containing tests |
| `python_files` | `["test_*.py", "*_test.py"]` | Test file naming patterns |
| `python_classes` | `["Test*"]` | Test class naming pattern |
| `python_functions` | `["test_*"]` | Test function naming pattern |

The configuration includes comprehensive coverage settings with automatic report generation in multiple formats (terminal, HTML, XML).

**Sources:** [pyproject.toml:26-53]()

### Available Fixtures

The `conftest.py` module provides reusable fixtures for all tests:

```mermaid
graph LR
    subgraph "Fixture Categories"
        FileSystem["File System<br/>temp_dir"]
        Environment["Environment<br/>mock_env"]
        Hardware["Hardware<br/>device"]
        Random["Random State<br/>random_seed"]
        Data["Sample Data<br/>sample_state<br/>sample_action<br/>sample_batch"]
        Config["Configuration<br/>mock_config"]
        Logging["Logging<br/>mock_tensorboard_writer"]
        Cleanup["Cleanup<br/>cleanup_torch<br/>capture_stdout"]
    end
    
    FileSystem -.creates temporary directory.-> Tests["Test Functions"]
    Environment -.provides mock Gym env.-> Tests
    Hardware -.provides CPU/GPU device.-> Tests
    Random -.sets numpy/torch seeds.-> Tests
    Data -.generates test tensors.-> Tests
    Config -.provides mock args.-> Tests
    Logging -.mocks TensorBoard.-> Tests
    Cleanup -.cleans up after tests.-> Tests
```

**Key Fixtures:**

| Fixture | Return Type | Purpose |
|---------|------------|---------|
| `temp_dir` | `Path` | Temporary directory, auto-cleaned |
| `mock_env` | `MagicMock` | Gym environment with shape (4,) observation, (2,) action |
| `device` | `torch.device` | CPU device for testing |
| `random_seed` | `int` | Sets seeds to 42 for reproducibility |
| `sample_state` | `torch.Tensor` | Shape (1, 4) state tensor |
| `sample_action` | `torch.Tensor` | Shape (1, 2) action tensor |
| `sample_batch` | `dict` | Batch of 32 experiences with state, action, reward, etc. |
| `mock_config` | `dict` | Configuration dictionary with training parameters |
| `mock_tensorboard_writer` | `MagicMock` | Mocked `SummaryWriter` for TensorBoard |

**Sources:** [tests/conftest.py:16-125]()

## Development Environment Overview

### Dependency Management Architecture

```mermaid
graph TB
    subgraph "Poetry Configuration"
        PyProject["pyproject.toml<br/>[tool.poetry]<br/>[tool.poetry.dependencies]<br/>[tool.poetry.group.dev.dependencies]"]
    end
    
    subgraph "Production Dependencies"
        Python["python ^3.8"]
        Gym["gym ^0.26.2"]
        NumPy["numpy ^1.24.0"]
        Torch["torch ^2.0.0"]
        TB["tensorboard ^2.13.0"]
    end
    
    subgraph "Development Dependencies"
        Pytest["pytest ^8.0.0"]
        PytestCov["pytest-cov ^5.0.0"]
        PytestMock["pytest-mock ^3.14.0"]
    end
    
    subgraph "Virtual Environment"
        VEnv["venv/ or .venv/<br/>Isolated Python environment"]
    end
    
    PyProject -->|specifies| Python
    PyProject -->|specifies| Gym
    PyProject -->|specifies| NumPy
    PyProject -->|specifies| Torch
    PyProject -->|specifies| TB
    PyProject -->|specifies dev| Pytest
    PyProject -->|specifies dev| PytestCov
    PyProject -->|specifies dev| PytestMock
    
    Python -.installed in.-> VEnv
    Gym -.installed in.-> VEnv
    NumPy -.installed in.-> VEnv
    Torch -.installed in.-> VEnv
    TB -.installed in.-> VEnv
    Pytest -.installed in.-> VEnv
    PytestCov -.installed in.-> VEnv
    PytestMock -.installed in.-> VEnv
```

**Sources:** [pyproject.toml:1-21]()

### Git Ignore Patterns

The `.gitignore` file excludes development artifacts from version control:

| Category | Patterns | Purpose |
|----------|----------|---------|
| **Compiled Python** | `__pycache__/`, `*.py[cod]`, `*$py.class` | Bytecode files |
| **Testing** | `.pytest_cache/`, `.coverage`, `htmlcov/`, `coverage.xml` | Test artifacts |
| **Virtual Environments** | `venv/`, `env/`, `.venv/`, `virtualenv/` | Python environments |
| **Distribution** | `build/`, `dist/`, `*.egg-info/`, `wheels/` | Build artifacts |
| **IDE** | `.vscode/`, `.idea`, `*.swp`, `.DS_Store` | Editor files |
| **Training** | `runs/` | TensorBoard logs |
| **Poetry** | `poetry.toml` | Local Poetry config |

**Sources:** [.gitignore:1-65]()

## Coverage Configuration

### Coverage Scope

The `[tool.coverage.run]` section in `pyproject.toml` defines what code is measured:

```mermaid
graph TB
    subgraph "Coverage Source"
        Root["source = ['.']<br/>Measure all Python files in root"]
    end
    
    subgraph "Excluded from Coverage"
        Tests["*/tests/*"]
        TestFiles["*/test_*"]
        Cache["*/__pycache__/*"]
        VEnv["*/venv/*<br/>*/virtualenv/*<br/>*/.venv/*"]
        Build["*/dist/*<br/>*/build/*<br/>*.egg-info/*"]
        Setup["setup.py<br/>conftest.py"]
    end
    
    Root -.excludes.-> Tests
    Root -.excludes.-> TestFiles
    Root -.excludes.-> Cache
    Root -.excludes.-> VEnv
    Root -.excludes.-> Build
    Root -.excludes.-> Setup
```

**Sources:** [pyproject.toml:55-69]()

### Coverage Reports

Coverage reports are generated in multiple formats:

| Format | Output Location | Purpose |
|--------|-----------------|---------|
| Terminal | `stdout` | Immediate feedback with missing lines |
| HTML | `htmlcov/` directory | Interactive browsing of coverage |
| XML | `coverage.xml` | CI/CD integration |

The configuration uses `--cov-fail-under=0`, meaning tests won't fail due to low coverage (permissive for development).

**Sources:** [pyproject.toml:28-39](), [pyproject.toml:90-94]()

## Test Validation Suite

### Infrastructure Validation Tests

The `test_infrastructure.py` file contains tests that validate the testing infrastructure itself:

```mermaid
graph TB
    subgraph "TestInfrastructureSetup"
        PythonPath["test_python_path_configured<br/>Validates sys.path includes root"]
        Imports["test_project_imports_work<br/>Validates all modules importable"]
        Fixtures["test_fixtures_available<br/>Validates conftest fixtures"]
        TempDir["test_temp_dir_cleanup<br/>Validates temp_dir fixture"]
        MockEnv["test_mock_env_fixture<br/>Validates mock_env fixture"]
        Tensors["test_sample_tensors<br/>Validates sample_state/action/batch"]
        Config["test_mock_config<br/>Validates mock_config fixture"]
        Markers["test_unit_marker<br/>test_integration_marker<br/>test_slow_marker"]
        Coverage["test_coverage_source_files_exist<br/>Validates source files exist"]
    end
    
    subgraph "TestPytestConfiguration"
        ConfigExists["test_pytest_config_exists<br/>Validates pyproject.toml sections"]
        Discovery["test_test_discovery_patterns<br/>Validates test patterns"]
    end
    
    PythonPath -.validates.-> SysPath["sys.path configuration"]
    Imports -.validates.-> Modules["model, sac, replay_memory, utils"]
    Fixtures -.validates.-> FixtureSystem["conftest.py fixtures"]
    TempDir -.validates.-> TempDirFixture["temp_dir fixture"]
    MockEnv -.validates.-> MockEnvFixture["mock_env fixture"]
    Tensors -.validates.-> SampleFixtures["sample_* fixtures"]
    Config -.validates.-> MockConfigFixture["mock_config fixture"]
    Markers -.validates.-> PytestMarkers["unit/integration/slow markers"]
    Coverage -.validates.-> SourceFiles["Source .py files"]
    ConfigExists -.validates.-> PyprojectToml["pyproject.toml"]
    Discovery -.validates.-> DiscoveryPatterns["python_files/classes/functions"]
```

**Key Test Classes:**

- `TestInfrastructureSetup`: Validates fixtures, imports, and test environment setup [tests/test_infrastructure.py:13-104]()
- `TestPytestConfiguration`: Validates pytest and coverage configuration [tests/test_infrastructure.py:106-127]()

**Sources:** [tests/test_infrastructure.py:1-130]()

## Development Workflow

### Typical Development Cycle

```mermaid
graph TD
    Start["Start Development"] --> Clone["Clone Repository"]
    Clone --> InstallPoetry["poetry install<br/>Install dependencies"]
    InstallPoetry --> ActivateEnv["poetry shell<br/>Activate virtual environment"]
    
    ActivateEnv --> Develop["Modify source files"]
    Develop --> WriteTests["Write/update tests"]
    WriteTests --> RunTests["pytest -vv<br/>Run tests"]
    
    RunTests --> TestsPass{Tests Pass?}
    TestsPass -->|No| Debug["Debug failures"]
    Debug --> Develop
    
    TestsPass -->|Yes| CheckCoverage["pytest --cov<br/>Check coverage"]
    CheckCoverage --> ReviewCoverage["Review htmlcov/index.html"]
    ReviewCoverage --> CoverageOK{Coverage OK?}
    
    CoverageOK -->|No| AddTests["Add more tests"]
    AddTests --> RunTests
    
    CoverageOK -->|Yes| Commit["git commit"]
    Commit --> Push["git push"]
    
    Push --> Done["Done"]
```

**Sources:** [pyproject.toml:10-20](), [pyproject.toml:26-53]()

## Key Testing Patterns

### Fixture Usage Pattern

Tests use fixtures by declaring them as function parameters:

```python
def test_example(temp_dir, mock_env, device, random_seed):
    # temp_dir is a Path to temporary directory
    # mock_env is a MagicMock Gym environment
    # device is torch.device("cpu")
    # random_seed is 42 (already set)
    pass
```

**Sources:** [tests/conftest.py:16-125](), [tests/test_infrastructure.py:32-39]()

### Test Organization Pattern

Tests are organized by class with descriptive names:

```python
class TestComponentName:
    """Test suite for ComponentName."""
    
    def test_specific_behavior(self):
        """Test that specific behavior works."""
        # Test implementation
        pass
```

**Sources:** [tests/test_infrastructure.py:13-14](), [tests/test_infrastructure.py:106-107]()

### Mock Environment Pattern

The `mock_env` fixture provides a standardized mock for Gym environments:

- `observation_space.shape = (4,)` - State dimension
- `action_space.shape = (2,)` - Action dimension  
- `reset()` returns `np.zeros(4)` - Initial state
- `step(action)` returns `(np.zeros(4), 0.0, False, {})` - Transition

**Sources:** [tests/conftest.py:24-34](), [tests/test_infrastructure.py:47-57]()

## Summary

The development and testing infrastructure provides:

1. **Automated Testing**: pytest with comprehensive configuration in `pyproject.toml`
2. **Reusable Fixtures**: Shared test utilities in `conftest.py` for environment, data, and configuration mocks
3. **Coverage Reporting**: Multi-format coverage reports (terminal, HTML, XML) with configurable exclusions
4. **Test Markers**: Organization by unit/integration/slow markers for selective test execution
5. **Dependency Management**: Poetry-based dependency management with separate dev dependencies
6. **Clean Development Environment**: Comprehensive `.gitignore` to exclude artifacts and IDE files

For detailed information about test infrastructure components, see [Test Infrastructure](#9.1). For development environment setup details, see [Development Environment](#9.2).

---

# Page: Test Infrastructure

# Test Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_infrastructure.py](tests/test_infrastructure.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure for the PyTorch Soft Actor-Critic implementation, including pytest configuration, shared fixtures, test discovery patterns, and coverage reporting. For information about the development environment and toolchain, see [Development Environment](#9.2).

The test infrastructure is configured through [pyproject.toml:26-94]() and provides reusable fixtures in [tests/conftest.py:1-125](). A validation test suite in [tests/test_infrastructure.py:1-130]() verifies that the infrastructure is correctly configured.

## Pytest Configuration Overview

The testing infrastructure uses pytest as the test runner with extensive configuration for coverage reporting, test discovery, and custom markers. All pytest configuration is centralized in `pyproject.toml` under the `[tool.pytest.ini_options]` section.

**Pytest Configuration Structure**

```mermaid
graph TB
    subgraph "pyproject.toml"
        PytestConfig["[tool.pytest.ini_options]"]
        CoverageRun["[tool.coverage.run]"]
        CoverageReport["[tool.coverage.report]"]
        CoverageHTML["[tool.coverage.html]"]
        CoverageXML["[tool.coverage.xml]"]
    end
    
    subgraph "Test Execution"
        TestPaths["testpaths = ['tests']"]
        PythonFiles["python_files pattern"]
        PythonClasses["python_classes pattern"]
        PythonFunctions["python_functions pattern"]
    end
    
    subgraph "Output Configuration"
        Verbosity["addopts: -vv, -ra"]
        CovTerm["--cov-report=term-missing"]
        CovHTML["--cov-report=html"]
        CovXML["--cov-report=xml"]
    end
    
    subgraph "Test Markers"
        UnitMarker["unit: Unit tests"]
        IntegrationMarker["integration: Integration tests"]
        SlowMarker["slow: Slow running tests"]
    end
    
    PytestConfig --> TestPaths
    PytestConfig --> PythonFiles
    PytestConfig --> PythonClasses
    PytestConfig --> PythonFunctions
    PytestConfig --> Verbosity
    PytestConfig --> UnitMarker
    PytestConfig --> IntegrationMarker
    PytestConfig --> SlowMarker
    
    Verbosity --> CovTerm
    Verbosity --> CovHTML
    Verbosity --> CovXML
    
    CoverageRun --> CovTerm
    CoverageReport --> CovTerm
    CoverageHTML --> CovHTML
    CoverageXML --> CovXML
```

**Sources:** [pyproject.toml:26-94]()

### Key Configuration Parameters

The following table summarizes the main pytest configuration parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `minversion` | `"8.0"` | Minimum pytest version required |
| `testpaths` | `["tests"]` | Directory where tests are located |
| `python_files` | `["test_*.py", "*_test.py"]` | File name patterns for test modules |
| `python_classes` | `["Test*"]` | Class name pattern for test classes |
| `python_functions` | `["test_*"]` | Function name pattern for test functions |

**Sources:** [pyproject.toml:26-43]()

### Command-Line Options

The pytest configuration includes several command-line options via `addopts` [pyproject.toml:28-39]():

| Option | Description |
|--------|-------------|
| `-ra` | Show summary of all test outcomes (passed, failed, skipped, etc.) |
| `--strict-markers` | Raise errors for unregistered markers |
| `--strict-config` | Raise errors for configuration issues |
| `--cov=.` | Enable coverage for the current directory |
| `--cov-branch` | Measure branch coverage in addition to statement coverage |
| `--cov-report=term-missing:skip-covered` | Terminal report showing missing lines, skipping fully covered files |
| `--cov-report=html` | Generate HTML coverage report in `htmlcov/` |
| `--cov-report=xml` | Generate XML coverage report in `coverage.xml` |
| `--cov-fail-under=0` | Don't fail build based on coverage threshold (set to 0) |
| `-vv` | Very verbose output |

**Sources:** [pyproject.toml:28-39]()

## Test Discovery

Pytest automatically discovers tests based on patterns defined in the configuration. The discovery process follows these rules:

**Test Discovery Flow**

```mermaid
flowchart TD
    Start["pytest command"] --> SearchDir["Search testpaths=['tests']"]
    SearchDir --> FindFiles["Find files matching:<br/>test_*.py OR *_test.py"]
    FindFiles --> ScanClasses["Scan for classes matching:<br/>Test*"]
    FindFiles --> ScanFunctions["Scan for functions matching:<br/>test_*"]
    ScanClasses --> CollectTests["Collect test methods:<br/>test_*"]
    ScanFunctions --> ExecuteTests["Execute Tests"]
    CollectTests --> ExecuteTests
    ExecuteTests --> CheckMarkers["Check markers:<br/>unit, integration, slow"]
    CheckMarkers --> RunTests["Run filtered tests"]
```

**Sources:** [pyproject.toml:40-48]()

### Module Path Configuration

The test infrastructure ensures that project modules can be imported by modifying the Python path in [tests/conftest.py:13]():

```python
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
```

This allows tests to import modules like `model`, `sac`, `replay_memory`, and `utils` directly. The path modification is validated by [tests/test_infrastructure.py:16-19]().

**Sources:** [tests/conftest.py:1-13](), [tests/test_infrastructure.py:16-19]()

## Shared Fixtures

The [tests/conftest.py]() file provides reusable fixtures that are automatically available to all test modules. These fixtures reduce code duplication and provide consistent test data.

**Fixture Dependency Graph**

```mermaid
graph TD
    subgraph "File System Fixtures"
        temp_dir["temp_dir()<br/>Creates temporary directory<br/>with cleanup"]
    end
    
    subgraph "Environment Fixtures"
        mock_env["mock_env()<br/>MagicMock Gym environment<br/>4-dim state, 2-dim action"]
        mock_config["mock_config()<br/>Dict with training params"]
    end
    
    subgraph "PyTorch Fixtures"
        device["device()<br/>Returns torch.device('cpu')"]
        random_seed["random_seed()<br/>Sets seed to 42"]
        sample_state["sample_state()<br/>torch.randn(1, 4)"]
        sample_action["sample_action()<br/>torch.randn(1, 2)"]
        sample_batch["sample_batch()<br/>32 experiences batch"]
        cleanup_torch["cleanup_torch()<br/>autouse=True<br/>CUDA cache cleanup"]
    end
    
    subgraph "Logging Fixtures"
        mock_tensorboard_writer["mock_tensorboard_writer()<br/>MagicMock SummaryWriter"]
    end
    
    subgraph "Utility Fixtures"
        capture_stdout["capture_stdout()<br/>Captures print output"]
    end
    
    random_seed -.-> sample_state
    random_seed -.-> sample_action
    random_seed -.-> sample_batch
```

**Sources:** [tests/conftest.py:16-125]()

### File System Fixtures

#### `temp_dir`

[tests/conftest.py:16-21]() - Creates a temporary directory that is automatically cleaned up after the test completes.

**Usage:**
- Testing file I/O operations
- Model checkpoint saving/loading
- Temporary log file creation

**Validation:** [tests/test_infrastructure.py:41-45]()

### Environment Fixtures

#### `mock_env`

[tests/conftest.py:24-34]() - Provides a mock Gym environment with predefined dimensions and behavior.

**Configuration:**
- `observation_space.shape = (4,)`
- `action_space.shape = (2,)`
- `reset()` returns `np.zeros(4)`
- `step()` returns `(np.zeros(4), 0.0, False, {})`

**Validation:** [tests/test_infrastructure.py:47-57]()

#### `mock_config`

[tests/conftest.py:80-99]() - Provides a dictionary of common training configuration parameters.

**Included Parameters:**

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `env_name` | `'test_env'` | Environment identifier |
| `seed` | `42` | Random seed |
| `start_timesteps` | `1000` | Random exploration steps |
| `eval_freq` | `5000` | Evaluation frequency |
| `max_timesteps` | `100000` | Maximum training steps |
| `batch_size` | `256` | Minibatch size |
| `discount` | `0.99` | Discount factor γ |
| `tau` | `0.005` | Target network update rate |
| `save_model` | `True` | Whether to save checkpoints |

**Validation:** [tests/test_infrastructure.py:74-79]()

**Sources:** [tests/conftest.py:80-99](), [tests/test_infrastructure.py:74-79]()

### PyTorch Fixtures

#### `device`

[tests/conftest.py:37-40]() - Returns a PyTorch device object set to CPU for testing.

#### `random_seed`

[tests/conftest.py:43-49]() - Sets random seeds for both NumPy and PyTorch to ensure reproducibility.

**Implementation:**
```python
seed = 42
np.random.seed(seed)
torch.manual_seed(seed)
return seed
```

**Validation:** [tests/test_infrastructure.py:32-39]()

#### `sample_state`

[tests/conftest.py:52-55]() - Generates a single state tensor of shape `(1, 4)` using `torch.randn()`.

#### `sample_action`

[tests/conftest.py:58-61]() - Generates a single action tensor of shape `(1, 2)` using `torch.randn()`.

#### `sample_batch`

[tests/conftest.py:64-77]() - Generates a batch of 32 experiences with all required fields.

**Batch Structure:**

| Field | Shape | Description |
|-------|-------|-------------|
| `state` | `(32, 4)` | Current states |
| `action` | `(32, 2)` | Actions taken |
| `next_state` | `(32, 4)` | Resulting states |
| `reward` | `(32, 1)` | Rewards received |
| `not_done` | `(32, 1)` | Done flags (inverted) |

**Validation:** [tests/test_infrastructure.py:59-72]()

#### `cleanup_torch`

[tests/conftest.py:111-116]() - An autouse fixture that clears the CUDA cache after each test to prevent memory leaks.

**Sources:** [tests/conftest.py:37-77](), [tests/conftest.py:111-116]()

### Logging Fixtures

#### `mock_tensorboard_writer`

[tests/conftest.py:102-108]() - Provides a mock TensorBoard `SummaryWriter` with mocked methods.

**Mocked Methods:**
- `add_scalar()`
- `close()`

### Utility Fixtures

#### `capture_stdout`

[tests/conftest.py:119-125]() - Captures stdout output for testing print statements.

**Sources:** [tests/conftest.py:102-125]()

## Test Markers

The test infrastructure defines three custom markers for categorizing tests [pyproject.toml:44-48]():

**Test Marker Usage**

```mermaid
graph LR
    subgraph "Test Categories"
        Unit["@pytest.mark.unit<br/>Fast, isolated tests<br/>Mock external dependencies"]
        Integration["@pytest.mark.integration<br/>Multi-component tests<br/>Real dependencies"]
        Slow["@pytest.mark.slow<br/>Long-running tests<br/>Skip in quick runs"]
    end
    
    subgraph "Execution Strategies"
        QuickRun["pytest -m 'not slow'<br/>Skips slow tests"]
        UnitOnly["pytest -m unit<br/>Runs only unit tests"]
        FullRun["pytest<br/>Runs all tests"]
    end
    
    Unit --> UnitOnly
    Integration --> FullRun
    Slow --> FullRun
    Unit --> QuickRun
    Integration --> QuickRun
```

**Sources:** [pyproject.toml:44-48]()

### Marker Definitions

| Marker | Usage | Purpose |
|--------|-------|---------|
| `unit` | `@pytest.mark.unit` | Unit tests that test individual functions or classes in isolation |
| `integration` | `@pytest.mark.integration` | Integration tests that test multiple components together |
| `slow` | `@pytest.mark.slow` | Tests that take significant time to run (e.g., training loops) |

### Running Tests by Marker

```bash
# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run all tests except slow ones
pytest -m "not slow"

# Run unit and integration tests
pytest -m "unit or integration"
```

**Validation:** [tests/test_infrastructure.py:81-94]()

**Sources:** [pyproject.toml:44-48](), [tests/test_infrastructure.py:81-94]()

## Coverage Configuration

The test infrastructure is configured to track code coverage and generate reports in multiple formats.

**Coverage Pipeline**

```mermaid
flowchart LR
    subgraph "Coverage Source"
        CovRun["[tool.coverage.run]<br/>source=['.']<br/>omit=tests,venv"]
    end
    
    subgraph "Coverage Analysis"
        Execution["Test Execution<br/>--cov=.<br/>--cov-branch"]
        Measurement["Coverage.py<br/>Tracks execution"]
    end
    
    subgraph "Coverage Reports"
        Terminal["Terminal Report<br/>--cov-report=term-missing<br/>Shows missing lines"]
        HTML["HTML Report<br/>htmlcov/index.html<br/>Interactive browser view"]
        XML["XML Report<br/>coverage.xml<br/>CI/CD integration"]
    end
    
    CovRun --> Execution
    Execution --> Measurement
    Measurement --> Terminal
    Measurement --> HTML
    Measurement --> XML
```

**Sources:** [pyproject.toml:55-94]()

### Coverage Source Configuration

The `[tool.coverage.run]` section [pyproject.toml:55-69]() specifies which files to include and exclude:

**Included:**
- All Python files in the project root (source = `["."]`)

**Excluded (omit):**
- `*/tests/*` - Test files themselves
- `*/test_*` - Test modules
- `*/__pycache__/*` - Python cache directories
- `*/venv/*`, `*/virtualenv/*`, `*/.venv/*` - Virtual environments
- `*/dist/*`, `*/build/*` - Build artifacts
- `*.egg-info/*` - Package metadata
- `setup.py` - Setup script
- `conftest.py` - Pytest configuration

### Coverage Report Configuration

The `[tool.coverage.report]` section [pyproject.toml:71-88]() configures report formatting and exclusions:

**Excluded Lines:**
- `pragma: no cover` - Explicit coverage skip marker
- `def __repr__` - String representation methods
- `if self.debug:` - Debug-only code
- `raise AssertionError`, `raise NotImplementedError` - Exception-only paths
- `if __name__ == .__main__.:` - Script entry points
- `@(abc\.)?abstractmethod` - Abstract method declarations

**Report Settings:**
- `precision = 2` - Two decimal places for percentages
- `show_missing = true` - Show line numbers of uncovered code
- `skip_covered = false` - Include fully covered files in report
- `fail_under = 0` - Don't fail based on coverage threshold

### Output Formats

| Format | Location | Configuration |
|--------|----------|---------------|
| Terminal | stdout | `--cov-report=term-missing:skip-covered` |
| HTML | `htmlcov/` | `[tool.coverage.html]` directory = "htmlcov" |
| XML | `coverage.xml` | `[tool.coverage.xml]` output = "coverage.xml" |

The XML format is particularly useful for CI/CD integration with services like Codecov or Coveralls.

**Sources:** [pyproject.toml:55-94]()

## Warning Filters

The pytest configuration includes filters for handling warnings [pyproject.toml:49-53]():

```python
filterwarnings = [
    "error",                        # Treat warnings as errors by default
    "ignore::UserWarning",          # Ignore user warnings
    "ignore::DeprecationWarning",   # Ignore deprecation warnings
]
```

This configuration ensures that tests fail on unexpected warnings while allowing known benign warnings from dependencies.

**Sources:** [pyproject.toml:49-53]()

## Infrastructure Validation

The [tests/test_infrastructure.py]() file contains a comprehensive test suite that validates the test infrastructure itself.

**Infrastructure Validation Components**

```mermaid
graph TB
    subgraph "TestInfrastructureSetup"
        PathTest["test_python_path_configured()<br/>Validates sys.path"]
        ImportTest["test_project_imports_work()<br/>Validates module imports"]
        FixtureTest["test_fixtures_available()<br/>Validates all fixtures"]
        TempDirTest["test_temp_dir_cleanup()<br/>Validates cleanup"]
        EnvTest["test_mock_env_fixture()<br/>Validates mock env"]
        TensorTest["test_sample_tensors()<br/>Validates tensor fixtures"]
        ConfigTest["test_mock_config()<br/>Validates config fixture"]
        MarkerTests["test_*_marker()<br/>Validates test markers"]
        CoverageTest["test_coverage_source_files_exist()<br/>Validates source files"]
    end
    
    subgraph "TestPytestConfiguration"
        ConfigExistsTest["test_pytest_config_exists()<br/>Validates pyproject.toml"]
        DiscoveryTest["test_test_discovery_patterns()<br/>Validates patterns"]
    end
```

**Sources:** [tests/test_infrastructure.py:1-130]()

### Key Validation Tests

#### Python Path Validation
[tests/test_infrastructure.py:16-19]() - Verifies that the project root is in `sys.path` to enable module imports.

#### Module Import Validation
[tests/test_infrastructure.py:21-30]() - Attempts to import core modules (`model`, `sac`, `replay_memory`, `utils`) to ensure they're accessible.

#### Fixture Validation
[tests/test_infrastructure.py:32-79]() - Tests that all fixtures work correctly:
- `test_fixtures_available()` - Verifies fixtures are accessible
- `test_temp_dir_cleanup()` - Tests temporary directory creation and cleanup
- `test_mock_env_fixture()` - Validates mock environment behavior
- `test_sample_tensors()` - Checks tensor fixture shapes and types
- `test_mock_config()` - Verifies configuration fixture structure

#### Marker Validation
[tests/test_infrastructure.py:81-94]() - Tests that custom markers (`unit`, `integration`, `slow`) are properly registered.

#### Configuration Validation
[tests/test_infrastructure.py:109-126]() - Verifies that pytest and coverage configurations exist in `pyproject.toml` and contain expected patterns.

#### Source File Validation
[tests/test_infrastructure.py:96-103]() - Checks that all source files expected for coverage exist in the project.

**Sources:** [tests/test_infrastructure.py:13-130]()

## Running the Test Suite

### Basic Test Execution

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run tests from a specific file
pytest tests/test_infrastructure.py

# Run a specific test
pytest tests/test_infrastructure.py::TestInfrastructureSetup::test_fixtures_available
```

### Coverage Reports

```bash
# Run tests with coverage (configured automatically)
pytest

# Generate only HTML report
pytest --cov-report=html --cov-report=

# Open HTML coverage report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
```

### Marker-Based Execution

```bash
# Run only fast tests (exclude slow)
pytest -m "not slow"

# Run only unit tests
pytest -m unit

# Run unit and integration tests
pytest -m "unit or integration"
```

### Continuous Integration Usage

The XML coverage report generated at `coverage.xml` can be uploaded to coverage tracking services:

```bash
# Generate coverage.xml (done automatically)
pytest

# Upload to Codecov (example)
codecov -f coverage.xml

# Upload to Coveralls (example)
coveralls --service=github
```

**Sources:** [pyproject.toml:26-94]()

## Summary

The test infrastructure provides:

1. **Centralized Configuration** - All settings in [pyproject.toml:26-94]()
2. **Reusable Fixtures** - Defined in [tests/conftest.py:1-125]()
3. **Test Discovery** - Automatic pattern-based discovery
4. **Coverage Tracking** - Multi-format coverage reports (terminal, HTML, XML)
5. **Test Categorization** - Custom markers for unit, integration, and slow tests
6. **Infrastructure Validation** - Self-tests in [tests/test_infrastructure.py:1-130]()

The infrastructure is designed to support both local development and CI/CD pipelines, with comprehensive fixtures that reduce test boilerplate and ensure consistent test behavior across the codebase.

**Sources:** [pyproject.toml:26-94](), [tests/conftest.py:1-125](), [tests/test_infrastructure.py:1-130]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)

</details>



This page documents the development toolchain for the PyTorch Soft Actor-Critic implementation, including dependency management, virtual environment setup, IDE configuration, and version control exclusions. For information about running tests and pytest configuration, see [Test Infrastructure](#9.1).

## Dependency Management with Poetry

The project uses Poetry for dependency management and packaging. Poetry provides deterministic builds through lock files and simplifies dependency resolution.

### Project Configuration

The project is configured through `pyproject.toml`, which defines all dependencies, development tools, and build settings:

| Configuration Section | Purpose |
|----------------------|---------|
| `[tool.poetry]` | Project metadata (name, version, license) |
| `[tool.poetry.dependencies]` | Production dependencies |
| `[tool.poetry.group.dev.dependencies]` | Development-only dependencies |
| `[build-system]` | Build backend configuration |

**Sources:** [pyproject.toml:1-9]()

### Production Dependencies

The core dependencies required to run SAC training:

```mermaid
graph TD
    Project["sac-reinforcement-learning"]
    
    subgraph "Core Dependencies"
        Python["python ^3.8"]
        PyTorch["torch ^2.0.0"]
        Gym["gym ^0.26.2"]
        NumPy["numpy ^1.24.0"]
        TB["tensorboard ^2.13.0"]
    end
    
    Project --> Python
    Project --> PyTorch
    Project --> Gym
    Project --> NumPy
    Project --> TB
    
    PyTorch -.-> NumPy
    Gym -.-> NumPy
```

**Dependency Table:**

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `python` | `^3.8` | Minimum Python version |
| `gym` | `^0.26.2` | OpenAI Gym environments |
| `numpy` | `^1.24.0` | Array operations |
| `torch` | `^2.0.0` | Neural network framework |
| `tensorboard` | `^2.13.0` | Training visualization |

**Sources:** [pyproject.toml:10-15]()

### Development Dependencies

Dependencies required only for development and testing:

| Package | Version | Purpose |
|---------|---------|---------|
| `pytest` | `^8.0.0` | Test framework |
| `pytest-cov` | `^5.0.0` | Coverage reporting |
| `pytest-mock` | `^3.14.0` | Mocking utilities |

**Sources:** [pyproject.toml:17-20]()

### Lock File

The `poetry.lock` file pins exact versions of all dependencies and their transitive dependencies. This file is automatically generated and should be committed to version control to ensure reproducible builds.

**Lock file structure:**

```mermaid
graph LR
    PyProj["pyproject.toml<br/>(Constraints)"]
    Lock["poetry.lock<br/>(Exact versions)"]
    Install["poetry install<br/>(Resolution)"]
    
    PyProj --> Install
    Install --> Lock
    Lock -.-> Install
    
    subgraph "Locked Dependencies"
        Main["Main packages<br/>torch, gym, etc."]
        Trans["Transitive deps<br/>grpcio, fsspec, etc."]
    end
    
    Lock --> Main
    Lock --> Trans
```

The lock file contains exact versions with SHA256 hashes for security:

- **Main dependencies:** torch, gym, numpy, tensorboard
- **Transitive dependencies:** grpcio, protobuf, fsspec, markdown, etc.
- **Python version markers:** Ensures correct versions for Python 3.8 vs 3.9+

**Sources:** [poetry.lock:1-15]()

## Virtual Environment Setup

### Creating the Environment

Poetry automatically creates and manages virtual environments:

```bash
# Install dependencies from poetry.lock
poetry install

# Install only production dependencies (no dev tools)
poetry install --no-dev

# Update dependencies to latest compatible versions
poetry update
```

### Environment Locations

Poetry creates virtual environments in one of two locations:

1. **Global cache directory:** `{cache-dir}/virtualenvs/`
2. **Project directory:** `.venv/` (if configured)

The `.gitignore` ensures these are never committed:

**Sources:** [.gitignore:16-21]()

### Activating the Environment

```bash
# Option 1: Use poetry shell
poetry shell

# Option 2: Run commands with poetry run
poetry run python main.py

# Option 3: Use poetry env info to find path
poetry env info --path
source $(poetry env info --path)/bin/activate
```

## Development Toolchain Architecture

```mermaid
graph TB
    subgraph "Developer Workspace"
        IDE["IDE/Editor<br/>.vscode/, .idea/"]
        SrcFiles["Source Files<br/>main.py, sac.py, etc."]
        TestFiles["Test Files<br/>tests/"]
    end
    
    subgraph "Poetry Environment"
        PyProject["pyproject.toml"]
        PoetryLock["poetry.lock"]
        VEnv[".venv/<br/>(Virtual Environment)"]
    end
    
    subgraph "Build Artifacts (Ignored)"
        PyCache["__pycache__/"]
        Dist["dist/, build/"]
        EggInfo["*.egg-info/"]
        Coverage[".coverage, htmlcov/"]
    end
    
    subgraph "Runtime Artifacts (Ignored)"
        Runs["runs/<br/>(TensorBoard logs)"]
        Models["Saved checkpoints"]
    end
    
    IDE --> SrcFiles
    IDE --> TestFiles
    
    SrcFiles --> VEnv
    TestFiles --> VEnv
    
    PyProject --> VEnv
    PoetryLock --> VEnv
    
    VEnv -.generates.-> PyCache
    VEnv -.generates.-> Coverage
    SrcFiles -.generates.-> Runs
```

**Sources:** [pyproject.toml:1-98](), [.gitignore:1-65]()

## IDE and Editor Support

### Configured IDE Files (Ignored)

The project excludes IDE-specific configuration from version control to avoid conflicts:

| IDE/Editor | Excluded Patterns |
|------------|------------------|
| **VS Code** | `.vscode/` |
| **PyCharm/IntelliJ** | `.idea/` |
| **Vim** | `*.swp`, `*.swo`, `*~` |
| **macOS** | `.DS_Store` |
| **Jupyter** | `.ipynb_checkpoints/` |

**Sources:** [.gitignore:3,41-49]()

### Recommended IDE Setup

For optimal development experience:

1. **Configure Python interpreter** to point to Poetry's virtual environment
2. **Enable type checking** (mypy markers present in `.gitignore`)
3. **Configure test runner** to use pytest with project settings from `pyproject.toml`
4. **Exclude build artifacts** from indexing (already in `.gitignore`)

## Version Control Exclusions

### Gitignore Structure

The `.gitignore` file is organized into logical sections:

```mermaid
graph TD
    GitIgnore[".gitignore"]
    
    subgraph "Python Artifacts"
        PyCache["__pycache__/"]
        PyCompiled["*.pyc, *.pyo, *.pyd"]
        PyClass["*$py.class"]
    end
    
    subgraph "Testing"
        PytestCache[".pytest_cache/"]
        CovFiles[".coverage, htmlcov/, coverage.xml"]
    end
    
    subgraph "Distribution"
        DistDirs["dist/, build/, *.egg-info/"]
        Wheels["wheels/"]
    end
    
    subgraph "Environments"
        VirtualEnvs["venv/, env/, .venv/, virtualenv/"]
    end
    
    subgraph "Runtime"
        TensorBoard["runs/"]
        EnvFiles[".env, .env.*"]
    end
    
    subgraph "Type Checking"
        Mypy[".mypy_cache/, .pyre/"]
    end
    
    subgraph "Build Tools"
        PoetryToml["poetry.toml"]
    end
    
    GitIgnore --> PyCache
    GitIgnore --> PyCompiled
    GitIgnore --> PyClass
    GitIgnore --> PytestCache
    GitIgnore --> CovFiles
    GitIgnore --> DistDirs
    GitIgnore --> Wheels
    GitIgnore --> VirtualEnvs
    GitIgnore --> TensorBoard
    GitIgnore --> EnvFiles
    GitIgnore --> Mypy
    GitIgnore --> PoetryToml
```

**Sources:** [.gitignore:1-65]()

### Category Breakdown

#### Python Runtime Artifacts

These are generated during Python execution and should never be committed:

| Pattern | Purpose |
|---------|---------|
| `__pycache__/` | Compiled Python bytecode cache |
| `*.py[cod]` | Compiled Python files (.pyc, .pyo, .pyd) |
| `*$py.class` | Jython class files |

**Sources:** [.gitignore:1,10-11]()

#### Testing Artifacts

Generated by pytest and coverage tools:

| Pattern | Purpose |
|---------|---------|
| `.pytest_cache/` | Pytest cache directory |
| `.coverage` | Coverage data file |
| `htmlcov/` | HTML coverage report |
| `coverage.xml` | XML coverage report |

**Sources:** [.gitignore:5-9]()

#### Virtual Environments

All virtual environment directories are excluded:

```
venv/
env/
ENV/
.venv/
virtualenv/
```

**Sources:** [.gitignore:16-21]()

#### Distribution and Packaging

Build artifacts from package distribution:

| Pattern | Purpose |
|---------|---------|
| `build/`, `dist/` | Build output directories |
| `*.egg-info/` | Package metadata |
| `wheels/` | Wheel distribution files |
| `.eggs/` | Egg distribution files |

**Sources:** [.gitignore:23-39]()

#### TensorBoard Logs

The `runs/` directory contains TensorBoard event files generated during training. This is excluded because:
- Log files can be very large
- They are experiment-specific and regenerated
- Users should manage their own experiment tracking

**Sources:** [.gitignore:2]()

#### Environment Variables

Files containing environment-specific configuration:

```
.env
.env.*
```

These may contain sensitive information like API keys and should never be committed.

**Sources:** [.gitignore:51-53]()

#### Type Checking and Linting

Caches from static analysis tools:

| Pattern | Tool |
|---------|------|
| `.mypy_cache/`, `.dmypy.json`, `dmypy.json` | mypy type checker |
| `.pyre/` | Pyre type checker |

**Sources:** [.gitignore:55-61]()

#### Poetry Configuration

`poetry.toml` may contain local Poetry settings (like virtualenv paths) and is excluded to avoid conflicts between developers.

**Sources:** [.gitignore:64]()

## Development Workflow

### Initial Setup

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant Poetry as Poetry
    participant VEnv as Virtual Environment
    
    Dev->>Git: git clone repository
    Git-->>Dev: Source code
    
    Dev->>Poetry: poetry install
    Poetry->>Poetry: Read pyproject.toml
    Poetry->>Poetry: Read poetry.lock
    Poetry->>VEnv: Create virtual environment
    Poetry->>VEnv: Install dependencies
    VEnv-->>Poetry: Dependencies installed
    Poetry-->>Dev: Environment ready
    
    Dev->>Poetry: poetry shell
    Poetry-->>Dev: Activate environment
```

**Sources:** [pyproject.toml:1-98]()

### Adding Dependencies

```bash
# Add production dependency
poetry add <package>

# Add development dependency
poetry add --group dev <package>

# Update poetry.lock
poetry lock

# Install new dependencies
poetry install
```

### Running the Code

```bash
# Run training script
poetry run python main.py --env-name HalfCheetah-v2

# Run tests
poetry run pytest

# Or activate shell first
poetry shell
python main.py --env-name HalfCheetah-v2
pytest
```

### Common Commands Reference

| Command | Purpose |
|---------|---------|
| `poetry install` | Install all dependencies |
| `poetry install --no-dev` | Install only production dependencies |
| `poetry add <package>` | Add new dependency |
| `poetry remove <package>` | Remove dependency |
| `poetry update` | Update dependencies to latest compatible |
| `poetry lock` | Update lock file without installing |
| `poetry shell` | Activate virtual environment |
| `poetry run <command>` | Run command in virtual environment |
| `poetry env info` | Show environment information |
| `poetry env list` | List available environments |
| `poetry env remove <env>` | Remove virtual environment |

### File Organization

```mermaid
graph TD
    Root["Project Root"]
    
    subgraph "Source Code (Tracked)"
        Main["main.py"]
        SAC["sac.py"]
        Model["model.py"]
        Memory["replay_memory.py"]
        Utils["utils.py"]
    end
    
    subgraph "Configuration (Tracked)"
        PyProject["pyproject.toml"]
        Lock["poetry.lock"]
        GitIgnore[".gitignore"]
    end
    
    subgraph "Tests (Tracked)"
        TestDir["tests/"]
        Conftest["conftest.py"]
    end
    
    subgraph "Artifacts (Ignored)"
        VEnv[".venv/"]
        PyCache2["__pycache__/"]
        Runs2["runs/"]
        Coverage2["htmlcov/"]
    end
    
    Root --> Main
    Root --> SAC
    Root --> Model
    Root --> Memory
    Root --> Utils
    Root --> PyProject
    Root --> Lock
    Root --> GitIgnore
    Root --> TestDir
    TestDir --> Conftest
    Root -.excluded.-> VEnv
    Root -.excluded.-> PyCache2
    Root -.excluded.-> Runs2
    Root -.excluded.-> Coverage2
```

**Sources:** [.gitignore:1-65](), [pyproject.toml:8]()

### Dependency Update Strategy

When updating dependencies:

1. **Review changes:** Check changelogs for breaking changes
2. **Update lock file:** `poetry update <package>`
3. **Run tests:** Ensure compatibility with `poetry run pytest`
4. **Update constraints:** If needed, modify version constraints in `pyproject.toml`
5. **Commit both files:** Both `pyproject.toml` and `poetry.lock`

**Sources:** [pyproject.toml:10-20](), [poetry.lock:1-15]()

## Build System Configuration

The project uses Poetry's build backend for packaging:

```toml
[build-system]
requires = ["poetry-core>=1.0.0"]
build-backend = "poetry.core.masonry.api"
```

This configuration:
- Uses `poetry-core` as the PEP 517 build backend
- Enables building wheel and source distributions
- Supports `pip install -e .` for editable installs

**Sources:** [pyproject.toml:96-98]()

## Environment Variables

While the project doesn't currently use environment variables, the `.gitignore` is configured to exclude them:

```
.env
.env.*
```

This allows developers to create local environment files for:
- API keys for cloud storage
- Database connection strings
- Development-specific configuration
- Debugging flags

**Sources:** [.gitignore:51-53]()

## Troubleshooting

### Common Issues

| Problem | Solution |
|---------|----------|
| **Poetry not found** | Install with `pip install poetry` or `curl -sSL https://install.python-poetry.org \| python3 -` |
| **Wrong Python version** | Use `poetry env use python3.8` to specify version |
| **Dependency conflicts** | Run `poetry lock --no-update` to regenerate lock file |
| **Slow install** | Consider using `poetry config installer.parallel true` |
| **Import errors** | Ensure virtual environment is activated or use `poetry run` |

### Cache Locations

Poetry caches packages to speed up installs. Cache locations:

| Platform | Default Cache Path |
|----------|-------------------|
| Linux | `~/.cache/pypoetry` |
| macOS | `~/Library/Caches/pypoetry` |
| Windows | `%LOCALAPPDATA%\pypoetry\Cache` |

To clear cache: `poetry cache clear pypi --all`

**Sources:** [.gitignore:16-21]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [replay_memory.py](replay_memory.py)
- [sac.py](sac.py)
- [utils.py](utils.py)

</details>



This page provides a comprehensive reference for all classes, methods, and functions in the PyTorch Soft Actor-Critic implementation. Each entry includes method signatures, parameters, and return types for quick lookup during development. For detailed explanations of how these components work together, see [Main Training Loop](#3), [SAC Agent](#4), [Neural Network Models](#5), [Replay Memory](#6), and [Utility Functions](#7).

## Core Components Overview

The codebase consists of four primary modules, each containing specific classes and functions:

```mermaid
graph TB
    subgraph sac_py["sac.py"]
        SAC["SAC<br/>Main RL Agent"]
    end
    
    subgraph model_py["model.py"]
        VN["ValueNetwork<br/>State Value Function"]
        QN["QNetwork<br/>Dual Q-Functions"]
        GP["GaussianPolicy<br/>Stochastic Policy"]
        DP["DeterministicPolicy<br/>Deterministic Policy"]
        WI["weights_init_<br/>Initialization Function"]
    end
    
    subgraph replay_py["replay_memory.py"]
        RM["ReplayMemory<br/>Experience Buffer"]
    end
    
    subgraph utils_py["utils.py"]
        SU["soft_update"]
        HU["hard_update"]
        CLG["create_log_gaussian"]
        LSE["logsumexp"]
    end
    
    SAC -->|uses| QN
    SAC -->|uses| GP
    SAC -->|uses| DP
    SAC -->|uses| SU
    SAC -->|uses| HU
    SAC -->|samples from| RM
    
    VN -.applies.-> WI
    QN -.applies.-> WI
    GP -.applies.-> WI
    DP -.applies.-> WI
```

**Sources:** [sac.py:1-139](), [model.py:1-153](), [replay_memory.py:1-44](), [utils.py:1-29]()

## SAC Class

The `SAC` class implements the Soft Actor-Critic algorithm and is the main entry point for agent interactions.

**Location:** [sac.py:9-138]()

### Constructor

```python
SAC(num_inputs, action_space, args)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | Dimensionality of the state space |
| `action_space` | gym.Space | OpenAI Gym action space object |
| `args` | argparse.Namespace | Configuration arguments containing hyperparameters |

**Key Arguments from `args`:**

| Argument | Type | Description |
|----------|------|-------------|
| `gamma` | float | Discount factor for future rewards |
| `tau` | float | Target network update coefficient |
| `alpha` | float | Entropy regularization coefficient |
| `policy` | str | Policy type: "Gaussian" or "Deterministic" |
| `target_update_interval` | int | Steps between target network updates |
| `automatic_entropy_tuning` | bool | Enable automatic entropy coefficient tuning |
| `hidden_size` | int | Hidden layer dimensions for networks |
| `lr` | float | Learning rate for all optimizers |
| `cuda` | bool | Enable CUDA GPU acceleration |

**Initialized Attributes:**

```mermaid
graph LR
    subgraph SAC_Instance["SAC Instance"]
        critic["self.critic<br/>QNetwork"]
        critic_target["self.critic_target<br/>QNetwork"]
        policy["self.policy<br/>GaussianPolicy or<br/>DeterministicPolicy"]
        critic_optim["self.critic_optim<br/>Adam"]
        policy_optim["self.policy_optim<br/>Adam"]
        log_alpha["self.log_alpha<br/>torch.Tensor<br/>(if auto-tuning)"]
        alpha_optim["self.alpha_optim<br/>Adam<br/>(if auto-tuning)"]
    end
    
    critic -.soft/hard update.-> critic_target
```

**Sources:** [sac.py:10-42]()

### Methods

#### select_action

```python
select_action(state, evaluate=False) -> np.ndarray
```

Selects an action given the current state.

| Parameter | Type | Description |
|-----------|------|-------------|
| `state` | np.ndarray | Current environment state |
| `evaluate` | bool | If True, use deterministic action; if False, sample stochastically |

| Returns | Type | Description |
|---------|------|-------------|
| action | np.ndarray | Action to execute, shape `(action_dim,)` |

**Behavior:**
- When `evaluate=False`: Returns stochastic sample from policy
- When `evaluate=True`: Returns mean action (deterministic)

**Sources:** [sac.py:44-50]()

#### update_parameters

```python
update_parameters(memory, batch_size, updates) -> Tuple[float, float, float, float, float]
```

Performs one gradient update step on critic and policy networks.

| Parameter | Type | Description |
|-----------|------|-------------|
| `memory` | ReplayMemory | Experience replay buffer |
| `batch_size` | int | Number of transitions to sample |
| `updates` | int | Current update iteration count |

| Returns | Type | Description |
|---------|------|-------------|
| qf1_loss | float | Q-function 1 loss value |
| qf2_loss | float | Q-function 2 loss value |
| policy_loss | float | Policy loss value |
| alpha_loss | float | Entropy coefficient loss (0 if not auto-tuning) |
| alpha_value | float | Current entropy coefficient value |

**Update Sequence:**
1. Sample batch from replay memory
2. Compute critic targets using target networks
3. Update critics to minimize MSE loss
4. Update policy to maximize Q-value minus entropy
5. Update alpha if automatic entropy tuning enabled
6. Soft update target networks if `updates % target_update_interval == 0`

**Sources:** [sac.py:52-104]()

#### save_checkpoint

```python
save_checkpoint(env_name, suffix="", ckpt_path=None) -> None
```

Saves all network parameters and optimizer states to disk.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Environment name for checkpoint filename |
| `suffix` | str | Optional suffix for checkpoint filename |
| `ckpt_path` | str | Optional explicit path; overrides env_name/suffix |

**Saved State Dictionary Keys:**
- `policy_state_dict`
- `critic_state_dict`
- `critic_target_state_dict`
- `critic_optimizer_state_dict`
- `policy_optimizer_state_dict`

**Default Path:** `checkpoints/sac_checkpoint_{env_name}_{suffix}`

**Sources:** [sac.py:107-117]()

#### load_checkpoint

```python
load_checkpoint(ckpt_path, evaluate=False) -> None
```

Loads network parameters and optimizer states from disk.

| Parameter | Type | Description |
|-----------|------|-------------|
| `ckpt_path` | str | Path to checkpoint file |
| `evaluate` | bool | If True, set networks to eval mode; if False, training mode |

**Sources:** [sac.py:120-137]()

## Neural Network Models

All neural network models inherit from `torch.nn.Module` and implement three-layer fully-connected architectures.

**Location:** [model.py:1-153]()

### ValueNetwork

A state value function approximator V(s). **Note:** This class is defined but not currently used in the SAC implementation.

```python
ValueNetwork(num_inputs, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `hidden_dim` | int | Hidden layer size |

**Architecture:**
- Input: state vector
- Hidden layers: ReLU activations
- Output: scalar value

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> torch.Tensor` | Computes V(state) |

**Sources:** [model.py:17-31]()

### QNetwork

Dual Q-function approximator implementing Q₁(s, a) and Q₂(s, a).

```python
QNetwork(num_inputs, num_actions, hidden_dim)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |

**Architecture:**

```mermaid
graph LR
    Input["state + action<br/>concatenated"]
    
    subgraph Q1["Q₁ Network"]
        L1["Linear(state+action, hidden)"]
        L2["Linear(hidden, hidden)"]
        L3["Linear(hidden, 1)"]
    end
    
    subgraph Q2["Q₂ Network"]
        L4["Linear(state+action, hidden)"]
        L5["Linear(hidden, hidden)"]
        L6["Linear(hidden, 1)"]
    end
    
    Input --> L1
    Input --> L4
    L1 --> L2
    L2 --> L3
    L4 --> L5
    L5 --> L6
    L3 --> Out1["Q₁ value"]
    L6 --> Out2["Q₂ value"]
```

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state, action) -> Tuple[torch.Tensor, torch.Tensor]` | Returns (Q₁, Q₂) values |

**Sources:** [model.py:34-61]()

### GaussianPolicy

Stochastic policy network using a diagonal Gaussian distribution.

```python
GaussianPolicy(num_inputs, num_actions, hidden_dim, action_space=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |
| `action_space` | gym.Space | Action space for rescaling (optional) |

**Architecture:**
- Shared hidden layers with ReLU activations
- Separate output heads for mean and log_std
- Action rescaling based on action space bounds

**Constants:**

| Constant | Value | Purpose |
|----------|-------|---------|
| `LOG_SIG_MAX` | 2 | Maximum log standard deviation |
| `LOG_SIG_MIN` | -20 | Minimum log standard deviation |
| `epsilon` | 1e-6 | Numerical stability constant |

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> Tuple[torch.Tensor, torch.Tensor]` | Returns (mean, log_std) |
| `sample` | `sample(state) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]` | Returns (action, log_prob, mean_action) |
| `to` | `to(device) -> GaussianPolicy` | Moves model and action rescaling tensors to device |

**sample() Return Values:**

| Return | Description |
|--------|-------------|
| `action` | Reparameterized sample: tanh(μ + σ⊙ε) rescaled to action bounds |
| `log_prob` | Log probability with change-of-variables correction for tanh |
| `mean_action` | Mean action: tanh(μ) rescaled to action bounds |

**Sources:** [model.py:64-111]()

### DeterministicPolicy

Deterministic policy network with additive Gaussian noise for exploration.

```python
DeterministicPolicy(num_inputs, num_actions, hidden_dim, action_space=None)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_inputs` | int | State dimension |
| `num_actions` | int | Action dimension |
| `hidden_dim` | int | Hidden layer size |
| `action_space` | gym.Space | Action space for rescaling (optional) |

**Architecture:**
- Hidden layers with ReLU activations
- Deterministic mean output with tanh activation
- Noise tensor for exploration: N(0, 0.1) clipped to [-0.25, 0.25]

**Methods:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `forward` | `forward(state) -> torch.Tensor` | Returns deterministic action |
| `sample` | `sample(state) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]` | Returns (action+noise, zero, mean_action) |
| `to` | `to(device) -> DeterministicPolicy` | Moves model, noise, and rescaling tensors to device |

**sample() Return Values:**

| Return | Description |
|--------|-------------|
| `action` | Mean action plus clipped Gaussian noise |
| `log_prob` | Always returns 0 (placeholder for API compatibility) |
| `mean_action` | Deterministic mean action without noise |

**Sources:** [model.py:114-152]()

### weights_init_

Xavier uniform initialization function for neural network weights.

```python
weights_init_(m) -> None
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `m` | nn.Module | Module to initialize |

**Behavior:**
- Applies Xavier uniform initialization to `nn.Linear` layers with gain=1
- Initializes biases to zero

**Usage:** Called with `model.apply(weights_init_)` during network construction

**Sources:** [model.py:11-14]()

## ReplayMemory Class

Circular buffer for storing and sampling experience transitions.

**Location:** [replay_memory.py:6-43]()

### Constructor

```python
ReplayMemory(capacity, seed)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `capacity` | int | Maximum number of transitions to store |
| `seed` | int | Random seed for reproducible sampling |

**Internal State:**

```mermaid
graph LR
    Buffer["self.buffer<br/>List of transitions"]
    Position["self.position<br/>Current write index"]
    Capacity["self.capacity<br/>Maximum size"]
    
    Position -->|wraps at| Capacity
    Buffer -->|grows until| Capacity
```

**Sources:** [replay_memory.py:7-11]()

### Methods

#### push

```python
push(state, action, reward, next_state, done) -> None
```

Stores a transition in the replay buffer using circular indexing.

| Parameter | Type | Description |
|-----------|------|-------------|
| `state` | np.ndarray | Current state |
| `action` | np.ndarray | Action taken |
| `reward` | float | Reward received |
| `next_state` | np.ndarray | Resulting state |
| `done` | bool | Episode termination flag |

**Sources:** [replay_memory.py:13-17]()

#### sample

```python
sample(batch_size) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]
```

Randomly samples a batch of transitions without replacement.

| Parameter | Type | Description |
|-----------|------|-------------|
| `batch_size` | int | Number of transitions to sample |

| Returns | Type | Shape | Description |
|---------|------|-------|-------------|
| `state` | np.ndarray | `(batch_size, state_dim)` | States |
| `action` | np.ndarray | `(batch_size, action_dim)` | Actions |
| `reward` | np.ndarray | `(batch_size,)` | Rewards |
| `next_state` | np.ndarray | `(batch_size, state_dim)` | Next states |
| `done` | np.ndarray | `(batch_size,)` | Done flags |

**Sources:** [replay_memory.py:19-22]()

#### \_\_len\_\_

```python
__len__() -> int
```

Returns the current number of transitions stored in the buffer.

**Sources:** [replay_memory.py:24-25]()

#### save_buffer

```python
save_buffer(env_name, suffix="", save_path=None) -> None
```

Serializes the buffer to disk using pickle.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | Environment name for filename |
| `suffix` | str | Optional filename suffix |
| `save_path` | str | Explicit path (overrides env_name/suffix) |

**Default Path:** `checkpoints/sac_buffer_{env_name}_{suffix}`

**Sources:** [replay_memory.py:27-36]()

#### load_buffer

```python
load_buffer(save_path) -> None
```

Deserializes the buffer from disk and restores the position index.

| Parameter | Type | Description |
|-----------|------|-------------|
| `save_path` | str | Path to serialized buffer file |

**Sources:** [replay_memory.py:38-43]()

## Utility Functions

Low-level helper functions for network updates and numerical operations.

**Location:** [utils.py:1-29]()

### Network Update Functions

#### soft_update

```python
soft_update(target, source, tau) -> None
```

Polyak averaging for smooth target network updates.

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | nn.Module | Target network to update |
| `source` | nn.Module | Source network to copy from |
| `tau` | float | Interpolation coefficient (0 to 1) |

**Formula:** `θ_target ← (1 - τ)θ_target + τθ_source`

**Typical Usage:** Called with `tau=0.005` every training step for continuous updates.

**Sources:** [utils.py:22-24]()

#### hard_update

```python
hard_update(target, source) -> None
```

Direct parameter copy for periodic target network updates.

| Parameter | Type | Description |
|-----------|------|-------------|
| `target` | nn.Module | Target network to update |
| `source` | nn.Module | Source network to copy from |

**Formula:** `θ_target ← θ_source`

**Typical Usage:** 
- Initial target network synchronization
- Periodic updates with `tau=1.0` every N steps

**Sources:** [utils.py:26-28]()

### Numerical Stability Functions

#### create_log_gaussian

```python
create_log_gaussian(mean, log_std, t) -> torch.Tensor
```

Computes log probability of a Gaussian distribution.

| Parameter | Type | Description |
|-----------|------|-------------|
| `mean` | torch.Tensor | Mean of the distribution |
| `log_std` | torch.Tensor | Log standard deviation |
| `t` | torch.Tensor | Sample point to evaluate |

| Returns | Type | Description |
|---------|------|-------------|
| log_p | torch.Tensor | Log probability log p(t) |

**Note:** This function is defined but not currently used in the main SAC implementation.

**Sources:** [utils.py:4-10]()

#### logsumexp

```python
logsumexp(inputs, dim=None, keepdim=False) -> torch.Tensor
```

Numerically stable computation of log(sum(exp(inputs))).

| Parameter | Type | Description |
|-----------|------|-------------|
| `inputs` | torch.Tensor | Input tensor |
| `dim` | int | Dimension along which to sum (optional) |
| `keepdim` | bool | Whether to retain the reduced dimension |

**Formula:** `log(Σ exp(x)) = max(x) + log(Σ exp(x - max(x)))`

**Note:** This function is defined but not currently used in the main SAC implementation.

**Sources:** [utils.py:12-20]()

## Class Relationship Summary

The following diagram shows how the major classes interact during training:

```mermaid
graph TB
    Main["main.py<br/>Training Script"]
    
    subgraph SAC_Agent["SAC Instance"]
        SelectAction["select_action()"]
        UpdateParams["update_parameters()"]
        SaveCkpt["save_checkpoint()"]
        LoadCkpt["load_checkpoint()"]
    end
    
    subgraph Networks["Neural Networks"]
        Policy["GaussianPolicy or<br/>DeterministicPolicy"]
        Critic["QNetwork<br/>(dual Q-functions)"]
        CriticTarget["QNetwork<br/>(target networks)"]
    end
    
    subgraph Buffer["ReplayMemory"]
        Push["push()"]
        Sample["sample()"]
        SaveBuf["save_buffer()"]
    end
    
    subgraph Utils["Utility Functions"]
        SoftUpd["soft_update()"]
        HardUpd["hard_update()"]
    end
    
    Main -->|"calls"| SelectAction
    Main -->|"calls"| UpdateParams
    Main -->|"calls"| Push
    
    SelectAction -->|"forward pass"| Policy
    UpdateParams -->|"samples batch"| Sample
    UpdateParams -->|"gradient updates"| Policy
    UpdateParams -->|"gradient updates"| Critic
    UpdateParams -->|"target sync"| SoftUpd
    
    SoftUpd -->|"updates"| CriticTarget
    HardUpd -->|"initializes"| CriticTarget
    
    SaveCkpt -.persists.-> Policy
    SaveCkpt -.persists.-> Critic
    SaveCkpt -.persists.-> CriticTarget
    LoadCkpt -.restores.-> Policy
    LoadCkpt -.restores.-> Critic
    LoadCkpt -.restores.-> CriticTarget
    
    SaveBuf -.persists.-> Buffer
```

**Sources:** [sac.py:1-139](), [model.py:1-153](), [replay_memory.py:1-44](), [utils.py:1-29]()

---

# Page: License and Contributing

# License and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [main.py](main.py)

</details>



This document describes the licensing terms for the PyTorch Soft Actor-Critic implementation and provides information about the repository's maintenance status and guidelines for extending the codebase.

## Purpose and Scope

This page covers:
- The MIT License terms governing this codebase
- The repository's archived and unmaintained status
- Guidelines for forking and extending the implementation

For information about setting up a development environment, see [Development Environment](#9.2). For testing infrastructure, see [Test Infrastructure](#9.1).

---

## Repository Status

The repository is **archived and unmaintained** as explicitly stated in the README. This has important implications for users and potential contributors.

```mermaid
graph TD
    Repo["pytorch-soft-actor-critic<br/>Repository"]
    Status["ARCHIVED<br/>Unmaintained"]
    Implications["Implications"]
    
    Repo --> Status
    Status --> Implications
    
    NoIssues["No issue tracking"]
    NoPRs["No pull request reviews"]
    NoDeps["No dependency updates"]
    NoSecurity["No security patches"]
    ReadOnly["Read-only reference"]
    
    Implications --> NoIssues
    Implications --> NoPRs
    Implications --> NoDeps
    Implications --> NoSecurity
    Implications --> ReadOnly
    
    Alternatives["User Options"]
    Fork["Fork repository"]
    Reference["Use as reference"]
    Adapt["Adapt for own projects"]
    
    Status --> Alternatives
    Alternatives --> Fork
    Alternatives --> Reference
    Alternatives --> Adapt
```

**Archived Repository Implications**

| Aspect | Status | Details |
|--------|--------|---------|
| Issue Tracking | Disabled | Cannot open new issues |
| Pull Requests | Disabled | Cannot submit PRs |
| Dependency Updates | None | Dependencies remain at 2018 versions |
| Security Patches | None | No security updates will be applied |
| Documentation Updates | None | Documentation frozen as-is |
| Recommended Use | Reference Only | Fork for active development |

Sources: [README.md:1]()

---

## License

The codebase is licensed under the **MIT License**, one of the most permissive open-source licenses. The copyright holder is Pranjal Tandon, with the copyright established in 2018.

### MIT License Terms

The MIT License grants extensive permissions while providing no warranty. The complete license text is located in [LICENSE:1-21]().

```mermaid
graph LR
    subgraph "MIT License Structure"
        License["MIT License"]
        Copyright["Copyright (c) 2018<br/>Pranjal Tandon"]
        
        License --> Copyright
    end
    
    subgraph "Permissions Granted"
        Use["Use"]
        Copy["Copy"]
        Modify["Modify"]
        Merge["Merge"]
        Publish["Publish"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Sell["Sell"]
        
        License --> Use
        License --> Copy
        License --> Modify
        License --> Merge
        License --> Publish
        License --> Distribute
        License --> Sublicense
        License --> Sell
    end
    
    subgraph "Conditions"
        NoticeReq["Copyright notice<br/>must be included"]
        LicenseReq["License text<br/>must be included"]
        
        License --> NoticeReq
        License --> LicenseReq
    end
    
    subgraph "Limitations"
        NoWarranty["NO WARRANTY"]
        NoLiability["NO LIABILITY"]
        
        License --> NoWarranty
        License --> NoLiability
    end
```

**Permission Details**

The MIT License permits anyone to:
- Use the software for any purpose, including commercial applications
- Copy and distribute the software
- Modify the source code
- Merge the code into other projects
- Publish derived works
- Distribute under different terms (sublicense)
- Sell copies of the software

**Mandatory Requirements**

When using, copying, or distributing this software, you **must** include:
1. The copyright notice: `Copyright (c) 2018 Pranjal Tandon`
2. The full MIT License text from [LICENSE:1-21]()

Both the copyright notice and license text must appear in all copies or substantial portions of the software.

**Liability and Warranty Disclaimer**

The software is provided "AS IS" without warranty of any kind. The authors are not liable for any claims, damages, or other liability arising from the software's use. This includes:
- No warranty of merchantability
- No warranty of fitness for particular purpose
- No warranty of non-infringement
- No liability for contract claims
- No liability for tort claims
- No liability for any other claims

Sources: [LICENSE:1-21]()

---

## Covered Files and Components

All source code, documentation, and configuration files in the repository are covered by the MIT License.

```mermaid
graph TB
    subgraph "Licensed Components"
        Source["Source Code Files"]
        Config["Configuration Files"]
        Docs["Documentation"]
        Tests["Test Files"]
    end
    
    subgraph "Core Source Files"
        main["main.py<br/>Training orchestration"]
        sac["sac.py<br/>SAC agent implementation"]
        model["model.py<br/>Neural network models"]
        memory["replay_memory.py<br/>Experience buffer"]
        utils["utils.py<br/>Helper functions"]
    end
    
    subgraph "Configuration"
        pyproject["pyproject.toml<br/>Dependencies & config"]
        poetry["poetry.lock<br/>Version locking"]
        git[".gitignore<br/>VCS exclusions"]
    end
    
    subgraph "Documentation Files"
        readme["README.md<br/>Usage guide"]
        license["LICENSE<br/>MIT License text"]
    end
    
    subgraph "Test Infrastructure"
        conftest["conftest.py<br/>Pytest configuration"]
        testfiles["tests/*.py<br/>Unit & integration tests"]
    end
    
    Source --> main
    Source --> sac
    Source --> model
    Source --> memory
    Source --> utils
    
    Config --> pyproject
    Config --> poetry
    Config --> git
    
    Docs --> readme
    Docs --> license
    
    Tests --> conftest
    Tests --> testfiles
    
    MIT["MIT License<br/>Applies to ALL files"]
    
    Source -.covered by.-> MIT
    Config -.covered by.-> MIT
    Docs -.covered by.-> MIT
    Tests -.covered by.-> MIT
```

**File-Level License Coverage**

| File Category | Files | License Coverage |
|--------------|-------|------------------|
| Core Implementation | `main.py`, `sac.py`, `model.py`, `replay_memory.py`, `utils.py` | Full MIT License |
| Configuration | `pyproject.toml`, `poetry.lock`, `.gitignore` | Full MIT License |
| Documentation | `README.md`, `LICENSE` | Full MIT License |
| Testing | `conftest.py`, `tests/*.py` | Full MIT License |

Sources: [LICENSE:1-21](), [main.py:1-143]()

---

## Forking and Extending

Since the repository is archived, the recommended approach for building upon this work is to **fork the repository** and maintain your own version.

### Forking Workflow

```mermaid
sequenceDiagram
    participant User as "Developer"
    participant GH as "GitHub"
    participant Original as "pranz24/pytorch-soft-actor-critic<br/>(ARCHIVED)"
    participant Fork as "your-username/pytorch-soft-actor-critic<br/>(ACTIVE)"
    participant Local as "Local Clone"
    
    User->>GH: Click "Fork" button
    GH->>Original: Read repository
    GH->>Fork: Create fork
    Note over Fork: Fork is now writable
    
    User->>Fork: git clone your-fork
    Fork->>Local: Clone repository
    
    User->>Local: Make modifications
    Note over Local: Develop new features,<br/>update dependencies,<br/>fix bugs
    
    User->>Local: git commit
    User->>Local: git push origin main
    Local->>Fork: Push changes
    
    Note over Fork: Fork remains independent<br/>Original remains archived
```

**Forking Steps**

1. **Create Fork**: Visit https://github.com/pranz24/pytorch-soft-actor-critic and click "Fork"
2. **Clone Your Fork**:
   ```bash
   git clone https://github.com/YOUR-USERNAME/pytorch-soft-actor-critic.git
   cd pytorch-soft-actor-critic
   ```
3. **Set Up Development Environment**: See [Development Environment](#9.2)
4. **Make Changes**: Modify, extend, or update as needed
5. **Maintain Your Version**: You are responsible for updates, bug fixes, and dependency management

### Common Extension Scenarios

| Scenario | Approach | Key Files to Modify |
|----------|----------|-------------------|
| Add new environments | Extend environment support in `main.py` | [main.py:51]() |
| Implement new policy types | Add policy classes in `model.py` | [model.py]() |
| Modify SAC algorithm | Update algorithm logic in `sac.py` | [sac.py]() |
| Add new evaluation metrics | Extend logging in `main.py` | [main.py:90-95](), [main.py:113-139]() |
| Update dependencies | Modify `pyproject.toml` | `pyproject.toml` |
| Add new network architectures | Create new network classes in `model.py` | [model.py]() |

### Attribution Requirements

When forking or extending this codebase, you **must** maintain attribution to the original author per the MIT License requirements:

1. **Keep the LICENSE file**: Do not remove [LICENSE:1-21]()
2. **Maintain copyright notice**: Keep `Copyright (c) 2018 Pranjal Tandon` in the LICENSE
3. **Add your own copyright**: If making substantial modifications, add your copyright line:
   ```
   Copyright (c) 2018 Pranjal Tandon
   Copyright (c) 2024 Your Name
   ```
4. **Document changes**: Consider adding a CHANGELOG or updating README to note your modifications

Sources: [LICENSE:1-21](), [README.md:1]()

---

## Historical Contributing Guidelines

Although contributions are no longer accepted to the original repository, understanding the original development practices can inform your fork maintenance.

### Development Workflow (Historical Reference)

```mermaid
graph TB
    subgraph "Development Cycle"
        Feature["Develop Feature"]
        Test["Run Tests"]
        Lint["Code Quality"]
        Commit["Commit Changes"]
    end
    
    subgraph "Testing Infrastructure"
        Pytest["pytest<br/>Test runner"]
        Fixtures["conftest.py<br/>Test fixtures"]
        Coverage["Test coverage<br/>reports"]
    end
    
    subgraph "Code Quality Tools"
        Style["Code style<br/>consistency"]
        Types["Type hints<br/>(if added)"]
        Docs["Documentation<br/>updates"]
    end
    
    subgraph "Dependencies"
        Poetry["Poetry<br/>Dependency manager"]
        Lock["poetry.lock<br/>Version pinning"]
        PyProject["pyproject.toml<br/>Configuration"]
    end
    
    Feature --> Test
    Test --> Lint
    Lint --> Commit
    
    Test --> Pytest
    Pytest --> Fixtures
    Fixtures --> Coverage
    
    Lint --> Style
    Lint --> Types
    Lint --> Docs
    
    Poetry --> Lock
    Poetry --> PyProject
    Lock -.ensures.-> Test
```

### Code Style and Standards

The codebase follows standard Python conventions:

| Aspect | Standard | Example Location |
|--------|----------|-----------------|
| Class Names | PascalCase | `SAC`, `ReplayMemory`, `GaussianPolicy` in [sac.py](), [replay_memory.py](), [model.py]() |
| Function Names | snake_case | `select_action`, `update_parameters`, `soft_update` in [sac.py](), [utils.py]() |
| Constants | UPPER_SNAKE_CASE | Not extensively used in this codebase |
| Private Methods | Prefix with `_` | `weights_init_` in [model.py]() |
| Module Imports | Grouped: stdlib, third-party, local | [main.py:1-9]() |

### Testing Practices

The repository includes a test infrastructure that can serve as a template for your fork:

- **Test Framework**: pytest
- **Configuration**: `conftest.py` (pytest fixtures and configuration)
- **Test Location**: `tests/` directory
- **Test Discovery**: `testpaths = ["tests"]` in `pyproject.toml`

See [Test Infrastructure](#9.1) for detailed testing documentation.

### Dependency Management

The project uses Poetry for dependency management:

- **Configuration File**: `pyproject.toml`
- **Lock File**: `poetry.lock`
- **Key Dependencies**: PyTorch, OpenAI Gym, NumPy, TensorBoard

When forking, you may want to update these dependencies to current versions, as the original repository dependencies are from 2018.

Sources: [main.py:1-9](), [README.md:11-15]()

---

## Citing This Work

If you use this implementation in academic research or publications, cite the original papers and consider acknowledging the implementation:

### Papers to Cite

1. **SAC (2018)**: Haarnoja et al., "Soft Actor-Critic: Off-Policy Maximum Entropy Deep Reinforcement Learning with a Stochastic Actor", arXiv:1801.01290
2. **SAC (2019)**: Haarnoja et al., "Soft Actor-Critic Algorithms and Applications", arXiv:1812.05905

### Implementation Attribution

```
Implementation based on: pytorch-soft-actor-critic
Author: Pranjal Tandon
URL: https://github.com/pranz24/pytorch-soft-actor-critic
License: MIT
```

Sources: [README.md:5-9](), [LICENSE:3]()

---

## Summary

| Topic | Key Information |
|-------|-----------------|
| **License Type** | MIT License |
| **Copyright** | Copyright (c) 2018 Pranjal Tandon |
| **Repository Status** | Archived and unmaintained |
| **Contributions** | Not accepted to original repository |
| **Recommended Use** | Fork for active development |
| **Attribution** | Required: Include copyright notice and license |
| **Permissions** | Use, modify, distribute, sublicense, sell |
| **Warranty** | None - provided "AS IS" |
| **Liability** | Authors not liable for any claims |

The MIT License provides maximum flexibility for using, modifying, and extending this codebase. Since the repository is archived, fork the repository to create your own maintained version while preserving the required copyright notices and license terms.

Sources: [LICENSE:1-21](), [README.md:1]()