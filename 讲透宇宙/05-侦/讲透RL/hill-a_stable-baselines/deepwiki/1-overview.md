<!-- source: DeepWiki mcp.deepwiki.com · repo hill-a/stable-baselines · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/conf.py](docs/conf.py)
- [docs/guide/algos.rst](docs/guide/algos.rst)
- [docs/guide/examples.rst](docs/guide/examples.rst)
- [docs/index.rst](docs/index.rst)
- [docs/misc/changelog.rst](docs/misc/changelog.rst)
- [setup.py](setup.py)
- [stable_baselines/__init__.py](stable_baselines/__init__.py)

</details>



## Purpose and Scope

Stable Baselines is a comprehensive reinforcement learning library that provides improved implementations of state-of-the-art RL algorithms based on OpenAI Baselines. This document covers the high-level architecture and core components of the stable-baselines codebase. For specific algorithm details, see [Core Algorithms](#3). For environment handling specifics, see [Environment Management](#5). For training workflows, see [Training and Monitoring](#6).

The library serves as a production-ready toolkit for reinforcement learning research and applications, emphasizing code quality, documentation, and ease of use with a sklearn-like API interface.

**Note**: This package is in maintenance mode. Users should migrate to Stable-Baselines3 for active development and support.

Sources: [README.md:1-239](), [stable_baselines/__init__.py:32-34](), [setup.py:48-66]()

## High-Level Architecture

The stable-baselines repository follows a modular architecture organized around three primary layers: algorithm implementations, common infrastructure, and development tooling.

```mermaid
graph TB
    subgraph "stable_baselines Package"
        INIT["__init__.py<br/>Algorithm Exports & Version"]
        VERSION["version.txt<br/>2.10.0a0"]
    end
    
    subgraph "Algorithm Layer"
        ONPOLICY["On-Policy Algorithms<br/>A2C, PPO2, TRPO, ACER"]
        OFFPOLICY["Off-Policy Algorithms<br/>DQN, DDPG, SAC, TD3"]
        METALEARNING["Meta-Learning<br/>GAIL, HER"]
    end
    
    subgraph "Infrastructure Layer"
        POLICIES["stable_baselines.common.policies<br/>BasePolicy, MlpPolicy, CnnPolicy"]
        VECENV["stable_baselines.common.vec_env<br/>VecEnv, SubprocVecEnv, DummyVecEnv"]
        UTILS["stable_baselines.common<br/>Monitor, Logger, Evaluation"]
    end
    
    subgraph "Base Classes"
        BASERL["stable_baselines.common.base_class<br/>BaseRLModel"]
        ACTORCRITIC["stable_baselines.common.base_class<br/>ActorCriticRLModel"]
        OFFPOLICYBASE["stable_baselines.common.base_class<br/>OffPolicyRLModel"]
    end
    
    INIT --> ONPOLICY
    INIT --> OFFPOLICY
    INIT --> METALEARNING
    
    ONPOLICY --> BASERL
    OFFPOLICY --> BASERL
    METALEARNING --> BASERL
    
    BASERL --> ACTORCRITIC
    BASERL --> OFFPOLICYBASE
    
    ONPOLICY --> POLICIES
    OFFPOLICY --> POLICIES
    ONPOLICY --> VECENV
    OFFPOLICY --> VECENV
    
    POLICIES --> UTILS
    VECENV --> UTILS
```

Sources: [stable_baselines/__init__.py:1-35](), [setup.py:120-135](), [README.md:159-184]()

## Core Algorithm Implementations

Stable Baselines implements 12 reinforcement learning algorithms organized into distinct categories based on their learning paradigms and architectural requirements.

```mermaid
graph TD
    subgraph "stable_baselines Root"
        A2C_MOD["a2c/<br/>A2C Class"]
        ACER_MOD["acer/<br/>ACER Class"]
        ACKTR_MOD["acktr/<br/>ACKTR Class"]
        DQN_MOD["deepq/<br/>DQN Class"]
        PPO2_MOD["ppo2/<br/>PPO2 Class"]
        SAC_MOD["sac/<br/>SAC Class"]
        TD3_MOD["td3/<br/>TD3 Class"]
        HER_MOD["her/<br/>HER Class"]
    end
    
    subgraph "MPI-Dependent Algorithms"
        DDPG_MOD["ddpg/<br/>DDPG Class"]
        GAIL_MOD["gail/<br/>GAIL Class"]  
        PPO1_MOD["ppo1/<br/>PPO1 Class"]
        TRPO_MOD["trpo_mpi/<br/>TRPO Class"]
    end
    
    subgraph "Algorithm Categories"
        ONPOLICY_ALG["On-Policy<br/>Multi-step TD Learning"]
        OFFPOLICY_ALG["Off-Policy<br/>Replay Buffer Learning"]
        IMITATION_ALG["Imitation Learning<br/>Expert Demonstrations"]
        GOALCOND_ALG["Goal-Conditioned<br/>HER Extension"]
    end
    
    A2C_MOD --> ONPOLICY_ALG
    ACER_MOD --> ONPOLICY_ALG
    ACKTR_MOD --> ONPOLICY_ALG
    PPO1_MOD --> ONPOLICY_ALG
    PPO2_MOD --> ONPOLICY_ALG
    TRPO_MOD --> ONPOLICY_ALG
    
    DQN_MOD --> OFFPOLICY_ALG
    DDPG_MOD --> OFFPOLICY_ALG
    SAC_MOD --> OFFPOLICY_ALG
    TD3_MOD --> OFFPOLICY_ALG
    
    GAIL_MOD --> IMITATION_ALG
    HER_MOD --> GOALCOND_ALG
```

### Algorithm Import Structure

The main package conditionally imports algorithms based on dependency availability:

| Algorithm Category | Import Condition | Code Location |
|-------------------|------------------|---------------|
| Core Algorithms | Always available | [stable_baselines/__init__.py:4-11]() |
| MPI Algorithms | `mpi4py` installed | [stable_baselines/__init__.py:19-23]() |

### Action Space Support Matrix

| Algorithm | Box (Continuous) | Discrete | Multi-Processing |
|-----------|------------------|----------|------------------|
| `A2C` | ✓ | ✓ | ✓ |
| `DDPG` | ✓ | ✗ | ✓ (MPI) |
| `DQN` | ✗ | ✓ | ✗ |
| `PPO2` | ✓ | ✓ | ✓ |
| `SAC` | ✓ | ✗ | ✗ |
| `TD3` | ✓ | ✗ | ✗ |

Sources: [stable_baselines/__init__.py:4-24](), [README.md:161-180](), [docs/guide/algos.rst:15-30]()

## Common Infrastructure Components

The infrastructure layer provides shared functionality across all algorithm implementations through the `stable_baselines.common` module structure.

```mermaid
graph LR
    subgraph "Policy Networks"
        BASEPOLICY["common.policies.BasePolicy<br/>Abstract Policy Interface"]
        FEEDFORWARD["common.policies.FeedForwardPolicy<br/>MLP/CNN Base Implementation"]
        RECURRENT["common.policies.RecurrentActorCriticPolicy<br/>LSTM Policy Base"]
        DDPGPOL["ddpg.policies.DDPGPolicy<br/>Actor-Critic for DDPG"]
        DQNPOL["deepq.policies.DQNPolicy<br/>Q-Network Policy"]
    end
    
    subgraph "Environment Handling"  
        VECENV["common.vec_env.VecEnv<br/>Vectorized Environment Interface"]
        SUBPROC["common.vec_env.SubprocVecEnv<br/>Multi-process Parallel Execution"]
        DUMMY["common.vec_env.DummyVecEnv<br/>Sequential Execution"]
        MONITOR["common.monitor.Monitor<br/>Episode Statistics Wrapper"]
    end
    
    subgraph "Training Infrastructure"
        CALLBACKS["common.callbacks.BaseCallback<br/>Training Event Hooks"]
        LOGGER["common.logger<br/>TensorBoard/CSV/JSON Logging"]
        EVALUATION["common.evaluation.evaluate_policy<br/>Policy Performance Assessment"]
    end
    
    BASEPOLICY --> FEEDFORWARD
    BASEPOLICY --> RECURRENT
    BASEPOLICY --> DDPGPOL
    BASEPOLICY --> DQNPOL
    
    VECENV --> SUBPROC
    VECENV --> DUMMY
    
    MONITOR --> LOGGER
    CALLBACKS --> LOGGER
```

### Key Infrastructure Classes

- **`BaseRLModel`**: Abstract base class providing common interface for all algorithms
- **`VecEnv`**: Vectorized environment abstraction enabling parallel environment execution
- **`Monitor`**: Environment wrapper for episode statistics collection and logging
- **`BaseCallback`**: Extensible callback system for training monitoring and control

Sources: [README.md:241-305](), [docs/guide/vec_envs.rst](), [docs/guide/callbacks.rst]()

## Package Dependencies and Setup

The stable-baselines package requires specific dependency management due to TensorFlow compatibility constraints and optional MPI functionality.

### Core Dependencies

```mermaid
graph TD
    subgraph "Required Dependencies"
        GYM["gym[atari,classic_control]==0.19.0<br/>Environment Interface"]
        TF["tensorflow>=1.8.0,<2.0.0<br/>Deep Learning Framework"]
        SCIPY["scipy<br/>Scientific Computing"]
        NUMPY["numpy<br/>Numerical Operations"]
        OPENCV["opencv-python<br/>Image Processing"]
    end
    
    subgraph "Optional Dependencies"
        MPI4PY["mpi4py<br/>Multi-Processing Interface"]
        PYTEST["pytest + pytest-cov<br/>Testing Framework"]  
        SPHINX["sphinx + sphinx-rtd-theme<br/>Documentation"]
    end
    
    subgraph "Auto-Detection Logic"
        GPU_CHECK["GPU Detection<br/>nvidia-smi command"]
        TF_CHECK["TensorFlow Version Check<br/>>=1.8.0 requirement"]
    end
    
    GYM --> TF
    TF --> GPU_CHECK
    GPU_CHECK --> TF_CHECK
    MPI4PY --> MPI4PY
```

### Installation Configuration

The setup process includes automatic TensorFlow variant selection based on GPU availability:

- **CPU Installation**: `tensorflow>=1.8.0,<2.0.0` 
- **GPU Installation**: `tensorflow-gpu>=1.8.0,<2.0.0` (when NVIDIA GPU detected)
- **MPI Support**: Optional `mpi4py` dependency for distributed algorithms

Sources: [setup.py:16-45](), [setup.py:126-152](), [README.md:68-102]()

---

