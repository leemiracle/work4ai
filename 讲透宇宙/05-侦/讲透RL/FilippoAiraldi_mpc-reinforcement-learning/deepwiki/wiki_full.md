# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)
- [src/mpcrl/__init__.py](src/mpcrl/__init__.py)
- [src/mpcrl/wrappers/agents/__init__.py](src/mpcrl/wrappers/agents/__init__.py)
- [src/mpcrl/wrappers/envs/__init__.py](src/mpcrl/wrappers/envs/__init__.py)

</details>



This document provides a high-level introduction to the `mpcrl` library, explaining its purpose, core concepts, and system architecture. For detailed information about specific components, see [Core Concepts](#2), [Agents](#3), [MPC Integration](#4), [Optimization](#5), [Utilities](#6), and [Wrappers](#7). For practical usage examples, see [Examples](#8).

## Purpose and Scope

The `mpcrl` library implements **Model Predictive Control-based Reinforcement Learning** (MPC-RL), a framework that combines Model Predictive Control with Reinforcement Learning for data-driven optimal control. The library provides agents that use parameterized MPC controllers as both policy providers and function approximators, learning optimal parameter values through interaction with environments.

## What is MPC-RL

MPC-RL merges two control methodologies:

- **Model Predictive Control (MPC)**: Uses a prediction model to forecast system behavior and compute optimal actions by solving optimization problems at each time step
- **Reinforcement Learning (RL)**: Learns optimal behavior through trial-and-error interaction with environments

In MPC-RL, a parameterized MPC controller serves dual roles:
1. **Policy Provider**: Generates actions given current states
2. **Function Approximator**: Provides state value functions `V(s)` and action value functions `Q(s,a)` through its optimization structure

The RL algorithm continuously updates the MPC parameters (objective weights, model matrices, constraints) to improve performance based on observed rewards and costs.

**MPC-RL Framework Conceptual Flow**

```mermaid
graph TB
    Environment["Environment<br/>(Gymnasium.Env)"]
    MPC["Parameterized MPC<br/>Controller"]
    RLAlgorithm["RL Algorithm<br/>(Q-learning, DPG)"]
    
    Environment -->|"state s_k"| MPC
    MPC -->|"action a_k"| Environment
    Environment -->|"reward r_k"| RLAlgorithm
    MPC -->|"V(s), Q(s,a)"| RLAlgorithm
    RLAlgorithm -->|"parameter updates θ"| MPC
    
    subgraph "MPC Dual Role"
        MPC -->|"Policy"| PolicyRole["π(s) → a"]
        MPC -->|"Value Functions"| ValueRole["V(s), Q(s,a)"]
    end
```

Sources: [README.md:27-56](), [docs/index.rst:15-38](), [src/mpcrl/__init__.py:1-4]()

## Library Architecture

The `mpcrl` library implements this framework through several interconnected systems:

**Core System Architecture**

```mermaid
graph TB
    subgraph "Agent Layer"
        LstdQLearningAgent["LstdQLearningAgent"]
        LstdDpgAgent["LstdDpgAgent"] 
        GlobOptLearningAgent["GlobOptLearningAgent"]
    end
    
    subgraph "Core Components"
        LearnableParametersDict["LearnableParametersDict"]
        ExperienceReplay["ExperienceReplay"]
        UpdateStrategy["UpdateStrategy"]
        WarmStartStrategy["WarmStartStrategy"]
    end
    
    subgraph "Exploration System"
        ExplorationStrategy["ExplorationStrategy"]
        EpsilonGreedyExploration["EpsilonGreedyExploration"]
        OrnsteinUhlenbeckExploration["OrnsteinUhlenbeckExploration"]
    end
    
    subgraph "Optimization System"
        GradientBasedOptimizer["GradientBasedOptimizer"]
        Adam["Adam"]
        NewtonMethod["NewtonMethod"]
        GradientDescent["GradientDescent"]
    end
    
    subgraph "MPC Integration"
        MpcController["csnlp.wrappers.Mpc<br/>(External)"]
        CasADiSolver["CasADi/IPOPT<br/>(External)"]
    end
    
    subgraph "Environment Integration"
        GymnasiumEnv["gymnasium.Env<br/>(External)"]
        MonitorEpisodes["MonitorEpisodes"]
        MonitorInfos["MonitorInfos"]
    end
    
    LstdQLearningAgent --> LearnableParametersDict
    LstdQLearningAgent --> ExperienceReplay
    LstdQLearningAgent --> UpdateStrategy
    LstdQLearningAgent --> ExplorationStrategy
    LstdQLearningAgent --> GradientBasedOptimizer
    LstdQLearningAgent --> MpcController
    
    LstdDpgAgent --> LearnableParametersDict
    LstdDpgAgent --> ExperienceReplay
    LstdDpgAgent --> ExplorationStrategy
    LstdDpgAgent --> GradientBasedOptimizer
    LstdDpgAgent --> MpcController
    
    GlobOptLearningAgent --> LearnableParametersDict
    GlobOptLearningAgent --> MpcController
    
    MpcController --> WarmStartStrategy
    MpcController --> CasADiSolver
    
    GradientBasedOptimizer --> Adam
    GradientBasedOptimizer --> NewtonMethod
    GradientBasedOptimizer --> GradientDescent
    
    GymnasiumEnv --> MonitorEpisodes
    GymnasiumEnv --> MonitorInfos
```

Sources: [src/mpcrl/__init__.py:29-50](), [src/mpcrl/__init__.py:52-65]()

## Core Training Loop

The MPC-RL training process follows this sequence:

**Training Loop Sequence**

```mermaid
sequenceDiagram
    participant Env as "gymnasium.Env"
    participant Agent as "LstdQLearningAgent<br/>LstdDpgAgent"
    participant MPC as "csnlp.wrappers.Mpc"
    participant Optimizer as "GradientBasedOptimizer"
    participant Experience as "ExperienceReplay"
    
    Note over Env,Experience: Training Episode
    
    loop "Training Steps"
        Env->>Agent: "reset() → initial_state"
        
        loop "Episode Steps"
            Agent->>MPC: "state_value(state)"
            MPC->>Agent: "action, V(s)"
            Agent->>Env: "step(action)"
            Env->>Agent: "next_state, reward, done"
            
            Agent->>MPC: "action_value(state, action)"
            MPC->>Agent: "Q(s,a)"
            Agent->>Agent: "compute TD error"
            Agent->>Experience: "store(transition, gradients)"
            
            Agent->>Agent: "check update_strategy.can_update()"
            alt "Update Required"
                Agent->>Experience: "sample() → batch"
                Agent->>Agent: "compute parameter gradients"
                Agent->>Optimizer: "update(gradients)"
                Optimizer->>Agent: "updated parameters θ"
                Agent->>MPC: "update parameters θ"
            end
        end
    end
```

Sources: [README.md:222-274]()

## Key Components Summary

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Agents** | Implement RL algorithms using MPC as function approximation | `LstdQLearningAgent`, `LstdDpgAgent`, `GlobOptLearningAgent` |
| **Learnable Parameters** | Manage MPC parameters that are updated during learning | `LearnableParameter`, `LearnableParametersDict` |
| **Experience Replay** | Store and sample state transitions for off-policy learning | `ExperienceReplay` |
| **Exploration** | Add noise to actions for exploration during training | `EpsilonGreedyExploration`, `OrnsteinUhlenbeckExploration` |
| **Optimization** | Update learnable parameters using gradient-based methods | `Adam`, `NewtonMethod`, `GradientDescent` |
| **Update Strategies** | Control when parameter updates occur during training | `UpdateStrategy` |
| **Warm Start** | Initialize MPC solver states for robust optimization | `WarmStartStrategy` |
| **Wrappers** | Extend agent and environment functionality | `Log`, `Evaluate`, `MonitorEpisodes` |

## Dependencies and Integration

The library builds on several key external packages:

- **[csnlp](https://casadi-nlp.readthedocs.io/)**: Provides `csnlp.wrappers.Mpc` class for MPC controller implementation and automatic differentiation
- **[CasADi](https://web.casadi.org/)**: Symbolic framework for optimization (used via csnlp)
- **[Gymnasium](https://gymnasium.farama.org/)**: Standard RL environment interface
- **[SciPy](https://scipy.org/)**: Scientific computing utilities
- **[Numba](https://numba.pydata.org/)**: JIT compilation for performance-critical code

**Integration with External Systems**

```mermaid
graph LR
    subgraph "mpcrl Library"
        Agents["RL Agents"]
        CoreComponents["Core Components"]
    end
    
    subgraph "External Dependencies"
        csnlp["csnlp.wrappers.Mpc"]
        CasADi["CasADi Optimization"]
        Gymnasium["gymnasium.Env"]
        SciPy["scipy"]
        Numba["numba"]
    end
    
    Agents --> csnlp
    csnlp --> CasADi
    Agents --> Gymnasium
    CoreComponents --> SciPy
    CoreComponents --> Numba
```

Sources: [pyproject.toml:27-33](), [requirements.txt:1-6]()

The library is designed for Python 3.9+ with active support and testing for Python 3.10-3.12. For installation instructions, see [Installation](#1.1).

Sources: [pyproject.toml:12](), [pyproject.toml:17-21]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [requirements-tests.txt](requirements-tests.txt)
- [requirements.txt](requirements.txt)

</details>



This page covers the installation process for the `mpcrl` library, including system requirements, dependency management, and development setup. This guide focuses on the technical installation steps and dependency resolution. For information about the core concepts and usage patterns, see [Core Concepts](#2).

## System Requirements

The `mpcrl` library requires Python 3.9 or higher, with official support for Python versions 3.9 through 3.12. The library is platform-independent and runs on any operating system supported by its dependencies.

### Python Version Support

| Python Version | Support Status |
|----------------|----------------|
| 3.9            | ✅ Supported   |
| 3.10           | ✅ Supported   |
| 3.11           | ✅ Supported   |
| 3.12           | ✅ Supported   |
| < 3.9          | ❌ Not Supported |

**Dependency Architecture**
```mermaid
graph TB
    subgraph "Core Dependencies"
        MPCRL["mpcrl"]
        TYPING["typing_extensions>=4.5.0"]
        NUMBA["numba>=0.57.1"]
        CSNLP["csnlp>=1.6.4"]
        SCIPY["scipy>=1.11.0"]
        GYMNASIUM["gymnasium>=0.28.1"]
    end
    
    subgraph "Test Dependencies"
        BOTORCH["botorch==0.9.5"]
        COVERAGE["coverage[toml]>=7.3.2"]
        MORE_ITER["more_itertools==10.2.0"]
        PARAM["parameterized>=0.9.0"]
        TORCH["torch==2.4.1"]
    end
    
    subgraph "Transitive Dependencies"
        CASADI["CasADi (via csnlp)"]
        NUMPY["NumPy (via scipy)"]
        IPOPT["IPOPT (via csnlp)"]
    end
    
    MPCRL --> TYPING
    MPCRL --> NUMBA
    MPCRL --> CSNLP
    MPCRL --> SCIPY
    MPCRL --> GYMNASIUM
    
    CSNLP --> CASADI
    CSNLP --> IPOPT
    SCIPY --> NUMPY
    
    MPCRL -.-> BOTORCH
    MPCRL -.-> COVERAGE
    MPCRL -.-> MORE_ITER
    MPCRL -.-> PARAM
    MPCRL -.-> TORCH
```

Sources: [pyproject.toml:12-33](), [requirements.txt:1-6](), [requirements-tests.txt:1-7]()

## Standard Installation

Install `mpcrl` from PyPI using pip:

```bash
pip install mpcrl
```

This installs the core library with all required runtime dependencies specified in the `dependencies` array of the project configuration.

### Core Dependencies Overview

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `typing_extensions` | `>= 4.5.0` | Enhanced typing support for Python ≤ 3.9 |
| `numba` | `>= 0.57.1` | JIT compilation for numerical computations |
| `csnlp` | `>= 1.6.4` | CasADi-based nonlinear programming interface |
| `scipy` | `>= 1.11.0` | Scientific computing and optimization |
| `gymnasium` | `>= 0.28.1` | Reinforcement learning environment interface |

Sources: [pyproject.toml:27-33](), [requirements.txt:1-6]()

## Development Installation

For development, testing, or contributing to `mpcrl`, install from source with test dependencies:

```bash
git clone https://github.com/FilippoAiraldi/mpc-reinforcement-learning.git
cd mpc-reinforcement-learning
pip install -e .
pip install -r requirements-tests.txt
```

**Development Installation Flow**
```mermaid
flowchart TD
    CLONE["git clone repository"]
    CD["cd mpc-reinforcement-learning"]
    EDITABLE["pip install -e ."]
    TEST_DEPS["pip install -r requirements-tests.txt"]
    
    CLONE --> CD
    CD --> EDITABLE
    EDITABLE --> TEST_DEPS
    
    subgraph "Install Results"
        CORE_PKG["mpcrl package (editable)"]
        RUNTIME_DEPS["Runtime dependencies"]
        TEST_SUITE["Test dependencies"]
    end
    
    EDITABLE --> CORE_PKG
    EDITABLE --> RUNTIME_DEPS
    TEST_DEPS --> TEST_SUITE
```

### Test Dependencies

Additional packages required for development and testing:

| Package | Version | Purpose |
|---------|---------|---------|
| `botorch` | `==0.9.5` | Bayesian optimization for global optimization agents |
| `coverage[toml]` | `>=7.3.2` | Code coverage measurement with TOML configuration |
| `more_itertools` | `==10.2.0` | Enhanced iteration utilities |
| `parameterized` | `>=0.9.0` | Parameterized test execution |
| `torch` | `==2.4.1` | PyTorch for neural network components |

The test dependencies include a specific PyTorch CPU-only build specified via the `--find-links` directive to reduce installation size.

Sources: [requirements-tests.txt:1-7]()

## Build System Configuration

The `mpcrl` library uses a modern Python packaging setup with `setuptools` as the build backend:

**Build Configuration Structure**
```mermaid
graph LR
    subgraph "Build System"
        BUILD_SYS["build-system"]
        SETUPTOOLS["setuptools>=67.0"]
        BUILD_BACKEND["setuptools.build_meta"]
    end
    
    subgraph "Project Metadata"
        PROJECT["project"]
        NAME["name: mpcrl"]
        VERSION["dynamic version"]
        DEPS["dependencies array"]
    end
    
    subgraph "Development Tools"
        BLACK["black formatter"]
        ISORT["isort import sorting"]
        MYPY["mypy type checking"]
        COVERAGE["coverage reporting"]
    end
    
    BUILD_SYS --> SETUPTOOLS
    BUILD_SYS --> BUILD_BACKEND
    PROJECT --> NAME
    PROJECT --> VERSION
    PROJECT --> DEPS
    
    VERSION --> |"attr = mpcrl.__version__"| MPCRL_VERSION["mpcrl.__version__"]
```

### Version Management

The package version is dynamically determined from `mpcrl.__version__` at build time, eliminating the need to maintain version information in multiple locations.

Sources: [pyproject.toml:1-48]()

## Installation Verification

After installation, verify the setup by importing the core modules:

```python
import mpcrl
from mpcrl import LstdQLearningAgent, LstdDpgAgent
from mpcrl.core import LearnableParametersDict
from mpcrl.optim import Adam, GradientDescent
```

For development installations, run the test suite:

```bash
python -m pytest tests/
```

The test configuration automatically handles different Python versions and NUMBA JIT compilation settings as specified in the CI matrix.

Sources: [pyproject.toml:57-91]()

## Troubleshooting

### Common Installation Issues

1. **Python Version Incompatibility**: Ensure Python ≥ 3.9 is installed
2. **NUMBA Compilation Errors**: Set `NUMBA_DISABLE_JIT=1` environment variable if encountering JIT issues
3. **CasADi/IPOPT Dependencies**: The `csnlp` dependency handles CasADi installation automatically, but system-level dependencies may be required for IPOPT solver

### Development Setup Issues

- **Type Checking**: MyPy configuration excludes certain modules with missing type stubs ([pyproject.toml:62-71]())
- **Coverage Reporting**: Test coverage excludes `tests/`, `examples/`, and `csnlp/` directories ([pyproject.toml:73-91]())

Sources: [pyproject.toml:62-91]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [src/mpcrl/core/experience.py](src/mpcrl/core/experience.py)
- [src/mpcrl/core/exploration.py](src/mpcrl/core/exploration.py)
- [src/mpcrl/core/parameters.py](src/mpcrl/core/parameters.py)
- [src/mpcrl/core/update.py](src/mpcrl/core/update.py)
- [src/mpcrl/util/named.py](src/mpcrl/util/named.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document explains the fundamental concepts underlying the MPC-RL training paradigm, including learnable parameters, experience replay, and the overall learning framework. These core components form the foundation for all MPC-based reinforcement learning agents in the library.

For information about specific RL algorithms that use these concepts, see [Agents](#3). For implementation details of optimization algorithms, see [Optimization](#5).

## MPC-RL Training Paradigm

The core training paradigm in MPC-RL involves parametrizing an MPC controller and using reinforcement learning to tune these parameters based on observed rewards. The MPC controller serves dual roles: as a policy provider (generating actions) and as a function approximator (estimating value functions).

### Training Loop Architecture

```mermaid
flowchart TD
    Env["Environment<br/>(gymnasium.Env)"] 
    Agent["RL Agent<br/>(LstdQLearningAgent)"]
    MPC["MPC Controller<br/>(csnlp.wrappers.Mpc)"]
    Params["LearnableParametersDict"]
    Experience["ExperienceReplay"]
    Update["UpdateStrategy"]
    
    Env -->|"state, reward"| Agent
    Agent -->|"action"| Env
    Agent -->|"queries for action"| MPC
    MPC -->|"optimal action"| Agent
    Agent -->|"parameter updates"| Params
    Params -->|"current values"| MPC
    Agent -->|"stores transitions"| Experience
    Experience -->|"samples batch"| Agent
    Update -->|"determines timing"| Agent
```

**Training Paradigm Flow:**
The environment provides states and rewards to the agent. The agent queries the MPC controller for optimal actions using current parameter values. After observing transitions, the agent stores them in experience replay and periodically updates the learnable parameters based on temporal difference errors or policy gradients.

Sources: [README.md:95-275](), [src/mpcrl/core/experience.py:1-8]()

## Learnable Parameters System

The learnable parameters system manages MPC controller parameters that can be adjusted during training. This system provides bounds checking, symbolic variable management, and batch operations for parameter updates.

### LearnableParameter Structure

```mermaid
classDiagram
    class LearnableParameter {
        +str name
        +tuple shape
        +ndarray value
        +ndarray lb
        +ndarray ub
        +SymType sym
        +int size
        +_update_value(value)
        +_check_sym_shape()
    }
    
    class LearnableParametersDict {
        +int size
        +ndarray lb
        +ndarray ub
        +ndarray value
        +dict value_as_dict
        +dict sym
        +update_values(new_values)
        +stringify()
    }
    
    LearnableParametersDict *-- LearnableParameter : "contains multiple"
```

### Parameter Management Workflow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Dict as "LearnableParametersDict"
    participant Param as "LearnableParameter"
    participant MPC as "MPC Controller"
    
    Agent->>Dict: update_values(new_values)
    Dict->>Param: _update_value(value)
    Param->>Param: check bounds (lb ≤ value ≤ ub)
    Param->>Param: update self.value
    Dict->>Dict: invalidate cached properties
    Agent->>Dict: get value_as_dict
    Dict->>MPC: set parameter values
```

**Key Features:**
- **Bounds enforcement**: [src/mpcrl/core/parameters.py:100-107]() ensures parameter values stay within specified bounds using `np.clip`
- **Symbolic references**: [src/mpcrl/core/parameters.py:64]() maintains references to CasADi symbolic variables
- **Cached properties**: [src/mpcrl/core/parameters.py:158-202]() with automatic cache invalidation when parameters change
- **Batch operations**: [src/mpcrl/core/parameters.py:204-238]() for updating multiple parameters simultaneously

Sources: [src/mpcrl/core/parameters.py:1-330](), [tests/test_core.py:423-559]()

## Experience Replay Mechanism

Experience replay stores past transitions and provides sampling capabilities for batch learning. This enables stable learning by breaking temporal correlations and allowing multiple updates from the same data.

### ExperienceReplay Architecture

```mermaid
classDiagram
    class ExperienceReplay~ExpType~ {
        +int maxlen
        +Union[int,float] sample_size
        +Union[int,float] include_latest
        +Generator np_random
        +reset(seed)
        +sample() Iterator~ExpType~
    }
    
    class deque~ExpType~ {
        +append(item)
        +extend(items)
        +popleft()
    }
    
    ExperienceReplay --|> deque : "inherits from"
```

### Sampling Strategy

```mermaid
flowchart TD
    Memory["ExperienceReplay<br/>deque storage"]
    
    subgraph "Sampling Process"
        CalcSize["Calculate sample_size<br/>(int or % of maxlen)"]
        CalcLatest["Calculate include_latest<br/>(int or % of sample_size)"]
        GetLatest["Get latest N items<br/>range(L-last_n, L)"]
        SampleRest["Sample remaining items<br/>np_random.choice()"]
        Combine["Combine samples<br/>chain(sampled, latest)"]
    end
    
    Memory --> CalcSize
    CalcSize --> CalcLatest
    CalcLatest --> GetLatest
    CalcLatest --> SampleRest
    GetLatest --> Combine
    SampleRest --> Combine
```

**Sampling Features:**
- **Flexible sizing**: [src/mpcrl/core/experience.py:87-92]() supports both absolute counts and percentages
- **Latest inclusion**: [src/mpcrl/core/experience.py:90-97]() ensures recent experiences are always included
- **Random sampling**: [src/mpcrl/core/experience.py:96]() uses `np.random.choice` without replacement
- **Memory management**: [src/mpcrl/core/experience.py:21]() automatic oldest-item removal when `maxlen` exceeded

Sources: [src/mpcrl/core/experience.py:1-98](), [tests/test_core.py:78-136]()

## Update Strategy Framework

The update strategy controls when and how frequently the agent updates its learnable parameters during training. This timing mechanism is crucial for balancing learning stability with computational efficiency.

### UpdateStrategy Mechanics

```mermaid
stateDiagram-v2
    [*] --> Waiting
    Waiting --> SkipFirst : frequency counter
    SkipFirst --> Waiting : skip_first > 0
    SkipFirst --> Update : skip_first == 0
    Update --> Waiting : update complete
    
    state "Update Required" as Update
    state "Skip First N Updates" as SkipFirst
    state "Waiting for Next Cycle" as Waiting
```

**Update Timing Control:**
- **Frequency-based**: [src/mpcrl/core/update.py:47-48]() uses `bool_cycle(frequency)` to create update patterns
- **Skip mechanism**: [src/mpcrl/core/update.py:47-48]() delays first updates using `repeat(False, skip_first * frequency)`
- **Hook integration**: [src/mpcrl/core/update.py:29-36]() supports both timestep-end and episode-end triggers

### Integration with Training Loop

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "RL Agent"
    participant Strategy as "UpdateStrategy"
    participant Experience as "ExperienceReplay"
    
    loop Training Steps
        Env->>Agent: step(action) → state, reward
        Agent->>Experience: store transition
        Agent->>Strategy: can_update()
        
        alt Update Required
            Strategy->>Agent: True
            Agent->>Experience: sample()
            Experience->>Agent: batch of transitions
            Agent->>Agent: compute parameter updates
        else Skip Update
            Strategy->>Agent: False
            Agent->>Agent: continue training
        end
    end
```

Sources: [src/mpcrl/core/update.py:1-81](), [tests/test_core.py:561-598]()

## Component Integration

The core components work together to enable stable and efficient MPC-RL training. The integration follows a clear separation of concerns while maintaining tight coupling for performance.

### System Dependencies

```mermaid
graph TB
    subgraph "Agent Layer"
        Agent["LstdQLearningAgent<br/>LstdDpgAgent"]
    end
    
    subgraph "Core Components"
        Params["LearnableParametersDict"]
        Experience["ExperienceReplay"]
        Update["UpdateStrategy"]
        Exploration["ExplorationStrategy"]
    end
    
    subgraph "External Systems"
        MPC["MPC Controller<br/>(csnlp.wrappers.Mpc)"]
        Env["Environment<br/>(gymnasium.Env)"]
    end
    
    Agent --> Params
    Agent --> Experience
    Agent --> Update
    Agent --> Exploration
    Agent --> MPC
    Agent --> Env
    
    Params --> MPC
```

**Integration Patterns:**
- **Parameter synchronization**: Learnable parameters maintain symbolic references to MPC variables for automatic value propagation
- **Experience-driven updates**: Update strategy coordinates with experience replay to ensure sufficient data before learning
- **Exploration integration**: Exploration strategies hook into update cycles for parameter scheduling
- **Error handling**: Unified error handling through [src/mpcrl/core/errors.py:28-30]() for MPC solver failures and update errors

| Component | Primary Role | Key Interface |
|-----------|--------------|---------------|
| `LearnableParametersDict` | Parameter management | `update_values()`, `value_as_dict` |
| `ExperienceReplay` | Memory storage | `sample()`, `append()` |
| `UpdateStrategy` | Timing control | `can_update()` |
| `ExplorationStrategy` | Action perturbation | `can_explore()`, `perturbation()` |

Sources: [src/mpcrl/core/parameters.py:1-11](), [src/mpcrl/core/experience.py:1-8](), [src/mpcrl/core/update.py:1-8](), [tests/test_core.py:1-641]()

---

# Page: Learnable Parameters

# Learnable Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/experience.py](src/mpcrl/core/experience.py)
- [src/mpcrl/core/parameters.py](src/mpcrl/core/parameters.py)
- [src/mpcrl/core/update.py](src/mpcrl/core/update.py)
- [src/mpcrl/util/named.py](src/mpcrl/util/named.py)

</details>



This document explains the learnable parameter management system in mpcrl, which provides the foundation for specifying which MPC controller parameters can be adjusted during reinforcement learning. The system consists of two main classes that handle individual parameters and collections of parameters respectively.

For information about how parameters are updated during training, see [Update Strategies](#2.4). For details on optimization algorithms that modify these parameters, see [Optimization](#5).

## Overview

The learnable parameters system allows MPC-RL agents to distinguish between fixed controller parameters and those that should be learned through reinforcement learning. This system provides parameter bounds checking, value management, and symbolic variable integration with CasADi-based MPC formulations.

**Core Components Architecture**

```mermaid
classDiagram
    class LearnableParameter {
        +str name
        +tuple shape
        +ndarray value
        +ndarray lb
        +ndarray ub
        +SymType sym
        +int size
        +__init__(name, shape, value, lb, ub, sym)
        +_update_value(new_value)
        +_check_sym_shape()
    }
    
    class LearnableParametersDict {
        +int size
        +ndarray lb
        +ndarray ub
        +ndarray value
        +dict value_as_dict
        +dict sym
        +__init__(pars)
        +update_values(new_values)
        +copy(deep, invalidate_caches)
        +stringify(summarize, precision)
    }
    
    class Named {
        +str name
        +__init__(name)
    }
    
    class SupportsDeepcopyAndPickle {
        +copy(invalidate_caches)
    }
    
    LearnableParametersDict --|> dict
    LearnableParametersDict --|> SupportsDeepcopyAndPickle
    LearnableParametersDict *-- LearnableParameter : "contains multiple"
    LearnableParameter --|> SupportsDeepcopyAndPickle
    Named <|-- "many classes inherit"
```

Sources: [src/mpcrl/core/parameters.py:29-330](), [src/mpcrl/util/named.py:10-38]()

## LearnableParameter Class

The `LearnableParameter` class encapsulates a single MPC parameter that can be adjusted during learning. Each parameter maintains its current value, bounds, shape information, and optional symbolic representation.

**Parameter Attributes and Validation**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `name` | `str` | Unique identifier for the parameter |
| `shape` | `tuple[int, ...]` | Dimensional shape of the parameter |
| `value` | `ndarray` | Current parameter values |
| `lb` | `ndarray` | Lower bounds for parameter values |
| `ub` | `ndarray` | Upper bounds for parameter values |
| `sym` | `SymType` | Optional CasADi symbolic variable reference |
| `size` | `int` | Total number of elements in the parameter |

The class performs several validation checks during initialization and updates:

- **Shape consistency**: Ensures `value`, `lb`, and `ub` can be broadcast to the specified shape
- **Bound validation**: Verifies parameter values remain within specified bounds during updates
- **Symbolic shape matching**: Validates that symbolic variables match parameter dimensions

```mermaid
flowchart TD
    A["LearnableParameter.__init__()"] --> B["Validate and set shape"]
    B --> C["Broadcast lb, ub to shape"]
    C --> D["Check symbolic variable shape"]
    D --> E["Update value with bounds checking"]
    E --> F["Parameter ready for use"]
    
    G["_update_value(new_value)"] --> H["Broadcast new_value to shape"]
    H --> I["Check bounds: lb <= value <= ub"]
    I --> J{Bounds violated?}
    J -->|Yes| K["Raise ValueError"]
    J -->|No| L["Clip and assign value"]
    
    style K fill:#ffcccc
    style F fill:#ccffcc
    style L fill:#ccffcc
```

Sources: [src/mpcrl/core/parameters.py:57-124]()

## LearnableParametersDict Class

The `LearnableParametersDict` extends Python's `dict` to manage collections of `LearnableParameter` instances. It provides bulk operations and cached properties for efficient parameter management across multiple learning parameters.

**Bulk Property Access**

The class offers several cached properties that concatenate information from all contained parameters:

- `size`: Total number of elements across all parameters
- `lb`/`ub`: Concatenated lower/upper bounds as flat arrays
- `value`: Concatenated parameter values as flat array
- `value_as_dict`: Parameter values organized by name
- `sym`: Symbolic variables organized by name

**Parameter Update Mechanisms**

```mermaid
sequenceDiagram
    participant Client as "RL Agent"
    participant Dict as "LearnableParametersDict"
    participant Param as "LearnableParameter"
    participant Cache as "Cached Properties"
    
    Note over Client,Cache: Bulk Parameter Update Process
    
    Client->>Dict: update_values(new_values)
    
    alt Array-like input
        Dict->>Dict: Split array by parameter sizes
        loop For each parameter
            Dict->>Param: _update_value(split_value)
            Param->>Param: Validate bounds
            Param-->>Dict: Value updated
        end
    else Dict-like input
        loop For each name, value pair
            Dict->>Param: _update_value(value)
            Param->>Param: Validate bounds
            Param-->>Dict: Value updated
        end
    end
    
    Dict->>Cache: Invalidate cached properties
    Cache-->>Dict: Caches cleared
    Dict-->>Client: Update complete
```

The `update_values` method accepts either:
- **Array-like input**: Single concatenated array split according to parameter sizes
- **Dict-like input**: Dictionary mapping parameter names to their new values

Sources: [src/mpcrl/core/parameters.py:126-330]()

## Integration with MPC-RL System

Learnable parameters integrate with the broader MPC-RL system through several interfaces. The parameters serve as the bridge between the optimization algorithms and the MPC controller.

**System Integration Flow**

```mermaid
graph TD
    subgraph "RL Training Loop"
        A["RlLearningAgent"] --> B["collect experience"]
        B --> C["UpdateStrategy.can_update()"]
        C --> D{Update due?}
        D -->|Yes| E["ExperienceReplay.sample()"]
        D -->|No| B
    end
    
    subgraph "Parameter Update Process"
        E --> F["compute gradients"]
        F --> G["GradientBasedOptimizer"]
        G --> H["LearnableParametersDict.update_values()"]
        H --> I["LearnableParameter._update_value()"]
        I --> J["bounds checking"]
        J --> K["MPC controller receives updated θ"]
    end
    
    subgraph "MPC Controller Integration" 
        K --> L["csnlp.wrappers.Mpc"]
        L --> M["CasADi NLP with updated parameters"]
        M --> N["solver (IPOPT)"]
        N --> O["optimal control action"]
        O --> A
    end
    
    style J fill:#ffffcc
    style K fill:#ccffcc
```

**Key Integration Points**:

1. **Symbolic Variable Linking**: The `sym` attribute connects learnable parameters to CasADi symbolic variables in MPC formulations
2. **Gradient Computation**: Optimizers compute gradients with respect to the concatenated parameter vector accessed via `value` property
3. **Bounds Enforcement**: Parameter bounds are enforced during updates to maintain feasible MPC problems
4. **Cache Management**: Properties are automatically invalidated when parameters change to ensure consistency

Sources: [src/mpcrl/core/parameters.py:196-203](), [src/mpcrl/core/parameters.py:204-239]()

## Parameter Lifecycle Management

The parameter management system includes several utilities for maintaining parameter state throughout the learning process.

**Caching and Performance**

The `LearnableParametersDict` uses `@cached_property` decorators and cache invalidation to optimize repeated property access:

```python
# Properties are cached for performance
@cached_property
def value(self) -> npt.NDArray[np.floating]:
    return np.concatenate([p.value.reshape(-1, order="F") for p in self.values()])

# Caches are invalidated when dict is modified  
@invalidate_cache(value, value_as_dict)
def update_values(self, new_values, **kwargs):
    # Update logic invalidates relevant caches
```

**Deep Copy Support**

The system supports both shallow and deep copying with optional cache invalidation:

- **Shallow copy**: Creates new dict with same parameter instances
- **Deep copy**: Creates entirely independent copy with fresh caches
- **Cache control**: Option to invalidate caches in copied instances

**String Representation**

Parameters can be displayed in human-readable format with configurable precision and summarization for large arrays:

```mermaid
flowchart LR
    A["LearnableParametersDict.stringify()"] --> B{Parameter size}
    B -->|size == 1| C["name=value format"]
    B -->|size > 1| D{Summarize?}
    D -->|Yes| E["name: mean±std [min, max]"]
    D -->|No| F["Full array representation"]
    
    C --> G["Join with semicolons"]
    E --> G
    F --> G
```

Sources: [src/mpcrl/core/parameters.py:267-329](), [src/mpcrl/core/parameters.py:294-323]()

---

# Page: Experience Replay

# Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/experience.py](src/mpcrl/core/experience.py)
- [src/mpcrl/core/exploration.py](src/mpcrl/core/exploration.py)
- [src/mpcrl/core/parameters.py](src/mpcrl/core/parameters.py)
- [src/mpcrl/core/update.py](src/mpcrl/core/update.py)
- [src/mpcrl/util/named.py](src/mpcrl/util/named.py)
- [tests/test_core.py](tests/test_core.py)

</details>



Experience Replay provides a mechanism for Reinforcement Learning agents to store past experiences and reuse them during training to improve stability and convergence. This system allows agents to learn from batches of historical data rather than only from current observations.

For information about learnable parameters that get updated using experience replay, see [Learnable Parameters](#2.1). For details about update strategies that control when experience replay is used, see [Update Strategies](#2.4).

## Overview

Experience replay is a fundamental component in the MPC-RL framework that enables agents to store transition data and sample from it during parameter updates. Rather than updating the MPC parametrization at every timestep using only current information, agents can leverage historical experiences in a batched fashion.

The system implements a deque-based storage mechanism with configurable sampling strategies, supporting both fixed-size and percentage-based sampling with options to include the most recent experiences.

Sources: [src/mpcrl/core/experience.py:1-7]()

## Core Implementation

The `ExperienceReplay` class serves as the primary interface for experience management, inheriting from Python's `deque` data structure to provide efficient append and sampling operations.

```mermaid
classDiagram
    class ExperienceReplay {
        +deque~ExpType~ storage
        +int maxlen
        +Union~int,float~ sample_size
        +Union~int,float~ include_latest
        +Generator np_random
        +__init__(iterable, maxlen, sample_size, include_latest, seed)
        +reset(seed) void
        +sample() Iterator~ExpType~
    }
    
    class deque {
        +append(item)
        +appendleft(item)
        +extend(iterable)
        +__len__()
        +__getitem__(index)
    }
    
    ExperienceReplay --|> deque
```

The class is generic over `ExpType`, allowing it to store any type of experience data that agents need to track. The storage automatically manages memory through the `maxlen` parameter, removing old experiences when capacity is exceeded.

Sources: [src/mpcrl/core/experience.py:21-53]()

## Storage and Sampling Mechanisms

### Storage Behavior

Experience storage follows a FIFO (First In, First Out) pattern when the maximum capacity is reached. New experiences automatically evict the oldest ones, ensuring memory usage remains bounded.

```mermaid
graph TB
    subgraph "ExperienceReplay Storage"
        A["New Experience"] --> B["deque.append()"]
        B --> C{"maxlen exceeded?"}
        C -->|Yes| D["Remove oldest experience"]
        C -->|No| E["Store experience"]
        D --> E
    end
```

Sources: [src/mpcrl/core/experience.py:67]()

### Sampling Strategy

The sampling mechanism supports flexible configuration through `sample_size` and `include_latest` parameters:

```mermaid
graph TD
    A["sample() called"] --> B["Calculate n = sample_size"]
    B --> C{"sample_size is float?"}
    C -->|Yes| D["n = int(maxlen * sample_size)"]
    C -->|No| E["n = sample_size"]
    D --> F["Calculate last_n = include_latest"]
    E --> F
    F --> G{"include_latest is float?"}
    G -->|Yes| H["last_n = int(n * include_latest)"]
    G -->|No| I["last_n = include_latest"]
    H --> J["Sample (n - last_n) random indices"]
    I --> J
    J --> K["Get last_n latest indices"]
    K --> L["Yield combined sample"]
```

The sampling process ensures that:
- Sample size never exceeds available experiences
- Latest experiences are always included when requested
- Random sampling excludes the reserved latest experiences to avoid duplication

Sources: [src/mpcrl/core/experience.py:76-97]()

## Integration with RL Agents

Experience Replay integrates into the MPC-RL training loop where agents store experiences and sample them during parameter updates:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant ER as "ExperienceReplay"
    participant Env as "Environment"
    participant Opt as "Optimizer"
    
    Note over Agent,Opt: Training Loop
    
    loop Episode Steps
        Agent->>Env: Take action
        Env->>Agent: Return (state, action, reward, next_state)
        Agent->>ER: Store experience
        
        alt Update Strategy triggers
            Agent->>ER: sample() -> batch
            ER->>Agent: Return sampled experiences
            Agent->>Opt: Update parameters using batch
        end
    end
```

The experience replay is particularly used by Q-learning agents that store temporal difference information and DPG agents that collect rollout data.

Sources: [tests/test_core.py:78-136]()

## Configuration Options

### Sample Size Configuration

| Parameter Type | Description | Example |
|----------------|-------------|---------|
| `int` | Fixed number of samples | `sample_size=32` |
| `float` | Percentage of maximum capacity | `sample_size=0.1` (10% of maxlen) |

### Latest Experience Inclusion

The `include_latest` parameter reserves part of the sample for the most recent experiences:

```mermaid
graph LR
    subgraph "Sample Composition"
        A["Random Sample<br/>(n - last_n)"] --> C["Final Sample<br/>(n total)"]
        B["Latest Experiences<br/>(last_n)"] --> C
    end
```

This ensures that recent experiences, which may be most relevant to current policy performance, are always included in training batches.

Sources: [src/mpcrl/core/experience.py:40-42](), [tests/test_core.py:109-123]()

## Memory Management

The implementation provides built-in memory management through the `maxlen` parameter and supports deep copying for agent serialization:

```mermaid
graph TB
    subgraph "Memory Management"
        A["ExperienceReplay"] --> B["maxlen parameter"]
        A --> C["deque automatic eviction"]
        A --> D["deepcopy support"]
        
        B --> E["Bounds memory usage"]
        C --> F["FIFO eviction policy"]
        D --> G["Agent serialization"]
    end
```

The class maintains a numpy random generator that can be reset with different seeds, ensuring reproducible sampling behavior during training and evaluation.

Sources: [src/mpcrl/core/experience.py:72-74](), [tests/test_core.py:125-135]()

## Usage Patterns

### Basic Usage

```python
# Create experience replay with fixed capacity and sample size
memory = ExperienceReplay(maxlen=10000, sample_size=64)

# Store experiences during training
memory.append((state, action, reward, next_state))

# Sample batch for parameter updates
batch = list(memory.sample())
```

### Percentage-based Sampling

```python
# Sample 10% of stored experiences, including 20% latest
memory = ExperienceReplay(
    maxlen=1000, 
    sample_size=0.1,      # 10% of maxlen = 100 samples
    include_latest=0.2    # 20% of sample_size = 20 latest experiences
)
```

The flexibility in configuration allows agents to adapt their experience replay strategy based on the specific requirements of their learning algorithm and environment characteristics.

Sources: [tests/test_core.py:94-123]()

---

# Page: Exploration Strategies

# Exploration Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/exploration.py](src/mpcrl/core/exploration.py)
- [tests/test_core.py](tests/test_core.py)

</details>



This document covers the exploration strategies available in the mpcrl library for inducing exploration in Model Predictive Control-based Reinforcement Learning agents. Exploration strategies determine when and how to perturb the optimal MPC actions to enable learning and prevent convergence to suboptimal policies.

For information about scheduling exploration parameters over time, see [Schedulers](#5.3). For details on how exploration integrates with agent learning updates, see [Update Strategies](#2.4).

## Overview

Exploration in MPC-RL is achieved by applying perturbations to the optimal actions computed by the MPC solver. The mpcrl library provides several exploration strategies with different characteristics, from simple epsilon-greedy to sophisticated Ornstein-Uhlenbeck processes.

```mermaid
graph TB
    subgraph "Exploration Strategy Hierarchy"
        BASE["ExplorationStrategy<br/>(Abstract Base)"]
        NONE["NoExploration"]
        GREEDY["GreedyExploration"]
        EPSILON["EpsilonGreedyExploration"]
        OU["OrnsteinUhlenbeckExploration"]
        STEPWISE["StepWiseExploration<br/>(Wrapper)"]
        
        BASE --> NONE
        BASE --> GREEDY
        BASE --> EPSILON
        BASE --> OU
        BASE --> STEPWISE
        
        GREEDY --> EPSILON
        BASE -.-> STEPWISE
    end
    
    subgraph "Key Components"
        SCHEDULERS["Schedulers<br/>epsilon, strength, mean, sigma"]
        MODES["Exploration Modes<br/>additive | gradient-based"]
        HOOKS["Hook Points<br/>on_update | on_episode_end | on_timestep_end"]
        RNG["Random Number Generator<br/>np.random.Generator"]
    end
    
    EPSILON --> SCHEDULERS
    GREEDY --> SCHEDULERS
    OU --> SCHEDULERS
    
    BASE --> MODES
    BASE --> HOOKS
    BASE --> RNG
```

Sources: [src/mpcrl/core/exploration.py:35-525](), [tests/test_core.py:251-421]()

## Exploration Modes

The mpcrl library supports two fundamental modes for applying exploration perturbations to MPC controllers:

| Mode | Description | Implementation |
|------|-------------|----------------|
| `"gradient-based"` | Perturbations modify the MPC objective function as `V(s) + p^T * u_0` | Default mode, safer exploration |
| `"additive"` | Perturbations are added directly to optimal actions as `u_tilde = u + p` | Direct action modification |

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Exploration as "ExplorationStrategy"
    participant MPC as "MPC Controller"
    participant Env as "Environment"
    
    Note over Agent,Env: Gradient-Based Mode
    Agent->>Exploration: can_explore()
    Exploration->>Agent: True/False
    alt Should Explore
        Agent->>Exploration: perturbation()
        Exploration->>Agent: p (perturbation vector)
        Agent->>MPC: solve with objective V(s) + p^T * u_0
        MPC->>Agent: u_optimal (already perturbed)
        Agent->>Env: step(u_optimal)
    else No Exploration
        Agent->>MPC: solve standard objective V(s)
        MPC->>Agent: u_optimal
        Agent->>Env: step(u_optimal)
    end
    
    Note over Agent,Env: Additive Mode
    Agent->>MPC: solve standard objective V(s)
    MPC->>Agent: u_optimal
    Agent->>Exploration: can_explore()
    alt Should Explore
        Agent->>Exploration: perturbation()
        Exploration->>Agent: p
        Agent->>Env: step(u_optimal + p)
    else No Exploration
        Agent->>Env: step(u_optimal)
    end
```

Sources: [src/mpcrl/core/exploration.py:8-23](), [src/mpcrl/core/exploration.py:50-56]()

## Base ExplorationStrategy Class

The `ExplorationStrategy` abstract base class defines the interface for all exploration strategies:

```mermaid
classDiagram
    class ExplorationStrategy {
        <<abstract>>
        +hook: Optional[str]
        +mode: str
        +__init__(hook, mode)
        +can_explore()* bool
        +step(*args, **kwargs)*
        +perturbation(*args, **kwargs)* NDArray
        +reset(seed) void
    }
    
    class NoExploration {
        +hook: None
        +mode: None
        +can_explore() False
        +step() void
        +perturbation() raises NotImplementedError
    }
    
    class GreedyExploration {
        +strength_scheduler: Scheduler
        +np_random: Generator
        +can_explore() True
        +step() void
        +perturbation(method) NDArray
        +reset(seed) void
    }
    
    ExplorationStrategy <|-- NoExploration
    ExplorationStrategy <|-- GreedyExploration
```

### Hook System

Exploration strategies can hook into different agent lifecycle points to update their schedulers:

| Hook | When Called | Use Case |
|------|-------------|----------|
| `"on_update"` | After agent parameter updates | Default, ties exploration decay to learning progress |
| `"on_episode_end"` | After each episode completes | Episode-based exploration schedules |
| `"on_timestep_end"` | After each environment step | Fine-grained exploration control |

Sources: [src/mpcrl/core/exploration.py:35-111](), [src/mpcrl/core/exploration.py:40-49]()

## Specific Exploration Strategies

### NoExploration

The simplest strategy that disables exploration entirely, always returning deterministic MPC actions.

```python
# Usage example
exploration = NoExploration()
exploration.can_explore()  # Always returns False
```

Key characteristics:
- No `hook` or `mode` attributes (deleted in `__init__`)
- `perturbation()` method raises `NotImplementedError`
- Used for purely deterministic policies

Sources: [src/mpcrl/core/exploration.py:113-151](), [tests/test_core.py:252-267]()

### GreedyExploration

Always explores with configurable strength, using various random distributions.

```mermaid
graph LR
    GREEDY["GreedyExploration"]
    STRENGTH["strength_scheduler"]
    METHODS["Random Methods<br/>uniform, normal, standard_normal"]
    RNG["np_random.Generator"]
    
    GREEDY --> STRENGTH
    GREEDY --> RNG
    RNG --> METHODS
    STRENGTH -.-> |modulates| METHODS
```

Key features:
- Always returns `True` from `can_explore()`
- Supports multiple random distribution methods
- Strength can be scheduled via `Scheduler` objects
- Hook only active if strength scheduler is not `NoScheduling`

Sources: [src/mpcrl/core/exploration.py:153-242](), [tests/test_core.py:269-289]()

### EpsilonGreedyExploration

Probabilistic exploration that extends `GreedyExploration` with epsilon-greedy behavior.

```mermaid
graph TB
    subgraph "EpsilonGreedyExploration Parameters"
        EPS["epsilon_scheduler<br/>Probability to explore"]
        STR["strength_scheduler<br/>Perturbation magnitude"]
        RNG["np_random<br/>Random number generator"]
    end
    
    subgraph "Decision Process"
        RANDOM["np_random.random()"]
        COMPARE["<= epsilon?"]
        EXPLORE["Explore: perturbation()"]
        NO_EXPLORE["No exploration"]
    end
    
    EPS --> COMPARE
    RNG --> RANDOM
    RANDOM --> COMPARE
    COMPARE -->|Yes| EXPLORE
    COMPARE -->|No| NO_EXPLORE
    STR --> EXPLORE
```

Implementation details:
- `can_explore()` returns `True` with probability `epsilon`
- Both `epsilon` and `strength` can be scheduled
- Hook active if either scheduler is not `NoScheduling`
- Inherits perturbation methods from `GreedyExploration`

Sources: [src/mpcrl/core/exploration.py:244-319](), [tests/test_core.py:290-343]()

### OrnsteinUhlenbeckExploration

Sophisticated exploration based on Ornstein-Uhlenbeck Brownian motion with friction, providing temporally correlated noise.

```mermaid
graph TB
    subgraph "OU Process Parameters"
        MEAN["mean_scheduler<br/>Process mean"]
        SIGMA["sigma_scheduler<br/>Process std dev"]
        THETA["theta<br/>Attraction coefficient"]
        DT["dt<br/>Time step"]
    end
    
    subgraph "State Evolution"
        PREV["prev_noise[t-1]"]
        DRIFT["theta * dt * (mean - prev_noise)"]
        DIFFUSION["sqrt(dt) * sigma * normal_noise"]
        CURRENT["noise[t] = prev_noise + drift + diffusion"]
    end
    
    MEAN --> DRIFT
    THETA --> DRIFT
    DT --> DRIFT
    PREV --> DRIFT
    
    SIGMA --> DIFFUSION
    DT --> DIFFUSION
    
    DRIFT --> CURRENT
    DIFFUSION --> CURRENT
    PREV --> CURRENT
```

Mathematical formulation:
```
noise[t] = noise[t-1] + θ*dt*(μ - noise[t-1]) + σ*√dt*N(0,1)
```

Where:
- `θ` (theta): attraction coefficient toward mean
- `μ` (mean): equilibrium value  
- `σ` (sigma): noise magnitude
- `dt`: time step

Sources: [src/mpcrl/core/exploration.py:321-434](), [tests/test_core.py:344-368]()

### StepWiseExploration

A wrapper that makes any base exploration strategy piecewise constant over specified step intervals.

```mermaid
sequenceDiagram
    participant Client as "Agent/Client"
    participant StepWise as "StepWiseExploration"
    participant Base as "Base Exploration"
    
    Note over Client,Base: Step 1 (step_size=3)
    Client->>StepWise: can_explore()
    StepWise->>Base: can_explore()
    Base->>StepWise: result1
    StepWise->>Client: result1 (cached)
    
    Client->>StepWise: can_explore()
    StepWise->>Client: result1 (from cache)
    
    Client->>StepWise: can_explore()
    StepWise->>Client: result1 (from cache)
    
    Note over Client,Base: Step 2
    Client->>StepWise: can_explore()
    StepWise->>Base: can_explore()
    Base->>StepWise: result2
    StepWise->>Client: result2 (new cached)
```

Key features:
- Wraps any `ExplorationStrategy` instance
- Caches `can_explore()` and `perturbation()` results for `step_size` calls
- Optional `stepwise_decay` controls whether base strategy's `step()` is also step-wise
- Inherits `hook` and `mode` from base exploration

Sources: [src/mpcrl/core/exploration.py:436-525](), [tests/test_core.py:370-404]()

## Integration with Schedulers

Most exploration strategies support parameter scheduling through the scheduler system:

```mermaid
graph LR
    subgraph "Exploration Classes"
        GREEDY_CLS["GreedyExploration"]
        EPSILON_CLS["EpsilonGreedyExploration"] 
        OU_CLS["OrnsteinUhlenbeckExploration"]
    end
    
    subgraph "Scheduler Types"
        NO_SCHED["NoScheduling<br/>(constant)"]
        EXP_SCHED["ExponentialScheduler<br/>(decay/growth)"]
        LIN_SCHED["LinearScheduler<br/>(linear change)"]
        LOG_SCHED["LogLinearScheduler<br/>(geometric change)"]
    end
    
    subgraph "Schedulable Parameters"  
        STRENGTH["strength"]
        EPSILON["epsilon"]
        MEAN["mean"]
        SIGMA["sigma"]
    end
    
    GREEDY_CLS --> STRENGTH
    EPSILON_CLS --> STRENGTH
    EPSILON_CLS --> EPSILON
    OU_CLS --> MEAN
    OU_CLS --> SIGMA
    
    STRENGTH --> NO_SCHED
    STRENGTH --> EXP_SCHED
    EPSILON --> LIN_SCHED
    MEAN --> LOG_SCHED
```

### Hook Activation Logic

The `hook` property is dynamically determined based on whether schedulers need stepping:

| Strategy | Hook Active When |
|----------|------------------|
| `GreedyExploration` | `strength_scheduler` is not `NoScheduling` |
| `EpsilonGreedyExploration` | Either `epsilon_scheduler` or `strength_scheduler` is not `NoScheduling` |
| `OrnsteinUhlenbeckExploration` | Either `mean_scheduler` or `sigma_scheduler` is not `NoScheduling` |

Sources: [src/mpcrl/core/exploration.py:196-202](), [src/mpcrl/core/exploration.py:294-303](), [src/mpcrl/core/exploration.py:385-395]()

## Usage Patterns

### Basic Setup

```python
# No exploration
exploration = NoExploration()

# Constant epsilon-greedy
exploration = EpsilonGreedyExploration(epsilon=0.1, strength=0.5)

# Decaying epsilon-greedy with scheduling
epsilon_scheduler = ExponentialScheduler(0.9, 0.995)  # Start at 0.9, decay by 0.995
strength_scheduler = LinearScheduler(1.0, 0.1, 1000)  # Linear decay over 1000 steps
exploration = EpsilonGreedyExploration(
    epsilon=epsilon_scheduler,
    strength=strength_scheduler,
    hook="on_episode_end"
)
```

### Integration with Agents

Agents automatically handle exploration through their training loops, calling the appropriate methods based on the exploration's `hook` setting.

Sources: [tests/test_core.py:290-342](), [src/mpcrl/core/exploration.py:156-188]()

---

# Page: Update Strategies

# Update Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/experience.py](src/mpcrl/core/experience.py)
- [src/mpcrl/core/parameters.py](src/mpcrl/core/parameters.py)
- [src/mpcrl/core/update.py](src/mpcrl/core/update.py)
- [src/mpcrl/util/named.py](src/mpcrl/util/named.py)

</details>



This document covers the `UpdateStrategy` class and how it controls when and how often learnable parameters are updated during the reinforcement learning training process in mpcrl. For information about what parameters are being updated, see [Learnable Parameters](#2.1). For information about the experience data used during updates, see [Experience Replay](#2.2).

## Purpose and Integration

The `UpdateStrategy` class provides precise control over the timing and frequency of parameter updates during RL training. Rather than updating parameters at every timestep, agents use update strategies to determine optimal update schedules based on training requirements, computational constraints, and experience buffer management needs.

**Update Strategy Architecture**
```mermaid
graph TB
    subgraph "RL Training Loop"
        Agent["RlLearningAgent"]
        Env["Environment"]
        Experience["ExperienceReplay"]
        Parameters["LearnableParametersDict"]
    end
    
    subgraph "Update Control System"
        UpdateStrat["UpdateStrategy"]
        UpdateCycle["_update_cycle<br/>Iterator[bool]"]
        BoolCycle["bool_cycle(frequency)"]
        SkipFirst["repeat(False, skip_first)"]
    end
    
    subgraph "Update Hooks"
        OnTimestep["on_timestep_end"]
        OnEpisode["on_episode_end"]
    end
    
    Agent --> UpdateStrat
    UpdateStrat --> UpdateCycle
    UpdateCycle --> BoolCycle
    UpdateCycle --> SkipFirst
    
    UpdateStrat -.-> OnTimestep
    UpdateStrat -.-> OnEpisode
    
    Agent --> Experience
    Agent --> Parameters
    
    UpdateStrat --> Agent
```

Sources: [src/mpcrl/core/update.py:1-81]()

## The UpdateStrategy Class

The `UpdateStrategy` class manages update timing through three key parameters: `frequency`, `hook`, and `skip_first`. The class maintains an internal iterator that determines when updates should occur based on these settings.

**Core UpdateStrategy Components**
```mermaid
graph LR
    subgraph "UpdateStrategy Initialization"
        Freq["frequency: int"]
        Hook["hook: Literal['on_episode_end', 'on_timestep_end']"]
        Skip["skip_first: int"]
    end
    
    subgraph "Internal State"
        Cycle["_update_cycle: Iterator[bool]"]
        Chain["chain()"]
        Repeat["repeat(False, skip_first * frequency)"]
        BoolCyc["bool_cycle(frequency)"]
    end
    
    subgraph "Update Decision"
        CanUpdate["can_update() -> bool"]
        NextCall["next(_update_cycle)"]
    end
    
    Freq --> Chain
    Hook --> Cycle
    Skip --> Repeat
    
    Chain --> Repeat
    Chain --> BoolCyc
    Chain --> Cycle
    
    Cycle --> CanUpdate
    CanUpdate --> NextCall
```

Sources: [src/mpcrl/core/update.py:16-50](), [src/mpcrl/core/update.py:51-68]()

## Update Timing Control

The `hook` parameter determines when the update strategy checks if an update is due. Two timing modes are available:

| Hook Type | Description | Use Case |
|-----------|-------------|----------|
| `"on_timestep_end"` | Checks after each simulation timestep | Fine-grained control, frequent updates |
| `"on_episode_end"` | Checks after each episode completes | Coarse-grained control, batch updates |

The default hook is `"on_timestep_end"`, providing timestep-level update control.

```python
# Example configurations
timestep_strategy = UpdateStrategy(frequency=5, hook="on_timestep_end")    # Every 5 timesteps
episode_strategy = UpdateStrategy(frequency=2, hook="on_episode_end")      # Every 2 episodes
```

Sources: [src/mpcrl/core/update.py:29-36](), [src/mpcrl/core/update.py:39-44]()

## Update Frequency Control

The `frequency` parameter controls how often updates occur relative to the hook events. The internal `_update_cycle` uses a `bool_cycle(frequency)` pattern that creates a repeating sequence of `False` values followed by one `True` value.

**Update Frequency Pattern**
```mermaid
sequenceDiagram
    participant Hook as "Hook Event"
    participant Strategy as "UpdateStrategy"
    participant Cycle as "_update_cycle"
    participant Agent as "Agent"
    
    Note over Hook,Agent: frequency = 3 example
    
    Hook->>Strategy: can_update()
    Strategy->>Cycle: next()
    Cycle->>Strategy: False
    Strategy->>Agent: False (no update)
    
    Hook->>Strategy: can_update()
    Strategy->>Cycle: next()
    Cycle->>Strategy: False
    Strategy->>Agent: False (no update)
    
    Hook->>Strategy: can_update()
    Strategy->>Cycle: next()
    Cycle->>Strategy: True
    Strategy->>Agent: True (update now)
    
    Note over Hook,Agent: Pattern repeats: F, F, T, F, F, T, ...
```

Sources: [src/mpcrl/core/update.py:47-49](), [src/mpcrl/core/update.py:51-68]()

## Skipping Initial Updates

The `skip_first` parameter allows delaying updates at the beginning of training. This is particularly useful when experience buffers need time to accumulate sufficient data before meaningful updates can occur.

The implementation prepends `skip_first * frequency` `False` values to the update cycle, effectively skipping the first `skip_first` update opportunities.

```python
# Skip first 10 update opportunities, then update every 5 timesteps
strategy = UpdateStrategy(frequency=5, skip_first=10, hook="on_timestep_end")
# First 50 calls to can_update() return False, then normal 5-step cycle begins
```

**Skip Pattern Visualization**
```mermaid
graph LR
    subgraph "Skip Phase"
        S1["False"] --> S2["False"] --> S3["..."] --> SN["False"]
    end
    
    subgraph "Normal Cycle"
        N1["False"] --> N2["False"] --> N3["True"] --> N4["False"]
    end
    
    SN --> N1
    N4 --> N1
    
    S1 -.-> |"skip_first * frequency calls"| SN
    N1 -.-> |"bool_cycle(frequency)"| N4
```

Sources: [src/mpcrl/core/update.py:25-28](), [src/mpcrl/core/update.py:47-49]()

## Integration with Learning Process

Update strategies coordinate with other core components to manage the learning process. The `can_update()` method is typically called by RL agents during their training loops to determine when parameter updates should occur.

**Learning Loop Integration**
```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "RlLearningAgent"
    participant Strategy as "UpdateStrategy"
    participant Experience as "ExperienceReplay"
    participant Params as "LearnableParametersDict"
    
    loop Training Steps
        Env->>Agent: state, reward, done
        Agent->>Agent: select_action()
        Agent->>Experience: store_transition()
        
        alt Hook matches current event
            Agent->>Strategy: can_update()
            Strategy->>Agent: boolean decision
            
            alt Update required
                Agent->>Experience: sample()
                Agent->>Agent: compute_gradients()
                Agent->>Params: update_values()
            end
        end
    end
```

The `can_update()` method has side effects - it advances the internal iterator state, so consecutive calls may return different values. This design ensures that the update pattern progresses correctly through the training process.

Sources: [src/mpcrl/core/update.py:51-68](), [src/mpcrl/core/experience.py:76-97](), [src/mpcrl/core/parameters.py:204-239]()

## Common Update Patterns

| Pattern | Configuration | Use Case |
|---------|---------------|----------|
| Every step | `UpdateStrategy(1, "on_timestep_end")` | Online learning, immediate updates |
| Every N steps | `UpdateStrategy(N, "on_timestep_end")` | Batch updates, computational efficiency |
| End of episode | `UpdateStrategy(1, "on_episode_end")` | Episode-based algorithms |
| Every N episodes | `UpdateStrategy(N, "on_episode_end")` | Periodic episode updates |
| Delayed start | `UpdateStrategy(N, skip_first=K)` | Wait for experience buffer to fill |

The `UpdateStrategy` class provides iterator protocol support, allowing direct iteration over update decisions if needed for advanced use cases.

Sources: [src/mpcrl/core/update.py:70-75]()

---

# Page: Agents

# Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/lstd_dpg.py](src/mpcrl/agents/lstd_dpg.py)
- [src/mpcrl/agents/lstd_q_learning.py](src/mpcrl/agents/lstd_q_learning.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_agent.py](tests/test_agent.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers the reinforcement learning agents available in the mpcrl library. These agents implement Model Predictive Control-based Reinforcement Learning algorithms, where MPC controllers serve as both policy providers and function approximators. The agents learn to optimize MPC parameters through various RL approaches including Q-learning, deterministic policy gradients, and gradient-free optimization.

For information about base agent classes and their common functionality, see [Base Agent Classes](#3.1). For detailed coverage of specific optimization algorithms used by agents, see [Optimization](#5).

## Agent Class Hierarchy

The mpcrl library implements a structured hierarchy of agent classes that provides increasingly specialized functionality for reinforcement learning with MPC.

```mermaid
classDiagram
    class Agent {
        +Mpc V
        +Mpc Q  
        +state_value()
        +action_value()
        +evaluate()
    }
    
    class LearningAgent {
        +LearnableParametersDict learnable_parameters
        +ExperienceReplay experience
        +ExplorationStrategy exploration
        +store_experience()
        +update()*
        +train_one_episode()*
    }
    
    class RlLearningAgent {
        +float discount_factor
        +GradientBasedOptimizer optimizer
        +UpdateStrategy update_strategy
        +WarmStartStrategy warmstart
        +train()
        +train_offpolicy()
    }
    
    class LstdQLearningAgent {
        +str hessian_type
        +list td_errors
        +train_one_episode()
        +train_one_rollout()
        +update()
    }
    
    class LstdDpgAgent {
        +int rollout_length
        +list policy_performances
        +list policy_gradients
        +train_one_episode()
        +update()
    }
    
    class GlobOptLearningAgent {
        +train_one_episode()
        +update()
    }
    
    Agent <|-- LearningAgent
    LearningAgent <|-- RlLearningAgent
    RlLearningAgent <|-- LstdQLearningAgent
    RlLearningAgent <|-- LstdDpgAgent
    RlLearningAgent <|-- GlobOptLearningAgent
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:33-35](), [src/mpcrl/agents/lstd_dpg.py:36](), [tests/test_agent.py:91-97](), [tests/test_agent.py:444-470]()

## Main Agent Types

The library provides three primary reinforcement learning agents, each implementing different approaches to learning optimal MPC parameters.

| Agent | Algorithm | Learning Approach | Primary Use Case |
|-------|-----------|-------------------|------------------|
| `LstdQLearningAgent` | Q-Learning with LSTD | Value-based, TD learning | On-policy and off-policy learning |
| `LstdDpgAgent` | Deterministic Policy Gradient | Policy gradient with LSTD | On-policy learning with exploration |
| `GlobOptLearningAgent` | Gradient-free optimization | Ask-tell interface | Bayesian optimization, derivative-free |

### LstdQLearningAgent

The `LstdQLearningAgent` implements second-order Least-Squares Temporal Difference Q-learning. It learns action-value functions through temporal difference errors and supports both first-order and second-order optimization.

**Key Features:**
- Supports three hessian computation modes: `"none"`, `"approx"`, `"full"` [src/mpcrl/agents/lstd_q_learning.py:97-103]()
- Records temporal difference errors when `record_td_errors=True` [src/mpcrl/agents/lstd_q_learning.py:104-106]()
- Handles both on-policy episodes and off-policy rollouts [src/mpcrl/agents/lstd_q_learning.py:176-237]()
- Uses NLP sensitivity analysis for gradient computation [src/mpcrl/agents/lstd_q_learning.py:239-357]()

### LstdDpgAgent

The `LstdDpgAgent` implements Deterministic Policy Gradient learning with LSTD. It requires exploration and learns through rollout-based training with policy gradient estimation.

**Key Features:**
- Mandatory exploration requirement [src/mpcrl/agents/lstd_dpg.py:183-184]()
- Configurable rollout length for trajectory collection [src/mpcrl/agents/lstd_dpg.py:106-113]()
- Natural policy gradient support via Fisher information matrix [src/mpcrl/agents/lstd_dpg.py:99-105]()
- State feature functions for value approximation [src/mpcrl/agents/lstd_dpg.py:122-131]()

### GlobOptLearningAgent

The `GlobOptLearningAgent` supports gradient-free optimization methods through an ask-tell interface, enabling integration with Bayesian optimization and other derivative-free methods.

**Key Features:**
- Compatible with external optimization libraries like BoTorch [tests/test_examples.py:228-233]()
- No gradient computation required
- Suitable for noisy or non-differentiable objectives

## Agent Component Integration

The following diagram shows how agents integrate with core mpcrl components to implement the complete RL training loop.

```mermaid
graph TB
    subgraph "Agent Core"
        Agent["Agent<br/>(Base Class)"]
        V["V: Mpc<br/>(State Value)"]
        Q["Q: Mpc<br/>(Action Value)"]
    end
    
    subgraph "Learning Components"
        LP["LearnableParametersDict<br/>(θ parameters)"]
        ER["ExperienceReplay<br/>(Memory buffer)"]
        ES["ExplorationStrategy<br/>(ε-greedy, OU, etc)"]
        US["UpdateStrategy<br/>(Update frequency)"]
    end
    
    subgraph "Optimization"
        OPT["GradientBasedOptimizer<br/>(Adam, Newton, etc)"]
        SENS["NlpSensitivity<br/>(Gradient computation)"]
    end
    
    subgraph "MPC Integration"
        WS["WarmStartStrategy<br/>(Solver initialization)"]
        PARS["Fixed Parameters<br/>(Non-learnable)"]
    end
    
    Agent --> V
    Agent --> Q
    Agent --> LP
    Agent --> ER
    Agent --> ES
    Agent --> US
    Agent --> OPT
    Agent --> WS
    Agent --> PARS
    
    V --> SENS
    Q --> SENS
    OPT --> LP
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:126-160](), [src/mpcrl/agents/lstd_dpg.py:158-200](), [tests/test_examples.py:66-98]()

## Training Methods

Agents provide multiple training interfaces to accommodate different learning scenarios and data availability.

### Episode-Based Training

All agents support `train()` for standard episodic RL training where the agent interacts with an environment:

```python
# Standard training loop
returns = agent.train(env=environment, episodes=100, seed=42)
```

### Off-Policy Training

The `LstdQLearningAgent` supports `train_offpolicy()` for learning from pre-collected data:

```python
# Off-policy training from rollouts
agent.train_offpolicy(episode_rollouts=rollout_generator, seed=42)
```

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:219-237](), [tests/test_examples.py:295-297]()

### Rollout-Based Training

The `LstdDpgAgent` operates on rollouts within episodes, collecting trajectory data before parameter updates:

- Configurable `rollout_length` parameter [src/mpcrl/agents/lstd_dpg.py:174]()  
- Automatic rollout consolidation [src/mpcrl/agents/lstd_dpg.py:350-366]()
- Policy performance tracking [src/mpcrl/agents/lstd_dpg.py:219-224]()

## Parameter Updates and Optimization

Agents use sophisticated parameter update mechanisms that combine temporal difference learning with second-order optimization methods.

### Update Strategies

All learning agents use `UpdateStrategy` objects to control when parameter updates occur:

- Timestep-based updates: `UpdateStrategy(n, "on_timestep_end")`
- Episode-based updates: `UpdateStrategy(n, "on_episode_end")`

### Hessian Computation Types

The Q-learning agent supports multiple hessian computation approaches for second-order optimization:

| Type | Description | Performance | Accuracy |
|------|-------------|-------------|----------|
| `"none"` | First-order only | Fast | Lower |
| `"approx"` | Approximate hessian via NLP sensitivity | Medium | Good |
| `"full"` | Full hessian with KKT conditions | Slow | Highest |

**Sources:** [src/mpcrl/agents/lstd_q_learning.py:239-357](), [src/mpcrl/agents/lstd_dpg.py:299-348]()

---

# Page: Base Agent Classes

# Base Agent Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/common/agent.py](src/mpcrl/agents/common/agent.py)
- [src/mpcrl/agents/common/globopt_learning_agent.py](src/mpcrl/agents/common/globopt_learning_agent.py)
- [src/mpcrl/agents/common/learning_agent.py](src/mpcrl/agents/common/learning_agent.py)
- [src/mpcrl/agents/common/rl_learning_agent.py](src/mpcrl/agents/common/rl_learning_agent.py)
- [src/mpcrl/core/warmstart.py](src/mpcrl/core/warmstart.py)
- [src/mpcrl/wrappers/agents/evaluate.py](src/mpcrl/wrappers/agents/evaluate.py)

</details>



This document covers the foundational agent class hierarchy in the mpcrl library, focusing on the abstract base classes that define the core agent functionality and learning interfaces. This includes `Agent`, `LearningAgent`, `RlLearningAgent`, and `GlobOptLearningAgent` classes that provide the scaffolding for all MPC-based reinforcement learning agents.

For information about specific agent implementations like LSTD Q-learning and DPG agents, see [Q-Learning Agent](#3.2) and [DPG Agent](#3.3). For gradient-free optimization agents, see [Global Optimization Agent](#3.4).

## Agent Class Hierarchy

The mpcrl library uses a hierarchical design where each level adds specific capabilities while maintaining the core MPC-based policy functionality.

```mermaid
classDiagram
    class Agent {
        +Mpc V
        +Mpc Q  
        +ExplorationStrategy exploration
        +WarmStartStrategy warmstart
        +state_value(state) tuple[action, Solution]
        +action_value(state, action) Solution
        +evaluate(env, episodes) NDArray
        +reset(seed)
        -_solve_mpc(mpc, state, action) Solution
        -_setup_V_and_Q() tuple[Mpc, Mpc]
    }
    
    class LearningAgent {
        <<abstract>>
        +ExperienceReplay experience
        +UpdateStrategy update_strategy  
        +LearnableParametersDict learnable_parameters
        +train(env, episodes) NDArray
        +train_offpolicy(rollouts)
        +store_experience(item)
        +update()* Optional[str]
        #train_one_episode()* float
        #train_one_rollout()*
    }
    
    class RlLearningAgent {
        <<abstract>>
        +float discount_factor
        +GradientBasedOptimizer optimizer
    }
    
    class GlobOptLearningAgent {
        +GradientFreeOptimizer optimizer
        +train_one_episode(env, episode, state) float
        +update() Optional[str]
    }
    
    Agent <|-- LearningAgent
    LearningAgent <|-- RlLearningAgent  
    LearningAgent <|-- GlobOptLearningAgent
    
    class AgentCallbackMixin {
        +on_training_start()
        +on_episode_start()
        +on_episode_end()
        +on_timestep_end()
        +on_mpc_failure()
    }
    
    class LearningAgentCallbackMixin {
        +on_update()
        +on_update_failure()
    }
    
    Agent --|> AgentCallbackMixin
    LearningAgent --|> LearningAgentCallbackMixin
```

**Sources:** [src/mpcrl/agents/common/agent.py:39-611](), [src/mpcrl/agents/common/learning_agent.py:20-346](), [src/mpcrl/agents/common/rl_learning_agent.py:11-49](), [src/mpcrl/agents/common/globopt_learning_agent.py:14-96]()

## Base Agent Class

The `Agent` class serves as the foundation for all MPC-based agents, providing core functionality for policy evaluation and MPC problem solving without any learning capabilities.

### Core Components

| Component | Type | Purpose |
|-----------|------|---------|
| `V` | `Mpc[SymType]` | State value function approximator V_θ(s) |
| `Q` | `Mpc[SymType]` | Action value function approximator Q_θ(s,a) |
| `exploration` | `ExplorationStrategy` | Strategy for policy exploration |
| `warmstart` | `WarmStartStrategy` | NLP solver initialization strategy |

The agent automatically constructs two MPC problems from the base MPC controller:
- **V function**: Used for policy evaluation via `state_value()`
- **Q function**: Used for action-value evaluation via `action_value()`

### Key Methods

**Policy Evaluation**
- `state_value(state, deterministic=False)` - Computes optimal action and value for given state
- `action_value(state, action)` - Evaluates Q-function for state-action pair  
- `evaluate(env, episodes)` - Runs full environment evaluation

**MPC Setup**
- `_setup_V_and_Q()` - Creates V and Q function approximators from base MPC
- `_solve_mpc()` - Core MPC solving with warmstart and parameter handling

```mermaid
flowchart TD
    MPC["Base MPC Controller"] --> SETUP["_setup_V_and_Q()"]
    SETUP --> V_MPC["V: State Value MPC<br/>V_θ(s)"]
    SETUP --> Q_MPC["Q: Action Value MPC<br/>Q_θ(s,a)"]
    
    V_MPC --> STATE_VALUE["state_value()"]
    Q_MPC --> ACTION_VALUE["action_value()"]
    
    STATE_VALUE --> SOLVE["_solve_mpc()"]
    ACTION_VALUE --> SOLVE
    
    SOLVE --> WARMSTART["WarmStartStrategy"]
    SOLVE --> EXPLORATION["ExplorationStrategy"] 
    SOLVE --> PARAMS["Fixed Parameters"]
    
    SOLVE --> SOLUTION["CasADi Solution"]
```

**Sources:** [src/mpcrl/agents/common/agent.py:39-171](), [src/mpcrl/agents/common/agent.py:552-591](), [src/mpcrl/agents/common/agent.py:250-354]()

## LearningAgent Abstract Class

`LearningAgent` extends `Agent` with learning capabilities, experience storage, and parameter updates. It provides the framework for both on-policy and off-policy learning algorithms.

### Learning Infrastructure

| Component | Type | Purpose |
|-----------|------|---------|
| `learnable_parameters` | `LearnableParametersDict` | MPC parameters θ to be optimized |
| `experience` | `ExperienceReplay[ExpType]` | Memory buffer for training data |
| `update_strategy` | `UpdateStrategy` | Controls when parameter updates occur |

### Training Interface

The class provides two training paradigms:

**On-Policy Training**
- `train(env, episodes)` - Main training loop
- `train_one_episode()` - Abstract method for single episode (must implement)

**Off-Policy Training**  
- `train_offpolicy(episode_rollouts)` - Training from pre-collected data
- `train_one_rollout()` - Abstract method for rollout processing (must implement)

### Abstract Methods

Subclasses must implement:
- `update()` - Core parameter update logic based on learning algorithm
- At least one of `train_one_episode()` or `train_one_rollout()` depending on learning paradigm

```mermaid
sequenceDiagram
    participant ENV as "Environment"
    participant AGENT as "LearningAgent"
    participant EXP as "ExperienceReplay" 
    participant UPDATE as "UpdateStrategy"
    participant PARAMS as "LearnableParameters"
    
    Note over ENV,PARAMS: Training Loop
    
    loop Episodes
        ENV->>AGENT: reset() → initial_state
        
        loop Episode Steps  
            AGENT->>AGENT: state_value(state) → action
            AGENT->>ENV: step(action)
            ENV->>AGENT: next_state, reward, done
            
            AGENT->>EXP: store_experience(transition)
            AGENT->>UPDATE: can_update()?
            
            alt Update Required
                AGENT->>AGENT: update() → error_msg
                AGENT->>PARAMS: update parameter values
            end
        end
    end
```

**Sources:** [src/mpcrl/agents/common/learning_agent.py:20-88](), [src/mpcrl/agents/common/learning_agent.py:123-179](), [src/mpcrl/agents/common/learning_agent.py:295-306]()

## Specialized Learning Agent Classes

### RlLearningAgent

Abstract class for gradient-based reinforcement learning agents that use temporal difference learning with discount factors.

**Key Additions:**
- `discount_factor` - γ parameter for future reward discounting  
- `optimizer` - `GradientBasedOptimizer` for parameter updates
- Automatic optimizer-learnable parameter binding

### GlobOptLearningAgent  

Concrete class for gradient-free global optimization strategies using ask-tell interface.

**Key Characteristics:**
- Uses `GradientFreeOptimizer` with ask-tell pattern
- Fixed update strategy (every episode end)
- No experience replay requirement
- Simple objective: maximize cumulative episode reward

**Ask-Tell Workflow:**
1. `ask()` - Optimizer suggests new parameter values
2. `train_one_episode()` - Evaluate parameters on environment  
3. `tell()` - Report objective value back to optimizer

```mermaid
flowchart LR
    subgraph "RlLearningAgent"
        GAMMA["discount_factor γ"]
        GRAD_OPT["GradientBasedOptimizer"]
        TD["Temporal Difference<br/>Learning"]
    end
    
    subgraph "GlobOptLearningAgent"  
        ASK["ask() → θ_new"]
        EVAL["Evaluate θ_new<br/>on Environment"]
        TELL["tell(θ_new, reward)"]
        
        ASK --> EVAL
        EVAL --> TELL  
        TELL --> ASK
    end
    
    subgraph "LearningAgent Base"
        EXP_REPLAY["ExperienceReplay"]
        UPDATE_STRAT["UpdateStrategy"] 
        LEARNABLE["LearnableParameters"]
    end
    
    RlLearningAgent --> LearningAgent
    GlobOptLearningAgent --> LearningAgent
```

**Sources:** [src/mpcrl/agents/common/rl_learning_agent.py:11-49](), [src/mpcrl/agents/common/globopt_learning_agent.py:14-48](), [src/mpcrl/agents/common/globopt_learning_agent.py:90-96]()

## Key Relationships and Integration Points

### Parameter Management Integration

The agent hierarchy integrates with the core parameter system through method overrides:

```mermaid
flowchart TD
    GET_PARAMS["_get_parameters()"] --> AGENT_IMPL["Agent: returns fixed_parameters"]
    GET_PARAMS --> LEARNING_IMPL["LearningAgent: merges fixed + learnable"]
    
    AGENT_IMPL --> MPC_SOLVE["MPC Solver"]
    LEARNING_IMPL --> MPC_SOLVE
    
    LEARNABLE_DICT["LearnableParametersDict"] --> LEARNING_IMPL
    FIXED_DICT["fixed_parameters"] --> AGENT_IMPL
    FIXED_DICT --> LEARNING_IMPL
```

### Callback System Integration

All agents inherit callback capabilities for monitoring and extending functionality:

| Callback Hook | Trigger | Purpose |
|---------------|---------|---------|
| `on_training_start` | Training begins | Setup logging, metrics |
| `on_episode_start` | Episode begins | Initialize episode state |
| `on_timestep_end` | After env.step() | Trigger updates, logging |  
| `on_episode_end` | Episode completes | Episode-level updates |
| `on_update` | Parameter update | Log parameter changes |
| `on_mpc_failure` | MPC solver fails | Error handling, recovery |

### Wrapper Compatibility

The agent base classes are designed to work seamlessly with the wrapper system (see [Agent Wrappers](#7.1)):
- `unwrapped` property for accessing base agent
- `is_wrapped()` method for wrapper detection  
- Callback hook system supports wrapper chaining

**Sources:** [src/mpcrl/agents/common/agent.py:172-186](), [src/mpcrl/agents/common/learning_agent.py:307-346](), [src/mpcrl/wrappers/agents/evaluate.py:16-118]()

---

# Page: Q-Learning Agent

# Q-Learning Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/lstd_dpg.py](src/mpcrl/agents/lstd_dpg.py)
- [src/mpcrl/agents/lstd_q_learning.py](src/mpcrl/agents/lstd_q_learning.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers the `LstdQLearningAgent` class, which implements second-order Least-Squares Temporal Difference (LSTD) Q-learning for MPC-based reinforcement learning. This agent uses an MPC controller as both policy provider and function approximator, learning optimal parameters through temporal difference error minimization.

For information about the base agent hierarchy, see [Base Agent Classes](#3.1). For alternative RL approaches, see [DPG Agent](#3.3) and [Global Optimization Agent](#3.4).

## Core Algorithm

The `LstdQLearningAgent` implements Q-learning with MPC function approximation. The agent learns by minimizing the temporal difference (TD) error between predicted and observed action-values:

**TD Error**: `δ = r + γV(s') - Q(s,a)`

Where:
- `r` is the immediate reward
- `γ` is the discount factor  
- `V(s')` is the state value of the next state
- `Q(s,a)` is the action-value of the current state-action pair

The agent uses gradient-based optimization to update MPC parameters `θ` based on the gradient of the TD error with respect to these parameters.

```mermaid
graph TD
    subgraph "Q-Learning Algorithm Flow"
        MPC_V["`MPC.state_value(s)`<br/>→ V(s), action"]
        MPC_Q["`MPC.action_value(s,a)`<br/>→ Q(s,a)"]
        TD_ERROR["`TD Error Calculation`<br/>δ = r + γV(s') - Q(s,a)"]
        GRADIENT["`Sensitivity Analysis`<br/>∇Q(s,a) w.r.t. θ"]
        EXPERIENCE["`Experience Storage`<br/>δ * ∇Q(s,a)"]
        UPDATE["`Parameter Update`<br/>θ ← optimizer.update()"]
    end
    
    MPC_V --> MPC_Q
    MPC_Q --> TD_ERROR
    MPC_Q --> GRADIENT
    TD_ERROR --> EXPERIENCE
    GRADIENT --> EXPERIENCE
    EXPERIENCE --> UPDATE
    UPDATE --> MPC_V
```

Sources: [src/mpcrl/agents/lstd_q_learning.py:195-217](), [src/mpcrl/agents/lstd_q_learning.py:359-382]()

## Class Structure and Configuration

The `LstdQLearningAgent` inherits from `RlLearningAgent` and provides extensive configuration options for different learning scenarios.

### Core Components

| Component | Type | Description |
|-----------|------|-------------|
| `mpc` | `Mpc[SymType]` | MPC controller providing V(s) and Q(s,a) |
| `optimizer` | `GradientBasedOptimizer` | Parameter update algorithm |
| `learnable_parameters` | `LearnableParametersDict` | MPC parameters to learn |
| `discount_factor` | `float` | Reward discount factor γ |
| `update_strategy` | `UpdateStrategy` | When to update parameters |

### Hessian Computation Options

The agent supports three hessian computation modes via the `hessian_type` parameter:

| Type | Description | Order | Computational Cost |
|------|-------------|-------|-------------------|
| `"none"` | First-order only | 1st | Low |
| `"approx"` | Approximate hessian | 2nd | Medium |
| `"full"` | Full second-order | 2nd | High |

```mermaid
graph LR
    subgraph "LstdQLearningAgent Configuration"
        AGENT["`LstdQLearningAgent`"]
        
        subgraph "Required Components"
            MPC["`Mpc[SymType]`"]
            OPT["`GradientBasedOptimizer`"]
            PARAMS["`LearnableParametersDict`"]
            UPDATE_STRAT["`UpdateStrategy`"]
        end
        
        subgraph "Optional Components"
            EXPLORE["`ExplorationStrategy`"]
            EXP["`ExperienceReplay[ExpType]`"]
            WARMSTART["`WarmStartStrategy`"]
        end
        
        subgraph "Configuration Options"
            HESS_TYPE["`hessian_type`<br/>none|approx|full"]
            RECORD_TD["`record_td_errors: bool`"]
            USE_LAST["`use_last_action_on_fail`"]
            REMOVE_BOUNDS["`remove_bounds_on_initial_action`"]
        end
    end
    
    AGENT --> MPC
    AGENT --> OPT
    AGENT --> PARAMS
    AGENT --> UPDATE_STRAT
    AGENT --> EXPLORE
    AGENT --> EXP
    AGENT --> WARMSTART
    AGENT --> HESS_TYPE
    AGENT --> RECORD_TD
    AGENT --> USE_LAST
    AGENT --> REMOVE_BOUNDS
```

Sources: [src/mpcrl/agents/lstd_q_learning.py:126-160](), [src/mpcrl/agents/lstd_q_learning.py:97-124]()

## Training Modes

The agent supports both on-policy and off-policy training through different methods.

### On-Policy Training

The `train_one_episode` method implements on-policy learning where the agent interacts directly with the environment:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "LstdQLearningAgent"
    participant MPC as "MPC Controller"
    participant Exp as "Experience"
    participant Opt as "Optimizer"
    
    Note over Env,Opt: Episode Training Loop
    
    loop Episode Steps
        Agent->>MPC: state_value(state)
        MPC->>Agent: action, V(s)
        Agent->>Env: step(action)
        Env->>Agent: next_state, reward
        
        Agent->>MPC: action_value(state, action)
        MPC->>Agent: Q(s,a), gradients
        
        Agent->>MPC: state_value(next_state)
        MPC->>Agent: V(s')
        
        Agent->>Agent: compute TD error
        Agent->>Exp: store(gradients, hessians)
        
        opt Update Check
        Agent->>Exp: sample()
        Agent->>Opt: update(gradient, hessian?)
        Opt->>Agent: updated parameters
    end
```

### Off-Policy Training

The `train_one_rollout` method enables learning from pre-collected trajectories:

```mermaid
graph TD
    subgraph "Off-Policy Training Process"
        ROLLOUT["`Rollout Data`<br/>(s, a, r, s') tuples"]
        COMPUTE_Q["`MPC.action_value(s, a)`<br/>→ Q(s,a)"]
        COMPUTE_V["`MPC.state_value(s')`<br/>→ V(s')"]
        TD_CALC["`TD Error`<br/>r + γV(s') - Q(s,a)"]
        STORE["`Experience Storage`<br/>gradients + hessians"]
    end
    
    ROLLOUT --> COMPUTE_Q
    ROLLOUT --> COMPUTE_V
    COMPUTE_Q --> TD_CALC
    COMPUTE_V --> TD_CALC
    TD_CALC --> STORE
```

Sources: [src/mpcrl/agents/lstd_q_learning.py:176-217](), [src/mpcrl/agents/lstd_q_learning.py:219-238]()

## Experience Storage Format

The Q-learning agent stores different types of experience data depending on the hessian computation mode:

### Experience Types

```python
# First-order (hessian_type="none")
ExpType = npt.NDArray[np.floating]  # Just gradients

# Second-order (hessian_type="approx" or "full") 
ExpType = tuple[
    npt.NDArray[np.floating],  # gradients
    npt.NDArray[np.floating]   # hessians
]
```

### Storage Process

The `_try_store_experience` method handles the storage logic:

1. **Success Check**: Only store if both V(s) and Q(s,a) solved successfully
2. **TD Error Calculation**: `td_error = cost + γ * V(s') - Q(s,a)`
3. **Gradient Computation**: `gradient = -td_error * ∇Q(s,a)`
4. **Hessian Computation** (if enabled): `hessian = ∇Q(s,a) ⊗ ∇Q(s,a) - td_error * ∇²Q(s,a)`

```mermaid
graph TD
    subgraph "Experience Storage Logic"
        SUCCESS_CHECK{"`Both V(s) and Q(s,a)`<br/>successful?"}
        TD_CALC["`TD Error`<br/>δ = r + γV(s') - Q(s,a)"]
        GRAD_CALC["`Gradient`<br/>∇Q = -δ * ∂Q/∂θ"]
        
        HESS_CHECK{"`hessian_type`<br/>== 'none'?"}
        FIRST_ORDER["`Store Gradient Only`<br/>experience.store(∇Q)"]
        HESS_CALC["`Hessian`<br/>∇²Q = ∇Q⊗∇Q - δ*∂²Q/∂θ²"]
        SECOND_ORDER["`Store Both`<br/>experience.store((∇Q, ∇²Q))"]
        
        RECORD_TD{"`record_td_errors`<br/>enabled?"}
        SAVE_TD["`td_errors.append(δ)`"]
    end
    
    SUCCESS_CHECK -->|Yes| TD_CALC
    SUCCESS_CHECK -->|No| RECORD_TD
    TD_CALC --> GRAD_CALC
    GRAD_CALC --> HESS_CHECK
    HESS_CHECK -->|Yes| FIRST_ORDER
    HESS_CHECK -->|No| HESS_CALC
    HESS_CALC --> SECOND_ORDER
    FIRST_ORDER --> RECORD_TD
    SECOND_ORDER --> RECORD_TD
    RECORD_TD -->|Yes| SAVE_TD
```

Sources: [src/mpcrl/agents/lstd_q_learning.py:359-382](), [src/mpcrl/agents/lstd_q_learning.py:28-30]()

## Sensitivity Analysis and Gradient Computation

The agent uses CasADi's `NlpSensitivity` class to compute gradients and hessians of the Q-function with respect to learnable parameters.

### Sensitivity Function Initialization

The `_init_sensitivity` method creates specialized functions for different hessian types:

| Hessian Type | Computation | Output |
|--------------|-------------|---------|
| `"none"` | `∇Q = ∂L/∂θ` | Gradient only |
| `"approx"` | `∇²Q ≈ ∂²L/∂θ²` | Gradient + approximate hessian |
| `"full"` | `∇²Q = ∂²L/∂θ² + ∂L/∂y * ∂²y/∂θ²` | Gradient + full hessian |

### Sensitivity Computation Process

```mermaid
graph TD
    subgraph "Sensitivity Analysis Setup"
        NLP["`Q-function NLP`<br/>nlp = mpc.Q.nlp"]
        THETA["`Parameter Vector`<br/>θ = vvcat(params.values())"]
        SNLP["`NlpSensitivity`<br/>snlp = NlpSensitivity(nlp, θ)"]
        
        GRAD["`Gradient`<br/>∂Q/∂θ = snlp.jacobian('L-p')"]
        
        HESS_TYPE{"`hessian_type`"}
        
        APPROX_HESS["`Approximate Hessian`<br/>∂²Q/∂θ² = snlp.hessian('L-pp')"]
        
        FULL_HESS["`Full Hessian`<br/>+ sensitivity chain rule"]
        
        FUNC["`CasADi Function`<br/>sensitivity(x, p, lam_g)"]
    end
    
    NLP --> SNLP
    THETA --> SNLP
    SNLP --> GRAD
    SNLP --> HESS_TYPE
    HESS_TYPE -->|"approx"| APPROX_HESS
    HESS_TYPE -->|"full"| FULL_HESS
    GRAD --> FUNC
    APPROX_HESS --> FUNC
    FULL_HESS --> FUNC
```

Sources: [src/mpcrl/agents/lstd_q_learning.py:239-357]()

## Parameter Updates

The `update` method processes stored experience and computes parameter updates:

### Update Process

1. **Sample Experience**: Get batch from experience replay
2. **Aggregate Gradients**: Compute mean gradient across samples
3. **Aggregate Hessians** (if applicable): Compute mean hessian across samples  
4. **Optimizer Update**: Pass gradients/hessians to optimizer

```python
# Simplified update logic
def update(self) -> Optional[str]:
    sample = self.experience.sample()
    if self.hessian_type == "none":
        gradient = np.mean(list(sample), 0)
        return self.optimizer.update(gradient)
    
    gradients, hessians = zip(*sample)
    gradient = np.mean(gradients, 0)
    hessian = np.mean(hessians, 0)
    return self.optimizer.update(gradient, hessian)
```

### Integration with Optimizers

The agent works with any `GradientBasedOptimizer`, supporting both first and second-order methods:

| Optimizer | Order | Hessian Requirement |
|-----------|-------|-------------------|
| `GradientDescent` | 1st | `hessian_type="none"` |
| `Adam` | 1st | `hessian_type="none"` |
| `RMSprop` | 1st | `hessian_type="none"` |
| `NewtonMethod` | 2nd | `hessian_type="approx"` or `"full"` |

Sources: [src/mpcrl/agents/lstd_q_learning.py:165-174]()

## Usage Examples

The agent is commonly used with wrapper classes for enhanced functionality:

```python
# Example from tests showing typical setup
agent = Log(
    RecordUpdates(
        LstdQLearningAgent(
            update_strategy=1,
            mpc=mpc,
            learnable_parameters=learnable_pars,
            discount_factor=0.99,
            optimizer=NewtonMethod(learning_rate=5e-2),
            hessian_type="approx",
            record_td_errors=True,
        )
    ),
    level=logging.DEBUG,
    log_frequencies={"on_timestep_end": 100},
)
```

Sources: [tests/test_examples.py:76-93](), [tests/test_examples.py:269-289]()

---

# Page: DPG Agent

# DPG Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/lstd_dpg.py](src/mpcrl/agents/lstd_dpg.py)
- [src/mpcrl/agents/lstd_q_learning.py](src/mpcrl/agents/lstd_q_learning.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



The DPG (Deterministic Policy Gradient) Agent implements the Least-Squares Temporal Difference Deterministic Policy Gradient algorithm for learning MPC parameters through rollout-based policy gradient estimation. This agent directly optimizes the policy by estimating policy gradients using the CAFA (Critic-Actor-Function-Approximation) approach and temporal difference learning.

For information about Q-learning-based agents that learn action-value functions, see [Q-Learning Agent](#3.2). For gradient-free optimization approaches, see [Global Optimization Agent](#3.4).

## Core Architecture

The `LstdDpgAgent` extends the base RL learning agent to implement deterministic policy gradient learning with mandatory exploration. Unlike Q-learning agents that learn from individual state-action transitions, the DPG agent operates on complete rollouts to estimate policy gradients.

```mermaid
graph TB
    subgraph "LstdDpgAgent Class Structure"
        LSTD_DPG["LstdDpgAgent"]
        RL_BASE["RlLearningAgent"]
        AGENT_BASE["Agent"]
        
        LSTD_DPG --> RL_BASE
        RL_BASE --> AGENT_BASE
    end
    
    subgraph "Core Components"
        MPC["Mpc[SymType]"]
        OPTIMIZER["GradientBasedOptimizer"]
        EXPLORATION["ExplorationStrategy"]
        EXPERIENCE["ExperienceReplay[ExpType]"]
        SENSITIVITY["_sensitivity function"]
        PHI["_Phi (state features)"]
    end
    
    subgraph "Experience Structure"
        EXP_TYPE["ExpType tuple"]
        COSTS["rollout costs"]
        PHI_STATES["state features Phi(s)"]
        PSI["action features Psi(s,a)"]
        DPIDTHETA["policy gradients"]
        CAFA_V["CAFA weight v"]
        
        EXP_TYPE --> COSTS
        EXP_TYPE --> PHI_STATES
        EXP_TYPE --> PSI
        EXP_TYPE --> DPIDTHETA
        EXP_TYPE --> CAFA_V
    end
    
    LSTD_DPG --> MPC
    LSTD_DPG --> OPTIMIZER
    LSTD_DPG --> EXPLORATION
    LSTD_DPG --> EXPERIENCE
    LSTD_DPG --> SENSITIVITY
    LSTD_DPG --> PHI
    
    EXPERIENCE --> EXP_TYPE
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:36-156]()

## Training Process

The DPG agent follows a rollout-based training paradigm where complete trajectories are collected and used to estimate policy gradients through the CAFA approach.

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Agent as "LstdDpgAgent"
    participant MPC as "MPC Controller"
    participant Explore as "ExplorationStrategy"
    participant Memory as "ExperienceReplay"
    participant Optimizer as "GradientBasedOptimizer"
    
    Note over Env,Optimizer: Training Episode Loop
    
    loop Episode Steps
        Agent->>MPC: state_value(state) → action, solution
        Agent->>Explore: apply exploration → perturbed_action
        Agent->>Env: step(perturbed_action)
        Env->>Agent: new_state, cost, done
        
        Agent->>Agent: store in _rollout buffer
        
        alt Rollout Complete
            Agent->>Agent: _consolidate_rollout_into_memory()
            Agent->>Agent: compute Phi, Psi, dpidtheta, v
            Agent->>Memory: store_experience(rollout_data)
        end
        
        alt Update Required
            Agent->>Memory: sample() → rollout_batch
            Agent->>Agent: _estimate_gradient_update()
            Agent->>Agent: compute policy gradient & Fisher matrix
            Agent->>Optimizer: update(gradient, hessian)
            Optimizer->>Agent: updated parameters
            Agent->>MPC: update learnable parameters
        end
    end
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:236-297](), [src/mpcrl/agents/lstd_dpg.py:350-366]()

## Rollout Management

The DPG agent collects complete rollouts before processing them into experience replay memory. Each rollout is consolidated into features required for policy gradient estimation.

### Rollout Data Structure

| Component | Type | Description |
|-----------|------|-------------|
| `_rollout` | `nb.typed.List` | Temporary storage for current rollout |
| `rollout_length` | `int` | Steps per rollout (-1 for episodic) |
| `ExpType` | `tuple` | Consolidated rollout experience |

### Consolidation Process

```mermaid
graph LR
    subgraph "Rollout Collection"
        STEPS["Individual Steps"]
        STATE["s_t"]
        EXPLORATION["e_t (exploration)"]
        COST["l_t"]
        NEXT_STATE["s_{t+1}"]
        SOL_VALS["solver values"]
        
        STEPS --> STATE
        STEPS --> EXPLORATION
        STEPS --> COST
        STEPS --> NEXT_STATE
        STEPS --> SOL_VALS
    end
    
    subgraph "Consolidation (_consolidate_rollout)"
        ARRAYS["Arrays N, S, E, L, vals"]
        PHI_COMP["Phi computation"]
        DPIDTHETA_COMP["dpidtheta computation"]
        PSI_COMP["Psi computation"]
        CAFA_V["CAFA weight v"]
    end
    
    subgraph "Experience Storage"
        EXP_TUPLE["(L, Phi, Psi, dpidtheta, v)"]
        MEMORY["ExperienceReplay"]
    end
    
    STEPS --> ARRAYS
    ARRAYS --> PHI_COMP
    ARRAYS --> DPIDTHETA_COMP
    ARRAYS --> PSI_COMP
    ARRAYS --> CAFA_V
    
    PHI_COMP --> EXP_TUPLE
    DPIDTHETA_COMP --> EXP_TUPLE
    PSI_COMP --> EXP_TUPLE
    CAFA_V --> EXP_TUPLE
    
    EXP_TUPLE --> MEMORY
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:350-366](), [src/mpcrl/agents/lstd_dpg.py:368-387]()

## Policy Gradient Estimation

The agent uses the CAFA approach to estimate policy gradients through least-squares temporal difference learning. This involves computing weights for both the critic (v) and actor (w) components.

### Mathematical Components

```mermaid
graph TB
    subgraph "CAFA Weight Computation"
        PHI["Phi(s) - state features"]
        PSI["Psi(s,a) - action features"]
        COSTS["L - rollout costs"]
        GAMMA["γ - discount factor"]
        
        subgraph "Weight v Computation"
            V_RIDGE["Ridge regression"]
            V_EQ["-(Φ'(γΦ+ - Φ))v = Φ'L"]
            V_WEIGHT["v weights"]
        end
        
        subgraph "Weight w Computation"
            W_RIDGE["Ridge regression"]
            W_EQ["Ψ'Ψw = Ψ'(L + (γΦ+ - Φ)v)"]
            W_WEIGHT["w weights"]
        end
        
        subgraph "Policy Gradient"
            FISHER["Fisher matrix (optional)"]
            GRAD_EST["∇J(θ) estimation"]
        end
    end
    
    PHI --> V_EQ
    COSTS --> V_EQ
    GAMMA --> V_EQ
    V_EQ --> V_RIDGE
    V_RIDGE --> V_WEIGHT
    
    PSI --> W_EQ
    V_WEIGHT --> W_EQ
    W_EQ --> W_RIDGE
    W_RIDGE --> W_WEIGHT
    
    W_WEIGHT --> GRAD_EST
    PSI --> FISHER
    FISHER --> GRAD_EST
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:390-422](), [src/mpcrl/agents/lstd_dpg.py:424-453]()

## Configuration Parameters

The `LstdDpgAgent` requires specific configuration for rollout-based learning and exploration.

### Core Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `mpc` | `Mpc[SymType]` | MPC controller for policy |
| `exploration` | `ExplorationStrategy` | **Mandatory** exploration strategy |
| `rollout_length` | `int` | Steps per rollout (-1 for episodic) |
| `hessian_type` | `Literal["none", "natural"]` | Gradient vs natural policy gradient |
| `state_features` | `cs.Function` | Custom state feature function Φ(s) |
| `linsolver` | `Literal["csparse", "mldivide"]` | Linear solver for sensitivity |

### Specialized Features

```mermaid
graph LR
    subgraph "Feature Configuration"
        DEFAULT_PHI["Default: monomials ≤ degree 2"]
        CUSTOM_PHI["Custom state_features function"]
        MONOMIAL_BASIS["monomials_basis_function"]
    end
    
    subgraph "Solver Configuration"
        CSPARSE["csparse (default)"]
        MLDIVIDE["mldivide"]
        SENSITIVITY_COMP["_init_sensitivity()"]
    end
    
    subgraph "Recording Options"
        RECORD_PERF["record_policy_performance"]
        RECORD_GRAD["record_policy_gradient"]
        PERF_LIST["policy_performances list"]
        GRAD_LIST["policy_gradients list"]
    end
    
    DEFAULT_PHI --> MONOMIAL_BASIS
    CUSTOM_PHI --> SENSITIVITY_COMP
    CSPARSE --> SENSITIVITY_COMP
    MLDIVIDE --> SENSITIVITY_COMP
    
    RECORD_PERF --> PERF_LIST
    RECORD_GRAD --> GRAD_LIST
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:158-225](), [src/mpcrl/agents/lstd_dpg.py:203-207]()

## Integration with MPC

The DPG agent uses MPC as both policy provider and function approximator, requiring sensitivity computation for policy gradient estimation.

### Sensitivity Computation

The agent computes `dpidtheta` (∂π/∂θ) using NLP sensitivity analysis:

```mermaid
graph TB
    subgraph "Sensitivity Setup"
        NLP["MPC NLP problem"]
        THETA["learnable parameters θ"]
        U0["first actions u₀"]
        SNLP["NlpSensitivity"]
    end
    
    subgraph "Jacobian Computation"
        KT["Kt = ∂K/∂θ"]
        KY["Ky = ∂K/∂y"]
        DYDU0["∂y/∂u₀ sparsity"]
    end
    
    subgraph "Linear System"
        LINSOLVER["Linear solver"]
        DPIDTHETA["∂π/∂θ = -solve(Ky, Kt)ᵀ @ ∂y/∂u₀"]
        SENSITIVITY_FUNC["sensitivity function"]
    end
    
    NLP --> SNLP
    THETA --> SNLP
    SNLP --> KT
    SNLP --> KY
    U0 --> DYDU0
    
    KT --> LINSOLVER
    KY --> LINSOLVER
    DYDU0 --> DPIDTHETA
    LINSOLVER --> DPIDTHETA
    DPIDTHETA --> SENSITIVITY_FUNC
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:299-348]()

## Exploration Requirements

Unlike Q-learning agents, DPG agents **require** exploration to generate sufficient policy variation for gradient estimation.

### Exploration Validation

The agent validates exploration strategy during initialization:

```python
if exploration is None or isinstance(exploration, NoExploration):
    raise ValueError("DPG requires exploration, but none was provided.")
```

### Gradient-Based vs Action-Based Exploration

```mermaid
graph LR
    subgraph "Exploration Modes"
        GB_EXPLORE["Gradient-based exploration"]
        ACTION_EXPLORE["Action-based exploration"]
    end
    
    subgraph "Gradient-Based Flow"
        SOLVE_PERTURBED["solve with exploration"]
        SOLVE_CLEAN["solve without exploration"]
        CLEAN_ACTION["clean action for sensitivity"]
    end
    
    subgraph "Action-Based Flow"
        SOLVE_ONCE["solve once"]
        EXTRACT_CLEAN["extract clean action manually"]
        PERTURBED_ACTION["apply exploration to action"]
    end
    
    GB_EXPLORE --> SOLVE_PERTURBED
    GB_EXPLORE --> SOLVE_CLEAN
    SOLVE_CLEAN --> CLEAN_ACTION
    
    ACTION_EXPLORE --> SOLVE_ONCE
    SOLVE_ONCE --> EXTRACT_CLEAN
    EXTRACT_CLEAN --> PERTURBED_ACTION
```

**Sources:** [src/mpcrl/agents/lstd_dpg.py:183-184](), [src/mpcrl/agents/lstd_dpg.py:254-264]()

---

# Page: Global Optimization Agent

# Global Optimization Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/common/globopt_learning_agent.py](src/mpcrl/agents/common/globopt_learning_agent.py)
- [src/mpcrl/agents/common/learning_agent.py](src/mpcrl/agents/common/learning_agent.py)
- [src/mpcrl/agents/common/rl_learning_agent.py](src/mpcrl/agents/common/rl_learning_agent.py)
- [src/mpcrl/wrappers/agents/evaluate.py](src/mpcrl/wrappers/agents/evaluate.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



## Purpose and Scope

This document covers the `GlobOptLearningAgent` class, which implements gradient-free global optimization strategies for learning Model Predictive Control (MPC) parameters. This agent uses algorithms like Bayesian Optimization through an ask-tell interface to optimize MPC policies without requiring gradients.

For gradient-based reinforcement learning approaches, see [Q-Learning Agent](#3.2) and [DPG Agent](#3.3). For the overall agent hierarchy and base functionality, see [Base Agent Classes](#3.1).

## Overview

The `GlobOptLearningAgent` represents a fundamentally different approach to MPC parameter learning compared to traditional reinforcement learning methods. Instead of using temporal difference learning or policy gradients, it treats the parameter optimization as a black-box optimization problem where the objective function (episode return) is expensive to evaluate.

```mermaid
graph TB
    subgraph "Global Optimization Workflow"
        OPT["GradientFreeOptimizer<br/>(e.g., BoTorchOptimizer)"]
        AGENT["GlobOptLearningAgent"]
        MPC["MPC Controller"]
        ENV["Environment"]
        
        OPT -->|"ask() → θ_new"| AGENT
        AGENT -->|"update_values(θ_new)"| MPC
        MPC -->|"episode evaluation"| ENV
        ENV -->|"total_reward"| AGENT
        AGENT -->|"tell(θ, reward)"| OPT
    end
```

**Ask-Tell Interface Workflow**

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:90-95](), [src/mpcrl/agents/common/globopt_learning_agent.py:57-88]()

## Architecture and Components

The `GlobOptLearningAgent` has a simplified architecture compared to RL-based agents since it doesn't require experience replay or complex update strategies.

```mermaid
graph TB
    subgraph "GlobOptLearningAgent Components"
        GLOBOPT["GlobOptLearningAgent"]
        OPT["optimizer: GradientFreeOptimizer"]
        PARAMS["learnable_parameters: LearnableParametersDict"]
        UPDATE["update_strategy: UpdateStrategy(1, 'on_episode_end')"]
    end
    
    subgraph "Inherited from LearningAgent"
        BASE["LearningAgent"]
        MPC["mpc: Mpc"]
        WARM["warmstart: WarmStartStrategy"]
    end
    
    subgraph "Not Used"
        EXP["experience: None"]
        DISC["discount_factor: N/A"]
    end
    
    GLOBOPT --> OPT
    GLOBOPT --> PARAMS
    GLOBOPT --> UPDATE
    GLOBOPT -.-> BASE
    BASE --> MPC
    BASE --> WARM
    
    EXP -.->|"not supported"| GLOBOPT
    DISC -.->|"not needed"| GLOBOPT
```

**Component Architecture**

| Component | Type | Purpose |
|-----------|------|---------|
| `optimizer` | `GradientFreeOptimizer` | Implements ask-tell interface for parameter suggestions |
| `learnable_parameters` | `LearnableParametersDict` | MPC parameters to optimize |
| `update_strategy` | `UpdateStrategy` | Fixed to update at episode end |
| `experience` | None | Not used (explicitly not supported) |

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:38-48](), [src/mpcrl/agents/common/globopt_learning_agent.py:14-36]()

## Ask-Tell Interface

The core of the global optimization approach is the ask-tell interface, where the optimizer suggests parameter values and receives feedback about their performance.

```mermaid
sequenceDiagram
    participant OPT as "GradientFreeOptimizer"
    participant AGENT as "GlobOptLearningAgent"
    participant MPC as "MPC Controller"
    participant ENV as "Environment"
    
    Note over OPT,ENV: Training Initialization
    AGENT->>OPT: ask() → (θ_initial, status)
    AGENT->>MPC: update_values(θ_initial)
    
    Note over OPT,ENV: Episode Loop
    loop For each episode
        AGENT->>OPT: ask() → (θ_new, status)
        AGENT->>MPC: update_values(θ_new)
        
        Note over AGENT,ENV: Episode Evaluation
        loop Until episode terminates
            AGENT->>MPC: state_value(state)
            MPC->>AGENT: action, solution
            AGENT->>ENV: step(action)
            ENV->>AGENT: next_state, reward, done
        end
        
        AGENT->>OPT: tell(θ_new, total_reward)
    end
```

**Ask-Tell Protocol Sequence**

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:50-55](), [src/mpcrl/agents/common/globopt_learning_agent.py:90-95](), [src/mpcrl/agents/common/globopt_learning_agent.py:57-88]()

## Training Process

The training process is simplified compared to RL agents since there's no need for experience replay or gradient computation.

### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `train()` | Initializes with optimizer suggestion | [src/mpcrl/agents/common/globopt_learning_agent.py:50-55]() |
| `train_one_episode()` | Evaluates MPC with current parameters | [src/mpcrl/agents/common/globopt_learning_agent.py:57-88]() |
| `update()` | Gets new parameters from optimizer | [src/mpcrl/agents/common/globopt_learning_agent.py:90-95]() |

### Episode Evaluation Flow

```mermaid
flowchart TD
    START["train_one_episode()"]
    INIT["rewards = 0.0<br/>state = init_state"]
    LOOP{"truncated or<br/>terminated?"}
    ACTION["action, sol = state_value(state)"]
    CHECK["sol.success?"]
    FAILURE["on_mpc_failure()"]
    STEP["state, r, truncated, terminated = env.step(action)"]
    REWARD["rewards += r"]
    TELL["optimizer.tell(values, rewards)"]
    RETURN["return rewards"]
    
    START --> INIT
    INIT --> LOOP
    LOOP -->|No| ACTION
    ACTION --> CHECK
    CHECK -->|No| FAILURE
    CHECK -->|Yes| STEP
    FAILURE --> STEP
    STEP --> REWARD
    REWARD --> LOOP
    LOOP -->|Yes| TELL
    TELL --> RETURN
```

**Episode Evaluation Process**

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:57-88]()

## Integration with MPC-RL System

The `GlobOptLearningAgent` integrates with the broader MPC-RL framework while maintaining its unique characteristics.

```mermaid
graph TB
    subgraph "Global Optimization Integration"
        GLOBOPT["GlobOptLearningAgent"]
        
        subgraph "Optimizer Ecosystem"
            GRADOPT["GradientFreeOptimizer"]
            BOTORCH["BoTorchOptimizer"]
            CUSTOM["Custom Optimizers"]
            
            GRADOPT --> BOTORCH
            GRADOPT --> CUSTOM
        end
        
        subgraph "MPC Integration"
            MPC["MPC Controller"]
            PARAMS["LearnableParametersDict"]
            WARMSTART["WarmStartStrategy"]
            
            PARAMS --> MPC
            WARMSTART --> MPC
        end
        
        subgraph "Environment Integration"
            ENV["Environment"]
            WRAPPERS["Agent Wrappers<br/>(Log, Evaluate, RecordUpdates)"]
        end
    end
    
    GLOBOPT --> GRADOPT
    GLOBOPT --> PARAMS
    GLOBOPT --> WARMSTART
    GLOBOPT --> ENV
    WRAPPERS --> GLOBOPT
```

**System Integration Overview**

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:14-49](), [tests/test_examples.py:198-254]()

## Usage Example

The test suite provides a comprehensive example using Bayesian Optimization on a CSTR (Continuous Stirred Tank Reactor) environment:

### Setup Components

```python
# Environment with noise filtering
env = MonitorEpisodes(TimeLimit(CstrEnv(4e3), max_episode_steps=10))
env = TransformReward(env, neg)  # Minimize objective
env = NoisyFilterObservation(env, [1, 2])

# MPC with multistart capability
mpc = get_cstr_mpc(env, horizon=7, multistarts=4, n_jobs=4)

# Learnable parameters with bounds
learnable_pars = LearnableParametersDict[cs.SX](
    (
        LearnableParameter("narx_weights", pars["narx_weights"].shape, (ub + lb) / 2, lb, ub, pars["narx_weights"])
        for n, lb, ub in [("narx_weights", -2, 2), ("backoff", 0, 5)]
    )
)

# Warm start strategy for robust initialization
warmstart = WarmStartStrategy(
    random_points=RandomStartPoints({...}, multistarts=4)
)

# Global optimization agent
agent = GlobOptLearningAgent(
    mpc=mpc,
    learnable_parameters=learnable_pars,
    optimizer=BoTorchOptimizer(initial_random=2, seed=42),
    warmstart=warmstart,
)
```

Sources: [tests/test_examples.py:198-254]()

### Training Execution

The training process automatically handles the ask-tell loop:

```python
# Training with automatic parameter optimization
returns = agent.train(env=env, episodes=6, seed=69, raises=False)
```

The agent will:
1. Ask the `BoTorchOptimizer` for initial parameters
2. For each episode, ask for new parameter suggestions
3. Evaluate the MPC policy with those parameters
4. Tell the optimizer the resulting episode return
5. Repeat until the specified number of episodes

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:50-55](), [tests/test_examples.py:239-240]()

## Comparison with Other Agents

| Aspect | GlobOptLearningAgent | LstdQLearningAgent | LstdDpgAgent |
|--------|---------------------|-------------------|--------------|
| **Learning Paradigm** | Black-box optimization | Temporal difference learning | Policy gradient |
| **Gradient Requirement** | None | Analytical gradients | Analytical gradients |
| **Experience Replay** | Not used | Required | Required |
| **Update Frequency** | End of episode | Configurable | Configurable |
| **Discount Factor** | Not applicable | Required | Required |
| **Optimizer Type** | `GradientFreeOptimizer` | `GradientBasedOptimizer` | `GradientBasedOptimizer` |
| **Sample Efficiency** | Generally lower | Higher | Higher |
| **Robustness** | High (global search) | Moderate | Moderate |

Sources: [src/mpcrl/agents/common/globopt_learning_agent.py:14-36](), [src/mpcrl/agents/common/rl_learning_agent.py:11-42]()

---

# Page: MPC Integration

# MPC Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [src/mpcrl/agents/common/agent.py](src/mpcrl/agents/common/agent.py)
- [src/mpcrl/core/warmstart.py](src/mpcrl/core/warmstart.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document explains how Model Predictive Control (MPC) serves as both policy provider and function approximator in the MPCRL framework. The MPC controller acts as the core component that bridges optimal control theory with reinforcement learning by providing actions to the environment while simultaneously approximating value functions used in RL algorithms.

For information about specific RL agents that use MPC integration, see [Agents](#3). For details about learnable parameter management within MPC controllers, see [Learnable Parameters](#2.1). For warmstart strategies specific to MPC solvers, see [Warm Start Strategies](#4.1).

## MPC as Policy Provider and Function Approximator

The fundamental innovation of the MPCRL framework is using a single parametrized MPC controller to serve dual roles in the reinforcement learning loop. The MPC controller with parameters θ provides:

1. **Policy Provider**: Computes optimal actions given current state
2. **Value Function Approximator**: Estimates state value V_θ(s) and action-value Q_θ(s,a) functions

```mermaid
graph TD
    State["State s"] --> MPC["MPC Controller θ"]
    MPC --> Action["Optimal Action u*"]
    MPC --> V["State Value V_θ(s)"]
    MPC --> Q["Action Value Q_θ(s,a)"]
    
    Action --> Env["Environment"]
    Env --> Reward["Reward r"]
    Env --> NextState["Next State s'"]
    
    V --> RL["RL Algorithm"]
    Q --> RL
    Reward --> RL
    NextState --> RL
    
    RL --> ParamUpdate["Parameter Update Δθ"]
    ParamUpdate --> MPC
```

**MPC Integration in MPCRL Framework**

Sources: [src/mpcrl/agents/common/agent.py:40-57](), [docs/index.rst:28-38]()

## Agent-MPC Integration Architecture

The `Agent` class in MPCRL implements the core integration between MPC controllers and RL algorithms. Each agent maintains separate MPC instances for different value function approximations:

```mermaid
graph LR
    Agent["Agent[SymType]"] --> V_MPC["self._V: Mpc[SymType]"]
    Agent --> Q_MPC["self._Q: Mpc[SymType]"]
    Agent --> OriginalMPC["Original MPC"]
    
    V_MPC --> StateValue["V_θ(s)"]
    Q_MPC --> ActionValue["Q_θ(s,a)"]
    OriginalMPC --> Policy["π_θ(s)"]
    
    Agent --> Exploration["ExplorationStrategy"]
    Agent --> Warmstart["WarmStartStrategy"]
    Agent --> FixedParams["fixed_parameters"]
```

**Agent Class MPC Integration Components**

The agent creates modified versions of the original MPC for value function approximation:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `self._V` | State value function V_θ(s) | MPC with cost perturbation |
| `self._Q` | Action-value function Q_θ(s,a) | MPC with action constraint |
| Original MPC | Policy provider π_θ(s) | Unmodified MPC controller |

Sources: [src/mpcrl/agents/common/agent.py:169-170](), [src/mpcrl/agents/common/agent.py:189-198]()

## Value Function Setup and Constraints

The MPC integration involves creating specialized parameter and constraint configurations for value function approximation:

```mermaid
graph TD
    SetupVQ["_setup_V_and_Q()"] --> CostPerturbParam["cost_perturbation_parameter"]
    SetupVQ --> InitActionParam["init_action_parameter"]
    SetupVQ --> InitActionConstraint["init_action_constraint"]
    
    CostPerturbParam --> V_Function["V_θ(s) Approximation"]
    InitActionParam --> Q_Function["Q_θ(s,a) Approximation"]
    InitActionConstraint --> Q_Function
    
    V_Function --> PerturbMethod["cost_perturbation_method = 'normal'"]
    Q_Function --> BoundRemoval["remove_bounds_on_initial_action"]
```

**MPC Value Function Parameter Configuration**

The framework uses specific parameter names for MPC modifications:

| Parameter | Default Name | Purpose |
|-----------|--------------|---------|
| `cost_perturbation_parameter` | `"cost_perturbation"` | Perturbs cost in V_θ(s) |
| `init_action_parameter` | `"a_init"` | Initial action for Q_θ(s,a) |
| `init_action_constraint` | `"a_init"` | Constraint for Q_θ(s,a) |

Sources: [src/mpcrl/agents/common/agent.py:110-127]()

## MPC Solver Integration and Warmstarting

The MPCRL framework integrates sophisticated warmstart strategies to improve MPC solver performance and handle nonlinear, non-convex optimization problems:

```mermaid
graph TD
    WarmStart["WarmStartStrategy"] --> StorePolicy["store_always: bool"]
    WarmStart --> StructuredPoints["structured_points"]
    WarmStart --> RandomPoints["random_points"]
    
    StructuredPoints --> StructuredGen["StructuredStartPoints"]
    RandomPoints --> RandomGen["RandomStartPoints"]
    
    StructuredGen --> InitCond["Initial Conditions"]
    RandomGen --> InitCond
    PrevSol["Previous Solution"] --> InitCond
    
    InitCond --> MPCSolver["MPC NLP Solver"]
    MPCSolver --> Solution["Optimal Solution"]
    Solution --> NextIteration["Next MPC Call"]
```

**Warmstart Strategy Integration with MPC**

The `WarmStartStrategy` class provides multiple approaches for initializing MPC solvers:

| Strategy Type | Configuration | Purpose |
|---------------|---------------|---------|
| `"last-successful"` | `store_always = False` | Use last successful solution |
| `"last"` | `store_always = True` | Use last solution regardless |
| Random Points | `RandomStartPoints` | Generate random initial guesses |
| Structured Points | `StructuredStartPoints` | Generate structured initial guesses |

Sources: [src/mpcrl/core/warmstart.py:39-80](), [src/mpcrl/core/warmstart.py:95-135]()

## Multistart MPC Integration

For highly nonlinear problems, the framework supports multistart MPC controllers that solve the same optimization problem multiple times with different initial conditions:

```mermaid
graph LR
    MultiMPC["MultistartNlp MPC"] --> StartPoint1["Start Point 1"]
    MultiMPC --> StartPoint2["Start Point 2"]
    MultiMPC --> StartPointN["Start Point N"]
    
    StartPoint1 --> Solver1["NLP Solver 1"]
    StartPoint2 --> Solver2["NLP Solver 2"] 
    StartPointN --> SolverN["NLP Solver N"]
    
    Solver1 --> Solution1["Solution 1"]
    Solver2 --> Solution2["Solution 2"]
    SolverN --> SolutionN["Solution N"]
    
    Solution1 --> BestSol["Best Solution"]
    Solution2 --> BestSol
    SolutionN --> BestSol
```

**Multistart MPC Architecture**

The framework validates multistart configurations to ensure compatibility between warmstart strategies and MPC multistart capabilities:

```python
# Validation logic from agent initialization
if mpc.is_multi and ws_points != 0 and mpc.nlp.starts - ws_points not in (0, 1):
    raise ValueError("Incompatible multistart and warmstart configuration")
```

Sources: [src/mpcrl/agents/common/agent.py:146-157]()

## Practical MPC Integration Examples

The test suite demonstrates several patterns for integrating MPC controllers with RL agents:

### Q-Learning MPC Integration

```mermaid
graph TD
    QLearningMPC["QLearningLinearMpc()"] --> LearnablePars["LearnableParametersDict"]
    LearnablePars --> LstdAgent["LstdQLearningAgent"]
    
    LstdAgent --> UpdateStrategy["update_strategy=1"]
    LstdAgent --> Optimizer["NewtonMethod"]
    LstdAgent --> DiscountFactor["discount_factor"]
    
    Environment["MonitorEpisodes(TimeLimit(LtiSystem))"] --> LstdAgent
    LstdAgent --> Training["agent.train()"]
```

**Q-Learning Agent MPC Integration**

Sources: [tests/test_examples.py:65-98]()

### DPG MPC Integration

```mermaid
graph TD
    DpgMPC["DpgLinearMpc()"] --> DpgPars["LearnableParametersDict"]
    DpgPars --> DpgAgent["LstdDpgAgent"]
    
    DpgAgent --> RolloutLength["rollout_length=50"]
    DpgAgent --> GradientDescent["GradientDescent"]
    DpgAgent --> GreedyExploration["GreedyExploration"]
    
    DpgEnvironment["MonitorEpisodes(TimeLimit(DpgLtiSystem))"] --> DpgAgent
    DpgAgent --> DpgTraining["agent.train()"]
```

**DPG Agent MPC Integration**

Sources: [tests/test_examples.py:129-165]()

### Global Optimization MPC Integration

For gradient-free optimization, the framework supports Bayesian optimization integration:

```mermaid
graph TD
    CstrMPC["get_cstr_mpc()"] --> MultistartMPC["multistart=4"]
    MultistartMPC --> GlobOptAgent["GlobOptLearningAgent"]
    
    RandomStartPoints["RandomStartPoints"] --> WarmstartStrategy["WarmStartStrategy"]
    WarmstartStrategy --> GlobOptAgent
    
    BoTorchOpt["BoTorchOptimizer"] --> GlobOptAgent
    LearnableParams["LearnableParametersDict"] --> GlobOptAgent
    
    CstrEnv["NoisyFilterObservation(CstrEnv)"] --> GlobOptAgent
```

**Global Optimization MPC Integration**

Sources: [tests/test_examples.py:199-239]()

---

# Page: Warm Start Strategies

# Warm Start Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/agents/common/agent.py](src/mpcrl/agents/common/agent.py)
- [src/mpcrl/core/warmstart.py](src/mpcrl/core/warmstart.py)

</details>



This page covers solver initialization strategies for robust and efficient MPC problem solving within the mpcrl library. Warm start strategies determine how to initialize the nonlinear programming (NLP) solver at each MPC iteration to improve convergence speed and robustness against local minima.

For information about MPC integration and policy provision, see [MPC Integration](#4). For optimization algorithms used after solver initialization, see [Optimization](#5).

## Purpose and Scope

Warm start strategies address the challenge of initializing NLP solvers for MPC problems at each time step. Since MPC problems are often nonlinear and non-convex, proper initialization is crucial for:

- **Convergence Speed**: Good initial guesses reduce solver iterations
- **Solution Quality**: Multiple starting points help escape local minima  
- **Robustness**: Consistent solver performance across different scenarios

The `WarmStartStrategy` class provides a unified interface for managing solver initialization, supporting both single-point warmstarting and multistart approaches.

## Core Warmstart Strategy

```mermaid
graph TB
    subgraph "WarmStartStrategy Components"
        WS["WarmStartStrategy"]
        STORE["store_always: bool"]
        STRUCT["structured_points: StructuredStartPoints"]
        RANDOM["random_points: RandomStartPoints"]
        UPDATE["update_biases_for_random_points: bool"]
    end
    
    subgraph "Storage Modes"
        LAST["'last'<br/>Store all solutions"]
        LAST_SUCC["'last-successful'<br/>Store only successful solutions"]
    end
    
    subgraph "Point Generation"
        PREV["Previous Solution<br/>Dict[str, ArrayLike]"]
        STRUCT_GEN["Structured Points<br/>Deterministic patterns"]
        RANDOM_GEN["Random Points<br/>Biased around solution"]
    end
    
    WS --> STORE
    WS --> STRUCT
    WS --> RANDOM
    WS --> UPDATE
    
    STORE --> LAST
    STORE --> LAST_SUCC
    
    STRUCT --> STRUCT_GEN
    RANDOM --> RANDOM_GEN
    PREV --> STRUCT_GEN
    PREV --> RANDOM_GEN
    
    STRUCT_GEN --> INIT_CONDS["Initial Conditions<br/>Generator"]
    RANDOM_GEN --> INIT_CONDS
```

**Sources**: [src/mpcrl/core/warmstart.py:39-147]()

## WarmStartStrategy Class

The `WarmStartStrategy` class encapsulates all warmstart configuration and generation logic:

| Property | Type | Description |
|----------|------|-------------|
| `store_always` | `bool` | Whether to store all solutions (`"last"`) or only successful ones (`"last-successful"`) |
| `structured_points` | `StructuredStartPoints` | Deterministic point generation around previous solution |
| `random_points` | `RandomStartPoints` | Stochastic point generation with configurable biases |
| `update_biases_for_random_points` | `bool` | Whether to update random point biases with latest solution |
| `n_points` | `int` | Total number of starting points generated |

### Initialization Modes

```mermaid
flowchart TD
    START["Agent Initialization"]
    
    subgraph "Warmstart Mode Selection"
        LAST_STR["warmstart='last'"]
        LAST_SUCC_STR["warmstart='last-successful'"]
        WS_OBJ["warmstart=WarmStartStrategy"]
    end
    
    START --> LAST_STR
    START --> LAST_SUCC_STR  
    START --> WS_OBJ
    
    LAST_STR --> WS_LAST["WarmStartStrategy(store_always=True)"]
    LAST_SUCC_STR --> WS_SUCC["WarmStartStrategy(store_always=False)"]
    WS_OBJ --> WS_CUSTOM["Custom WarmStartStrategy"]
    
    WS_LAST --> VALIDATION["Validate with MPC multistart capability"]
    WS_SUCC --> VALIDATION
    WS_CUSTOM --> VALIDATION
```

**Sources**: [src/mpcrl/agents/common/agent.py:143-157]()

## Integration with Agent Architecture

Warm start strategies are integrated into the agent's MPC solving pipeline:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant WS as "WarmStartStrategy"
    participant MPC as "Mpc[SymType]"
    participant Solver as "NLP Solver"
    
    Note over Agent,Solver: MPC Solution Process
    
    Agent->>Agent: "_solve_mpc(mpc, state, action, vals0)"
    Agent->>Agent: "Check if vals0 is None and _last_solution exists"
    
    alt vals0 is None
        Agent->>Agent: "vals0 = self._last_solution.vals"
    end
    
    alt MPC is multistart and vals0 is dict or None
        Agent->>WS: "generate(vals0)"
        WS->>WS: "Update random biases if enabled"
        WS->>Agent: "Generator[Dict[str, ArrayLike]]"
        Agent->>Agent: "Chain with original vals0 if needed"
    end
    
    Agent->>MPC: "mpc(pars, vals0)"
    MPC->>Solver: "Solve with initial conditions"
    Solver->>MPC: "Solution"
    MPC->>Agent: "Solution"
    
    alt store_solution and (store_always or success)
        Agent->>Agent: "_last_solution = sol"
    end
```

**Sources**: [src/mpcrl/agents/common/agent.py:337-354]()

## Multistart Point Generation

The warmstart strategy supports generating multiple initial points for multistart NLP solvers:

### Point Generation Process

```mermaid
graph TB
    subgraph "Input"
        PREV_SOL["previous_sol: Dict[str, ArrayLike]"]
    end
    
    subgraph "Generation Pipeline"
        CHECK_STRUCT["structured_points is not None?"]
        CHECK_RANDOM["random_points is not None?"]
        
        STRUCT_GEN["structured_points.generate()"]
        RANDOM_GEN["random_points.generate()"]
        
        UPDATE_BIAS["update_biases_for_random_points?"]
        BIAS_UPDATE["random_points.biases.update(previous_sol)"]
        
        CHAIN["chain.from_iterable([structured, random])"]
        MERGE["map(_merge_init_conditions_dicts, generator)"]
    end
    
    subgraph "Output"
        GENERATOR["Generator[Dict[str, ArrayLike]]"]
    end
    
    PREV_SOL --> CHECK_STRUCT
    CHECK_STRUCT -->|Yes| STRUCT_GEN
    CHECK_STRUCT -->|No| CHECK_RANDOM
    
    STRUCT_GEN --> CHECK_RANDOM
    CHECK_RANDOM -->|Yes| UPDATE_BIAS
    CHECK_RANDOM -->|No| CHAIN
    
    UPDATE_BIAS -->|Yes| BIAS_UPDATE
    UPDATE_BIAS -->|No| RANDOM_GEN
    BIAS_UPDATE --> RANDOM_GEN
    
    RANDOM_GEN --> CHAIN
    CHAIN --> MERGE
    MERGE --> GENERATOR
```

**Sources**: [src/mpcrl/core/warmstart.py:95-135]()

### Validation and Compatibility

The agent validates warmstart strategy compatibility during initialization:

| Validation Check | Condition | Error Message |
|------------------|-----------|---------------|
| Multistart count mismatch | `mpc.nlp.starts - ws_points not in (0, 1)` | Expected 0 warmstart points or same/one less than MPC multistarts |
| Non-multistart with points | `not mpc.is_multi and ws_points > 0` | Warmstart strategy with >0 points requires multistart NLP |

**Sources**: [src/mpcrl/agents/common/agent.py:146-157]()

## Configuration Examples

### Basic Warmstart Strategies

```python
# String-based initialization
warmstart = "last-successful"  # Default: store only successful solutions
warmstart = "last"             # Store all solutions regardless of success

# Object-based initialization  
warmstart = WarmStartStrategy(
    warmstart="last-successful",
    structured_points=None,
    random_points=None,
    update_biases_for_random_points=True,
    seed=42
)
```

### Advanced Multistart Configuration

The warmstart strategy integrates with `csnlp.multistart` components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `StructuredStartPoints` | Deterministic point patterns | Grid, perturbation patterns around solution |
| `RandomStartPoints` | Stochastic point generation | Number of points, bias distributions, variance |
| `multistarts` | Total starting points | Sum of structured and random points |

**Sources**: [src/mpcrl/core/warmstart.py:68-80]()

## Utility Functions

The warmstart module provides internal utilities for managing initial conditions:

### Initial Condition Merging

```mermaid
graph LR
    subgraph "Merge Process"
        PREV["prev_sol: Dict[str, ArrayLike]"]
        INIT["init_cond: Dict[str, ArrayLike]"]
        MERGE["_merge_init_conditions_dicts()"]
        OUT["merged: Dict[str, ArrayLike]"]
    end
    
    PREV --> MERGE
    INIT --> MERGE
    MERGE --> OUT
    
    subgraph "Logic"
        COPY["out = prev_sol.copy()"]
        UPDATE["out.update(init_cond)"]
    end
    
    MERGE --> COPY
    COPY --> UPDATE
    UPDATE --> OUT
```

This function ensures that multistart-generated initial conditions take precedence over previous solution values for overlapping variable names, while preserving previous solution values for variables not covered by the multistart strategy.

**Sources**: [src/mpcrl/core/warmstart.py:28-36]()

## Performance Considerations

Warm start strategies directly impact MPC solving performance:

- **Single Point**: Fastest iteration time, may converge to local minima
- **Multistart**: Higher computational cost, better global optimization  
- **Structured Points**: Deterministic exploration around known good solutions
- **Random Points**: Stochastic exploration with configurable bias

The choice depends on the trade-off between computational resources and solution quality requirements.

**Sources**: [src/mpcrl/core/warmstart.py:1-15]()

---

# Page: Optimization

# Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/module-reference.rst](docs/module-reference.rst)
- [src/mpcrl/optim/__init__.py](src/mpcrl/optim/__init__.py)
- [src/mpcrl/optim/base_optimizer.py](src/mpcrl/optim/base_optimizer.py)
- [src/mpcrl/optim/gradient_based_optimizer.py](src/mpcrl/optim/gradient_based_optimizer.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



The optimization system in `mpcrl` provides algorithms for updating learnable parameters of MPC controllers during reinforcement learning. These optimizers handle both unconstrained and constrained parameter updates, supporting first-order and second-order gradient-based methods with learning rate scheduling and constraint enforcement via quadratic programming.

For information about learnable parameters that these optimizers update, see [Learnable Parameters](#2.1). For details about how agents use these optimizers, see [Agents](#3).

## Optimizer Architecture

The optimization system follows a hierarchical class structure with specialized optimizers for different algorithmic approaches:

```mermaid
classDiagram
    class BaseOptimizer {
        +max_percentage_update: float
        +learnable_parameters: LearnableParametersDict
        +set_learnable_parameters(pars)
        +_get_update_bounds(theta)
        +_init_update_solver()
    }
    
    class GradientBasedOptimizer {
        +lr_scheduler: Scheduler
        +hook: str
        +bound_consistency: bool
        +_order: int
        +_hessian_sparsity: str
        +update(gradient, hessian)
        +step()
        +_first_order_update(gradient)
        +_second_order_update(gradient, hessian)
    }
    
    class GradientFreeOptimizer {
        +ask()
        +tell(solutions, fitnesses)
    }
    
    class GradientDescent {
        +weight_decay: float
        +momentum: float
        +dampening: float
        +nesterov: bool
        +_first_order_update(gradient)
    }
    
    class NewtonMethod {
        +weight_decay: float
        +cho_before_update: bool
        +_second_order_update(gradient, hessian)
    }
    
    class Adam {
        +betas: tuple
        +eps: float
        +weight_decay: float
        +decoupled_weight_decay: bool
        +amsgrad: bool
        +_first_order_update(gradient)
    }
    
    class RMSprop {
        +alpha: float
        +eps: float
        +weight_decay: float
        +momentum: float
        +centered: bool
        +_first_order_update(gradient)
    }
    
    BaseOptimizer <|-- GradientBasedOptimizer
    BaseOptimizer <|-- GradientFreeOptimizer
    GradientBasedOptimizer <|-- GradientDescent
    GradientBasedOptimizer <|-- NewtonMethod
    GradientBasedOptimizer <|-- Adam
    GradientBasedOptimizer <|-- RMSprop
```

**Sources:** [src/mpcrl/optim/base_optimizer.py:8-65](), [src/mpcrl/optim/gradient_based_optimizer.py:13-179](), [docs/module-reference.rst:251-259]()

## Base Optimizer Classes

### BaseOptimizer

The `BaseOptimizer` class provides common functionality for all optimization algorithms, including parameter bound management and solver initialization:

| Feature | Description |
|---------|-------------|
| Parameter Management | Stores reference to `LearnableParametersDict` |
| Bound Computation | Calculates update bounds based on parameter constraints |
| Percentage Limiting | Limits parameter updates to specified percentage of current values |
| Solver Initialization | Abstract method for initializing constraint solvers |

The base class handles constraint bound computation in `_get_update_bounds()`, combining parameter bounds with percentage update limits:

```python
# From BaseOptimizer._get_update_bounds()
lb = self.learnable_parameters.lb - theta
ub = self.learnable_parameters.ub - theta
if perc != float("+inf"):
    max_update_delta = np.maximum(np.abs(perc * theta), eps)
    lb = np.maximum(lb, -max_update_delta)
    ub = np.minimum(ub, +max_update_delta)
```

**Sources:** [src/mpcrl/optim/base_optimizer.py:8-65]()

### GradientBasedOptimizer

The `GradientBasedOptimizer` extends `BaseOptimizer` for gradient-based methods, adding learning rate scheduling, constraint handling via QP solvers, and order-specific update dispatch:

| Component | Purpose |
|-----------|---------|
| `lr_scheduler` | Manages learning rate decay/scheduling |
| `hook` | Specifies when to step the learning rate scheduler |
| `_order` | Distinguishes first-order (1) from second-order (2) methods |
| `_hessian_sparsity` | Defines Hessian structure ("dense" or "diag") |
| `_update_solver` | OSQP-based QP solver for constrained updates |

The class automatically initializes a QP solver when constraints are present:

```python
# From GradientBasedOptimizer._init_update_solver()
if (self.max_percentage_update == float("+inf")
    and np.isneginf(self.learnable_parameters.lb).all()
    and np.isposinf(self.learnable_parameters.ub).all()):
    return None  # Unconstrained case
    
qp = {"h": getattr(cs.Sparsity, self._hessian_sparsity)(n_params, n_params)}
return cs.conic(f"qpsol_{id(self)}", "osqp", qp, opts)
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:13-179]()

## Optimization Update Flow

The parameter update process follows a structured flow that handles both constrained and unconstrained cases:

```mermaid
flowchart TD
    A["Agent computes gradient/hessian"] --> B["optimizer.update(gradient, hessian)"]
    B --> C{"First or Second Order?"}
    C -->|"_order == 1"| D["_first_order_update(gradient)"]
    C -->|"_order == 2"| E["_second_order_update(gradient, hessian)"]
    
    D --> F{"Constraints present?"}
    E --> F
    
    F -->|No| G["Direct parameter update<br/>theta_new = theta - lr * direction"]
    F -->|Yes| H["Solve QP with OSQP<br/>min 0.5*x'*H*x + g'*x<br/>s.t. lb <= x <= ub"]
    
    G --> I{"bound_consistency?"}
    H --> I
    
    I -->|True| J["np.clip(theta_new, lb, ub)"]
    I -->|False| K["learnable_parameters.update_values(theta_new)"]
    J --> K
    
    K --> L["Return solver status"]
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:122-154](), [src/mpcrl/optim/gradient_based_optimizer.py:95-121]()

## Specific Optimizer Implementations

### GradientDescent

First-order optimizer with momentum support and Nesterov acceleration:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | Required | Learning rate or scheduler |
| `weight_decay` | 0.0 | L2 regularization coefficient |
| `momentum` | 0.0 | Momentum coefficient |
| `dampening` | 0.0 | Dampening for momentum |
| `nesterov` | False | Enable Nesterov acceleration |

**Sources:** [src/mpcrl/optim/gradient_descent.py](), [tests/test_optim.py:111-172]()

### Adam

Adaptive moment estimation optimizer with optional weight decoupling and AMSGrad:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `betas` | (0.9, 0.999) | Coefficients for computing running averages |
| `eps` | 1e-8 | Term for numerical stability |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `decoupled_weight_decay` | False | Use decoupled weight decay (AdamW) |
| `amsgrad` | False | Use AMSGrad variant |

The implementation maintains compatibility with PyTorch's Adam optimizer, as verified by extensive cross-validation tests.

**Sources:** [src/mpcrl/optim/adam.py](), [tests/test_optim.py:244-350]()

### RMSprop

Root Mean Square Propagation optimizer with optional momentum and centering:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `alpha` | 0.99 | Smoothing constant |
| `eps` | 1e-8 | Term for numerical stability |
| `weight_decay` | 0.0 | Weight decay coefficient |
| `momentum` | 0.0 | Momentum factor |
| `centered` | False | Compute centered RMSprop |

**Sources:** [src/mpcrl/optim/rmsprop.py](), [tests/test_optim.py:352-458]()

### NewtonMethod

Second-order optimizer using Hessian information with optional Cholesky regularization:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `weight_decay` | 0.0 | L2 regularization coefficient |
| `cho_before_update` | False | Apply Cholesky regularization before update |

The method computes Newton steps: `theta_new = theta - lr * H^(-1) * g`

**Sources:** [src/mpcrl/optim/newton_method.py](), [tests/test_optim.py:174-242]()

## Learning Rate Scheduling

All gradient-based optimizers support learning rate scheduling through the `Scheduler` interface. The scheduler is stepped based on the `hook` parameter:

| Hook | When Stepped |
|------|--------------|
| `"on_update"` | After each parameter update |
| `"on_episode_end"` | After each episode ends |
| `"on_timestep_end"` | After each environment timestep |

```python
# Example scheduler usage
from mpcrl.core.schedulers import ExponentialScheduler
scheduler = ExponentialScheduler(initial_value=0.01, decay_factor=0.99)
optimizer = Adam(learning_rate=scheduler, hook="on_episode_end")
```

For detailed information about available schedulers, see [Schedulers](#5.3).

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:64-73](), [src/mpcrl/optim/gradient_based_optimizer.py:77-94]()

## Integration with MPC-RL Agents

The optimization system integrates with RL agents through a standardized interface for parameter updates:

```mermaid
sequenceDiagram
    participant Agent as "RlLearningAgent"
    participant OptimModule as "GradientBasedOptimizer"
    participant LP as "LearnableParametersDict"
    participant Sched as "Scheduler"
    participant QP as "OSQP Solver"
    
    Note over Agent,QP: Parameter Update Cycle
    
    Agent->>OptimModule: "set_learnable_parameters(params)"
    OptimModule->>LP: "Store reference"
    OptimModule->>QP: "Initialize QP solver if constrained"
    
    loop Training Updates
        Agent->>Agent: "Compute gradient (and hessian)"
        Agent->>OptimModule: "update(gradient, hessian?)"
        
        alt Unconstrained Update
            OptimModule->>OptimModule: "Direct parameter update"
        else Constrained Update
            OptimModule->>QP: "Solve QP for update direction"
            QP-->>OptimModule: "Optimal update direction"
        end
        
        OptimModule->>LP: "update_values(new_parameters)"
        OptimModule-->>Agent: "Return solver status"
        
        Note over Agent,Sched: Scheduler Step (based on hook)
        Agent->>OptimModule: "step() [if hook triggered]"
        OptimModule->>Sched: "step()"
    end
```

**Sources:** [src/mpcrl/optim/gradient_based_optimizer.py:122-154](), [src/mpcrl/optim/base_optimizer.py:27-37]()

---

# Page: Gradient-Based Optimizers

# Gradient-Based Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [src/mpcrl/optim/base_optimizer.py](src/mpcrl/optim/base_optimizer.py)
- [src/mpcrl/optim/gradient_based_optimizer.py](src/mpcrl/optim/gradient_based_optimizer.py)
- [src/mpcrl/optim/gradient_descent.py](src/mpcrl/optim/gradient_descent.py)
- [src/mpcrl/optim/newton_method.py](src/mpcrl/optim/newton_method.py)

</details>



This document covers the gradient-based optimization framework used to update learnable parameters in MPC-RL agents. It focuses on the base architecture, constraint handling, and integration with the learning process. For specific optimizer implementations like Adam, RMSprop, and Newton Method, see [Specific Optimizers](#5.2). For learning rate scheduling mechanisms, see [Schedulers](#5.3).

## Architecture Overview

The gradient-based optimization system in mpcrl is built around a hierarchical class structure that separates the optimization framework from specific algorithm implementations. The system supports both first-order and second-order optimization methods with optional constraint handling via quadratic programming.

```mermaid
classDiagram
    class BaseOptimizer {
        +max_percentage_update: float
        +learnable_parameters: LearnableParametersDict
        +set_learnable_parameters()
        +_get_update_bounds()
        +_init_update_solver()
    }
    
    class GradientBasedOptimizer {
        +_order: Literal[1, 2]
        +_hessian_sparsity: Literal["dense", "diag"]
        +lr_scheduler: Scheduler
        +hook: str
        +bound_consistency: bool
        +update(gradient, hessian)
        +step()
        +_first_order_update()
        +_second_order_update()
    }
    
    class GradientDescent {
        +_order: 1
        +_hessian_sparsity: "diag"
        +weight_decay: float
        +momentum: float
        +nesterov: bool
        +_first_order_update()
    }
    
    class NewtonMethod {
        +_order: 2
        +_hessian_sparsity: "dense"
        +weight_decay: float
        +cho_before_update: bool
        +cho_maxiter: int
        +_second_order_update()
    }
    
    BaseOptimizer <|-- GradientBasedOptimizer
    GradientBasedOptimizer <|-- GradientDescent
    GradientBasedOptimizer <|-- NewtonMethod
```

Sources: [src/mpcrl/optim/base_optimizer.py:8-65](), [src/mpcrl/optim/gradient_based_optimizer.py:13-178](), [src/mpcrl/optim/gradient_descent.py:11-164](), [src/mpcrl/optim/newton_method.py:12-189]()

## Base Optimization Framework

The `GradientBasedOptimizer` class provides the foundational framework for all gradient-based optimization algorithms. It extends `BaseOptimizer` with gradient-specific functionality and defines the interface that concrete optimizers must implement.

### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `_order` | `Literal[1, 2]` | Distinguishes first-order from second-order methods |
| `_hessian_sparsity` | `Literal["dense", "diag"]` | Specifies Hessian structure for QP solver |
| `lr_scheduler` | `Scheduler[LrType]` | Manages learning rate scheduling |
| `hook` | `str` | Defines when learning rate is updated |
| `bound_consistency` | `bool` | Forces parameter bounds via clipping |

### Learning Rate Management

The optimizer supports flexible learning rate configurations:

- **Scalar learning rate**: Single rate applied to all parameters
- **Vector learning rate**: Different rates for each parameter  
- **Scheduled learning rate**: Dynamic rate changes via `Scheduler` classes

```mermaid
graph TD
    LR_INPUT["Learning Rate Input"] --> SCALAR["float: Constant scalar"]
    LR_INPUT --> VECTOR["array: Per-parameter rates"]
    LR_INPUT --> SCHEDULER["Scheduler: Dynamic rates"]
    
    SCHEDULER --> HOOK_UPDATE["on_update: After each parameter update"]
    SCHEDULER --> HOOK_EPISODE["on_episode_end: After each episode"]
    SCHEDULER --> HOOK_TIMESTEP["on_timestep_end: After each timestep"]
    
    SCALAR --> NO_SCHEDULING["NoScheduling wrapper"]
    VECTOR --> NO_SCHEDULING
    
    NO_SCHEDULING --> LR_SCHEDULER["lr_scheduler: Scheduler[LrType]"]
    SCHEDULER --> LR_SCHEDULER
```

Sources: [src/mpcrl/optim/gradient_based_optimizer.py:18-30](), [src/mpcrl/optim/gradient_based_optimizer.py:70-72]()

## First-Order vs Second-Order Optimization

The framework distinguishes between first-order and second-order optimization methods through the `_order` attribute and separate update pathways.

### Update Flow

```mermaid
flowchart TD
    UPDATE_CALL["update(gradient, hessian)"] --> ORDER_CHECK{"_order == 1?"}
    
    ORDER_CHECK -->|"Yes"| FIRST_ORDER["_first_order_update(gradient)"]
    ORDER_CHECK -->|"No"| SECOND_ORDER["_second_order_update(gradient, hessian)"]
    
    FIRST_ORDER --> BOUND_CHECK{"bound_consistency?"}
    SECOND_ORDER --> BOUND_CHECK
    
    BOUND_CHECK -->|"Yes"| CLIP_BOUNDS["np.clip(theta_new, lb, ub)"]
    BOUND_CHECK -->|"No"| UPDATE_PARAMS["learnable_parameters.update_values()"]
    
    CLIP_BOUNDS --> UPDATE_PARAMS
    UPDATE_PARAMS --> RETURN_STATUS["Return solver status"]
```

Sources: [src/mpcrl/optim/gradient_based_optimizer.py:122-154]()

### Method Requirements

| Order | Required Input | Hessian Usage | Typical Algorithms |
|-------|---------------|---------------|-------------------|
| First-order | Gradient only | Not required | Gradient Descent, Adam, RMSprop |
| Second-order | Gradient + Hessian | Required for update | Newton Method, Quasi-Newton |

## Constraint Handling via Quadratic Programming

When learnable parameters have bounds or percentage update limits, the optimizer automatically formulates and solves a quadratic programming problem to ensure constraint satisfaction.

### QP Formulation

For constrained updates, the optimization problem becomes:

**First-order case:**
```
min_{Δθ} ½||Δθ||² + α g^T Δθ
s.t.     θ_lower ≤ θ + Δθ ≤ θ_upper
```

**Second-order case:**
```
min_{Δθ} ½ Δθ^T H Δθ + α g^T Δθ  
s.t.     θ_lower ≤ θ + Δθ ≤ θ_upper
```

### QP Solver Configuration

```mermaid
graph LR
    INIT_SOLVER["_init_update_solver()"] --> CHECK_CONSTRAINTS{"Constraints present?"}
    
    CHECK_CONSTRAINTS -->|"No"| NO_SOLVER["Return None"]
    CHECK_CONSTRAINTS -->|"Yes"| CREATE_QP["Create OSQP solver"]
    
    CREATE_QP --> SPARSE_H["Sparsity pattern: _hessian_sparsity"]
    CREATE_QP --> OSQP_OPTS["OSQP options: verbose=False, polish=True, etc."]
    
    SPARSE_H --> DENSE["dense: Full Hessian matrix"]
    SPARSE_H --> DIAG["diag: Diagonal Hessian only"]
    
    OSQP_OPTS --> SOLVER_INSTANCE["cs.conic() with OSQP backend"]
```

Sources: [src/mpcrl/optim/gradient_based_optimizer.py:95-120]()

### Constraint Types

The system handles multiple constraint types simultaneously:

| Constraint Type | Source | Implementation |
|----------------|--------|----------------|
| Parameter bounds | `LearnableParameter.lb/ub` | Direct QP constraints |
| Percentage limits | `max_percentage_update` | Dynamic bound computation |
| Bound consistency | `bound_consistency=True` | Post-update clipping |

The bound calculation logic handles percentage constraints by computing maximum allowed changes:

Sources: [src/mpcrl/optim/base_optimizer.py:39-52]()

## Integration with MPC-RL Framework

Gradient-based optimizers integrate seamlessly with the MPC-RL training loop through the learnable parameters system and agent update strategies.

### Training Loop Integration

```mermaid
sequenceDiagram
    participant Agent as "RlLearningAgent"
    participant Optimizer as "GradientBasedOptimizer"
    participant Params as "LearnableParametersDict"
    participant QP_Solver as "OSQP Solver"
    
    Note over Agent,QP_Solver: Parameter Update Cycle
    
    Agent->>Agent: "Compute gradients/hessian"
    Agent->>Optimizer: "update(gradient, hessian)"
    
    alt Unconstrained Update
        Optimizer->>Optimizer: "Direct parameter update"
        Optimizer->>Params: "update_values(theta_new)"
    else Constrained Update
        Optimizer->>QP_Solver: "Solve QP with bounds"
        QP_Solver->>Optimizer: "Optimal Δθ"
        Optimizer->>Params: "update_values(theta + Δθ)"
    end
    
    opt Learning Rate Scheduling
        Agent->>Optimizer: "step() on hook trigger"
        Optimizer->>Optimizer: "lr_scheduler.step()"
    end
    
    Optimizer->>Agent: "Return solver status"
```

Sources: [src/mpcrl/optim/gradient_based_optimizer.py:122-154](), [src/mpcrl/optim/gradient_based_optimizer.py:91-93]()

### Parameter Management

The optimizer requires initialization with the learnable parameters dictionary before use:

```python
# From agent initialization
optimizer.set_learnable_parameters(self.learnable_parameters)
```

This setup enables:
- Access to parameter bounds for constraint handling
- Direct parameter updates via the dictionary interface
- Automatic QP solver initialization based on constraint presence

Sources: [src/mpcrl/optim/base_optimizer.py:27-37]()

The gradient-based optimization framework provides a robust foundation for parameter updates in MPC-RL, handling both simple unconstrained updates and complex constrained optimization scenarios transparently.

---

# Page: Specific Optimizers

# Specific Optimizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/module-reference.rst](docs/module-reference.rst)
- [src/mpcrl/optim/__init__.py](src/mpcrl/optim/__init__.py)
- [src/mpcrl/optim/adam.py](src/mpcrl/optim/adam.py)
- [src/mpcrl/optim/gradient_descent.py](src/mpcrl/optim/gradient_descent.py)
- [src/mpcrl/optim/newton_method.py](src/mpcrl/optim/newton_method.py)
- [src/mpcrl/optim/rmsprop.py](src/mpcrl/optim/rmsprop.py)
- [tests/test_optim.py](tests/test_optim.py)

</details>



This document covers the concrete implementations of gradient-based optimization algorithms available in mpcrl. These optimizers are used to update learnable parameters in MPC controllers during reinforcement learning training. For the base optimization framework and interface, see [Gradient-Based Optimizers](#5.1). For parameter scheduling functionality, see [Schedulers](#5.3).

## Available Optimizers

The mpcrl library provides four concrete optimizer implementations, each with distinct characteristics and use cases:

| Optimizer | Order | Key Features | Aliases |
|-----------|--------|--------------|---------|
| `GradientDescent` | 1st | Momentum, Nesterov, Weight decay | `GD` |
| `NewtonMethod` | 2nd | Hessian-based, Cholesky factorization | `NM` |
| `Adam` | 1st | Adaptive rates, AMSGrad, AdamW variants | - |
| `RMSprop` | 1st | Adaptive rates, Centered variant | - |

Sources: [src/mpcrl/optim/__init__.py:7-26]()

## Optimizer Class Hierarchy

```mermaid
classDiagram
    class GradientBasedOptimizer {
        <<abstract>>
        +learning_rate
        +hook
        +max_percentage_update
        +set_learnable_parameters()
        +update()
        +step()
    }
    
    class GradientDescent {
        +momentum: float
        +dampening: float
        +nesterov: bool
        +weight_decay: float
        +_first_order_update()
    }
    
    class NewtonMethod {
        +weight_decay: float
        +cho_before_update: bool
        +cho_maxiter: int
        +_second_order_update()
    }
    
    class Adam {
        +betas: tuple
        +eps: float
        +weight_decay: float
        +decoupled_weight_decay: bool
        +amsgrad: bool
        +_first_order_update()
    }
    
    class RMSprop {
        +alpha: float
        +eps: float
        +weight_decay: float
        +momentum: float
        +centered: bool
        +_first_order_update()
    }
    
    GradientBasedOptimizer <|-- GradientDescent
    GradientBasedOptimizer <|-- NewtonMethod
    GradientBasedOptimizer <|-- Adam
    GradientBasedOptimizer <|-- RMSprop
```

Sources: [src/mpcrl/optim/gradient_descent.py:11](), [src/mpcrl/optim/newton_method.py:12](), [src/mpcrl/optim/adam.py:12](), [src/mpcrl/optim/rmsprop.py:12]()

## Gradient Descent

The `GradientDescent` optimizer implements first-order gradient descent with momentum support. It follows the PyTorch SGD implementation with extensions for constrained parameter updates.

### Key Features

- **Basic Update Rule**: θ ← θ - α·g
- **Momentum Support**: Maintains momentum buffers for smoother updates
- **Nesterov Acceleration**: Optional lookahead momentum
- **Weight Decay**: L2 regularization support

### Implementation Details

The core update logic is implemented in the `_gd` helper function:

```mermaid
flowchart TD
    A["gradient input"] --> B["Apply weight decay"]
    B --> C{"momentum > 0?"}
    C -->|Yes| D["Update momentum buffer"]
    C -->|No| E["dtheta = -lr * gradient"]
    D --> F{"nesterov?"}
    F -->|Yes| G["Add momentum to gradient"]
    F -->|No| H["Use momentum buffer as gradient"]
    G --> E
    H --> E
    E --> I["Return parameter update"]
```

The constrained update uses a QP solver when parameter bounds are specified, solving:

min_Δθ ½‖Δθ‖² + α·g^T·Δθ subject to bounds

Sources: [src/mpcrl/optim/gradient_descent.py:140-163](), [src/mpcrl/optim/gradient_descent.py:130-137]()

## Newton Method

The `NewtonMethod` optimizer implements second-order optimization using Hessian information. It uses Cholesky decomposition for numerical stability and supports both unconstrained and constrained parameter updates.

### Key Features

- **Second-Order Updates**: Uses Hessian matrix H for updates: θ ← θ - α·H⁻¹·g
- **Cholesky Factorization**: Ensures positive definiteness via `cholesky_added_multiple_identity`
- **Flexible QP Formulation**: Two modes controlled by `cho_before_update` parameter
- **Robust Linear Solving**: Uses `scipy.linalg.cho_solve` for efficient computation

### Update Modes

```mermaid
flowchart TD
    A["Hessian H, gradient g"] --> B["Cholesky factorization L"]
    B --> C{"Constrained?"}
    C -->|No| D["Unconstrained update"]
    C -->|Yes| E{"cho_before_update?"}
    
    D --> F["dtheta = -lr * cho_solve((L,True), g)"]
    
    E -->|False| G["QP: H=L*L^T, G=lr*g"]
    E -->|True| H["Pre-solve: G=H^(-1)*g, H=I"]
    
    G --> I["Solve QP"]
    H --> I
    I --> J["Return constrained update"]
    F --> K["Return unconstrained update"]
```

Sources: [src/mpcrl/optim/newton_method.py:123-144](), [src/mpcrl/optim/newton_method.py:147-188]()

## Adam Optimizer

The `Adam` optimizer implements the popular adaptive learning rate algorithm with support for both Adam and AdamW variants, plus AMSGrad.

### Key Features

- **Adaptive Learning Rates**: Individual rates per parameter based on gradient statistics
- **Bias Correction**: Corrects for initialization bias in moment estimates
- **AdamW Support**: Decoupled weight decay via `decoupled_weight_decay` flag
- **AMSGrad Variant**: Maintains maximum of squared gradients when `amsgrad=True`

### Internal State Management

The optimizer maintains several internal arrays that are initialized when learnable parameters are set:

| State Variable | Purpose | Shape |
|----------------|---------|-------|
| `_exp_avg` | First moment estimate (gradient) | (n_params,) |
| `_exp_avg_sq` | Second moment estimate (squared gradient) | (n_params,) |
| `_max_exp_avg_sq` | Maximum second moment (AMSGrad only) | (n_params,) |
| `_step` | Step counter for bias correction | scalar |

### Update Algorithm

```mermaid
flowchart TD
    A["gradient g, step t"] --> B["Update exponential averages"]
    B --> C["m_t = β₁*m_(t-1) + (1-β₁)*g"]
    C --> D["v_t = β₂*v_(t-1) + (1-β₂)*g²"]
    D --> E{"AMSGrad?"}
    E -->|Yes| F["v̂_t = max(v̂_(t-1), v_t)"]
    E -->|No| G["v̂_t = v_t"]
    F --> H["Bias correction"]
    G --> H
    H --> I["step_size = lr / (1-β₁^t)"]
    I --> J["denom = √(v̂_t)/(1-β₂^t)^0.5 + ε"]
    J --> K["dtheta = -step_size * m_t / denom"]
```

Sources: [src/mpcrl/optim/adam.py:110-117](), [src/mpcrl/optim/adam.py:156-182]()

## RMSprop Optimizer

The `RMSprop` optimizer implements root mean square propagation with optional centering and momentum, following the PyTorch implementation.

### Key Features

- **Adaptive Learning Rates**: Based on running average of squared gradients
- **Centered Variant**: Uses gradient mean for better normalization when `centered=True`
- **Momentum Support**: Optional momentum buffering
- **Numerical Stability**: Configurable epsilon for denominator

### State Variables

| Variable | Purpose | Condition |
|----------|---------|-----------|
| `_square_avg` | Running average of squared gradients | Always |
| `_grad_avg` | Running average of gradients | When `centered=True` |
| `_momentum_buf` | Momentum buffer | When `momentum > 0` |

### Algorithm Flow

```mermaid
flowchart TD
    A["gradient g"] --> B["square_avg = α*square_avg + (1-α)*g²"]
    B --> C{"centered?"}
    C -->|Yes| D["grad_avg = α*grad_avg + (1-α)*g"]
    C -->|No| E["avg = √(square_avg)"]
    D --> F["avg = √(square_avg - grad_avg²)"]
    F --> G["avg = avg + eps"]
    E --> G
    G --> H{"momentum > 0?"}
    H -->|Yes| I["momentum_buf = momentum*momentum_buf + g/avg"]
    H -->|No| J["dtheta = -lr * g/avg"]
    I --> K["dtheta = -lr * momentum_buf"]
    K --> L["Return update"]
    J --> L
```

Sources: [src/mpcrl/optim/rmsprop.py:109-116](), [src/mpcrl/optim/rmsprop.py:150-176]()

## Constraint Handling

All optimizers support constrained parameter updates through a unified Quadratic Programming (QP) approach. When parameter bounds are specified or `max_percentage_update` is set, the unconstrained update is projected onto the feasible region.

### QP Formulation

The general QP problem solved for constrained updates is:

```
min_Δθ  ½ Δθᵀ H Δθ + Gᵀ Δθ
s.t.    lb ≤ θ + Δθ ≤ ub
```

Where the Hessian `H` and gradient `G` depend on the optimizer:

| Optimizer | H | G | Notes |
|-----------|---|---|-------|
| GradientDescent | I | -dtheta | Identity Hessian |
| NewtonMethod | L·Lᵀ or I | lr·g or H⁻¹·g | Depends on `cho_before_update` |
| Adam | I | -dtheta | Identity Hessian |
| RMSprop | I | -dtheta | Identity Hessian |

### Update Bounds Calculation

The `_get_update_bounds` method calculates feasible update ranges:

```mermaid
flowchart TD
    A["Current parameters θ"] --> B["Parameter bounds [lb, ub]"]
    B --> C["Basic bounds: [lb-θ, ub-θ]"]
    C --> D{"max_percentage_update set?"}
    D -->|Yes| E["Percentage bounds: [-p*|θ|, +p*|θ|]"]
    D -->|No| F["Use basic bounds"]
    E --> G["Take intersection of bounds"]
    F --> H["Return final bounds"]
    G --> H
```

Sources: [src/mpcrl/optim/gradient_based_optimizer.py:86-109]()

## Testing and Validation

The optimizers are extensively tested against PyTorch implementations to ensure correctness:

### Test Strategy

1. **Compatibility Testing**: Adam and RMSprop are tested against `torch.optim.Adam`, `torch.optim.AdamW`, and `torch.optim.RMSprop`
2. **Constraint Testing**: All optimizers tested with tight and loose parameter bounds
3. **Parameterized Testing**: Multiple configurations tested using `@parameterized.expand`
4. **Numerical Precision**: Updates verified to match PyTorch within `rtol=1e-6, atol=1e-6`

### Test Data Flow

```mermaid
sequenceDiagram
    participant TorchModel as "torch.nn.Linear"
    participant TorchOpt as "torch.optim.Optimizer"
    participant CasADiModel as "CasADi Function"
    participant MpcrlOpt as "mpcrl Optimizer"
    
    loop 20 iterations
        TorchModel->>TorchModel: Forward pass
        TorchModel->>TorchOpt: Compute gradients
        TorchOpt->>TorchModel: Update parameters
        
        CasADiModel->>CasADiModel: Evaluate function
        CasADiModel->>MpcrlOpt: Pass gradients
        MpcrlOpt->>CasADiModel: Update parameters
        
        Note over TorchModel,MpcrlOpt: Assert predictions match
        Note over TorchModel,MpcrlOpt: Assert parameters match
        Note over TorchModel,MpcrlOpt: Assert gradients match
    end
```

Sources: [tests/test_optim.py:244-350](), [tests/test_optim.py:352-457]()

---

# Page: Schedulers

# Schedulers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/schedulers.py](src/mpcrl/core/schedulers.py)
- [src/mpcrl/optim/gradient_free_optimizer.py](src/mpcrl/optim/gradient_free_optimizer.py)

</details>



Schedulers provide adaptive parameter adjustment mechanisms for optimization algorithms and exploration strategies. They enable automatic decay or modification of learning rates, exploration probabilities, and other hyperparameters during training to improve convergence and performance.

This document covers the scheduler system implemented in the `mpcrl.core.schedulers` module. For information about the optimization algorithms that use these schedulers, see [Specific Optimizers](#5.2). For exploration strategies that leverage schedulers, see [Exploration Strategies](#2.3).

## Base Scheduler Architecture

The scheduler system is built around a generic abstract base class `Scheduler` that defines the interface for all scheduling algorithms. All schedulers maintain a `value` attribute that gets updated through the `step()` method.

```mermaid
classDiagram
    class Scheduler~ScType~ {
        <<abstract>>
        +ScType value
        +__init__(init_value: ScType)
        +step() void*
        +__repr__() string
    }
    
    class NoScheduling~ScType~ {
        +step() void
    }
    
    class ExponentialScheduler~ScType~ {
        +ScType factor
        +__init__(init_value: ScType, factor: ScType)
        +step() void
    }
    
    class LinearScheduler~ScType~ {
        +ScType init_value
        +ScType final_value
        +int total_steps
        +Generator generator
        +__init__(init_value, final_value, total_steps)
        +step() void
    }
    
    class LogLinearScheduler~ScType~ {
        +ScType init_value
        +ScType final_value
        +int total_steps
        +Generator generator
        +step() void
    }
    
    class Chain~ScType~ {
        +Iterator schedulers
        +Scheduler _current_scheduler
        +Optional~int~ _current_steps
        +step() void
        +_next_scheduler() void
    }
    
    Scheduler <|-- NoScheduling
    Scheduler <|-- ExponentialScheduler
    Scheduler <|-- LinearScheduler
    ExponentialScheduler <|-- LogLinearScheduler
    Scheduler <|-- Chain
```

**Sources:** [src/mpcrl/core/schedulers.py:20-57]()

## Concrete Scheduler Implementations

### NoScheduling

The `NoScheduling` class provides a null scheduler that maintains a constant value throughout training. It serves as a default option when no parameter scheduling is desired.

```mermaid
graph LR
    A["NoScheduling"] --> B["value = init_value"]
    B --> C["step() → no change"]
    C --> B
```

**Sources:** [src/mpcrl/core/schedulers.py:59-65]()

### ExponentialScheduler

The `ExponentialScheduler` implements exponential decay following the formula:

```
v_k = v_0 * factor^k
```

Where `v_0` is the initial value, `factor` is the decay factor, and `k` is the step count.

| Parameter | Type | Description |
|-----------|------|-------------|
| `init_value` | `ScType` | Starting value for the scheduler |
| `factor` | `ScType` | Multiplicative decay factor per step |

**Sources:** [src/mpcrl/core/schedulers.py:67-94]()

### LinearScheduler

The `LinearScheduler` provides linear interpolation between initial and final values over a fixed number of steps:

```
v_k = v_0 + (v_N - v_0) * (k/N)
```

This scheduler uses Python's `itertools.accumulate` with `itertools.repeat` for efficient computation.

| Parameter | Type | Description |
|-----------|------|-------------|
| `init_value` | `ScType` | Starting value |
| `final_value` | `ScType` | Target value after `total_steps` |
| `total_steps` | `int` | Number of steps to reach final value |

**Sources:** [src/mpcrl/core/schedulers.py:96-137]()

### LogLinearScheduler

The `LogLinearScheduler` performs linear interpolation in logarithmic space, following:

```
v_k = v_0 * exp(ln(v_N/v_0) * (k/N))
```

This scheduler inherits from `ExponentialScheduler` and computes the appropriate exponential factor.

**Sources:** [src/mpcrl/core/schedulers.py:139-184]()

## Scheduler Chaining

The `Chain` class enables sequential composition of multiple schedulers, allowing complex scheduling patterns by combining simpler ones.

```mermaid
graph TD
    A["Chain.__init__"] --> B["schedulers: Iterator"]
    B --> C["_next_scheduler()"]
    C --> D["_current_scheduler"]
    D --> E["step()"]
    E --> F{"_current_steps?"}
    F -->|"Some(n)"| G["Decrement steps"]
    F -->|"None"| H["Call scheduler.step()"]
    G --> I{"steps == 0?"}
    I -->|"Yes"| C
    I -->|"No"| J["Update value"]
    H --> K{"StopIteration?"}
    K -->|"Yes"| C
    K -->|"No"| J
    J --> L["self.value = _current_scheduler.value"]
```

The `Chain` accepts an iterable of either:
- `Scheduler` instances (run until `StopIteration`)
- `(Scheduler, int)` tuples (run for specified number of steps)

**Sources:** [src/mpcrl/core/schedulers.py:186-234]()

## Integration with Optimization System

Schedulers integrate with the optimization system primarily through exploration strategies and update mechanisms. The generic type parameter `ScType` supports integers, floats, and NumPy arrays.

```mermaid
graph TB
    subgraph "Exploration Strategies"
        A["EpsilonGreedyExploration"] --> B["Scheduler[float]"]
        C["OrnsteinUhlenbeckExploration"] --> D["Scheduler[float]"]
        E["GreedyExploration"] --> F["Scheduler[float]"]
    end
    
    subgraph "Update Strategies"
        G["UpdateStrategy"] --> H["Scheduler[int]"]
    end
    
    subgraph "Optimizers"
        I["GradientBasedOptimizer"] --> J["Learning Rate Scheduling"]
        J --> K["Scheduler[float]"]
    end
    
    subgraph "Scheduler Types"
        B --> L["NoScheduling"]
        B --> M["ExponentialScheduler"]
        B --> N["LinearScheduler"]
        B --> O["LogLinearScheduler"]
        B --> P["Chain"]
        
        D --> L
        D --> M
        D --> N
        D --> O
        D --> P
        
        F --> L
        F --> M
        F --> N
        F --> O
        F --> P
        
        H --> L
        H --> M
        H --> N
        H --> O
        H --> P
        
        K --> L
        K --> M
        K --> N
        K --> O
        K --> P
    end
```

**Sources:** [src/mpcrl/core/schedulers.py:17]()

## Type Safety and Generic Support

The scheduler system uses generic types to ensure type safety across different numeric types:

```python
ScType = TypeVar("ScType", int, float, npt.NDArray[np.int_], npt.NDArray[np.floating])
```

This allows schedulers to work with:
- Scalar integers and floats
- NumPy integer arrays
- NumPy floating-point arrays

The type system ensures that arithmetic operations (`*`, `+`, `-`, `/`) are valid for the scheduled values.

**Sources:** [src/mpcrl/core/schedulers.py:17]()

## Error Handling

Schedulers implement a consistent error handling pattern where finite schedulers raise `StopIteration` when they reach their final step. This enables:

- Proper termination of `LinearScheduler` and `LogLinearScheduler` 
- Chaining behavior in the `Chain` class
- Integration with training loops that need to detect scheduling completion

**Sources:** [src/mpcrl/core/schedulers.py:33-34](), [src/mpcrl/core/schedulers.py:47-50](), [src/mpcrl/core/schedulers.py:216-217]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/util/control.py](src/mpcrl/util/control.py)
- [src/mpcrl/util/iters.py](src/mpcrl/util/iters.py)
- [src/mpcrl/util/math.py](src/mpcrl/util/math.py)
- [tests/test_util.py](tests/test_util.py)

</details>



The utilities module provides foundational mathematical, control-theoretic, and system helper functions that support the core MPC-RL algorithms. These utilities handle low-level operations like LQR solving, numerical integration, basis function generation, and matrix factorization that are essential for implementing model predictive control and reinforcement learning algorithms.

The utilities are organized into specialized submodules covering control theory, mathematics, iterators, object naming, and random seeding. For information about optimization algorithms that update learnable parameters, see [Optimization](#5). For details about MPC integration and warm start strategies, see [MPC Integration](#4).

## Utilities Module Organization

```mermaid
graph TB
    subgraph "mpcrl.util Package"
        CONTROL["control.py<br/>Control Theory Functions"]
        MATH["math.py<br/>Mathematical Operations"]
        ITERS["iters.py<br/>Iterator Utilities"]
        NAMED["named.py<br/>Named Base Class"]
        SEEDING["seeding.py<br/>Random Seeding"]
    end
    
    subgraph "Control Theory Functions"
        LQR["lqr()"]
        DLQR["dlqr()"]
        RK4["rk4()"]
        CBF["cbf()"]
        DCBF["dcbf()"]
        ICCBF["iccbf()"]
    end
    
    subgraph "Mathematical Functions"
        CHOL["cholesky_added_multiple_identity()"]
        MONO_POW["monomial_powers()"]
        MONO_BASIS["monomials_basis_function()"]
        DUAL_NORM["dual_norm()"]
        LIE_DERIV["lie_derivative()"]
        CLIP["clip()"]
        SUMMARIZE["summarize_array()"]
    end
    
    subgraph "Other Utilities"
        BOOL_CYCLE["bool_cycle()"]
        NAMED_BASE["Named"]
        MK_SEED["mk_seed()"]
    end
    
    CONTROL --> LQR
    CONTROL --> DLQR
    CONTROL --> RK4
    CONTROL --> CBF
    CONTROL --> DCBF
    CONTROL --> ICCBF
    
    MATH --> CHOL
    MATH --> MONO_POW
    MATH --> MONO_BASIS
    MATH --> DUAL_NORM
    MATH --> LIE_DERIV
    MATH --> CLIP
    MATH --> SUMMARIZE
    
    ITERS --> BOOL_CYCLE
    NAMED --> NAMED_BASE
    SEEDING --> MK_SEED
```

*Sources: [tests/test_util.py:9](), [src/mpcrl/util/control.py](), [src/mpcrl/util/math.py](), [src/mpcrl/util/iters.py]()*

## Utilities Integration in MPC-RL Framework

```mermaid
graph TD
    subgraph "MPC-RL Agents"
        LSTD_Q["LstdQLearningAgent"]
        LSTD_DPG["LstdDpgAgent"]
        GLOBOPT["GlobOptLearningAgent"]
    end
    
    subgraph "MPC Controllers"
        MPC["csnlp.Mpc"]
        NLP["NLP Solver"]
    end
    
    subgraph "Optimization System"
        OPTIM["GradientBasedOptimizer"]
        NEWTON["NewtonMethod"]
    end
    
    subgraph "Control Utilities"
        LQR_UTIL["lqr(), dlqr()"]
        RK4_UTIL["rk4()"]
        CBF_UTIL["cbf(), dcbf(), iccbf()"]
    end
    
    subgraph "Math Utilities"
        CHOL_UTIL["cholesky_added_multiple_identity()"]
        MONO_UTIL["monomials_basis_function()"]
        NORM_UTIL["dual_norm()"]
        LIE_UTIL["lie_derivative()"]
    end
    
    subgraph "System Utilities"
        NAMED_UTIL["Named"]
        ITER_UTIL["bool_cycle()"]
        SEED_UTIL["mk_seed()"]
    end
    
    %% Agent connections to utilities
    LSTD_Q --> MONO_UTIL
    LSTD_DPG --> MONO_UTIL
    
    %% MPC connections
    MPC --> LQR_UTIL
    MPC --> RK4_UTIL
    MPC --> CBF_UTIL
    
    %% Optimization connections
    NEWTON --> CHOL_UTIL
    OPTIM --> NORM_UTIL
    
    %% Control barrier functions use Lie derivatives
    CBF_UTIL --> LIE_UTIL
    CBF_UTIL --> NORM_UTIL
    
    %% Agents use named base class
    LSTD_Q --> NAMED_UTIL
    LSTD_DPG --> NAMED_UTIL
    GLOBOPT --> NAMED_UTIL
```

*Sources: [src/mpcrl/util/control.py:1-7](), [src/mpcrl/util/math.py:1-4](), [tests/test_util.py:12](), [tests/test_util.py:15-34]()*

## Control Theory Utilities

The control utilities provide fundamental algorithms for optimal control and safety-critical systems. These functions support both continuous-time and discrete-time formulations and are essential for MPC implementations.

### LQR Solvers

| Function | Purpose | Returns |
|----------|---------|---------|
| `lqr()` | Continuous-time Linear Quadratic Regulator | Optimal feedback gain `K`, cost-to-go matrix `P` |
| `dlqr()` | Discrete-time Linear Quadratic Regulator | Optimal feedback gain `K`, cost-to-go matrix `P` |

Both functions solve the infinite-horizon optimal control problem for linear systems with quadratic costs. The `lqr()` function handles continuous-time systems with dynamics `ẋ = Ax + Bu`, while `dlqr()` handles discrete-time systems with dynamics `x_{t+1} = Ax_t + Bu_t`.

```mermaid
graph TD
    subgraph "LQR Problem Formulation"
        SYSTEM["Linear System<br/>ẋ = Ax + Bu (continuous)<br/>x+ = Ax + Bu (discrete)"]
        COST["Quadratic Cost<br/>∫(x'Qx + u'Ru + 2x'Mu)dt"]
        SOLUTION["Optimal Control<br/>u = -Kx"]
    end
    
    subgraph "Implementation"
        LQR_FUNC["lqr(A, B, Q, R, M=None)"]
        DLQR_FUNC["dlqr(A, B, Q, R, M=None)"]
        
        CONT_ARE["solve_continuous_are()"]
        DISC_ARE["solve_discrete_are()"]
    end
    
    SYSTEM --> COST
    COST --> SOLUTION
    
    LQR_FUNC --> CONT_ARE
    DLQR_FUNC --> DISC_ARE
    
    CONT_ARE --> SOLUTION
    DISC_ARE --> SOLUTION
```

*Sources: [src/mpcrl/util/control.py:23-74](), [src/mpcrl/util/control.py:77-128](), [tests/test_util.py:135-199]()*

### Numerical Integration

The `rk4()` function implements fourth-order Runge-Kutta integration for discretizing continuous-time dynamics. This is particularly useful for converting continuous-time system models into discrete-time equivalents for MPC formulations.

```mermaid
graph LR
    subgraph "Runge-Kutta 4 Integration"
        CONT_DYN["Continuous Dynamics<br/>ẋ = f(x)"]
        RK4_FUNC["rk4(f, x0, dt, M)"]
        DISC_DYN["Discrete Dynamics<br/>x_{k+1} = f_d(x_k)"]
    end
    
    subgraph "RK4 Steps"
        K1["k1 = f(x)"]
        K2["k2 = f(x + k1*dt/2)"]
        K3["k3 = f(x + k2*dt/2)"]
        K4["k4 = f(x + k3*dt)"]
        UPDATE["x+ = x + (k1+2k2+2k3+k4)*dt/6"]
    end
    
    CONT_DYN --> RK4_FUNC
    RK4_FUNC --> DISC_DYN
    
    RK4_FUNC --> K1
    K1 --> K2
    K2 --> K3
    K3 --> K4
    K4 --> UPDATE
    UPDATE --> DISC_DYN
```

*Sources: [src/mpcrl/util/control.py:131-169](), [tests/test_util.py:201-214]()*

### Control Barrier Functions

Control Barrier Functions (CBFs) provide mathematical tools for ensuring safety constraints in control systems. The utilities include implementations for continuous-time (`cbf`), discrete-time (`dcbf`), and input-constrained (`iccbf`) variants.

| Function | Domain | Constraint Form | Purpose |
|----------|--------|-----------------|---------|
| `cbf()` | Continuous-time | `h(x) ≥ 0` | Safety constraint enforcement |
| `dcbf()` | Discrete-time | `h(x) ≥ 0` | Safety constraint enforcement |
| `iccbf()` | Continuous-time | `h(x) ≥ 0`, `‖u‖_p ≤ b` | Safety with input constraints |

*Sources: [src/mpcrl/util/control.py:172-244](), [src/mpcrl/util/control.py:247-318](), [src/mpcrl/util/control.py:321-415](), [tests/test_util.py:216-354]()*

## Mathematical Utilities

The mathematical utilities provide numerical algorithms and basis functions that support function approximation, optimization, and numerical stability in MPC-RL algorithms.

### Matrix Operations

The `cholesky_added_multiple_identity()` function ensures positive definiteness of Hessian matrices by adding multiples of the identity matrix until Cholesky factorization succeeds. This is critical for second-order optimization methods.

```mermaid
graph TD
    subgraph "Cholesky Factorization with Regularization"
        INPUT["Matrix A"]
        CHECK["A positive definite?"]
        ADD_ID["A' = A + τI"]
        CHOL["Cholesky: L = chol(A')"]
        SUCCESS["Return L"]
        
        INPUT --> CHECK
        CHECK -->|No| ADD_ID
        ADD_ID --> CHOL
        CHOL -->|Success| SUCCESS
        CHOL -->|Failure| ADD_ID
        CHECK -->|Yes| CHOL
    end
    
    subgraph "Algorithm Parameters"
        BETA["β = 1e-3 (initial tolerance)"]
        TAU["τ = max(1.05*τ, β)"]
        MAXITER["maxiter = 1000"]
    end
    
    ADD_ID --> TAU
    TAU --> BETA
    CHOL --> MAXITER
```

*Sources: [src/mpcrl/util/math.py:56-94](), [tests/test_util.py:37-49]()*

### Basis Functions

The monomial utilities create polynomial basis functions for value function approximation in reinforcement learning:

| Function | Purpose | Output |
|----------|---------|--------|
| `monomial_powers()` | Generate power combinations for degree-k monomials | Matrix of powers |
| `monomials_basis_function()` | Create CasADi function for monomial basis | `casadi.Function` |

The `monomials_basis_function()` creates a function `Φ(s)` that maps input vectors to polynomial features, enabling linear function approximation of nonlinear value functions.

*Sources: [src/mpcrl/util/math.py:124-222](), [tests/test_util.py:51-105]()*

### Norm Calculations

The `dual_norm()` function computes dual norms essential for control barrier functions with input constraints. For a given norm order `p`, it computes the conjugate norm `q` where `1/p + 1/q = 1`.

```mermaid
graph TD
    subgraph "Dual Norm Computation"
        INPUT["Vector x, Order p"]
        CHECK_ORDER["Check norm order"]
        
        CASE_1["p = 1 → ‖x‖_∞"]
        CASE_2["p = 2 → ‖x‖_2"]
        CASE_INF["p = ∞ → ‖x‖_1"]
        CASE_GEN["General: q = p/(p-1)<br/>‖x‖_q"]
        
        INPUT --> CHECK_ORDER
        CHECK_ORDER --> CASE_1
        CHECK_ORDER --> CASE_2
        CHECK_ORDER --> CASE_INF
        CHECK_ORDER --> CASE_GEN
    end
```

*Sources: [src/mpcrl/util/math.py:274-305](), [tests/test_util.py:107-124]()*

## System Utilities

### Named Base Class

The `Named` class provides automatic naming functionality for agents and other objects, ensuring unique identifiers for debugging and logging purposes.

```mermaid
graph TD
    subgraph "Named Class Functionality"
        INIT["__init__(name=None)"]
        CHECK["name provided?"]
        AUTO_NAME["Generate: ClassName + counter"]
        SET_NAME["Set provided name"]
        
        INIT --> CHECK
        CHECK -->|No| AUTO_NAME
        CHECK -->|Yes| SET_NAME
    end
    
    subgraph "Usage Example"
        AGENT1["DummyAgent() → 'DummyAgent0'"]
        AGENT2["DummyAgent() → 'DummyAgent1'"]
        AGENT3["DummyAgent('custom') → 'custom'"]
    end
```

*Sources: [tests/test_util.py:12](), [tests/test_util.py:15-34]()*

### Iterator Utilities

The `bool_cycle()` function creates infinite iterators for controlling update frequencies and scheduling in RL algorithms.

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `frequency` | How often `True` appears | `frequency=3` → `[False, False, True, False, False, True, ...]` |
| `starts_with` | Initial value | `starts_with=True` → `[True, False, False, True, ...]` |

*Sources: [src/mpcrl/util/iters.py:7-31](), [tests/test_util.py:357-366]()*

### Random Seeding

The `mk_seed()` function generates random seeds for reproducible experiments, ensuring seeds are within the valid range `[0, 2^32)`.

*Sources: [tests/test_util.py:368-372]()*

## Utility Functions Summary

| Category | Key Functions | Primary Use Cases |
|----------|---------------|-------------------|
| **Control** | `lqr`, `dlqr`, `rk4`, `cbf`, `dcbf` | MPC controller design, safety constraints |
| **Mathematics** | `cholesky_added_multiple_identity`, `monomials_basis_function`, `dual_norm` | Optimization stability, function approximation |
| **System** | `Named`, `bool_cycle`, `mk_seed` | Object management, scheduling, reproducibility |

These utilities form the mathematical and algorithmic foundation that enables the higher-level MPC-RL algorithms to operate reliably and efficiently across different problem domains.

*Sources: [src/mpcrl/util/control.py](), [src/mpcrl/util/math.py](), [src/mpcrl/util/iters.py](), [tests/test_util.py]()*

---

# Page: Control Theory Utilities

# Control Theory Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/util/control.py](src/mpcrl/util/control.py)
- [src/mpcrl/util/iters.py](src/mpcrl/util/iters.py)
- [src/mpcrl/util/math.py](src/mpcrl/util/math.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This document covers the control theory utility functions provided in the `mpcrl.util.control` module. These utilities include Linear Quadratic Regulator (LQR) solvers, numerical integration methods, and Control Barrier Function (CBF) implementations that support the core MPC-RL framework.

For mathematical utility functions such as Cholesky decomposition and monomial basis functions, see [Mathematical Utilities](#6.2). For information about how these utilities integrate with MPC controllers, see [MPC Integration](#4).

## Function Overview

The control theory utilities provide fundamental building blocks for optimal control and safety-critical control applications:

```mermaid
graph TB
    subgraph "Control Theory Utilities"
        LQR["lqr()"]
        DLQR["dlqr()"] 
        RK4["rk4()"]
        CBF["cbf()"]
        DCBF["dcbf()"]
        ICCBF["iccbf()"]
    end
    
    subgraph "Mathematical Dependencies"
        LIE["lie_derivative()"]
        DUAL["dual_norm()"]
    end
    
    subgraph "Applications"
        OPT_CTRL["Optimal Control"]
        SAFETY["Safety Constraints"]
        DISCRETIZATION["System Discretization"]
    end
    
    LQR --> OPT_CTRL
    DLQR --> OPT_CTRL
    RK4 --> DISCRETIZATION
    CBF --> SAFETY
    DCBF --> SAFETY
    ICCBF --> SAFETY
    
    CBF --> LIE
    DCBF --> LIE
    ICCBF --> LIE
    ICCBF --> DUAL
```

**Sources:** [src/mpcrl/util/control.py:1-416](), [src/mpcrl/util/math.py:245-306]()

## LQR Solvers

The module provides solvers for both continuous-time and discrete-time Linear Quadratic Regulator problems.

### Continuous-Time LQR

The `lqr()` function solves the continuous-time LQR problem for the system ẋ = Ax + Bu with cost function ∫(x^T Q x + u^T R u + 2x^T M u)dt:

| Parameter | Type | Description |
|-----------|------|-------------|
| `A` | `npt.NDArray[np.floating]` | State matrix |
| `B` | `npt.NDArray[np.floating]` | Control input matrix |
| `Q` | `npt.NDArray[np.floating]` | State weighting matrix |
| `R` | `npt.NDArray[np.floating]` | Control input weighting matrix |
| `M` | `Optional[npt.NDArray[np.floating]]` | Mixed state-input weighting matrix |

**Returns:** Tuple of optimal feedback gain `K` and cost-to-go matrix `P` such that u = -Kx minimizes the cost.

### Discrete-Time LQR

The `dlqr()` function solves the discrete-time LQR problem for the system x_{t+1} = Ax_t + Bu_t with cost function Σ(x_t^T Q x_t + u_t^T R u_t + 2x_t^T M u_t):

```mermaid
graph LR
    subgraph "LQR Problem Setup"
        SYS["System: x_{t+1} = Ax_t + Bu_t"]
        COST["Cost: Σ(x^T Q x + u^T R u)"]
    end
    
    subgraph "LQR Solution"
        DLQR_FUNC["dlqr(A, B, Q, R, M)"]
        FEEDBACK["u_t = -K x_t"]
        COST_TO_GO["V(x_t) = x_t^T P x_t"]
    end
    
    SYS --> DLQR_FUNC
    COST --> DLQR_FUNC
    DLQR_FUNC --> FEEDBACK
    DLQR_FUNC --> COST_TO_GO
```

**Sources:** [src/mpcrl/util/control.py:23-128](), [tests/test_util.py:135-199]()

## Numerical Integration

### Runge-Kutta 4th Order

The `rk4()` function implements fourth-order Runge-Kutta integration for discretizing continuous-time dynamics:

```python
# Function signature
def rk4(
    f: Callable[[SymOrNumType], SymOrNumType],
    x0: SymOrNumType,
    dt: float = 1,
    M: int = 1,
) -> SymOrNumType
```

The function takes a continuous-time dynamics function f(x) representing ẋ = f(x) and returns the discretized state after time `dt`. The parameter `M` allows multiple RK4 sub-steps within the integration interval for improved accuracy.

**Example Usage:**
- Discretizing nonlinear continuous-time dynamics for MPC formulation
- Converting continuous-time plant models to discrete-time equivalents
- Accurate numerical simulation of dynamic systems

**Sources:** [src/mpcrl/util/control.py:131-170](), [tests/test_util.py:201-214]()

## Control Barrier Functions

Control Barrier Functions (CBFs) provide a systematic approach to enforce safety constraints in control systems. The module implements three variants:

### Standard CBF

The `cbf()` function constructs a continuous-time Control Barrier Function for constraint h(x) ≥ 0:

```mermaid
graph TB
    subgraph "CBF Construction Process"
        CONSTRAINT["h(x) >= 0"]
        DYNAMICS["ẋ = f(x, u)"]
        ALPHAS["α functions (class K)"]
    end
    
    subgraph "High-Order CBF Recursion"
        PHI0["φ_0(x) = h(x)"]
        PHI1["φ_1(x) = L_f φ_0 + α_1(φ_0)"]
        PHI2["φ_m(x) = L_f φ_{m-1} + α_m(φ_{m-1})"]
    end
    
    subgraph "Safety Constraint"
        SAFETY["φ_m(x) >= 0"]
    end
    
    CONSTRAINT --> PHI0
    DYNAMICS --> PHI1
    ALPHAS --> PHI1
    PHI0 --> PHI1
    PHI1 --> PHI2
    PHI2 --> SAFETY
```

**Sources:** [src/mpcrl/util/control.py:172-244](), [tests/test_util.py:216-288]()

### Discrete-Time CBF

The `dcbf()` function implements discrete-time Control Barrier Functions using the recursion:
φ_m(x_k) = φ_{m-1}(x_{k+1}) - φ_{m-1}(x_k) + α_m(φ_{m-1}(x_k))

### Input-Constrained CBF

The `iccbf()` function handles systems with norm-bounded control inputs ||u||_p ≤ b. It uses the control-affine dynamics ẋ = f(x) + g(x)u and computes:

φ_m(x) = L_f φ_{m-1}(x) + inf_{u ∈ U} {L_g φ_{m-1}(x) u} + α_m(φ_{m-1}(x))

The infimum is computed using dual norms to handle various norm constraints (L1, L2, L∞).

**Sources:** [src/mpcrl/util/control.py:247-416](), [tests/test_util.py:290-354]()

## Integration with MPC-RL Framework

These control theory utilities serve several roles within the MPC-RL system:

```mermaid
graph TB
    subgraph "MPC-RL Agents"
        LSTD_Q["LstdQLearningAgent"]
        LSTD_DPG["LstdDpgAgent"]
        GLOB_OPT["GlobOptLearningAgent"]
    end
    
    subgraph "MPC Controllers"
        MPC_CTRL["MPC Controller"]
        NLP_SOLVER["NLP Solver"]
    end
    
    subgraph "Control Utilities Usage"
        LQR_INIT["LQR for initialization"]
        CBF_CONSTRAINTS["CBF safety constraints"]
        RK4_DISC["RK4 discretization"]
    end
    
    subgraph "System Models"
        CONT_DYN["Continuous dynamics"]
        DISC_DYN["Discrete dynamics"]
        SAFETY_SPEC["Safety specifications"]
    end
    
    LSTD_Q --> MPC_CTRL
    LSTD_DPG --> MPC_CTRL
    GLOB_OPT --> MPC_CTRL
    
    MPC_CTRL --> LQR_INIT
    MPC_CTRL --> CBF_CONSTRAINTS
    MPC_CTRL --> RK4_DISC
    
    CONT_DYN --> RK4_DISC
    RK4_DISC --> DISC_DYN
    SAFETY_SPEC --> CBF_CONSTRAINTS
    
    LQR_INIT --> NLP_SOLVER
    CBF_CONSTRAINTS --> NLP_SOLVER
```

**Typical Usage Patterns:**

1. **Controller Initialization:** LQR solutions provide warm-start values for MPC optimization
2. **Safety Enforcement:** CBFs are embedded as constraints in MPC formulations to guarantee safety
3. **Model Discretization:** RK4 converts continuous-time plant models to discrete-time for MPC
4. **Constraint Formulation:** CBF constraints are added to the MPC optimization problem

**Sources:** [src/mpcrl/util/control.py:1-416](), [tests/test_util.py:134-354]()

---

# Page: Mathematical Utilities

# Mathematical Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/util/control.py](src/mpcrl/util/control.py)
- [src/mpcrl/util/iters.py](src/mpcrl/util/iters.py)
- [src/mpcrl/util/math.py](src/mpcrl/util/math.py)
- [tests/test_util.py](tests/test_util.py)

</details>



This section covers mathematical helper functions and utilities used throughout the mpcrl library. These functions provide essential numerical operations including matrix decomposition, polynomial basis construction, symbolic calculus, and norm calculations. For control-specific mathematical functions such as LQR solvers and control barrier functions, see [Control Theory Utilities](#6.1).

## Overview

The mathematical utilities in mpcrl are organized into several categories: matrix operations for numerical stability, polynomial and monomial functions for function approximation, symbolic calculus operations, and general mathematical helpers. These utilities support the core functionality of MPC-based reinforcement learning algorithms.

```mermaid
graph TB
    subgraph "Matrix Operations"
        CHOL["cholesky_added_multiple_identity()"]
        SUMM["summarize_array()"]
    end
    
    subgraph "Polynomial/Monomial"
        NCHOOSE["nchoosek()"]
        MONPOW["monomial_powers()"]
        MONBASIS["monomials_basis_function()"]
    end
    
    subgraph "Calculus Operations"
        LIE["lie_derivative()"]
    end
    
    subgraph "Norm/Clipping"
        DUAL["dual_norm()"]
        CLIP["clip()"]
    end
    
    subgraph "Iterator Utilities"
        BOOLCYC["bool_cycle()"]
    end
    
    subgraph "Core RL Components"
        AGENTS["RL Agents"]
        PARAMS["LearnableParameters"]
        OPTIM["Optimizers"]
    end
    
    CHOL --> OPTIM
    MONBASIS --> AGENTS
    LIE --> AGENTS
    DUAL --> AGENTS
    CLIP --> AGENTS
    BOOLCYC --> AGENTS
```

**Mathematical Utilities Component Structure**

Sources: [src/mpcrl/util/math.py:1-306](), [src/mpcrl/util/iters.py:1-32]()

## Matrix Operations

### Cholesky Decomposition with Identity Addition

The `cholesky_added_multiple_identity()` function provides a robust Cholesky factorization that ensures positive-definiteness by iteratively adding multiples of the identity matrix. This is critical for numerical stability in optimization algorithms.

```mermaid
flowchart TD
    INPUT["Input Matrix A"]
    CHECK["Check min(diag(A))"]
    ADDID["Add τI to A"]
    CHOL["Attempt Cholesky L = chol(A + τI)"]
    SUCCESS["Return L"]
    INCREASE["τ = max(1.05*τ, β)"]
    MAXITER["Max iterations?"]
    ERROR["Raise ValueError"]
    
    INPUT --> CHECK
    CHECK --> ADDID
    ADDID --> CHOL
    CHOL -->|Success| SUCCESS
    CHOL -->|LinAlgError| INCREASE
    INCREASE --> MAXITER
    MAXITER -->|No| CHOL
    MAXITER -->|Yes| ERROR
```

**Cholesky Decomposition Algorithm Flow**

The algorithm implements Algorithm 3.3 from Nocedal & Wright's "Numerical Optimization" book, starting with an initial tolerance β and increasing the regularization parameter τ until the factorization succeeds.

### Array Summarization

The `summarize_array()` function provides statistical summaries of numerical arrays, returning shape, range, mean, and standard deviation information in a formatted string.

Sources: [src/mpcrl/util/math.py:56-94](), [src/mpcrl/util/math.py:20-53](), [tests/test_util.py:37-49]()

## Polynomial and Monomial Utilities

### Binomial Coefficients and Combinations

The `nchoosek()` function emulates MATLAB's functionality, computing either binomial coefficients for integers or all combinations when given an array input.

### Monomial Power Generation

The `monomial_powers()` function computes all possible power combinations for n-dimensional monomials of degree k. For a monomial ∏ᵢ₌₁ⁿ xᵢᵖⁱ, it returns all power vectors (p₁, p₂, ..., pₙ) such that ∑ᵢ₌₁ⁿ pᵢ = k.

```mermaid
graph LR
    INPUT["n=3, k=2"]
    COMPUTE["monomial_powers(3, 2)"]
    OUTPUT["Powers Matrix<br/>[[2,0,0], [1,1,0], [1,0,1],<br/> [0,2,0], [0,1,1], [0,0,2]]"]
    INTERP["Monomials:<br/>x₀², x₀x₁, x₀x₂,<br/>x₁², x₁x₂, x₂²"]
    
    INPUT --> COMPUTE
    COMPUTE --> OUTPUT
    OUTPUT --> INTERP
```

**Monomial Power Generation Example**

### Basis Function Creation

The `monomials_basis_function()` creates CasADi functions that compute polynomial basis vectors for function approximation. This is essential for value function approximation in RL algorithms.

The function creates a basis vector Φ(s) that stacks monomials from minimum to maximum degree:

Φ(s) = [m₀,₁(s), ..., m₀,c₀(s), m₁,₁(s), ..., m₁,c₁(s), ..., mₘ₋ₘ,cₘ₋ₘ(s)]ᵀ

Sources: [src/mpcrl/util/math.py:97-121](), [src/mpcrl/util/math.py:124-166](), [src/mpcrl/util/math.py:169-222](), [tests/test_util.py:51-105]()

## Calculus Operations

### Lie Derivatives

The `lie_derivative()` function computes Lie derivatives of symbolic expressions, which are fundamental in control theory and used extensively in control barrier function calculations.

```mermaid
graph TD
    EX["Expression ex"]
    ARG["Argument arg"]
    FIELD["Vector field"]
    ORDER["Order n"]
    
    JACOB["∂ex/∂arg"]
    MULT["∂ex/∂arg · field"]
    RECUR["Recursive call<br/>for order > 1"]
    RESULT["Lie derivative"]
    
    EX --> JACOB
    ARG --> JACOB
    JACOB --> MULT
    FIELD --> MULT
    MULT --> RECUR
    ORDER --> RECUR
    RECUR --> RESULT
```

**Lie Derivative Computation Flow**

The Lie derivative Lf h(x) of a scalar function h with respect to vector field f is computed as:
Lf h(x) = (∂h/∂x) · f(x)

For higher-order Lie derivatives, the function recursively applies the operation.

Sources: [src/mpcrl/util/math.py:245-271](), [tests/test_util.py:268-271]()

## Norm and Clipping Operations

### Dual Norm Calculation

The `dual_norm()` function computes the dual norm of a vector with respect to a given order. The dual norm is defined as ||x||q = sup{yᵀx : ||y||p ≤ 1}, where 1/p + 1/q = 1.

```mermaid
graph LR
    INPUT["Vector x, order p"]
    SCALAR["Scalar?"]
    ABS["fabs(x)"]
    ORDCHECK["Order check"]
    NORM1["p=1 → norm_inf(x)"]
    NORM2["p=2 → norm_2(x)"]
    NORMINF["p=∞ → norm_1(x)"]
    GENERAL["q=p/(p-1)<br/>||x||q"]
    RESULT["Dual norm"]
    
    INPUT --> SCALAR
    SCALAR -->|Yes| ABS
    SCALAR -->|No| ORDCHECK
    ORDCHECK --> NORM1
    ORDCHECK --> NORM2
    ORDCHECK --> NORMINF
    ORDCHECK --> GENERAL
    ABS --> RESULT
    NORM1 --> RESULT
    NORM2 --> RESULT
    NORMINF --> RESULT
    GENERAL --> RESULT
```

**Dual Norm Computation Logic**

### Variable Clipping

The `clip()` function provides symbolic and numeric variable clipping using CasADi's `fmax` and `fmin` functions, ensuring variables stay within specified bounds.

Sources: [src/mpcrl/util/math.py:274-305](), [src/mpcrl/util/math.py:225-242](), [tests/test_util.py:107-131]()

## Iterator Utilities

### Boolean Cycle Generation

The `bool_cycle()` function creates infinite iterators that cycle through boolean values with a specified frequency. This is used for scheduling operations like parameter updates or exploration decisions.

```mermaid
graph LR
    FREQ["frequency: int"]
    STARTS["starts_with: bool"]
    CHECK["frequency <= 1?"]
    REPEAT["repeat(True)"]
    CYCLE["cycle([False × (freq-1), True])"]
    PREPEND["prepend True if starts_with"]
    RESULT["Iterator[bool]"]
    
    FREQ --> CHECK
    CHECK -->|Yes| REPEAT
    CHECK -->|No| CYCLE
    STARTS --> PREPEND
    CYCLE --> PREPEND
    REPEAT --> RESULT
    PREPEND --> RESULT
```

**Boolean Cycle Iterator Creation**

For frequency=3 and starts_with=False, the iterator produces: False, False, True, False, False, True, ...

Sources: [src/mpcrl/util/iters.py:7-31](), [tests/test_util.py:357-365]()

## Integration with MPC-RL Components

The mathematical utilities integrate with various components of the MPC-RL system:

| Utility Function | Primary Usage | Components |
|------------------|---------------|------------|
| `cholesky_added_multiple_identity` | Hessian regularization | Newton method optimizer, LSTD algorithms |
| `monomials_basis_function` | Value function approximation | Q-learning agents, policy evaluation |
| `lie_derivative` | Control barrier functions | Safety-critical control, constraint handling |
| `dual_norm` | Input-constrained CBFs | Control barrier function construction |
| `clip` | Variable bounding | Parameter updates, action clipping |
| `bool_cycle` | Update scheduling | Learning rate scheduling, exploration |

These utilities provide the mathematical foundation for the sophisticated algorithms implemented in the mpcrl library, ensuring numerical stability and supporting advanced control-theoretic concepts.

Sources: [src/mpcrl/util/math.py:1-18](), [tests/test_util.py:9-10]()

---

# Page: Wrappers

# Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/callbacks.py](src/mpcrl/core/callbacks.py)
- [src/mpcrl/wrappers/agents/log.py](src/mpcrl/wrappers/agents/log.py)
- [src/mpcrl/wrappers/agents/record_updates.py](src/mpcrl/wrappers/agents/record_updates.py)
- [src/mpcrl/wrappers/agents/wrapper.py](src/mpcrl/wrappers/agents/wrapper.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



The wrapper system in mpcrl provides a modular way to extend and modify the behavior of agents and environments without modifying their core implementation. Wrappers implement the decorator pattern, allowing functionality like logging, evaluation, monitoring, and data recording to be added as composable layers around base agents and environments.

For detailed information about specific agent wrapper implementations, see [Agent Wrappers](#7.1). For environment wrapper implementations, see [Environment Wrappers](#7.2).

## Wrapper Architecture

The wrapper system is built around two main base classes that provide the fundamental wrapping infrastructure:

```mermaid
classDiagram
    class CallbackMixin {
        +_hooks: dict
        +_hook_callback(attachername, callbackname, func)
        +_run_hooks(method_name, *args)
        +_establish_callback_hooks()
    }
    
    class Wrapper {
        +agent: Agent
        +_hooked_callbacks: dict
        +unwrapped: Agent
        +is_wrapped(wrapper_type): bool
        +detach_wrapper(recursive): Agent
        +__getattr__(name): Any
    }
    
    class LearningWrapper {
        +agent: LearningAgent
        +unwrapped: LearningAgent
    }
    
    CallbackMixin <|-- Wrapper
    Wrapper <|-- LearningWrapper
    
    class Agent {
        +name: str
        +is_wrapped(): bool
    }
    
    class LearningAgent {
        +learnable_parameters: LearnableParametersDict
        +update()
    }
    
    Agent <|-- LearningAgent
    Wrapper --> Agent : wraps
    LearningWrapper --> LearningAgent : wraps
```

The `Wrapper` class serves as the base for all agent wrappers, providing core functionality like attribute delegation, wrapper detection, and callback hook management. The `LearningWrapper` class extends this specifically for learning agents that have additional capabilities like parameter updates.

**Sources:** [src/mpcrl/wrappers/agents/wrapper.py:10-131](), [src/mpcrl/core/callbacks.py:41-118]()

## Callback Hook System

Wrappers integrate deeply with the agent callback system to intercept and extend agent behavior at specific lifecycle points:

```mermaid
sequenceDiagram
    participant W as "Wrapper"
    participant A as "Agent" 
    participant CB as "Callback System"
    
    Note over W,CB: Wrapper Initialization
    W->>W: _establish_callback_hooks()
    W->>A: _hook_callback(attachername, callbackname, func)
    A->>CB: Store hook in _hooks[callbackname]
    
    Note over W,CB: During Agent Execution
    A->>CB: _run_hooks(method_name, *args)
    CB->>W: Execute hooked wrapper method
    W->>W: Process wrapper logic
    W->>A: Call original agent method (optional)
    
    Note over W,CB: Wrapper Detachment
    W->>A: detach_wrapper()
    A->>CB: Remove hooks from _hooks
    CB-->>W: Wrapper hooks removed
```

The callback system allows wrappers to:
- Hook into agent lifecycle events (`on_episode_start`, `on_update`, etc.)
- Execute custom logic before, during, or after agent methods
- Maintain state and data across agent operations
- Clean up resources when detached

**Sources:** [src/mpcrl/core/callbacks.py:80-118](), [src/mpcrl/wrappers/agents/wrapper.py:53-105]()

## Agent Wrapper Types

The library provides several built-in agent wrappers that address common needs:

```mermaid
graph TD
    Wrapper["Wrapper<br/>(Base Class)"]
    
    subgraph "Agent Wrappers"
        Log["Log<br/>Logging & Debugging"]
        RecordUpdates["RecordUpdates<br/>Parameter History"]
        Evaluate["Evaluate<br/>Periodic Evaluation"]
    end
    
    subgraph "Callback Categories"
        Mandatory["Mandatory Callbacks<br/>• on_mpc_failure<br/>• on_validation_start<br/>• on_training_end"]
        Optional["Optional Callbacks<br/>• on_episode_start<br/>• on_update<br/>• on_timestep_end"]
    end
    
    Wrapper --> Log
    Wrapper --> RecordUpdates  
    Wrapper --> Evaluate
    
    Log --> Mandatory
    Log --> Optional
    RecordUpdates --> Optional
    Evaluate --> Optional
```

Each wrapper type serves specific purposes:

| Wrapper | Purpose | Key Features |
|---------|---------|--------------|
| `Log` | Debugging and monitoring | Configurable logging levels, file output, callback frequency control |
| `RecordUpdates` | Parameter tracking | Records learnable parameter values after updates |
| `Evaluate` | Performance assessment | Periodic evaluation during training with statistical tracking |

**Sources:** [src/mpcrl/wrappers/agents/log.py:51-222](), [src/mpcrl/wrappers/agents/record_updates.py:9-49](), [tests/test_wrappers.py:327-407]()

## Environment Wrapper System

Environment wrappers extend Gymnasium environments to provide monitoring and data collection capabilities:

```mermaid
graph LR
    subgraph "Environment Wrapper Chain"
        BaseEnv["gymnasium.Env<br/>(Base Environment)"]
        MonitorEpisodes["MonitorEpisodes<br/>Episode Data Collection"]
        MonitorInfos["MonitorInfos<br/>Info Dict Recording"]
    end
    
    subgraph "Collected Data"
        EpisodeData["Episode Data<br/>• observations<br/>• actions<br/>• rewards<br/>• episode_lengths"]
        InfoData["Info Data<br/>• reset_infos<br/>• step_infos<br/>• finalized_infos"]
    end
    
    BaseEnv --> MonitorEpisodes
    MonitorEpisodes --> MonitorInfos
    MonitorEpisodes --> EpisodeData
    MonitorInfos --> InfoData
```

Environment wrappers operate by intercepting `reset()` and `step()` calls to collect data while maintaining full compatibility with the Gymnasium interface.

**Sources:** [tests/test_wrappers.py:409-472](), [src/mpcrl/wrappers/envs/monitor_infos.py:26]()

## Wrapper Composition and Management

Wrappers can be chained together to combine multiple functionalities. The wrapper system provides methods for managing these chains:

```mermaid
flowchart TD
    Agent["Base Agent"]
    W1["RecordUpdates Wrapper"]
    W2["Log Wrapper"] 
    W3["Evaluate Wrapper"]
    
    Agent --> W1
    W1 --> W2
    W2 --> W3
    
    subgraph "Wrapper Chain Management"
        IsWrapped["is_wrapped(wrapper_type)<br/>Check for specific wrapper"]
        Detach["detach_wrapper(recursive)<br/>Remove wrapper layers"]
        Unwrapped["unwrapped<br/>Access original agent"]
    end
    
    W3 --> IsWrapped
    W3 --> Detach  
    W3 --> Unwrapped
    
    Detach -->|recursive=True| Agent
    Detach -->|recursive=False| W2
    Unwrapped --> Agent
```

Key wrapper management operations:

- **`is_wrapped(wrapper_type)`**: Check if agent is wrapped by specific wrapper type
- **`detach_wrapper(recursive=False)`**: Remove outermost wrapper or all wrappers
- **`unwrapped`**: Direct access to the original unwrapped agent
- **Attribute delegation**: Automatic forwarding of agent attributes through wrapper chain

**Sources:** [src/mpcrl/wrappers/agents/wrapper.py:35-118](), [tests/test_wrappers.py:168-194]()

## Callback Hook Lifecycle

The wrapper system carefully manages callback hooks to prevent memory leaks and ensure proper cleanup:

```mermaid
stateDiagram-v2
    [*] --> WrapperInit
    
    WrapperInit --> HookEstablishment: _establish_callback_hooks()
    HookEstablishment --> HooksActive: Hooks registered in agent._hooks
    
    HooksActive --> CallbackExecution: Agent triggers callbacks
    CallbackExecution --> HooksActive: Wrapper methods executed
    
    HooksActive --> HookCleanup: detach_wrapper() called
    HookCleanup --> HooksRemoved: Hooks removed from agent._hooks
    HooksRemoved --> [*]
    
    HooksActive --> StateRestoration: __setstate__ (copy/pickle)
    StateRestoration --> HookEstablishment: Re-establish hooks for new instance
```

This lifecycle ensures that:
- Hooks are properly established when wrappers are created
- Callback execution maintains correct order and timing
- Resources are cleaned up when wrappers are detached
- State restoration works correctly for serialization/deserialization

**Sources:** [src/mpcrl/core/callbacks.py:60-78](), [src/mpcrl/wrappers/agents/wrapper.py:84-105]()

---

# Page: Agent Wrappers

# Agent Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/core/callbacks.py](src/mpcrl/core/callbacks.py)
- [src/mpcrl/wrappers/agents/log.py](src/mpcrl/wrappers/agents/log.py)
- [src/mpcrl/wrappers/agents/record_updates.py](src/mpcrl/wrappers/agents/record_updates.py)
- [src/mpcrl/wrappers/agents/wrapper.py](src/mpcrl/wrappers/agents/wrapper.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



Agent wrappers provide a modular system for extending and monitoring agent behavior during training and evaluation without modifying the core agent implementation. This system allows for composable functionality such as logging, parameter recording, evaluation scheduling, and custom callback handling.

For information about environment wrappers, see [Environment Wrappers](#7.2). For core agent implementations, see [Agents](#3).

## Wrapper Architecture

Agent wrappers follow a decorator pattern built on top of a sophisticated callback system. Each wrapper intercepts specific agent lifecycle events and can modify or extend the agent's behavior.

### Wrapper Class Hierarchy

```mermaid
classDiagram
    class Wrapper {
        +agent: Agent
        +unwrapped: Agent
        +is_wrapped(wrapper_type) bool
        +detach_wrapper(recursive) Agent
        +_hook_callback(attachername, callbackname, func)
        +_establish_callback_hooks()
    }
    
    class LearningWrapper {
        +agent: LearningAgent
        +unwrapped: LearningAgent
    }
    
    class Log {
        +logger: Logger
        +precision: int
        +log_frequencies: dict
        +exclude_mandatory: set
        +_on_episode_start()
        +_on_episode_end()
        +_on_update()
    }
    
    class RecordUpdates {
        +updates_history: dict
        +_record_cycle: Iterator
        +_on_update()
    }
    
    class Evaluate {
        +eval_env: Env
        +eval_returns: list
        +frequency: int
        +fix_seed: bool
    }
    
    CallbackMixin <|-- Wrapper
    Wrapper <|-- LearningWrapper
    Wrapper <|-- Log
    LearningWrapper <|-- RecordUpdates
    LearningWrapper <|-- Evaluate
```

Sources: [src/mpcrl/wrappers/agents/wrapper.py:10-131](), [src/mpcrl/wrappers/agents/log.py:51-222](), [src/mpcrl/wrappers/agents/record_updates.py:9-49](), [tests/test_wrappers.py:358-407]()

### Callback System Integration

The wrapper system integrates with the agent callback infrastructure to provide hooks at specific execution points:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Wrapper as "Wrapper Instance"
    participant Callback as "Callback System"
    
    Note over Agent,Callback: Wrapper Initialization
    Wrapper->>Agent: __init__(agent)
    Wrapper->>Wrapper: _establish_callback_hooks()
    Wrapper->>Callback: _hook_callback(name, callback, func)
    Callback->>Agent: _hooks[callback][name] = func
    
    Note over Agent,Callback: Runtime Execution
    Agent->>Agent: on_episode_start(env, episode, state)
    Agent->>Callback: _run_hooks("on_episode_start", ...)
    Callback->>Wrapper: func(env, episode, state)
    Wrapper->>Wrapper: _on_episode_start(env, episode, state)
```

Sources: [src/mpcrl/core/callbacks.py:41-118](), [src/mpcrl/wrappers/agents/wrapper.py:53-58]()

## Base Wrapper Classes

### Wrapper Class

The base `Wrapper` class provides core functionality for all agent wrappers:

| Method | Purpose |
|--------|---------|
| `unwrapped` | Returns the original unwrapped agent |
| `is_wrapped(wrapper_type)` | Checks if agent is wrapped by specific wrapper type |
| `detach_wrapper(recursive)` | Removes wrapper hooks and returns wrapped agent |
| `_hook_callback()` | Attaches callback hooks to the agent |
| `_establish_callback_hooks()` | Establishes all callback connections |

The wrapper uses attribute forwarding to delegate all non-private attributes to the wrapped agent, ensuring transparent access to agent functionality.

Sources: [src/mpcrl/wrappers/agents/wrapper.py:10-118]()

### LearningWrapper Class

`LearningWrapper` is a specialized wrapper for `LearningAgent` instances, providing type safety and additional functionality specific to learning agents:

```python
class LearningWrapper(Wrapper[SymType], Generic[SymType, ExpType]):
    def __init__(self, agent: LearningAgent[SymType, ExpType]) -> None:
        self.agent: LearningAgent[SymType, ExpType]
```

Sources: [src/mpcrl/wrappers/agents/wrapper.py:120-131]()

## Available Agent Wrappers

### Log Wrapper

The `Log` wrapper provides comprehensive logging capabilities for agent training and evaluation:

```mermaid
graph TD
    Log["Log Wrapper"] --> StreamHandler["Console Output"]
    Log --> FileHandler["File Output<br/>(optional)"]
    Log --> MandatoryCallbacks["Mandatory Callbacks<br/>on_mpc_failure<br/>on_validation_start<br/>on_validation_end<br/>on_update_failure<br/>on_training_start<br/>on_training_end"]
    Log --> OptionalCallbacks["Optional Callbacks<br/>on_episode_start<br/>on_episode_end<br/>on_env_step<br/>on_timestep_end<br/>on_update"]
    OptionalCallbacks --> FrequencyControl["Frequency Control<br/>bool_cycle iterators"]
```

#### Log Configuration Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `log_name` | str | Logger name (defaults to agent name) |
| `level` | int | Logging level (default: INFO) |
| `to_file` | bool | Whether to log to file |
| `precision` | int | Float precision for logging |
| `log_frequencies` | dict | Callback frequencies |
| `exclude_mandatory` | iterable | Mandatory callbacks to exclude |

Sources: [src/mpcrl/wrappers/agents/log.py:51-222]()

### RecordUpdates Wrapper

The `RecordUpdates` wrapper tracks parameter evolution during training:

```mermaid
graph LR
    Agent["LearningAgent"] --> Update["on_update()"]
    Update --> RecordUpdates["RecordUpdates Wrapper"]
    RecordUpdates --> Frequency["Frequency Check<br/>bool_cycle"]
    Frequency --> Store["Store Parameter Values<br/>updates_history"]
    Store --> History["Parameter History<br/>{param_name: [values]}"]
```

#### RecordUpdates Features

- Records parameter values after each update
- Configurable recording frequency
- Maintains history as `dict[str, list[NDArray]]`
- Always records initial parameter values

Sources: [src/mpcrl/wrappers/agents/record_updates.py:9-49]()

### Evaluate Wrapper

The `Evaluate` wrapper provides scheduled evaluation during training:

#### Evaluate Configuration

| Parameter | Purpose |
|-----------|---------|
| `eval_env` | Environment for evaluation |
| `callback_name` | Callback to trigger evaluation |
| `frequency` | Evaluation frequency |
| `eval_immediately` | Whether to evaluate before first trigger |
| `fix_seed` | Use fixed seed for reproducible evaluation |

Sources: [tests/test_wrappers.py:358-407]()

## Callback System

The callback system provides the foundation for wrapper functionality through a hook-based architecture:

### Available Callbacks

#### Agent Callbacks
- `on_mpc_failure`: MPC solver failure handling
- `on_validation_start`: Validation process start
- `on_validation_end`: Validation process completion
- `on_episode_start`: Episode initialization
- `on_episode_end`: Episode completion
- `on_env_step`: Environment step execution
- `on_timestep_end`: Timestep completion

#### Learning Agent Callbacks
- `on_update_failure`: Parameter update failure
- `on_training_start`: Training process start
- `on_training_end`: Training process completion
- `on_update`: Parameter update completion

Sources: [src/mpcrl/core/callbacks.py:120-330]()

### Hook Management

```mermaid
graph TD
    CallbackMixin["CallbackMixin"] --> Hooks["_hooks: dict[str, dict[str, Callable]]"]
    Hooks --> CallbackName["Callback Name<br/>(e.g., 'on_update')"]
    CallbackName --> AttacherName["Attacher Name<br/>(wrapper identifier)"]
    AttacherName --> Function["Hook Function<br/>(wrapper method)"]
    
    Agent["Agent"] --> RunHooks["_run_hooks(method_name, *args)"]
    RunHooks --> Execute["Execute all hooks<br/>for callback"]
```

Sources: [src/mpcrl/core/callbacks.py:41-118]()

## Wrapper Composition

Wrappers can be composed to combine functionality:

```python
# Example wrapper composition
agent = LstdQLearningAgent(...)
wrapped_agent = Log(
    RecordUpdates(
        Evaluate(agent, eval_env, "on_episode_end", frequency=10),
        frequency=1
    ),
    log_frequencies={"on_episode_end": 1, "on_update": 10}
)
```

### Detachment and Unwrapping

Wrappers can be detached individually or recursively:

```mermaid
graph LR
    TripleWrapped["Log(RecordUpdates(Evaluate(Agent)))"] 
    TripleWrapped -->|detach_wrapper()| DoubleWrapped["RecordUpdates(Evaluate(Agent))"]
    DoubleWrapped -->|detach_wrapper()| SingleWrapped["Evaluate(Agent)"]
    SingleWrapped -->|detach_wrapper()| Agent["Agent"]
    
    TripleWrapped -->|detach_wrapper(recursive=True)| Agent2["Agent"]
```

Sources: [src/mpcrl/wrappers/agents/wrapper.py:60-105](), [tests/test_wrappers.py:168-194]()

## Implementation Details

### State Management

Wrappers handle state serialization carefully to avoid hook corruption during copying:

```python
def __setstate__(self, state):
    # Remove hooks to prevent referencing old objects
    state["_hooks"] = {}
    self.__dict__.update(state)
    # Re-establish hooks for new object
    self._establish_callback_hooks()
```

Sources: [src/mpcrl/core/callbacks.py:60-78]()

### Attribute Access

Wrappers use `__getattr__` to delegate attribute access while protecting private attributes:

```python
def __getattr__(self, name: str) -> Any:
    if name.startswith("_"):
        raise AttributeError(f"Accessing private attribute '{name}' is prohibited.")
    return getattr(self.agent, name)
```

Sources: [src/mpcrl/wrappers/agents/wrapper.py:107-111]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mpcrl/wrappers/envs/monitor_episodes.py](src/mpcrl/wrappers/envs/monitor_episodes.py)
- [src/mpcrl/wrappers/envs/monitor_infos.py](src/mpcrl/wrappers/envs/monitor_infos.py)
- [tests/test_wrappers.py](tests/test_wrappers.py)

</details>



This document covers the environment wrapper system in mpcrl, which provides monitoring and data collection capabilities for Gymnasium environments during RL training. These wrappers extend standard Gymnasium environments with functionality to track episodes, collect statistics, and record information dictionaries.

For information about agent wrappers that modify agent behavior, see [Agent Wrappers](#7.1).

## Overview

The mpcrl library provides two main environment wrappers that implement the Gymnasium `Wrapper` interface to add monitoring capabilities without modifying the underlying environment logic. Both wrappers use deque-based storage systems for efficient data collection during training.

```mermaid
graph TD
    subgraph "Gymnasium Environment System"
        ENV[gym.Env] --> WRAPPER[gym.Wrapper]
    end
    
    subgraph "MPCRL Environment Wrappers"
        WRAPPER --> MONITOR_EP["MonitorEpisodes<br/>Tracks episodes data"]
        WRAPPER --> MONITOR_INFO["MonitorInfos<br/>Tracks info dicts"]
    end
    
    subgraph "Data Storage"
        MONITOR_EP --> DEQUES_EP["observations<br/>actions<br/>rewards<br/>episode_lengths<br/>exec_times"]
        MONITOR_INFO --> DEQUES_INFO["reset_infos<br/>step_infos"]
    end
    
    subgraph "Current Episode Tracking"
        MONITOR_EP --> CURRENT_EP["ep_observations<br/>ep_actions<br/>ep_rewards<br/>ep_length"]
        MONITOR_INFO --> CURRENT_INFO["ep_step_infos"]
    end
```

Sources: [src/mpcrl/wrappers/envs/monitor_episodes.py:13-15](), [src/mpcrl/wrappers/envs/monitor_infos.py:42-44]()

## MonitorEpisodes Wrapper

The `MonitorEpisodes` wrapper tracks comprehensive episode data including observations, actions, rewards, episode lengths, and execution times. Data is stored in deques for memory-efficient historical tracking.

### Class Structure

```mermaid
classDiagram
    class MonitorEpisodes {
        +observations: Deque[NDArray]
        +actions: Deque[NDArray] 
        +rewards: Deque[NDArray]
        +episode_lengths: Deque[int]
        +exec_times: Deque[float]
        +ep_observations: list
        +ep_actions: list
        +ep_rewards: list
        +ep_length: int
        +t0: float
        +reset() tuple
        +step() tuple
        +force_episode_end() None
        +_clear_ep_data() None
    }
    
    class Wrapper {
        <<gymnasium>>
    }
    
    class RecordConstructorArgs {
        <<gymnasium.utils>>
    }
    
    MonitorEpisodes --|> Wrapper
    MonitorEpisodes --|> RecordConstructorArgs
```

### Data Collection Process

The wrapper operates in two phases: current episode accumulation and historical storage upon episode completion.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Monitor as "MonitorEpisodes"
    participant Env as "Base Environment"
    
    Note over Agent,Env: Episode Start
    Agent->>Monitor: reset()
    Monitor->>Env: reset()
    Env->>Monitor: observation, info
    Monitor->>Monitor: _clear_ep_data()
    Monitor->>Monitor: ep_observations.append(obs)
    Monitor->>Agent: observation, info
    
    Note over Agent,Env: Episode Steps
    loop Until Episode End
        Agent->>Monitor: step(action)
        Monitor->>Env: step(action)
        Env->>Monitor: obs, reward, terminated, truncated, info
        Monitor->>Monitor: ep_observations.append(obs)
        Monitor->>Monitor: ep_actions.append(action)
        Monitor->>Monitor: ep_rewards.append(reward)
        Monitor->>Monitor: ep_length += 1
        
        alt Episode Completed
            Monitor->>Monitor: force_episode_end()
            Note over Monitor: Move data to deques
        end
        
        Monitor->>Agent: obs, reward, terminated, truncated, info
    end
```

### Storage Management

The wrapper maintains two storage systems:

| Storage Type | Purpose | Data Structure |
|--------------|---------|----------------|
| Current Episode | Accumulate data during active episode | Lists: `ep_observations`, `ep_actions`, `ep_rewards` |
| Historical | Store completed episodes | Deques: `observations`, `actions`, `rewards`, `episode_lengths`, `exec_times` |

Sources: [src/mpcrl/wrappers/envs/monitor_episodes.py:56-67](), [src/mpcrl/wrappers/envs/monitor_episodes.py:94-107]()

## MonitorInfos Wrapper

The `MonitorInfos` wrapper specifically tracks information dictionaries returned by `reset()` and `step()` calls. It provides utilities to compact and finalize collected information for analysis.

### Data Collection

```mermaid
graph LR
    subgraph "Info Collection Flow"
        RESET["env.reset()"] --> RESET_INFO["reset_infos deque"]
        STEP["env.step()"] --> STEP_INFO["ep_step_infos list"]
        STEP_INFO --> EPISODE_END{"Episode End?"}
        EPISODE_END -->|Yes| STEP_DEQUE["step_infos deque"]
        EPISODE_END -->|No| STEP_INFO
    end
    
    subgraph "Finalization Methods"
        RESET_INFO --> COMPACT_RESET["finalized_reset_infos()"]
        STEP_DEQUE --> COMPACT_STEP["finalized_step_infos()"]
        COMPACT_RESET --> FINAL_RESET["dict[str, list]"]
        COMPACT_STEP --> FINAL_STEP["dict[str, list[list]]"]
    end
```

### Dictionary Compaction

The wrapper uses the `_compact_dicts()` utility function to merge dictionaries with different keys into a unified structure:

```mermaid
graph TD
    subgraph "Dictionary Compaction Process"
        INPUT["List of dicts with<br/>varying keys"]
        COMPACT["_compact_dicts()"]
        OUTPUT["Single dict with<br/>lists as values"]
        
        INPUT --> COMPACT
        COMPACT --> OUTPUT
        
        EXAMPLE_IN["[{'a': 1, 'b': 2},<br/>{'b': 3, 'c': 4}]"]
        EXAMPLE_OUT["{'a': [1, None],<br/>'b': [2, 3],<br/>'c': [None, 4]}"]
        
        EXAMPLE_IN -.-> COMPACT
        COMPACT -.-> EXAMPLE_OUT
    end
```

The compaction process handles missing keys by filling with a configurable `fill_value` (default `None`).

Sources: [src/mpcrl/wrappers/envs/monitor_infos.py:12-39](), [src/mpcrl/wrappers/envs/monitor_infos.py:86-129]()

## Integration Patterns

### Basic Usage

Environment wrappers are typically applied during environment setup:

```python
# Basic wrapper application
env = wrappers_envs.MonitorEpisodes(base_env)
env = wrappers_envs.MonitorInfos(env, deque_size=100)
```

### Deque Size Configuration

Both wrappers support configurable deque sizes for memory management:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `deque_size` | Maximum episodes to store | `None` (unlimited) |

### Data Access Patterns

| Wrapper | Current Episode Data | Historical Data | Finalized Data |
|---------|---------------------|-----------------|----------------|
| `MonitorEpisodes` | `ep_*` attributes | Deque attributes | Direct access |
| `MonitorInfos` | `ep_step_infos` | `reset_infos`, `step_infos` | `finalized_*_infos()` methods |

Sources: [tests/test_wrappers.py:429-451](), [tests/test_wrappers.py:452-472]()

## Testing and Validation

The wrapper system includes comprehensive tests that verify:

- Correct data recording during episodes
- Proper episode boundary handling  
- Memory management with deque size limits
- Dictionary compaction functionality

```mermaid
graph TD
    subgraph "Test Environment"
        SIMPLE_ENV["SimpleEnv<br/>T_MAX = 10"]
        TEST_DATA["INTERNAL_* attributes<br/>for verification"]
        SIMPLE_ENV --> TEST_DATA
    end
    
    subgraph "Test Cases"
        EPISODE_TEST["Episode Monitoring Test<br/>Verifies data collection"]
        INFO_TEST["Info Monitoring Test<br/>Verifies dict handling"]
        COMPACT_TEST["Dictionary Compaction Test<br/>Verifies _compact_dicts()"]
    end
    
    subgraph "Validation Points"
        DATA_MATCH["Data matches expected<br/>internal state"]
        BOUNDARY_HANDLE["Episode boundaries<br/>handled correctly"]
        COMPACT_CORRECT["Dictionary compaction<br/>produces expected output"]
    end
    
    EPISODE_TEST --> DATA_MATCH
    INFO_TEST --> BOUNDARY_HANDLE
    COMPACT_TEST --> COMPACT_CORRECT
```

Sources: [tests/test_wrappers.py:409-472](), [tests/test_wrappers.py:96-135]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gradient-based-offpolicy/q_learning_offpolicy.py](examples/gradient-based-offpolicy/q_learning_offpolicy.py)
- [examples/gradient-based-onpolicy/dpg.py](examples/gradient-based-onpolicy/dpg.py)
- [examples/gradient-based-onpolicy/q_learning.py](examples/gradient-based-onpolicy/q_learning.py)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This page documents the practical usage examples provided with the mpcrl library. These examples demonstrate how to apply the core MPC-RL algorithms to control problems, showing complete implementations from environment setup through agent training and evaluation.

For theoretical background on the algorithms, see [Agents](#3). For core concepts like learnable parameters and experience replay, see [Core Concepts](#2).

## Overview

The mpcrl library provides comprehensive examples organized into several categories, each demonstrating different aspects of MPC-RL methodology. The examples are fully functional scripts that can be run independently and serve as templates for implementing custom MPC-RL solutions.

### Example Categories

```mermaid
graph TB
    subgraph "Example Categories"
        GBO["Gradient-Based On-Policy<br/>examples/gradient-based-onpolicy/"]
        GBOF["Gradient-Based Off-Policy<br/>examples/gradient-based-offpolicy/"]
        GF["Gradient-Free<br/>examples/gradient-free/"]
        OTH["Others<br/>examples/others/"]
    end
    
    subgraph "Core Example Types"
        QL["Q-Learning Examples<br/>LstdQLearningAgent"]
        DPG["DPG Examples<br/>LstdDpgAgent"]
        BO["Bayesian Optimization<br/>GlobOptLearningAgent"]
        UTIL["Utility Examples<br/>Control/Math Functions"]
    end
    
    GBO --> QL
    GBO --> DPG
    GBOF --> QL
    GF --> BO
    OTH --> UTIL
```

**Sources:** [tests/test_examples.py:12-18](), [examples/gradient-based-onpolicy/q_learning.py:1-10](), [examples/gradient-based-onpolicy/dpg.py:1-10](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:1-10]()

### Testing Framework

All examples are validated through comprehensive tests that verify reproducibility and correctness across different platforms.

```mermaid
graph LR
    subgraph "Test Structure"
        TEST["TestExamples Class<br/>tests/test_examples.py"]
        DATA_LINUX["data_test_examples_linux.mat"]
        DATA_WIN["data_test_examples_win32.mat"]
    end
    
    subgraph "Test Methods"
        QL_TEST["test_q_learning__with_copy_and_pickle"]
        DPG_TEST["test_dpg__with_copy_and_pickle"] 
        BO_TEST["test_bayesopt__with_copy_and_pickle"]
        OFFPOL_TEST["test_q_learning_offpolicy__with_copy_and_pickle"]
        ICCBF_TEST["test_iccbf"]
        POLY_TEST["test_polytope_sampling"]
    end
    
    TEST --> QL_TEST
    TEST --> DPG_TEST
    TEST --> BO_TEST
    TEST --> OFFPOL_TEST
    TEST --> ICCBF_TEST
    TEST --> POLY_TEST
    
    QL_TEST --> DATA_LINUX
    DPG_TEST --> DATA_WIN
```

**Sources:** [tests/test_examples.py:63-353](), [tests/data_test_examples_linux.mat:1](), [tests/data_test_examples_win32.mat:1]()

## Q-Learning Examples

The Q-learning examples demonstrate both on-policy and off-policy learning with second-order LSTD algorithms.

### On-Policy Q-Learning Structure

```mermaid
graph TB
    subgraph "Environment: LtiSystem"
        ENV_RESET["reset()<br/>Initial state: [0, 0.15]"]
        ENV_STEP["step(action)<br/>Dynamics: x+ = Ax + Bu + noise"]
        ENV_COST["get_stage_cost()<br/>Quadratic + barrier penalties"]
    end
    
    subgraph "Controller: LinearMpc"
        MPC_PARAMS["Learnable Parameters<br/>V0, x_lb, x_ub, b, f, A, B"]
        MPC_OPT["MPC Optimization<br/>horizon=10, γ=0.9"]
        MPC_SOLVER["FATROP Solver<br/>Quadratic Program"]
    end
    
    subgraph "Agent: LstdQLearningAgent"
        LSTD_UPDATE["LSTD Updates<br/>NewtonMethod optimizer"]
        LSTD_HESSIAN["Hessian Approximation<br/>Second-order learning"]
        LSTD_RECORD["TD Error Recording<br/>Performance monitoring"]
    end
    
    ENV_STEP --> MPC_PARAMS
    MPC_PARAMS --> MPC_OPT
    MPC_OPT --> MPC_SOLVER
    MPC_SOLVER --> LSTD_UPDATE
    LSTD_UPDATE --> LSTD_HESSIAN
    LSTD_HESSIAN --> LSTD_RECORD
```

**Sources:** [examples/gradient-based-onpolicy/q_learning.py:92-217](), [tests/test_examples.py:65-99]()

### Off-Policy Q-Learning Structure

The off-policy variant uses data generated by a separate nominal controller for training.

| Component | On-Policy | Off-Policy |
|-----------|-----------|------------|
| Data Source | Agent's own policy | Nominal MPC controller |
| Training Method | `agent.train()` | `agent.train_offpolicy()` |
| Data Generation | Real-time interaction | Pre-generated rollouts |
| Evaluation | Continuous monitoring | Periodic evaluation wrapper |

**Sources:** [examples/gradient-based-offpolicy/q_learning_offpolicy.py:233-254](), [tests/test_examples.py:256-313]()

### Key Implementation Classes

```mermaid
classDiagram
    class LtiSystem {
        +nx: int = 2
        +nu: int = 1
        +A: ndarray
        +B: ndarray
        +reset() tuple
        +step(action) tuple
        +get_stage_cost(state, action) float
    }
    
    class LinearMpc {
        +horizon: int = 10
        +discount_factor: float = 0.9
        +learnable_pars_init: dict
        +__init__()
        +parameter(name, shape) 
        +minimize(objective)
    }
    
    class LstdQLearningAgent {
        +mpc: LinearMpc
        +learnable_parameters: LearnableParametersDict
        +optimizer: NewtonMethod
        +update_strategy: int
        +hessian_type: str
        +train(env, episodes, seed)
        +train_offpolicy(episode_rollouts, seed)
    }
    
    LtiSystem --> LinearMpc : "provides states"
    LinearMpc --> LstdQLearningAgent : "MPC controller"
```

**Sources:** [examples/gradient-based-onpolicy/q_learning.py:149-217](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:154-222]()

## DPG Examples

The Deterministic Policy Gradient examples demonstrate first-order policy optimization with exploration strategies.

### DPG Agent Configuration

```mermaid
graph TB
    subgraph "DPG Specific Features"
        ROLLOUT["Rollout Length<br/>rollout_length=100"]
        EXPLORE["Exploration Strategy<br/>OrnsteinUhlenbeckExploration"]
        UPDATE_STRAT["Update Strategy<br/>UpdateStrategy(rollout_length, 'on_timestep_end')"]
        RECORD_PERF["Performance Recording<br/>record_policy_performance=True"]
    end
    
    subgraph "Optimizer Configuration"
        GD["GradientDescent<br/>learning_rate=1e-6"]
        FIRST_ORDER["First-Order Method<br/>No Hessian computation"]
    end
    
    subgraph "MPC Differences"
        V0_VECTOR["V0 as Vector<br/>Shape: (nx,) not scalar"]
        STATE_DEP["State-Dependent V0<br/>V0.T @ x[:, 0]"]
    end
    
    ROLLOUT --> UPDATE_STRAT
    EXPLORE --> ROLLOUT
    UPDATE_STRAT --> RECORD_PERF
    GD --> FIRST_ORDER
    V0_VECTOR --> STATE_DEP
```

**Sources:** [examples/gradient-based-onpolicy/dpg.py:254-282](), [tests/test_examples.py:128-176]()

### DPG vs Q-Learning Comparison

| Aspect | Q-Learning | DPG |
|--------|------------|-----|
| Value Function | Q(s,a) action-value | V(s) state-value |
| Parameter V0 | Scalar offset | Vector for state dependence |
| Optimizer | NewtonMethod (2nd order) | GradientDescent (1st order) |
| Learning Rate | 5e-2 | 1e-6 |
| Exploration | None (greedy) | OrnsteinUhlenbeckExploration |
| Update Frequency | Every timestep | Every rollout_length steps |
| Performance Tracking | TD errors | Policy performance + gradients |

**Sources:** [examples/gradient-based-onpolicy/dpg.py:159-226](), [examples/gradient-based-onpolicy/q_learning.py:149-217]()

## Global Optimization Examples

Global optimization examples demonstrate gradient-free learning using Bayesian optimization with the `GlobOptLearningAgent`.

### Bayesian Optimization Structure

```mermaid
graph TB
    subgraph "CSTR Environment"
        CSTR["CstrEnv<br/>Chemical reactor simulation"]
        NOISE_FILTER["NoisyFilterObservation<br/>Observation filtering"]
        TRANSFORM["TransformReward<br/>neg function"]
    end
    
    subgraph "MPC Configuration" 
        MULTISTARTS["Multistart Optimization<br/>multistarts=4"]
        NARX["NARX Weights<br/>learnable_parameters"]
        BACKOFF["Backoff Parameters<br/>Safety margins"]
    end
    
    subgraph "Bayesian Optimizer"
        BOTORCH["BoTorchOptimizer<br/>initial_random=2"]
        WARMSTART["WarmStartStrategy<br/>RandomStartPoints"]
        ASK_TELL["Ask-Tell Interface<br/>Gradient-free updates"]
    end
    
    CSTR --> NOISE_FILTER
    NOISE_FILTER --> TRANSFORM
    MULTISTARTS --> NARX
    NARX --> BACKOFF
    BOTORCH --> WARMSTART
    WARMSTART --> ASK_TELL
```

**Sources:** [tests/test_examples.py:199-240]()

### Global Optimization Agent Configuration

The `GlobOptLearningAgent` uses a fundamentally different approach compared to gradient-based methods:

```mermaid
sequenceDiagram
    participant Agent as "GlobOptLearningAgent"
    participant Opt as "BoTorchOptimizer"
    participant MPC as "get_cstr_mpc"
    participant Env as "CstrEnv"
    
    Note over Agent,Env: Gradient-Free Learning Loop
    
    Agent->>Opt: ask() for new parameters
    Opt->>Agent: suggest parameter values
    Agent->>MPC: update parameters
    Agent->>Env: evaluate performance
    Env->>Agent: return episode return
    Agent->>Opt: tell(parameters, performance)
    Opt->>Opt: update surrogate model
    
    Note over Agent,Env: No gradients computed
```

**Sources:** [tests/test_examples.py:228-240]()

## Specialized Examples

### Control Barrier Functions (ICCBF)

The library includes examples demonstrating Control Lyapunov-Control Barrier Functions for safety-critical control.

```mermaid
graph LR
    subgraph "ICCBF Example"
        ACC_ENV["AccEnv<br/>Adaptive cruise control"]
        CLF_CBF["create_clf_cbf_qp<br/>Safety constraints"]
        ICCBF["create_iccbf_qp<br/>Improved CBF formulation"]
        SIM["simulate_controller<br/>Closed-loop simulation"]
    end
    
    ACC_ENV --> CLF_CBF
    ACC_ENV --> ICCBF
    CLF_CBF --> SIM
    ICCBF --> SIM
```

**Sources:** [tests/test_examples.py:315-327]()

### Polytope Sampling

Utility functions for sampling from convex polytopes are demonstrated for advanced geometric computations.

```mermaid
graph TB
    subgraph "Polytope Sampling"
        VERTICES["Vertex Definition<br/>Random vertices generation"]
        SAMPLER["ConvexPolytopeUniformSampler<br/>Uniform sampling algorithm"]
        INCREMENTAL["Incremental Mode<br/>Dynamic vertex addition"]
        INTERIOR["Interior Sampling<br/>sample_from_interior()"]
        SURFACE["Surface Sampling<br/>sample_from_surface()"]
    end
    
    VERTICES --> SAMPLER
    SAMPLER --> INCREMENTAL
    SAMPLER --> INTERIOR
    SAMPLER --> SURFACE
```

**Sources:** [tests/test_examples.py:329-349]()

## Running Examples

### Example Execution Pattern

All examples follow a consistent structure for reproducible execution:

| Step | Component | Purpose |
|------|-----------|---------|
| 1 | Environment Setup | `TimeLimit`, `MonitorEpisodes` wrappers |
| 2 | MPC Instantiation | Controller with learnable parameters |
| 3 | Agent Configuration | Optimizer, update strategy, recording |
| 4 | Training Execution | `agent.train()` or `agent.train_offpolicy()` |
| 5 | Result Analysis | State/action trajectories, parameter evolution |

### Wrapper Usage Pattern

```mermaid
graph TB
    subgraph "Agent Wrappers"
        LOG["Log<br/>Progress monitoring"]
        RECORD["RecordUpdates<br/>Parameter tracking"]
        EVAL["Evaluate<br/>Periodic evaluation"]
        CORE["Core Agent<br/>LstdQLearningAgent/LstdDpgAgent"]
    end
    
    subgraph "Environment Wrappers"
        MONITOR["MonitorEpisodes<br/>Data collection"]
        TIMELIMIT["TimeLimit<br/>Episode termination"]
        CORE_ENV["Core Environment<br/>LtiSystem/CstrEnv"]
    end
    
    LOG --> RECORD
    RECORD --> EVAL
    EVAL --> CORE
    MONITOR --> TIMELIMIT
    TIMELIMIT --> CORE_ENV
```

**Sources:** [tests/test_examples.py:75-93](), [examples/gradient-based-onpolicy/q_learning.py:258-273]()

The examples serve as both validation tests and practical templates, ensuring that users can quickly adapt the demonstrated patterns to their specific control problems while maintaining the proven structure and reliability of the mpcrl framework.

---

# Page: Q-Learning Examples

# Q-Learning Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gradient-based-offpolicy/q_learning_offpolicy.py](examples/gradient-based-offpolicy/q_learning_offpolicy.py)
- [examples/gradient-based-onpolicy/dpg.py](examples/gradient-based-onpolicy/dpg.py)
- [examples/gradient-based-onpolicy/q_learning.py](examples/gradient-based-onpolicy/q_learning.py)

</details>



This page demonstrates practical implementations of Q-learning algorithms using the mpcrl library. The examples show both on-policy and off-policy Q-learning approaches applied to linear MPC problems with learnable parameters.

For information about DPG examples, see [DPG Examples](#8.2). For theoretical background on Q-learning agents, see [Q-Learning Agent](#3.2).

## Overview

The Q-learning examples implement LSTD (Least Squares Temporal Difference) Q-learning on a discrete-time LTI (Linear Time Invariant) system. Both examples solve the same control problem using different data collection strategies:

| Example Type | Data Collection | Agent Training Method |
|--------------|----------------|----------------------|
| On-policy | Agent interacts directly with environment | `agent.train(env, episodes, seed)` |
| Off-policy | External policy generates rollout data | `agent.train_offpolicy(episode_rollouts, seed)` |

**Example Problem Architecture**

```mermaid
graph TB
    subgraph "Environment"
        LTI["LtiSystem<br/>2 states, 1 input<br/>Uniform noise disturbance"]
    end
    
    subgraph "MPC Controller" 
        MPC["LinearMpc<br/>horizon=10<br/>discount_factor=0.9"]
        PARAMS["Learnable Parameters<br/>V0, x_lb, x_ub, b, f, A, B"]
    end
    
    subgraph "Agent"
        AGENT["LstdQLearningAgent<br/>Second-order LSTD<br/>Newton Method optimizer"]
    end
    
    subgraph "Wrappers"
        LOG["Log wrapper"]
        REC["RecordUpdates wrapper"] 
        EVAL["Evaluate wrapper (off-policy only)"]
        MON["MonitorEpisodes wrapper"]
    end
    
    LTI --> MON
    MON --> AGENT
    AGENT --> MPC
    MPC --> PARAMS
    AGENT --> LOG
    AGENT --> REC
    AGENT --> EVAL
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:92-218](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:97-223]()

## Common System Components

Both examples share identical environment and MPC controller implementations, differing only in the training methodology.

### LTI Environment

The `LtiSystem` class implements a 2-state, 1-input discrete-time system with dynamics:

```
s_+ = [[0.9, 0.35], [0, 1.1]] * s + [[0.0813], [0.2]] * a + [[e], [0]]
```

where `e ~ U(-0.1, 0)` represents uniform noise.

**Environment Implementation Structure**

```mermaid
graph LR
    subgraph "LtiSystem Class"
        RESET["reset()<br/>Initialize x=[0, 0.15]"]
        STEP["step(action)<br/>Apply dynamics + noise<br/>Compute stage cost"]
        COST["get_stage_cost()<br/>Quadratic cost + penalties"]
    end
    
    subgraph "Class Attributes"
        ATTR["nx=2, nu=1<br/>A, B matrices<br/>x_bnd, a_bnd<br/>w penalty weights"]
    end
    
    ATTR --> RESET
    ATTR --> STEP
    STEP --> COST
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:92-139](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:97-144]()

### Linear MPC Controller

The `LinearMpc` class defines the optimization problem with learnable parameters θ = (V₀, x_lb, x_ub, b, f, A, B):

**MPC Parameter Structure**

```mermaid
graph TB
    subgraph "LinearMpc.learnable_pars_init"
        V0["V0: scalar<br/>Initial value function"]
        BOUNDS["x_lb, x_ub: (2,)<br/>State bound adjustments"] 
        OFFSET["b: (2,)<br/>Dynamics offset"]
        LINEAR["f: (3,)<br/>Linear cost terms"]
        DYNAMICS["A: (2,2), B: (2,1)<br/>System matrices"]
    end
    
    subgraph "MPC Objective"
        OBJ["V0 + x_N^T S x_N<br/>+ Σ(γ^i * stage_costs)<br/>+ penalty terms"]
    end
    
    V0 --> OBJ
    BOUNDS --> OBJ
    OFFSET --> OBJ 
    LINEAR --> OBJ
    DYNAMICS --> OBJ
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:149-217](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:154-222]()

## On-Policy Q-Learning Example

The on-policy example demonstrates direct agent-environment interaction for data collection and learning.

### Agent Configuration

**On-Policy Agent Setup**

```mermaid
graph LR
    subgraph "Agent Stack"
        BASE["LstdQLearningAgent<br/>update_strategy=1<br/>hessian_type='approx'<br/>record_td_errors=True"]
        RECORD["RecordUpdates<br/>Track parameter evolution"]
        LOG["Log<br/>level=DEBUG<br/>log_frequencies={'on_timestep_end': 1000}"]
    end
    
    subgraph "Configuration"
        OPT["NewtonMethod<br/>learning_rate=5e-2"]
        MPC_REF["LinearMpc instance"]
        PARAMS_REF["LearnableParametersDict"]
    end
    
    BASE --> RECORD
    RECORD --> LOG
    OPT --> BASE
    MPC_REF --> BASE
    PARAMS_REF --> BASE
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:257-273]()

### Training Process

The on-policy training uses a single long episode (5000 timesteps) where the agent directly interacts with the environment:

```python
agent.train(env=env, episodes=1, seed=69)
```

**On-Policy Training Flow**

```mermaid
sequenceDiagram
    participant ENV as "MonitorEpisodes<br/>(TimeLimit(LtiSystem))"
    participant AGENT as "LstdQLearningAgent"
    participant MPC as "LinearMpc"
    participant OPT as "NewtonMethod"
    
    ENV->>AGENT: "reset() → initial_state"
    
    loop "5000 timesteps"
        AGENT->>MPC: "solve(state) → action, Q(s,a), V(s)"
        AGENT->>ENV: "step(action)"
        ENV->>AGENT: "next_state, reward, done"
        
        Note over AGENT: "Compute TD error:<br/>τ = r + γV(s') - Q(s,a)"
        
        alt "update_strategy.can_update()"
            AGENT->>AGENT: "Compute gradients & Hessian"
            AGENT->>OPT: "update(gradient, hessian)"
            OPT->>AGENT: "Updated parameters θ"
            AGENT->>MPC: "Update MPC parameters"
        end
    end
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:276]()

## Off-Policy Q-Learning Example

The off-policy example separates data generation from learning by using rollouts from a nominal (non-learning) agent.

### Rollout Generation

**Off-Policy Data Generation**

```mermaid
graph TB
    subgraph "get_rollout_generator()"
        NOMINAL["Agent(LinearMpc, init_params)<br/>Non-learning nominal controller"]
        GEN["_generate_rollout(n)<br/>Run nominal agent<br/>Transform to SARS tuples"]
    end
    
    subgraph "Generated Data"
        SARS["(state, action, reward, next_state)<br/>sequences from expert policy"]
    end
    
    NOMINAL --> GEN
    GEN --> SARS
```

Sources: [examples/gradient-based-offpolicy/q_learning_offpolicy.py:233-253]()

### Agent Configuration

The off-policy agent includes additional evaluation capabilities:

**Off-Policy Agent Stack**

```mermaid
graph LR
    subgraph "Wrapper Stack"
        BASE["LstdQLearningAgent<br/>Same config as on-policy"]
        RECORD["RecordUpdates"]
        LOG["Log<br/>level=DEBUG<br/>frequency=1 per episode"]
        EVAL["Evaluate<br/>eval_env=TimeLimit(LtiSystem)<br/>frequency=10<br/>n_eval_episodes=5"]
    end
    
    BASE --> RECORD
    RECORD --> LOG  
    LOG --> EVAL
```

Sources: [examples/gradient-based-offpolicy/q_learning_offpolicy.py:287-310]()

### Training Process

Off-policy training uses pre-generated rollout sequences:

```python
agent.train_offpolicy(
    episode_rollouts=(generate_rollout(n) for n in range(n_rollouts)), 
    seed=seed
)
```

**Off-Policy Training Flow**

```mermaid
sequenceDiagram
    participant GEN as "Rollout Generator"
    participant AGENT as "LstdQLearningAgent"
    participant MPC as "LinearMpc"
    participant EVAL_ENV as "Evaluation Environment"
    
    loop "100 rollouts"
        GEN->>AGENT: "SARS sequence from nominal policy"
        
        loop "Each (s,a,r,s') in sequence"
            AGENT->>MPC: "action_value(s,a) → Q(s,a)"
            AGENT->>MPC: "state_value(s') → V(s')"
            
            Note over AGENT: "Compute TD error:<br/>τ = r + γV(s') - Q(s,a)"
            
            alt "update_strategy.can_update()"
                AGENT->>AGENT: "Update parameters"
                AGENT->>MPC: "Update MPC parameters"
            end
        end
        
        alt "Every 10 rollouts"
            AGENT->>EVAL_ENV: "evaluate(5 episodes)"
            EVAL_ENV->>AGENT: "Performance metrics"
        end
    end
```

Sources: [examples/gradient-based-offpolicy/q_learning_offpolicy.py:318-321]()

## Key Differences and Use Cases

| Aspect | On-Policy | Off-Policy |
|--------|-----------|------------|
| **Data Collection** | Direct agent-environment interaction | External expert rollouts |
| **Training Method** | `train(env, episodes, seed)` | `train_offpolicy(episode_rollouts, seed)` |
| **Evaluation** | Manual post-training analysis | Built-in periodic evaluation during training |
| **Use Case** | Online learning scenarios | Learning from expert demonstrations or logged data |
| **Sample Efficiency** | Potentially less efficient | Can reuse expert data multiple times |

### Parameter Evolution Tracking

Both examples use the `RecordUpdates` wrapper to track parameter evolution:

**Tracked Parameters**

```mermaid
graph LR
    subgraph "updates_history Dictionary"
        B["b: Dynamics offset"]
        BOUNDS["x_lb, x_ub: Bound adjustments"]
        F["f: Linear cost terms"]
        V0["V0: Initial value function"]
        A["A: State transition matrix"]
        B_MAT["B: Input matrix"]
    end
    
    subgraph "Visualization"
        PLOTS["6 subplot figure<br/>Parameter evolution over time"]
    end
    
    B --> PLOTS
    BOUNDS --> PLOTS
    F --> PLOTS
    V0 --> PLOTS
    A --> PLOTS
    B_MAT --> PLOTS
```

Sources: [examples/gradient-based-onpolicy/q_learning.py:302-318](), [examples/gradient-based-offpolicy/q_learning_offpolicy.py:344-357]()

Both examples demonstrate successful learning of the true system dynamics and optimal cost parameters, with the off-policy version providing additional insight through periodic evaluation metrics during training.

---

# Page: DPG Examples

# DPG Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gradient-based-offpolicy/q_learning_offpolicy.py](examples/gradient-based-offpolicy/q_learning_offpolicy.py)
- [examples/gradient-based-onpolicy/dpg.py](examples/gradient-based-onpolicy/dpg.py)
- [examples/gradient-based-onpolicy/q_learning.py](examples/gradient-based-onpolicy/q_learning.py)

</details>



This document describes the Deterministic Policy Gradient (DPG) examples in the mpcrl library, which demonstrate how to apply policy gradient methods to MPC-based reinforcement learning. The examples show rollout-based training using the `LstdDpgAgent` with exploration strategies and gradient-based optimization.

For Q-learning examples using temporal difference learning, see [Q-Learning Examples](#8.1). For core DPG agent implementation details, see [DPG Agent](#3.3).

## DPG Algorithm Implementation

The DPG examples implement a first-order LSTD (Least Squares Temporal Difference) policy gradient algorithm that learns MPC parameters through rollout data collection and policy gradient estimation.

```mermaid
graph TB
    subgraph "DPG Training Loop"
        ENV["LtiSystem<br/>Environment"] 
        AGENT["LstdDpgAgent<br/>Policy Provider"]
        MPC["LinearMpc<br/>Controller"]
        EXPLORE["OrnsteinUhlenbeckExploration<br/>Action Noise"]
        OPTIM["GradientDescent<br/>Parameter Updates"]
    end
    
    subgraph "Rollout Collection"
        ROLLOUT["Rollout Data<br/>States, Actions, Rewards"]
        UPDATE_STRAT["UpdateStrategy<br/>rollout_length=100"]
        POLICY_GRAD["Policy Gradient<br/>Estimation"]
    end
    
    subgraph "Parameter Learning"
        LEARNABLE["LearnableParametersDict<br/>V0, A, B, f, b, x_lb, x_ub"]
        RECORD["RecordUpdates<br/>Parameter History"]
    end
    
    ENV --> AGENT
    AGENT --> MPC
    AGENT --> EXPLORE
    MPC --> ENV
    
    AGENT --> ROLLOUT
    ROLLOUT --> UPDATE_STRAT
    UPDATE_STRAT --> POLICY_GRAD
    POLICY_GRAD --> OPTIM
    OPTIM --> LEARNABLE
    LEARNABLE --> MPC
    
    AGENT --> RECORD
```

**DPG Training Architecture**

Sources: [examples/gradient-based-onpolicy/dpg.py:273-290]()

## Example Structure

The DPG example follows the same basic structure as the Q-learning examples but uses rollout-based learning instead of temporal difference updates. The key differences are in the agent configuration and training approach.

| Component | Q-Learning | DPG |
|-----------|------------|-----|
| Agent Class | `LstdQLearningAgent` | `LstdDpgAgent` |
| Learning Method | TD Error Minimization | Policy Gradient |
| Data Collection | Step-by-step | Rollout-based |
| Exploration | Optional | Typically Required |
| Optimizer | Newton Method (2nd order) | Gradient Descent (1st order) |

```mermaid
sequenceDiagram
    participant ENV as "LtiSystem"
    participant AGENT as "LstdDpgAgent"
    participant MPC as "LinearMpc"
    participant EXPLORE as "OrnsteinUhlenbeckExploration"
    participant OPTIM as "GradientDescent"
    
    Note over ENV,OPTIM: Episode Training Loop
    
    loop Rollout Collection (100 steps)
        ENV->>AGENT: "reset() → initial_state"
        
        loop Within Rollout
            AGENT->>MPC: "solve(state) → nominal_action"
            AGENT->>EXPLORE: "apply_exploration(action) → noisy_action"
            AGENT->>ENV: "step(noisy_action)"
            ENV->>AGENT: "next_state, reward, done"
        end
        
        AGENT->>AGENT: "compute_policy_gradient(rollout_data)"
        AGENT->>OPTIM: "update(gradient)"
        OPTIM->>MPC: "updated_parameters"
    end
```

**DPG Training Sequence**

Sources: [examples/gradient-based-onpolicy/dpg.py:270-290]()

## Key Components

### LstdDpgAgent Configuration

The `LstdDpgAgent` is configured with rollout-based learning and exploration:

```mermaid
graph LR
    subgraph "Agent Configuration"
        AGENT["LstdDpgAgent"]
        MPC_REF["mpc: LinearMpc"]
        PARAMS["learnable_parameters"]
        DISCOUNT["discount_factor: 0.9"]
        OPTIM_REF["optimizer: GradientDescent"]
        UPDATE_REF["update_strategy: UpdateStrategy"]
        ROLLOUT["rollout_length: 100"]
        EXPLORATION["exploration: OrnsteinUhlenbeckExploration"]
        RECORD_PERF["record_policy_performance: True"]
        RECORD_GRAD["record_policy_gradient: True"]
    end
    
    AGENT --> MPC_REF
    AGENT --> PARAMS
    AGENT --> DISCOUNT
    AGENT --> OPTIM_REF
    AGENT --> UPDATE_REF
    AGENT --> ROLLOUT
    AGENT --> EXPLORATION
    AGENT --> RECORD_PERF
    AGENT --> RECORD_GRAD
```

**LstdDpgAgent Configuration**

Sources: [examples/gradient-based-onpolicy/dpg.py:273-284]()

### Exploration Strategy

The DPG example uses `OrnsteinUhlenbeckExploration` with additive noise to ensure adequate exploration during policy learning:

```python
exploration=E.OrnsteinUhlenbeckExploration(0.0, 0.05, mode="additive")
```

The parameters are:
- `mu=0.0`: Mean reversion level
- `sigma=0.05`: Noise intensity  
- `mode="additive"`: Noise added to MPC action

Sources: [examples/gradient-based-onpolicy/dpg.py:280]()

### MPC Controller Differences

The `LinearMpc` controller for DPG has a key difference in the objective function compared to Q-learning:

```python
# DPG version - V0 is state-dependent for gradient computation
V0.T @ x[:, 0]  # V0 shape: (nx,) 

# Q-learning version - V0 is scalar
V0  # V0 shape: scalar
```

This modification ensures that `V0` parameters have gradients with respect to the initial state, which is required for policy gradient computation.

Sources: [examples/gradient-based-onpolicy/dpg.py:209](), [examples/gradient-based-onpolicy/q_learning.py:204]()

## Training Process

### Update Strategy

The DPG agent uses an `UpdateStrategy` that triggers updates after collecting rollouts of specified length:

```python
update_strategy=UpdateStrategy(rollout_length, "on_timestep_end")
```

This means the agent collects 100 timesteps of data before computing policy gradients and updating parameters.

Sources: [examples/gradient-based-onpolicy/dpg.py:278]()

### Rollout-Based Learning

The training process differs from Q-learning in that it operates on complete rollouts rather than individual transitions:

```mermaid
graph TB
    subgraph "Rollout Collection Phase"
        START["Episode Start"]
        COLLECT["Collect 100 timesteps<br/>with exploration"]
        STORE["Store rollout data<br/>(s,a,r,s') sequences"]
    end
    
    subgraph "Learning Phase"
        COMPUTE["Compute policy gradient<br/>∇θ J(πθ)"]
        UPDATE["Update parameters<br/>θ ← θ + α∇θ J(πθ)"]
        RECORD["Record performance<br/>and gradient norm"]
    end
    
    START --> COLLECT
    COLLECT --> STORE
    STORE --> COMPUTE
    COMPUTE --> UPDATE
    UPDATE --> RECORD
    RECORD --> START
```

**Rollout-Based Learning Cycle**

Sources: [examples/gradient-based-onpolicy/dpg.py:277-282]()

## Configuration Details

### Learnable Parameters

The DPG example learns the same set of MPC parameters as the Q-learning version:

| Parameter | Shape | Description |
|-----------|-------|-------------|
| `V0` | `(nx,)` | State-dependent value function offset |
| `A` | `(nx, nx)` | System dynamics matrix |
| `B` | `(nx, nu)` | Input matrix |
| `b` | `(nx,)` | Affine dynamics term |
| `f` | `(nx+nu,)` | Linear cost term |
| `x_lb` | `(nx,)` | Lower bound adjustment |
| `x_ub` | `(nx,)` | Upper bound adjustment |

The key difference is that `V0` is vector-valued for DPG to enable gradient computation.

Sources: [examples/gradient-based-onpolicy/dpg.py:164-172]()

### Optimizer Configuration

The example uses `GradientDescent` with a small learning rate suitable for policy gradient methods:

```python
optimizer=GradientDescent(learning_rate=1e-6)
```

This is much smaller than typical Q-learning rates due to the different scaling of policy gradients.

Sources: [examples/gradient-based-onpolicy/dpg.py:277]()

## Results and Monitoring

### Performance Tracking

The DPG agent tracks additional metrics compared to Q-learning:

```python
record_policy_performance=True,  # J(πθ) per rollout
record_policy_gradient=True,     # ||∇θ J(πθ)|| per rollout
```

These provide insights into policy improvement and gradient magnitude evolution during training.

```mermaid
graph LR
    subgraph "Monitoring Data"
        PERF["agent.policy_performances<br/>Rollout returns J(πθ)"]
        GRAD["agent.policy_gradients<br/>Policy gradient vectors"]
        UPDATES["agent.updates_history<br/>Parameter evolution"]
        ENV_DATA["env.observations/actions/rewards<br/>Trajectory data"]
    end
    
    subgraph "Visualization"
        PLOT1["Performance Plot<br/>J(πθ) vs rollout"]
        PLOT2["Gradient Norm Plot<br/>||∇θ J(πθ)|| vs rollout"]
        PLOT3["Parameter Evolution<br/>θ vs update step"]
        PLOT4["Trajectory Plot<br/>States/actions vs time"]
    end
    
    PERF --> PLOT1
    GRAD --> PLOT2
    UPDATES --> PLOT3
    ENV_DATA --> PLOT4
```

**DPG Monitoring and Visualization**

Sources: [examples/gradient-based-onpolicy/dpg.py:281-282](), [examples/gradient-based-onpolicy/dpg.py:310-335]()

### Training Environment

The example uses a single long episode (5000 timesteps) with rollout-based updates every 100 steps:

```python
env = MonitorEpisodes(TimeLimit(LtiSystem(), max_episode_steps=5_000))
rollout_length = 100
```

This results in 50 policy gradient updates during training, providing sufficient data for parameter convergence.

Sources: [examples/gradient-based-onpolicy/dpg.py:258-259]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/user-guide/getting-started/installation.rst](docs/user-guide/getting-started/installation.rst)
- [requirements-tests.txt](requirements-tests.txt)

</details>



This page provides information for contributors to the mpcrl library, covering development environment setup, testing infrastructure, code quality tools, and continuous integration workflows. It focuses on the technical aspects of maintaining and contributing to the codebase.

For installation instructions for end users, see [Installation](#1.1). For information about running and understanding the test suite, see [Testing](#9.1). For details about code quality tools and standards, see [Code Quality](#9.2).

## Development Environment Setup

The mpcrl library supports development on Python 3.10+ with specific testing configurations for Python 3.10, 3.11, and 3.12. The development environment requires both runtime dependencies and additional testing dependencies.

### Core Dependencies

The library depends on several key packages for its core functionality:
- `csnlp` for CasADi NLP optimization
- `SciPy` for scientific computing
- `Gymnasium` for reinforcement learning environments  
- `Numba` for just-in-time compilation

### Testing Dependencies

Testing requires additional packages specified in [requirements-tests.txt:1-7]():
- `botorch==0.9.5` for Bayesian optimization testing
- `coverage[toml]>=7.3.2` for code coverage analysis
- `more_itertools==10.2.0` for iterator utilities
- `parameterized>=0.9.0` for parameterized test cases
- `torch==2.4.1` for PyTorch-based components

### Installation for Development

```bash
git clone https://github.com/FilippoAiraldi/mpc-reinforcement-learning.git
cd mpc-reinforcement-learning
pip install -e .
pip install -r requirements-tests.txt
```

Sources: [docs/user-guide/getting-started/installation.rst:28-40](), [requirements-tests.txt:1-7]()

## Development Workflow

The development process follows a structured workflow with automated quality checks and testing at multiple stages.

### Development Process Flow

```mermaid
graph TD
    DEV["Developer"] --> CLONE["git clone repository"]
    CLONE --> INSTALL["pip install -e ."]
    INSTALL --> DEPS["pip install -r requirements-tests.txt"]
    
    subgraph "Local Development"
        DEPS --> CODE["Write/modify code"]
        CODE --> PRECOMMIT["Pre-commit hooks"]
        PRECOMMIT --> COMMIT["git commit"]
        
        subgraph "Pre-commit Checks"
            PRECOMMIT --> TRAILING["trailing-whitespace"]
            PRECOMMIT --> EOF["end-of-file-fixer"] 
            PRECOMMIT --> YAML["check-yaml"]
            PRECOMMIT --> TOML["check-toml"]
            PRECOMMIT --> LARGE["check-added-large-files"]
            PRECOMMIT --> PYUPGRADE["pyupgrade --py39-plus"]
            PRECOMMIT --> AUTOFLAKE["autoflake --remove-imports"]
            PRECOMMIT --> ISORT["isort"]
            PRECOMMIT --> BLACK["black"]
        end
    end
    
    COMMIT --> PUSH["git push"]
    PUSH --> CI["GitHub Actions CI"]
    
    subgraph "CI Pipeline"
        CI --> MATRIX["Matrix: Python 3.10-3.12 × NUMBA_DISABLE_JIT"]
        MATRIX --> INSTALL_CI["Install dependencies"]
        INSTALL_CI --> UNITTEST["coverage run -m unittest"]
        UNITTEST --> COVERAGE["Coverage report"]
        COVERAGE --> PRECOMMIT_CI["pre-commit-ci/lite-action"]
    end
```

Sources: [.pre-commit-config.yaml:10-52](), [.github/workflows/tests.yml:12-58]()

## Pre-commit Hook Configuration

The project uses pre-commit hooks to maintain code quality and consistency. The configuration is defined in [.pre-commit-config.yaml:1-53]().

### Hook Categories

| Hook Type | Tools | Purpose |
|-----------|-------|---------|
| Basic Checks | `trailing-whitespace`, `end-of-file-fixer` | File formatting |
| Syntax Validation | `check-yaml`, `check-toml` | Configuration file validation |
| File Management | `check-added-large-files` | Prevent large file commits |
| Code Modernization | `pyupgrade` | Python 3.9+ syntax updates |
| Import Management | `autoflake`, `isort` | Remove unused imports, sort imports |
| Code Formatting | `black` | Consistent code formatting |
| Testing | `coverage` | Code coverage analysis |

### Pre-commit Configuration Details

The pre-commit setup uses Python 3.10 as the default language version and runs hooks at both `pre-commit` and `pre-push` stages. Key configurations include:

- **File size limit**: 2MB maximum for added files
- **Python version**: Enforces Python 3.9+ syntax via `pyupgrade`
- **Coverage**: Manual stage for comprehensive test coverage
- **Autoflake**: Removes unused imports, variables, and duplicate keys recursively

Sources: [.pre-commit-config.yaml:4-52]()

## Continuous Integration Pipeline

The CI pipeline runs on GitHub Actions and tests multiple Python versions with different Numba JIT configurations.

### CI Matrix Configuration

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        PUSH["Push to branch"] --> TRIGGER["CI Trigger"]
        PR["Pull Request"] --> TRIGGER
        TRIGGER --> EXCLUDE["Exclude refs/tags/*"]
    end
    
    subgraph "Test Matrix"
        EXCLUDE --> MATRIX["Matrix Strategy"]
        MATRIX --> PY310["Python 3.10"]
        MATRIX --> PY311["Python 3.11"] 
        MATRIX --> PY312["Python 3.12"]
        
        PY310 --> JIT0_310["NUMBA_DISABLE_JIT=0"]
        PY310 --> JIT1_310["NUMBA_DISABLE_JIT=1"]
        PY311 --> JIT0_311["NUMBA_DISABLE_JIT=0"]
        PY311 --> JIT1_311["NUMBA_DISABLE_JIT=1"]
        PY312 --> JIT0_312["NUMBA_DISABLE_JIT=0"]
        PY312 --> JIT1_312["NUMBA_DISABLE_JIT=1"]
    end
    
    subgraph "Test Execution"
        JIT0_310 --> SETUP["Setup Python + Dependencies"]
        JIT1_310 --> SETUP
        JIT0_311 --> SETUP
        JIT1_311 --> SETUP
        JIT0_312 --> SETUP
        JIT1_312 --> SETUP
        
        SETUP --> UNITTEST_RUN["coverage run -m unittest discover"]
        UNITTEST_RUN --> COVERAGE_XML["coverage xml"]
        COVERAGE_XML --> CODECLIMATE["Code Climate (main branch only)"]
        COVERAGE_XML --> PRECOMMIT_LITE["pre-commit-ci/lite-action"]
    end
```

### Special Branch Handling

The CI pipeline includes special handling for experimental branches that install the latest development version of the `csnlp` dependency:

```bash
git clone -b experimental --single-branch https://github.com/FilippoAiraldi/casadi-nlp.git
pip install ./casadi-nlp
```

This ensures compatibility testing with upcoming versions of core dependencies.

Sources: [.github/workflows/tests.yml:1-59]()

## Testing Infrastructure

### Test Discovery and Execution

Tests are executed using Python's `unittest` framework with coverage analysis:

```bash
coverage run -m unittest discover ./tests 'test_*.py'
```

The test suite is designed to work with and without Numba JIT compilation, controlled by the `NUMBA_DISABLE_JIT` environment variable.

### Coverage Reporting

Code coverage is tracked using the `coverage` package with TOML configuration support. Coverage reports are generated in XML format for integration with Code Climate on the main branch.

### Test Environment Matrix

| Python Version | NUMBA_DISABLE_JIT | Purpose |
|----------------|-------------------|---------|
| 3.10, 3.11, 3.12 | 0 | Test with JIT compilation enabled |
| 3.10, 3.11, 3.12 | 1 | Test with JIT compilation disabled |

This matrix ensures the library works correctly in both high-performance (JIT-enabled) and debugging (JIT-disabled) environments.

Sources: [.github/workflows/tests.yml:44-48](), [.pre-commit-config.yaml:45-52]()

## Code Quality Standards

The project enforces strict code quality standards through automated tools:

### Formatting and Style
- **Black**: Consistent code formatting with default settings
- **isort**: Import statement organization and sorting
- **pyupgrade**: Modern Python syntax enforcement (3.9+)

### Code Analysis
- **autoflake**: Removes unused imports and variables
- **mypy**: Static type checking (configuration in `.mypy.ini`)
- **pre-commit hooks**: Comprehensive quality checks

### File Management
- **File size limits**: 2MB maximum for version control efficiency
- **Trailing whitespace**: Automatic removal
- **End-of-file fixers**: Consistent file endings
- **YAML/TOML validation**: Configuration file integrity

The combination of these tools ensures consistent, maintainable code across all contributions.

Sources: [.pre-commit-config.yaml:20-42]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements-tests.txt](requirements-tests.txt)
- [tests/data_test_examples_linux.mat](tests/data_test_examples_linux.mat)
- [tests/data_test_examples_win32.mat](tests/data_test_examples_win32.mat)
- [tests/test_examples.py](tests/test_examples.py)

</details>



This document covers the testing infrastructure and test suite organization for the mpcrl library. It explains how to run tests, understand test results, and configure testing environments for validating the MPC-RL algorithms and components.

For information about development setup and code quality tools, see [Code Quality](#9.2).

## Test Architecture

The mpcrl testing framework primarily uses system integration tests that validate complete training workflows by running example scripts and comparing results against reference data. The test suite is designed to ensure reproducibility across different platforms and Python environments.

### Test Structure Overview

```mermaid
graph TB
    subgraph "Test Suite Structure"
        TestExamples["TestExamples<br/>unittest.TestCase"]
        
        subgraph "Integration Tests"
            QLTest["test_q_learning__with_copy_and_pickle"]
            DPGTest["test_dpg__with_copy_and_pickle"] 
            BayesTest["test_bayesopt__with_copy_and_pickle"]
            OffPolicyTest["test_q_learning_offpolicy__with_copy_and_pickle"]
            ICCBFTest["test_iccbf"]
            PolytopeTest["test_polytope_sampling"]
        end
        
        subgraph "Example Modules"
            QLModule["q_learning.py<br/>LinearMpc, LtiSystem"]
            DPGModule["dpg.py<br/>LinearMpc, LtiSystem"]
            BayesModule["bayesopt.py<br/>BoTorchOptimizer, CstrEnv"]
            OffPolicyModule["q_learning_offpolicy.py<br/>LinearMpc, LtiSystem"]
            ICCBFModule["acc_with_iccbf.py<br/>AccEnv, create_iccbf_qp"]
        end
        
        subgraph "Reference Data"
            MatData["data_test_examples_{platform}.mat<br/>Expected outputs"]
        end
    end
    
    TestExamples --> QLTest
    TestExamples --> DPGTest
    TestExamples --> BayesTest
    TestExamples --> OffPolicyTest
    TestExamples --> ICCBFTest
    TestExamples --> PolytopeTest
    
    QLTest --> QLModule
    DPGTest --> DPGModule
    BayesTest --> BayesModule
    OffPolicyTest --> OffPolicyModule
    ICCBFTest --> ICCBFModule
    
    QLTest --> MatData
    DPGTest --> MatData
    BayesTest --> MatData
    OffPolicyTest --> MatData
```

**Test Architecture Diagram**

Sources: [tests/test_examples.py:1-60](), [tests/test_examples.py:63-353]()

## System Integration Tests

### Core Agent Testing

The test suite validates the three main agent types through complete training episodes:

| Test Method | Agent Type | Key Validation |
|-------------|------------|----------------|
| `test_q_learning__with_copy_and_pickle` | `LstdQLearningAgent` | TD errors, parameter updates, episode returns |
| `test_dpg__with_copy_and_pickle` | `LstdDpgAgent` | Policy gradients, rollout performance, exploration |
| `test_bayesopt__with_copy_and_pickle` | `GlobOptLearningAgent` | Bayesian optimization, constraint handling |
| `test_q_learning_offpolicy__with_copy_and_pickle` | `LstdQLearningAgent` | Off-policy learning, evaluation returns |

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "Test Method"
    participant Agent as "RL Agent"
    participant Env as "Environment"
    participant MPC as "MPC Controller"
    participant Data as "Reference Data"
    
    Test->>Agent: "Create agent with MPC and parameters"
    Test->>Agent: "agent.copy() for copy testing"
    Test->>Agent: "train(env, episodes, seed)"
    
    loop Training Episodes
        Agent->>Env: "reset(), step(action)"
        Agent->>MPC: "state_value(), action_value()"
        Agent->>Agent: "update parameters"
    end
    
    Test->>Agent: "pickle.dumps(agent), pickle.loads()"
    Test->>Env: "Extract observations, actions, rewards"
    Test->>Agent: "Extract TD errors, parameter history"
    Test->>Data: "np.testing.assert_allclose(results, expected)"
```

**Test Execution Flow Diagram**

Sources: [tests/test_examples.py:65-127](), [tests/test_examples.py:129-196]()

### Parameterized Testing

Each integration test uses the `@parameterized.expand` decorator to test both original agents and copied agents:

```python
@parameterized.expand([(False,), (True,)])
def test_q_learning__with_copy_and_pickle(self, use_copy: bool):
```

This ensures that agent copying and pickling preserve all state correctly, which is critical for distributed training and checkpointing.

Sources: [tests/test_examples.py:64](), [tests/test_examples.py:128]()

## Test Data and Validation

### Reference Data Storage

Test reference data is stored in platform-specific MATLAB files to ensure numerical consistency across different operating systems and Python environments:

```python
DATA = loadmat(f"tests/data_test_examples_{platform}.mat", squeeze_me=True)
```

The reference data includes:
- Episode returns (`ql_J`, `dpg_J`, `bo_J`)
- State trajectories (`ql_X`, `dpg_X`, `bo_X`) 
- Action sequences (`ql_U`, `dpg_U`, `bo_U`)
- Reward sequences (`ql_R`, `dpg_R`, `bo_R`)
- Algorithm-specific metrics (TD errors, policy gradients, parameter histories)

Sources: [tests/test_examples.py:60](), [tests/test_examples.py:121-126]()

### Numerical Tolerance

Tests use different tolerance levels based on the algorithm and metric type:

| Metric Type | Relative Tolerance | Absolute Tolerance |
|-------------|-------------------|-------------------|
| Episode returns | `1e0` | `1e0` |
| State trajectories | `1e0` | `1e0` |
| Actions | `1e1` | `1e1` |
| TD errors | `1e1` | `1e1` |
| Policy gradients | `1e3` | `1e3` |
| Parameters | `1e0` | `1e0` |

The looser tolerances for certain metrics account for the inherent variability in reinforcement learning algorithms and numerical optimization.

Sources: [tests/test_examples.py:121-126](), [tests/test_examples.py:190-196]()

## Test Configuration

### Dependencies

Testing dependencies are specified in `requirements-tests.txt`:

- `botorch==0.9.5` - Bayesian optimization testing
- `coverage[toml]>=7.3.2` - Code coverage measurement  
- `more_itertools==10.2.0` - Test utilities
- `parameterized>=0.9.0` - Parameterized test execution
- `torch==2.4.1` - PyTorch for CPU-only testing

Sources: [requirements-tests.txt:1-7]()

### Environment Setup

Tests configure the environment for deterministic execution:

```python
torch.set_default_device("cpu")
torch.set_default_dtype(torch.float64)
filterwarnings("ignore", "Mpc failure", module="mpcrl")
```

This ensures:
- CPU-only execution for consistent results
- Double precision for numerical accuracy
- Suppressed MPC solver warnings during testing

Sources: [tests/test_examples.py:56-58]()

## Specialized Tests

### Control Theory Validation

The `test_iccbf` method validates Incremental Control Certificate Barrier Functions (ICCBF) implementation:

```mermaid
graph LR
    AccEnv["AccEnv<br/>Adaptive Cruise Control"]
    CLFCBF["create_clf_cbf_qp<br/>CLF-CBF Controller"]
    ICCBF["create_iccbf_qp<br/>ICCBF Controller"]
    Simulate["simulate_controller<br/>200 timesteps"]
    
    AccEnv --> CLFCBF
    AccEnv --> ICCBF
    CLFCBF --> Simulate
    ICCBF --> Simulate
```

**ICCBF Test Flow**

Sources: [tests/test_examples.py:315-327]()

### Geometric Algorithm Testing

The `test_polytope_sampling` method validates convex polytope sampling algorithms with both incremental and batch construction modes:

- Tests uniform sampling from polytope interior and surface
- Validates incremental point addition functionality
- Ensures deterministic results with seeded random number generation

Sources: [tests/test_examples.py:329-349]()

## Running Tests

### Basic Execution

Run the complete test suite:
```bash
python -m pytest tests/test_examples.py
```

Run specific test methods:
```bash
python -m pytest tests/test_examples.py::TestExamples::test_q_learning__with_copy_and_pickle
```

### Coverage Analysis

Generate coverage reports:
```bash
coverage run -m pytest tests/test_examples.py
coverage report
coverage html
```

The test suite provides comprehensive validation of the mpcrl library's core functionality through end-to-end integration testing, ensuring that all components work correctly together in realistic training scenarios.

Sources: [tests/test_examples.py:352-353]()

---

# Page: Code Quality

# Code Quality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [docs/user-guide/getting-started/installation.rst](docs/user-guide/getting-started/installation.rst)

</details>



This document covers the code quality infrastructure of the mpcrl library, including automated code formatting, linting, testing, and continuous integration workflows. The systems described here ensure consistent code style, maintain high test coverage, and prevent regression issues.

For information about running tests and understanding the test suite, see [Testing](#9.1). For general development setup and installation procedures, see [Installation](#1.1).

## Pre-commit Hooks System

The mpcrl library uses a comprehensive pre-commit hooks system to enforce code quality standards before code is committed to the repository. The configuration is managed through `.pre-commit-config.yaml` and runs automatically on both `pre-commit` and `pre-push` git hooks.

```mermaid
graph TB
    subgraph "Pre-commit Workflow"
        DEV["Developer commits code"]
        PRECOMMIT["pre-commit hooks trigger"]
        
        subgraph "Code Quality Checks"
            WHITESPACE["trailing-whitespace"]
            EOF["end-of-file-fixer"]
            YAML["check-yaml"]
            TOML["check-toml"]
            FILESIZE["check-added-large-files<br/>(max 2MB)"]
        end
        
        subgraph "Code Transformation"
            PYUPGRADE["pyupgrade<br/>(Python 3.9+)"]
            AUTOFLAKE["autoflake<br/>(remove unused imports)"]
            ISORT["isort<br/>(import sorting)"]
            BLACK["black<br/>(code formatting)"]
        end
        
        subgraph "Manual Hooks"
            COVERAGE["coverage run<br/>(test coverage)"]
        end
    end
    
    DEV --> PRECOMMIT
    PRECOMMIT --> WHITESPACE
    PRECOMMIT --> EOF
    PRECOMMIT --> YAML
    PRECOMMIT --> TOML
    PRECOMMIT --> FILESIZE
    PRECOMMIT --> PYUPGRADE
    PRECOMMIT --> AUTOFLAKE
    PRECOMMIT --> ISORT
    PRECOMMIT --> BLACK
    PRECOMMIT --> COVERAGE
```

The pre-commit system includes several categories of checks:

| Category | Tool | Purpose | Configuration |
|----------|------|---------|---------------|
| File Quality | `trailing-whitespace` | Remove trailing whitespace | Default |
| File Quality | `end-of-file-fixer` | Ensure files end with newline | Default |
| Syntax Validation | `check-yaml` | Validate YAML syntax | Default |
| Syntax Validation | `check-toml` | Validate TOML syntax | Default |
| Repository Hygiene | `check-added-large-files` | Prevent large file commits | `--maxkb=2000` |
| Code Modernization | `pyupgrade` | Upgrade Python syntax | `--py39-plus` |
| Import Management | `autoflake` | Remove unused imports/variables | `--in-place, --remove-all-unused-imports` |
| Import Sorting | `isort` | Sort import statements | Default |
| Code Formatting | `black` | Format Python code | Default |
| Test Coverage | `coverage` | Run test suite with coverage | Manual stage only |

**Sources:** [.pre-commit-config.yaml:1-53]()

## Continuous Integration Pipeline

The CI/CD pipeline runs comprehensive tests across multiple Python versions and configurations using GitHub Actions. The workflow is defined in `.github/workflows/tests.yml` and provides matrix testing to ensure compatibility.

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        TRIGGER["Push/PR to non-tag branches"]
        MATRIX["Test Matrix"]
        
        subgraph "Matrix Configuration"
            PY310["Python 3.10"]
            PY311["Python 3.11"] 
            PY312["Python 3.12"]
            JIT0["NUMBA_DISABLE_JIT=0"]
            JIT1["NUMBA_DISABLE_JIT=1"]
        end
        
        subgraph "Test Steps"
            CHECKOUT["actions/checkout@v4"]
            SETUP["actions/setup-python@v5"]
            DEPS["Install dependencies"]
            TEST["coverage run unittest"]
            CODECOV["Code Climate coverage"]
            PRECOMMIT["pre-commit-ci/lite-action"]
        end
    end
    
    TRIGGER --> MATRIX
    MATRIX --> PY310
    MATRIX --> PY311
    MATRIX --> PY312
    MATRIX --> JIT0
    MATRIX --> JIT1
    
    PY310 --> CHECKOUT
    PY311 --> CHECKOUT
    PY312 --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> DEPS
    DEPS --> TEST
    TEST --> CODECOV
    TEST --> PRECOMMIT
```

The CI pipeline includes special handling for experimental branches, where it installs the latest development version of the `csnlp` dependency from the experimental branch.

**Test Matrix Configuration:**
- **Python Versions:** 3.10, 3.11, 3.12
- **JIT Configuration:** Tests run with both Numba JIT enabled and disabled
- **Failure Strategy:** `fail-fast: false` ensures all matrix combinations complete

**Coverage Reporting:**
- Uses Code Climate for coverage reporting on the main branch
- Coverage reports are only generated for Python 3.10 with JIT enabled
- Requires `CC_TEST_REPORTER_ID` secret for authentication

**Sources:** [.github/workflows/tests.yml:1-59]()

## Development Dependencies and Setup

The library maintains separate dependency files for runtime and testing requirements, enabling clean separation between production and development environments.

```mermaid
graph LR
    subgraph "Dependency Management"
        REQ["requirements.txt<br/>(Runtime dependencies)"]
        REQTEST["requirements-tests.txt<br/>(Testing dependencies)"]
        PYPROJECT["pyproject.toml<br/>(Build configuration)"]
    end
    
    subgraph "Installation Methods"
        PIP_INSTALL["pip install mpcrl"]
        DEV_INSTALL["pip install -e .<br/>(Development mode)"]
        GIT_CLONE["git clone + pip install -e"]
    end
    
    subgraph "Core Dependencies"
        CSNLP["csnlp<br/>(CasADi NLP wrapper)"]
        SCIPY["SciPy<br/>(Scientific computing)"]
        GYMNASIUM["Gymnasium<br/>(RL environments)"]
        NUMBA["Numba<br/>(JIT compilation)"]
        TYPING["typing_extensions<br/>(Python 3.9 only)"]
    end
    
    REQ --> CSNLP
    REQ --> SCIPY
    REQ --> GYMNASIUM
    REQ --> NUMBA
    REQ --> TYPING
    
    PIP_INSTALL --> REQ
    DEV_INSTALL --> REQ
    DEV_INSTALL --> REQTEST
    GIT_CLONE --> DEV_INSTALL
```

**Python Version Support:**
- **Minimum:** Python 3.9 (deprecated, support being phased out)
- **Recommended:** Python 3.10+
- **Testing:** Python 3.10, 3.11, 3.12

**Sources:** [docs/user-guide/getting-started/installation.rst:14-23](), [.github/workflows/tests.yml:17]()

## Code Quality Enforcement Workflow

The complete code quality workflow integrates multiple tools and stages to ensure high-quality code contributions.

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GIT as "Git Hooks"
    participant PRECOMMIT as "Pre-commit Tools"
    participant CI as "GitHub Actions"
    participant CODECOV as "Code Climate"
    
    Note over DEV,CODECOV: Development Workflow
    
    DEV->>GIT: git commit
    GIT->>PRECOMMIT: trigger pre-commit hooks
    
    PRECOMMIT->>PRECOMMIT: check file quality
    PRECOMMIT->>PRECOMMIT: validate syntax (YAML/TOML)
    PRECOMMIT->>PRECOMMIT: pyupgrade (modernize code)
    PRECOMMIT->>PRECOMMIT: autoflake (remove unused)
    PRECOMMIT->>PRECOMMIT: isort (sort imports)
    PRECOMMIT->>PRECOMMIT: black (format code)
    
    alt Pre-commit passes
        PRECOMMIT-->>GIT: ✅ commit allowed
        GIT-->>DEV: commit successful
    else Pre-commit fails
        PRECOMMIT-->>GIT: ❌ commit blocked
        GIT-->>DEV: fix issues and retry
    end
    
    DEV->>GIT: git push
    GIT->>CI: trigger GitHub Actions
    
    Note over CI: Matrix Testing
    CI->>CI: Python 3.10/3.11/3.12
    CI->>CI: NUMBA_DISABLE_JIT 0/1
    CI->>CI: coverage run unittest
    
    alt Main branch + Python 3.10 + JIT
        CI->>CODECOV: upload coverage report
        CODECOV-->>CI: coverage analysis
    end
    
    CI->>CI: pre-commit-ci/lite-action
    
    alt All tests pass
        CI-->>DEV: ✅ build successful
    else Tests fail
        CI-->>DEV: ❌ build failed
    end
```

This workflow ensures that:
1. **Local Quality:** Pre-commit hooks catch issues before they reach the repository
2. **Compatibility:** Matrix testing validates across multiple Python versions and configurations
3. **Coverage:** Code coverage is measured and reported for quality metrics
4. **Consistency:** Automated formatting and linting maintain consistent code style

**Sources:** [.pre-commit-config.yaml:7](), [.github/workflows/tests.yml:14-18](), [.github/workflows/tests.yml:44-48]()