<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/figs/qr.png](docs/figs/qr.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/rl_environments.rst](docs/source/rl_environments.rst)
- [entry/cityflow_config/cityflow_grid_ppo_default_config.py](entry/cityflow_config/cityflow_grid_ppo_default_config.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to DI-smartcross, an open-source Decision Intelligence platform for traffic signal control using Reinforcement Learning. It covers the platform's purpose, core architecture, key components, and capabilities.

For detailed installation instructions, see [Installation](#1.1). For hands-on tutorials, see [Quick Start](#1.2). For architectural deep-dives, see [Architecture Overview](#1.3).

---

## What is DI-smartcross?

**DI-smartcross** is a comprehensive platform for training and evaluating Reinforcement Learning (RL) agents to control traffic signals at road intersections. It addresses the challenge of optimizing traffic flow by learning intelligent signal control policies that minimize congestion, waiting times, and travel delays.

The platform integrates three main technologies:

- **DI-engine**: A general-purpose RL framework providing policy implementations, training loops, and parallel execution
- **Traffic Simulators**: SUMO and CityFlow for realistic traffic flow simulation
- **RL Environment Wrappers**: Standardized interfaces (`SumoEnv`, `CityflowEnv`) that connect simulators to RL agents

Sources: [README.md:19-33](), [docs/source/index.rst:28-35]()

---

## Problem Domain: Traffic Signal Control

Urban traffic congestion is a critical problem affecting travel time, fuel consumption, and air quality. Traditional traffic signal control relies on fixed-time schedules or simple adaptive rules. DI-smartcross enables data-driven optimization through RL, where agents learn policies by:

1. **Observing** traffic states (vehicle counts, queue lengths, waiting times)
2. **Taking actions** (switching signal phases)
3. **Receiving rewards** (based on traffic flow metrics)
4. **Learning** optimal control strategies through repeated interaction

The platform supports both **single-agent** control (one centralized controller) and **multi-agent** control (distributed agents for each intersection).

Sources: [README.md:19-33](), [docs/source/rl_environments.rst:1-7]()

---

## Platform Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        SumoTrain["sumo_train<br/>(entry/sumo_train)"]
        SumoEval["sumo_eval<br/>(entry/sumo_eval)"]
        CFTrain["cityflow_train<br/>(entry/cityflow_train)"]
        CFEval["cityflow_eval<br/>(entry/cityflow_eval)"]
    end
    
    subgraph "Environment Layer"
        SumoEnv["SumoEnv<br/>(smartcross/envs/sumo_env.py)"]
        CityFlowEnv["CityflowEnv<br/>(smartcross/envs/cityflow_env.py)"]
        Crossing["Crossing<br/>(smartcross/envs/crossing.py)"]
    end
    
    subgraph "Environment Components"
        ObsSystem["Observation System<br/>(smartcross/envs/obs/)"]
        ActionSystem["Action System<br/>(smartcross/envs/action/)"]
        RewardSystem["Reward System<br/>(smartcross/envs/reward/)"]
    end
    
    subgraph "External Simulators"
        SUMO["SUMO<br/>(traci interface)"]
        CityFlow["CityFlow<br/>(cityflow.Engine)"]
    end
    
    subgraph "RL Framework"
        DIEngine["DI-engine<br/>(di-engine package)"]
        Policies["Policies<br/>(DQN, PPO, Rainbow)"]
        BaselinePolicies["Baseline Policies<br/>(smartcross/policy/)"]
    end
    
    SumoTrain --> DIEngine
    SumoEval --> DIEngine
    CFTrain --> DIEngine
    CFEval --> DIEngine
    
    DIEngine --> Policies
    DIEngine --> BaselinePolicies
    
    Policies --> SumoEnv
    Policies --> CityFlowEnv
    BaselinePolicies --> SumoEnv
    BaselinePolicies --> CityFlowEnv
    
    SumoEnv --> ObsSystem
    SumoEnv --> ActionSystem
    SumoEnv --> RewardSystem
    SumoEnv --> Crossing
    SumoEnv --> SUMO
    
    CityFlowEnv --> ObsSystem
    CityFlowEnv --> ActionSystem
    CityFlowEnv --> RewardSystem
    CityFlowEnv --> CityFlow
```

**Figure 1: DI-smartcross Platform Architecture with Code Entities**

The platform follows a layered architecture:

1. **Entry Points**: CLI scripts (`sumo_train`, `sumo_eval`, `cityflow_train`, `cityflow_eval`) that orchestrate training and evaluation
2. **Environment Layer**: Gym-compatible wrappers (`SumoEnv`, `CityflowEnv`) providing standardized RL interfaces
3. **Environment Components**: Modular subsystems for observations, actions, and rewards
4. **External Simulators**: SUMO and CityFlow traffic simulation engines
5. **RL Framework**: DI-engine with policy implementations and training infrastructure

Sources: [README.md:101-153](), [setup.py:40-44](), [smartcross/__init__.py]()

---

## Key Components

### Environment Wrappers

The platform provides two main environment classes:

| Environment | File Path | Simulator | Key Features |
|------------|-----------|-----------|--------------|
| `SumoEnv` | `smartcross/envs/sumo_env.py` | SUMO | Real-world road networks, detailed vehicle dynamics, TraCI interface |
| `CityflowEnv` | `smartcross/envs/cityflow_env.py` | CityFlow | High-performance simulation, JSON configuration, grid networks |

Both environments implement the OpenAI Gym interface with `reset()`, `step()`, and space definitions.

Sources: [smartcross/envs/sumo_env.py](), [smartcross/envs/cityflow_env.py]()

### Traffic Light Management

The `Crossing` class (`smartcross/envs/crossing.py`) represents individual traffic light intersections and tracks:
- Current signal phase
- Vehicle counts and queues per lane
- Waiting times and delays
- Traffic pressure metrics

Sources: [smartcross/envs/crossing.py]()

### Modular Component System

Observations, actions, and rewards are implemented as pluggable components:

- **Observations** (`smartcross/envs/obs/`): Phase vectors, lane occupancy, queue lengths, traffic volume
- **Actions** (`smartcross/envs/action/`): Phase changes with yellow transition handling
- **Rewards** (`smartcross/envs/reward/`): Queue length, wait time, delay time, pressure

Sources: [smartcross/envs/obs/](), [smartcross/envs/action/](), [smartcross/envs/reward/]()

### Policy Implementations

```mermaid
graph LR
    subgraph "RL Policies"
        DQN["DQN<br/>(DI-engine)"]
        PPO["PPO<br/>(DI-engine)"]
        Rainbow["Rainbow<br/>(DI-engine)"]
        MDPPO["Multi-Discrete PPO<br/>(dizoo.common.policy.md_ppo)"]
    end
    
    subgraph "Baseline Policies"
        Random["RandomPolicy<br/>(smartcross/policy/default_policy.py)"]
        Fixed["FixedPolicy<br/>(smartcross/policy/default_policy.py)"]
    end
    
    subgraph "Environment Interface"
        Env["SumoEnv / CityflowEnv"]
    end
    
    DQN --> Env
    PPO --> Env
    Rainbow --> Env
    MDPPO --> Env
    Random --> Env
    Fixed --> Env
```

**Figure 2: Policy Architecture and Entry Points**

The platform supports:
- **RL Policies**: DQN, PPO, Rainbow (via DI-engine)
- **Multi-Discrete Action Spaces**: Separate action selection per intersection
- **Baseline Policies**: Random and fixed-time control for benchmarking

Sources: [smartcross/policy/default_policy.py](), [entry/cityflow_config/cityflow_grid_ppo_default_config.py:88-90]()

---

## Supported Environments

DI-smartcross provides pre-configured road networks:

### SUMO Environments

| Environment | Config File | Description | Crossings |
|------------|-------------|-------------|-----------|
| **WJ3** | `sumo_wj3_default_config.yaml` | Real Beijing Wangjing 3-intersection network | 3 |
| **Arterial7** | `sumo_arterial7_default_config.yaml` | Synthetic 7-crossing arterial with dynamic flows | 7 |

Configuration files located in `smartcross/envs/`.

Sources: [smartcross/envs/sumo_wj3_default_config.yaml](), [smartcross/envs/sumo_arterial7_default_config.yaml]()

### CityFlow Environments

| Environment | Config File | Description | Crossings |
|------------|-------------|-------------|-----------|
| **Grid 2x3** | `cityflow_grid_config.json` | Synthetic 2x3 grid network | 6 |

Configuration files located in `smartcross/envs/cityflow_grid/`.

Sources: [smartcross/envs/cityflow_grid/]()

For detailed environment specifications, see:
- WJ3: [WJ3 Environment](#2.1.2)
- Arterial7: [Arterial 7 Environment](#2.1.3)  
- Grid: [Grid Environment](#2.2.2)

---

## Core Features

### 1. Single-Agent and Multi-Agent Support

DI-smartcross enables **one-step configuration** to switch between modes:
- **Single-Agent**: Centralized controller managing all intersections
- **Multi-Agent**: Distributed agents (one per intersection) with independent policies

Multi-agent mode is activated by setting `multi_agent=True` in policy config and `use_centralized_obs=False` in environment config.

Sources: [docs/source/rl_environments.rst:68-74]()

### 2. Customizable Components

All three core components are fully customizable:

- **Observations**: Configure `obs_type` to select features (phase, queue length, lane occupancy, traffic volume)
- **Actions**: Multi-discrete action space (one action per intersection)
- **Rewards**: Select reward metric (`queue_len`, `wait_time`, `delay_time`, `pressure`)

See [Configuration](#5) for detailed parameter descriptions.

Sources: [docs/source/rl_environments.rst:44-66]()

### 3. Parallel Training

DI-smartcross leverages DI-engine's parallel execution:
- **Multi-Environment Parallel**: Multiple simulator instances for data collection (e.g., 15 collector environments)
- **Actor-Learner Asynchronous**: Separate data collection and policy update processes
- **Subprocess Management**: Robust environment lifecycle with retry mechanisms

Sources: [entry/cityflow_config/cityflow_grid_ppo_default_config.py:5-22]()

### 4. Real and Synthetic Networks

The platform supports:
- **Real Road Networks**: Beijing Wangjing (WJ3) with actual intersection geometry
- **Synthetic Networks**: Arterial and grid topologies for controlled experiments
- **Arterial Topologies**: Linear sequences of intersections
- **Grid Topologies**: 2D grids with complex routing

Sources: [README.md:30](), [docs/source/rl_environments.rst:120-129]()

---

## Training and Evaluation Workflow

```mermaid
graph LR
    Config["Configuration<br/>YAML/JSON + Python"]
    Train["Training Entry Point<br/>sumo_train / cityflow_train"]
    Collector["Collector<br/>(15 parallel envs)"]
    ReplayBuffer["Replay Buffer<br/>(off-policy)"]
    Learner["Learner<br/>(policy updates)"]
    Evaluator["Evaluator<br/>(1 env)"]
    Checkpoint["Checkpoint<br/>(saved model)"]
    Eval["Evaluation Entry Point<br/>sumo_eval / cityflow_eval"]
    
    Config --> Train
    Train --> Collector
    Collector --> ReplayBuffer
    ReplayBuffer --> Learner
    Learner --> Evaluator
    Learner --> Checkpoint
    Config --> Eval
    Checkpoint --> Eval
```

**Figure 3: Training and Evaluation Pipeline**

The typical workflow:
1. **Configure**: Define environment settings (YAML/JSON) and policy parameters (Python)
2. **Train**: Run `sumo_train` or `cityflow_train` with configuration files
3. **Collect**: Parallel environments gather experience
4. **Learn**: Policy updates from replay buffer or on-policy batches
5. **Evaluate**: Periodic performance assessment
6. **Save**: Checkpoints for later evaluation
7. **Evaluate**: Run `sumo_eval` or `cityflow_eval` with trained policies

Sources: [README.md:69-99]()

---

## Installation Requirements

DI-smartcross requires:
- **Python**: 3.6, 3.7, or 3.8
- **SUMO**: >= 1.6.0 (optional, for SUMO environments)
- **CityFlow**: Latest from source (optional, for CityFlow environments)
- **DI-engine**: >= 0.3 (automatically installed)
- **PyTorch**: >= 1.4, <= 1.8

Installation via pip:
```bash
pip install -e . --user
```

For complete installation instructions, see [Installation](#1.1).

Sources: [README.md:45-58](), [setup.py:46-53]()

---

## Use Cases

DI-smartcross is designed for:

1. **Traffic Signal Control Research**: Experiment with novel RL algorithms for signal optimization
2. **Smart City Applications**: Deploy learned policies for real-world traffic management
3. **Comparative Studies**: Benchmark different RL approaches against baseline methods
4. **Multi-Agent Systems Research**: Study coordination and communication in distributed control
5. **Sim-to-Real Transfer**: Train in simulation before deploying to physical infrastructure

---

## Quick Start Example

Training a DQN agent on SUMO WJ3 environment:

```bash
sumo_train -e smartcross/envs/sumo_wj3_default_config.yaml \
           -d entry/config/sumo_wj3_dqn_default_config.py
```

Evaluating a random policy on CityFlow grid:

```bash
cityflow_eval -e smartcross/envs/cityflow_grid/cityflow_auto_grid_config.json \
              -d entry/cityflow_config/cityflow_eval_default_config.py \
              -p random
```

For more examples and detailed tutorials, see [Quick Start](#1.2).

Sources: [README.md:69-96]()

---

## Project Structure

```
DI-smartcross/
├── smartcross/              # Core package
│   ├── envs/               # Environment implementations
│   │   ├── sumo_env.py     # SUMO wrapper
│   │   ├── cityflow_env.py # CityFlow wrapper
│   │   ├── crossing.py     # Traffic light class
│   │   ├── obs/           # Observation modules
│   │   ├── action/        # Action modules
│   │   └── reward/        # Reward modules
│   ├── policy/            # Baseline policies
│   └── utils/             # Utilities
├── entry/                 # Entry point scripts
│   ├── sumo_train
│   ├── sumo_eval
│   ├── cityflow_train
│   └── cityflow_eval
└── docs/                  # Documentation
```

For detailed project structure, see [Project Structure](#6.1).

Sources: [README.md:101-153]()

---

## License and Citation

DI-smartcross is released under the **Apache 2.0 License**.

To cite DI-smartcross in publications:

```latex
@misc{smartcross,
    title={{DI-smartcross: OpenDILab} Decision Intelligence platform 
           for Traffic Crossing Signal Control},
    author={DI-smartcross Contributors},
    publisher = {GitHub},
    howpublished = {\url{https://github.com/opendilab/DI-smartcross}},
    year={2021},
}
```

Sources: [README.md:163-177]()

---

## Next Steps

- **Installation**: Set up SUMO, CityFlow, and DI-smartcross → [Installation](#1.1)
- **Quick Start**: Run your first training experiment → [Quick Start](#1.2)
- **Architecture**: Understand system design → [Architecture Overview](#1.3)
- **Environments**: Explore available road networks → [Environments](#2)
- **Configuration**: Customize observations, actions, rewards → [Configuration](#5)

---

