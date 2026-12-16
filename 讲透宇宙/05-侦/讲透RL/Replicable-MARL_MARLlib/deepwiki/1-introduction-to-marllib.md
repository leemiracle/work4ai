<!-- source: DeepWiki mcp.deepwiki.com · repo Replicable-MARL/MARLlib · page 1 Introduction to MARLlib · fetched 2026-11-13 -->

# Introduction to MARLlib

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docker/build.sh](docker/build.sh)
- [docs/.readthedocs.yaml](docs/.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/handbook/architecture.rst](docs/source/handbook/architecture.rst)
- [docs/source/handbook/env.rst](docs/source/handbook/env.rst)
- [docs/source/handbook/installation.rst](docs/source/handbook/installation.rst)
- [docs/source/handbook/intro.rst](docs/source/handbook/intro.rst)
- [docs/source/handbook/quick_start.rst](docs/source/handbook/quick_start.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/resources/benchmarks.rst](docs/source/resources/benchmarks.rst)

</details>



MARLlib is a comprehensive Multi-Agent Reinforcement Learning (MARL) library built on top of [Ray](https://github.com/ray-project/ray) and [RLlib](https://github.com/ray-project/ray/tree/master/rllib). The library is designed to provide a unified platform for developing, training, and evaluating MARL algorithms across various environments and task modes.

This page introduces the basic concepts, architecture, and components of MARLlib. For a quick start guide, see [Quick Start Guide](#1.1); for detailed explanations of the core architecture, see [Core Architecture](#1.2); and for installation instructions, see [Installation](#1.3).

## What is MARLlib?

MARLlib is a software framework that extends Ray's RLlib to support multi-agent reinforcement learning research. It provides:

1. A unified interface for 18 MARL algorithms
2. Support for 17 multi-agent environments with different task modes
3. Flexible policy sharing strategies
4. Customizable neural network architectures

The library integrates these components into a cohesive system that allows researchers and practitioners to develop, test, and deploy MARL algorithms with minimal effort.

```mermaid
graph TD
    subgraph "MARLlib Framework"
        User["User"] --> MARLlibAPI["MARLlib API"]
        
        MARLlibAPI --> MakeEnv["marl.make_env()"]
        MARLlibAPI --> BuildAlgo["marl.algos"]
        MARLlibAPI --> BuildModel["marl.build_model()"]
        MARLlibAPI --> Fit["algo.fit()"]
        
        MakeEnv --> EnvRegistry["Environment Registry"]
        BuildAlgo --> AlgoRegistry["Algorithm Registry"]
        BuildModel --> ModelFactory["Model Factory"]
        Fit --> Training["Training (Ray Tune)"]
    end
```

Sources: [README.md:39-57](), [docs/source/handbook/intro.rst:1-34]()

## Key Features

MARLlib distinguishes itself from other MARL libraries with several key features:

- **All Task Mode Support**: Unlike many MARL libraries that focus solely on cooperative tasks, MARLlib supports cooperative, collaborative, competitive, and mixed task modes.
- **Unified Algorithm Pipeline**: MARLlib unifies diverse algorithm implementations (independent learning, centralized critic, value decomposition) under a consistent interface.
- **Agent-Level Distributed Dataflow**: The library enables efficient distributed training with data collection at the agent level.
- **Flexible Policy Sharing**: Users can choose from different policy sharing strategies (shared, group-based, or individual).
- **Customizable Model Architecture**: Neural network architectures can be customized through configuration files or API parameters.

```mermaid
graph TD
    subgraph "Task Modes"
        TaskModes["Task Modes"] --> Cooperative["Cooperative"]
        TaskModes --> Collaborative["Collaborative"]
        TaskModes --> Competitive["Competitive"]
        TaskModes --> Mixed["Mixed"]
    end
    
    subgraph "Algorithm Categories"
        AlgoCategories["Algorithm Categories"] --> IL["Independent Learning"]
        AlgoCategories --> CC["Centralized Critic"]
        AlgoCategories --> VD["Value Decomposition"]
    end
    
    subgraph "Policy Sharing"
        PolicySharing["Policy Sharing"] --> Shared["Shared (all)"]
        PolicySharing --> Group["Group-based"]
        PolicySharing --> Individual["Individual"]
    end
```

Sources: [README.md:94-109](), [docs/source/handbook/intro.rst:14-27]()

## Environment Support

MARLlib integrates a wide range of multi-agent environments, making it suitable for research across different domains:

| Environment | Learning Modes | Observability | Action Space | Observation Dim |
|-------------|----------------|---------------|--------------|-----------------|
| MPE         | All four modes | Full/Partial  | Discrete/Continuous | 1D |
| SMAC        | Cooperative    | Partial       | Discrete     | 1D |
| MAMuJoCo    | Cooperative    | Full          | Continuous   | 1D |
| LBF         | Coop/Collab    | Full/Partial  | Discrete     | 1D |
| RWARE       | Cooperative    | Partial       | Discrete     | 1D |
| MAgent      | Collab/Mixed   | Partial       | Discrete     | 2D |
| Pommerman   | All four modes | Full/Partial  | Discrete     | 2D |
| GRF         | Collab/Mixed   | Full          | Discrete     | 2D |
| Hanabi      | Cooperative    | Partial       | Discrete     | 1D |
| And more... | Various        | Various       | Various      | Various |

Sources: [README.md:196-220](), [docs/source/handbook/env.rst:1-1050]()

## Algorithm Framework

MARLlib organizes algorithms into three main categories based on their learning approach:

```mermaid
graph TD
    MARL["MARL Algorithms"] --> IL["Independent Learning"]
    MARL --> CC["Centralized Critic"]
    MARL --> VD["Value Decomposition"]
    
    IL --> IQL["IQL"]
    IL --> IPG["PG"]
    IL --> IA2C["A2C"]
    IL --> IDDPG["DDPG"]
    IL --> ITRPO["TRPO"]
    IL --> IPPO["PPO"]
    
    CC --> COMA["COMA"]
    CC --> MADDPG["MADDPG"]
    CC --> MAA2C["MAA2C"]
    CC --> MATRPO["MATRPO"]
    CC --> MAPPO["MAPPO"]
    CC --> HATRPO["HATRPO"]
    CC --> HAPPO["HAPPO"]
    
    VD --> VDN["VDN"]
    VD --> QMIX["QMIX"]
    VD --> FACMAC["FACMAC"]
    VD --> VDA2C["VDA2C"]
    VD --> VDPPO["VDPPO"]
```

Sources: [README.md:234-257](), [docs/source/handbook/architecture.rst:177-212]()

### Independent Learning

Independent learning algorithms treat each agent as a separate entity that learns its own policy without explicit coordination. These algorithms are easier to implement but may struggle in environments requiring significant coordination.

### Centralized Critic

Centralized critic algorithms utilize a centralized value function that has access to global information during training, while each agent maintains a decentralized policy for execution. This approach facilitates better coordination among agents.

### Value Decomposition

Value decomposition algorithms learn a centralized value function that can be factorized into individual agent components, allowing for coordinated learning while maintaining decentralized execution.

## Training Workflow

The training process in MARLlib follows a structured workflow:

```mermaid
sequenceDiagram
    participant User
    participant MARLlib
    participant Environment
    participant Algorithm
    participant Model
    participant RayTrainer
    
    User->>MARLlib: marl.make_env(environment_name, map_name)
    MARLlib->>Environment: Create environment
    Environment-->>MARLlib: Environment instance
    
    User->>MARLlib: marl.algos.algorithm_name(hyperparam_source)
    MARLlib->>Algorithm: Initialize algorithm
    Algorithm-->>MARLlib: Algorithm instance
    
    User->>MARLlib: marl.build_model(env, algo, model_config)
    MARLlib->>Model: Build model architecture
    Model-->>MARLlib: Model instance
    
    User->>MARLlib: algo.fit(env, model, training_config)
    MARLlib->>RayTrainer: Initialize Ray Tune training
    
    loop Training Process
        RayTrainer->>Environment: Collect experiences
        Environment->>RayTrainer: Return observations, rewards
        RayTrainer->>Algorithm: Update policy
    end
    
    RayTrainer-->>User: Training results
```

Sources: [README.md:283-295](), [docs/source/handbook/architecture.rst:52-82]()

### Configuration System

MARLlib uses a flexible configuration system with three levels (in order of increasing priority):

1. File-based configuration (YAML files)
2. API-based customized configuration
3. Command line arguments

This allows users to customize various aspects of the training process, including:

- Environment parameters
- Algorithm hyperparameters
- Model architecture
- Training settings (e.g., number of workers, GPUs)

Sources: [docs/source/handbook/quick_start.rst:13-86]()

## Getting Started

Here's a simple example that demonstrates the basic usage of MARLlib:

```python
from marllib import marl

# Prepare environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)

# Initialize algorithm with appointed hyperparameters
mappo = marl.algos.mappo(hyperparam_source='mpe')

# Build agent model based on env + algorithms + user preference
model = marl.build_model(env, mappo, {"core_arch": "mlp", "encode_layer": "128-256"})

# Start training
mappo.fit(env, model, stop={'timesteps_total': 1000000}, share_policy='group')
```

Sources: [README.md:41-57](), [docs/source/handbook/quick_start.rst:90-103]()

### Key API Components

The MARLlib API consists of four main components:

1. **Environment Creation**: `marl.make_env()` creates and initializes multi-agent environments
2. **Algorithm Selection**: `marl.algos` provides access to various MARL algorithms
3. **Model Building**: `marl.build_model()` constructs neural network architectures
4. **Training**: `algo.fit()` starts the training process using Ray Tune

Sources: [README.md:283-295](), [docs/source/handbook/quick_start.rst:104-346]()

## Conclusion

MARLlib provides a comprehensive and flexible framework for multi-agent reinforcement learning research. By unifying various algorithms and environments under a consistent interface, it enables researchers to focus on algorithm development and evaluation rather than implementation details.

The library's support for different task modes, customizable model architectures, and flexible policy sharing strategies makes it suitable for a wide range of MARL research applications.

---

