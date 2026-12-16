<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Deep RL Zoo project, describing its purpose, architecture, supported algorithms, and key features. It is intended as an entry point for understanding the codebase structure and design philosophy.

For detailed information about specific subsystems, refer to:
- Code organization and directory layout: see [Project Structure](#1.1)
- Complete algorithm listing with descriptions: see [Algorithm Catalog](#1.2)
- Environment preprocessing and wrappers: see [Environment System](#2.1)
- Neural network architectures: see [Neural Network Architectures](#2.2)
- Training loop execution: see [Training Loop System](#2.3)
- Individual algorithm implementations: see [Value-Based Algorithms](#3), [Policy-Based Algorithms](#4), and [Exploration-Enhanced Algorithms](#5)

---

## Purpose and Scope

Deep RL Zoo is an educational and research-focused collection of Deep Reinforcement Learning algorithms implemented in PyTorch. The repository provides reference implementations of approximately 20 RL algorithms spanning four major categories: policy-based methods, value-based methods, distributional Q-learning, and exploration-enhanced algorithms. The codebase is designed to solve Atari games and classic control tasks (CartPole, LunarLander, MountainCar, Acrobot) with a focus on clarity and modularity rather than production optimization.

This overview page introduces the project's architecture, supported algorithms, environment types, and key infrastructure components. For detailed information about specific algorithm implementations, see [Algorithm Catalog](#1.2). For training and evaluation workflows, see [Training and Evaluation](#6).

**Sources**: [README.md:1-111]()

---

## Purpose and Scope

Deep RL Zoo is a PyTorch-based educational repository implementing 20+ deep reinforcement learning algorithms. The project's primary purpose is to provide clear, readable implementations of both foundational and state-of-the-art RL algorithms for research and learning purposes. It is not intended as a production-ready library, but rather as a pedagogical resource and research codebase.

The repository supports three types of environments:
- **Atari games** (image-based observations with discrete actions)
- **Classic control tasks** (CartPole, LunarLander, MountainCar, Acrobot)
- **Continuous control** environments (MuJoCo-style tasks)

The codebase implements algorithms across four main categories: policy-based methods, value-based methods, distributional Q-learning, and exploration-enhanced algorithms. For details on individual algorithms, see [Algorithm Catalog](#1.2). For information about the repository structure, see [Project Structure](#1.1).

**Sources:** [README.md:1-20]()

---

## Purpose and Scope

Deep RL Zoo is an educational and research-oriented collection of Deep Reinforcement Learning algorithms implemented in PyTorch. The project focuses on clarity and modularity rather than production-ready performance optimization. It provides implementations of modern deep RL algorithms spanning four main categories:

1. **Policy-based methods** (REINFORCE, A2C, PPO, IMPALA, SAC)
2. **Value-based methods** (DQN and variants, DRQN, R2D2)
3. **Distributional Q-learning** (C51, Rainbow, QR-DQN, IQN)
4. **Exploration-enhanced algorithms** (PPO-ICM, PPO-RND, NGU, Agent57)

The project is built on PyTorch and supports training agents on three environment types: Atari games (using CNN-based networks), classic control tasks (CartPole, LunarLander, MountainCar, Acrobot), and continuous control environments. The codebase is designed for education and research, emphasizing clarity and modularity over production-level optimization.

For details on the repository structure and code organization, see [Project Structure](#1.1). For a full catalog of implemented algorithms, see [Algorithm Catalog](#1.2). For information about specific algorithm implementations, see the relevant sections: [Value-Based Algorithms](#3), [Policy-Based Algorithms](#4), or [Exploration-Enhanced Algorithms](#5).

Sources: [README.md:1-75]()

---

## Purpose and Design Philosophy

**Deep RL Zoo** is an educational and research-oriented collection of Deep Reinforcement Learning algorithms implemented in PyTorch. The project focuses on clarity, modularity, and studying individual algorithms rather than providing a production-ready library. It is based on DeepMind's DQN Zoo architecture but adapted for PyTorch and extended with state-of-the-art algorithms.

**Key Design Principles:**
- **Algorithm Diversity**: Implements 20+ algorithms spanning policy-based, value-based, distributional, and exploration-enhanced methods
- **Modular Architecture**: Shared infrastructure components (networks, replay buffers, training loops, tracking) used across algorithms
- **Environment Support**: Atari games (CNN-based), classic control tasks (MLP-based), and continuous control (Gaussian policies)
- **Distributed Training**: Advanced algorithms support parallel actor-learner architectures on a single machine
- **Educational Focus**: Code prioritizes clarity and understanding over production optimization

**Sources:** [README.md:1-111]()

---

## System Purpose and Scope

Deep RL Zoo is an educational and research-focused PyTorch implementation of deep reinforcement learning algorithms. The system provides a comprehensive collection of value-based, policy-based, distributional, and exploration-enhanced RL algorithms designed to solve discrete control tasks (Atari games, classic control problems) and continuous control tasks.

The codebase is structured as a modular framework where different algorithms share common infrastructure components (environment preprocessing, neural networks, replay buffers, training loops, monitoring) while implementing algorithm-specific learning logic. The project prioritizes code clarity and educational value over production optimization.

**Key Capabilities:**
- **17 implemented algorithms** spanning policy gradient methods (REINFORCE, A2C, PPO, IMPALA, SAC), value-based methods (DQN and variants), distributional RL (C51, QR-DQN, IQN), and exploration-enhanced methods (PPO-ICM, PPO-RND, NGU, Agent57)
- **Three environment types**: Atari games (image-based), classic control tasks (CartPole, LunarLander, etc.), and continuous control
- **Distributed training** support for advanced algorithms via multiprocessing with actor-learner architectures
- **Modular design** with shared infrastructure for networks, replay buffers, training loops, and monitoring

**Related Pages:**
- For detailed directory layout and file organization, see [Project Structure](#1.1)
- For a complete listing of implemented algorithms, see [Algorithm Catalog](#1.2)
- For environment preprocessing and setup, see [Environment System](#2.1)
- For training workflows and commands, see [Training Workflows](#6.1)

Sources: [README.md:1-262]()

---

## Purpose and Goals

Deep RL Zoo is an educational and research-focused collection of deep reinforcement learning algorithms implemented in PyTorch. The project aims to provide clear, well-documented implementations of modern RL algorithms for solving control tasks ranging from simple problems like CartPole to complex Atari games.

**Key Design Principles:**
- **Educational Focus**: Implementations prioritize clarity and understandability over absolute performance optimization
- **Algorithm Coverage**: Spans policy-based, value-based, distributional, and exploration-enhanced methods
- **Modular Architecture**: Shared infrastructure components (environments, networks, replay buffers, training loops) are reused across algorithms
- **Research-Oriented**: Supports experimentation with hyperparameters, network architectures, and algorithmic variants

**Target Audience:**
- Researchers studying RL algorithm implementations
- Students learning deep RL concepts through code
- Practitioners prototyping new algorithm ideas

**Out of Scope:**
This is not a production-ready library for deploying RL agents. Performance optimization, particularly for multiprocessing components, is secondary to code clarity. Most algorithms are tested primarily on Atari Pong and Breakout rather than the full suite of environments.

Sources: [README.md:104-111]()

---

## Supported Algorithms and Environment Types

The project implements **20+ RL algorithms** across four major categories:

### Algorithm Categories

```mermaid
graph TB
    subgraph "Deep RL Zoo Algorithms"
        PolicyBased["<b>Policy-Based Methods</b><br/>Direct policy optimization"]
        ValueBased["<b>Value-Based Methods</b><br/>Q-learning variants"]
        Distributional["<b>Distributional RL</b><br/>Return distributions"]
        Exploration["<b>Exploration-Enhanced</b><br/>Intrinsic motivation"]
    end
    
    PolicyBased --> |"Algorithms"| PB_Algs["REINFORCE<br/>REINFORCE with Baseline<br/>Actor-Critic<br/>A2C<br/>PPO<br/>IMPALA<br/>SAC"]
    
    ValueBased --> |"Algorithms"| VB_Algs["DQN<br/>Double DQN<br/>Prioritized DQN<br/>DRQN<br/>R2D2"]
    
    Distributional --> |"Algorithms"| Dist_Algs["C51 DQN<br/>Rainbow<br/>QR-DQN<br/>IQN"]
    
    Exploration --> |"Algorithms"| Exp_Algs["PPO-ICM<br/>PPO-RND<br/>NGU<br/>Agent57"]
    
    subgraph "Environment Support"
        Atari["<b>Atari Games</b><br/>84x84 grayscale frames<br/>CNN-based networks"]
        Classic["<b>Classic Control</b><br/>Low-dim state vectors<br/>MLP-based networks<br/>CartPole, LunarLander, MountainCar"]
        Continuous["<b>Continuous Control</b><br/>Continuous action spaces<br/>Gaussian policies"]
    end
    
    PB_Algs -.-> Atari
    PB_Algs -.-> Classic
    PB_Algs -.-> Continuous
    
    VB_Algs -.-> Atari
    VB_Algs -.-> Classic
    
    Dist_Algs -.-> Atari
    Dist_Algs -.-> Classic
    
    Exp_Algs -.-> Atari
```

Sources: [README.md:30-75]()

### Distributed Training Support

Several advanced algorithms support **distributed actor-learner architectures** (marked with `P` in the table below):

| Algorithm | Distributed Training | Recurrent Networks | Intrinsic Motivation |
|-----------|---------------------|-------------------|---------------------|
| A2C | No | No | No |
| PPO | **Yes** | No | No |
| PPO-ICM | **Yes** | No | ICM |
| PPO-RND | **Yes** | No | RND |
| IMPALA | **Yes** | Optional | No |
| R2D2 | **Yes** | LSTM | No |
| NGU | **Yes** | LSTM | RND + Episodic |
| Agent57 | **Yes** | LSTM | RND + Episodic |
| SAC | No | No | No |
| DQN variants | No | No | No |
| Distributional | No | No | No |

Sources: [README.md:72-74]()

---

## System Architecture Overview

The codebase follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "Entry Points Layer"
        RunAtari["run_atari.py<br/>Atari training scripts"]
        RunClassic["run_classic.py<br/>Classic control scripts"]
        EvalAgent["eval_agent.py<br/>Evaluation scripts"]
    end
    
    subgraph "Agent Layer"
        Agent["agent.Agent<br/>step(), reset(), statistics"]
        Actor["agent.Actor<br/>Environment interaction<br/>(distributed only)"]
        Learner["agent.Learner<br/>Network updates<br/>(distributed only)"]
    end
    
    subgraph "Infrastructure Layer"
        MainLoop["main_loop.py<br/>run_single_thread_training_iterations<br/>run_parallel_training_iterations"]
        
        GymEnv["gym_env.py<br/>create_atari_environment<br/>create_classic_environment<br/>create_continuous_environment"]
        
        Networks["networks/<br/>policy.py - Actor-Critic networks<br/>value.py - Q-networks<br/>curiosity.py - RND, ICM"]
        
        Replay["replay.py<br/>UniformReplay<br/>PrioritizedReplay"]
        
        Trackers["trackers.py<br/>EpisodeTracker<br/>StepRateTracker<br/>AgentStatisticsTracker"]
        
        Checkpoint["checkpoint.py<br/>PyTorchCheckpoint"]
    end
    
    subgraph "Loss Computation Layer"
        ValueLearning["value_learning.py<br/>calc_q_learning_loss<br/>calc_double_q_learning_loss<br/>calc_retrace_loss"]
        
        PolicyGradient["policy_gradient.py<br/>calc_policy_gradient_loss<br/>calc_ppo_loss<br/>calc_vtrace_loss"]
    end
    
    RunAtari --> MainLoop
    RunClassic --> MainLoop
    EvalAgent --> GymEnv
    
    MainLoop --> Agent
    MainLoop --> Actor
    MainLoop --> Learner
    
    Agent --> Networks
    Actor --> Networks
    Learner --> Networks
    
    Agent --> GymEnv
    Actor --> GymEnv
    
    Learner --> ValueLearning
    Learner --> PolicyGradient
    Agent --> ValueLearning
    Agent --> PolicyGradient
    
    Agent --> Replay
    Learner --> Replay
    
    MainLoop --> Trackers
    MainLoop --> Checkpoint
    
    Trackers --> TB["TensorBoard<br/>runs/"]
```

Sources: [README.md:76-102]()

### Core Component Responsibilities

**Entry Points** ([deep_rl_zoo/<algorithm>/run_atari.py](), [deep_rl_zoo/<algorithm>/run_classic.py]()):
- Parse command-line arguments
- Configure environment preprocessing
- Instantiate agent with appropriate network architecture
- Invoke training loop from `main_loop.py`

**Agent Layer** ([deep_rl_zoo/<algorithm>/agent.py]()):
- `Agent` class: Unified interface with `step()` and `reset()` methods for single-threaded algorithms
- `Actor` class: Collects experience from environment for distributed algorithms
- `Learner` class: Performs network updates using collected experience

**Training Orchestration** ([deep_rl_zoo/main_loop.py]()):
- `run_single_thread_training_iterations()`: Sequential training for simple algorithms (DQN, A2C)
- `run_parallel_training_iterations()`: Distributed actor-learner coordination using `multiprocessing.Queue` and `Manager.dict()`

**Environment System** ([deep_rl_zoo/gym_env.py]()):
- Applies preprocessing wrappers (frame stacking, resizing, reward clipping)
- Handles environment creation for Atari, classic control, and continuous control
- See [Environment System](#2.1) for details

**Networks** ([deep_rl_zoo/networks/]()):
- `policy.py`: Actor-critic architectures (MLP and CNN variants), Gaussian policies for continuous control
- `value.py`: Q-networks for DQN variants, distributional networks (C51, QR-DQN, IQN), recurrent networks (DRQN, R2D2)
- `curiosity.py`: ICM, RND, and NGU embedding networks for exploration bonuses
- See [Neural Network Architectures](#2.2) for details

**Experience Replay** ([deep_rl_zoo/replay.py]()):
- `UniformReplay`: Random sampling for off-policy algorithms
- `PrioritizedReplay`: TD-error weighted sampling with importance sampling correction
- Efficient state compression for Atari frames

**Monitoring** ([deep_rl_zoo/trackers.py]()):
- `EpisodeTracker`: Episode returns, steps, rooms visited (for exploration)
- `StepRateTracker`: Training throughput (steps/second)
- `AgentStatisticsTracker`: Loss values, learning rate, gradient norms
- Outputs to TensorBoard and CSV files

Sources: [README.md:76-102]()

---

## Training Modes

Deep RL Zoo supports two execution modes depending on algorithm requirements:

### Single-Threaded Training

Used by simpler algorithms that don't require high-throughput data collection:

```mermaid
graph LR
    Main["main function<br/>run_atari.py / run_classic.py"]
    Loop["main_loop.run_single_thread_training_iterations"]
    Agent["agent.Agent"]
    Env["gym.Env<br/>with wrappers"]
    Replay["Replay Buffer<br/>(if off-policy)"]
    
    Main --> Loop
    Loop --> |"env_loop"| Agent
    Agent <--> |"act/observe"| Env
    Agent --> |"store"| Replay
    Agent --> |"sample & learn"| Replay
```

**Flow:**
1. Agent selects action using current policy
2. Environment executes action and returns next state, reward
3. Transition stored in replay buffer (for off-policy) or accumulated (for on-policy)
4. Agent performs learning update
5. Repeat until training complete

**Algorithms using this mode:**
- DQN, Double DQN, Prioritized DQN
- C51, Rainbow, QR-DQN, IQN
- DRQN
- REINFORCE, Actor-Critic, A2C
- SAC

Sources: [README.md:76-102](), [deep_rl_zoo/main_loop.py]()

### Distributed Actor-Learner Training

Advanced algorithms use parallel actors for high-throughput data collection:

```mermaid
graph TB
    subgraph "Main Process"
        Main["main function"]
        Coordinator["main_loop.run_parallel_training_iterations"]
    end
    
    subgraph "Actor Processes"
        Actor1["Actor 1<br/>rank=0"]
        Actor2["Actor 2<br/>rank=1"]
        ActorN["Actor N<br/>rank=N-1"]
        
        Env1["Environment 1"]
        Env2["Environment 2"]
        EnvN["Environment N"]
        
        Net1["Local Network Copy"]
        Net2["Local Network Copy"]
        NetN["Local Network Copy"]
    end
    
    subgraph "Learner Process"
        Learner["Learner Agent"]
        MainNet["Main Network"]
        Optimizer["Optimizer"]
        ReplayBuf["Experience Replay<br/>(optional)"]
    end
    
    subgraph "Inter-Process Communication"
        DataQueue["multiprocessing.Queue<br/>Transitions/Sequences"]
        SharedDict["manager.dict<br/>Network Parameters"]
    end
    
    Main --> Coordinator
    Coordinator --> Actor1
    Coordinator --> Actor2
    Coordinator --> ActorN
    Coordinator --> Learner
    
    Actor1 <--> Env1
    Actor2 <--> Env2
    ActorN <--> EnvN
    
    Actor1 --> Net1
    Actor2 --> Net2
    ActorN --> NetN
    
    Net1 --> |"send transitions"| DataQueue
    Net2 --> |"send transitions"| DataQueue
    NetN --> |"send transitions"| DataQueue
    
    DataQueue --> |"sample batches"| Learner
    Learner --> MainNet
    Learner --> Optimizer
    Learner --> ReplayBuf
    
    MainNet --> |"update params"| SharedDict
    SharedDict -.-> |"sync weights"| Net1
    SharedDict -.-> |"sync weights"| Net2
    SharedDict -.-> |"sync weights"| NetN
```

**Key Components:**

1. **Data Queue** (`multiprocessing.Queue`):
   - Actors push collected transitions/sequences
   - Learner pulls batches for training
   - Bounded size to prevent memory overflow

2. **Shared Dictionary** (`Manager.dict()`):
   - Stores latest network parameters as state_dict
   - Learner updates after optimization steps
   - Actors periodically sync their local networks

3. **Actor Processes**:
   - Each runs independent environment
   - Uses local network copy for action selection
   - Collects experience autonomously
   - Configurable GPU placement (`--actors_on_gpu`)

4. **Learner Process**:
   - Consumes data from queue
   - Performs gradient-based updates
   - Publishes new parameters to shared storage

**Algorithms using this mode:**
- PPO (with `--num_actors > 1`)
- PPO-ICM
- PPO-RND
- IMPALA
- R2D2
- NGU
- Agent57

**Example Command:**
```bash
# 8 parallel actors on CPU
python3 -m deep_rl_zoo.ppo.run_atari --num_actors=8

# 16 actors distributed across all available GPUs
python3 -m deep_rl_zoo.ppo.run_atari --num_actors=16 --actors_on_gpu
```

Sources: [README.md:147-166]()

---

## Key Features and Capabilities

### Environment Preprocessing

All environments pass through standardized preprocessing pipelines:

**Atari Games:**
- Noop reset (random initial delay)
- Frame skipping (4 frames by default)
- Sticky actions (action repeat probability)
- Episodic life (treat life loss as episode end)
- Max-pooling over consecutive frames
- Grayscale conversion and resizing to 84x84
- Frame stacking (4 frames)
- Reward clipping to [-1, 1]

**Classic Control:**
- Observation normalization
- Reward clipping (optional)
- Action space validation

See [Environment System](#2.1) for detailed documentation.

Sources: [README.md:133-136]()

### Monitoring and Logging

The system provides comprehensive training visibility through TensorBoard:

**Tracked Metrics:**

| Category | Metrics | Description |
|----------|---------|-------------|
| `performance(env_steps)` | `episode_return`<br/>`episode_steps`<br/>`num_episodes`<br/>`step_rate(second)` | Episode-level statistics measured over environment steps |
| `agent_statistics(env_steps)` | Loss values<br/>Learning rate<br/>Epsilon<br/>Updates | Training statistics from agents/actors |
| `learner_statistics(learner_steps)` | Loss values<br/>Gradient norms<br/>Q-values | Learner-specific statistics (distributed only) |

**Logging Strategy:**
- Episode-based logging for performance metrics (not step-based for efficiency)
- Separate training and evaluation logs
- Separate actor and learner logs for distributed training
- Maximum 8 actors logged (configurable in [deep_rl_zoo/main_loop.py]())
- Debug screenshots every N episodes (`--debug_screenshots_interval`)

**Usage:**
```bash
# Enable TensorBoard (default)
python3 -m deep_rl_zoo.ppo.run_classic

# Disable TensorBoard
python3 -m deep_rl_zoo.ppo.run_classic --nouse_tensorboard

# Add custom tags for experiment tracking
python3 -m deep_rl_zoo.impala.run_classic --tag=LSTM-LR0.00045

# View logs
tensorboard --logdir=./runs
```

Sources: [README.md:182-230]()

### Model Checkpointing

The `PyTorchCheckpoint` class ([deep_rl_zoo/checkpoint.py]()) handles model persistence:

**Features:**
- Saves network `state_dict`, optimizer state, training steps, episodes
- Automatic checkpoint directory creation
- Load functionality for evaluation and training resumption
- Algorithm-agnostic interface

**Checkpoint File Format:**
```
checkpoints/<ALGORITHM>_<ENVIRONMENT>_<INDEX>.ckpt
```

Example: `checkpoints/PPO_Breakout_0.ckpt`

**Evaluation with Checkpoints:**
```bash
python3 -m deep_rl_zoo.ppo.eval_agent \
  --environment_name=Breakout \
  --load_checkpoint_file=./checkpoints/PPO_Breakout_0.ckpt
```

Sources: [README.md:169-179]()

### Greedy Actors for Evaluation

The [deep_rl_zoo/greedy_actors.py]() module provides deterministic evaluation policies:

| Actor Class | Algorithm Family | Description |
|-------------|-----------------|-------------|
| `EpsilonGreedyActor` | DQN variants | ε-greedy with configurable epsilon (typically 0.001 for eval) |
| `PolicyGreedyActor` | Policy gradient | Samples from policy without exploration noise |
| `RecurrentEpsilonGreedyActor` | DRQN, R2D2 | Maintains hidden states across steps |

Sources: [README.md:97-98]()

---

## Code Organization Patterns

The codebase follows consistent patterns across all algorithm implementations:

### Algorithm Directory Structure

Each algorithm resides in its own directory under `deep_rl_zoo/`:

```
deep_rl_zoo/
├── <algorithm_name>/
│   ├── agent.py              # Agent, Actor, Learner classes
│   ├── run_classic.py        # Classic control training script
│   ├── run_atari.py          # Atari training script
│   └── eval_agent.py         # Evaluation script
```

**Example for PPO:**
```
deep_rl_zoo/ppo/
├── agent.py                   # Actor and Learner classes
├── run_classic.py             # MLP networks for CartPole, LunarLander
├── run_atari.py               # CNN networks for Atari
└── eval_agent.py              # Load checkpoint and evaluate
```

Sources: [README.md:76-102]()

### Agent Interface Contract

All agents implement consistent interfaces:

**Single-Threaded Agents:**
```python
class Agent:
    def reset(self) -> None:
        """Reset agent state for new episode."""
        
    def step(self, timestep) -> Action:
        """Select action and learn from experience."""
        
    @property
    def statistics(self) -> dict:
        """Return training metrics for logging."""
```

**Distributed Agents:**
```python
class Actor:
    def step(self, timestep) -> Action:
        """Select action using local network."""
        
    def reset(self) -> None:
        """Reset for new episode."""
        
    def received_item_from_queue(self, item) -> bool:
        """Handle messages from learner (param updates)."""

class Learner:
    def step(self, transitions) -> None:
        """Perform learning update."""
        
    def received_item_from_queue(self, item) -> bool:
        """Handle messages from actors."""
        
    @property
    def statistics(self) -> dict:
        """Return learner metrics."""
```

Sources: [README.md:79-81]()

### Network Naming Conventions

Networks follow systematic naming patterns in [deep_rl_zoo/networks/]():

**Pattern:** `<Type><InputType><Specialization>Net`

Examples:
- `ActorMlpNet`: Actor network with MLP backbone for vector inputs
- `ActorConvNet`: Actor network with CNN backbone for image inputs
- `DqnMlpNet`: DQN Q-network with MLP
- `R2d2DqnConvNet`: R2D2 Q-network with CNN and LSTM
- `ImpalaActorCriticNet`: IMPALA actor-critic with ResNet blocks
- `RndNet`: Random Network Distillation predictor/target networks

Sources: [README.md:87-90]()

---

## Dependencies and Requirements

### Core Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.10.6 | Runtime environment |
| PyTorch | 2.0.1 | Neural network framework |
| OpenAI Gym | 0.25.2 | Environment interface |
| TensorBoard | 2.13.0 | Visualization and logging |

### Environment-Specific Dependencies

**Atari:**
- `gym[atari]` for Atari 2600 games
- `ale-py` (Arcade Learning Environment)

**Classic Control:**
- Included in base Gym installation
- CartPole, MountainCar, Acrobot, LunarLander

**Continuous Control:**
- Additional dependencies may be required for specific environments

### Installation

See `QUICK_START.md` for setup instructions.

Sources: [README.md:22-28]()

---

## Usage Examples

### Training on Classic Control

```bash
# DQN on CartPole
python3 -m deep_rl_zoo.dqn.run_classic --environment_name=CartPole-v1

# PPO on LunarLander with 8 parallel actors
python3 -m deep_rl_zoo.ppo.run_classic \
  --environment_name=LunarLander-v2 \
  --num_actors=8

# SAC on continuous control
python3 -m deep_rl_zoo.sac.run_continuous --environment_name=Pendulum-v1
```

Sources: [README.md:117-131]()

### Training on Atari

```bash
# DQN on Pong
python3 -m deep_rl_zoo.dqn.run_atari --environment_name=Pong

# Agent57 on Breakout with distributed training
python3 -m deep_rl_zoo.agent57.run_atari \
  --environment_name=Breakout \
  --num_actors=16 \
  --actors_on_gpu

# PPO-RND on MontezumaRevenge (hard exploration)
python3 -m deep_rl_zoo.ppo_rnd.run_atari \
  --environment_name=MontezumaRevenge \
  --num_actors=8 \
  --debug_screenshots_interval=100
```

Sources: [README.md:133-145](), [README.md:224-228]()

### Evaluation

```bash
# Evaluate trained PPO agent on Breakout
python3 -m deep_rl_zoo.ppo.eval_agent \
  --environment_name=Breakout \
  --load_checkpoint_file=./checkpoints/PPO_Breakout_0.ckpt

# Evaluation records video to recordings/ by default
```

Sources: [README.md:169-179]()

---

## Algorithm Selection Guide

Choose an algorithm based on problem characteristics:

### Decision Tree

```mermaid
graph TD
    Start["Select Algorithm"]
    
    ActionType{"Action Space?"}
    Start --> ActionType
    
    ActionType -->|Discrete| Discrete["Discrete Actions"]
    ActionType -->|Continuous| Continuous["Use PPO or SAC"]
    
    Discrete --> Exploration{"Hard Exploration?"}
    
    Exploration -->|Yes| HardExplore["PPO-RND<br/>PPO-ICM<br/>NGU<br/>Agent57"]
    
    Exploration -->|No| Recurrent{"Need Recurrence?"}
    
    Recurrent -->|Yes| UseRecurrent["DRQN<br/>R2D2<br/>IMPALA with LSTM"]
    
    Recurrent -->|No| DataEfficiency{"Data Efficiency?"}
    
    DataEfficiency -->|Important| ValueBased["DQN<br/>Double DQN<br/>Prioritized DQN<br/>Distributional variants"]
    
    DataEfficiency -->|Less Important| PolicyBased["PPO<br/>IMPALA<br/>A2C"]
```

### Recommendations by Problem Type

| Problem Type | Recommended Algorithms | Rationale |
|--------------|----------------------|-----------|
| Simple discrete control (CartPole) | DQN, A2C, PPO | Fast convergence, low computational cost |
| Hard exploration (MontezumaRevenge) | Agent57, NGU, PPO-RND | Intrinsic motivation handles sparse rewards |
| Partial observability | R2D2, DRQN, IMPALA+LSTM | Recurrent networks maintain memory |
| Sample efficiency critical | Prioritized DQN, Rainbow | Off-policy learning reuses experience |
| Continuous control | PPO, SAC | Gaussian policies for continuous actions |
| Distributed training available | PPO, IMPALA, R2D2, NGU, Agent57 | Parallelization improves throughput |

Sources: [README.md:30-75]()

---

## Limitations and Constraints

### Documented Limitations

1. **Educational Focus**: Implementations prioritize clarity over production performance. Multiprocessing code is not fully optimized.

2. **Limited Testing**: Most algorithms tested primarily on Pong and Breakout. Training typically stops after initial progress rather than full convergence.

3. **Episodic Environments Only**: Most agents require episodic tasks with discrete actions (except PPO and SAC which support continuous control).

4. **Hyperparameters Not Fine-Tuned**: Default hyperparameters may not be optimal for all environments. Some parameters adjusted for low-budget setups rather than strict paper replication.

5. **Single Machine Only**: Distributed training supports multiple processes on one machine, not multi-node clusters.

6. **Sparse Reward Challenge**: Standard algorithms (DQN, A2C) struggle with sparse reward environments like MountainCar. Use exploration-enhanced variants (PPO-RND, NGU) for these cases.

Sources: [README.md:104-111](), [README.md:119-121]()

### Environment-Specific Constraints

**Atari:**
- Image frames not scaled before storage in replay buffer (to reduce memory, scaling happens in `forward()` pass)
- Environment name shortcuts: omit 'NoFrameskip' and version suffix (handled automatically by `create_atari_environment()`)

**Classic Control:**
- Default environment list: CartPole-v1, LunarLander-v2, MountainCar-v0, Acrobot-v1
- MountainCar requires exploration-enhanced algorithms

Sources: [README.md:119-136]()

---

## Project Lineage and Acknowledgments

Deep RL Zoo builds upon foundational work from DeepMind and the broader RL community:

**Primary Inspirations:**
- [DeepMind DQN Zoo](https://github.com/deepmind/dqn_zoo): Project structure and design patterns
- [DeepMind RLax](https://github.com/deepmind/rlax): Loss computation algorithms (Retrace, V-trace)

**Additional References:**
- [Stable Baselines3](https://github.com/DLR-RM/stable-baselines3): PPO implementation details
- [OpenAI Spinning Up](https://github.com/openai/spinningup): Educational approach to RL
- [SEED RL](https://github.com/google-research/seed_rl): Distributed training architectures
- [TorchBeast](https://github.com/facebookresearch/torchbeast): IMPALA implementation patterns

**Adaptation:** The codebase adapts DQN Zoo's structure from JAX/TensorFlow to PyTorch, adding modern algorithms (PPO, RND, R2D2, Agent57) and distributed training support.

Sources: [README.md:233-244]()

---

## Next Steps

To learn more about specific subsystems:

- **[Project Structure](#1.1)**: Detailed directory layout and file organization
- **[Algorithm Catalog](#1.2)**: Complete algorithm descriptions with paper references
- **[Core Infrastructure](#2)**: Environment system, network architectures, training loops
- **[Training Workflows](#6.1)**: Command-line usage, hyperparameter configuration
- **[Distributed Training Architecture](#7.1)**: Actor-learner patterns and multiprocessing details

For hands-on usage, refer to `QUICK_START.md` for installation and basic training examples.

Sources: [README.md:113-115]()

---

