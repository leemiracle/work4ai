<!-- source: DeepWiki mcp.deepwiki.com · repo mimoralea/gdrl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to the **Grokking Deep Reinforcement Learning (GDRL)** repository, a comprehensive educational codebase that accompanies the Manning book of the same name. The repository contains Jupyter notebooks implementing reinforcement learning algorithms from classical tabular methods through modern deep RL approaches. All code runs in a pre-configured Docker environment with GPU support, eliminating environment setup complexity.

This overview covers the repository's educational structure, Docker-based development environment, notebook organization, and data persistence patterns. For detailed setup instructions, see [Getting Started](#1.1). For architecture details, see [System Architecture](#1.2). For environment-specific documentation, see [Environment Setup](#2).

**Sources**: [README.md:1-26]()

---

## Educational Context

The repository serves as the practical companion to *Grokking Deep Reinforcement Learning*, providing executable implementations of 13 chapters worth of RL algorithms. The educational progression follows a pedagogically sound trajectory:

| Chapter Range | Focus Area | Algorithm Type | Key Implementations |
|--------------|------------|----------------|---------------------|
| Chapters 2-7 | Classical RL | Tabular Methods | Policy/Value Iteration, SARSA, Q-Learning, Eligibility Traces |
| Chapters 8-10 | Deep Value-Based RL | Neural Network Function Approximation | DQN, DDQN, Dueling DQN, PER |
| Chapters 11-12 | Deep Policy-Based RL | Policy Gradients & Actor-Critic | REINFORCE, A3C, DDPG, PPO, SAC |

The repository emphasizes **reproducibility** through containerization and **learning-by-doing** through interactive Jupyter notebooks. Each notebook contains both algorithm implementations and inline analysis of results.

**Sources**: [README.md:20-144]()

---

## Repository Structure

### High-Level Organization

```mermaid
graph TB
    Root["Repository Root<br/>github.com/mimoralea/gdrl"]
    
    Root --> Docker["docker/<br/>Dockerfile, configs"]
    Root --> Notebooks["notebooks/<br/>Jupyter notebooks"]
    Root --> Docs["README.md<br/>LICENSE"]
    
    Notebooks --> Ch02["chapter_02/<br/>chapter-02.ipynb"]
    Notebooks --> Ch03["chapter_03/<br/>chapter-03.ipynb"]
    Notebooks --> Ch04["chapter_04/<br/>chapter-04.ipynb"]
    Notebooks --> Ch05["chapter_05/<br/>chapter-05.ipynb"]
    Notebooks --> Ch06["chapter_06/<br/>chapter-06.ipynb"]
    Notebooks --> Ch07["chapter_07/<br/>chapter-07.ipynb"]
    Notebooks --> Ch08["chapter_08/<br/>chapter-08.ipynb"]
    Notebooks --> Ch09["chapter_09/<br/>chapter-09.ipynb"]
    Notebooks --> Ch10["chapter_10/<br/>chapter-10.ipynb"]
    Notebooks --> Ch11["chapter_11/<br/>chapter-11.ipynb"]
    Notebooks --> Ch12["chapter_12/<br/>chapter-12.ipynb"]
    
    Notebooks --> Results["results/<br/>Experimental outputs"]
    
    Results --> DQN["dqn/<br/>*.npy files"]
    Results --> DDQN["ddqn/<br/>*.npy files"]
    Results --> PER["per/<br/>*.npy files"]
    Results --> DDPG["ddpg/<br/>*.npy files"]
    Results --> Dueling["dueling_ddqn/<br/>*.npy files"]
    
    Ch02 --> EnvDefs["MDP Environments:<br/>BanditWalk, SlipperyWalk<br/>FrozenLake, Gridworld"]
    Ch03 --> Planning["Planning Methods:<br/>policy_evaluation<br/>policy_improvement<br/>value_iteration"]
    Ch06 --> Control["Control Methods:<br/>SARSA, Q-Learning<br/>Double Q-Learning"]
    Ch09 --> DQNImpl["DQN Implementations:<br/>DQN class, ReplayBuffer<br/>EGreedyStrategy"]
    Ch11 --> PolicyGrad["Policy Gradients:<br/>REINFORCE, A3C<br/>Actor-Critic"]
```

**Sources**: [README.md:48-144](), [.gitignore:70-71]()

### Notebook Organization Pattern

Each chapter notebook follows a consistent structure:

1. **Imports and Setup**: Load libraries, define utility functions
2. **Environment Creation**: Configure Gym environments with wrappers
3. **Algorithm Implementation**: Define agent classes, neural networks, training loops
4. **Training Execution**: Run experiments with metric tracking
5. **Results Persistence**: Save metrics as `.npy` files to `results/` directory
6. **Analysis and Visualization**: Load results, generate plots, display agent videos

Notebooks are self-contained but share common utility functions across chapters for consistency.

**Sources**: [README.md:48-144]()

---

## Docker-Based Development Environment

### Container Architecture

The repository uses Docker to provide a reproducible environment with GPU support. The pre-built image `mimoralea/gdrl:v0.14` contains all dependencies pre-installed.

```mermaid
graph TB
    Host["Host Machine<br/>Developer's Computer"]
    
    Host -->|"docker pull"| Registry["Docker Hub<br/>mimoralea/gdrl:v0.14"]
    Host -->|"docker run"| Container["Docker Container<br/>Ubuntu 16.04 + CUDA 10.1"]
    
    Container -->|"starts on port 8888"| Jupyter["Jupyter Server<br/>Password: gdrl"]
    Container -->|"mounts volume"| Mount["-v notebooks/:/mnt/notebooks/"]
    
    Mount -->|"bidirectional sync"| HostNotebooks["Host: notebooks/<br/>Editable workspace"]
    Mount -->|"bidirectional sync"| ContainerNotebooks["Container: /mnt/notebooks/<br/>Execution environment"]
    
    Jupyter -->|"accesses"| ContainerNotebooks
    
    subgraph "Container Runtime Dependencies"
        Container --> PyTorch["PyTorch 1.x + GPU"]
        Container --> Gym["OpenAI Gym<br/>+ atari, box2d"]
        Container --> CustomEnvs["Custom Environments:<br/>gym-bandits<br/>gym-walk<br/>gym-aima"]
        Container --> Scientific["Scientific Stack:<br/>numpy, pandas<br/>matplotlib, seaborn"]
    end
    
    subgraph "GPU Support Optional"
        Host -.->|"nvidia-docker or --gpus all"| CUDA["NVIDIA GPU<br/>CUDA 10.1"]
        CUDA -.->|"enabled in container"| PyTorch
    end
```

**Sources**: [README.md:3-18]()

### Access Method

Users interact with the system through a web browser:

| Component | Value | Description |
|-----------|-------|-------------|
| URL | `http://localhost:8888` | Jupyter server endpoint |
| Password | `gdrl` | Server authentication |
| Mount Point | `$PWD/notebooks/:/mnt/notebooks/` | Volume mapping |
| Port Mapping | `8888:8888` | Host:Container port binding |

The volume mount ensures that all notebook edits and generated results persist on the host filesystem, surviving container restarts.

**Sources**: [README.md:12-18]()

---

## Algorithm Coverage

### Tabular RL Track (Chapters 2-7)

The classical RL portion covers algorithms for finite state and action spaces:

**Planning Methods (Chapter 3)**:
- `policy_evaluation()`: Iterative policy evaluation
- `policy_improvement()`: Policy improvement step
- Policy Iteration and Value Iteration algorithms

**Prediction Methods (Chapter 5)**:
- Monte-Carlo prediction (first-visit and every-visit variants)
- Temporal-Difference learning: TD(0), n-step TD, TD(λ)

**Control Methods (Chapters 6-7)**:
- On-policy: SARSA, SARSA(λ) with replacing/accumulating traces
- Off-policy: Q-Learning, Q(λ), Double Q-Learning
- Model-based: Dyna-Q, Trajectory Sampling

**Sources**: [README.md:59-107]()

### Deep RL Track (Chapters 8-12)

The deep learning portion implements neural network-based algorithms:

```mermaid
graph LR
    subgraph "Value-Based Methods Ch 8-10"
        NFQ["NFQ<br/>Neural Fitted Q"]
        DQN["DQN<br/>Experience Replay<br/>Target Network"]
        DDQN["DDQN<br/>Double Q-Learning"]
        Dueling["Dueling DQN<br/>Value/Advantage<br/>Decomposition"]
        PER["Prioritized<br/>Experience Replay<br/>Importance Sampling"]
        
        NFQ --> DQN
        DQN --> DDQN
        DDQN --> Dueling
        DDQN --> PER
    end
    
    subgraph "Policy-Based Methods Ch 11-12"
        REINFORCE["REINFORCE<br/>Monte-Carlo<br/>Policy Gradient"]
        VPG["VPG<br/>Value Function<br/>Baseline"]
        A3C["A3C<br/>Asynchronous<br/>Actor-Critic"]
        A2C["A2C<br/>Synchronous<br/>Actor-Critic"]
        GAE["GAE<br/>Generalized Advantage<br/>Estimation"]
        
        REINFORCE --> VPG
        VPG --> A3C
        A3C --> A2C
        A2C --> GAE
    end
    
    subgraph "Advanced Methods Ch 12"
        DDPG["DDPG<br/>Deterministic<br/>Policy Gradient"]
        TD3["TD3<br/>Twin Delayed<br/>DDPG"]
        SAC["SAC<br/>Soft Actor-Critic<br/>Entropy Maximization"]
        PPO["PPO<br/>Proximal Policy<br/>Optimization"]
        
        A2C --> DDPG
        DDPG --> TD3
        A2C --> SAC
        A2C --> PPO
    end
```

**Sources**: [README.md:108-141]()

### Neural Network Architectures

Deep RL implementations define several neural network classes:

| Network Class | Purpose | Chapters |
|--------------|---------|----------|
| `FCQ` | Fully-connected Q-network for value-based methods | 8-10 |
| `FCDuelingQ` | Dueling architecture with value/advantage streams | 10 |
| `FCDAP` | Discrete action policy network | 11 |
| `FCDP` | Continuous action policy network | 12 |
| `FCQV` | Critic network for actor-critic methods | 11-12 |

These classes use PyTorch and typically consist of 2-3 fully-connected layers with ReLU activations.

**Sources**: [README.md:108-141]()

---

## Data Flow and Results Persistence

### Training to Analysis Pipeline

```mermaid
graph LR
    subgraph "Training Phase in Notebook"
        Train["Training Loop<br/>n_episodes iterations"]
        Metrics["Metric Collection<br/>rewards, durations<br/>success_rate"]
        
        Train --> Metrics
    end
    
    subgraph "Aggregation"
        Metrics --> Stats["Statistical Summary<br/>max, min, mean"]
    end
    
    subgraph "Persistence results/ directory"
        Stats --> NPY["numpy.save<br/>Algorithm-specific subdirs"]
        
        NPY --> DQNFiles["results/dqn/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> DDQNFiles["results/ddqn/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> PERFiles["results/per/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
        NPY --> DDPGFiles["results/ddpg/<br/>max_rt.npy<br/>mean_sec.npy<br/>min_r.npy"]
    end
    
    subgraph "Analysis Phase in Notebook"
        NPY --> Load["numpy.load"]
        Load --> Viz["Plotting & Comparison<br/>matplotlib/seaborn"]
    end
```

**Sources**: [README.md:1-145]()

### Metric Naming Convention

Results files follow a semantic naming pattern:

| Filename Pattern | Meaning | Description |
|-----------------|---------|-------------|
| `max_rt.npy` | Maximum Return | Best cumulative reward achieved |
| `mean_sec.npy` | Mean Seconds | Average episode duration |
| `min_r.npy` | Minimum Reward | Worst single-step reward |
| `max_r.npy` | Maximum Reward | Best single-step reward |
| `mean_rt.npy` | Mean Return | Average cumulative reward |

The separation of training and analysis phases enables iterative experimentation without re-running expensive training jobs.

**Sources**: [README.md:1-145]()

---

## Key Design Patterns

### Environment Wrapper Pattern

Notebooks use factory functions to create configured environments:

- `get_make_env_fn()`: Returns environment factory with seeding, rendering, and recording configuration
- Custom wrappers: `DiscountedCartPole`, `MCCartPole`, `RenderUint8`
- `Monitor` wrapper: Records episode videos to `video_dir/`

For details, see [Environment Wrappers and Utilities](#6).

**Sources**: [README.md:1-145]()

### Checkpoint and Evaluation Pattern

Agent classes implement common methods:

- `save_checkpoint()`: Persist model weights to `checkpoint_dir/`
- `get_cleaned_checkpoints()`: Manage checkpoint retention
- `evaluate()`: Test agent performance without exploration
- `demo_last()`: Load final checkpoint for visualization
- `demo_progression()`: Show learning progression across checkpoints

For details, see [Model Checkpointing and Evaluation](#7.2).

**Sources**: [README.md:1-145]()

---

## Quick Start Reference

To begin using the repository:

1. **Clone**: `git clone --depth 1 https://github.com/mimoralea/gdrl.git && cd gdrl`
2. **Pull Image**: `docker pull mimoralea/gdrl:v0.14`
3. **Run Container**: 
   - Mac/Linux: `docker run -it --rm -p 8888:8888 -v "$PWD"/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14`
   - Windows: `docker run -it --rm -p 8888:8888 -v %CD%/notebooks/:/mnt/notebooks/ mimoralea/gdrl:v0.14`
   - With GPU: Add `--gpus all` after `--rm`
4. **Access**: Open browser to `http://localhost:8888` with password `gdrl`

For comprehensive setup instructions, see [Getting Started](#1.1).

**Sources**: [README.md:7-18]()

---

## License

The repository is distributed under the BSD 3-Clause License, permitting modification and redistribution with attribution.

**Sources**: [LICENSE:1-30]()

---

