# Page: Introduction to MARLlib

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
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
- [marllib.ipynb](marllib.ipynb)
- [requirements.txt](requirements.txt)

</details>



This guide provides a rapid introduction to using MARLlib, a comprehensive multi-agent reinforcement learning library built on Ray and RLlib. It will help you set up the environment, understand the basic workflow, and start training your first multi-agent reinforcement learning models.

For more detailed information about the algorithm implementation details, see [Algorithm Framework](#2.2), or for environment-specific details, see [Environment System](#2.1).

## Installation

To install MARLlib, follow these steps:

```bash
# Create and activate a conda environment
conda create -n marllib python=3.8
conda activate marllib

# Clone the repository and install dependencies
git clone https://github.com/Replicable-MARL/MARLlib.git && cd MARLlib
pip install -r requirements.txt

# Install patches for RLlib
cd marllib/patch
python add_patch.py -y
```

Sources: [requirements.txt:1-16](), [README.md:111-151]()

## Basic Workflow

MARLlib provides a simple API for creating, training, and evaluating MARL algorithms. The typical workflow consists of four main steps:

### MARLlib Workflow
```mermaid
graph LR
    Step1["1. Create Environment\nmarl.make_env"] --> Step2["2. Initialize Algorithm\nmarl.algos.algorithm"]
    Step2 --> Step3["3. Build Model\nmarl.build_model"]
    Step3 --> Step4["4. Train Model\nalgo.fit"]
```

Sources: [README.md:41-57]()

Let's go through each step in detail:

### 1. Create an Environment

Use `marl.make_env()` to create a multi-agent environment:

```python
from marllib import marl

# For cooperative environments
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)

# For competitive environments
env = marl.make_env(environment_name="mpe", map_name="simple_adversary") 
```

You can set different environment parameters based on your needs:

| Task Mode | Example Code |
|-----------|--------------|
| Cooperative | `marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)` |
| Collaborative | `marl.make_env(environment_name="mpe", map_name="simple_spread")` |
| Competitive | `marl.make_env(environment_name="mpe", map_name="simple_adversary")` |
| Mixed | `marl.make_env(environment_name="mpe", map_name="simple_crypto")` |

Sources: [README.md:192-198](), [docs/source/handbook/quick_start.rst:104-119]()

### 2. Initialize an Algorithm

Choose and initialize an algorithm with appropriate hyperparameters:

```python
# For training on a specific environment
mappo = marl.algos.mappo(hyperparam_source="mpe")

# For debugging purposes
algo = marl.algos.mappo(hyperparam_source="test")

# For third-party environments
algo = marl.algos.mappo(hyperparam_source="common")
```

Sources: [README.md:229-234](), [docs/source/handbook/quick_start.rst:187-200]()

### 3. Build a Model

Construct an agent model based on the environment, algorithm, and your preferences:

```python
# Using MLP architecture
model = marl.build_model(env, algo, {"core_arch": "mlp"})

# Using GRU architecture
model = marl.build_model(env, algo, {"core_arch": "gru"})

# Using LSTM architecture 
model = marl.build_model(env, algo, {"core_arch": "lstm"})

# Customizing encoder architecture
model = marl.build_model(env, algo, {"core_arch": "gru", "encode_layer": "128-256"})
```

Sources: [README.md:273-279](), [docs/source/handbook/quick_start.rst:306-321]()

### 4. Train the Model

Start the training process with your configured settings:

```python
# Basic training
algo.fit(env, model)

# Training with stopping conditions
algo.fit(env, model, stop={'episode_reward_mean': 2000, 'timesteps_total': 10000000})

# Training with policy sharing
algo.fit(env, model, share_policy='all')  # Options: 'all', 'group', 'individual'

# Training with checkpoints
algo.fit(env, model, checkpoint_freq=100, checkpoint_end=True)

# Training with GPU acceleration
algo.fit(env, model, num_gpus=1)

# Training with CPU acceleration
algo.fit(env, model, num_workers=5)
```

Sources: [README.md:287-295](), [docs/source/handbook/quick_start.rst:327-345]()

## MARLlib Architecture

MARLlib has a modular architecture that integrates various components for multi-agent reinforcement learning:

### MARLlib System Components
```mermaid
graph TD
    UserNode["User"] --> APINode["MARLlib API"]
    
    APINode --> EnvAPINode["Environment API\nmarl.make_env"]
    APINode --> AlgoAPINode["Algorithm API\nmarl.algos"]
    APINode --> ModelAPINode["Model API\nmarl.build_model"]
    APINode --> TrainAPINode["Training API\nalgo.fit"]
    
    EnvAPINode --> EnvRegistryNode["Environment Registry"]
    EnvRegistryNode --> EnvImplNode["Environment Implementations"]
    EnvImplNode --> MPENode["MPE"]
    EnvImplNode --> SMACNode["SMAC"]
    EnvImplNode --> MAMuJoCoNode["MAMuJoCo"]
    EnvImplNode --> OthersNode["Other Environments"]
    
    AlgoAPINode --> AlgoRegistryNode["Algorithm Registry"]
    AlgoRegistryNode --> ILAlgosNode["Independent Learning"]
    AlgoRegistryNode --> CCAlgosNode["Centralized Critic"]
    AlgoRegistryNode --> VDAlgosNode["Value Decomposition"]
    
    ModelAPINode --> ModelRegistryNode["Model Registry"]
    ModelRegistryNode --> MLPModelsNode["MLP Models"]
    ModelRegistryNode --> RNNModelsNode["RNN Models"]
    
    TrainAPINode --> RayTuneNode["Ray Tune"]
```

Sources: [docs/source/handbook/architecture.rst:18-82]()

## Supported Environments

MARLlib supports a wide range of multi-agent environments:

| Environment | Learning Mode | Observability | Action Space | Observation Dim |
|-------------|---------------|--------------|--------------|-----------------|
| MPE | All modes | Both | Both | 1D |
| SMAC | Cooperative | Partial | Discrete | 1D |
| MAMuJoCo | Cooperative | Full | Continuous | 1D |
| LBF | Cooperative + Collaborative | Both | Discrete | 1D |
| RWARE | Cooperative | Partial | Discrete | 1D |
| MAgent | Collaborative + Mixed | Partial | Discrete | 2D |
| Pommerman | All modes | Both | Discrete | 2D |
| GRF | Collaborative + Mixed | Full | Discrete | 2D |
| Hanabi | Cooperative | Partial | Discrete | 1D |
| MATE | Cooperative + Mixed | Partial | Both | 1D |
| GoBigger | Cooperative + Mixed | Both | Continuous | 1D |
| Overcooked-AI | Cooperative | Full | Discrete | 1D |
| PDN | Cooperative | Partial | Continuous | 1D |
| AirCombat | Cooperative + Mixed | Partial | MultiDiscrete | 1D |
| HideAndSeek | Competitive + Mixed | Partial | MultiDiscrete | 1D |

Sources: [README.md:201-219](), [docs/source/handbook/env.rst:14-1050]()

For environment-specific installation instructions, refer to the [Environment System](#2.1) documentation.

## Algorithm Categories

MARLlib implements three main categories of MARL algorithms:

### Algorithm Taxonomy
```mermaid
graph TD
    AlgosNode["MARL Algorithms"] --> ILNode["Independent Learning"]
    AlgosNode --> CCNode["Centralized Critic"]
    AlgosNode --> VDNode["Value Decomposition"]
    
    ILNode --> ILAlgosNode["IQL, IPG, IA2C, IDDPG, ITRPO, IPPO"]
    CCNode --> CCAlgosNode["COMA, MADDPG, MAA2C, MATRPO, MAPPO, HATRPO, HAPPO"]
    VDNode --> VDAlgosNode["VDN, QMIX, FACMAC, VDA2C, VDPPO"]
```

Sources: [docs/source/handbook/architecture.rst:175-211](), [README.md:237-262]()

### Algorithm Characteristics

The table below summarizes the key characteristics of each algorithm:

| Algorithm | Task Modes | Discrete Action | Continuous Action | Policy Type |
|-----------|------------|----------------|-------------------|-------------|
| IQL | All | ✓ | | Off-policy |
| IPG | All | ✓ | ✓ | On-policy |
| IA2C | All | ✓ | ✓ | On-policy |
| IDDPG | All | | ✓ | Off-policy |
| ITRPO | All | ✓ | ✓ | On-policy |
| IPPO | All | ✓ | ✓ | On-policy |
| COMA | All | ✓ | | On-policy |
| MADDPG | All | | ✓ | Off-policy |
| MAA2C | All | ✓ | ✓ | On-policy |
| MATRPO | All | ✓ | ✓ | On-policy |
| MAPPO | All | ✓ | ✓ | On-policy |
| HATRPO | Cooperative | ✓ | ✓ | On-policy |
| HAPPO | Cooperative | ✓ | ✓ | On-policy |
| VDN | Cooperative | ✓ | | Off-policy |
| QMIX | Cooperative | ✓ | | Off-policy |
| FACMAC | Cooperative | | ✓ | Off-policy |
| VDA2C | Cooperative | ✓ | ✓ | On-policy |
| VDPPO | Cooperative | ✓ | ✓ | On-policy |

**Note**: "All" task modes refers to cooperative, collaborative, competitive, and mixed modes.

Sources: [README.md:237-262](), [docs/source/handbook/quick_start.rst:205-304]()

## Configuration System

MARLlib uses a hierarchical configuration system with three levels (in order of increasing priority):

1. **File-based configuration**: The default YAML files in the repository
2. **API-based customization**: Parameters specified through API calls
3. **Command line arguments**: Parameters specified on the command line

Ensure that hyperparameter choices are compatible across different levels. For example, when setting `continuous_actions=True` for MPE environments, you need to ensure consistency across all configuration levels.

Sources: [docs/source/handbook/quick_start.rst:20-86]()

## Complete Example

Here's a complete example of training MAPPO on the MPE environment:

```python
from marllib import marl

# Create environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)

# Initialize algorithm
mappo = marl.algos.mappo(hyperparam_source="mpe")

# Build model
model = marl.build_model(env, mappo, {"core_arch": "mlp", "encode_layer": "128-256"})

# Train model
mappo.fit(env, model, stop={'timesteps_total': 1000000}, checkpoint_freq=100, share_policy='group')

# Render trained policy (after training)
mappo.render(
    env, model, 
    local_mode=True, 
    restore_path={
        'params_path': "checkpoint/params.json",
        'model_path': "checkpoint/checkpoint-10"
    }
)
```

Sources: [README.md:301-324](), [marllib.ipynb:76-96]()

## Visualization and Analysis

You can visualize your training results using TensorBoard:

```bash
pip install tensorboard
tensorboard --logdir .
```

This will show learning curves, rewards, and other metrics collected during training.

Sources: [README.md:331-341]()

## Additional Resources

For more advanced usage and examples, check out the following resources:

- [Detailed API usage](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/api_basic_usage.py)
- [Policy sharing customization](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/customize_policy_sharing.py)
- [Loading and rendering models](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/load_and_render_model.py)
- [Adding new environments](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/add_new_env.py)
- [Adding new algorithms](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/add_new_algorithm.py)
- [Hyperparameter tuning](https://github.com/Replicable-MARL/MARLlib/blob/rllib_1.8.0_dev/examples/grid_search_usage.py)

Sources: [README.md:346-363]()

---

# Page: Core Architecture

# Core Architecture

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
- [docs/source/images/configurations.png](docs/source/images/configurations.png)
- [docs/source/images/marl_env_left.png](docs/source/images/marl_env_left.png)
- [docs/source/images/marl_env_middle.png](docs/source/images/marl_env_middle.png)
- [docs/source/images/marl_env_right.png](docs/source/images/marl_env_right.png)
- [docs/source/images/marllib_open.png](docs/source/images/marllib_open.png)
- [docs/source/images/pipeline.png](docs/source/images/pipeline.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/resources/benchmarks.rst](docs/source/resources/benchmarks.rst)

</details>



This page outlines the high-level architecture of MARLlib, explaining its main components and how they interact to facilitate multi-agent reinforcement learning. It provides a technical overview of MARLlib's design principles, workflow, and key architectural elements. For information about specific algorithms, see [Algorithms](#3), and for environment details, see [Environment System](#2.1).

## Overview

MARLlib is built on top of Ray and RLlib, extending their capabilities to support comprehensive multi-agent reinforcement learning (MARL). The library unifies diverse algorithm pipelines with agent-level distributed dataflow, allowing for the development, testing, and evaluation of MARL algorithms across various tasks and environments.

MARLlib's architecture enables:
- Support for all task modes (cooperative, collaborative, competitive, and mixed)
- Flexible parameter-sharing strategies
- Customizable model architectures
- Integration with a wide range of multi-agent environments

```mermaid
graph TD
    subgraph "MARLlib Core Architecture"
        User["User"] --> API["MARLlib API"]
        
        API --> EnvAPI["Environment API"]
        API --> AlgoAPI["Algorithm API"]
        API --> ModelAPI["Model API"]
        API --> TrainAPI["Training API"]
        
        EnvAPI --> EnvRegistry["Environment Registry"]
        AlgoAPI --> AlgoRegistry["Algorithm Registry"]
        ModelAPI --> ModelRegistry["Model Registry"]
        TrainAPI --> RayTune["Ray Tune Integration"]
        
        EnvRegistry --> EnvImpl["Environment Implementations"]
        AlgoRegistry --> ILAlgos["Independent Learning"]
        AlgoRegistry --> CCAlgos["Centralized Critic"]
        AlgoRegistry --> VDAlgos["Value Decomposition"]
        
        ModelRegistry --> MLPModels["MLP Models"]
        ModelRegistry --> RNNModels["RNN/LSTM Models"]
        
        subgraph "Core Library Flow"
            EnvAPI -.-> ModelAPI
            ModelAPI -.-> AlgoAPI
            AlgoAPI -.-> TrainAPI
        end
    end
```

Sources: [README.md:39-57](). [docs/source/handbook/intro.rst:8-27]()

## Core Components

MARLlib consists of four primary components that work together to provide a comprehensive MARL framework:

1. **Environment API**: Handles environment creation, observation and action spaces, and agent-environment interaction
2. **Algorithm API**: Manages different MARL algorithms and their configurations
3. **Model API**: Provides neural network architectures for policy and value functions
4. **Training API**: Integrates with Ray for distributed training and evaluation

```mermaid
graph TD
    subgraph "MARLlib API Flow"
        make_env["marl.make_env()"] --> env["Environment Object"]
        algos["marl.algos.algorithm()"] --> algo["Algorithm Object"]
        
        env --> build_model["marl.build_model()"]
        algo --> build_model
        user_pref["User Preferences"] --> build_model
        
        build_model --> model["Model Object"]
        
        env --> fit["algo.fit()"]
        model --> fit
        
        fit --> training["Training Process"]
        
        env --> render["algo.render()"]
        model --> render
    end
```

Sources: [README.md:44-56](), [docs/source/handbook/quick_start.rst:92-103]()

### Environment System

The Environment System in MARLlib provides a unified interface for interacting with diverse multi-agent environments. It supports different task modes, observation types, and agent-environment interaction patterns.

```mermaid
graph TD
    subgraph "Environment System"
        make_env["marl.make_env()"] --> EnvRegistry{"ENV_REGISTRY"}
        make_env --> CoopEnvRegistry{"COOP_ENV_REGISTRY"}
        
        EnvRegistry --> EnvClass["Environment Class"]
        CoopEnvRegistry --> CoopEnvClass["Cooperative Environment Class"]
        
        EnvClass --> PettingZoo["PettingZoo Integration"]
        EnvClass --> Gymnasium["Gymnasium Integration"]
        EnvClass --> CustomEnv["Custom Environment"]
        
        EnvClass --> Methods["Environment Methods"]
        Methods --> Reset["reset()"]
        Methods --> Step["step()"]
        Methods --> GetInfo["get_env_info()"]
        
        EnvClass --> EnvConfig["Environment Config"]
        EnvConfig --> MapName["Map Name"]
        EnvConfig --> PolicyMapping["Policy Mapping"]
    end
```

Sources: [docs/source/handbook/env.rst:8-220](), [README.md:183-188]()

### Algorithm Framework

MARLlib's algorithm framework categorizes MARL algorithms into three approaches: Independent Learning, Centralized Critic, and Value Decomposition. Each category has its own learning pipeline but shares common components for information processing and training.

```mermaid
graph LR
    subgraph "Algorithm Categories"
        MARL["MARL Algorithms"] --> IL["Independent Learning"]
        MARL --> CC["Centralized Critic"]
        MARL --> VD["Value Decomposition"]
        
        IL --> IL_Algos["IPPO, IA2C, IDDPG, IQL, etc."]
        CC --> CC_Algos["MAPPO, MADDPG, COMA, HAPPO, etc."]
        VD --> VD_Algos["QMIX, VDN, FACMAC, VDPPO, etc."]
    end
    
    subgraph "Implementation Flow"
        AlgoInit["Algorithm Initialization<br>(marl.algos.X)"] --> Config["Build Config"]
        Config --> PolicyCreate["Create Policies"]
        PolicyCreate --> PostProcess["Postprocessing"]
        PostProcess --> DataCollection["Data Collection"]
        DataCollection --> BatchLearning["Batch Learning"]
    end
```

Sources: [docs/source/handbook/architecture.rst:90-107](), [README.md:228-257]()

### Model Architecture

MARLlib provides customizable model architectures for different algorithm types, including MLP, GRU, and LSTM variants. The model architecture is automatically configured based on the environment's observation and action spaces.

```mermaid
graph TD
    subgraph "Model Architecture"
        build_model["marl.build_model()"] --> ModelType{"Algorithm Type"}
        
        ModelType -->|"Independent Learning"| IL_Models["IL Models"]
        ModelType -->|"Centralized Critic"| CC_Models["CC Models"]
        ModelType -->|"Value Decomposition"| VD_Models["VD Models"]
        
        IL_Models --> BaseMLP["BaseMLP"]
        IL_Models --> BaseRNN["BaseRNN"]
        
        CC_Models --> CCMLP["CentralizedCriticMLP"]
        CC_Models --> CCRNN["CentralizedCriticRNN"]
        
        VD_Models --> VDMLP["ValueDecompMLP"]
        VD_Models --> VDRNN["ValueDecompRNN"]
        
        BaseMLP & BaseRNN & CCMLP & CCRNN & VDMLP & VDRNN --> Encoder["Observation Encoder"]
    end
```

Sources: [README.md:273-279](), [docs/source/handbook/quick_start.rst:306-322]()

### Training Workflow

MARLlib leverages Ray's distributed training capabilities for efficient learning. The training workflow involves data collection, postprocessing, and policy updates across distributed workers.

```mermaid
sequenceDiagram
    participant User
    participant API as MARLlib API
    participant Env as Environment
    participant Algo as Algorithm
    participant Model as Model
    participant Ray as Ray Trainer
    
    User->>API: marl.make_env()
    API->>Env: Create environment
    User->>API: marl.algos.algorithm()
    API->>Algo: Initialize algorithm
    User->>API: marl.build_model()
    API->>Model: Build model
    
    User->>Algo: algo.fit(env, model, ...)
    Algo->>Ray: Initialize Ray
    Ray->>Env: Setup environment instances
    
    loop Training Iteration
        Ray->>Env: Collect experiences
        Env->>Ray: Return transitions
        Ray->>Algo: Process batch
        Algo->>Algo: Postprocessing
        Algo->>Model: Update policy
        Model->>Ray: Broadcast updated policy
    end
```

Sources: [docs/source/handbook/architecture.rst:57-82](), [README.md:290-295]()

## Key Design Elements

### Postprocessing Mechanism

Postprocessing is a crucial component of MARLlib's architecture, especially for algorithms using centralized training with decentralized execution (CTDE). There are two key postprocessing stages:

1. **Postprocessing Before Data Collection**: Enables information sharing among agents during learning. For centralized critic algorithms, agents share observations and actions, while for value decomposition algorithms, agents share their Q or V values.

2. **Postprocessing Before Batch Learning**: Handles off-policy algorithms like MADDPG and FACMAC, where data in the replay buffer needs to be updated with current model outputs before training.

```mermaid
graph TD
    subgraph "Postprocessing Workflow"
        Sample["Sample Data"] --> PostCol["Postprocessing Before Collection"]
        PostCol --> Storage["Data Storage"]
        Storage --> PostBatch["Postprocessing Before Batch Learning"]
        PostBatch --> Training["Training Loop"]
        
        subgraph "Information Sharing"
            CC["Centralized Critic<br>Algorithms"] --> ShareObs["Share Obs & Actions"]
            VD["Value Decomposition<br>Algorithms"] --> ShareValues["Share Q/V Values"]
        end
    end
```

Sources: [docs/source/handbook/architecture.rst:112-131]()

### Policy Mapping and Sharing

MARLlib provides flexible policy mapping and sharing strategies to accommodate different multi-agent learning scenarios. The policy mapping is implemented as a hierarchical dictionary that determines which agents share policies.

Policy sharing options:
- **All agents one policy**: All agents share a single policy
- **Group-based sharing**: Agents with similar roles share policies
- **One agent one policy**: Each agent has its own policy

```mermaid
graph TD
    subgraph "Policy Mapping System"
        PM["Policy Mapping"] --> Structure["Hierarchical Dictionary"]
        Structure --> ScenarioKey["Scenario Name"]
        ScenarioKey --> GroupInfo["Group Information"]
        
        GroupInfo --> TeamPrefix["team_prefix"]
        GroupInfo --> AllAgents["all_agents_one_policy"]
        GroupInfo --> OneAgent["one_agent_one_policy"]
        
        PM --> Usage["Used For"]
        Usage --> PolicyInit["Policy Initialization"]
        Usage --> DataAlloc["Data Allocation"]
        Usage --> TrainingGroups["Training Groups"]
    end
```

Sources: [docs/source/handbook/architecture.rst:157-175](), [README.md:289-295]()

## Algorithm Implementation Approaches

MARLlib implements three main approaches to multi-agent reinforcement learning:

### Independent Learning (IL)

In independent learning, each agent learns independently without sharing information with other agents. This approach is straightforward to implement but often results in sub-optimal performance in cooperative tasks.

Key characteristics:
- Each agent observes and acts independently
- No information sharing between agents during training
- Suitable for all task modes

Examples: IPPO, IA2C, IDDPG, IQL, IPG, ITRPO

### Centralized Critic (CC)

Centralized critic approaches utilize centralized information during training while keeping execution decentralized. Agents share their observations and actions with each other to compute a centralized critic value.

Key characteristics:
- Agents share observations and actions during training
- Critic has access to global information
- Decentralized execution at inference time
- Suitable for all task modes

Examples: MAPPO, MADDPG, COMA, MAA2C, MATRPO, HAPPO, HATRPO

### Value Decomposition (VD)

Value decomposition methods decompose a global value function into individual agent value functions. Agents share their value estimates which are combined using a mixing function.

Key characteristics:
- Agents share value estimates during training
- A mixing function combines individual values into a global value
- Typically requires a global state
- Primarily suited for cooperative tasks

Examples: QMIX, VDN, FACMAC, VDA2C, VDPPO

```mermaid
graph TD
    subgraph "Algorithm Implementation Approaches"
        MARL["MARLlib Algorithms"] --> IL["Independent Learning"]
        MARL --> CC["Centralized Critic"]
        MARL --> VD["Value Decomposition"]
        
        IL --> IL_Flow["Agent Observation → Policy → Action"]
        CC --> CC_Flow["1. Agent Observation → Policy → Action<br>2. Share Obs & Actions<br>3. Compute Centralized Critic"]
        VD --> VD_Flow["1. Agent Observation → Policy → Value<br>2. Share Values<br>3. Mix Values"]
        
        IL_Flow --> IL_Exec["Decentralized Execution"]
        CC_Flow --> CC_Exec["Decentralized Execution"]
        VD_Flow --> VD_Exec["Decentralized Execution"]
    end
```

Sources: [docs/source/handbook/architecture.rst:90-112](), [README.md:237-257]()

## Usage Flow

The general usage flow of MARLlib follows these steps:

1. **Environment Preparation**: Create an environment using `marl.make_env()`
2. **Algorithm Selection**: Initialize an algorithm with `marl.algos.algorithm()`
3. **Model Building**: Build a model with `marl.build_model()`
4. **Training**: Train the model with `algo.fit()`
5. **Evaluation/Rendering**: Evaluate or render the trained model with `algo.render()`

Here's a simple example:

```
from marllib import marl

# prepare env
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)

# initialize algorithm with appointed hyper-parameters
mappo = marl.algos.mappo(hyperparam_source='mpe')

# build agent model based on env + algorithms + user preference
model = marl.build_model(env, mappo, {"core_arch": "mlp", "encode_layer": "128-256"})

# start training
mappo.fit(env, model, stop={'timesteps_total': 1000000}, share_policy='group')
```

Sources: [README.md:41-57](), [docs/source/handbook/quick_start.rst:92-103]()

## Configuration System

MARLlib uses a hierarchical configuration system with three levels (in order of increasing precedence):

1. **File-based configuration**: Default settings in YAML files
2. **API-based configuration**: User-specified preferences in API calls
3. **Command-line arguments**: Arguments passed via command line

This system allows for flexible customization of environment settings, algorithm hyperparameters, model architecture, and training parameters.

| Configuration Level | Example | Precedence |
|--------------------|---------|------------|
| File-based | YAML files (e.g., mpe.yaml) | Lowest |
| API-based | `{"core_arch": "mlp", "encode_layer": "128-256"}` | Medium |
| Command-line | `--ray_args.local_mode --env_args.difficulty=6` | Highest |

Sources: [docs/source/handbook/quick_start.rst:67-86]()

## Summary

MARLlib's core architecture provides a flexible, modular framework for multi-agent reinforcement learning. By integrating with Ray and RLlib, it offers distributed training capabilities while adding MARL-specific features such as information sharing, value decomposition, and policy mapping.

The library supports three main algorithm approaches (Independent Learning, Centralized Critic, and Value Decomposition) and provides interfaces for a wide range of multi-agent environments. This design allows researchers and practitioners to experiment with different MARL algorithms across various tasks with minimal coding effort.

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreateCommand.sh](.devcontainer/postCreateCommand.sh)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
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
- [marllib.ipynb](marllib.ipynb)
- [requirements.txt](requirements.txt)

</details>



This document provides detailed instructions for installing MARLlib, a comprehensive multi-agent reinforcement learning library built on Ray and RLlib. It covers various installation methods including conda-based, PyPI, and Docker approaches, along with environment-specific installations. For information about the core architecture of MARLlib, see [Core Architecture](#1.2).

## Installation Methods Overview

```mermaid
graph TD
    subgraph "Installation Methods"
        A["MARLlib Installation"] --> B["Conda-based\nInstallation"]
        A --> C["PyPI\nInstallation"]
        A --> D["Docker-based\nInstallation"]
        A --> E["Google Colab\nInstallation"]
    end
    
    subgraph "Installation Components"
        F["Core Dependencies"] --> G["Ray & RLlib"]
        F --> H["PyTorch"]
        F --> I["Gym & PettingZoo"]
        
        J["Environments"] --> K["Built-in\nEnvironments"]
        J --> L["External\nEnvironments"]
        
        M["Patches"] --> N["RLlib Patches"]
    end
    
    B --> F
    B --> J
    B --> M
    
    C --> F
    
    D --> F
    D --> J
    D --> M
```

Sources: [README.md:110-154](), [docs/source/handbook/installation.rst:1-39]()

## Prerequisites

Before installing MARLlib, ensure your system meets the following requirements:

| Requirement | Description |
|-------------|-------------|
| Operating System | Linux (Ubuntu 18.04/20.04 recommended) |
| Python | 3.8 or 3.9 |
| Package Manager | pip (21.0+) and conda (recommended) |
| GPU Support (Optional) | CUDA compatible GPU for accelerated training |

**Note:** MARLlib is currently only compatible with Linux operating systems.

Sources: [README.md:112-113](), [docs/source/handbook/installation.rst:7-8]()

## Installation Methods

### 1. Conda-based Installation (Recommended)

This is the recommended installation method as it provides better dependency isolation and environment management.

#### 1.1 Create a Conda Environment

```bash
conda create -n marllib python=3.8
conda activate marllib
```

#### 1.2 Clone the Repository and Install Dependencies

```bash
git clone https://github.com/Replicable-MARL/MARLlib.git
cd MARLlib
pip install --upgrade pip
pip install -r requirements.txt
```

It's recommended to maintain the gym version at 0.20.0:

```bash
pip install gym==0.20.0
```

#### 1.3 Install Patches

Patches are required to fix bugs in RLlib:

```bash
cd /Path/To/MARLlib/marllib/patch
python add_patch.py -y
```

The `-y` flag automatically answers "yes" to all prompts.

Sources: [README.md:115-151](), [docs/source/handbook/installation.rst:10-30]()

### 2. PyPI Installation

For a quicker installation without cloning the repository:

```bash
pip install --upgrade pip
pip install marllib
```

Note that this may not include the latest features available in the GitHub repository.

Sources: [README.md:152-157]()

### 3. Docker-based Installation

MARLlib provides Docker support for containerized usage:

#### Using the Provided Dockerfile

```bash
cd /Path/To/MARLlib/docker
bash build.sh
```

This builds a Docker image named `marllib:1.0`.

#### Using DevContainer (for VS Code)

If you're using Visual Studio Code, you can use the provided DevContainer setup in the `.devcontainer` folder. You may need to customize arguments in `devcontainer.json` according to your hardware, for example, the `--shm-size` argument.

Sources: [README.md:159-162](), [docker/Dockerfile:1-14](), [.devcontainer/Dockerfile:1-22](), [.devcontainer/devcontainer.json:1-25]()

### 4. Google Colab Installation

For users who want to try MARLlib without local installation, Google Colab support is available:

```bash
# Install miniconda with Python 3.8
!wget -O mini.sh https://repo.anaconda.com/miniconda/Miniconda3-py38_4.8.2-Linux-x86_64.sh
!chmod +x mini.sh
!bash ./mini.sh -b -f -p /usr/local

# Install required packages
!/usr/local/bin/pip install protobuf==3.20.0 marllib==1.0.3 ray[rllib]==1.8 gym==0.20.0 numpy==1.22
```

Sources: [marllib.ipynb:1-142](), [README.md:366-367]()

## MARLlib Component Structure

```mermaid
graph TB
    subgraph "Installation Components"
        InstallDep["requirements.txt"] --> CoreLib["Ray (1.8.0)\nRLlib\nPyTorch (1.9.0)"]
        InstallDep --> EnvLib["Gym (0.20.0)\nPettingZoo (1.12.0)"]
        
        PatchSystem["add_patch.py"] --> RLlibFixes["RLlib Bug Fixes"]
        
        EnvInstall["Environment Installations"] --> EnvModules["Environment-specific\nModules"]
    end
    
    subgraph "MARLlib Code Structure"
        MARL["marllib.marl"] --> Algos["marl.algos"]
        MARL --> Models["marl.models"]
        MARL --> Envs["marllib.envs"]
        
        Algos --> AlgoImpl["MAPPO, QMIX, etc."]
        Models --> NNModels["MLP, RNN, etc."]
        Envs --> EnvWrappers["Environment Wrappers"]
        
        Patch["marllib.patch"] --> PatchImpl["Applied Patches"]
    end
    
    CoreLib --> MARL
    EnvLib --> Envs
    RLlibFixes --> Patch
    EnvModules --> EnvWrappers
```

Sources: [README.md:39-158](), [requirements.txt:1-17]()

## Installing External Environments

MARLlib supports numerous multi-agent environments. While MPE (Multi-Particle Environment) is included by default, others require separate installation.

Here's a quick reference for some popular environments:

| Environment | Installation Command | Description |
|-------------|----------------------|-------------|
| MPE | `pip install pettingzoo[mpe]` | Multi-particle environments with various cooperation/competition scenarios |
| SMAC | See [SMAC Installation](#smac) | StarCraft Multi-Agent Challenge for collaborative micromanagement |
| MAMuJoCo | See [MAMuJoCo Installation](#mamujoco) | Multi-Agent MuJoCo for continuous cooperative control |
| Google Research Football | See [GRF Installation](#football) | Football simulation environment for collaborative/competitive play |
| Hanabi | See [Hanabi Installation](#hanabi) | Cooperative card game with partial observability |
| MATE | `pip3 install git+https://github.com/XuehaiPan/mate.git#egg=mate` | Multi-Agent Tracking Environment with asymmetric teams |
| GoBigger | `conda install -c opendilab gobigger` | An agar-like game engine for AI development |

For complete installation instructions for each environment, refer to the [Environment Guide](https://marllib.readthedocs.io/en/latest/handbook/env.html).

Sources: [docs/source/handbook/env.html:1-1050](), [README.md:189-222]()

### SMAC Installation Example

```bash
bash install_sc2.sh
pip3 install numpy scipy pyyaml matplotlib
pip3 install imageio
pip3 install tensorboard-logger
pip3 install pygame
pip3 install jsonpickle==0.9.6
pip3 install setuptools
pip3 install sacred

git clone https://github.com/oxwhirl/smac.git
cd smac
pip install -e .
```

Sources: [docs/source/handbook/env.rst:59-79]()

## Verification

To verify your installation, run a simple test:

```python
from marllib import marl

# Create a simple environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread")

# Initialize an algorithm
mappo = marl.algos.mappo(hyperparam_source="test")

# Build a model
model = marl.build_model(env, mappo, {"core_arch": "mlp"})

# Run a short training session
mappo.fit(env, model, stop={'timesteps_total': 1000}, local_mode=True)
```

Sources: [README.md:41-57](), [marllib.ipynb:77-92]()

## Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Protobuf version conflicts | Install protobuf version 3.20.0: `pip install protobuf==3.20.0` |
| Gym version errors | Ensure you're using gym version 0.20.0: `pip install gym==0.20.0` |
| CUDA/GPU errors | Check CUDA compatibility with PyTorch version (1.9.0 recommended) |
| Memory errors in environments | Increase shared memory size in Docker: `--shm-size=16gb` |
| RLlib compatibility issues | Make sure to run the patch script: `python add_patch.py -y` |

Sources: [README.md:145-151](), [.devcontainer/postCreateCommand.sh:1-12]()

## Viewing Training Results

After training, you can view results using TensorBoard:

```bash
pip install tensorboard
tensorboard --logdir .
```

Sources: [README.md:329-341]()

## Next Steps

- For basic usage examples, see [Quick Start Guide](#1.1)
- For environment-specific details, see [Environment System](#2.1)
- For algorithm framework information, see [Algorithm Framework](#2.2)

---

# Page: Core Components

# Core Components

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
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)

</details>



This page provides an overview of the core components that make up the MARLlib framework - the essential building blocks that enable the library's multi-agent reinforcement learning capabilities. For more detailed information about specific environments, see [Environments](#4), and for algorithms, see [Algorithms](#3).

## System Architecture Overview

MARLlib is built on a modular architecture that separates concerns into distinct components while maintaining integration through well-defined interfaces. This design allows researchers to focus on specific aspects of MARL without worrying about the entire system.

```mermaid
graph TD
    User["User"] --> API["MARLlib API"]
    
    API --> EnvAPI["Environment API"]
    API --> AlgoAPI["Algorithm API"]
    API --> ModelAPI["Model API"]
    API --> TrainAPI["Training API"]
    
    EnvAPI --> make_env["marl.make_env()"]
    AlgoAPI --> algo_init["marl.algos.algorithm()"]
    ModelAPI --> build_model["marl.build_model()"]
    TrainAPI --> algo_fit["algorithm.fit()"]
    
    subgraph "Core Workflow"
        make_env --> algo_init
        algo_init --> build_model
        build_model --> algo_fit
    end
```

Sources:
- [marllib/marl/__init__.py:72-153]()
- [marllib/marl/__init__.py:156-224]()
- [marllib/marl/__init__.py:227-357]()

## Environment System

The Environment System provides a unified interface to various multi-agent environments, handling environment creation, configuration, and agent-environment interactions.

### Environment API

The main entry point is the `make_env()` function, which creates and configures environments:

```python
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)
```

This function loads environment configurations from YAML files, updates them with user-provided parameters, registers the environment with Ray, and returns an environment instance that follows a standardized interface.

### Environment Registry

MARLlib maintains two environment registries:
- `ENV_REGISTRY`: Standard multi-agent environments
- `COOP_ENV_REGISTRY`: Environments modified to provide global rewards (for cooperative tasks)

```mermaid
graph TD
    User["User"] --> MakeEnv["marl.make_env()"]
    
    MakeEnv --> EnvRegistry["Environment Registration"]
    EnvRegistry --> StdReg["ENV_REGISTRY"]
    EnvRegistry --> CoopReg["COOP_ENV_REGISTRY"]
    
    StdReg --> EnvClass["Environment Class"]
    CoopReg --> CoopEnvClass["Cooperative Environment Class"]
    
    EnvClass & CoopEnvClass --> EnvInterface["Environment Interface"]
    EnvInterface --> Reset["reset()"]
    EnvInterface --> Step["step(actions)"]
    EnvInterface --> GetInfo["get_env_info()"]
    
    MakeEnv --> EnvConfig["Environment Configuration"]
    EnvConfig --> YAMLConfig["YAML Config"]
    EnvConfig --> UserParams["User Parameters"]
    EnvConfig --> CmdLineArgs["Command-line Arguments"]
```

Sources:
- [marllib/marl/__init__.py:72-153]()
- [docs/source/handbook/env.rst:8-1050]()

## Algorithm Framework

The Algorithm Framework provides a variety of MARL algorithms categorized by their learning approach:

1. **Independent Learning (IL)**: Agents learn independently without considering other agents
2. **Centralized Critic (CC)**: Uses shared information during training while maintaining decentralized execution
3. **Value Decomposition (VD)**: Decomposes a global value function into individual components

### Algorithm Categories and Pipeline

```mermaid
graph TD
    AlgoManager["_AlgoManager"] --> AlgoCategories["Algorithm Categories"]
    
    AlgoCategories --> IL["Independent Learning (IL)"]
    AlgoCategories --> CC["Centralized Critic (CC)"]
    AlgoCategories --> VD["Value Decomposition (VD)"]
    
    IL --> ILAlgos["IL Algorithms"]
    ILAlgos --> IPPO["IPPO"]
    ILAlgos --> IA2C["IA2C"]
    ILAlgos --> IDDPG["IDDPG"]
    ILAlgos --> IQL["IQL"]
    
    CC --> CCAlgos["CC Algorithms"]
    CCAlgos --> MAPPO["MAPPO"]
    CCAlgos --> MADDPG["MADDPG"]
    CCAlgos --> COMA["COMA"]
    CCAlgos --> HAPPO["HAPPO"]
    
    VD --> VDAlgos["VD Algorithms"]
    VDAlgos --> QMIX["QMIX"]
    VDAlgos --> VDN["VDN"]
    VDAlgos --> FACMAC["FACMAC"]
    VDAlgos --> VDPPO["VDPPO"]
    
    IL --> RunIL["run_il.py"]
    CC --> RunCC["run_cc.py"]
    VD --> RunVD["run_vd.py"]
```

Each algorithm category has its own execution pipeline:
- Independent Learning: [marllib/marl/algos/run_il.py]()
- Centralized Critic: [marllib/marl/algos/run_cc.py]()
- Value Decomposition: [marllib/marl/algos/run_vd.py]()

These pipelines handle policy mapping, space checking, and integration with the Ray training framework.

### Algorithm Initialization and Configuration

Algorithms are initialized using the `marl.algos` interface:

```python
algorithm = marl.algos.mappo(hyperparam_source="mpe")
```

This loads hyperparameters from a specified source (environment-specific tuned values, common defaults, or test settings) and allows further customization through additional parameters.

Sources:
- [marllib/marl/__init__.py:227-357]()
- [marllib/marl/algos/run_il.py:36-157]()
- [marllib/marl/algos/run_cc.py:61-198]()
- [marllib/marl/algos/run_vd.py:38-212]()

## Model Architecture

The Model Architecture in MARLlib defines the neural network structures used by agents for learning and decision-making. Models are selected and configured based on the environment, algorithm, and user preferences.

### Model Building

Models are built using the `build_model()` function:

```python
model = marl.build_model(env, algorithm, {"core_arch": "mlp", "encode_layer": "128-256"})
```

This function selects the appropriate model class based on the algorithm type and configures it based on user preferences.

### Model Types

MARLlib supports different model types for each algorithm category:

```mermaid
graph TD
    BuildModel["marl.build_model()"] --> AlgoType{Algorithm Type}
    
    AlgoType -->|DDPG-based| DDPGModels["DDPG Models"]
    AlgoType -->|Joint Q-Learning| JointQModels["Joint Q Models"]
    AlgoType -->|Other| StandardModels["Standard Models"]
    
    DDPGModels --> DDPGSeriesModels["DDPGSeriesMLP / DDPGSeriesRNN"]
    JointQModels --> JointQModels["JointQMLP / JointQRNN"]
    
    StandardModels --> ModelCategory{Algorithm Category}
    
    ModelCategory -->|"IL"| ILModels["IL Models"]
    ModelCategory -->|"CC"| CCModels["CC Models"]
    ModelCategory -->|"VD"| VDModels["VD Models"]
    
    ILModels --> ILModelTypes["BaseMLP / BaseRNN"]
    CCModels --> CCModelTypes["CentralizedCriticMLP / CentralizedCriticRNN"]
    VDModels --> VDModelTypes["ValueDecompMLP / ValueDecompRNN"]
    
    DDPGSeriesModels & JointQModels & ILModelTypes & CCModelTypes & VDModelTypes --> Encoder["Observation Encoder"]
    Encoder --> FCEncoder["FC Encoder (1D)"]
    Encoder --> CNNEncoder["CNN Encoder (2D+)"]
```

The core architecture can be either MLP (Multi-Layer Perceptron) for memoryless policies or RNN (GRU/LSTM) for policies with memory. Observation encoders are automatically selected based on the observation space dimension.

### Model Components

Model components vary by algorithm type:

- **Independent Learning Models**: Policy networks that map observations to actions
- **Centralized Critic Models**: Policy networks + centralized critic networks that leverage shared information
- **Value Decomposition Models**: Policy networks + value networks + mixing networks that combine individual values

Sources:
- [marllib/marl/__init__.py:156-224]()
- [marllib/marl/algos/core/IL/ddpg.py:302-442]()
- [marllib/marl/algos/core/VD/facmac.py:86-131]()
- [marllib/marl/algos/core/CC/maddpg.py:247-298]()

## Training System

The Training System manages the training process, leveraging Ray for distributed execution and providing a unified interface across different algorithms.

### Training API

Training is initiated through the `algorithm.fit()` method:

```python
algorithm.fit(env, model, stop={"timesteps_total": 1000000}, share_policy="group")
```

This method combines environment, model, and algorithm configurations, then delegates to the appropriate execution pipeline based on the algorithm type.

### Ray Integration and Data Flow

MARLlib leverages Ray for distributed training, with the following components:

```mermaid
sequenceDiagram
    participant User
    participant AlgoFit as algorithm.fit()
    participant RayExec as Ray Execution Plan
    participant Workers
    participant Learner
    participant Environment
    
    User->>AlgoFit: Start training
    AlgoFit->>RayExec: Initialize execution plan
    RayExec->>Workers: Create workers
    
    loop Training Loop
        Workers->>Environment: Collect experiences
        Environment->>Workers: Return observations, rewards
        Workers->>Learner: Send experiences
        Learner->>Learner: Update models
        Learner->>Workers: Synchronize parameters
        Workers->>RayExec: Report metrics
        RayExec->>AlgoFit: Check stopping conditions
    end
    
    AlgoFit->>User: Return results
```

### Policy Sharing

MARLlib supports different policy sharing strategies:

- **all**: All agents share the same policy
- **group**: Agents within predefined groups share policies
- **individual**: Each agent has its own policy

The sharing strategy is configured through the `share_policy` parameter in the `fit()` method and affects how parameters are shared and updated during training.

Sources:
- [marllib/marl/__init__.py:287-334]()
- [marllib/marl/algos/run_il.py:36-157]()
- [marllib/marl/algos/run_cc.py:61-198]()
- [marllib/marl/algos/run_vd.py:38-212]()

## Configuration System

The Configuration System provides flexible configuration options at multiple levels with different priorities:

1. **File-based Configuration**: Default settings in YAML files
2. **API-based Configuration**: Settings provided through API parameters
3. **Command-line Arguments**: Settings provided through command-line arguments

Later configurations override earlier ones, allowing for fine-grained customization while maintaining sensible defaults.

```mermaid
graph TD
    ConfigSystem["Configuration System"] --> ConfigLevels["Configuration Levels"]
    ConfigLevels --> FileBased["File-based (Default)"]
    ConfigLevels --> APIBased["API-based (Override)"]
    ConfigLevels --> CommandLine["Command-line (Highest Priority)"]
    
    ConfigSystem --> ConfigCategories["Configuration Categories"]
    ConfigCategories --> EnvConfig["Environment Config"]
    ConfigCategories --> AlgoConfig["Algorithm Config"]
    ConfigCategories --> ModelConfig["Model Config"]
    ConfigCategories --> TrainConfig["Training Config"]
    
    EnvConfig --> EnvYAML["envs/base_env/config/*.yaml"]
    AlgoConfig --> AlgoYAML["algos/hyperparams/*/algorithm.yaml"]
    ModelConfig --> ModelYAML["models/configs/*.yaml"]
    TrainConfig --> RayYAML["ray/ray.yaml"]
```

Configuration files are structured by category:
- **Environment Configuration**: Controls environment creation and behavior
- **Algorithm Configuration**: Controls algorithm hyperparameters
- **Model Configuration**: Controls model architecture
- **Training Configuration**: Controls training process parameters

This multi-level, category-based approach allows researchers to customize any aspect of the system while maintaining integration between components.

Sources:
- [marllib/marl/__init__.py:43-69]()
- [marllib/marl/__init__.py:72-153]()
- [marllib/marl/__init__.py:244-286]()
- [docs/source/handbook/quick_start.rst:12-86]()

## Integration and Workflow

The integration of all components creates a coherent workflow from environment creation to model training:

```mermaid
graph LR
    subgraph "User API"
        MakeEnv["1. make_env()"]
        AlgoInit["2. algos.algorithm()"]
        BuildModel["3. build_model()"]
        AlgoFit["4. algorithm.fit()"]
    end
    
    subgraph "Internal Processing"
        EnvReg["Environment Registration"]
        AlgoConfig["Algorithm Configuration"]
        ModelSelect["Model Selection"]
        RayExec["Ray Execution"]
    end
    
    MakeEnv --> EnvReg
    AlgoInit --> AlgoConfig
    BuildModel --> ModelSelect
    AlgoFit --> RayExec
    
    EnvReg --> AlgoConfig
    AlgoConfig --> ModelSelect
    ModelSelect --> RayExec
```

The workflow follows these steps:

1. **Environment Creation**: Use `make_env()` to create and configure the environment
2. **Algorithm Initialization**: Use `marl.algos.algorithm()` to initialize the algorithm with appropriate hyperparameters
3. **Model Building**: Use `build_model()` to create the agent models based on environment and algorithm
4. **Training**: Use `algorithm.fit()` to start the training process with the desired configuration

This integrated workflow enables researchers to quickly set up and execute MARL experiments while maintaining flexibility to customize any component.

Sources:
- [marllib/marl/__init__.py:72-334]()
- [README.md:41-57]()
- [docs/source/handbook/quick_start.rst:92-104]()

## Summary

MARLlib's core components work together to provide a comprehensive framework for multi-agent reinforcement learning:

- The **Environment System** provides a unified interface to various multi-agent environments
- The **Algorithm Framework** offers algorithms categorized by their learning approach
- The **Model Architecture** defines neural network structures for different algorithm types
- The **Training System** manages distributed training through Ray integration
- The **Configuration System** enables flexible customization at multiple levels

This modular design allows researchers to focus on specific aspects while ensuring seamless integration between components, making MARLlib a powerful tool for MARL research and development.

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/CNAME](docs/CNAME)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



## Purpose and Scope

The Environment System in MARLlib provides a unified interface for various multi-agent reinforcement learning environments. It handles environment registration, initialization, interaction, and metadata retrieval. This system enables MARLlib to support numerous environments while presenting a consistent interface to the algorithm implementations.

This page covers the core components of the environment system, including the environment registry mechanism, the standard interface, environment configurations, and policy mapping. For information about specific supported environments, see [Supported Environments](#4.1).

## Environment System Architecture

The environment system in MARLlib is built around a registry pattern where environments are registered, instantiated, and wrapped to provide a consistent interface.

```mermaid
graph TD
    User["User"] -->|"Create Environment"| MakeEnv["marl.make_env()"]
    
    MakeEnv -->|"Is Cooperative?"| CoopCheck{"Cooperative?"}
    CoopCheck -->|"Yes"| CoopRegistry["COOP_ENV_REGISTRY"]
    CoopCheck -->|"No"| Registry["ENV_REGISTRY"]
    
    CoopRegistry -->|"Lookup"| CoopEnvClass["Cooperative Env Class"]
    Registry -->|"Lookup"| EnvClass["Standard Env Class"]
    
    CoopEnvClass -->|"Initialize"| CoopEnvInstance["Cooperative Environment"]
    EnvClass -->|"Initialize"| EnvInstance["Standard Environment"]
    
    CoopEnvInstance -->|"Implements"| EnvInterface["MultiAgentEnv Interface"]
    EnvInstance -->|"Implements"| EnvInterface
    
    EnvInterface -->|"reset()"| Reset["Initial Observations"]
    EnvInterface -->|"step(actions)"| Step["Next State, Rewards, Dones, Info"]
    EnvInterface -->|"get_env_info()"| Info["Environment Metadata"]
    
    EnvInterface -->|"Used by"| Algorithm["MARLlib Algorithm"]
```

Sources: [marllib/envs/base_env/__init__.py](). [marllib/envs/global_reward_env/__init__.py]()

## Environment Registry

MARLlib maintains two main registries for environments:

1. `ENV_REGISTRY`: Contains standard environment implementations
2. `COOP_ENV_REGISTRY`: Contains cooperative variants with global reward sharing

These registries are dictionaries that map environment names to their implementation classes:

```mermaid
classDiagram
    class ENV_REGISTRY {
        +mpe: RLlibMPE
        +gymnasium_mpe: RLlibMPE_Gymnasium
        +smac: RLlibSMAC
        +mamujoco: RLlibMAMujoco
        +football: RLlibGFootball
        +magent: RLlibMAgent
        +rware: RLlibRWARE
        +lbf: RLlibLBF
        +pommerman: RLlibPommerman
        +hanabi: RLlibHanabi
        +metadrive: RLlibMetaDrive
        +mate: RLlibMATE
        +gobigger: RLlibGoBigger
        +overcooked: RLlibOverCooked
        +voltage: RLlibVoltageControl
        +aircombat: RLlibCloseAirCombatEnv
        +hns: RLlibHideAndSeek
        +sisl: RLlibSISL
    }

    class COOP_ENV_REGISTRY {
        +mpe: RLlibMPE_FCOOP
        +gymnasium_mpe: RLlibMPE_Gymnasium_FCOOP
        +smac: RLlibSMAC_FCOOP
        +mamujoco: RLlibMAMujoco_FCOOP
        +football: RLlibGFootball_FCOOP
        +magent: RLlibMAgent_FCOOP
        +rware: RLlibRWARE_FCOOP
        +lbf: RLlibLBF_FCOOP
        +pommerman: RLlibPommerman_FCOOP
        +mate: RLlibMATE_FCOOP
        +gobigger: RLlibGoBigger_FCOOP
        +overcooked: RLlibOverCooked_FCOOP
        +voltage: RLlibVoltageControl_FCOOP
        +aircombat: RLlibCloseAirCombatEnv_FCOOP
        +sisl: RLlibSISL_FCOOP
    }
```

Sources: [marllib/envs/base_env/__init__.py:23-162](). [marllib/envs/global_reward_env/__init__.py:23-135]()

## Environment Interface

All environments in MARLlib implement a common interface through Ray's `MultiAgentEnv` class. This standardized interface ensures that different environments can be used interchangeably with all supported algorithms.

The key methods in this interface include:

```mermaid
classDiagram
    class MultiAgentEnv {
        +__init__(env_config)
        +reset() dict
        +step(action_dict) tuple
        +get_env_info() dict
        +close()
        +render() bool
    }
    
    MultiAgentEnv <|-- RLlibMPE
    MultiAgentEnv <|-- RLlibSMAC
    MultiAgentEnv <|-- RLlibMAMujoco
    MultiAgentEnv <|-- Other_Environments
    
    class RLlibMPE {
        +env
        +action_space
        +observation_space
        +agents
        +num_agents
        +env_config
        +reset() dict
        +step(action_dict) tuple
        +get_env_info() dict
        +close()
        +render() bool
    }
```

Let's examine the key methods:

1. **Initialization**: `__init__(env_config)` 
   - Takes an environment configuration dictionary
   - Sets up the underlying environment and wrappers
   - Defines observation and action spaces

2. **Reset**: `reset()`
   - Resets the environment to initial state
   - Returns a dictionary of initial observations for each agent
   - Format: `{agent_id: {"obs": observation_array}}`

3. **Step**: `step(action_dict)`
   - Takes a dictionary of actions keyed by agent ID
   - Returns a tuple of (observations, rewards, dones, info)
   - Format: `({agent_id: {"obs": observation_array}}, {agent_id: reward}, {"__all__": done_flag}, info)`

4. **Environment Info**: `get_env_info()`
   - Returns a dictionary containing:
     - Observation space
     - Action space
     - Number of agents
     - Episode limit
     - Policy mapping information

Sources: [marllib/envs/base_env/mpe.py:94-153](). [marllib/envs/base_env/gymnasium_mpe.py:95-154]()

## Standard vs. Cooperative Environments

MARLlib provides two variants of each environment:

1. **Standard Environments**: Agents receive individual rewards based on the original environment design
2. **Cooperative Environments**: Agents receive a shared global reward, calculated as the sum of all individual rewards divided by the number of agents

The key difference between standard and cooperative variants is in the `step()` method implementation:

**Standard Environment Step:**
```python
def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    rewards = {}
    obs = {}
    for key in action_dict.keys():
        rewards[key] = r[key]  # Individual reward
        obs[key] = {"obs": o[key]}
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

**Cooperative Environment Step:**
```python
def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    reward = 0
    for key in r.keys():
        reward += r[key]  # Sum all rewards
    rewards = {}
    obs = {}
    for key in action_dict.keys():
        rewards[key] = reward/self.num_agents  # Share equally
        obs[key] = {"obs": o[key]}
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

This difference enables training with fully cooperative objectives even when the underlying environment defines individual rewards.

Sources: [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py:28-48](). [marllib/envs/global_reward_env/sisl_fcoop.py:25-40]()

## Environment Configuration

Environments are configured using YAML files that specify parameters such as map name, episode length, and environment-specific settings. These configurations are loaded when creating an environment.

Example configuration for a Gymnasium MPE environment:

```yaml
env: gymnasium_mpe  # Environment identifier
env_args:
  map_name: "simple_adversary"  # Specific scenario/map
  continuous_actions: False     # Discrete actions
  max_cycles: 25                # Maximum episode length
mask_flag: False                # Whether to use action masking
global_state_flag: False        # Whether to use global state
opp_action_in_cc: True          # Include opponent actions in centralized critic
agent_level_batch_update: False # Agent-level batch updates
```

The configuration is passed to the environment's constructor and used to initialize the underlying environment with the appropriate parameters.

Sources: [marllib/envs/base_env/config/gymnasium_mpe.yaml:23-33](). [marllib/envs/base_env/config/sisl.yaml:23-32]()

## Policy Mapping

Policy mapping information defines how agents are organized into teams and how policies are assigned to agents. This information is crucial for algorithm configuration, especially in environments with heterogeneous agents or mixed cooperative-competitive settings.

Each environment includes a `policy_mapping_dict` that provides this information for each scenario:

```mermaid
graph TD
    PolicyMappingDict["policy_mapping_dict"] --> Scenario1["simple_spread"]
    PolicyMappingDict --> Scenario2["simple_adversary"]
    PolicyMappingDict --> Scenario3["simple_tag"]
    
    Scenario1 --> S1Desc["description: one team cooperate"]
    Scenario1 --> S1Teams["team_prefix: (agent_,)"]
    Scenario1 --> S1OnePolicy["all_agents_one_policy: True"]
    Scenario1 --> S1AgentPolicy["one_agent_one_policy: True"]
    
    Scenario2 --> S2Desc["description: one team attack, one team survive"]
    Scenario2 --> S2Teams["team_prefix: (adversary_, agent_)"]
    Scenario2 --> S2OnePolicy["all_agents_one_policy: False"]
    Scenario2 --> S2AgentPolicy["one_agent_one_policy: True"]
```

The policy mapping includes the following information:

- `description`: Brief scenario description
- `team_prefix`: Tuple indicating agent name prefixes for each team
- `all_agents_one_policy`: Whether all agents share a single policy network
- `one_agent_one_policy`: Whether each agent has its own policy network

This information helps MARLlib determine how to structure policy networks and train agents appropriately for each environment scenario.

Sources: [marllib/envs/base_env/mpe.py:42-91](). [marllib/envs/base_env/gymnasium_mpe.py:43-92](). [marllib/envs/base_env/sisl.py:35-54]()

## Environment Wrapper Structure

MARLlib uses environment wrappers to adapt different environment frameworks to its unified interface. Most environments in MARLlib are based on PettingZoo or Gymnasium.

```mermaid
graph TD
    MultiAgentEnv["Ray MultiAgentEnv"] -->|"Extended by"| RLlibEnvWrappers["MARLlib Environment Wrappers"]
    
    RLlibEnvWrappers -->|"Examples"| MPE["RLlibMPE"]
    RLlibEnvWrappers -->|"Examples"| SMAC["RLlibSMAC"]
    RLlibEnvWrappers -->|"Examples"| MAMuJoCo["RLlibMAMujoco"]
    
    MPE -->|"Wraps"| PettingZooParallel["PettingZoo Parallel Environment"]
    PettingZooParallel -->|"Pre-processed with"| SuperSuit["SuperSuit Wrappers"]
    SuperSuit -->|"pad_observations_v0"| PadObs["Padded Observations"]
    SuperSuit -->|"pad_action_space_v0"| PadAct["Padded Action Space"]
    
    PadObs -->|"Ensures"| ConsistentObs["Consistent Observation Dimensions"]
    PadAct -->|"Ensures"| ConsistentAct["Consistent Action Dimensions"]
```

The wrappers typically:

1. Initialize the underlying environment (e.g., PettingZoo)
2. Apply preprocessing using SuperSuit (for observation/action space padding)
3. Implement the MARLlib interface methods (`reset()`, `step()`, etc.)
4. Provide environment information through `get_env_info()`

This structure ensures that all environments, regardless of their original framework, present a consistent interface to the algorithms.

Sources: [marllib/envs/base_env/mpe.py:94-153](). [marllib/envs/base_env/sisl.py:57-113]()

## Creating Custom Environments

To add a new environment to MARLlib, developers need to:

1. Create an environment wrapper class that inherits from `MultiAgentEnv`
2. Implement the required interface methods
3. Register the environment in `ENV_REGISTRY` and optionally in `COOP_ENV_REGISTRY`
4. Create configuration files for the environment
5. Define policy mapping information

```mermaid
graph TD
    Start["Create Custom Environment"] -->|"Step 1"| EnvClass["Create Environment Class"]
    EnvClass -->|"Inherit from"| MultiAgentEnv["MultiAgentEnv"]
    
    EnvClass -->|"Implement"| Methods["Interface Methods"]
    Methods --> Reset["reset()"]
    Methods --> Step["step()"]
    Methods --> GetInfo["get_env_info()"]
    Methods --> Close["close()"]
    Methods --> Render["render()"]
    
    EnvClass -->|"Register in"| Registry["ENV_REGISTRY"]
    EnvClass -->|"Create cooperative variant"| CoopClass["Cooperative Environment Class"]
    CoopClass -->|"Register in"| CoopRegistry["COOP_ENV_REGISTRY"]
    
    EnvClass -->|"Create"| Config["Configuration YAML"]
    EnvClass -->|"Define"| PolicyMapping["Policy Mapping Dict"]
    
    Config --> Done["Environment Ready for Use"]
    PolicyMapping --> Done
```

This process is documented in the contributor guidelines, which encourage adding new tasks (environments) to enhance MARLlib's capabilities.

Sources: [CONTRIBUTING.md:15-17](). [ROADMAP.md:13-21]()

## Supported Environments

MARLlib currently supports a wide range of multi-agent environments:

| Environment | Description | Type |
|-------------|-------------|------|
| MPE | Multi-Particle Environment | Cooperative/Competitive |
| Gymnasium MPE | MPE with Gymnasium API | Cooperative/Competitive |
| SMAC | StarCraft Multi-Agent Challenge | Cooperative |
| MAMuJoCo | Multi-Agent MuJoCo | Cooperative |
| Gymnasium MAMuJoCo | MAMuJoCo with Gymnasium API | Cooperative |
| GFootball | Google Research Football | Cooperative/Competitive |
| MAgent | Many-agent reinforcement learning | Cooperative/Competitive |
| RWARE | Multi-agent Warehouse | Cooperative |
| LBF | Level-Based Foraging | Cooperative |
| Pommerman | Bomber game | Cooperative/Competitive |
| Hanabi | Cooperative card game | Cooperative |
| MetaDrive | Driving simulator | Cooperative/Competitive |
| MATE | Multi-agent tracking | Cooperative/Competitive |
| GoBigger | Cell growth competition | Cooperative/Competitive |
| OverCooked | Collaborative cooking | Cooperative |
| Voltage Control | Power system control | Cooperative |
| AirCombat | Close air combat simulation | Cooperative/Competitive |
| HideAndSeek | Hide and seek game | Cooperative/Competitive |
| SISL | Social Intelligence Simulation | Cooperative |

MARLlib continues to expand its environment support, with new environments regularly added to the roadmap.

Sources: [marllib/envs/base_env/__init__.py:23-162](). [ROADMAP.md:13-21]()

---

# Page: Algorithm Framework

# Algorithm Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)
- [marllib/marl/algos/scripts/coma.py](marllib/marl/algos/scripts/coma.py)
- [marllib/marl/algos/scripts/facmac.py](marllib/marl/algos/scripts/facmac.py)
- [marllib/marl/algos/scripts/happo.py](marllib/marl/algos/scripts/happo.py)
- [marllib/marl/algos/scripts/hatrpo.py](marllib/marl/algos/scripts/hatrpo.py)
- [marllib/marl/algos/scripts/maa2c.py](marllib/marl/algos/scripts/maa2c.py)
- [marllib/marl/algos/scripts/maddpg.py](marllib/marl/algos/scripts/maddpg.py)
- [marllib/marl/algos/scripts/mappo.py](marllib/marl/algos/scripts/mappo.py)
- [marllib/marl/algos/scripts/matrpo.py](marllib/marl/algos/scripts/matrpo.py)
- [marllib/marl/algos/scripts/vda2c.py](marllib/marl/algos/scripts/vda2c.py)
- [marllib/marl/algos/scripts/vdn_qmix_iql.py](marllib/marl/algos/scripts/vdn_qmix_iql.py)
- [marllib/marl/algos/scripts/vdppo.py](marllib/marl/algos/scripts/vdppo.py)

</details>



The Algorithm Framework in MARLlib provides a structured system for implementing multi-agent reinforcement learning (MARL) algorithms. This framework organizes algorithms into distinct categories, manages algorithm configurations, and coordinates the execution of training processes. This page explains the algorithm framework architecture, workflow, and implementation details.

For information about specific algorithm implementations, see [Algorithms](#3). For details on model architecture, see [Model Architecture](#2.3).

## Algorithm Taxonomy

MARLlib organizes MARL algorithms into three primary categories based on their learning approach:

```mermaid
graph TD
    subgraph "Algorithm Taxonomy"
        MARL["MARL Algorithms"] --> IL["Independent Learning (IL)"]
        MARL --> CC["Centralized Critic (CC)"]
        MARL --> VD["Value Decomposition (VD)"]
        
        IL --> IL1["IPPO"]
        IL --> IL2["IA2C"]
        IL --> IL3["IDDPG"]
        IL --> IL4["IQL"]
        IL --> IL5["ITRPO"]
        
        CC --> CC1["MAPPO"]
        CC --> CC2["MADDPG"]
        CC --> CC3["MAA2C"]
        CC --> CC4["COMA"]
        CC --> CC5["HAPPO"]
        CC --> CC6["MATRPO"]
        CC --> CC7["HATRPO"]
        
        VD --> VD1["VDPPO"]
        VD --> VD2["FACMAC"]
        VD --> VD3["VDA2C"]
        VD --> VD4["VDN"]
        VD --> VD5["QMIX"]
    end
```

Sources: [docs/source/algorithm/ppo_family.rst:1-509]()), [docs/source/algorithm/ddpg_family.rst:1-511]()), [docs/source/algorithm/a2c_family.rst:1-590]()), [docs/source/algorithm/jointQ_family.rst:1-473]()), [docs/source/algorithm/trpo_family.rst:1-448]())

### Independent Learning (IL)

Independent Learning algorithms treat each agent as a separate learner without sharing information between agents during training. Each agent makes decisions based solely on its own observations.

**Characteristics:**
- No information sharing between agents (except optional knowledge sharing)
- Simple implementation and good baseline performance
- Applicable to all task modes (cooperative, collaborative, competitive, mixed)

**Algorithms:**
- IPPO (Independent Proximal Policy Optimization)
- IA2C (Independent Advanced Actor-Critic)
- IDDPG (Independent Deep Deterministic Policy Gradient)
- IQL (Independent Q-Learning)
- ITRPO (Independent Trust Region Policy Optimization)

Sources: [marllib/marl/algos/run_il.py:1-158]()), [docs/source/algorithm/ppo_family.rst:76-202]()), [docs/source/algorithm/a2c_family.rst:64-182]()), [docs/source/algorithm/ddpg_family.rst:61-202]()), [docs/source/algorithm/jointQ_family.rst:77-181]()), [docs/source/algorithm/trpo_family.rst:86-231]())

### Centralized Critic (CC)

Centralized Critic algorithms utilize a centralized critic for value estimation while maintaining decentralized policies for execution. These algorithms share information across agents during training but execute policies individually during deployment.

**Characteristics:**
- Centralized training with decentralized execution (CTDE)
- Information sharing between agents during training
- Applicable to various task modes depending on the specific algorithm

**Algorithms:**
- MAPPO (Multi-Agent Proximal Policy Optimization)
- MADDPG (Multi-Agent Deep Deterministic Policy Gradient)
- MAA2C (Multi-Agent Advanced Actor-Critic)
- COMA (Counterfactual Multi-Agent Policy Gradients)
- HAPPO (Heterogeneous-Agent Proximal Policy Optimization)
- MATRPO (Multi-Agent Trust Region Policy Optimization)
- HATRPO (Heterogeneous-Agent Trust Region Policy Optimization)

Sources: [marllib/marl/algos/run_cc.py:1-200]()), [docs/source/algorithm/ppo_family.rst:222-509]()), [docs/source/algorithm/ddpg_family.rst:214-346]()), [docs/source/algorithm/a2c_family.rst:186-368]()), [docs/source/algorithm/trpo_family.rst:234-448]())

### Value Decomposition (VD)

Value Decomposition algorithms decompose a global value function into individual agent value functions, enabling more effective credit assignment in cooperative settings.

**Characteristics:**
- Decomposition of team reward into individual contributions
- Primarily designed for cooperative and collaborative tasks
- Utilizes a mixer network to combine individual value functions

**Algorithms:**
- VDPPO (Value Decomposition Proximal Policy Optimization)
- FACMAC (Factored Multi-Agent Centralised Policy Gradients)
- VDA2C (Value Decomposition Advanced Actor-Critic)
- VDN (Value Decomposition Network)
- QMIX (Monotonic Value Function Factorisation)

Sources: [marllib/marl/algos/run_vd.py:1-214]()), [docs/source/algorithm/ppo_family.rst:364-509]()), [docs/source/algorithm/ddpg_family.rst:352-502]()), [docs/source/algorithm/a2c_family.rst:447-577]()), [docs/source/algorithm/jointQ_family.rst:187-464]())

## Framework Architecture

The Algorithm Framework consists of several key components that work together to manage and execute MARL algorithms:

```mermaid
classDiagram
    class _AlgoManager {
        +register_algo(algo_name, style, script)
    }
    
    class _Algo {
        +name: str
        +algo_type: str
        +algo_parameters: dict
        +__call__(hyperparam_source, **algo_params)
        +fit(env, model, stop, **running_params)
        +render(env, model, stop, **running_params)
    }
    
    class AlgorithmRunners {
        +run_il(exp_info, env, model, stop)
        +run_cc(exp_info, env, model, stop)
        +run_vd(exp_info, env, model, stop)
    }
    
    class POlICY_REGISTRY {
        +algo_name: function
    }
    
    _AlgoManager --> _Algo : creates instances
    _Algo --> AlgorithmRunners : calls appropriate runner
    _AlgoManager --> POlICY_REGISTRY : references
    AlgorithmRunners --> POlICY_REGISTRY : executes
```

Sources: [marllib/marl/__init__.py:227-358]()), [marllib/marl/algos/run_il.py:36-158]()), [marllib/marl/algos/run_cc.py:61-199]()), [marllib/marl/algos/run_vd.py:38-213]())

### Key Classes and Functions

1. **_AlgoManager**: Manages the registration and access to algorithm implementations
   - Creates `_Algo` instances for each registered algorithm
   - Provides access to algorithms through a standardized interface

2. **_Algo**: Represents an individual algorithm implementation
   - Contains algorithm name, type, and parameters
   - Provides methods to configure and execute the algorithm
   - Routes execution to the appropriate runner based on algorithm type

3. **Algorithm Runners**: Execute specific algorithm types
   - `run_il`: Executes Independent Learning algorithms
   - `run_cc`: Executes Centralized Critic algorithms
   - `run_vd`: Executes Value Decomposition algorithms
   
4. **POlICY_REGISTRY**: Maps algorithm names to their implementation functions

Sources: [marllib/marl/__init__.py:227-358]()), [marllib/marl/algos/scripts/happo.py:38-149]()), [marllib/marl/algos/scripts/maddpg.py:36-113]()), [marllib/marl/algos/scripts/facmac.py:36-113]())

## Algorithm Execution Flow

The execution flow from algorithm selection to training follows a consistent pattern across all algorithm types:

```mermaid
sequenceDiagram
    participant User
    participant AlgoManager as _AlgoManager
    participant Algo as _Algo
    participant Runner as Algorithm Runner
    participant Trainer as Algorithm Trainer
    
    User->>AlgoManager: Select algorithm (e.g., algos.mappo)
    User->>Algo: Configure algorithm (hyperparam_source, **params)
    User->>Algo: fit(env, model, stop)
    Algo->>Runner: run_cc/run_il/run_vd(exp_info, env, model, stop)
    Runner->>Runner: Setup environment
    Runner->>Runner: Configure policy sharing
    Runner->>Runner: Build run configuration
    Runner->>Trainer: Initialize trainer with config
    Runner->>Trainer: tune.run(Trainer, config)
    Trainer->>Trainer: Training loop execution
    Trainer-->>User: Return results
```

Sources: [marllib/marl/__init__.py:244-318]()), [marllib/marl/algos/run_cc.py:61-199]()), [marllib/marl/algos/run_il.py:36-158]()), [marllib/marl/algos/run_vd.py:38-213]())

### Workflow Steps

1. **Algorithm Selection**: User selects an algorithm from the `algos` manager (e.g., `algos.mappo`)

2. **Algorithm Configuration**: User configures the algorithm with hyperparameters, either using predefined profiles or custom parameters:
   ```python
   algorithm = algos.mappo("common", **custom_params)
   ```

3. **Training Execution**: The user calls `fit()` with the environment, model, and stopping criteria:
   ```python
   results = algorithm.fit(env, model, stop={"training_iteration": 100})
   ```

4. **Runner Execution**: Based on algorithm type (IL, CC, VD), the appropriate runner is called:
   - Processes environment information
   - Configures policy sharing
   - Builds the training configuration
   
5. **Trainer Initialization**: The specific algorithm trainer is initialized with the configuration

6. **Training Loop**: Ray's tune system executes the training loop, managing distributed training if configured

Sources: [marllib/marl/__init__.py:287-317]()), [marllib/marl/algos/scripts/mappo.py:36-126]()), [marllib/marl/algos/scripts/happo.py:38-149]()), [marllib/marl/algos/scripts/facmac.py:36-113]())

## Policy Sharing Mechanisms

MARLlib supports flexible policy sharing configurations, allowing different degrees of parameter sharing across agents:

```mermaid
graph TD
    subgraph "Policy Sharing Options"
        PS["Policy Sharing"] --> All["all: Single policy for all agents"]
        PS --> Group["group: One policy per agent group"]
        PS --> Individual["individual: Separate policy per agent"]
    end
    
    subgraph "Implementation"
        ConfigCheck["Check policy mapping info"] --> SharingCheck{"Check sharing compatibility"}
        SharingCheck -- "all" --> AllConfig["Set single shared policy"]
        SharingCheck -- "group" --> GroupCheck{"Single or multiple groups?"}
        GroupCheck -- "Single group" --> AllConfig
        GroupCheck -- "Multiple groups" --> GroupConfig["Set policy per group"]
        SharingCheck -- "individual" --> IndividualConfig["Set policy per agent"]
        
        AllConfig --> PMF["Create policy_mapping_fn"]
        GroupConfig --> PMF
        IndividualConfig --> PMF
    end
```

Sources: [marllib/marl/algos/run_cc.py:96-159]()), [marllib/marl/algos/run_il.py:77-118]()), [marllib/marl/algos/run_vd.py:83-173]())

### Policy Sharing Options

1. **All** (`"all"`): A single policy is shared across all agents
   - Efficient for homogeneous agents
   - Reduces training time and memory usage
   - Requires all agents to have the same observation and action spaces

2. **Group** (`"group"`): Policies are shared within agent groups
   - Suitable for teams with different agent types
   - Each group can have a tailored policy
   - Groups are defined based on agent prefixes

3. **Individual** (`"individual"`): Each agent has its own policy
   - Maximum flexibility for heterogeneous agents
   - Higher computational cost
   - Required for some algorithms (e.g., HAPPO, HATRPO)

The policy sharing configuration is determined by:
- The `share_policy` parameter in the experiment configuration
- The environment's `policy_mapping_info` which defines compatibility
- The specific algorithm requirements (some algorithms enforce certain sharing modes)

Sources: [marllib/marl/algos/run_cc.py:96-159]()), [marllib/marl/algos/run_il.py:77-118]()), [marllib/marl/algos/run_vd.py:83-173]())

## Algorithm Configuration

Algorithms in MARLlib are configured through a hierarchical hyperparameter system:

```mermaid
graph TD
    subgraph "Configuration Hierarchy"
        HyperparamSources["Hyperparameter Sources"] --> Common["Common configs: general settings"]
        HyperparamSources --> EnvSpecific["Environment-specific configs: tuned settings"]
        HyperparamSources --> Test["Test configs: for debugging"]
        
        Config["Algorithm Configuration"] --> AlgoParams["Algorithm Parameters"]
        Config --> EnvParams["Environment Parameters"]
        Config --> RunParams["Runtime Parameters"]
        
        Common --> Config
        EnvSpecific --> Config
        Test --> Config
        UserParams["User-provided parameters"] --> Config
        CmdLine["Command line arguments"] --> Config
    end
```

Sources: [marllib/marl/__init__.py:244-285]()), [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml:1-41]()), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml:1-41]()), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml:1-41]())

### Configuration Files

Algorithm configurations are stored in YAML files organized by:

1. **Common configurations**: Base settings for each algorithm
   - Located at `marl/algos/hyperparams/common/{algorithm}.yaml`
   
2. **Environment-specific configurations**: Tuned for particular environments
   - Located at `marl/algos/hyperparams/finetuned/{environment}/{algorithm}.yaml`
   
3. **Test configurations**: Used for testing and debugging
   - Located at `marl/algos/hyperparams/test/{algorithm}.yaml`

Example of a configuration file for HAPPO:

```yaml
# HAPPO parameters
algo_args:
  use_gae: True
  gamma: 0.99
  lambda: 1.0
  batch_episode: 128
  kl_coeff: 0.2
  num_sgd_iter: 10
  grad_clip: 10
  clip_param: 0.3
  critic_lr: 0.0005
  vf_loss_coeff: 1.0
  lr: 0.0000005
  gain: 0.01
  entropy_coeff: 0.01
  vf_clip_param: 10.0
  min_lr_schedule: 1e-11
  batch_mode: "complete_episodes"
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml:1-41]()), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml:1-41]()), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml:1-41]())

### Configuration Selection and Merging

When initializing an algorithm, configuration happens through these steps:

1. Load the specified base configuration (common, environment-specific, or test)
2. Update with algorithm-specific parameters passed by the user
3. Update with command-line arguments prefixed with `--algo_args`
4. Merge with environment and model configurations

This creates a complete configuration dictionary used to initialize the algorithm trainer.

Sources: [marllib/marl/__init__.py:244-285]()), [marllib/marl/algos/run_cc.py:165-188]()), [marllib/marl/algos/run_il.py:124-147]()), [marllib/marl/algos/run_vd.py:179-202]())

## Integration with Ray RLlib

MARLlib's Algorithm Framework integrates with Ray RLlib to leverage its distributed training capabilities:

```mermaid
graph TD
    subgraph "RLlib Integration"
        Algorithm["MARLlib Algorithm"] --> Runner["Algorithm Runner"]
        Runner --> Config["Build Configuration"]
        Config --> RayTune["Ray Tune"]
        RayTune --> CustomTrainer["Custom Algorithm Trainer"]
        CustomTrainer --> TrainingLoop["Distributed Training Loop"]
        TrainingLoop --> Results["Training Results"]
    end
```

Sources: [marllib/marl/algos/scripts/happo.py:38-149]()), [marllib/marl/algos/scripts/mappo.py:36-126]()), [marllib/marl/algos/scripts/maddpg.py:36-113]())

### Key Integration Points

1. **Custom Trainers**: Each algorithm has a custom trainer class derived from RLlib's trainers:
   - Implements algorithm-specific training logic
   - Handles data collection, postprocessing, and model updates
   - Example: `MAPPOTrainer`, `HAPPOTrainer`, `MADDPGTrainer`

2. **Ray Tune Integration**: Algorithm execution is managed by Ray Tune:
   - Provides distributed training capabilities
   - Handles checkpointing and restoring
   - Manages performance metrics and logging

3. **Configuration Mapping**: MARLlib configurations are translated to RLlib configurations:
   - Converts policy sharing settings to RLlib multi-agent configurations
   - Maps algorithm hyperparameters to RLlib parameters
   - Configures training batch sizes, learning rates, etc.

Sources: [marllib/marl/algos/scripts/happo.py:38-149]()), [marllib/marl/algos/scripts/maddpg.py:36-113]()), [marllib/marl/algos/scripts/facmac.py:36-113]())

## Summary

The Algorithm Framework in MARLlib provides a structured and extensible system for implementing and executing multi-agent reinforcement learning algorithms. It organizes algorithms into three main categories (Independent Learning, Centralized Critic, and Value Decomposition), manages algorithm configuration through a hierarchical parameter system, and integrates with Ray RLlib for distributed training.

Key components of the framework include:
- Algorithm taxonomy and organization
- Policy sharing mechanisms
- Configuration management
- Ray RLlib integration
- Training execution flow

This framework enables users to easily select, configure, and execute a wide range of MARL algorithms with different learning approaches, making it a powerful tool for multi-agent reinforcement learning research and applications.

Sources: [marllib/marl/__init__.py:227-358]()), [marllib/marl/algos/run_il.py:36-158]()), [marllib/marl/algos/run_cc.py:61-199]()), [marllib/marl/algos/run_vd.py:38-213]())

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marllib/marl/algos/core/VD/iql_vdn_qmix.py](marllib/marl/algos/core/VD/iql_vdn_qmix.py)
- [marllib/marl/algos/scripts/__init__.py](marllib/marl/algos/scripts/__init__.py)
- [marllib/marl/algos/utils/centralized_critic.py](marllib/marl/algos/utils/centralized_critic.py)
- [marllib/marl/models/zoo/encoder/base_encoder.py](marllib/marl/models/zoo/encoder/base_encoder.py)
- [marllib/marl/models/zoo/encoder/cc_encoder.py](marllib/marl/models/zoo/encoder/cc_encoder.py)
- [marllib/marl/models/zoo/mlp/base_mlp.py](marllib/marl/models/zoo/mlp/base_mlp.py)
- [marllib/marl/models/zoo/mlp/cc_mlp.py](marllib/marl/models/zoo/mlp/cc_mlp.py)
- [marllib/marl/models/zoo/mlp/ddpg_mlp.py](marllib/marl/models/zoo/mlp/ddpg_mlp.py)
- [marllib/marl/models/zoo/mlp/jointQ_mlp.py](marllib/marl/models/zoo/mlp/jointQ_mlp.py)
- [marllib/marl/models/zoo/mlp/vd_mlp.py](marllib/marl/models/zoo/mlp/vd_mlp.py)
- [marllib/marl/models/zoo/rnn/base_rnn.py](marllib/marl/models/zoo/rnn/base_rnn.py)
- [marllib/marl/models/zoo/rnn/cc_rnn.py](marllib/marl/models/zoo/rnn/cc_rnn.py)
- [marllib/marl/models/zoo/rnn/ddpg_rnn.py](marllib/marl/models/zoo/rnn/ddpg_rnn.py)
- [marllib/marl/models/zoo/rnn/jointQ_rnn.py](marllib/marl/models/zoo/rnn/jointQ_rnn.py)
- [marllib/marl/models/zoo/rnn/vd_rnn.py](marllib/marl/models/zoo/rnn/vd_rnn.py)

</details>



This page documents the neural network architectures implemented in MARLlib. It explains the model hierarchy, core components, and how different models support various multi-agent reinforcement learning algorithms. For training and execution details, see [Training & Execution](#2.4).

## Model Hierarchy

MARLlib organizes its models in a hierarchical structure based on:
1. Algorithm category (Independent Learning, Centralized Critic, Value Decomposition)
2. Network architecture (MLP or RNN)
3. Specialized purposes (Policy networks, Q-networks, Mixers)

```mermaid
graph TD
    subgraph "Model Taxonomy"
        Root["MARLlib Models"] --> IL["Independent Learning Models"]
        Root --> CC["Centralized Critic Models"]
        Root --> VD["Value Decomposition Models"]
        Root --> DDPG["DDPG-Series Models"]
        Root --> JointQ["Joint Q Models"]
        
        IL --> |"MLP"| BaseMLP["BaseMLP"]
        IL --> |"RNN"| BaseRNN["BaseRNN"]
        
        CC --> |"MLP"| CCMLP["CentralizedCriticMLP"]
        CC --> |"RNN"| CCRNN["CentralizedCriticRNN"]
        
        VD --> |"MLP"| VDMLP["ValueDecompMLP"]
        VD --> |"RNN"| VDRNN["ValueDecompRNN"]
        
        DDPG --> |"MLP"| DDPGMLP["DDPGSeriesMLP"]
        DDPG --> |"RNN"| DDPGRNN["DDPGSeriesRNN"]
        
        JointQ --> |"MLP"| JQMLP["JointQMLP"]
        JointQ --> |"RNN"| JQRNN["JointQRNN"]
    end
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py](), [marllib/marl/models/zoo/rnn/base_rnn.py](), [marllib/marl/models/zoo/mlp/cc_mlp.py](), [marllib/marl/models/zoo/rnn/cc_rnn.py](), [marllib/marl/models/zoo/mlp/vd_mlp.py](), [marllib/marl/models/zoo/rnn/vd_rnn.py](), [marllib/marl/models/zoo/mlp/ddpg_mlp.py](), [marllib/marl/models/zoo/rnn/ddpg_rnn.py](), [marllib/marl/models/zoo/mlp/jointQ_mlp.py](), [marllib/marl/models/zoo/rnn/jointQ_rnn.py]()

## Core Components

All models in MARLlib are built from reusable components:

```mermaid
graph TD
    subgraph "Model Components"
        Encoder["Encoders"] --> BaseEncoder["BaseEncoder"]
        Encoder --> CCEncoder["CentralizedEncoder"]
        
        Policy["Policy Networks"] --> PolicyBranch["Policy Branch"]
        Value["Value Networks"] --> ValueBranch["Value Branch"]
        
        Core["Recurrent Cores"] --> GRU["GRU"]
        Core --> LSTM["LSTM"]
        
        Mixer["Mixers"] --> QMixer["QMixer"]
        Mixer --> VDNMixer["VDNMixer"]
    end
```

Sources: [marllib/marl/models/zoo/encoder/base_encoder.py](), [marllib/marl/models/zoo/encoder/cc_encoder.py]()

### Encoders

Encoders process raw observations into latent representations. MARLlib provides two types of encoders:

1. **BaseEncoder**: Processes individual agent observations
2. **CentralizedEncoder**: Processes centralized information (global state or combined observations from all agents)

Both encoders support fully-connected and convolutional architectures.

```mermaid
graph TD
    subgraph "Encoder Architecture"
        Input["Agent Observation"] --> BaseEncoder["BaseEncoder"]
        BaseEncoder --> FC["Fully Connected Layers"]
        BaseEncoder --> Conv["Convolutional Layers"]
        FC & Conv --> EncoderOutput["Encoded Features"]
        
        GlobalState["Global State"] --> CCEncoder["CentralizedEncoder"]
        AllAgentObs["All Agent Observations"] --> CCEncoder
        CCEncoder --> CCEncoderOutput["Centralized Features"]
    end
```

Sources: [marllib/marl/models/zoo/encoder/base_encoder.py:30-109](), [marllib/marl/models/zoo/encoder/cc_encoder.py:30-116]()

### Base Models

All models extend from either BaseMLP or BaseRNN, which implement the core functionality:

#### BaseMLP

The BaseMLP provides basic MLP network functionality:
- Observation encoding
- Policy (actor) branch
- Value function (critic) branch

```python
# Core components of BaseMLP
self.p_encoder = BaseEncoder(model_config, self.full_obs_space)
self.vf_encoder = BaseEncoder(model_config, self.full_obs_space)
self.p_branch = SlimFC(in_size=self.p_encoder.output_dim, out_size=num_outputs)
self.vf_branch = SlimFC(in_size=self.vf_encoder.output_dim, out_size=1)
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py:36-125]()

#### BaseRNN

The BaseRNN adds recurrent network capabilities to handle sequential data:
- GRU or LSTM cores for temporal information processing
- Maintains hidden states across time steps

```python
# Core components of BaseRNN
self.p_encoder = BaseEncoder(model_config, self.full_obs_space)
self.vf_encoder = BaseEncoder(model_config, self.full_obs_space)
self.rnn = nn.GRU(self.p_encoder.output_dim, self.hidden_state_size, batch_first=True)
# or
self.rnn = nn.LSTM(self.p_encoder.output_dim, self.hidden_state_size, batch_first=True)
self.p_branch = SlimFC(in_size=self.hidden_state_size, out_size=num_outputs)
self.vf_branch = SlimFC(in_size=self.vf_encoder.output_dim, out_size=1)
```

Sources: [marllib/marl/models/zoo/rnn/base_rnn.py:40-186]()

## Algorithm-Specific Models

MARLlib provides specialized model architectures for different algorithm categories.

### Independent Learning Models

Independent learning models treat each agent as a separate entity with its own policy and value function. They use the base models (BaseMLP, BaseRNN) directly.

Sources: [marllib/marl/algos/scripts/__init__.py:41-42]()

### Centralized Critic Models

Centralized critic models implement the centralized training with decentralized execution paradigm. They maintain a centralized value function that has access to global information.

```mermaid
graph TD
    subgraph "Centralized Critic Architecture"
        AgentObs["Agent Observation"] --> PolicyEncoder["Policy Encoder"]
        PolicyEncoder --> RNN["RNN (optional)"]
        RNN --> PolicyBranch["Policy Branch"]
        PolicyBranch --> Actions["Action Outputs"]
        
        GlobalState["Global State"] --> CCEncoder["Centralized Critic Encoder"]
        OppActions["Opponent Actions"] --> CCVFBranch["Centralized Value Branch"]
        CCEncoder --> CCVFBranch
        CCVFBranch --> ValueOutput["Value Function Output"]
    end
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:38-162](), [marllib/marl/models/zoo/rnn/cc_rnn.py:38-168](), [marllib/marl/algos/utils/centralized_critic.py:42-163]()

Key features:
- Separate encoders for policy and centralized critic
- Optionally incorporates opponent actions into the value function
- Can use global state when available

### Value Decomposition Models

Value decomposition methods decompose a global value function into individual agent contributions, which are then combined using a mixer network.

```mermaid
graph TD
    subgraph "Value Decomposition Architecture"
        AgentObs["Agent Observation"] --> PolicyEncoder["Policy Encoder"]
        PolicyEncoder --> RNN["RNN (optional)"]
        RNN --> PolicyBranch["Policy Branch"]
        PolicyBranch --> Actions["Action Outputs"]
        
        PolicyEncoder --> ValueBranch["Value Branch"]
        ValueBranch --> AgentValues["Agent Value Functions"]
        
        AgentValues --> Mixer["Mixer Network (QMix/VDN)"]
        GlobalState["Global State"] --> Mixer
        Mixer --> GlobalValue["Joint Value Function"]
    end
```

Sources: [marllib/marl/models/zoo/mlp/vd_mlp.py:30-63](), [marllib/marl/models/zoo/rnn/vd_rnn.py:30-62](), [marllib/marl/algos/core/VD/iql_vdn_qmix.py:49-539]()

Key features:
- Individual agent value functions
- Mixer network for combining individual values
- Supports both QMix and VDN mixing methods

### DDPG-Series Models

These models support continuous action spaces for algorithms like IDDPG, MADDPG, and FACMAC.

```mermaid
graph TD
    subgraph "DDPG Architecture"
        AgentObs["Agent Observation"] --> Encoder["Encoder"]
        Encoder --> MLP["MLP/RNN Core"]
        MLP --> PolicyBranch["Policy Branch"]
        PolicyBranch --> ContinuousActions["Continuous Actions"]
        
        AgentObs --> QEncoder["Q-function Encoder"]
        Actions["Actions"] --> QNetwork["Q-Network"]
        QEncoder --> QNetwork
        QNetwork --> QValues["Q-Values"]
        
        subgraph "FACMAC Only"
            QValues --> Mixer["Mixer"]
            GlobalState["Global State"] --> Mixer
            Mixer --> JointQ["Joint Q-Value"]
        end
    end
```

Sources: [marllib/marl/models/zoo/mlp/ddpg_mlp.py:36-190](), [marllib/marl/models/zoo/rnn/ddpg_rnn.py:39-247]()

Key features:
- Supports continuous action spaces
- Architecture variants for IDDPG (independent), MADDPG (centralized critic), and FACMAC (value decomposition)
- FACMAC includes a mixer network similar to value decomposition models

### Joint Q Models

Joint Q models implement joint action-value functions for algorithms like IQL, VDN, and QMIX.

```mermaid
graph TD
    subgraph "Joint Q Architecture"
        AgentObs["Agent Observation"] --> Encoder["Encoder"]
        Encoder --> MLP["MLP/RNN Core"]
        MLP --> QBranch["Q-Value Branch"]
        QBranch --> AgentQValues["Agent Q-Values"]
        
        subgraph "VDN/QMIX Only"
            AgentQValues --> Mixer["Mixer Network"]
            GlobalState["Global State"] --> Mixer
            Mixer --> JointQ["Joint Q-Value"]
        end
    end
```

Sources: [marllib/marl/models/zoo/mlp/jointQ_mlp.py:34-91](), [marllib/marl/models/zoo/rnn/jointQ_rnn.py:33-87]()

Key features:
- Implements Q-function for discrete action spaces
- Optional mixer network for VDN/QMIX algorithms
- Supports both MLP and RNN variants

## Model Configuration

Models in MARLlib are configured using a custom configuration dictionary that specifies:

1. Algorithm type (`"algorithm"`)
2. Network architecture (`"model_arch_args"`)
3. Number of agents (`"num_agents"`)
4. Observation and action spaces (`"space_obs"`, `"space_act"`)
5. Whether to use global state (`"global_state_flag"`)
6. Whether to use action masks (`"mask_flag"`)
7. Whether opponent actions are fed into centralized critic (`"opp_action_in_cc"`)

Example model configuration:

```python
custom_model_config = {
    "algorithm": "mappo",
    "model_arch_args": {
        "core_arch": "gru",
        "fc_layer": 2,
        "hidden_state_size": 64,
        "out_dim_fc_0": 64,
        "out_dim_fc_1": 64
    },
    "num_agents": 3,
    "global_state_flag": True,
    "mask_flag": False,
    "opp_action_in_cc": True
}
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py:52-56](), [marllib/marl/models/zoo/rnn/base_rnn.py:55-59]()

## Model Building Process

The model building process in MARLlib follows these steps:

1. Determine the algorithm category
2. Select the appropriate model class based on algorithm and architecture type
3. Create the model with appropriate observation and action spaces
4. Configure model components based on custom model configuration

```mermaid
flowchart TB
    subgraph "Model Building Process"
        Start["build_model()"] --> AlgoType["Determine Algorithm Type"]
        AlgoType --> |"Independent Learning"| IL["Create BaseMLP/BaseRNN"]
        AlgoType --> |"Centralized Critic"| CC["Create CentralizedCriticMLP/RNN"]
        AlgoType --> |"Value Decomposition"| VD["Create ValueDecompMLP/RNN"]
        AlgoType --> |"DDPG-Based"| DDPG["Create DDPGSeriesMLP/RNN"]
        AlgoType --> |"Joint Q-Based"| JQ["Create JointQMLP/RNN"]
        
        IL & CC & VD & DDPG & JQ --> Configure["Configure Components\n(Encoders, Networks, Mixers)"]
        Configure --> Complete["Return Model"]
    end
```

Sources: [marllib/marl/algos/scripts/__init__.py:40-58]()

## Summary

MARLlib's model architecture provides a flexible and modular approach to implementing various multi-agent reinforcement learning algorithms. The key aspects are:

1. **Hierarchical organization** by algorithm category and architecture type
2. **Reusable components** like encoders, policy/value branches, and mixers
3. **Support for different network architectures** (MLP and RNN)
4. **Specialized models** for different algorithm categories
5. **Configurable building process** based on algorithm requirements

This architecture allows for easy extension to new algorithms and environments while maintaining consistency across implementations.

---

# Page: Training & Execution

# Training & Execution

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
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)

</details>



This page explains the training and execution processes in MARLlib, focusing on how to train MARL algorithms and execute trained policies. It covers the workflow from initializing a training run to evaluating trained models through rendering.

## Training Workflow Overview

The training process in MARLlib follows a structured workflow that leverages Ray for distributed training. The high-level steps include:

1. Environment preparation and model building (using `marl.make_env()` and `marl.build_model()`)
2. Algorithm configuration (using `marl.algos`)
3. Execution through the `fit()` method
4. Ray initialization and distributed training
5. Model checkpointing and evaluation

```mermaid
flowchart TB
    subgraph "Training Workflow"
        A["Environment Setup\nmarl.make_env()"] --> B["Algorithm Selection\nmarl.algos.xxx()"]
        B --> C["Model Building\nmarl.build_model()"]
        C --> D["Training Execution\nalgo.fit()"]
        D --> E["Ray Distributed Training"]
        E --> F["Policy Optimization"]
        F --> G["Checkpointing"]
    end
    
    subgraph "Execution Modes"
        IL["Independent Learning\n(run_il.py)"]
        CC["Centralized Critic\n(run_cc.py)"]
        VD["Value Decomposition\n(run_vd.py)"]
    end
    
    D --> IL
    D --> CC
    D --> VD
    
    IL --> E
    CC --> E
    VD --> E
```

Sources:
- [marllib/marl/__init__.py:215-334]()
- [marllib/marl/algos/run_il.py]()
- [marllib/marl/algos/run_cc.py]()
- [marllib/marl/algos/run_vd.py]()

## Starting Training with `fit()`

The main entry point for training in MARLlib is the `fit()` method of algorithm objects. This method handles the initialization of Ray, environment setup, and execution of the training loop.

### Basic Usage

```python
# Prepare environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread")

# Initialize algorithm with selected hyperparameters
mappo = marl.algos.mappo(hyperparam_source="mpe")

# Build agent model
model = marl.build_model(env, mappo, {"core_arch": "mlp", "encode_layer": "128-256"})

# Start training
mappo.fit(env, model, stop={"timesteps_total": 1000000}, checkpoint_freq=100, share_policy="group")
```

### Key Parameters for `fit()`

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `env` | Environment instance and configuration | Result of `marl.make_env()` |
| `model` | Model class and configuration | Result of `marl.build_model()` |
| `stop` | Stopping criteria for training | `{"timesteps_total": 1000000}` |
| `share_policy` | Policy sharing strategy | `"all"`, `"group"`, `"individual"` |
| `local_mode` | Whether to run Ray in local mode | `True` or `False` |
| `num_gpus` | Number of GPUs to use | `1` |
| `num_workers` | Number of worker processes | `5` |
| `checkpoint_freq` | Frequency of checkpoints | `100` |
| `checkpoint_end` | Whether to save model at end | `True` |

Sources:
- [marllib/marl/__init__.py:287-318]()
- [docs/source/handbook/quick_start.rst:326-345]()

## Execution Flow

When `fit()` is called, MARLlib determines the algorithm type (IL, CC, or VD) and routes the training to the appropriate execution function. This process involves setting up Ray, configuring the environment, establishing policy mappings, and starting the training process.

```mermaid
sequenceDiagram
    participant User
    participant AlgoManager as "_AlgoManager"
    participant AlgoImpl as "_Algo"
    participant RunIL as "run_il"
    participant RunCC as "run_cc"
    participant RunVD as "run_vd"
    participant Ray
    
    User->>AlgoManager: algos.algorithm_name(hyperparams)
    AlgoManager->>AlgoImpl: Returns _Algo instance
    User->>AlgoImpl: fit(env, model, stop)
    
    AlgoImpl->>AlgoImpl: Determine algo_type
    
    alt algo_type is "IL"
        AlgoImpl->>RunIL: run_il(config, env, model, stop)
        RunIL->>Ray: ray.init()
        RunIL->>RunIL: Configure environment
        RunIL->>RunIL: Setup policy mapping
        RunIL->>RunIL: Configure execution
        RunIL->>Ray: Execute training
    else algo_type is "CC"
        AlgoImpl->>RunCC: run_cc(config, env, model, stop)
        RunCC->>Ray: ray.init()
        RunCC->>RunCC: Configure environment
        RunCC->>RunCC: Setup policy mapping
        RunCC->>RunCC: Configure execution
        RunCC->>Ray: Execute training
    else algo_type is "VD"
        AlgoImpl->>RunVD: run_vd(config, env, model, stop)
        RunVD->>Ray: ray.init()
        RunVD->>RunVD: Configure environment
        RunVD->>RunVD: Setup policy mapping
        RunVD->>RunVD: Configure execution
        RunVD->>RunVD: Register grouped environment
        RunVD->>Ray: Execute training
    end
    
    Ray-->>AlgoImpl: Return results
    AlgoImpl-->>User: Return results
```

Sources:
- [marllib/marl/__init__.py:227-355]()
- [marllib/marl/algos/run_il.py:36-157]()
- [marllib/marl/algos/run_cc.py:61-198]()
- [marllib/marl/algos/run_vd.py:38-212]()

## Policy Sharing Strategies

MARLlib supports three policy sharing strategies, which determine how policies are distributed among agents:

1. **All Share (`'all'`)**: All agents share the same policy.
2. **Group Share (`'group'`)**: Agents are grouped based on team prefixes, and each group shares a policy.
3. **Individual (`'individual'`)**: Each agent has its own policy.

The policy sharing strategy is set by the `share_policy` parameter in the `fit()` method.

```mermaid
graph TD
    subgraph "Policy Sharing Strategies"
        START["Policy Mapping"] --> CHECK{"share_policy?"}
        
        CHECK -->|"'all'"| ALL["All agents share\none policy"]
        CHECK -->|"'group'"| GROUP_CHECK{"Multiple groups?"}
        CHECK -->|"'individual'"| INDIVIDUAL["Each agent has\nits own policy"]
        
        GROUP_CHECK -->|"Yes"| GROUP["Agents share policy\nwithin same group"]
        GROUP_CHECK -->|"No"| ALL
        
        ALL --> PMF_ALL["policy_mapping_fn =\n(agent_id) => 'shared_policy'"]
        GROUP --> PMF_GROUP["policy_mapping_fn =\n(agent_id) => 'policy_' + agent_id.split('_')[0]"]
        INDIVIDUAL --> PMF_IND["policy_mapping_fn =\n(agent_id) => policy_ids[agent_name_ls.index(agent_id)]"]
    end
```

Different algorithms may have specific requirements for policy sharing. For example, HAPPO and HATRPO enforce individual policies regardless of the `share_policy` setting.

Sources:
- [marllib/marl/algos/run_cc.py:92-163]()
- [marllib/marl/algos/run_il.py:77-118]()
- [marllib/marl/algos/run_vd.py:83-173]()

## Algorithm Types and Execution

MARLlib categorizes MARL algorithms into three main types, each with its own execution pathway:

### Independent Learning (IL)

Independent Learning algorithms treat each agent as a separate entity, with no information sharing between agents during training. This is the simplest approach but may lead to suboptimal performance in cooperative tasks.

Example algorithms: IPPO, IA2C, IDDPG, IQL

### Centralized Critic (CC)

Centralized Critic algorithms use a centralized value function that has access to global information during training, while keeping the policy decentralized for execution. This enables better coordination among agents.

Example algorithms: MAPPO, MADDPG, HAPPO, COMA

### Value Decomposition (VD)

Value Decomposition algorithms learn a joint Q-function that can be factorized into individual Q-functions. This enables scalable learning while maintaining the benefits of centralization.

Example algorithms: QMIX, VDN, FACMAC, VDPPO

```mermaid
graph TD
    subgraph "Algorithm Type Execution"
        ALG_TYPE["Algorithm Type Detection"]
        ALG_TYPE -->|"Independent Learning"| IL["Run IL\n- Simple agent-level execution\n- No information sharing"]
        ALG_TYPE -->|"Centralized Critic"| CC["Run CC\n- Centralized critic\n- Information sharing\n- Decentralized execution"]
        ALG_TYPE -->|"Value Decomposition"| VD["Run VD\n- Joint Q-value learning\n- Value factorization\n- Special environment grouping"]
        
        IL --> IL_ALGOS["IPPO, IA2C, IDDPG, IQL, etc."]
        CC --> CC_ALGOS["MAPPO, MADDPG, HAPPO, COMA, etc."]
        VD --> VD_ALGOS["QMIX, VDN, FACMAC, VDPPO, etc."]
    end
```

Sources:
- [marllib/marl/__init__.py:287-318]()
- [docs/source/handbook/architecture.rst:90-108]()

## Data Flow During Training

The training data flow in MARLlib follows a distributed pattern leveraging Ray's capabilities:

1. **Initialization Phase**: Environment and model are instantiated
2. **Sampling Phase**: Workers collect experiences through interaction with the environment
3. **Postprocessing Phase**: Experiences are processed based on algorithm type (IL/CC/VD)
4. **Training Phase**: Model parameters are updated based on collected experiences
5. **Evaluation Phase**: If configured, the model is periodically evaluated

```mermaid
flowchart TB
    subgraph "Data Flow in Training"
        ENV["Environment\nInteraction"]
        WORKER["Ray Workers"]
        BUFFER["Replay Buffer"]
        POLICY_MAP["Policy Mapping"]
        LEARNER["Optimization"]
        BROADCAST["Parameter Broadcast"]
        
        ENV -->|"Observations\nRewards"| WORKER
        WORKER -->|"Actions"| ENV
        WORKER -->|"Experiences"| BUFFER
        BUFFER -->|"Batch Data"| POLICY_MAP
        POLICY_MAP -->|"Agent-specific\ndata"| LEARNER
        LEARNER -->|"Updated Parameters"| BROADCAST
        BROADCAST --> WORKER
    end
    
    subgraph "PostProcessing"
        PP_IL["Independent Learning\nNo data sharing"]
        PP_CC["Centralized Critic\nShare obs/actions"]
        PP_VD["Value Decomposition\nShare Q/V values"]
    end
    
    WORKER --> PP_IL
    WORKER --> PP_CC
    WORKER --> PP_VD
    
    PP_IL --> BUFFER
    PP_CC --> BUFFER
    PP_VD --> BUFFER
```

Sources:
- [docs/source/handbook/architecture.rst:52-82]()
- [docs/source/handbook/architecture.rst:112-125]()

## Evaluation and Rendering

MARLlib provides functionality to evaluate and visualize trained policies through the `render()` method. This method loads a saved model checkpoint and runs it in render mode for visualization.

### Rendering a Trained Model

```python
# Load and render a trained model
algo.render(
    env, model, 
    local_mode=True, 
    restore_path={
        'params_path': "checkpoint/params.json",
        'model_path': "checkpoint/checkpoint-10"
    }
)
```

The `render()` method internally calls `fit()` with special configuration to run for a single iteration with rendering enabled.

```mermaid
flowchart TD
    subgraph "Model Rendering Process" 
        A["algo.render()"] --> B["Set render=True in restore_path"]
        B --> C["Configure evaluation settings"]
        C --> D["Call algo.fit() for one iteration"]
        D --> E["Render environment"]
    end
    
    subgraph "Configuration"
        CONFIG1["evaluation_interval: 1"]
        CONFIG2["evaluation_num_episodes: 100"]
        CONFIG3["render_env: True"]
        CONFIG4["training_iteration: 1"]
    end
    
    C --> CONFIG1
    C --> CONFIG2
    C --> CONFIG3
    C --> CONFIG4
```

Sources:
- [marllib/marl/__init__.py:320-334]()
- [marllib/marl/algos/run_cc.py:33-58]()
- [docs/source/handbook/quick_start.rst:348-359]()

## Logging and Checkpointing

During training, MARLlib saves checkpoints and logs metrics using Ray's built-in functionality.

### Checkpointing Configuration

Checkpoints are controlled by two parameters in the `fit()` method:
- `checkpoint_freq`: How often to save checkpoints (in terms of training iterations)
- `checkpoint_end`: Whether to save a checkpoint at the end of training

### Viewing Results

Training results are saved in the default Ray directory (`~/ray_results/experiment_name/`). You can visualize the training curves using TensorBoard:

```bash
# Launch TensorBoard on the results directory
tensorboard --logdir .
```

Sources:
- [README.md:329-344]()
- [docs/source/handbook/quick_start.rst:359-366]()

## Configuring the Training Process

MARLlib provides several ways to customize the training process:

1. **Configuration Files**: Default settings in YAML files
2. **API Parameters**: Override defaults through method parameters
3. **Command Line Arguments**: Pass arguments via command line

The priority order is: Command Line > API Parameters > Configuration Files

### Configuring Resources

You can control the computational resources used for training:

```python
# GPU acceleration
algo.fit(env, model, local_mode=False, num_gpus=1)

# CPU parallelism  
algo.fit(env, model, local_mode=False, num_workers=5)
```

### Setting Stop Conditions

You can specify when to stop training using the `stop` parameter:

```python
# Stop after 1M timesteps or when reward reaches 2000
algo.fit(env, model, stop={
    'episode_reward_mean': 2000,
    'timesteps_total': 1000000
})
```

Sources:
- [docs/source/handbook/quick_start.rst:67-87]()
- [marllib/marl/__init__.py:43-69]()

## Execution Plan and Data Sampling

MARLlib leverages Ray's execution plans for data collection and training. The execution plan defines how workers collect experiences, how data is preprocessed, and how model updates are performed.

For independent learning algorithms, MARLlib uses a customized `episode_execution_plan` which is designed to handle multi-agent scenarios efficiently.

```mermaid
sequenceDiagram
    participant Worker
    participant ReplayBuffer
    participant Learner
    participant Environment
    
    Worker->>Environment: Step in environment
    Environment->>Worker: Return observations, rewards
    Worker->>Worker: Process experiences
    Worker->>ReplayBuffer: Store experiences
    
    loop Training Iteration
        Learner->>ReplayBuffer: Sample batch
        ReplayBuffer->>Learner: Return experiences
        Learner->>Learner: Update model
        Learner->>Worker: Broadcast updated parameters
    end
```

Sources:
- [marllib/marl/algos/run_il.py:134-137]()
- [marllib/marl/algos/run_cc.py:165-178]()
- [marllib/marl/algos/run_vd.py:179-192]()

## Summary

The training and execution system in MARLlib provides a flexible framework for training multi-agent reinforcement learning algorithms. The key components are:

1. **Unified API**: Simple interface through `fit()` and `render()` methods
2. **Algorithm Categories**: Support for different MARL approaches (IL, CC, VD)
3. **Policy Sharing**: Flexible policy sharing strategies
4. **Distributed Training**: Leveraging Ray for efficient parallel execution
5. **Customization**: Multiple levels of configuration

Understanding these components enables users to effectively train and evaluate MARL algorithms across a variety of environments.

---

# Page: Algorithms

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)

</details>



This page provides an overview of the multi-agent reinforcement learning (MARL) algorithms implemented in MARLlib. It covers the algorithm taxonomy, characteristics, and implementation details for each algorithm family. For information about how to select and configure algorithms for your specific task, see [Algorithm Selection and Configuration](#3.1).

## Algorithm Taxonomy

MARLlib implements a wide variety of MARL algorithms, organized into different categories based on their approach to multi-agent learning. These algorithms are further classified into families based on their base single-agent algorithm.

```mermaid
graph TD
    A["MARL Algorithms"] --> B["Independent Learning"]
    A --> C["Centralized Critic"]
    A --> D["Value Decomposition"]
    
    B --> B1["IPPO"]
    B --> B2["IDDPG"]
    B --> B3["IA2C"]
    B --> B4["IQL"]
    B --> B5["ITRPO"]
    
    C --> C1["MAPPO"]
    C --> C2["MADDPG"]
    C --> C3["MAA2C"]
    C --> C4["COMA"]
    C --> C5["HAPPO"]
    C --> C6["MATRPO"]
    C --> C7["HATRPO"]
    
    D --> D1["VDPPO"]
    D --> D2["FACMAC"]
    D --> D3["VDA2C"]
    D --> D4["VDN"]
    D --> D5["QMIX"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `docs/source/algorithm/ppo_family.rst`, `docs/source/algorithm/ddpg_family.rst`, `docs/source/algorithm/a2c_family.rst`, `docs/source/algorithm/jointQ_family.rst`, `docs/source/algorithm/trpo_family.rst`

## Algorithm Categories

MARLlib organizes algorithms into three main categories:

| Category | Description | Key Feature | Algorithms |
|----------|-------------|-------------|------------|
| **Independent Learning** | Each agent learns independently without sharing information with other agents | No information sharing required | IPPO, IDDPG, IA2C, IQL, ITRPO |
| **Centralized Critic** | Agents have access to a critic that uses centralized information during training | Global state/observations used in critic | MAPPO, MADDPG, MAA2C, COMA, HAPPO, MATRPO, HATRPO |
| **Value Decomposition** | Individual agent values are combined through a mixing network | Credit assignment through value mixing | VDPPO, FACMAC, VDA2C, VDN, QMIX |

Each category represents a different approach to handling the multi-agent learning problem, with varying degrees of information sharing and coordination between agents.

Sources: `docs/source/algorithm/ppo_family.rst`, `docs/source/algorithm/ddpg_family.rst`, `docs/source/algorithm/a2c_family.rst`, `docs/source/algorithm/jointQ_family.rst`, `docs/source/algorithm/trpo_family.rst`

## Algorithm Implementation Flow

The implementation of algorithms in MARLlib follows a structured pipeline, from algorithm registration to execution:

```mermaid
graph TB
    Registry["Algorithm Registry"] --> ModelBuild["Build Model (marl.build_model)"]
    ModelBuild --> Config["Configure Algorithm"]
    Config --> Execution["Execution Pipeline"]
    
    Execution --> Sampling["Sampling"]
    Execution --> Postprocess["Postprocessing"]
    Execution --> Training["Training"]
    
    subgraph "Implementation Details"
        Sampling --> DataCollection["Experience Collection"]
        Postprocess --> AdvCalc["Advantage Calculation"]
        Postprocess --> InfoSharing["Information Sharing"]
        Training --> LossFunc["Loss Function"]
        Training --> ModelUpdate["Model Update"]
    end
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

Sources: `docs/source/algorithm/ppo_family.rst:192-205`, `docs/source/algorithm/ddpg_family.rst:183-196`

## Algorithm Families

### PPO Family

The Proximal Policy Optimization (PPO) family includes algorithms based on the PPO approach with different extensions for multi-agent settings:

```mermaid
graph LR
    PPO["PPO Base"] --> IPPO["IPPO: Independent PPO"]
    PPO --> MAPPO["MAPPO: Multi-Agent PPO\nwith Centralized Critic"]
    PPO --> VDPPO["VDPPO: Value Decomposition PPO"]
    PPO --> HAPPO["HAPPO: Heterogeneous-Agent PPO"]
    
    IPPO --> IL["Independent Learning"]
    MAPPO --> CC["Centralized Critic"]
    VDPPO --> VD["Value Decomposition"]
    HAPPO --> CC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IPPO (Independent PPO)

IPPO is a straightforward extension of PPO to multi-agent settings where each agent uses independent PPO training. It has shown surprisingly good performance across many multi-agent tasks.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
IPPO uses the standard PPO sampling/training pipeline for each agent. The buffer and agent models can either be shared or trained separately across agents.

Sources: `docs/source/algorithm/ppo_family.rst:76-156`

#### MAPPO (Multi-Agent PPO)

MAPPO extends IPPO by incorporating a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
During sampling, agents share information with other agents (observations and predicted actions). The critic uses this centralized information to calculate the GAE and conduct PPO critic learning.

Sources: `docs/source/algorithm/ppo_family.rst:222-306`

#### VDPPO (Value Decomposition PPO)

VDPPO uses a mixer network to combine individual agent values to better tackle credit assignment.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Value Decomposition

**Implementation:**
Agents share information including observations and predicted critic values, then use a mixed critic value to calculate the GAE and conduct the PPO critic learning procedure.

Sources: `docs/source/algorithm/ppo_family.rst:362-439`

#### HAPPO (Heterogeneous-Agent PPO)

HAPPO uses sequential policy updates with a centralized critic to maintain monotonic improvement guarantees.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Similar to MAPPO but with sequential policy updates, where each agent's advantage is iteratively calculated based on the previous agent's policy.

Sources: `docs/source/algorithm/ppo_family.rst:512-595`

### DDPG Family

The Deep Deterministic Policy Gradient (DDPG) family includes algorithms designed for continuous action spaces:

```mermaid
graph LR
    DDPG["DDPG Base"] --> IDDPG["IDDPG: Independent DDPG"]
    DDPG --> MADDPG["MADDPG: Multi-Agent DDPG\nwith Centralized Q"]
    DDPG --> FACMAC["FACMAC: Factored Multi-Agent\nCentralized Policy Gradients"]
    
    IDDPG --> IL["Independent Learning"]
    MADDPG --> CC["Centralized Critic"]
    FACMAC --> VD["Value Decomposition"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IDDPG (Independent DDPG)

IDDPG applies DDPG independently to each agent in a multi-agent setting.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Deterministic, Independent Learning

**Implementation:**
Each agent follows the standard DDPG learning pipeline, which concurrently learns a Q-function and a policy.

Sources: `docs/source/algorithm/ddpg_family.rst:59-156`

#### MADDPG (Multi-Agent DDPG)

MADDPG extends IDDPG by using a centralized Q-function that takes all agents' actions as input.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Deterministic, Centralized Critic

**Implementation:**
Instead of computing the Q-value based on its own action alone, each agent uses a centralized Q-function that takes all agents' actions as input.

Sources: `docs/source/algorithm/ddpg_family.rst:212-301`

#### FACMAC (Factored Multi-Agent Centralized Policy Gradients)

FACMAC is a value decomposition variant of DDPG that factorizes the centralized Q-function.

**Characteristics:**
- **Action space**: Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Deterministic, Value Decomposition

**Implementation:**
Each agent predicts its own Q value using the Q function, and these values are then mixed through a mixing network to obtain the total Q value.

Sources: `docs/source/algorithm/ddpg_family.rst:351-436`

### A2C Family

The Advanced Actor-Critic (A2C) family includes algorithms based on the actor-critic architecture:

```mermaid
graph LR
    A2C["A2C Base"] --> IA2C["IA2C: Independent A2C"]
    A2C --> MAA2C["MAA2C: Multi-Agent A2C\nwith Centralized Critic"]
    A2C --> COMA["COMA: Counterfactual Multi-Agent\nPolicy Gradients"]
    A2C --> VDA2C["VDA2C: Value Decomposition A2C"]
    
    IA2C --> IL["Independent Learning"]
    MAA2C --> CC["Centralized Critic"]
    COMA --> CC
    VDA2C --> VD["Value Decomposition"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IA2C (Independent A2C)

IA2C is a multi-agent version of A2C where each agent independently uses the A2C algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard A2C sampling and training pipeline independently.

Sources: `docs/source/algorithm/a2c_family.rst:63-140`

#### MAA2C (Multi-Agent A2C)

MAA2C extends IA2C with a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Agents share information including observations and predicted actions, and use a centralized critic to calculate advantages.

Sources: `docs/source/algorithm/a2c_family.rst:186-250`

#### COMA (Counterfactual Multi-Agent Policy Gradients)

COMA uses a counterfactual baseline for credit assignment, allowing more effective policy updates.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Unlike traditional advantage calculation, COMA uses a counterfactual baseline that compares the Q-value of the taken action to a counterfactual baseline (the average Q-value over all actions).

Sources: `docs/source/algorithm/a2c_family.rst:311-372`

#### VDA2C (Value Decomposition A2C)

VDA2C applies value decomposition principles to the A2C algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Value Decomposition

**Implementation:**
Agents share critic values, which are then mixed through a mixing network to obtain the total value.

Sources: `docs/source/algorithm/a2c_family.rst:445-507`

### Joint Q Learning Family

The Joint Q Learning family includes algorithms that extend Q-learning to multi-agent settings:

```mermaid
graph LR
    DQN["DQN Base"] --> IQL["IQL: Independent Q-Learning"]
    DQN --> VDN["VDN: Value Decomposition Network"]
    DQN --> QMIX["QMIX: Q-Mixing Network"]
    
    IQL --> IL["Independent Learning"]
    VDN --> VD["Value Decomposition"]
    QMIX --> VD
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### IQL (Independent Q-Learning)

IQL is a multi-agent extension of Deep Q-Networks where each agent independently uses DQN.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: Off-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard DQN/DRQN learning procedure independently using its own collected data.

Sources: `docs/source/algorithm/jointQ_family.rst:75-142`

#### VDN (Value Decomposition Network)

VDN decomposes the joint Q-value into the sum of individual agent Q-values.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Stochastic, Value Decomposition

**Implementation:**
Individual agent Q-values are summed to obtain the total Q-value, which is used for standard DQN training with team rewards.

Sources: `docs/source/algorithm/jointQ_family.rst:186-252`

#### QMIX (Q-Mixing Network)

QMIX uses a more expressive mixing network that ensures monotonicity in the relationship between individual and joint Q-values.

**Characteristics:**
- **Action space**: Discrete
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: Off-policy, Stochastic, Value Decomposition

**Implementation:**
Individual agent Q-values are combined through a mixing network with non-negative weights to ensure monotonicity.

Sources: `docs/source/algorithm/jointQ_family.rst:311-387`

### TRPO Family

The Trust Region Policy Optimization (TRPO) family includes algorithms based on trust region methods:

```mermaid
graph LR
    TRPO["TRPO Base"] --> ITRPO["ITRPO: Independent TRPO"]
    TRPO --> MATRPO["MATRPO: Multi-Agent TRPO\nwith Centralized Critic"]
    TRPO --> HATRPO["HATRPO: Heterogeneous-Agent TRPO"]
    
    ITRPO --> IL["Independent Learning"]
    MATRPO --> CC["Centralized Critic"]
    HATRPO --> CC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

#### ITRPO (Independent TRPO)

ITRPO is a multi-agent version of TRPO where each agent independently uses the TRPO algorithm.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Independent Learning

**Implementation:**
Each agent follows the standard TRPO sampling/training pipeline independently.

Sources: `docs/source/algorithm/trpo_family.rst:86-169`

#### MATRPO (Multi-Agent TRPO)

MATRPO extends ITRPO with a centralized critic that has access to global information during training.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative, Competitive, Mixed
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Agents share information including observations and predicted actions, and use a centralized critic for advantage estimation.

Sources: `docs/source/algorithm/trpo_family.rst:235-298`

#### HATRPO (Heterogeneous-Agent TRPO)

HATRPO applies the sequential policy update approach to TRPO for heterogeneous agents.

**Characteristics:**
- **Action space**: Discrete, Continuous
- **Task mode**: Cooperative, Collaborative
- **Taxonomy**: On-policy, Stochastic, Centralized Critic

**Implementation:**
Similar to MATRPO but with sequential policy updates to maintain monotonic improvement guarantees.

Sources: `docs/source/algorithm/trpo_family.rst:363-454`

## Algorithm Properties Summary

The following table summarizes the key properties of all algorithms implemented in MARLlib:

| Algorithm | Category | Base | Action Space | Task Mode | Policy Type | Learning Type | 
|-----------|----------|------|--------------|-----------|-------------|---------------|
| IPPO | Independent Learning | PPO | Discrete, Continuous | All | Stochastic | On-policy |
| MAPPO | Centralized Critic | PPO | Discrete, Continuous | All | Stochastic | On-policy |
| VDPPO | Value Decomposition | PPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| HAPPO | Centralized Critic | PPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| IDDPG | Independent Learning | DDPG | Continuous | All | Deterministic | Off-policy |
| MADDPG | Centralized Critic | DDPG | Continuous | All | Deterministic | Off-policy |
| FACMAC | Value Decomposition | DDPG | Continuous | Cooperative, Collaborative | Deterministic | Off-policy |
| IA2C | Independent Learning | A2C | Discrete, Continuous | All | Stochastic | On-policy |
| MAA2C | Centralized Critic | A2C | Discrete, Continuous | All | Stochastic | On-policy |
| COMA | Centralized Critic | A2C | Discrete | All | Stochastic | On-policy |
| VDA2C | Value Decomposition | A2C | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |
| IQL | Independent Learning | DQN | Discrete | All | Stochastic | Off-policy |
| VDN | Value Decomposition | DQN | Discrete | Cooperative, Collaborative | Stochastic | Off-policy |
| QMIX | Value Decomposition | DQN | Discrete | Cooperative, Collaborative | Stochastic | Off-policy |
| ITRPO | Independent Learning | TRPO | Discrete, Continuous | All | Stochastic | On-policy |
| MATRPO | Centralized Critic | TRPO | Discrete, Continuous | All | Stochastic | On-policy |
| HATRPO | Centralized Critic | TRPO | Discrete, Continuous | Cooperative, Collaborative | Stochastic | On-policy |

Sources: All algorithm documentation files

## Implementation Architecture

MARLlib implements algorithms in a modular and extensible way, allowing for easy configuration and customization:

```mermaid
graph TB
    User["User Code"] --> AlgoConfig["Algorithm Config"]
    AlgoConfig --> Registry["Algorithm Registry"]
    Registry --> BuildModel["marl.build_model"]
    BuildModel --> ModelType{"Algorithm Type"}
    
    ModelType -->|Independent Learning| ILModel["IL Model"]
    ModelType -->|Centralized Critic| CCModel["CC Model"]
    ModelType -->|Value Decomposition| VDModel["VD Model"]
    
    ILModel --> BasePolicies["Base Policies"]
    CCModel --> CCPolicies["Centralized Critic Policies"]
    VDModel --> VDPolicies["Value Decomposition Policies"]
    
    BasePolicies --> PPModule["Postprocessing Module"]
    CCPolicies --> PPModule
    VDPolicies --> PPModule
    
    PPModule --> LossModule["Loss Functions"]
    LossModule --> Training["Training Pipeline"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px;
```

The key components involved in algorithm implementation include:

1. **Algorithm Registry** - Registers and manages available algorithms
2. **Model Building** - Creates appropriate models based on algorithm type
3. **Postprocessing** - Handles advantage calculation and information sharing
4. **Loss Functions** - Implements algorithm-specific loss calculations
5. **Training Pipeline** - Manages the overall training process

Different algorithm categories (Independent Learning, Centralized Critic, Value Decomposition) have specific implementations of these components to support their unique requirements.

Sources: `docs/source/algorithm/ppo_family.rst:192-217`, `docs/source/algorithm/ddpg_family.rst:183-206`

## Adding New Algorithms

MARLlib provides a framework for adding new algorithms to the library. The process involves:

1. Defining the model structure
2. Implementing the loss function
3. Creating postprocessing functionality
4. Registering the algorithm

For detailed information on extending MARLlib with new algorithms, see [Algorithm Extension](#5.1).

Source: `examples/add_new_algorithm.py`

## Conclusion

MARLlib provides a comprehensive suite of MARL algorithms covering different learning paradigms, action spaces, and task types. The modular implementation allows for efficient experimentation and extension of these algorithms. When selecting an algorithm for a specific task, consider its compatibility with your action space, task mode, and desired learning approach.

---

# Page: Algorithm Categories

# Algorithm Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/ctde.png](docs/source/images/ctde.png)
- [docs/source/images/gaming.jpg](docs/source/images/gaming.jpg)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/realworld.jpg](docs/source/images/realworld.jpg)
- [docs/source/images/relation.png](docs/source/images/relation.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [docs/source/intro_marl/marl.rst](docs/source/intro_marl/marl.rst)
- [docs/source/intro_marl/rl.rst](docs/source/intro_marl/rl.rst)
- [docs/source/intro_marl/survey.rst](docs/source/intro_marl/survey.rst)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)

</details>



This page provides an overview of the different categories of Multi-Agent Reinforcement Learning (MARL) algorithms implemented in MARLlib. It explains the taxonomy, characteristics, and applicable scenarios for each algorithm category. For detailed information about specific algorithms within each category, see the corresponding pages: [Independent Learning Algorithms](#3.2), [Centralized Critic Algorithms](#3.3), and [Value Decomposition Algorithms](#3.4).

## Algorithm Taxonomy in MARLlib

MARLlib categorizes MARL algorithms based on their information sharing patterns and learning approaches. Understanding these categories is crucial for selecting the appropriate algorithm for specific multi-agent tasks.

### Algorithm Taxonomy Overview

```mermaid
graph TD
    A["MARL Algorithms"] --> B["Independent Learning"]
    A --> C["Centralized Critic"]
    A --> D["Value Decomposition"]
    
    B --> B1["IPPO"]
    B --> B2["IDDPG"]
    B --> B3["IA2C"]
    B --> B4["IQL"]
    B --> B5["ITRPO"]
    
    C --> C1["MAPPO"]
    C --> C2["MADDPG"]
    C --> C3["MAA2C"]
    C --> C4["COMA"]
    C --> C5["HAPPO"]
    C --> C6["MATRPO"]
    C --> C7["HATRPO"]
    
    D --> D1["VDPPO"]
    D --> D2["FACMAC"]
    D --> D3["VDA2C"]
    D --> D4["VDN"]
    D --> D5["QMIX"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

Sources: 
- docs/source/algorithm/ppo_family.rst
- docs/source/algorithm/ddpg_family.rst
- docs/source/algorithm/a2c_family.rst
- docs/source/algorithm/jointQ_family.rst
- docs/source/algorithm/trpo_family.rst
- docs/source/intro_marl/survey.rst

### Algorithm Family Relationships

```mermaid
graph LR
    subgraph "Base RL Algorithms"
        PPO["PPO"]
        DDPG["DDPG"]
        A2C["A2C"]
        DQN["DQN/DRQN"]
        TRPO["TRPO"]
    end
    
    subgraph "MARL Extensions"
        IL["Independent Learning"]
        CC["Centralized Critic"]
        VD["Value Decomposition"]
    end
    
    PPO --> |"IL Extension"| IPPO["IPPO"]
    PPO --> |"CC Extension"| MAPPO["MAPPO"]
    PPO --> |"VD Extension"| VDPPO["VDPPO"]
    PPO --> |"Sequential Update CC"| HAPPO["HAPPO"]
    
    DDPG --> |"IL Extension"| IDDPG["IDDPG"]
    DDPG --> |"CC Extension"| MADDPG["MADDPG"]
    DDPG --> |"VD Extension"| FACMAC["FACMAC"]
    
    A2C --> |"IL Extension"| IA2C["IA2C"]
    A2C --> |"CC Extension"| MAA2C["MAA2C"]
    A2C --> |"CC with Counterfactual"| COMA["COMA"]
    A2C --> |"VD Extension"| VDA2C["VDA2C"]
    
    DQN --> |"IL Extension"| IQL["IQL"]
    DQN --> |"VD Extension (Sum)"| VDN["VDN"]
    DQN --> |"VD Extension (Mixing)"| QMIX["QMIX"]
    
    TRPO --> |"IL Extension"| ITRPO["ITRPO"]
    TRPO --> |"CC Extension"| MATRPO["MATRPO"]
    TRPO --> |"Sequential Update CC"| HATRPO["HATRPO"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

Sources:
- docs/source/algorithm/ppo_family.rst
- docs/source/algorithm/ddpg_family.rst
- docs/source/algorithm/a2c_family.rst
- docs/source/algorithm/jointQ_family.rst
- docs/source/algorithm/trpo_family.rst

## Independent Learning Algorithms

Independent Learning (IL) is the most straightforward approach to multi-agent reinforcement learning. In this category, each agent is treated as an independent learner that follows standard single-agent RL procedures without explicitly sharing information with other agents.

### Key Characteristics

- **Learning Approach**: Each agent learns independently using only its own observations and rewards
- **Information Sharing**: No explicit information sharing between agents during training
- **Implementation Simplicity**: Direct extension of single-agent algorithms to multi-agent settings
- **Parameter Sharing**: Optional sharing of model parameters across agents (to improve learning efficiency)

### Algorithms in this Category

| Algorithm | Base Algorithm | Action Space | Task Modes |
|-----------|---------------|--------------|------------|
| IPPO | PPO | Discrete & Continuous | All |
| IDDPG | DDPG | Continuous | All |
| IA2C | A2C | Discrete & Continuous | All |
| IQL | DQN/DRQN | Discrete | All |
| ITRPO | TRPO | Discrete & Continuous | All |

### Implementation Flow

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1"
    participant Agent2 as "Agent 2"
    participant Env as "Environment"
    
    Agent1->>Env: Select action based on local observation
    Agent2->>Env: Select action based on local observation
    Env->>Agent1: Return observation, reward
    Env->>Agent2: Return observation, reward
    Agent1->>Agent1: Update policy independently
    Agent2->>Agent2: Update policy independently
    
    Note over Agent1,Agent2: No information sharing between agents
```

Sources:
- docs/source/algorithm/ppo_family.rst:72-164
- docs/source/algorithm/ddpg_family.rst:59-202
- docs/source/algorithm/a2c_family.rst:63-182
- docs/source/algorithm/jointQ_family.rst:75-180
- docs/source/algorithm/trpo_family.rst:86-214
- docs/source/intro_marl/survey.rst:180-195

## Centralized Critic Algorithms

Centralized Critic (CC) algorithms follow the Centralized Training with Decentralized Execution (CTDE) paradigm. These algorithms use a centralized critic that has access to global information during training, while maintaining decentralized policies that only require local observations during execution.

### Key Characteristics

- **Learning Approach**: Uses a centralized critic with access to global information for training
- **Information Sharing**: Agents share information (observations, actions) during training
- **Execution**: Decentralized execution using only local observations
- **Applicability**: Suitable for all task modes (cooperative, collaborative, competitive, mixed)

### Algorithms in this Category

| Algorithm | Base Algorithm | Action Space | Task Modes | Special Features |
|-----------|---------------|--------------|------------|------------------|
| MAPPO | PPO | Discrete & Continuous | All | Centralized value function |
| MADDPG | DDPG | Continuous | All | Centralized Q-function |
| MAA2C | A2C | Discrete & Continuous | All | Centralized value function |
| COMA | A2C | Discrete | All | Counterfactual advantage estimation |
| HAPPO | PPO | Discrete & Continuous | Cooperative & Collaborative | Sequential policy updates |
| MATRPO | TRPO | Discrete & Continuous | All | Centralized value function |
| HATRPO | TRPO | Discrete & Continuous | Cooperative & Collaborative | Sequential policy updates |

### Implementation Flow

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1"
    participant Agent2 as "Agent 2"
    participant CentralCritic as "Centralized Critic"
    participant Env as "Environment"
    
    Agent1->>Env: Select action based on local observation
    Agent2->>Env: Select action based on local observation
    Env->>Agent1: Return observation, reward
    Env->>Agent2: Return observation, reward
    
    Agent1-->>CentralCritic: Share observation, action
    Agent2-->>CentralCritic: Share observation, action
    Note over CentralCritic: Compute centralized value function<br>using global information
    
    CentralCritic-->>Agent1: Provide critic value/advantage
    CentralCritic-->>Agent2: Provide critic value/advantage
    
    Agent1->>Agent1: Update policy using critic value
    Agent2->>Agent2: Update policy using critic value
```

Sources:
- docs/source/algorithm/ppo_family.rst:221-342
- docs/source/algorithm/ppo_family.rst:514-669
- docs/source/algorithm/ddpg_family.rst:212-348
- docs/source/algorithm/a2c_family.rst:186-292
- docs/source/algorithm/a2c_family.rst:311-426
- docs/source/algorithm/trpo_family.rst:232-343
- docs/source/algorithm/trpo_family.rst:363-524
- docs/source/intro_marl/survey.rst:206-232

## Value Decomposition Algorithms

Value Decomposition (VD) algorithms are designed specifically for cooperative and collaborative tasks. They decompose the team's joint value function into individual agent value functions, enabling more efficient credit assignment.

### Key Characteristics

- **Learning Approach**: Decomposes joint value function into individual agent value functions
- **Information Sharing**: Agents share value functions during training
- **Credit Assignment**: Explicit mechanism for assigning credit to individual agents
- **Applicability**: Limited to cooperative and collaborative task modes
- **Value Mixing**: Uses various approaches to combine individual values (sum, monotonic networks)

### Algorithms in this Category

| Algorithm | Base Algorithm | Action Space | Task Modes | Mixing Approach |
|-----------|---------------|--------------|------------|-----------------|
| VDPPO | PPO | Discrete & Continuous | Cooperative & Collaborative | Neural network mixer |
| FACMAC | DDPG | Continuous | Cooperative & Collaborative | Q-value mixing |
| VDA2C | A2C | Discrete & Continuous | Cooperative & Collaborative | Value function mixing |
| VDN | DQN | Discrete | Cooperative & Collaborative | Simple summation |
| QMIX | DQN | Discrete | Cooperative & Collaborative | Monotonic network mixing |

### Implementation Flow

```mermaid
sequenceDiagram
    participant Agent1 as "Agent 1"
    participant Agent2 as "Agent 2"
    participant Mixer as "Value Mixer"
    participant Env as "Environment"
    
    Agent1->>Env: Select action based on local observation
    Agent2->>Env: Select action based on local observation
    Env->>Agent1: Return observation, reward
    Env->>Agent2: Return observation, reward
    
    Agent1-->>Mixer: Provide individual value function
    Agent2-->>Mixer: Provide individual value function
    
    Note over Mixer: Combine individual values into<br>joint team value function
    
    Mixer-->>Agent1: Backpropagate gradients based on contribution
    Mixer-->>Agent2: Backpropagate gradients based on contribution
    
    Agent1->>Agent1: Update policy using mixed value
    Agent2->>Agent2: Update policy using mixed value
```

Sources:
- docs/source/algorithm/ppo_family.rst:362-508
- docs/source/algorithm/ddpg_family.rst:352-502
- docs/source/algorithm/a2c_family.rst:447-579
- docs/source/algorithm/jointQ_family.rst:184-306
- docs/source/algorithm/jointQ_family.rst:310-465
- docs/source/intro_marl/survey.rst:234-256

## Applicable Scenarios and Selection Guidelines

Selecting the right algorithm category depends on the task characteristics, action space, and computational requirements.

### Task Mode Compatibility

```mermaid
graph TD
    TaskType["Task Mode"] --> Cooperative["Cooperative"]
    TaskType --> Collaborative["Collaborative"]
    TaskType --> Competitive["Competitive"] 
    TaskType --> Mixed["Mixed"]
    
    Cooperative --> IL["Independent Learning"]
    Cooperative --> CC["Centralized Critic"]
    Cooperative --> VD["Value Decomposition"]
    
    Collaborative --> IL
    Collaborative --> CC
    Collaborative --> VD
    
    Competitive --> IL
    Competitive --> CC
    
    Mixed --> IL
    Mixed --> CC
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

### Selection Guidelines

| Consideration | Independent Learning | Centralized Critic | Value Decomposition |
|---------------|---------------------|-------------------|---------------------|
| **Task Mode** | All | All | Only cooperative/collaborative |
| **Action Space** | Both discrete and continuous | Both discrete and continuous | Primarily discrete, some continuous |
| **Information Sharing** | None | High | Medium |
| **Credit Assignment** | None | Implicit | Explicit |
| **Complexity** | Low | Medium | High |
| **Performance** | Baseline | Good on all tasks | Best for cooperative tasks |
| **Sample Efficiency** | Lower | Medium | Higher |

Sources:
- docs/source/intro_marl/survey.rst:108-147
- docs/source/intro_marl/survey.rst:180-256
- docs/source/algorithm/ppo_family.rst:106-132
- docs/source/algorithm/ppo_family.rst:252-297
- docs/source/algorithm/ppo_family.rst:434-448
- docs/source/algorithm/ddpg_family.rst:128-139
- docs/source/algorithm/ddpg_family.rst:274-290
- docs/source/algorithm/ddpg_family.rst:417-433

## Implementation Structure in MARLlib

MARLlib implements these algorithm categories through a modular architecture that separates agent models, training procedures, and environment interactions.

### Core Implementation Components

```mermaid
graph TD
    AlgoRegistry["AlgoRegistry"] --> IL["Independent Learning"]
    AlgoRegistry --> CC["Centralized Critic"]
    AlgoRegistry --> VD["Value Decomposition"]
    
    IL --> IL_Model["Independent Models"]
    IL --> IL_Loss["Independent Loss Functions"]
    IL --> IL_Postproc["Independent Postprocessing"]
    
    CC --> CC_Model["Centralized Critic Models"]
    CC --> CC_Loss["Centralized Critic Loss"]
    CC --> CC_Postproc["Centralized Critic Postprocessing"]
    
    VD --> VD_Model["Value Decomposition Models"]
    VD --> VD_Loss["Value Mixing Loss"]
    VD --> VD_Postproc["Value Mixing Postprocessing"]
    
    IL_Model --> BaseMLP["BaseMLP / BaseRNN"]
    CC_Model --> CCMLP["CentralizedCriticMLP / CentralizedCriticRNN"]
    VD_Model --> VDMLP["ValueDecompMLP / ValueDecompRNN"]
    
    IL_Loss --> IndLoss["Independent Learning Loss Functions"]
    CC_Loss --> CCLoss["central_critic_*_loss"]
    VD_Loss --> VDLoss["value_mix_*_loss"]
    
    IL_Postproc --> IndPostproc["default_postprocessing"]
    CC_Postproc --> CCPostproc["centralized_critic_postprocessing"]
    VD_Postproc --> VDPostproc["value_mixing_postprocessing"]
    
    classDef default fill:#fff,stroke:#333,stroke-width:1px
```

### Algorithm Registration and Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant AlgoRegistry as "Algorithm Registry"
    participant ModelBuilder as "Model Builder"
    participant LossFn as "Loss Functions"
    participant Config as "Configuration"
    
    User->>AlgoRegistry: Select algorithm category (IL/CC/VD)
    AlgoRegistry->>ModelBuilder: Build appropriate model
    
    alt Independent Learning
        ModelBuilder->>LossFn: Use independent learning loss
    else Centralized Critic
        ModelBuilder->>LossFn: Use centralized critic loss
    else Value Decomposition
        ModelBuilder->>LossFn: Use value mixing loss
    end
    
    LossFn->>Config: Build algorithm configuration
    Config->>User: Return configured algorithm
```

Sources:
- docs/source/algorithm/ppo_family.rst:203-216
- docs/source/algorithm/ppo_family.rst:345-359
- docs/source/algorithm/ppo_family.rst:496-505
- docs/source/algorithm/ddpg_family.rst:187-196
- docs/source/algorithm/ddpg_family.rst:329-343
- docs/source/algorithm/ddpg_family.rst:481-498
- docs/source/algorithm/a2c_family.rst:175-179
- docs/source/algorithm/a2c_family.rst:294-307
- docs/source/algorithm/a2c_family.rst:565-575
- docs/source/intro_marl/survey.rst:175-256

## Summary

MARLlib provides a comprehensive taxonomy of MARL algorithms, categorized into three main approaches:

1. **Independent Learning (IL)** algorithms treat each agent as an independent learner with no information sharing, applicable to all task modes.

2. **Centralized Critic (CC)** algorithms leverage global information during training while maintaining decentralized execution, suitable for all task modes and providing better coordination.

3. **Value Decomposition (VD)** algorithms decompose the team's joint value function for efficient credit assignment, offering superior performance in cooperative and collaborative settings.

Understanding these categories helps researchers and practitioners select the appropriate algorithm based on task characteristics, action space requirements, and computational constraints. Each category extends standard reinforcement learning algorithms (PPO, DDPG, A2C, etc.) to the multi-agent domain with specific adaptations to address the challenges of multi-agent learning.

---

# Page: Independent Learning Algorithms

# Independent Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)

</details>



This page documents Independent Learning (IL) algorithms in MARLlib, a comprehensive multi-agent reinforcement learning library built on Ray and RLlib. Independent Learning represents a category of multi-agent reinforcement learning algorithms where each agent learns its own policy independently without explicit information sharing during training. For information about other algorithm categories such as Centralized Critic (CC) approaches, see [Centralized Critic Algorithms](#3.3), and for Value Decomposition (VD) methods, see [Value Decomposition Algorithms](#3.4).

## Overview of Independent Learning

Independent Learning algorithms treat each agent as a standalone entity that observes the environment, takes actions, and updates its policy based on its own experiences. These algorithms essentially apply single-agent reinforcement learning methods to multi-agent settings by training each agent independently.

```mermaid
graph TD
    subgraph "Independent Learning Paradigm"
        Env["Environment"] --> Obs1["Observations for Agent 1"]
        Env --> Obs2["Observations for Agent 2"]
        Env --> ObsN["Observations for Agent N"]
        
        Obs1 --> Agent1["Agent 1 Policy"]
        Obs2 --> Agent2["Agent 2 Policy"]
        ObsN --> AgentN["Agent N Policy"]
        
        Agent1 --> Action1["Action 1"]
        Agent2 --> Action2["Action 2"]
        AgentN --> ActionN["Action N"]
        
        Action1 --> Env
        Action2 --> Env
        ActionN --> Env
        
        Reward["Rewards"] --> Agent1
        Reward --> Agent2
        Reward --> AgentN
    end
```

Sources: [docs/source/algorithm/ppo_family.rst:72-136](). [docs/source/algorithm/a2c_family.rst:63-140](). [docs/source/algorithm/ddpg_family.rst:59-137]()

### Key Characteristics of Independent Learning Algorithms

1. **Decentralized learning**: Each agent learns independently without knowledge of other agents' policies
2. **No information sharing**: Agents don't explicitly share observations, actions, or other information during training
3. **Simplicity**: Straightforward extension of single-agent RL algorithms to multi-agent settings
4. **Versatility**: Applicable to cooperative, collaborative, competitive, and mixed task modes

IL algorithms in MARLlib are implemented with flexibility for optional knowledge sharing (parameter sharing) across agents, which can improve learning efficiency in certain scenarios.

## IL Algorithms in MARLlib

MARLlib provides several Independent Learning algorithms:

| Algorithm | Full Name | Action Space | Policy Type | Learning Type |
|-----------|-----------|--------------|-------------|---------------|
| IPPO | Independent Proximal Policy Optimization | Discrete/Continuous | Stochastic | On-policy |
| IA2C | Independent Advanced Actor-Critic | Discrete/Continuous | Stochastic | On-policy |
| IDDPG | Independent Deep Deterministic Policy Gradient | Continuous | Deterministic | Off-policy |
| IQL | Independent Q-Learning | Discrete | Stochastic | Off-policy |
| ITRPO | Independent Trust Region Policy Optimization | Discrete/Continuous | Stochastic | On-policy |

Sources: [docs/source/algorithm/ppo_family.rst:102-132](). [docs/source/algorithm/a2c_family.rst:92-120](). [docs/source/algorithm/ddpg_family.rst:89-116](). [docs/source/algorithm/jointQ_family.rst:100-128](). [docs/source/algorithm/trpo_family.rst:116-145]()

### Implementation Architecture

The following diagram illustrates how Independent Learning algorithms are implemented in MARLlib:

```mermaid
graph TD
    subgraph "MARLlib IL Algorithm Implementation"
        RunIL["run_il.py: Execution Controller"]
        Models["Model Classes (BaseMLP, BaseRNN)"]
        AlgoScripts["Algorithm Scripts (IPPO, IA2C, IDDPG, etc.)"]
        PolicyReg["Policy Registry"]
        EnvReg["Environment Registry"]
        
        RunIL --> |"initializes environment"| EnvReg
        RunIL --> |"registers policies"| PolicyReg
        RunIL --> |"builds models"| Models
        RunIL --> |"executes"| AlgoScripts
        
        AlgoScripts --> |"uses"| Models
        AlgoScripts --> |"interacts with"| EnvReg
        
        RunIL --> Ray["Ray Framework"]
        Ray --> RLlib["RLlib Trainer"]
    end
```

Sources: [marllib/marl/algos/run_il.py:36-157](). [marllib/marl/__init__.py:156-201]()

## IL Algorithm Variants

### IPPO (Independent Proximal Policy Optimization)

IPPO is the multi-agent extension of the Proximal Policy Optimization (PPO) algorithm, where each agent independently follows the PPO training pipeline.

#### Workflow

In IPPO, each agent:
1. Collects experiences from the environment
2. Computes advantages using its own value function
3. Updates its policy using the PPO clipped objective
4. Updates its value function to better estimate returns

```mermaid
graph LR
    subgraph "IPPO Workflow"
        Env["Environment"]
        PolicyA["Agent A Policy (π_A)"]
        ValueA["Agent A Value Fn (V_A)"]
        PolicyB["Agent B Policy (π_B)"]
        ValueB["Agent B Value Fn (V_B)"]
        
        Env --> |"observation_A"| PolicyA
        Env --> |"observation_B"| PolicyB
        
        PolicyA --> |"action_A"| Env
        PolicyB --> |"action_B"| Env
        
        Env --> |"reward_A"| ValueA
        Env --> |"reward_B"| ValueB
        
        ValueA --> |"advantage_A"| PolicyA
        ValueB --> |"advantage_B"| PolicyB
    end
```

Sources: [docs/source/algorithm/ppo_family.rst:72-136](). [docs/source/images/ippo.png]()

#### Mathematical Formulation

For a single agent, IPPO follows the standard PPO update:

Policy objective:
```
L(o, u, θ_k, θ) = min(
    (π_θ(u|o) / π_θ_k(u|o)) * A^π_θ_k(o, u),
    clip((π_θ(u|o) / π_θ_k(u|o)), 1-ε, 1+ε) * A^π_θ_k(o, u)
)
```

Value function update:
```
φ_{k+1} = arg min_φ (1/|D_k|T) * ∑_τ ∑_t (V_φ(o_t) - R̂_t)²
```

Where:
- `o` is the local observation
- `u` is the action
- `A` is the advantage estimate
- `π_θ` is the policy function
- `V_φ` is the critic function
- `ε` is the clipping parameter

Sources: [docs/source/algorithm/ppo_family.rst:156-200](). 

#### Implementation Details

In MARLlib, IPPO is implemented as a wrapper around RLlib's PPO algorithm with modifications for multi-agent settings:

```
SGD iteration implementation:
- MultiGPUTrainOneStep
- learn_on_loaded_batch
```

Key hyperparameters can be found in:
- `marl/algos/hyperparams/common/ppo`
- `marl/algos/hyperparams/fintuned/env/ppo`

Sources: [docs/source/algorithm/ppo_family.rst:203-217]()

### IA2C (Independent Advanced Actor-Critic)

IA2C applies the Advanced Actor-Critic (A2C) algorithm independently to each agent in a multi-agent setting.

#### Workflow

Each agent in IA2C:
1. Observes the environment and selects actions based on its policy
2. Uses its own critic to estimate state values
3. Updates policy based on advantage estimates
4. Updates critic to better predict returns

```mermaid
graph TD
    subgraph "IA2C Workflow"
        Env["Environment"]
        ObsA["Observations_A"]
        ObsB["Observations_B"]
        ActorA["Actor_A (Policy)"]
        ActorB["Actor_B (Policy)"]
        CriticA["Critic_A (Value Fn)"]
        CriticB["Critic_B (Value Fn)"]
        ActionA["Action_A"]
        ActionB["Action_B"]
        AdvA["Advantage_A"]
        AdvB["Advantage_B"]
        
        Env --> ObsA
        Env --> ObsB
        
        ObsA --> ActorA
        ObsA --> CriticA
        ObsB --> ActorB
        ObsB --> CriticB
        
        ActorA --> ActionA
        ActorB --> ActionB
        
        ActionA --> Env
        ActionB --> Env
        
        CriticA --> AdvA
        CriticB --> AdvB
        
        AdvA --> |"Update"| ActorA
        AdvB --> |"Update"| ActorB
    end
```

Sources: [docs/source/algorithm/a2c_family.rst:63-140](). [docs/source/images/ia2c.png]()

#### Mathematical Formulation

For each agent, the A2C update follows:

Value function learning:
```
φ_{k+1} = arg min_φ (1/|D_k|T) * ∑_τ ∑_t (V_φ(o_t) - R̂_t)²
```

Advantage estimation:
```
A_t = r_{t+1} + λV_φ(o_{t+1}) - V_φ(o_t)
```

Policy gradient:
```
∇_θJ(θ) ∝ ∑_{t=0}^{T-1} ∇_θ log π_θ(u_t|o_t) * A_t
```

Where:
- `o` is the local observation
- `u` is the action
- `A` is the advantage
- `π_θ` is the policy function
- `V_φ` is the value function

Sources: [docs/source/algorithm/a2c_family.rst:141-170]()

#### Implementation Details

IA2C uses vanilla A2C implementation from RLlib:

Key hyperparameter locations:
- `marl/algos/hyperparams/common/a2c`
- `marl/algos/hyperparams/fintuned/env/a2c`

Sources: [docs/source/algorithm/a2c_family.rst:172-180]()

### IDDPG (Independent Deep Deterministic Policy Gradient)

IDDPG extends the Deep Deterministic Policy Gradient (DDPG) algorithm to multi-agent settings, focusing on continuous control problems.

#### Workflow

Each agent in IDDPG:
1. Observes the environment state
2. Selects deterministic actions via its policy network
3. Receives rewards and transitions to new states
4. Updates Q-function and policy network using off-policy samples

```mermaid
graph TD
    subgraph "IDDPG Workflow"
        Env["Environment"]
        ObsA["Observation_A"]
        ObsB["Observation_B"]
        PolicyA["Policy_A (Actor)"]
        PolicyB["Policy_B (Actor)"]
        QA["Q-network_A (Critic)"]
        QB["Q-network_B (Critic)"]
        ActionA["Action_A"]
        ActionB["Action_B"]
        ReplayA["Replay Buffer_A"]
        ReplayB["Replay Buffer_B"]
        
        Env --> ObsA
        Env --> ObsB
        
        ObsA --> PolicyA
        ObsB --> PolicyB
        
        PolicyA --> ActionA
        PolicyB --> ActionB
        
        ActionA --> Env
        ActionB --> Env
        
        ObsA --> QA
        ObsB --> QB
        
        ActionA --> QA
        ActionB --> QB
        
        Env --> |"reward_A, next_obs_A"| ReplayA
        Env --> |"reward_B, next_obs_B"| ReplayB
        
        ReplayA --> |"sample batch"| QA
        ReplayA --> |"sample batch"| PolicyA
        
        ReplayB --> |"sample batch"| QB
        ReplayB --> |"sample batch"| PolicyB
    end
```

Sources: [docs/source/algorithm/ddpg_family.rst:59-137](). [docs/source/images/iddpg.png]()

#### Mathematical Formulation

Q-learning update:
```
L(φ, D) = E_{(o,u,r,o',d)∼D}[ (Q_φ(o,u) - (r + γ(1-d)Q_φ_targ(o', μ_θ_targ(o'))))² ]
```

Policy update:
```
max_θ E_{o∼D}[ Q_φ(o, μ_θ(o)) ]
```

Where:
- `o` is the local observation
- `u` is the action
- `r` is the reward
- `d` indicates termination
- `γ` is the discount factor
- `μ_θ` is the policy function
- `Q_φ` is the Q-function

Sources: [docs/source/algorithm/ddpg_family.rst:142-180]()

#### Implementation Details

IDDPG extends RLlib's DDPG implementation to be compatible with recurrent neural networks:

Main components:
- `build_rnnddpg_models_and_action_dist`
- `DDPG_RNN_TorchModel`
- `episode_execution_plan`
- `ddpg_actor_critic_loss`

Key hyperparameter locations:
- `marl/algos/hyperparams/common/ddpg`
- `marl/algos/hyperparams/fintuned/env/ddpg`

Sources: [docs/source/algorithm/ddpg_family.rst:186-202](). [marllib/marl/algos/core/IL/ddpg.py:51-538]()

### Other IL Algorithms

MARLlib also implements IQL (Independent Q-Learning) and ITRPO (Independent Trust Region Policy Optimization) following similar independent learning patterns adapted from their single-agent counterparts.

## Common Implementation Structure

All IL algorithms in MARLlib follow a common implementation structure, handled by the `run_il.py` module:

```mermaid
flowchart TD
    subgraph "IL Algorithm Execution Flow"
        Start["Start run_il()"]
        InitRay["Initialize Ray"]
        GetEnvInfo["Extract environment info"]
        SpaceCheck["Check action space compatibility"]
        PolicyMap["Set up policy mapping"]
        BuildConfig["Build experiment config"]
        RegisterAlgo["Register with POlICY_REGISTRY"]
        RunAlgo["Execute algorithm"]
        Shutdown["Shutdown Ray"]
        
        Start --> InitRay
        InitRay --> GetEnvInfo
        GetEnvInfo --> SpaceCheck
        SpaceCheck --> PolicyMap
        PolicyMap --> BuildConfig
        BuildConfig --> RegisterAlgo
        RegisterAlgo --> RunAlgo
        RunAlgo --> Shutdown
    end
```

Sources: [marllib/marl/algos/run_il.py:36-157]()

### Policy Sharing Options

MARLlib supports three policy sharing strategies for IL algorithms:

1. **All** (`share_policy="all"`): All agents share the same policy
2. **Group** (`share_policy="group"`): Agents are grouped by team, with each team sharing a policy
3. **Individual** (`share_policy="individual"`): Each agent has its own policy

```mermaid
graph TD
    subgraph "Policy Sharing Strategies"
        ILAlgo["IL Algorithm"]
        
        ILAlgo --> AllShare["All Share"]
        ILAlgo --> GroupShare["Group Share"]
        ILAlgo --> NoShare["Individual Policies"]
        
        AllShare --> |"default_policy or shared_policy"| AllAgents["All agents use same policy"]
        
        GroupShare --> |"policy_team1"| Team1["Team 1 agents"]
        GroupShare --> |"policy_team2"| Team2["Team 2 agents"]
        
        NoShare --> |"policy_0"| Agent0["Agent 0"]
        NoShare --> |"policy_1"| Agent1["Agent 1"]
        NoShare --> |"policy_n"| AgentN["Agent n"]
    end
```

Sources: [marllib/marl/algos/run_il.py:66-118]()

## Integration with MARLlib

IL algorithms are integrated into the MARLlib framework via the following key components:

```mermaid
graph TD
    subgraph "MARLlib Integration"
        marl["marl/__init__.py: Entry Point"]
        algos["algos: Algorithm module"]
        models["models: Neural network models"]
        runIL["run_il.py: IL execution"]
        scripts["scripts: Algorithm implementations"]
        policy["POlICY_REGISTRY: Algorithm registry"]
        
        marl --> |"exposes"| algos
        marl --> |"exposes"| models
        
        algos --> runIL
        algos --> scripts
        algos --> policy
        
        runIL --> scripts
        scripts --> policy
        
        models --> |"provides"| BaseRNN["BaseRNN: RNN policy model"]
        models --> |"provides"| BaseMLP["BaseMLP: MLP policy model"]
    end
```

Sources: [marllib/marl/__init__.py:156-201](). [marllib/marl/__init__.py:226-334]()

## Usage Considerations

### When to Use IL Algorithms

IL algorithms are suitable for:

1. Simpler multi-agent problems where coordination is not crucial
2. Scenarios where agents have similar roles and can share parameters
3. Problems where decentralized execution is required
4. Cases where computational efficiency is important

### Limitations

IL algorithms have some limitations:

1. They don't explicitly model interactions between agents
2. They may struggle in highly coordinated tasks
3. They can be unstable in non-stationary environments (where other agents' policies are changing)
4. They don't leverage shared information that could improve learning

For tasks requiring coordination or credit assignment, consider using [Centralized Critic Algorithms](#3.3) or [Value Decomposition Algorithms](#3.4).

## Summary

Independent Learning algorithms represent a straightforward approach to multi-agent reinforcement learning by applying single-agent algorithms independently to each agent. MARLlib implements several IL variants (IPPO, IA2C, IDDPG, IQL, ITRPO) with flexible policy sharing options.

These algorithms serve as strong baselines for multi-agent reinforcement learning problems and can be effective for a wide range of tasks, especially when coordination is not critical or when decentralized execution is required.

Sources: [docs/source/algorithm/ppo_family.rst:72-136](). [docs/source/algorithm/a2c_family.rst:63-140](). [docs/source/algorithm/ddpg_family.rst:59-137](). [docs/source/algorithm/trpo_family.rst:116-145]()

---

# Page: Centralized Critic Algorithms

# Centralized Critic Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/facmac.png](docs/source/images/facmac.png)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)
- [marllib/marl/algos/scripts/__init__.py](marllib/marl/algos/scripts/__init__.py)
- [marllib/marl/algos/scripts/coma.py](marllib/marl/algos/scripts/coma.py)
- [marllib/marl/algos/scripts/facmac.py](marllib/marl/algos/scripts/facmac.py)
- [marllib/marl/algos/scripts/happo.py](marllib/marl/algos/scripts/happo.py)
- [marllib/marl/algos/scripts/hatrpo.py](marllib/marl/algos/scripts/hatrpo.py)
- [marllib/marl/algos/scripts/maa2c.py](marllib/marl/algos/scripts/maa2c.py)
- [marllib/marl/algos/scripts/maddpg.py](marllib/marl/algos/scripts/maddpg.py)
- [marllib/marl/algos/scripts/mappo.py](marllib/marl/algos/scripts/mappo.py)
- [marllib/marl/algos/scripts/matrpo.py](marllib/marl/algos/scripts/matrpo.py)
- [marllib/marl/algos/scripts/vda2c.py](marllib/marl/algos/scripts/vda2c.py)
- [marllib/marl/algos/scripts/vdn_qmix_iql.py](marllib/marl/algos/scripts/vdn_qmix_iql.py)
- [marllib/marl/algos/scripts/vdppo.py](marllib/marl/algos/scripts/vdppo.py)
- [marllib/marl/algos/utils/centralized_critic.py](marllib/marl/algos/utils/centralized_critic.py)
- [marllib/marl/models/zoo/encoder/base_encoder.py](marllib/marl/models/zoo/encoder/base_encoder.py)
- [marllib/marl/models/zoo/encoder/cc_encoder.py](marllib/marl/models/zoo/encoder/cc_encoder.py)
- [marllib/marl/models/zoo/mlp/base_mlp.py](marllib/marl/models/zoo/mlp/base_mlp.py)
- [marllib/marl/models/zoo/mlp/cc_mlp.py](marllib/marl/models/zoo/mlp/cc_mlp.py)
- [marllib/marl/models/zoo/mlp/jointQ_mlp.py](marllib/marl/models/zoo/mlp/jointQ_mlp.py)
- [marllib/marl/models/zoo/rnn/base_rnn.py](marllib/marl/models/zoo/rnn/base_rnn.py)
- [marllib/marl/models/zoo/rnn/cc_rnn.py](marllib/marl/models/zoo/rnn/cc_rnn.py)
- [marllib/marl/models/zoo/rnn/jointQ_rnn.py](marllib/marl/models/zoo/rnn/jointQ_rnn.py)

</details>



This page documents the centralized critic family of algorithms in MARLlib. Centralized critic algorithms represent a paradigm in multi-agent reinforcement learning (MARL) that employs the centralized training and decentralized execution (CTDE) approach, where agents have access to global information during training but act based only on local observations during execution.

For independent learning algorithms that don't utilize centralization, see [Independent Learning Algorithms](#3.2). For value decomposition approaches, see [Value Decomposition Algorithms](#3.4).

## Centralized Critic Algorithm Overview

Centralized critic algorithms address one of the core challenges in MARL: while agents must act based on their local observations during execution, they can benefit from global information during training. These algorithms provide each agent with two networks:

1. **Policy network (Actor)**: Takes only the agent's local observation as input and outputs actions
2. **Centralized value function (Critic)**: Takes global information (e.g., all observations, state, other agents' actions) and estimates the expected return

This approach helps mitigate the non-stationarity problem in MARL, where the environment becomes non-stationary from each agent's perspective as other agents learn and change their policies.

```mermaid
graph TD
    subgraph "Centralized Critic Architecture"
        A["Agent Policy Networks"] -->|"Local Observations (o_i)"|B["Action Selection (a_i)"]
        
        C["Centralized Critic"] -->|"Evaluates Policies"|A
        
        D["Global State (s)"] -->C
        E["All Agents' Observations (o_1,...,o_n)"] -->C
        F["All Agents' Actions (a_1,...,a_n)"] -->C
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- `docs/source/algorithm/ppo_family.rst`
- `docs/source/algorithm/ddpg_family.rst`
- `docs/source/algorithm/a2c_family.rst`
- `marllib/marl/algos/utils/centralized_critic.py`

## Implementation in MARLlib

In MARLlib, centralized critic algorithms are implemented with a modular architecture. The centralized critic algorithms all share a similar structure but differ in their specific learning and update mechanisms.

```mermaid
graph TD
    subgraph "MARLlib Centralized Critic Implementation"
        Start["`User sets up centralized critic algorithm
        algos.mappo(...)`"] --> RunCC["run_cc function"]
        RunCC --> ModelRegistration["Register centralized critic model"]
        ModelRegistration --> PolicyMapping["Configure policy mapping"]
        PolicyMapping --> AlgorithmsSetup["Set up algorithm-specific configurations"]
        AlgorithmsSetup --> RayTune["Ray Tune execution"]
        RayTune --> Results["Training Results"]
    end
    
    style Start fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunCC fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelRegistration fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PolicyMapping fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AlgorithmsSetup fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RayTune fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Results fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- `marllib/marl/algos/run_cc.py`
- `marllib/marl/__init__.py`
- `marllib/marl/algos/scripts/mappo.py`
- `marllib/marl/algos/scripts/maddpg.py`
- `marllib/marl/algos/scripts/happo.py`

The main model components for centralized critic algorithms in MARLlib include:

```mermaid
graph LR
    subgraph "Centralized Critic Model Components"
        BaseEncoder["BaseEncoder"] --> CCEncoder["CentralizedEncoder"]
        BaseEncoder --> PolicyEncoder["Policy Encoder"]
        
        PolicyEncoder --> PolicyHead["Policy Head"]
        CCEncoder --> CentralizedCritic["Centralized Critic"]
        
        PolicyHead --> Actions["Actions"]
        CentralizedCritic --> Values["Value Estimation"]
    end
    
    style BaseEncoder fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCEncoder fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PolicyEncoder fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PolicyHead fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CentralizedCritic fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Actions fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Values fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- `marllib/marl/models/zoo/mlp/cc_mlp.py`
- `marllib/marl/models/zoo/rnn/cc_rnn.py`
- `marllib/marl/models/zoo/encoder/cc_encoder.py`

## Supported Centralized Critic Algorithms

MARLlib supports the following centralized critic algorithms:

| Algorithm | Description | Action Space | Task Modes | Policy Type |
|-----------|-------------|--------------|------------|-------------|
| MAPPO | Multi-Agent PPO | Discrete & Continuous | All | On-policy, Stochastic |
| MADDPG | Multi-Agent DDPG | Continuous | All | Off-policy, Deterministic |
| HAPPO | Heterogeneous-Agent PPO | Discrete & Continuous | Cooperative, Collaborative | On-policy, Stochastic |
| MAA2C | Multi-Agent A2C | Discrete & Continuous | All | On-policy, Stochastic |
| COMA | Counterfactual Multi-Agent | Discrete | All | On-policy, Stochastic |
| MATRPO | Multi-Agent TRPO | Discrete & Continuous | All | On-policy, Stochastic |

Sources:
- `docs/source/algorithm/ppo_family.rst`
- `docs/source/algorithm/ddpg_family.rst`
- `docs/source/algorithm/a2c_family.rst`

## MAPPO: Multi-Agent Proximal Policy Optimization

MAPPO extends PPO to the multi-agent setting with a centralized critic. It has demonstrated that on-policy algorithms can achieve comparable performance to various off-policy methods in multi-agent settings.

### Key Features

- Uses a centralized value function for advantage estimation
- Applies PPO's policy clipping mechanism
- Performs well across diverse cooperative tasks
- Can outperform state-of-the-art off-policy methods in challenging scenarios

### Workflow

```mermaid
sequenceDiagram
    participant Agent as "Agent Policy"
    participant Environment as "Environment"
    participant CC as "Centralized Critic"
    
    Note over Agent, CC: Sampling Stage
    Agent->>Environment: Take actions based on local observations
    Environment->>Agent: Return rewards, next observations
    Agent->>CC: Share observations and actions
    
    Note over Agent, CC: Training Stage
    CC->>CC: Compute centralized value function
    CC->>Agent: Calculate advantages
    Agent->>Agent: Update policy with PPO loss
    CC->>CC: Update critic networks
```

### Mathematical Formulation

**Critic learning** (centralized value function):

V(o_t, s_t, u_t^-) estimates the expected return where:
- o_t is the agent's local observation
- s_t is the global state
- u_t^- is the action set of all other agents

**Policy learning** (using clipped surrogate objective):

```
L(o, s, u, u^-, θ_k, θ) = min(
    π_θ(u|o)/π_θ_k(u|o) * A(o, s, u^-),
    clip(π_θ(u|o)/π_θ_k(u|o), 1-ε, 1+ε) * A(o, s, u^-)
)
```

Sources:
- `docs/source/algorithm/ppo_family.rst:221-246`
- `marllib/marl/algos/scripts/mappo.py`

## MADDPG: Multi-Agent Deep Deterministic Policy Gradient

MADDPG extends DDPG to multi-agent settings with a centralized Q-function. It's designed for continuous action spaces and was one of the first algorithms to popularize the centralized training with decentralized execution (CTDE) paradigm in MARL.

### Key Features

- Uses a centralized Q-function that takes all agents' observations and actions
- Works with continuous action spaces
- Applicable to cooperative, competitive, and mixed settings
- Employs a deterministic policy gradient approach

### Workflow

```mermaid
sequenceDiagram
    participant Agent as "Agent Policy"
    participant Environment as "Environment"
    participant CQ as "Centralized Q-Function"
    
    Note over Agent, CQ: Sampling Stage
    Agent->>Environment: Take actions using deterministic policy
    Environment->>Agent: Return rewards, next observations
    Agent->>CQ: Share observations and actions
    
    Note over Agent, CQ: Training Stage
    CQ->>CQ: Compute centralized Q values
    CQ->>Agent: Provide gradients for policy update
    Agent->>Agent: Update policy to maximize Q value
    CQ->>CQ: Update Q-network using Bellman equation
```

### Mathematical Formulation

**Q learning**:

```
L(φ, D) = E[(Q_φ(o, s, u) - (r + γ(1-d)Q_φ_targ(o', s', μ_θ_targ(o'))))²]
```

**Policy learning**:

```
max_θ E[Q_φ(o, s, μ_θ(o))]
```

Where:
- o is the local observation
- s is the global state/joint observations
- u is the joint actions
- μ_θ is the deterministic policy

Sources:
- `docs/source/algorithm/ddpg_family.rst:212-236`
- `marllib/marl/algos/scripts/maddpg.py`

## HAPPO: Heterogeneous-Agent Proximal Policy Optimization

HAPPO builds on MAPPO with a sequential update scheme for agents. It addresses issues with policy sharing and provides theoretical guarantees for trust region learning in MARL.

### Key Features

- Provides theoretical justification for trust region learning in MARL
- Uses a sequential update scheme for agents
- Works well with heterogeneous agents (agents with different observation dimensions)
- Maintains monotonic improvement guarantees

### Workflow

```mermaid
graph TD
    subgraph "HAPPO Update Process"
        A["Sample Trajectories"] --> B["Compute Centralized Value Function"]
        B --> C["Calculate Initial Advantages"]
        C --> D["Sequential Agent Updates"]
        D --> E1["Update Agent 1 Policy"]
        E1 --> E2["Update Agent 2 Policy"]
        E2 --> E3["..."]
        E3 --> E4["Update Agent n Policy"]
        E4 --> F["Update Centralized Critic"]
    end
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E1 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E2 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E3 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E4 fill:#f5f5f5,stroke:#333,stroke-width:1px
    style F fill:#f5f5f5,stroke:#333,stroke-width:1px
```

### Sequential Update Mechanism

The key innovation in HAPPO is its sequential update scheme, where:

1. The first agent's advantage is the original advantage value
2. Subsequent agents' advantages are modified based on previous agents' policy changes
3. This ensures monotonic improvement guarantees across all agents

Sources:
- `docs/source/algorithm/ppo_family.rst:515-536`
- `docs/source/images/happo.png`
- `marllib/marl/algos/scripts/happo.py`

## Code Structure

The centralized critic algorithms in MARLlib share common infrastructure but have algorithm-specific implementations:

```mermaid
graph TD
    subgraph "Centralized Critic Code Structure"
        AlgoInit["marllib/marl/__init__.py: Algorithm Initialization"] --> RunCC["marllib/marl/algos/run_cc.py: Centralized Critic Runner"]
        RunCC --> AlgoScripts["Algorithm-specific Scripts"]
        AlgoScripts --> MAPPO["mappo.py"]
        AlgoScripts --> MADDPG["maddpg.py"]
        AlgoScripts --> HAPPO["happo.py"]
        AlgoScripts --> Others["Other algorithms..."]
        
        RunCC --> ModelRegistration["Model Registration"]
        ModelRegistration --> CCModels["Centralized Critic Models"]
        CCModels --> CCMLP["cc_mlp.py: MLP-based CC"]
        CCModels --> CCRNN["cc_rnn.py: RNN-based CC"]
        
        CCModels --> CentralizedCriticUtils["centralized_critic.py: Utility Functions"]
    end
    
    style AlgoInit fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunCC fill:#f5f5f5,stroke:#333,stroke-width:1px
    style AlgoScripts fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MAPPO fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MADDPG fill:#f5f5f5,stroke:#333,stroke-width:1px
    style HAPPO fill:#f5f5f5,stroke:#333,stroke-width:1px
    style Others fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ModelRegistration fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCModels fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCMLP fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CCRNN fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CentralizedCriticUtils fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources:
- `marllib/marl/__init__.py`
- `marllib/marl/algos/run_cc.py`
- `marllib/marl/models/zoo/mlp/cc_mlp.py`
- `marllib/marl/models/zoo/rnn/cc_rnn.py`

## Key Components

### Centralized Critic Model

The centralized critic models are implemented in two variants:

1. **MLP-based**: `CentralizedCriticMLP` class in [marllib/marl/models/zoo/mlp/cc_mlp.py]()
2. **RNN-based**: `CentralizedCriticRNN` class in [marllib/marl/models/zoo/rnn/cc_rnn.py]()

Both provide:
- A policy network (actor) that takes local observations
- A centralized value function (critic) that takes global information
- Methods for centralized value computation: `central_value_function()`

### Centralized Critic Utility Functions

The centralized critic functionality is supported by utility functions in [marllib/marl/algos/utils/centralized_critic.py](), which include:

- `centralized_critic_postprocessing`: Adds centralized value function predictions to the sample batch
- `CentralizedValueMixin`: A mixin class to add centralized value computation to policies

### Algorithm Runner

The `run_cc` function in [marllib/marl/algos/run_cc.py]() handles:
- Environment and space checking
- Policy mapping configuration
- Ray environment registration
- Configuration of algorithm-specific parameters
- Execution of training via Ray Tune

## Usage Example

To use a centralized critic algorithm in MARLlib:

```python
import marllib as marl

# Initialize environment
env = marl.make_env(environment_name="mpe", 
                    map_name="simple_spread")

# Initialize algorithm
mappo = marl.algos.mappo(hyperparam_source="common")

# Build the model
model = marl.build_model(env, mappo, {"core_arch": "mlp"})

# Train the model
mappo.fit(env, model, stop={"timesteps_total": 1000000})
```

Sources:
- `marllib/marl/__init__.py`
- `marllib/marl/algos/run_cc.py`

## Summary

Centralized critic algorithms provide a powerful framework for multi-agent reinforcement learning by leveraging global information during training while maintaining decentralized execution. MARLlib implements various centralized critic algorithms, each with different characteristics and suitable for different types of environments and tasks.

The centralized critic approach helps address key challenges in MARL such as non-stationarity and credit assignment, making these algorithms effective for a wide range of cooperative, competitive, and mixed multi-agent scenarios.

---

# Page: Value Decomposition Algorithms

# Value Decomposition Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/algorithm/a2c_family.rst](docs/source/algorithm/a2c_family.rst)
- [docs/source/algorithm/ddpg_family.rst](docs/source/algorithm/ddpg_family.rst)
- [docs/source/algorithm/jointQ_family.rst](docs/source/algorithm/jointQ_family.rst)
- [docs/source/algorithm/ppo_family.rst](docs/source/algorithm/ppo_family.rst)
- [docs/source/algorithm/trpo_family.rst](docs/source/algorithm/trpo_family.rst)
- [docs/source/images/happo-update.png](docs/source/images/happo-update.png)
- [docs/source/images/happo.png](docs/source/images/happo.png)
- [docs/source/images/ia2c.png](docs/source/images/ia2c.png)
- [docs/source/images/itrpo.png](docs/source/images/itrpo.png)
- [docs/source/images/matrpo.png](docs/source/images/matrpo.png)
- [docs/source/images/vdppo.png](docs/source/images/vdppo.png)
- [examples/add_new_algorithm.py](examples/add_new_algorithm.py)
- [marllib/marl/__init__.py](marllib/marl/__init__.py)
- [marllib/marl/algos/core/CC/maddpg.py](marllib/marl/algos/core/CC/maddpg.py)
- [marllib/marl/algos/core/IL/ddpg.py](marllib/marl/algos/core/IL/ddpg.py)
- [marllib/marl/algos/core/VD/facmac.py](marllib/marl/algos/core/VD/facmac.py)
- [marllib/marl/algos/core/VD/iql_vdn_qmix.py](marllib/marl/algos/core/VD/iql_vdn_qmix.py)
- [marllib/marl/algos/run_cc.py](marllib/marl/algos/run_cc.py)
- [marllib/marl/algos/run_il.py](marllib/marl/algos/run_il.py)
- [marllib/marl/algos/run_vd.py](marllib/marl/algos/run_vd.py)
- [marllib/marl/algos/scripts/coma.py](marllib/marl/algos/scripts/coma.py)
- [marllib/marl/algos/scripts/facmac.py](marllib/marl/algos/scripts/facmac.py)
- [marllib/marl/algos/scripts/happo.py](marllib/marl/algos/scripts/happo.py)
- [marllib/marl/algos/scripts/hatrpo.py](marllib/marl/algos/scripts/hatrpo.py)
- [marllib/marl/algos/scripts/maa2c.py](marllib/marl/algos/scripts/maa2c.py)
- [marllib/marl/algos/scripts/maddpg.py](marllib/marl/algos/scripts/maddpg.py)
- [marllib/marl/algos/scripts/mappo.py](marllib/marl/algos/scripts/mappo.py)
- [marllib/marl/algos/scripts/matrpo.py](marllib/marl/algos/scripts/matrpo.py)
- [marllib/marl/algos/scripts/vda2c.py](marllib/marl/algos/scripts/vda2c.py)
- [marllib/marl/algos/scripts/vdn_qmix_iql.py](marllib/marl/algos/scripts/vdn_qmix_iql.py)
- [marllib/marl/algos/scripts/vdppo.py](marllib/marl/algos/scripts/vdppo.py)
- [marllib/marl/models/zoo/mlp/ddpg_mlp.py](marllib/marl/models/zoo/mlp/ddpg_mlp.py)
- [marllib/marl/models/zoo/mlp/vd_mlp.py](marllib/marl/models/zoo/mlp/vd_mlp.py)
- [marllib/marl/models/zoo/rnn/ddpg_rnn.py](marllib/marl/models/zoo/rnn/ddpg_rnn.py)
- [marllib/marl/models/zoo/rnn/vd_rnn.py](marllib/marl/models/zoo/rnn/vd_rnn.py)

</details>



This page documents the value decomposition algorithms implemented in MARLlib. Value decomposition is a key approach in multi-agent reinforcement learning (MARL) that allows a team of agents to learn cooperative behaviors by decomposing a global value function into individual agent-specific components. Unlike Independent Learning algorithms ([described here](#3.2)) or Centralized Critic algorithms ([described here](#3.3)), value decomposition algorithms focus on the credit assignment problem - determining each agent's contribution to the team's success.

## Overview of Value Decomposition

Value decomposition algorithms address a fundamental challenge in cooperative multi-agent settings: how to enable agents to make decentralized decisions while maximizing team performance. These algorithms decompose a joint or global value function (team reward) into individual agent value functions, allowing each agent to learn its contribution to the team's success.

```mermaid
graph TD
    subgraph "Value Decomposition Concept"
        TeamValue["Team Value Function"] --> Decomposition["Value Decomposition"]
        Decomposition --> Agent1Value["Agent 1 Value"]
        Decomposition --> Agent2Value["Agent 2 Value"]
        Decomposition --> AgentNValue["Agent N Value"]
        
        Agent1Value --> Agent1["Agent 1 Decision"]
        Agent2Value --> Agent2["Agent 2 Decision"]
        AgentNValue --> AgentN["Agent N Decision"]
        
        Agent1 --> TeamPerformance["Team Performance"]
        Agent2 --> TeamPerformance
        AgentN --> TeamPerformance
    end
```

Sources: 
- [docs/source/algorithm/jointQ_family.rst:381-446]()(QMIX description) 
- [docs/source/algorithm/ddpg_family.rst:413-429]()(FACMAC insights)
- [marllib/marl/__init__.py:218-222]()(VD model handling)

## Value Decomposition Algorithms in MARLlib

MARLlib implements several value decomposition algorithms that apply this concept in different ways. These can be categorized by their underlying base algorithms:

1. **Q-learning based**:
   - VDN (Value Decomposition Networks)
   - QMIX (Monotonic Value Function Factorization)

2. **Actor-Critic based**:
   - VDA2C (Value Decomposition A2C)
   - VDPPO (Value Decomposition PPO)

3. **Deterministic Policy Gradient based**:
   - FACMAC (Factored Multi-Agent Centralized Policy Gradients)

```mermaid
flowchart TD
    subgraph "Value Decomposition Algorithms"
        VD["Value Decomposition"]
        
        VD --> QBased["Q-learning Based"]
        VD --> ACBased["Actor-Critic Based"]
        VD --> DPGBased["Deterministic Policy Gradient Based"]
        
        QBased --> VDN["VDN: Value Decomposition Network"]
        QBased --> QMIX["QMIX: Monotonic Value Function Factorization"]
        
        ACBased --> VDA2C["VDA2C: Value Decomposition A2C"]
        ACBased --> VDPPO["VDPPO: Value Decomposition PPO"]
        
        DPGBased --> FACMAC["FACMAC: Factored Multi-Agent Centralized Policy Gradients"]
    end
```

Sources:
- [marllib/marl/__init__.py:172-199]()(Algorithm categorization)
- [marllib/marl/algos/run_vd.py:24-133]()(Value decomposition algorithm handling)

## Common Characteristics

Value decomposition algorithms in MARLlib share several key characteristics:

| Characteristic | Description |
|----------------|-------------|
| **Task Mode** | Primarily designed for cooperative and collaborative tasks |
| **Information Sharing** | Requires information sharing between agents |
| **Credit Assignment** | Explicitly addresses the credit assignment problem |
| **Mixer Component** | Uses a mixer network to combine individual agent values |
| **Global State** | Often utilizes global state information during training |

Sources:
- [docs/source/algorithm/jointQ_family.rst:233-239]()(Task mode limitations)
- [docs/source/algorithm/ddpg_family.rst:399-404]()(FACMAC task modes)
- [docs/source/algorithm/ppo_family.rst:434-437]()(VDPPO task modes)

## Q-learning Based Value Decomposition

### VDN (Value Decomposition Network)

VDN is one of the simplest value decomposition algorithms that decomposes the joint Q-value as a sum of individual agent Q-values.

```mermaid
graph TD
    subgraph "VDN Architecture"
        Joint["Joint Q-value (Qtot)"] --- Sum["Simple Sum Operation"]
        Sum --> Q1["Agent 1 Q-value"]
        Sum --> Q2["Agent 2 Q-value"]
        Sum --> Qn["Agent n Q-value"]
        
        O1["Agent 1 Observation"] --> Q1
        O2["Agent 2 Observation"] --> Q2
        On["Agent n Observation"] --> Qn
    end
```

**Key Characteristics**:
- **Action Space**: Discrete only
- **Task Mode**: Cooperative and collaborative
- **Mixer**: Simple summation of agent Q-values

**Mathematical Formulation**:

Q-value mixing through summation:
```
Q_tot = ∑(i=1 to n) Q_i
```

Q-learning objective:
```
L(φ, D) = E_τ∼D[(Q_φ^tot - (r + γ(1-d)Q_φ_targ^tot'))^2]
```

Sources:
- [docs/source/algorithm/jointQ_family.rst:186-265]()(VDN description)
- [marllib/marl/algos/run_vd.py:54-68]()(Action space checking)

### QMIX (Monotonic Value Function Factorization)

QMIX extends VDN by using a more complex mixer network that ensures monotonicity in the relationship between individual agent Q-values and the joint Q-value.

```mermaid
graph TD
    subgraph "QMIX Architecture"
        Joint["Joint Q-value (Qtot)"] --- Mixer["Monotonic Mixer Network"]
        Mixer --> Q1["Agent 1 Q-value"]
        Mixer --> Q2["Agent 2 Q-value"]
        Mixer --> Qn["Agent n Q-value"]
        
        State["Global State"] --> Mixer
        
        O1["Agent 1 Observation"] --> Q1
        O2["Agent 2 Observation"] --> Q2
        On["Agent n Observation"] --> Qn
    end
```

**Key Characteristics**:
- **Action Space**: Discrete only
- **Task Mode**: Cooperative and collaborative
- **Mixer**: Neural network with non-negative weights (monotonic constraint)

**Mathematical Formulation**:

Monotonic constraint:
```
∂Q_tot/∂Q_a ≥ 0, ∀a ∈ A
```

Q-value mixing:
```
Q_tot(a, s; φ, ψ) = g_ψ(s, Q_φ1, Q_φ2, ..., Q_φn)
```

Sources:
- [docs/source/algorithm/jointQ_family.rst:379-448]()(QMIX description)
- [marllib/marl/models/zoo/mixer.py]()(Mixer implementation, inferred from the imports)

## Actor-Critic Based Value Decomposition

### VDA2C (Value Decomposition A2C)

VDA2C applies the value decomposition concept to the A2C (Advantage Actor-Critic) algorithm, mixing the critic values of multiple agents.

```mermaid
graph TD
    subgraph "VDA2C Architecture"
        GlobalV["Global Value Function (Vtot)"] --- Mixer["Value Mixer"]
        Mixer --> V1["Agent 1 Value Function"]
        Mixer --> V2["Agent 2 Value Function"]
        Mixer --> Vn["Agent n Value Function"]
        
        State["Global State"] --> Mixer
        
        O1["Agent 1 Observation"] --> V1
        O1 --> P1["Agent 1 Policy"]
        
        O2["Agent 2 Observation"] --> V2
        O2 --> P2["Agent 2 Policy"]
        
        On["Agent n Observation"] --> Vn
        On --> Pn["Agent n Policy"]
        
        GlobalV --> Advantage["Advantage Calculation"]
        Advantage --> P1
        Advantage --> P2
        Advantage --> Pn
    end
```

**Key Characteristics**:
- **Action Space**: Discrete and continuous
- **Task Mode**: Cooperative and collaborative
- **On-policy**: Yes

**Mathematical Formulation**:

Value mixing:
```
V_tot(s, u; φ, ψ) = g_ψ(s, V_φ1, V_φ2, ..., V_φn)
```

Advantage estimation:
```
A_t = r_{t+1} + λV_tot^{t+1} - V_tot^t
```

Sources:
- [docs/source/algorithm/a2c_family.rst:477-541]()(VDA2C description)
- [marllib/marl/algos/scripts/vda2c.py:36-105]()(VDA2C implementation script)

### VDPPO (Value Decomposition PPO)

VDPPO applies the value decomposition concept to the PPO (Proximal Policy Optimization) algorithm.

```mermaid
graph TD
    subgraph "VDPPO Architecture"
        GlobalV["Global Value Function (Vtot)"] --- Mixer["Value Mixer"]
        Mixer --> V1["Agent 1 Value Function"]
        Mixer --> V2["Agent 2 Value Function"]
        Mixer --> Vn["Agent n Value Function"]
        
        State["Global State"] --> Mixer
        
        O1["Agent 1 Observation"] --> V1
        O1 --> P1["Agent 1 Policy"]
        
        O2["Agent 2 Observation"] --> V2
        O2 --> P2["Agent 2 Policy"]
        
        On["Agent n Observation"] --> Vn
        On --> Pn["Agent n Policy"]
        
        GlobalV --> GAE["Generalized Advantage Estimation (GAE)"]
        GAE --> P1
        GAE --> P2
        GAE --> Pn
    end
```

**Key Characteristics**:
- **Action Space**: Discrete and continuous
- **Task Mode**: Cooperative and collaborative
- **On-policy**: Yes
- **Clipped Objective**: Uses PPO's clipped objective

**Mathematical Formulation**:

Value mixing:
```
V_tot(u, s; φ, ψ) = g_ψ(s, V_φ1, V_φ2, ..., V_φn)
```

GAE calculation:
```
A_t = ∑(t=0 to ∞)(γλ)^l δ_{t+l}^{V_tot}
```

Policy loss:
```
L(s, o, u, u^-, θ_k, θ) = min(
    (π_θ(u|o)/π_θ_k(u|o)) * A^{π_θ_k}(s, o, u^-),
    clip((π_θ(u|o)/π_θ_k(u|o)), 1-ε, 1+ε) * A^{π_θ_k}(s, o, u^-)
)
```

Sources:
- [docs/source/algorithm/ppo_family.rst:364-492]()(VDPPO description)
- [marllib/marl/algos/scripts/vdppo.py:36-83]()(VDPPO implementation script)

## Deterministic Policy Gradient Based Value Decomposition

### FACMAC (Factored Multi-Agent Centralized Policy Gradients)

FACMAC is designed for continuous control, using a factorized critic approach that scales better as the number of agents increases.

```mermaid
graph TD
    subgraph "FACMAC Architecture"
        GlobalQ["Global Q-value (Qtot)"] --- Mixer["Q-value Mixer"]
        Mixer --> Q1["Agent 1 Q-value"]
        Mixer --> Q2["Agent 2 Q-value"]
        Mixer --> Qn["Agent n Q-value"]
        
        State["Global State"] --> Mixer
        
        O1["Agent 1 Observation"] --> Q1
        O1 --> P1["Agent 1 Policy"]
        A1["Agent 1 Action"] --> Q1
        P1 --> A1
        
        O2["Agent 2 Observation"] --> Q2
        O2 --> P2["Agent 2 Policy"]
        A2["Agent 2 Action"] --> Q2
        P2 --> A2
        
        On["Agent n Observation"] --> Qn
        On --> Pn["Agent n Policy"]
        An["Agent n Action"] --> Qn
        Pn --> An
        
        GlobalQ --> PolicyGrad["Policy Gradient"]
        PolicyGrad --> P1
        PolicyGrad --> P2
        PolicyGrad --> Pn
    end
```

**Key Characteristics**:
- **Action Space**: Primarily continuous, but can be adapted for discrete
- **Task Mode**: Cooperative and collaborative
- **Off-policy**: Yes
- **Deterministic Policies**: Uses deterministic policies like DDPG

**Mathematical Formulation**:

Q-value mixing:
```
Q_tot(u, s; φ, ψ) = g_ψ(s, Q_φ1, Q_φ2, ..., Q_φn)
```

Q-learning objective:
```
L(φ, ψ, D) = E_(o,s,u,r,o',s',d)∼D[(Q_tot(u,o,s;φ,ψ) - (r + γ(1-d)Q_tot(u',o',s';φ_targ,ψ_targ)))^2]
```

Policy objective:
```
max_θ E_o∼D[Q_φ(o, μ_θ(o))]
```

Sources:
- [docs/source/algorithm/ddpg_family.rst:354-447]()(FACMAC description)
- [marllib/marl/algos/scripts/facmac.py:36-112]()(FACMAC implementation script)
- [marllib/marl/models/zoo/rnn/ddpg_rnn.py:240-247]()(FACMAC mixing value function)

## Implementation in MARLlib

MARLlib implements value decomposition algorithms through a structured framework that separates the algorithm logic from the model architecture and training procedure.

```mermaid
graph TD
    subgraph "MARLlib Value Decomposition Implementation"
        RunVD["run_vd.py - Algorithm Execution"]
        AlgoScripts["Algorithm Scripts (facmac.py, vdppo.py, etc.)"]
        Models["Model Definitions (vd_rnn.py, vd_mlp.py, etc.)"]
        CoreAlgos["Core Algorithm Implementations (facmac.py, etc.)"]
        
        RunVD --> AlgoScripts
        AlgoScripts --> CoreAlgos
        RunVD --> Models
        
        subgraph "Value Decomposition Models"
            BaseModels["Base Models (ValueDecompRNN, ValueDecompMLP)"]
            MixerImpl["Mixer Implementations (QMixer, VDNMixer)"]
            
            BaseModels --> MixerImpl
        end
        
        Models --> BaseModels
    end
```

The implementation follows these key components:

1. **Algorithm Registration**: Value decomposition algorithms are registered in `marllib/marl/__init__.py` and categorized as "VD"

2. **Environment Handling**: `run_vd.py` handles the environment setup, policy mapping, and algorithm execution

3. **Model Architecture**:
   - Base models: `ValueDecompRNN` and `ValueDecompMLP` for different agent architectures
   - Mixer implementations: `QMixer` and `VDNMixer` for different mixing approaches

4. **Algorithm Scripts**: Each algorithm has a dedicated script (e.g., `facmac.py`, `vdppo.py`) that defines the training configuration

5. **Core Implementations**: The actual algorithm logic is implemented in core files like `facmac.py` and `iql_vdn_qmix.py`

Sources:
- [marllib/marl/__init__.py:155-221]()(Algorithm categorization and model building)
- [marllib/marl/algos/run_vd.py:37-213]()(Value decomposition algorithm handling)
- [marllib/marl/models/zoo/rnn/ddpg_rnn.py:100-112]()(Model architecture for FACMAC)
- [marllib/marl/models/zoo/mlp/ddpg_mlp.py:93-104]()(MLP architecture for FACMAC)

## Choosing a Value Decomposition Algorithm

When selecting a value decomposition algorithm in MARLlib, consider these factors:

| Algorithm | Action Space | Learning Type | Base Algorithm | Best For |
|-----------|--------------|---------------|---------------|----------|
| **VDN** | Discrete | Off-policy | Q-Learning | Simple cooperative tasks, baseline |
| **QMIX** | Discrete | Off-policy | Q-Learning | Complex cooperative tasks requiring credit assignment |
| **VDA2C** | Both | On-policy | A2C | Tasks requiring stability and sample efficiency |
| **VDPPO** | Both | On-policy | PPO | Tasks requiring stability and continuous control |
| **FACMAC** | Continuous | Off-policy | DDPG | Continuous control tasks with many agents |

Sources:
- [docs/source/algorithm/jointQ_family.rst:233-265]()(VDN characteristics)
- [docs/source/algorithm/jointQ_family.rst:381-446]()(QMIX characteristics)
- [docs/source/algorithm/a2c_family.rst:475-541]()(VDA2C characteristics)
- [docs/source/algorithm/ppo_family.rst:364-492]()(VDPPO characteristics)
- [docs/source/algorithm/ddpg_family.rst:354-447]()(FACMAC characteristics)

## Code Usage Example

To use a value decomposition algorithm in MARLlib, you would typically follow this pattern:

1. Import the necessary modules
2. Create an environment
3. Select and configure the algorithm
4. Build a model
5. Train the model

The specific algorithm can be selected through the `algos` interface, which automatically handles the algorithm type (in this case, "VD" for value decomposition).

Sources:
- [marllib/marl/__init__.py:227-241]()(Algorithm class)
- [marllib/marl/__init__.py:156-224]()(Building models)
- [marllib/marl/algos/run_vd.py:37-213]()(Running value decomposition algorithms)

## Limitations and Considerations

When using value decomposition algorithms, keep these limitations in mind:

1. **Task Specificity**: Value decomposition algorithms are primarily designed for cooperative and collaborative tasks, not competitive or mixed scenarios.

2. **Action Space Restrictions**:
   - VDN and QMIX only support discrete action spaces
   - FACMAC is primarily for continuous action spaces
   - VDA2C and VDPPO support both

3. **Scalability Concerns**: As the number of agents increases, some algorithms may face scalability challenges:
   - VDN is simple but may struggle with credit assignment in large teams
   - QMIX introduces monotonic constraints that help with scalability
   - FACMAC is specifically designed to scale better with more agents

4. **Implementation Requirements**: Value decomposition algorithms require:
   - A global state or shared information during training
   - A mixer network (except for VDN, which uses simple summation)
   - Shared trajectories across agents

Sources:
- [docs/source/algorithm/jointQ_family.rst:419-420]()(QMIX "you should know" section)
- [docs/source/algorithm/ddpg_family.rst:430-434]()(FACMAC "you should know" section)
- [marllib/marl/algos/run_vd.py:54-74]()(Action space checking)

## Related Pages

- For Independent Learning algorithms, see [Independent Learning Algorithms](#3.2)
- For Centralized Critic algorithms, see [Centralized Critic Algorithms](#3.3)
- For algorithm categories overview, see [Algorithm Categories](#3.1)
- For environment setup, see [Environment System](#2.1)
- For model architecture details, see [Model Architecture](#2.3)

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/CNAME](docs/CNAME)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



This document provides a comprehensive overview of the environment system in MARLlib, a framework for Multi-Agent Reinforcement Learning. Environments are the simulated worlds in which agents interact and learn. This page explains the environment architecture, supported environments, and how to use or extend them within MARLlib. For information about adding new environments, see [Adding New Environments](#4.2).

## Environment Architecture

MARLlib provides a unified interface to various multi-agent reinforcement learning environments. The framework uses a registry system to manage environments, with two main registries:

```mermaid
graph TD
    User["User"] --> MakeEnv["marl.make_env()"]
    
    MakeEnv -->|"Standard Environment"| EnvRegistry["ENV_REGISTRY"]
    MakeEnv -->|"Cooperative Environment"| CoopEnvRegistry["COOP_ENV_REGISTRY"]
    
    EnvRegistry --> EnvClasses["Environment Classes"]
    CoopEnvRegistry --> CoopEnvClasses["Cooperative Environment Classes"]
    
    EnvClasses --> MPE["RLlibMPE"]
    EnvClasses --> SMAC["RLlibSMAC"]
    EnvClasses --> MAMuJoCo["RLlibMAMujoco"]
    EnvClasses --> OtherEnvs["Other Environments..."]
    
    CoopEnvClasses --> MPE_FCOOP["RLlibMPE_FCOOP"]
    CoopEnvClasses --> SMAC_FCOOP["RLlibSMAC_FCOOP"]
    CoopEnvClasses --> Other_FCOOP["Other FCOOP Environments..."]
    
    EnvClasses --> EnvInterface["Common Interface:
    - reset()
    - step(action_dict)
    - get_env_info()
    - close()
    - render()"]
    
    CoopEnvClasses --> CoopStep["Modified step() for 
    global reward distribution"]
```

Sources: [marllib/envs/base_env/__init__.py:23-162](), [marllib/envs/global_reward_env/__init__.py:23-136]()

Each environment class in MARLlib inherits from RLlib's `MultiAgentEnv` and implements a standardized interface while wrapping underlying environment libraries like PettingZoo, Gymnasium, or custom implementations.

## Environment Interface

All environment classes in MARLlib implement these key methods:

1. **reset()**: Initializes environment state and returns initial observations
2. **step(action_dict)**: Processes agent actions and returns observations, rewards, dones, and info
3. **get_env_info()**: Provides metadata about observation space, action space, number of agents, etc.
4. **close()**: Releases resources
5. **render()**: Visualizes the environment (when applicable)

Here's an example of the interface implementation for MPE (Multi-Particle Environment):

```mermaid
classDiagram
    class MultiAgentEnv {
        <<RLlib>>
    }
    
    class RLlibMPE {
        +observation_space
        +action_space
        +agents
        +num_agents
        +env_config
        +reset()
        +step(action_dict)
        +close()
        +render(mode)
        +get_env_info()
    }
    
    MultiAgentEnv <|-- RLlibMPE
```

Sources: [marllib/envs/base_env/mpe.py:94-153](), [marllib/envs/base_env/gymnasium_mpe.py:95-154]()

## Supported Environments

MARLlib includes a growing list of multi-agent environments. The current set of supported environments includes:

| Environment | Description | Type |
|-------------|-------------|------|
| MPE (Multi-Particle Environment) | Simple scenarios with particle agents | Cooperative/Competitive |
| SMAC (StarCraft Multi-Agent Challenge) | Combat scenarios in StarCraft II | Cooperative |
| MAMuJoCo (Multi-Agent MuJoCo) | Multi-agent physics simulations | Cooperative |
| GFootball (Google Football) | Football/soccer simulation | Competitive |
| MAgent | Large-scale grid-based environment | Competitive |
| RWARE (Robotic Warehouse) | Warehouse simulation with robots | Cooperative |
| LBF (Level-Based Foraging) | Foraging task with agent cooperation | Cooperative |
| Pommerman | Multi-agent Bomberman game | Competitive |
| Hanabi | Cooperative card game | Cooperative |
| MetaDrive | Traffic simulation | Mixed |
| MATE | Multi-agent tracking environment | Mixed |
| GoBigger | Cell-eating game | Mixed |
| Overcooked | Cooking coordination game | Cooperative |
| Voltage Control | Electrical grid control | Cooperative |
| CloseAirCombat | Air combat simulation | Competitive |
| HideAndSeek | Game with hiders and seekers | Mixed |
| SISL | Stanford Intelligent Systems Laboratory environments | Cooperative |

Sources: [marllib/envs/base_env/__init__.py:23-162](), [ROADMAP.md:1-25]()

Each environment has specific configuration parameters defined in YAML files within the `marllib/envs/base_env/config/` directory.

## Environment Instantiation

To use an environment in MARLlib, you typically call `marl.make_env()` with the appropriate environment name and parameters. This function checks if the environment is registered and instantiates it with the provided configuration.

```mermaid
sequenceDiagram
    participant User
    participant MakeEnv as "marl.make_env()"
    participant Registry as "ENV_REGISTRY/COOP_ENV_REGISTRY"
    participant EnvClass as "Environment Class"
    
    User->>MakeEnv: make_env("mpe", map_name="simple_spread")
    MakeEnv->>Registry: Look up "mpe"
    Registry-->>MakeEnv: Return RLlibMPE class
    MakeEnv->>EnvClass: Instantiate with config
    EnvClass-->>MakeEnv: Return environment instance
    MakeEnv-->>User: Return environment instance
```

Sources: [marllib/envs/base_env/mpe.py:94-153](), [marllib/envs/base_env/gymnasium_mpe.py:95-154]()

## Policy Mapping

Environments in MARLlib provide policy mapping information that helps the framework understand how to assign policies to agents. This is particularly important for environments with multiple teams or agent types.

For example, in the MPE environment, each scenario has its own policy mapping information:

```python
policy_mapping_dict = {
    "simple_spread": {
        "description": "one team cooperate",
        "team_prefix": ("agent_",),
        "all_agents_one_policy": True,
        "one_agent_one_policy": True,
    },
    "simple_adversary": {
        "description": "one team attack, one team survive",
        "team_prefix": ("adversary_", "agent_"),
        "all_agents_one_policy": False,
        "one_agent_one_policy": True,
    },
    # ... other scenarios
}
```

This mapping information is returned as part of the `get_env_info()` method.

Sources: [marllib/envs/base_env/mpe.py:42-91](), [marllib/envs/base_env/gymnasium_mpe.py:43-92](), [marllib/envs/base_env/sisl.py:35-54]()

## Cooperative Environment Wrappers

MARLlib provides special wrappers for cooperative environments through the `COOP_ENV_REGISTRY`. These wrappers modify the reward function to promote cooperative behavior:

```mermaid
graph TD
    StandardEnv["Standard Environment"] --> CoopEnv["Cooperative Environment"]
    CoopEnv --> ModifiedStep["Modified step() method"]
    ModifiedStep --> AggregateRewards["Sum all agent rewards"]
    AggregateRewards --> DistributeRewards["Distribute total reward equally to all agents"]
```

In standard environments, each agent receives its individual reward. In cooperative variants, all agent rewards are summed and equally distributed among agents, encouraging teamwork.

Here's a simplified cooperative environment step method:

```python
def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    reward = 0
    for key in r.keys():
        reward += r[key]  # Sum all rewards
    rewards = {}
    obs = {}
    for agent in self.agents:
        rewards[agent] = reward/self.num_agents  # Equal distribution
        obs[agent] = {"obs": o[agent]}
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

Sources: [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py:28-48](), [marllib/envs/global_reward_env/sisl_fcoop.py:25-40]()

## Environment Configuration

Each environment has default configuration parameters specified in YAML files. These parameters can be overridden when instantiating the environment.

Example configuration for SISL environments:

```yaml
env: sisl

env_args:
  map_name: "multiwalker"  # others can be found in sisl.py
  max_cycles: 100

mask_flag: False
global_state_flag: False
opp_action_in_cc: True
agent_level_batch_update: False
```

Common configuration parameters across environments include:
- `map_name`: Specific scenario within the environment
- `max_cycles`: Maximum episode length
- `mask_flag`: Whether to use action masking
- `global_state_flag`: Whether to include global state information
- `opp_action_in_cc`: Whether to include opponent actions in centralized critic

Sources: [marllib/envs/base_env/config/sisl.yaml:1-32](), [marllib/envs/base_env/config/gymnasium_mpe.yaml:1-33]()

## Future Developments

According to the roadmap, MARLlib plans to continue expanding its environment support. The project has already integrated many environments mentioned in the roadmap, such as MATE, GoBigger, Voltage Control, Overcooked, CloseAirCombat, HideAndSeek, and SISL.

Future additions may include:
- Melting Pot (from DeepMind)
- Additional environments that support Multi-Discrete action spaces

Sources: [ROADMAP.md:1-25]()

---

# Page: Supported Environments

# Supported Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/CNAME](docs/CNAME)
- [docs/Makefile](docs/Makefile)
- [docs/make.bat](docs/make.bat)
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



This page provides a comprehensive overview of all the environments supported by MARLlib, including their key features, usage patterns, and integration details. MARLlib supports a wide variety of multi-agent reinforcement learning (MARL) environments, covering diverse domains such as robotics, navigation, combat, sports, and more.

For information on how to add new environments to MARLlib, please see [Adding New Environments](#4.2).

## Environment Registration System

MARLlib uses a registry-based system to manage environment support. All environments are registered in central registries, making them easily accessible through a common interface.

```mermaid
graph TD
    subgraph "Environment Registration System"
        marl["marl.make_env()"] --> EnvType{"Environment Type"}
        EnvType -->|"Standard"| ENV_REGISTRY["ENV_REGISTRY"]
        EnvType -->|"Cooperative"| COOP_ENV_REGISTRY["COOP_ENV_REGISTRY"]
        
        ENV_REGISTRY --> BaseEnvClass["RLlib{EnvName} Class"]
        COOP_ENV_REGISTRY --> CoopEnvClass["RLlib{EnvName}_FCOOP Class"]
        
        BaseEnvClass --> MultiAgentEnv["ray.rllib.env.multi_agent_env.MultiAgentEnv"]
        CoopEnvClass --> BaseEnvClass
    end
    
    subgraph "Environment Interface"
        MultiAgentEnv --> reset["reset()"]
        MultiAgentEnv --> step["step(action_dict)"]
        MultiAgentEnv --> close["close()"]
        MultiAgentEnv --> render["render(mode)"]
        MultiAgentEnv --> getEnvInfo["get_env_info()"]
    end
```

Sources: [marllib/envs/base_env/__init__.py:23-163](), [marllib/envs/global_reward_env/__init__.py:23-136]()

### Standard vs. Cooperative Environments

MARLlib supports two primary types of environments:

1. **Standard Environments**: The base implementation of each environment
2. **Cooperative Environments**: Wrapped versions that provide global rewards to all agents

Cooperative environments (with the `_FCOOP` suffix) redistribute rewards so that each agent receives the average team reward, encouraging cooperative behavior.

```python
# Example of cooperative environment reward distribution
def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    reward = 0
    for key in r.keys():
        reward += r[key]
    rewards = {}
    obs = {}
    for key in action_dict.keys():
        rewards[key] = reward/self.num_agents  # Equal distribution
        obs[key] = {
            "obs": o[key]
        }
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

Sources: [marllib/envs/global_reward_env/sisl_fcoop.py:27-40]()

## Environment Categories

MARLlib supports environments across multiple categories, covering a wide range of multi-agent scenarios:

```mermaid
graph LR
    subgraph "Environment Categories"
        Env["MARLlib Environments"] --> Particle["Particle Environments"]
        Env --> Robotics["Robotics & Control"]
        Env --> Games["Games & Combat"]
        Env --> Sports["Sports Simulation"]
        Env --> Misc["Miscellaneous"]
        
        Particle --> MPE["MPE"]
        Particle --> GymMPE["Gymnasium MPE"]
        
        Robotics --> MAMuJoCo["MAMuJoCo"]
        Robotics --> GymMAMuJoCo["Gymnasium MAMuJoCo"]
        
        Games --> SMAC["SMAC (StarCraft)"]
        Games --> Magent["MAgent"]
        Games --> Pommerman["Pommerman"]
        Games --> Hanabi["Hanabi"]
        Games --> Combat["Air Combat"]
        Games --> HNS["Hide and Seek"]
        
        Sports --> Football["Google Football"]
        
        Misc --> RWARE["RWARE"]
        Misc --> LBF["Level-Based Foraging"]
        Misc --> Metadrive["MetaDrive"]
        Misc --> MATE["MATE"]
        Misc --> GoBigger["GoBigger"]
        Misc --> Overcooked["Overcooked"]
        Misc --> Voltage["Voltage Control"]
        Misc --> SISL["SISL"]
    end
```

Sources: [marllib/envs/base_env/__init__.py:23-163](), [ROADMAP.md:3-25]()

### Supported Environments Table

The following table summarizes all currently supported environments in MARLlib:

| Environment | Description | Key Features | Type |
|-------------|-------------|-------------|------|
| MPE | Multi-Agent Particle Environment | Simple 2D physics with configurable scenarios | Particle simulation |
| Gymnasium MPE | Gymnasium version of MPE | Updated interface using Gymnasium | Particle simulation |
| MAMuJoCo | Multi-Agent MuJoCo | Continuous control tasks with multiple agents | Robotics |
| Gymnasium MAMuJoCo | Gymnasium version of MAMuJoCo | Updated interface using Gymnasium | Robotics |
| SMAC | StarCraft Multi-Agent Challenge | RTS game with diverse unit types and scenarios | Combat simulation |
| Google Football | Football environment | Multi-agent team sports | Sports simulation |
| MAgent | Many-agent reinforcement learning | Large-scale agent interactions | Battle simulation |
| RWARE | Multi-Agent Robotic Warehouse | Coordination in warehouse settings | Logistics |
| LBF | Level-Based Foraging | Resource collection with agent levels | Coordination |
| Pommerman | Multi-agent Bomberman | Competitive and cooperative modes | Game |
| Hanabi | Cooperative card game | Partial observability, communication | Card game |
| MetaDrive | Traffic simulation | Multi-agent driving scenarios | Autonomous driving |
| MATE | Multi-agent tracking environment | Target tracking scenarios | Tracking |
| GoBigger | Cell competition game | Growth and competition | Game |
| Overcooked | Cooperative cooking game | Team coordination in kitchen | Coordination |
| Voltage Control | Power network simulation | Distributed control of voltage | Utility network |
| Air Combat | Close air combat simulation | Tactical air combat | Military simulation |
| HNS | Hide and Seek | Competitive hiding and seeking | Game |
| SISL | Social Intelligence Simulations | Various coordination scenarios | Social simulation |

Sources: [marllib/envs/base_env/__init__.py:23-163](), [marllib/envs/base_env/mpe.py:1-154](), [marllib/envs/base_env/sisl.py:1-114]()

## Environment Interface

All environments in MARLlib follow a standard interface inherited from RLlib's `MultiAgentEnv`. This provides a consistent way to interact with different environments.

### Key Methods

Every environment implements the following key methods:

- `reset()`: Resets the environment and returns initial observations
- `step(action_dict)`: Takes a dictionary of actions and returns observations, rewards, done flags, and info
- `close()`: Releases resources used by the environment
- `render(mode)`: Renders the environment for visualization
- `get_env_info()`: Returns information about the environment including observation/action spaces and agent count

Example of the standard interface implementation:

```python
def reset(self):
    original_obs = self.env.reset()
    obs = {}
    for i in self.agents:
        obs[i] = {"obs": original_obs[i]}
    return obs

def step(self, action_dict):
    o, r, d, info = self.env.step(action_dict)
    rewards = {}
    obs = {}
    for key in action_dict.keys():
        rewards[key] = r[key]
        obs[key] = {
            "obs": o[key]
        }
    dones = {"__all__": d["__all__"]}
    return obs, rewards, dones, info
```

Sources: [marllib/envs/base_env/sisl.py:78-95](), [marllib/envs/base_env/mpe.py:118-135](), [marllib/envs/base_env/gymnasium_mpe.py:119-136]()

### Observation and Action Spaces

MARLlib standardizes observation and action spaces across agents:
- Observations are wrapped in a dictionary with an "obs" key
- Environments use supersuit's padding to ensure consistent observation and action dimensions across agents

```python
# Example of observation and action space standardization
env = ss.pad_observations_v0(env)
env = ss.pad_action_space_v0(env)

self.observation_space = GymDict({"obs": Box(
    low=-100.0,
    high=100.0,
    shape=(self.env.observation_space.shape[0],),
    dtype=self.env.observation_space.dtype)})
```

Sources: [marllib/envs/base_env/mpe.py:102-112](), [marllib/envs/base_env/gymnasium_mpe.py:103-113]()

## Environment Configuration

Each environment in MARLlib can be configured using YAML configuration files or through the API.

### Configuration Parameters

Environment configurations include parameters such as:
- `map_name`: Specific scenario/map to use within the environment
- `max_cycles`: Maximum episode length
- Environment-specific parameters (continuous vs. discrete actions, difficulty, etc.)

Example YAML configuration for SISL environment:

```yaml
env: sisl

env_args:
  map_name: "multiwalker"  # others can be found in sisl.py
  max_cycles: 100

mask_flag: False
global_state_flag: False
opp_action_in_cc: True
agent_level_batch_update: False
```

Sources: [marllib/envs/base_env/config/sisl.yaml:1-32](), [marllib/envs/base_env/config/gymnasium_mpe.yaml:1-33]()

## Policy Mapping Information

Each environment provides information about agent teams and policy mapping, which is crucial for algorithms to know which agents should share policies:

```python
policy_mapping_dict = {
    "simple_spread": {
        "description": "one team cooperate",
        "team_prefix": ("agent_",),
        "all_agents_one_policy": True,
        "one_agent_one_policy": True,
    },
    "simple_adversary": {
        "description": "one team attack, one team survive",
        "team_prefix": ("adversary_", "agent_"),
        "all_agents_one_policy": False,
        "one_agent_one_policy": True,
    }
}
```

This information is used by MARLlib to automatically determine whether agents should share parameters or use separate policies.

Sources: [marllib/envs/base_env/mpe.py:42-91](), [marllib/envs/base_env/gymnasium_mpe.py:43-92](), [marllib/envs/base_env/sisl.py:35-53]()

## Using Environments

To use an environment in MARLlib, you can call `marl.make_env()` with the appropriate environment name and configuration:

```python
# Creating a standard MPE environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread")

# Creating a cooperative MPE environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread", force_coop=True)
```

The `marl.make_env()` function automatically handles registry lookups and environment initialization, providing a simple interface for accessing all supported environments.

## Recent and Upcoming Environments

According to the project roadmap, MARLlib has already achieved its goal of supporting 10+ diverse environments and continues to add more. Recent additions include:

- MATE (Multi-Agent Tracking Environment)
- GoBigger
- Voltage Control
- Overcooked
- CloseAirCombat
- HideAndSeek
- SISL

Planned future additions include:
- Melting Pot (DeepMind's multi-agent environment suite)

Sources: [ROADMAP.md:3-25]()

## Summary

MARLlib provides a comprehensive suite of multi-agent environments covering diverse domains from simple particle simulations to complex games and control tasks. All environments are accessible through a consistent interface, making it easy to experiment with different environments while using the same algorithms.

The environment system in MARLlib follows these key principles:
1. Registry-based organization for easy access
2. Standard interface for consistent interaction
3. Support for both standard and cooperative reward structures
4. Flexible configuration through YAML files
5. Automatic standardization of observation and action spaces

For information on how to add new environments to MARLlib, please see [Adding New Environments](#4.2).

---

# Page: Adding New Environments

# Adding New Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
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
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/resources/benchmarks.rst](docs/source/resources/benchmarks.rst)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



This guide explains how to add new custom environments to MARLlib. It covers the core steps, environment structure, and required implementations to successfully integrate your environment with the library. For information about existing supported environments, please refer to [Supported Environments](#4.1).

## Environment Architecture in MARLlib

MARLlib's environment system is designed to be extensible, with a registry-based approach that allows for easy integration of new environments. Understanding this architecture is essential before adding your own environment.

**Title: Environment Registration and Initialization Flow**
```mermaid
graph TD
    User["User"] --"marl.make_env()"-->Factory["Environment Factory"]
    Factory-->EnvCheck{"force_coop?"}
    EnvCheck--"True"-->CoopReg["COOP_ENV_REGISTRY"]
    EnvCheck--"False"-->RegReg["ENV_REGISTRY"]
    CoopReg--"Lookup by name"-->CoopClass["Cooperative Environment Class"]
    RegReg--"Lookup by name"-->RegClass["Regular Environment Class"]
    CoopClass--"Initialize"-->EnvInstance["Environment Instance"]
    RegClass--"Initialize"-->EnvInstance
    EnvInstance-->Methods["MultiAgentEnv Methods"]
    Methods-->Reset["reset()"]
    Methods-->Step["step(action_dict)"]
    Methods-->Info["get_env_info()"]
    Methods-->Render["render()"]
    Methods-->Close["close()"]
```

Sources: [marllib/envs/base_env/__init__.py:23-162](), [marllib/envs/global_reward_env/__init__.py:23-136]()

## Key Components

There are two main registries for environments in MARLlib:

1. `ENV_REGISTRY`: For standard multi-agent environments
2. `COOP_ENV_REGISTRY`: For cooperative versions of environments that use global rewards

Each environment in MARLlib needs to:
- Extend the `MultiAgentEnv` class from RLlib
- Implement required methods like `reset()`, `step()`, and `get_env_info()`
- Include a YAML configuration file
- Be registered in the appropriate registry

## Step-by-Step Guide to Adding a New Environment

**Title: Process for Adding a New Environment**
```mermaid
graph TD
    Create["Create Environment Class"] -->Implement["Implement Required Methods"]
    Implement-->Config["Create Configuration File"]
    Config-->Register["Register in ENV_REGISTRY"]
    Register-->CoopCheck{"Need Cooperative Version?"}
    CoopCheck--"Yes"-->CoopCreate["Create Cooperative Class"]
    CoopCreate-->CoopRegister["Register in COOP_ENV_REGISTRY"]
    CoopCheck--"No"-->Done["Done"]
    CoopRegister-->Done
```

Sources: [marllib/envs/base_env/__init__.py:23-162](), [marllib/envs/global_reward_env/__init__.py:23-136]()

### 1. Create the Environment Class

Your environment class should extend `MultiAgentEnv` from RLlib and implement the following methods:

| Method | Description |
|--------|-------------|
| `__init__(self, env_config)` | Initialize the environment with the provided configuration |
| `reset(self)` | Reset the environment and return initial observations |
| `step(self, action_dict)` | Execute actions and return observations, rewards, dones, info |
| `close(self)` | Clean up resources when the environment is closed |
| `render(self, mode=None)` | Render the environment for visualization |
| `get_env_info(self)` | Return information about the environment |

For examples, examine existing environment implementations such as:
- [marllib/envs/base_env/mpe.py:94-153]() for a simple environment
- [marllib/envs/base_env/sisl.py:57-114]() for another example

### 2. Define the Policy Mapping Dictionary

Each environment needs a `policy_mapping_dict` that defines how agents are grouped and how policies are shared. For example:

```
policy_mapping_dict = {
    "scenario_name": {
        "description": "description of the scenario",
        "team_prefix": ("team1_", "team2_"),
        "all_agents_one_policy": True/False,
        "one_agent_one_policy": True/False,
    }
}
```

Sources: [marllib/envs/base_env/mpe.py:42-91](), [marllib/envs/base_env/sisl.py:35-54]()

### 3. Create a Configuration File

Create a YAML configuration file in the `marllib/envs/base_env/config/` directory. The file should include:

| Parameter | Description |
|-----------|-------------|
| `env` | Environment name |
| `env_args` | Environment-specific arguments |
| `mask_flag` | Whether action masking is enabled |
| `global_state_flag` | Whether global state is used |
| `opp_action_in_cc` | Whether opponent actions are included in centralized critic |
| `agent_level_batch_update` | Whether to update at the agent level |

Example file structure:

Sources: [marllib/envs/base_env/config/mpe.yaml:23-33](), [marllib/envs/base_env/config/sisl.yaml:23-32]()

### 4. Register the Environment

Add your environment to the `ENV_REGISTRY` in `marllib/envs/base_env/__init__.py`:

```python
try:
    from marllib.envs.base_env.your_env import RLlibYourEnv
    ENV_REGISTRY["your_env"] = RLlibYourEnv
except Exception as e:
    ENV_REGISTRY["your_env"] = str(e)
```

Sources: [marllib/envs/base_env/__init__.py:34-155]()

### 5. Create a Cooperative Version (Optional)

If you want to support cooperative scenarios with global rewards, create a cooperative version of your environment. This class should extend your base environment class and override the `step` method to distribute global rewards:

1. Create a file like `marllib/envs/global_reward_env/your_env_fcoop.py`
2. Extend your base environment class
3. Override the `step` method to calculate and distribute global rewards
4. Register the cooperative environment in `COOP_ENV_REGISTRY`

Example structure for a cooperative version:

Sources: [marllib/envs/global_reward_env/mpe_fcoop.py:23-48](), [marllib/envs/global_reward_env/sisl_fcoop.py:23-40]()

## Implementation Details

### Handling Observations

Observations are typically structured as dictionaries with agent IDs as keys and observation dictionaries as values:

```
{
    "agent_1": {"obs": observation_array},
    "agent_2": {"obs": observation_array},
    ...
}
```

### Return Values for step()

The `step` method should return:

1. Observations dictionary
2. Rewards dictionary
3. Dones dictionary (with `"__all__"` key for episode termination)
4. Info dictionary

### Environment Information

The `get_env_info` method should return a dictionary with:

```
{
    "space_obs": observation_space,
    "space_act": action_space,
    "num_agents": number_of_agents,
    "episode_limit": max_episode_steps,
    "policy_mapping_info": policy_mapping_dict
}
```

## Example of Environment Integration

Let's examine how the SISL environment is integrated into MARLlib as an example:

**Title: Environment Integration Path**
```mermaid
graph TD
    SISLEnv["RLlibSISL Class"] -->|"Extends"| MAEnv["MultiAgentEnv"]
    SISLEnv -->|"Implements"| RequiredMethods["Required Methods"]
    RequiredMethods -->Reset["reset()"]
    RequiredMethods -->Step["step()"]
    RequiredMethods -->Render["render()"]
    RequiredMethods -->GetInfo["get_env_info()"]
    SISLEnv -->|"Has"| ConfigFile["SISL Config YAML"]
    SISLEnv -->|"Registered in"| EnvRegistry["ENV_REGISTRY"]
    SISLCoopEnv["RLlibSISL_FCOOP Class"] -->|"Extends"| SISLEnv
    SISLCoopEnv -->|"Overrides"| CoopStep["step() with global rewards"]
    SISLCoopEnv -->|"Registered in"| CoopRegistry["COOP_ENV_REGISTRY"]
```

Sources: [marllib/envs/base_env/sisl.py:57-114](), [marllib/envs/global_reward_env/sisl_fcoop.py:23-40]()

## Testing Your Environment

After adding your environment, test it to ensure correct integration:

1. Create an instance using `marl.make_env()`
2. Check if the environment information is correctly returned
3. Test basic interactions (reset, step, render)
4. Try running a simple algorithm on your environment

```python
from marllib import marl

# Test standard environment
env = marl.make_env(environment_name="your_env", map_name="your_map")

# Test cooperative environment
env_coop = marl.make_env(environment_name="your_env", map_name="your_map", force_coop=True)
```

## Common Pitfalls and Solutions

| Issue | Solution |
|-------|----------|
| Missing configuration keys | Check existing config files for required parameters |
| Observation space mismatch | Ensure observation format matches MARLlib's expectations |
| Registration errors | Make sure class imports are correct in the registry |
| Cooperative mode failures | Verify the step method correctly distributes global rewards |

## Conclusion

Adding a new environment to MARLlib involves creating an environment class, defining a configuration file, and registering it in the appropriate registry. By following these steps, you can extend MARLlib with custom environments that work with all the algorithms provided by the library.

Remember to examine existing environment implementations for guidance and best practices when implementing your own. The modularity of MARLlib's environment system makes it relatively straightforward to add new environments once you understand the core concepts.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml)
- [marllib/marl/algos/scripts/__init__.py](marllib/marl/algos/scripts/__init__.py)
- [marllib/marl/algos/utils/centralized_critic.py](marllib/marl/algos/utils/centralized_critic.py)
- [marllib/marl/models/zoo/encoder/base_encoder.py](marllib/marl/models/zoo/encoder/base_encoder.py)
- [marllib/marl/models/zoo/encoder/cc_encoder.py](marllib/marl/models/zoo/encoder/cc_encoder.py)
- [marllib/marl/models/zoo/mlp/base_mlp.py](marllib/marl/models/zoo/mlp/base_mlp.py)
- [marllib/marl/models/zoo/mlp/cc_mlp.py](marllib/marl/models/zoo/mlp/cc_mlp.py)
- [marllib/marl/models/zoo/mlp/jointQ_mlp.py](marllib/marl/models/zoo/mlp/jointQ_mlp.py)
- [marllib/marl/models/zoo/rnn/base_rnn.py](marllib/marl/models/zoo/rnn/base_rnn.py)
- [marllib/marl/models/zoo/rnn/cc_rnn.py](marllib/marl/models/zoo/rnn/cc_rnn.py)
- [marllib/marl/models/zoo/rnn/jointQ_rnn.py](marllib/marl/models/zoo/rnn/jointQ_rnn.py)

</details>



This page covers advanced concepts and techniques for experienced users of MARLlib. It provides guidance on customizing neural network models, tuning hyperparameters for optimal performance, and contributing to the MARLlib framework. If you're looking for basic usage information, please refer to the [Introduction to MARLlib](#1) or [Core Components](#2) pages.

## Table of Contents
- [Customizing Models](#51)
- [Hyperparameter Tuning](#52)
- [Development & Contribution](#53)

## 5.1 Customizing Models

MARLlib provides a flexible model architecture that can be customized to fit various multi-agent reinforcement learning needs. Understanding the model hierarchy and extension points is essential for implementing new model types.

### Model Architecture Hierarchy

The model architecture in MARLlib follows a hierarchical structure with base classes that can be extended for specific algorithm types.

```mermaid
classDiagram
    class "BaseMLP" {
        +p_encoder: BaseEncoder
        +vf_encoder: BaseEncoder
        +p_branch: SlimFC
        +vf_branch: SlimFC
        +forward()
        +value_function()
        +actor_parameters()
        +critic_parameters()
    }
    
    class "BaseRNN" {
        +p_encoder: BaseEncoder
        +vf_encoder: BaseEncoder
        +rnn: GRU/LSTM
        +p_branch: SlimFC
        +vf_branch: SlimFC
        +forward()
        +forward_rnn()
        +value_function()
        +get_initial_state()
    }
    
    class "CentralizedCriticMLP" {
        +cc_vf_encoder: CentralizedEncoder
        +cc_vf_branch: SlimFC
        +central_value_function()
        +link_other_agent_policy()
        +update_actor()
    }
    
    class "CentralizedCriticRNN" {
        +cc_vf_encoder: CentralizedEncoder
        +cc_vf_branch: SlimFC
        +central_value_function()
        +link_other_agent_policy()
        +update_actor()
    }
    
    class "JointQMLP" {
        +encoder: BaseEncoder
        +mlp: Linear
        +q_value: SlimFC
        +get_initial_state()
        +forward()
    }
    
    class "JointQRNN" {
        +encoder: BaseEncoder
        +rnn: GRUCell
        +q_value: SlimFC
        +get_initial_state()
        +forward()
    }
    
    class "BaseEncoder" {
        +encoder: Sequential
        +output_dim: int
        +forward()
    }
    
    class "CentralizedEncoder" {
        +encoder: Sequential
        +output_dim: int
        +forward()
    }
    
    BaseMLP --|> TorchModelV2
    BaseRNN --|> TorchRNN
    CentralizedCriticMLP --|> BaseMLP
    CentralizedCriticRNN --|> BaseRNN
    JointQMLP --|> TorchModelV2
    JointQRNN --|> TorchModelV2
    
    BaseMLP o-- BaseEncoder
    BaseRNN o-- BaseEncoder
    CentralizedCriticMLP o-- CentralizedEncoder
    CentralizedCriticRNN o-- CentralizedEncoder
    JointQMLP o-- BaseEncoder
    JointQRNN o-- BaseEncoder
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py](), [marllib/marl/models/zoo/rnn/base_rnn.py](), [marllib/marl/models/zoo/mlp/cc_mlp.py](), [marllib/marl/models/zoo/rnn/cc_rnn.py](), [marllib/marl/models/zoo/mlp/jointQ_mlp.py](), [marllib/marl/models/zoo/rnn/jointQ_rnn.py](), [marllib/marl/models/zoo/encoder/base_encoder.py](), [marllib/marl/models/zoo/encoder/cc_encoder.py]()

### Creating Custom Models

To create a custom model in MARLlib, you need to extend the appropriate base class based on your needs:

1. For MLPs (Multi-Layer Perceptrons):
   - Extend `BaseMLP` for independent learning algorithms
   - Extend `CentralizedCriticMLP` for centralized critic algorithms
   - Extend `JointQMLP` for value decomposition algorithms

2. For RNNs (Recurrent Neural Networks):
   - Extend `BaseRNN` for independent learning algorithms
   - Extend `CentralizedCriticRNN` for centralized critic algorithms
   - Extend `JointQRNN` for value decomposition algorithms

The key components you'll need to implement include:

- **Encoders**: Process observations into feature representations
- **Network Architecture**: Define the neural network structure
- **Forward Pass**: Implement the forward pass logic
- **Value Function**: Implement critic function for algorithms that require it

### Example: Extending CentralizedCriticMLP

Here's a conceptual walkthrough of how the `CentralizedCriticMLP` class extends the base MLP model to support centralized critic algorithms:

```mermaid
flowchart TD
    A["Initialize CentralizedCriticMLP"] --> B["Call BaseMLP constructor"]
    B --> C["Create CentralizedEncoder"]
    C --> D["Create cc_vf_branch (critic network)"]
    D --> E["Define central_value_function()"]
    E --> F["Implement critic_parameters()"]
    
    G["Forward Pass"] --> H["Process input through p_encoder"]
    H --> I["Generate policy outputs through p_branch"]
    
    J["Central Value Computation"] --> K["Process state through cc_vf_encoder"]
    K --> L["Process opponent actions (if needed)"]
    L --> M["Generate value estimate through cc_vf_branch"]
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:38-69](), [marllib/marl/models/zoo/mlp/cc_mlp.py:99-134]()

The central value function implementation in `CentralizedCriticMLP` illustrates how to process both state information and opponent actions to compute a centralized value estimate:

```python
# Conceptual implementation of central_value_function
def central_value_function(self, state, opponent_actions=None):
    # Encode the state
    x = self.cc_vf_encoder(state)
    
    # Process opponent actions if provided
    if opponent_actions is not None:
        # Process and concatenate opponent actions with encoded state
        opponent_actions_processed = process_opponent_actions(opponent_actions)
        x = torch.cat([x, opponent_actions_processed], 1)
    
    # Compute value estimate
    value = self.cc_vf_branch(x)
    return value
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:99-134]()

## 5.2 Hyperparameter Tuning

Effective hyperparameter tuning is critical for optimal performance in multi-agent reinforcement learning algorithms. MARLlib provides a structured way to configure and tune hyperparameters for different algorithms and environments.

### Hyperparameter Configuration Structure

MARLlib organizes hyperparameters in YAML files located in the `marllib/marl/algos/hyperparams/finetuned/` directory. These files are structured by environment and algorithm type.

```mermaid
flowchart TD
    A["Hyperparameter Configuration"] --> B["Environment-specific configs"]
    B --> C["MPE environment configs"]
    B --> D["SMAC environment configs"]
    B --> E["MAMuJoCo environment configs"]
    
    C --> F["Algorithm-specific configs for MPE"]
    F --> G["IPPO config (ippo.yaml)"]
    F --> H["MAPPO config (mappo.yaml)"]
    F --> I["MADDPG config (maddpg.yaml)"]
    F --> J["HAPPO config (happo.yaml)"]
    F --> K["VDPPO config (vdppo.yaml)"]
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

### Common Hyperparameters by Algorithm Category

Different algorithm types have distinct hyperparameters that need tuning. Here's a summary of key hyperparameters by algorithm category:

#### Policy Gradient Algorithms (PPO, A2C)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `lr` | Learning rate | 0.0001 - 0.001 |
| `batch_episode` | Number of episodes per batch | 32 - 256 |
| `num_sgd_iter` | Number of SGD iterations per batch | 5 - 30 |
| `entropy_coeff` | Entropy coefficient for exploration | 0.001 - 0.05 |
| `clip_param` | PPO clipping parameter | 0.1 - 0.3 |
| `vf_loss_coeff` | Value function loss coefficient | 0.5 - 1.0 |
| `use_gae` | Whether to use GAE | True/False |
| `lambda` | GAE lambda parameter | 0.9 - 1.0 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

#### Value-Based and Actor-Critic Algorithms (DDPG, MADDPG, FACMAC)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `actor_lr` | Actor learning rate | 0.0001 - 0.001 |
| `critic_lr` | Critic learning rate | 0.0001 - 0.001 |
| `buffer_size_episode` | Replay buffer size (in episodes) | 1000 - 10000 |
| `learning_starts_episode` | Episodes before learning starts | 32 - 256 |
| `tau` | Target network update rate | 0.001 - 0.01 |
| `twin_q` | Whether to use twin Q learning | True/False |
| `n_step` | N-step returns | 1 - 5 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml]()

#### Trust Region Algorithms (TRPO, HATRPO)

| Parameter | Description | Typical Range |
|-----------|-------------|---------------|
| `kl_threshold` | KL divergence threshold | 0.00001 - 0.01 |
| `accept_ratio` | Acceptance ratio | 0.1 - 0.9 |
| `critic_lr` | Critic learning rate | 0.0001 - 0.001 |
| `batch_episode` | Number of episodes per batch | 32 - 256 |
| `vf_loss_coeff` | Value function loss coefficient | 0.5 - 1.0 |

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](), [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml]()

### Algorithm-Specific Parameters

Some algorithms have unique parameters that require special attention:

#### HAPPO
```yaml
grad_clip: 10
gain: 0.01
actor_lr: 0.0000005  # Very small learning rate
min_lr_schedule: 1e-11
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml:30-40]()

#### Value Decomposition Algorithms (VDPPO, VDA2C, FACMAC)
```yaml
mixer: "qmix"  # Options: "qmix" or "vdn"
```

Sources: [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml:39](), [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml:35](), [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml:40]()

### Hyperparameter Tuning Process

```mermaid
flowchart TD
    A["Identify key hyperparameters"] --> B["Set baseline configuration"]
    B --> C["Run baseline experiments"]
    C --> D["Identify sensitive parameters"]
    D --> E["Define parameter ranges"]
    E --> F["Run Ray Tune experiments"]
    F --> G["Analyze results"]
    G --> H["Refine parameter values"]
    H --> I["Validate final configuration"]
```

To effectively tune hyperparameters, follow these steps:

1. **Start with default configurations**: Use the provided YAML files as a starting point.
2. **Identify key parameters**: Focus on learning rates, batch sizes, and algorithm-specific parameters.
3. **Use Ray Tune**: MARLlib integrates with Ray Tune for automated hyperparameter tuning.
4. **Monitor metrics**: Track training curves, rewards, and other relevant metrics.
5. **Refine incrementally**: Make small adjustments to one or two parameters at a time.

## 5.3 Development & Contribution

Contributing to MARLlib involves understanding its architecture and following best practices for development and integration.

### Algorithm Integration Process

To add a new algorithm to MARLlib, you need to understand how algorithms are structured and integrated into the framework.

```mermaid
flowchart LR
    A["Implement algorithm script"] --> B["Create model class"]
    B --> C["Create hyperparameter config"]
    C --> D["Register algorithm in POlICY_REGISTRY"]
    D --> E["Update documentation"]
    
    subgraph "Code Structure"
        F["Algorithm Script (marllib/marl/algos/scripts/)"]
        G["Model Class (marllib/marl/models/zoo/)"]
        H["Hyperparameter Config (marllib/marl/algos/hyperparams/)"]
        I["Registry (marllib/marl/algos/scripts/__init__.py)"]
    end
```

Sources: [marllib/marl/algos/scripts/__init__.py:40-58]()

### Centralized Critic Implementation

One key pattern in MARLlib is the implementation of centralized critics for algorithms like MAPPO, MADDPG, and HAPPO. Understanding this pattern is essential for implementing new centralized critic algorithms.

```mermaid
sequenceDiagram
    participant Model as CentralizedCriticModel
    participant Critic as CentralizedValueMixin
    participant Postprocessor as CentralizedCriticPostprocessing
    participant Trainer as AlgorithmTrainer
    
    Trainer->>Model: Create model
    Model->>Critic: Initialize centralized_value_function
    Trainer->>Postprocessor: Process sample batch
    Postprocessor->>Model: Get state information
    Postprocessor->>Model: Get opponent actions
    Model->>Critic: Compute centralized value
    Critic-->>Postprocessor: Return value estimates
    Postprocessor->>Trainer: Return processed batch
    Trainer->>Model: Update policy
```

Sources: [marllib/marl/algos/utils/centralized_critic.py:42-47](), [marllib/marl/algos/utils/centralized_critic.py:48-163]()

The centralized critic architecture involves:

1. **Model Implementation**: Extend base models (like `CentralizedCriticMLP` or `CentralizedCriticRNN`)
2. **Mixin Integration**: Use the `CentralizedValueMixin` to add centralized value function capability
3. **Postprocessing**: Implement batch processing with `centralized_critic_postprocessing`
4. **Value Function**: Implement the `central_value_function` method to compute values

### Testing and Validation

When contributing new features or algorithms to MARLlib, follow these testing and validation steps:

1. **Unit Testing**: Test individual components like models and utility functions
2. **Integration Testing**: Test algorithm implementation with simple environments
3. **Performance Benchmarking**: Compare against baseline algorithms on standard environments
4. **Documentation**: Update documentation with examples and parameter descriptions
5. **Code Style**: Follow the existing code style and conventions

### Debugging Common Issues

Common issues when developing for MARLlib include:

1. **Shape Mismatches**: Ensure tensor shapes are consistent throughout the model
2. **Hyperparameter Sensitivity**: Some algorithms may be sensitive to specific parameters
3. **RNN State Handling**: Properly manage hidden states in RNN-based models
4. **Centralized Critic Updates**: Ensure critic updates use the correct state information
5. **Opponent Action Processing**: Correctly process opponent actions in centralized critics

## Conclusion

This page has covered advanced topics in MARLlib, including model customization, hyperparameter tuning, and development contributions. Understanding these concepts enables you to extend MARLlib's capabilities and implement custom solutions for your multi-agent reinforcement learning needs.

For more specific information about algorithms and environments, refer to the [Algorithms](#3) and [Environments](#4) pages.

---

# Page: Customizing Models

# Customizing Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marllib/marl/algos/core/VD/iql_vdn_qmix.py](marllib/marl/algos/core/VD/iql_vdn_qmix.py)
- [marllib/marl/algos/scripts/__init__.py](marllib/marl/algos/scripts/__init__.py)
- [marllib/marl/algos/utils/centralized_critic.py](marllib/marl/algos/utils/centralized_critic.py)
- [marllib/marl/models/zoo/encoder/base_encoder.py](marllib/marl/models/zoo/encoder/base_encoder.py)
- [marllib/marl/models/zoo/encoder/cc_encoder.py](marllib/marl/models/zoo/encoder/cc_encoder.py)
- [marllib/marl/models/zoo/mlp/base_mlp.py](marllib/marl/models/zoo/mlp/base_mlp.py)
- [marllib/marl/models/zoo/mlp/cc_mlp.py](marllib/marl/models/zoo/mlp/cc_mlp.py)
- [marllib/marl/models/zoo/mlp/ddpg_mlp.py](marllib/marl/models/zoo/mlp/ddpg_mlp.py)
- [marllib/marl/models/zoo/mlp/jointQ_mlp.py](marllib/marl/models/zoo/mlp/jointQ_mlp.py)
- [marllib/marl/models/zoo/mlp/vd_mlp.py](marllib/marl/models/zoo/mlp/vd_mlp.py)
- [marllib/marl/models/zoo/rnn/base_rnn.py](marllib/marl/models/zoo/rnn/base_rnn.py)
- [marllib/marl/models/zoo/rnn/cc_rnn.py](marllib/marl/models/zoo/rnn/cc_rnn.py)
- [marllib/marl/models/zoo/rnn/ddpg_rnn.py](marllib/marl/models/zoo/rnn/ddpg_rnn.py)
- [marllib/marl/models/zoo/rnn/jointQ_rnn.py](marllib/marl/models/zoo/rnn/jointQ_rnn.py)
- [marllib/marl/models/zoo/rnn/vd_rnn.py](marllib/marl/models/zoo/rnn/vd_rnn.py)

</details>



This document explains how to customize neural network models in MARLlib. It covers the model architecture hierarchy, customization options, and provides practical examples of how to create custom models that work with MARLlib's multi-agent reinforcement learning algorithms.

For information about specific algorithms and their default model configurations, see [Algorithms](#3).

## Model Architecture Overview

MARLlib provides a flexible model architecture that can be customized to suit different multi-agent reinforcement learning needs. The model system is organized into several layers with clearly defined responsibilities.

```mermaid
graph TD
    subgraph "Model Hierarchy"
        ModelBase["Base Models"]
        ModelBase --> BaseMLP["BaseMLP"]
        ModelBase --> BaseRNN["BaseRNN"]
        
        BaseMLP --> CC_MLP["CentralizedCriticMLP"]
        BaseMLP --> DDPG_MLP["DDPGSeriesMLP"]
        BaseMLP --> VD_MLP["ValueDecompMLP"]
        
        BaseRNN --> CC_RNN["CentralizedCriticRNN"]
        BaseRNN --> DDPG_RNN["DDPGSeriesRNN"]
        BaseRNN --> VD_RNN["ValueDecompRNN"]
        
        JointQ["Joint Q Models"]
        JointQ --> JointQ_MLP["JointQMLP"]
        JointQ --> JointQ_RNN["JointQRNN"]
    end
    
    subgraph "Encoder Components"
        BaseEncoder["BaseEncoder"]
        CCEncoder["CentralizedEncoder"]
    end
    
    subgraph "Usage by Algorithm Type"
        IL["Independent Learning"]
        CC["Centralized Critic"]
        VD["Value Decomposition"]
        
        IL --> BaseMLP
        IL --> BaseRNN
        CC --> CC_MLP
        CC --> CC_RNN
        VD --> VD_MLP
        VD --> VD_RNN
        VD --> JointQ
    end
    
    BaseMLP -.-> BaseEncoder
    BaseRNN -.-> BaseEncoder
    CC_MLP -.-> CCEncoder
    CC_RNN -.-> CCEncoder
```

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py](), [marllib/marl/models/zoo/rnn/base_rnn.py](), [marllib/marl/models/zoo/mlp/cc_mlp.py](), [marllib/marl/models/zoo/rnn/cc_rnn.py](), [marllib/marl/models/zoo/mlp/vd_mlp.py](), [marllib/marl/models/zoo/rnn/vd_rnn.py](), [marllib/marl/models/zoo/mlp/ddpg_mlp.py](), [marllib/marl/models/zoo/rnn/ddpg_rnn.py](), [marllib/marl/models/zoo/mlp/jointQ_mlp.py](), [marllib/marl/models/zoo/rnn/jointQ_rnn.py](), [marllib/marl/models/zoo/encoder/base_encoder.py](), [marllib/marl/models/zoo/encoder/cc_encoder.py]()

## Key Model Components

Each model in MARLlib consists of several key components that work together to process observations and produce actions. Understanding these components is essential for effective model customization.

```mermaid
graph LR
    subgraph "Model Components"
        Input["Input Observation"]
        Encoder["Encoder"]
        Core["Core Network<br/>(MLP/RNN/GRU/LSTM)"]
        ActionBranch["Policy Branch"]
        ValueBranch["Value Branch"]
        Mixer["Value Mixer<br/>(For VD Algorithms)"]
        
        Input --> Encoder
        Encoder --> Core
        Core --> ActionBranch
        Core --> ValueBranch
        ValueBranch --> Mixer
    end
    
    subgraph "Encoder Options"
        FCEncoder["Fully Connected Encoder"]
        ConvEncoder["Convolutional Encoder"]
    end
    
    subgraph "Core Network Options"
        MLPCore["MLP Core"]
        GRUCore["GRU Core"]
        LSTMCore["LSTM Core"]
    end
    
    subgraph "Mixer Options"
        QMIXMixer["QMIX Mixer"]
        VDNMixer["VDN Mixer"]
    end
    
    Encoder --> FCEncoder
    Encoder --> ConvEncoder
    Core --> MLPCore
    Core --> GRUCore
    Core --> LSTMCore
    Mixer --> QMIXMixer
    Mixer --> VDNMixer
```

Sources: [marllib/marl/models/zoo/encoder/base_encoder.py:30-109](), [marllib/marl/models/zoo/encoder/cc_encoder.py:30-116](), [marllib/marl/models/zoo/mlp/base_mlp.py:36-125](), [marllib/marl/models/zoo/rnn/base_rnn.py:40-186]()

### 1. Encoders

Encoders transform raw observations into feature vectors. MARLlib supports two types of encoders:

- **Fully Connected Encoder**: For processing flat observations
- **Convolutional Encoder**: For processing image-like observations

The encoder architecture is specified in the model configuration via the `model_arch_args` parameter.

#### BaseEncoder

The `BaseEncoder` class provides the foundation for observation encoding. It supports both fully connected and convolutional architectures:

```python
# Example configuration for a fully connected encoder
fc_encoder_config = {
    "model_arch_args": {
        "fc_layer": 2,
        "encode_layer": "128-64"  # Two layers with 128 and 64 units
    }
}

# Example configuration for a convolutional encoder
conv_encoder_config = {
    "model_arch_args": {
        "conv_layer": 2,
        "out_channel_layer_0": 32,
        "kernel_size_layer_0": 3,
        "stride_layer_0": 1,
        "padding_layer_0": 1,
        "pool_size_layer_0": 2,
        "out_channel_layer_1": 64,
        "kernel_size_layer_1": 3,
        "stride_layer_1": 1,
        "padding_layer_1": 1,
        "pool_size_layer_1": 2
    }
}
```

Sources: [marllib/marl/models/zoo/encoder/base_encoder.py:33-89]()

#### CentralizedEncoder

For algorithms that use centralized critics (like MAPPO, MADDPG), MARLlib provides a specialized `CentralizedEncoder` that can process state information along with agent observations.

Sources: [marllib/marl/models/zoo/encoder/cc_encoder.py:30-104]()

### 2. Core Networks

After encoding, observations are processed by a core network which can be either:

- **MLP**: For memoryless policies
- **RNN/GRU/LSTM**: For policies that require memory

The core architecture is specified in the `core_arch` parameter in `model_arch_args`.

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py:62-73](), [marllib/marl/models/zoo/rnn/base_rnn.py:68-72]()

### 3. Output Branches

Each model typically has two output branches:

- **Policy Branch**: Produces action logits or parameters
- **Value Branch**: Estimates value functions for critic-based algorithms

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py:62-73](), [marllib/marl/models/zoo/rnn/base_rnn.py:77-86]()

### 4. Value Mixers

For value decomposition algorithms (like QMIX, VDN), an additional mixer component combines per-agent values into a joint value:

```python
# Example configuration for a value decomposition algorithm with QMIX mixer
vd_config = {
    "model_arch_args": {
        "mixer_arch": "qmix"  # Options: "qmix" or "vdn"
    }
}
```

Sources: [marllib/marl/models/zoo/mlp/vd_mlp.py:30-63](), [marllib/marl/models/zoo/rnn/vd_rnn.py:30-62]()

## Customization Methods

MARLlib provides several ways to customize models, ranging from simple configuration changes to implementing entirely new model classes.

### 1. Configuration-Based Customization

The simplest way to customize models is by modifying the configuration parameters:

```python
from marllib import marl

# Create a custom model configuration
custom_model_config = {
    "model_arch_args": {
        "core_arch": "gru",  # Options: "mlp", "gru", "lstm"
        "hidden_state_size": 256,
        "fc_layer": 2,
        "encode_layer": "128-128"
    }
}

# Use the custom configuration
algorithm = marl.algos.mappo(
    model_config_dict=custom_model_config
)
```

The following table shows the key customization parameters:

| Parameter | Description | Options |
|-----------|-------------|---------|
| `core_arch` | Core network architecture | `"mlp"`, `"gru"`, `"lstm"` |
| `hidden_state_size` | Size of hidden state | Any positive integer |
| `fc_layer` | Number of fully connected layers | Any positive integer |
| `encode_layer` | Layer sizes for encoder | Hyphen-separated string, e.g., `"128-64"` |
| `mixer_arch` | Mixer architecture (for VD algorithms) | `"qmix"`, `"vdn"` |
| `conv_layer` | Number of convolutional layers | Any positive integer |

Sources: [marllib/marl/models/zoo/mlp/base_mlp.py:39-47](), [marllib/marl/models/zoo/rnn/base_rnn.py:42-53](), [marllib/marl/models/zoo/encoder/base_encoder.py:33-88]()

### 2. Extending Existing Models

For more advanced customization, you can extend one of the base model classes:

```python
from marllib.marl.models.zoo.mlp.base_mlp import BaseMLP
from ray.rllib.models.torch.misc import SlimFC, normc_initializer
import torch.nn as nn

class CustomMLP(BaseMLP):
    def __init__(self, obs_space, action_space, num_outputs, model_config, name, **kwargs):
        super().__init__(obs_space, action_space, num_outputs, model_config, name, **kwargs)
        
        # Add custom layers or modules
        self.custom_layer = SlimFC(
            in_size=self.p_encoder.output_dim,
            out_size=64,
            initializer=normc_initializer(1.0),
            activation_fn=nn.ReLU
        )
        
        # Modify the policy branch to use the custom layer
        self.p_branch = SlimFC(
            in_size=64,
            out_size=num_outputs,
            initializer=normc_initializer(0.01),
            activation_fn=None
        )
    
    def forward(self, input_dict, state, seq_lens):
        # Override the forward method if needed
        # Call the parent's forward first
        features, state = super().forward(input_dict, state, seq_lens)
        
        # Apply custom processing
        custom_features = self.custom_layer(self._features)
        output = self.p_branch(custom_features)
        
        return output, state
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:38-168](), [marllib/marl/models/zoo/rnn/cc_rnn.py:38-168]()

### 3. Creating Custom Encoders

You can also create custom encoders for specific observation spaces:

```python
from marllib.marl.models.zoo.encoder.base_encoder import BaseEncoder
import torch.nn as nn

class CustomEncoder(BaseEncoder):
    def __init__(self, model_config, obs_space):
        super().__init__(model_config, obs_space)
        
        # Add custom encoding layers
        self.additional_layer = nn.Linear(self.output_dim, 128)
        self.output_dim = 128  # Update the output dimension
    
    def forward(self, inputs):
        # Get the base encoding
        base_encoding = super().forward(inputs)
        
        # Apply additional processing
        enhanced_encoding = self.additional_layer(base_encoding)
        
        return enhanced_encoding
```

Sources: [marllib/marl/models/zoo/encoder/base_encoder.py:30-109](), [marllib/marl/models/zoo/encoder/cc_encoder.py:30-116]()

## Registering and Using Custom Models

To use a custom model with MARLlib algorithms, you need to register it with Ray's model catalog:

```python
from ray.rllib.models import ModelCatalog

# Register the custom model
ModelCatalog.register_custom_model("custom_mlp", CustomMLP)

# Use the custom model in an algorithm
from marllib import marl

config = {
    "model": {
        "custom_model": "custom_mlp",
        "custom_model_config": {
            # Your custom configuration here
        }
    }
}

algorithm = marl.algos.mappo(
    model_config_dict=config
)
```

Sources: [marllib/marl/algos/core/VD/iql_vdn_qmix.py:216-223]()

## Algorithm-Specific Model Considerations

Different algorithm types in MARLlib use different model architectures. Here's an overview of the model needs for each algorithm category:

### Independent Learning Algorithms

Independent learning algorithms (like IPPO, IA2C, IDDPG) use the base model classes (`BaseMLP` or `BaseRNN`) which provide individual action and value outputs for each agent.

Sources: [marllib/marl/algos/scripts/__init__.py:40-45]()

### Centralized Critic Algorithms

Centralized critic algorithms (like MAPPO, MADDPG, HAPPO) use specialized models (`CentralizedCriticMLP` or `CentralizedCriticRNN`) that provide a centralized value function computed based on global state and/or other agents' actions.

```python
# Centralized critic uses the CentralizedEncoder
def central_value_function(self, state, opponent_actions=None):
    # Process state through centralized encoder
    x = self.cc_vf_encoder(state)
    
    # Optionally include opponent actions
    if opponent_actions is not None:
        x = torch.cat([x, opponent_actions], 1)
    
    # Compute centralized value
    value = self.cc_vf_branch(x)
    return value
```

Sources: [marllib/marl/models/zoo/mlp/cc_mlp.py:99-134](), [marllib/marl/models/zoo/rnn/cc_rnn.py:109-141](), [marllib/marl/algos/utils/centralized_critic.py:48-163]()

### Value Decomposition Algorithms

Value decomposition algorithms (like QMIX, VDN, FACMAC) use specialized models that include value mixing networks to combine individual agent values into a joint team value.

```python
# Value decomposition models include a mixing step
def mixing_value(self, all_agents_vf, state):
    # Reshape agent values
    all_agents_vf = all_agents_vf.view(-1, 1, self.n_agents)
    
    # Apply mixer network
    v_tot = self.mixer(all_agents_vf, state)
    
    # Return team value
    return v_tot.flatten(start_dim=0)
```

Sources: [marllib/marl/models/zoo/mlp/vd_mlp.py:57-63](), [marllib/marl/models/zoo/rnn/vd_rnn.py:56-62](), [marllib/marl/algos/core/VD/iql_vdn_qmix.py:49-168]()

## Practical Examples

### Example 1: Customizing Network Size for MAPPO

```python
from marllib import marl

# Create environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread")

# Custom model configuration with larger networks
model_config = {
    "model_arch_args": {
        "core_arch": "mlp",
        "fc_layer": 3,
        "encode_layer": "256-256-128",
        "hidden_state_size": 128
    }
}

# Create and train algorithm with custom model
mappo = marl.algos.mappo(env, model_config_dict=model_config)
mappo.train(train_steps=500000)
```

### Example 2: Using RNN for Memory-Based Tasks

```python
from marllib import marl

# Create environment
env = marl.make_env(environment_name="smac", map_name="3m")

# Custom model configuration with RNN
model_config = {
    "model_arch_args": {
        "core_arch": "lstm",  # Use LSTM core
        "hidden_state_size": 256,
        "fc_layer": 2,
        "encode_layer": "128-128"
    }
}

# Create and train algorithm with RNN-based model
qmix = marl.algos.qmix(env, model_config_dict=model_config)
qmix.train(train_steps=1000000)
```

### Example 3: Creating a Custom Model for Continuous Control

```python
from marllib.marl.models.zoo.mlp.ddpg_mlp import DDPGSeriesMLP
import torch.nn as nn

class CustomContinuousMLP(DDPGSeriesMLP):
    def __init__(self, obs_space, action_space, num_outputs, model_config, name, **kwargs):
        super().__init__(obs_space, action_space, num_outputs, model_config, name, **kwargs)
        
        # Customize the architecture for continuous action spaces
        # E.g., add action noise layer, use tanh activation, etc.
        self.final_activation = nn.Tanh()  # Bound actions to [-1, 1]
    
    def forward_mlp(self, obs_inputs, action_inputs, state_inputs, opp_action_inputs, state, seq_lens):
        # Call parent implementation
        logits, state = super().forward_mlp(obs_inputs, action_inputs, state_inputs, opp_action_inputs, state, seq_lens)
        
        # Apply custom processing for continuous actions
        scaled_logits = self.final_activation(logits)
        
        return scaled_logits, state
```

## Summary

MARLlib provides a flexible model architecture that can be customized at multiple levels:

1. **Configuration-based customization**: Change network sizes, architectures, and other parameters through configuration
2. **Class extension**: Extend existing models to add custom functionality
3. **Component replacement**: Create custom encoders, cores, or other components

When customizing models, consider the specific requirements of your algorithm type:
- Independent learning algorithms use simpler models
- Centralized critic algorithms need global state processing
- Value decomposition algorithms require mixing networks

For most use cases, configuration-based customization will be sufficient. For more specialized needs, extending existing model classes provides the flexibility to implement custom logic while maintaining compatibility with MARLlib's algorithm implementations.

---

# Page: Hyperparameter Tuning

# Hyperparameter Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml)
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml](marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml)

</details>



This page details the hyperparameter tuning system in MARLlib, explaining how to configure, modify, and optimize hyperparameters for various multi-agent reinforcement learning algorithms. For information about customizing neural network models, see [Customizing Models](#5.1).

## 1. Overview of Hyperparameter Tuning in MARLlib

MARLlib provides a structured approach to hyperparameter management through YAML configuration files. These files contain algorithm-specific hyperparameters organized by environment type, allowing researchers to easily experiment with different settings for optimal agent performance.

```mermaid
flowchart TD
    User["User"] --> ConfigSelection["Select/Modify Hyperparameter Config"]
    ConfigSelection --> AlgorithmSelection["Select MARL Algorithm"]
    AlgorithmSelection --> EnvironmentSelection["Select Environment"]
    EnvironmentSelection --> TrainingInit["Initialize Training"]
    TrainingInit --> Execution["Execute Training"]
    Execution --> Evaluation["Evaluate Performance"]
    Evaluation -->|"Adjust Parameters"| ConfigSelection

    ConfigSelection -.-> ConfigFiles["YAML Configuration Files"]
    ConfigFiles --> DefaultParams["Default Parameters"]
    ConfigFiles --> FinetunedParams["Finetuned Parameters"]

    subgraph "Hyperparameter Configuration Flow"
    ConfigSelection
    AlgorithmSelection
    EnvironmentSelection
    TrainingInit
    Execution
    Evaluation
    end
    
    style ConfigFiles fill:#f6f6f6
    style DefaultParams fill:#f6f6f6
    style FinetunedParams fill:#f6f6f6
```

Sources: 
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

## 2. Hyperparameter Structure and Organization

MARLlib organizes hyperparameters in a hierarchical structure, with algorithm-specific configuration files stored in directories based on environment type.

```mermaid
graph TD
    HyperparamDir["marllib/marl/algos/hyperparams/"] --> DefaultDir["default/"]
    HyperparamDir --> FinetunedDir["finetuned/"]
    
    FinetunedDir --> MPEDir["mpe/"]
    FinetunedDir --> SMACDir["smac/"]
    FinetunedDir --> MujocoDir["mamujoco/"]
    FinetunedDir --> OtherEnvs["other_environments/"]
    
    MPEDir --> IndependentAlgos["Independent Learning\n(ippo.yaml, ia2c.yaml, iddpg.yaml, etc.)"]
    MPEDir --> CentralizedAlgos["Centralized Critic\n(mappo.yaml, maddpg.yaml, happo.yaml, etc.)"]
    MPEDir --> ValueDecompAlgos["Value Decomposition\n(vdppo.yaml, vda2c.yaml, facmac.yaml, etc.)"]
    
    subgraph "YAML Configuration Structure"
        YAMLFile["Algorithm YAML File"] --> AlgoArgs["algo_args:"]
        AlgoArgs --> CommonParams["Common Parameters\n(batch_episode, lr, etc.)"]
        AlgoArgs --> AlgoSpecificParams["Algorithm-Specific Parameters\n(clip_param, kl_coeff, mixer, etc.)"]
    end
    
    MPEDir -.-> YAMLFile
```

Sources:
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()

## 3. Common Hyperparameters

Various hyperparameters are common across multiple algorithms, although their optimal values may differ based on the specific algorithm and environment.

### 3.1 Common Hyperparameters Table

| Hyperparameter | Description | Typical Values | Applicable Algorithms |
|----------------|-------------|----------------|----------------------|
| `batch_episode` | Number of episodes per batch | 128 | All algorithms |
| `lr` | Learning rate | 0.0003-0.0005 | Policy gradient methods |
| `critic_lr` | Critic learning rate | 0.00005-0.0005 | Actor-critic methods |
| `actor_lr` | Actor learning rate | 0.00005-0.0005 | Actor-critic methods |
| `use_gae` | Whether to use Generalized Advantage Estimation | True | Policy gradient methods |
| `lambda` | GAE lambda parameter | 0.9-1.0 | Policy gradient methods |
| `gamma` | Discount factor | 0.99 | All algorithms |
| `entropy_coeff` | Entropy coefficient | 0.01 | Policy gradient methods |
| `vf_loss_coeff` | Value function loss coefficient | 1.0 | Actor-critic methods |
| `batch_mode` | How to build batches | "complete_episodes" | All algorithms |

Sources:
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml]()

## 4. Algorithm-Specific Hyperparameters

Different algorithm categories have specific hyperparameters that are unique to their optimization approaches.

### 4.1 Independent Learning Algorithms

Independent learning algorithms treat each agent as a separate entity with its own policy, without explicitly sharing information between agents.

```mermaid
classDiagram
    class IndependentLearning {
        <<Interface>>
        batch_episode: 128
        batch_mode: "complete_episodes"
    }
    
    class IPPO {
        use_gae: True
        lambda: 1.0
        kl_coeff: 0.2
        num_sgd_iter: 10
        vf_loss_coeff: 1.0
        lr: 0.0005
        entropy_coeff: 0.01
        clip_param: 0.3
        vf_clip_param: 20.0
    }
    
    class IA2C {
        use_gae: True
        lambda: 1.0
        vf_loss_coeff: 1.0
        lr: 0.0005
        entropy_coeff: 0.01
    }
    
    class IDDPG {
        learning_starts_episode: 128
        twin_q: False
        prioritized_replay: False
        smooth_target_policy: False
        n_step: 1
        critic_lr: 0.0005
        actor_lr: 0.0005
        buffer_size_episode: 1000
        target_network_update_freq_episode: 1
        tau: 0.002
    }
    
    class ITRPO {
        use_gae: True
        lambda: 1.0
        kl_coeff: 0.2
        num_sgd_iter: 1
        kl_threshold: 0.00001
        accept_ratio: 0.5
        critic_lr: 0.0005
    }
    
    IndependentLearning <|-- IPPO
    IndependentLearning <|-- IA2C
    IndependentLearning <|-- IDDPG
    IndependentLearning <|-- ITRPO
```

Sources:
- [marllib/marl/algos/hyperparams/finetuned/mpe/ippo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/ia2c.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/iddpg.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/itrpo.yaml]()

### 4.2 Centralized Critic Algorithms

Centralized critic algorithms utilize global information during training while keeping execution decentralized, leveraging a centralized critic network.

```mermaid
classDiagram
    class CentralizedCritic {
        <<Interface>>
        batch_episode: 128
        batch_mode: "complete_episodes"
        vf_loss_coeff: 1.0
    }
    
    class MAPPO {
        use_gae: True
        lambda: 1.0
        kl_coeff: 0.2
        num_sgd_iter: 10
        lr: 0.0005
        entropy_coeff: 0.01
        clip_param: 0.3
        vf_clip_param: 20.0
    }
    
    class MADDPG {
        learning_starts_episode: 128
        twin_q: False
        prioritized_replay: False
        smooth_target_policy: False
        n_step: 1
        critic_lr: 0.00005
        actor_lr: 0.00005
        buffer_size_episode: 10000
        target_network_update_freq_episode: 1
        tau: 0.002
    }
    
    class HAPPO {
        use_gae: True
        gamma: 0.99
        lambda: 1.0
        kl_coeff: 0.2
        num_sgd_iter: 10
        grad_clip: 10
        clip_param: 0.3
        critic_lr: 0.0005
        lr: 0.0000005
        gain: 0.01
        entropy_coeff: 0.01
        vf_clip_param: 10.0
        min_lr_schedule: 1e-11
    }
    
    class MAA2C {
        use_gae: True
        lambda: 1.0
        lr: 0.0003
        entropy_coeff: 0.01
    }
    
    CentralizedCritic <|-- MAPPO
    CentralizedCritic <|-- MADDPG
    CentralizedCritic <|-- HAPPO
    CentralizedCritic <|-- MAA2C
```

Sources:
- [marllib/marl/algos/hyperparams/finetuned/mpe/mappo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/maddpg.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/happo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/maa2c.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/coma.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/hatrpo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/matrpo.yaml]()

### 4.3 Value Decomposition Algorithms

Value decomposition algorithms factorize a centralized joint action-value function into individual components that can be maximized independently.

```mermaid
classDiagram
    class ValueDecomposition {
        <<Interface>>
        batch_episode: 128
        batch_mode: "complete_episodes"
        mixer: "qmix/vdn"
    }
    
    class VDPPO {
        use_gae: True
        lambda: 1.0
        kl_coeff: 0.2
        num_sgd_iter: 10
        vf_loss_coeff: 1.0
        lr: 0.0005
        entropy_coeff: 0.01
        clip_param: 0.3
        vf_clip_param: 20.0
    }
    
    class VDA2C {
        use_gae: True
        lambda: 1.0
        vf_loss_coeff: 1.0
        lr: 0.0005
        entropy_coeff: 0.01
    }
    
    class FACMAC {
        learning_starts_episode: 128
        twin_q: False
        prioritized_replay: False
        smooth_target_policy: False
        n_step: 1
        critic_lr: 0.0005
        actor_lr: 0.0005
        buffer_size_episode: 1000
        target_network_update_freq_episode: 1
        tau: 0.002
    }
    
    ValueDecomposition <|-- VDPPO
    ValueDecomposition <|-- VDA2C
    ValueDecomposition <|-- FACMAC
```

Sources:
- [marllib/marl/algos/hyperparams/finetuned/mpe/vdppo.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/vda2c.yaml]()
- [marllib/marl/algos/hyperparams/finetuned/mpe/facmac.yaml]()

## 5. Hyperparameter Tuning Best Practices

When tuning hyperparameters in MARLlib, consider the following best practices:

### 5.1 Environment-Specific Tuning

Different environments require different hyperparameter settings. MARLlib organizes finetuned hyperparameters by environment type (e.g., MPE, SMAC, MAMuJoCo) to facilitate this.

### 5.2 Algorithm-Specific Considerations

Each algorithm category has specific hyperparameters that significantly impact performance:

1. **Independent Learning Algorithms**: 
   - Focus on tuning `lr`, `entropy_coeff`, and `clip_param` (for PPO-based algorithms)
   - For off-policy algorithms like IDDPG, tune `buffer_size_episode` and `tau`

2. **Centralized Critic Algorithms**:
   - Pay attention to `critic_lr` and `actor_lr` separately
   - For HAPPO/HATRPO, carefully tune `grad_clip` and `kl_coeff`

3. **Value Decomposition Algorithms**:
   - The `mixer` parameter (qmix or vdn) is crucial
   - Balance `lr` with appropriate network update frequencies

### 5.3 General Tuning Strategy

```mermaid
flowchart TD
    Start["Start with Default Parameters"] --> BaseLine["Establish Baseline Performance"]
    BaseLine --> SensitivityAnalysis["Identify Sensitive Parameters"]
    SensitivityAnalysis --> CoarseTuning["Coarse-Grained Tuning"]
    CoarseTuning --> FineTuning["Fine-Grained Tuning"]
    FineTuning --> Validation["Cross-Validation"]
    Validation --> Finalize["Finalize Parameters"]
    
    SensitivityAnalysis -- "Learning Rates" --> LR["lr, critic_lr, actor_lr"]
    SensitivityAnalysis -- "Exploration" --> Explore["entropy_coeff"]
    SensitivityAnalysis -- "Batch Size" --> Batch["batch_episode"]
    SensitivityAnalysis -- "Algorithm-Specific" --> Specific["clip_param, mixer, tau, etc."]
    
    subgraph "Key Parameter Categories"
    LR
    Explore
    Batch
    Specific
    end
```

Sources:
- Analysis of all YAML configuration files

## 6. Using MARLlib's Configuration System

### 6.1 Loading and Overriding Hyperparameters

To use MARLlib's hyperparameter configurations, you can load default parameters and override specific values:

```python
# Example pseudocode for using hyperparameters
import marllib as marl

# Create environment
env = marl.make_env(environment_name="mpe", map_name="simple_spread")

# Initialize algorithm with default hyperparameters
mappo = marl.algos.MAPPO(env)

# Override specific hyperparameters
custom_hyperparams = {
    "lr": 0.0001,
    "entropy_coeff": 0.02,
    "batch_episode": 64
}

# Apply custom hyperparameters
mappo.set_hyperparams(custom_hyperparams)

# Train with the specified hyperparameters
mappo.train()
```

### 6.2 Environment-Specific Parameter Sets

MARLlib provides pre-tuned hyperparameter sets for different environments:

```mermaid
graph LR
    HyperParams["Hyperparameter Configurations"] --> MPE["MPE Environments"]
    HyperParams --> SMAC["SMAC Environments"]
    HyperParams --> MAMuJoCo["MAMuJoCo Environments"]
    
    MPE --> SimpleTasks["Simple Tasks\n(simple_spread, simple_adversary)"]
    MPE --> ComplexTasks["Complex Tasks\n(simple_speaker_listener, etc.)"]
    
    SMAC --> Map["Map-Specific Configurations\n(3m, 5m_vs_6m, etc.)"]
    
    MAMuJoCo --> Scenarios["Scenario-Specific\n(2AgentHalfCheetah, HeuristicWithManyAgents)"]
    
    subgraph "Environment-Algorithm Mapping"
        EnvAlgoMap["Environment-Algorithm Pairing"] --> RecommendedParams["Recommended Parameters"]
        RecommendedParams --> TaskSpecific["Task-Specific Adjustments"]
        TaskSpecific --> FinalConfig["Final Configuration"]
    end
```

Sources:
- Analysis based on directory structure: [marllib/marl/algos/hyperparams/finetuned/]()

## 7. Summary

Effective hyperparameter tuning is crucial for achieving optimal performance in multi-agent reinforcement learning. MARLlib provides a structured system for managing hyperparameters across different algorithms and environments, with pre-tuned configurations for common scenarios. By understanding the hyperparameter space and following the best practices outlined in this guide, researchers can more efficiently tune their MARL algorithms for specific tasks.

For implementation details on specific algorithms, refer to the algorithm documentation in section [Algorithm Categories](#3.1).

---

# Page: Development & Contribution

# Development & Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/Dockerfile](.devcontainer/Dockerfile)
- [.devcontainer/devcontainer.json](.devcontainer/devcontainer.json)
- [.devcontainer/postCreateCommand.sh](.devcontainer/postCreateCommand.sh)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [marllib/marl/algos/__init__.py](marllib/marl/algos/__init__.py)
- [marllib/marl/models/zoo/encoder/__init__.py](marllib/marl/models/zoo/encoder/__init__.py)

</details>



This guide provides detailed information for developers who want to contribute to MARLlib. It covers development environment setup, codebase structure, testing procedures, and the contribution workflow. For information about customizing models, please refer to [Customizing Models](#5.1), and for hyperparameter tuning, see [Hyperparameter Tuning](#5.2).

## Development Environment Setup

MARLlib provides two main approaches for setting up a development environment: using a Dev Container (recommended) or manual setup.

### Using Dev Container (Recommended)

The development container provides a consistent and ready-to-use environment with all dependencies pre-configured.

```mermaid
graph TD
    A["Clone Repository"] --> B["Open in VS Code"]
    B --> C["Install Dev Containers Extension"]
    C --> D["Reopen in Container"]
    D --> E["Container Setup Runs"]
    E --> F["Development Environment Ready"]
```

The development container:
- Is based on PyTorch 1.11.0 with CUDA 11.3
- Supports GPU acceleration if available
- Configures X server for environment rendering
- Sets up a large shared memory space (16GB)
- Automatically installs MARLlib as an editable package

Sources: [.devcontainer/devcontainer.json](), [.devcontainer/Dockerfile](), [.devcontainer/postCreateCommand.sh]()

### Manual Setup

If you prefer not to use containers, you can set up the development environment manually:

```bash
# Clone the repository
git clone https://github.com/Replicable-MARL/MARLlib.git
cd MARLlib

# Install MARLlib as an editable package with dependencies
pip install -e .

# Install test dependencies
pip install pytest pytest-cov

# Install specific protobuf version for Ray 1.8 compatibility
pip install protobuf==3.20
```

Sources: [.devcontainer/postCreateCommand.sh]()

## Codebase Structure

Understanding the codebase structure is essential for effective contribution:

```mermaid
graph TD
    A["MARLlib Repository"] --> B["marllib/"]
    A --> C[".github/"]
    A --> D[".devcontainer/"]
    
    B --> E["marl/"]
    E --> F["algos/"]
    F --> F1["run_cc.py (Centralized Critic)"]
    F --> F2["run_vd.py (Value Decomposition)"]
    F --> F3["run_il.py (Independent Learning)"]
    
    E --> G["models/"]
    G --> G1["base/"]
    G --> G2["zoo/"]
    G2 --> G3["encoder/"]
    
    E --> H["envs/"]
    H --> H1["Environment Wrappers"]
    H --> H2["Environment Registry"]
```

Sources: [marllib/marl/algos/__init__.py](), [marllib/marl/models/zoo/encoder/__init__.py]()

## Testing

### Running Tests

MARLlib uses pytest for testing. After setting up your development environment:

```bash
# Run all tests
pytest tests/

# Run with coverage
pytest --cov=marllib tests/
```

### Continuous Integration

The project uses GitHub Actions for continuous integration, automatically running tests on Python 3.8 with Ubuntu 20.04 for all push and pull request events.

```mermaid
graph TD
    A["Push or Pull Request"] --> B["GitHub Actions Triggered"]
    B --> C["Setup Python 3.8"]
    C --> D["Install Dependencies"]
    D --> E["Run Tests"]
    E -->|"Pass"| F["Ready for Review"]
    E -->|"Fail"| G["Fix Issues"]
    G --> A
```

Sources: [.github/workflows/test.yml]()

## Contribution Workflow

Contributing to MARLlib follows a standard open-source workflow:

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Fork"]
    B --> C["Set Up Development Environment"]
    C --> D["Create Branch"]
    D --> E["Make Changes"]
    E --> F["Run Tests"]
    F -->|"Tests Pass"| G["Commit Changes"]
    G --> H["Push to Fork"]
    H --> I["Create Pull Request"]
    I --> J["Code Review"]
    J --> K["Address Feedback"]
    K -->|"Approved"| L["Merged"]
    F -->|"Tests Fail"| M["Fix Issues"]
    M --> F
```

Sources: [.github/workflows/test.yml]()

## Coding Standards

When contributing to MARLlib:

1. Follow PEP 8 guidelines for Python code
2. Include appropriate docstrings for all public functions and classes
3. Maintain consistent code style with the existing codebase
4. Write tests for new functionality
5. Update documentation as needed

## Adding New Components

### Adding New Algorithms

MARLlib organizes algorithms into three categories:

| Category | Description | Implementation File |
|----------|-------------|---------------------|
| Independent Learning (IL) | Algorithms where agents learn independently | run_il.py |
| Centralized Critic (CC) | Algorithms using a centralized critic | run_cc.py |
| Value Decomposition (VD) | Algorithms that decompose a global value function | run_vd.py |

When adding a new algorithm:
1. Determine the appropriate category
2. Implement following the existing patterns in the corresponding file
3. Register the algorithm in the appropriate registry
4. Add configuration files as needed
5. Create tests to verify functionality
6. Update documentation

Sources: [marllib/marl/algos/__init__.py]()

### Adding New Models

New models should be compatible with the existing model architecture:

1. Determine if your model is MLP-based or RNN-based
2. Place implementation in the appropriate location under the `models/` directory
3. Ensure compatibility with the encoder system
4. Register the model in the model registry
5. Create tests to verify functionality

Sources: [marllib/marl/models/zoo/encoder/__init__.py]()

### Adding New Environments

To add support for a new environment:

1. Create a wrapper that conforms to MARLlib's environment interface
2. Register the environment in the appropriate registry
3. Add necessary configuration files
4. Create tests to verify integration
5. Update documentation with examples

## Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| Protobuf compatibility | MARLlib requires protobuf 3.20 for Ray 1.8.0 compatibility |
| CUDA errors | Ensure CUDA version is compatible with PyTorch 1.11.0 |
| Memory errors | The dev container uses 16GB shared memory; adjust if needed |
| TensorBoard issues | May be related to protobuf version; check versions |
| X server for rendering | Set up X server connection for environment visualization |

Sources: [.devcontainer/postCreateCommand.sh](), [.devcontainer/devcontainer.json](), [.devcontainer/Dockerfile]()

## Submission Guidelines

When submitting a pull request:

1. Ensure all tests pass
2. Include a clear description of the changes
3. Reference any related issues
4. Update documentation if necessary
5. Follow the existing code style and patterns
6. Be responsive to feedback during code review

The maintainers will review your contribution, provide feedback if necessary, and merge it when ready.

---

# Page: Resources

# Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/resources/awesome.rst](docs/source/resources/awesome.rst)
- [marllib/envs/base_env/config/overcooked.yaml](marllib/envs/base_env/config/overcooked.yaml)
- [marllib/envs/base_env/overcooked.py](marllib/envs/base_env/overcooked.py)
- [marllib/envs/global_reward_env/overcooked_fcoop.py](marllib/envs/global_reward_env/overcooked_fcoop.py)
- [setup.py](setup.py)

</details>



This page provides a comprehensive collection of resources related to the MARLlib framework and Multi-Agent Reinforcement Learning (MARL) in general. It serves as a centralized hub for researchers and practitioners looking to deepen their understanding of MARL concepts, access reference materials, or stay updated on developments in the field.

For information about specific algorithms implemented in MARLlib, see [Algorithms](#3), and for details about supported environments, see [Environments](#4).

## Repository Information

MARLlib is an open-source project hosted on GitHub. The repository contains the entire codebase, documentation, and example scripts.

**Repository URL**: https://github.com/Replicable-MARL/MARLlib

**Version Information**: The current release version of MARLlib is 1.0.3, as specified in the setup.py file.

```mermaid
graph TD
    subgraph "MARLlib Repository Structure"
        Main["GitHub Repository<br>Replicable-MARL/MARLlib"]
        Code["marllib/<br>Core Code"]
        Docs["docs/<br>Documentation"]
        Examples["examples/<br>Example Scripts"]
        Tests["tests/<br>Test Cases"]
        
        Main --> Code
        Main --> Docs
        Main --> Examples
        Main --> Tests
        
        Code --> Envs["environments"]
        Code --> Algos["algorithms"]
        Code --> Models["models"]
        Code --> Scripts["scripts"]
        
        Docs --> API["API Reference"]
        Docs --> Tutorials["Tutorials"]
        Docs --> Resources["Resources"]
    end
```

Sources: [setup.py:18-39](), [.github/workflows/publish.yml:1-35]()

## MARL Paper References

MARLlib provides a curated list of significant MARL papers categorized by the multi-agent environments they use for evaluation. This collection serves as a comprehensive reference for researchers and practitioners working in the field of MARL.

```mermaid
flowchart TD
    subgraph "MARL Paper Organization"
        Papers["MARL Papers"] --> |categorized by| Environments
        Papers --> |tagged with| Tags
        
        Environments --> MPE["Multi-Particle<br>Environment"]
        Environments --> SMAC["StarCraft<br>Multi-Agent Challenge"]
        Environments --> MAMuJoCo["Multi-Agent<br>MuJoCo"]
        Environments --> Football["Google Research<br>Football"]
        Environments --> Pommerman["Pommerman"]
        Environments --> LBFRWARE["LBF & RWARE"]
        Environments --> MetaDrive["MetaDrive"]
        Environments --> Hanabi["Hanabi"]
        Environments --> MAgent["MAgent"]
        Environments --> Other["Other Tasks"]
        Environments --> NewEnvs["New Environments"]
        
        Tags --> Basic["Basic [B]"]
        Tags --> InfoSharing["Information Sharing [S]"]
        Tags --> RoleGrouping["Behavior/Role Grouping [RG]"]
        Tags --> Imitation["Imitation [I]"]
        Tags --> Graph["Graph [G]"]
        Tags --> Exploration["Exploration [E]"]
        Tags --> Robust["Robust [R]"]
        Tags --> RewardShaping["Reward Shaping [P]"]
        Tags --> Offline["Offline [F]"]
        Tags --> TreeSearch["Tree Search [T]"]
        Tags --> MultiTask["Multi-task [MT]"]
    end
```

Sources: [docs/source/resources/awesome.rst:1-187]()

### Paper Tag Descriptions

MARLlib uses the following tags to categorize MARL papers based on their focus areas:

| Tag | Description | Abbreviation |
|-----|-------------|--------------|
| Basic | Fundamental MARL methods | [B] |
| Information Sharing | Methods focusing on communication mechanisms | [S] |
| Behavior/Role Grouping | Approaches that group agents by roles or behaviors | [RG] |
| Imitation | Learning from demonstration or imitation learning | [I] |
| Graph | Methods utilizing graph structures for representation | [G] |
| Exploration | Techniques for improved exploration in MARL | [E] |
| Robust | Methods focusing on robustness and adversarial training | [R] |
| Reward Shaping | Approaches that modify or shape reward functions | [P] |
| Offline | Methods for offline (batch) MARL | [F] |
| Tree Search | Approaches combining MARL with tree search | [T] |
| Multi-task | Methods for multi-task or transfer learning in MARL | [MT] |

Sources: [docs/source/resources/awesome.rst:14-14]()

### Papers by Environment

The papers are organized by the multi-agent environments they primarily focus on. Below is a breakdown of paper categories by environment:

#### MPE (Multi-Particle Environment)

MPE is a simple multi-agent particle environment with continuous observation and discrete action space, commonly used for testing MARL algorithms in cooperative, competitive, and mixed scenarios.

Notable papers include:
- Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments (2017)
- Learning attentional communication for multi-agent cooperation (2018)
- Qtran: Learning to factorize with transformation for cooperative multi-agent reinforcement learning (2019)
- The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games (2021)

Sources: [docs/source/resources/awesome.rst:16-38]()

#### SMAC (StarCraft Multi-Agent Challenge)

SMAC is based on the StarCraft II game and focuses on micromanagement challenges where each unit is controlled by an independent agent.

Notable papers include:
- Value-Decomposition Networks For Cooperative Multi-Agent Learning (2017)
- QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning (2018)
- MAVEN: Multi-Agent Variational Exploration (2019)
- ROMA: Multi-Agent Reinforcement Learning with Emergent Roles (2020)

Sources: [docs/source/resources/awesome.rst:40-92]()

#### MAMuJoCo (Multi-Agent MuJoCo)

MAMuJoCo extends the MuJoCo physics engine for multi-agent continuous control tasks.

Notable papers include:
- FACMAC: Factored Multi-Agent Centralised Policy Gradients (2020)
- Trust Region Policy Optimisation in Multi-Agent Reinforcement Learning (2021)
- A Game-Theoretic Approach to Multi-Agent Trust Region Optimization (2021)

Sources: [docs/source/resources/awesome.rst:94-102]()

#### Other Environments

The collection also includes papers focusing on other environments such as:
- Google Research Football
- Pommerman
- LBF & RWARE
- MetaDrive
- Hanabi
- MAgent
- Various other environments and tasks

Sources: [docs/source/resources/awesome.rst:104-187]()

## Supported Environments in MARLlib

MARLlib supports a wide range of multi-agent environments for training and evaluation. The diagram below shows the relationship between the environment interfaces and specific implementations.

```mermaid
graph TD
    subgraph "Environment System"
        EnvRegistry["Environment Registry"] --> |registers| Envs["Environment Classes"]
        EnvRegistry --> MPE["MPE Environment"]
        EnvRegistry --> SMAC["SMAC Environment"]
        EnvRegistry --> MAMuJoCo["MAMuJoCo Environment"]
        EnvRegistry --> Football["Google Football"]
        EnvRegistry --> Pommerman["Pommerman"]
        EnvRegistry --> RWARE["RWARE Environment"]
        EnvRegistry --> Overcooked["Overcooked Environment"]
        
        CoopRegistry["Cooperative Environment Registry"]
        CoopRegistry --> |registers| CoopEnvs["Cooperative Environment Wrappers"]
        
        Overcooked --> |implementation| OvercookedImpl["RLlibOverCooked Class"]
        OvercookedImpl --> |cooperative wrapper| OvercookedCoop["RLlibOverCooked_FCOOP"]
    end
```

Sources: [marllib/envs/base_env/overcooked.py:43-102](), [marllib/envs/global_reward_env/overcooked_fcoop.py:23-23](), [marllib/envs/base_env/config/overcooked.yaml:1-32]()

### Environment Configuration Example

Each environment in MARLlib has a corresponding configuration file that specifies its parameters. Below is an example of the Overcooked environment configuration:

```yaml
env: overcooked

env_args:
  map_name: "asymmetric_advantages"  # Layout file name
  horizon: 200                      # Maximum episode length

mask_flag: False                    # Whether to use action masking
global_state_flag: False            # Whether to use global state
opp_action_in_cc: True              # Include opponent actions in centralized critic
agent_level_batch_update: True      # Update policies at the agent level
```

Sources: [marllib/envs/base_env/config/overcooked.yaml:23-32]()

## Learning Resources and Tutorials

To help users get started with MARLlib and MARL in general, here are some recommended learning resources:

1. **MARLlib Documentation**: The official documentation provides comprehensive guides on using the library.

2. **MARL Tutorials**:
   - Introduction to MARL concepts and algorithms
   - Environment setup and configuration
   - Algorithm implementation and customization
   - Experiment design and evaluation

3. **Related Courses and Materials**:
   - Reinforcement Learning courses that include MARL components
   - Online tutorials and blog posts about MARL
   - Conference presentations and workshop materials

## Community and Contribution

MARLlib is an open-source project that welcomes contributions from the community. Here's how you can get involved:

1. **Report Issues**: If you encounter bugs or have feature requests, submit an issue on GitHub.

2. **Contribute Code**: Contributions to the codebase are welcome through pull requests.

3. **Improve Documentation**: Help improve the documentation to make MARLlib more accessible.

4. **Share Examples**: Create and share example scripts demonstrating MARLlib's capabilities.

```mermaid
graph LR
    subgraph "Contribution Process"
        Issue["Issue Identification"] --> Fork["Fork Repository"]
        Fork --> Branch["Create Branch"]
        Branch --> Code["Implement Changes"]
        Code --> Test["Test Changes"]
        Test --> PR["Submit Pull Request"]
        PR --> Review["Code Review"]
        Review --> Merge["Merge to Main"]
    end
```

Sources: [.github/workflows/publish.yml:10-35]()

## Future Developments and Roadmap

The MARLlib team continues to enhance the library with new features, algorithms, and environment support. Some planned developments include:

1. **New Algorithm Implementations**: Continued expansion of the algorithmic portfolio.

2. **Additional Environment Support**: Integration with more multi-agent environments.

3. **Performance Improvements**: Optimization for better training efficiency.

4. **Enhanced Visualization Tools**: Better tools for visualizing agent behaviors and learning progress.

5. **Improved Documentation**: Expanded tutorials and example cases.

For more detailed information about the future roadmap, see [Roadmap & Future Work](#6.3).

---

# Page: MARL Background

# MARL Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/images/coma.png](docs/source/images/coma.png)
- [docs/source/images/ctde.png](docs/source/images/ctde.png)
- [docs/source/images/gaming.jpg](docs/source/images/gaming.jpg)
- [docs/source/images/iddpg.png](docs/source/images/iddpg.png)
- [docs/source/images/ippo.png](docs/source/images/ippo.png)
- [docs/source/images/maa2c.png](docs/source/images/maa2c.png)
- [docs/source/images/maddpg.png](docs/source/images/maddpg.png)
- [docs/source/images/mappo.png](docs/source/images/mappo.png)
- [docs/source/images/realworld.jpg](docs/source/images/realworld.jpg)
- [docs/source/images/relation.png](docs/source/images/relation.png)
- [docs/source/images/vda2c.png](docs/source/images/vda2c.png)
- [docs/source/intro_marl/marl.rst](docs/source/intro_marl/marl.rst)
- [docs/source/intro_marl/rl.rst](docs/source/intro_marl/rl.rst)
- [docs/source/intro_marl/survey.rst](docs/source/intro_marl/survey.rst)

</details>



This page provides a comprehensive overview of Multi-Agent Reinforcement Learning (MARL), covering the foundational concepts, key paradigms, and important relationships in MARL systems. This page focuses on the theoretical background rather than implementation details. For information about specific MARL algorithms implemented in MARLlib, see [Algorithms](#3).

## What is Multi-Agent Reinforcement Learning?

Multi-Agent Reinforcement Learning (MARL) extends single-agent Reinforcement Learning (RL) to environments where multiple learning agents interact with each other while sharing an environment. Unlike traditional RL, MARL must address challenges such as coordination, competition, and communication between agents.

In MARL, multiple agents learn simultaneously, with each agent's actions affecting not only its own rewards but also the state transitions and rewards of other agents. This interdependence creates a much more complex learning environment compared to single-agent settings.

```mermaid
graph TD
    subgraph "MARL System"
        A["Agent 1"] <-->|"Interaction"| E["Environment"]
        B["Agent 2"] <-->|"Interaction"| E
        C["Agent 3"] <-->|"Interaction"| E
        D["Agent N"] <-->|"Interaction"| E
        
        A <-.->|"Indirect Influence"| B
        B <-.->|"Indirect Influence"| C
        C <-.->|"Indirect Influence"| D
        A <-.->|"Indirect Influence"| D
    end
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: docs/source/intro_marl/marl.rst, docs/source/intro_marl/survey.rst

## From RL to MARL

### Reinforcement Learning Basics

Reinforcement Learning focuses on goal-directed learning from interaction. A learning entity (agent) discovers which strategy produces the greatest reward through trial and error. The agent interacts with its environment, takes actions, observes the resulting state changes, and receives rewards.

### Multi-Agent Extension

MARL extends this framework to multiple agents, adding layers of complexity:

1. **Observation complexity**: Agents may have partial or different views of the environment
2. **Action space complexity**: The joint action space grows exponentially with the number of agents
3. **Credit assignment**: Determining which agent's actions contributed to received rewards
4. **Non-stationarity**: From any agent's perspective, the environment appears non-stationary due to other agents also learning and changing their policies

### POMDP in MARL

In MARL, agents typically operate in a Partially Observable Markov Decision Process (POMDP) setting, where they can only access partial information about the environment state. This partial observability introduces additional challenges:

- Agents must make decisions based on limited information
- Each agent has its own perspective of the environment
- Agents need to infer the state of the environment and intentions of other agents from partial observations

```mermaid
graph LR
    subgraph "Single-Agent RL"
        A1["Agent"] -->|"Action"| E1["Environment"]
        E1 -->|"State & Reward"| A1
    end
    
    subgraph "Multi-Agent RL"
        A2["Agent 1"] -->|"Action"| E2["Environment"]
        A3["Agent 2"] -->|"Action"| E2
        A4["Agent N"] -->|"Action"| E2
        
        E2 -->|"Observation & Reward"| A2
        E2 -->|"Observation & Reward"| A3
        E2 -->|"Observation & Reward"| A4
    end
    
    style A1 fill:#f9f9f9
    style E1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style A3 fill:#f9f9f9
    style A4 fill:#f9f9f9
    style E2 fill:#f9f9f9
```

Sources: docs/source/intro_marl/rl.rst, docs/source/intro_marl/marl.rst

## MARL Learning Paradigms

MARL algorithms can be categorized based on their learning approaches. These paradigms define how agents learn policies and share information.

### Independent Learning

Independent Learning (IL) approaches treat each agent as an independent entity that learns its own policy without explicit coordination mechanisms.

- Each agent perceives the environment and other agents as part of its environment
- Each agent executes standard single-agent RL algorithms
- Simple to implement but often suboptimal in environments requiring coordination

```mermaid
graph TD
    subgraph "Independent Learning"
        A1["Agent 1"] -->|"Observe"| E["Environment"]
        A2["Agent 2"] -->|"Observe"| E
        A3["Agent N"] -->|"Observe"| E
        
        A1 -->|"Act"| E
        A2 -->|"Act"| E
        A3 -->|"Act"| E
        
        E -->|"Reward 1"| A1
        E -->|"Reward 2"| A2
        E -->|"Reward N"| A3
        
        A1 -->|"Update"| P1["Policy 1"]
        A2 -->|"Update"| P2["Policy 2"]
        A3 -->|"Update"| P3["Policy N"]
    end
    
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style A3 fill:#f9f9f9
    style E fill:#f9f9f9
    style P1 fill:#f9f9f9
    style P2 fill:#f9f9f9
    style P3 fill:#f9f9f9
```

### Centralized Training Decentralized Execution (CTDE)

The CTDE framework is a widely used approach in MARL where:

- During training, agents can access global information (state, other agents' observations, actions, etc.)
- During execution, agents make decisions based only on their local observations
- This balances coordination learning with deployment practicality

CTDE approaches can be further divided into two main categories:

#### 1. Centralized Critic (CC)

CC approaches maintain decentralized policies (actors) but use a centralized value function (critic) during training:

- Actors: Each agent has its own policy network that maps from local observations to actions
- Critic: A centralized network uses global information to evaluate the joint actions of all agents
- The critic helps agents learn coordinated behaviors while the decentralized policies enable independent execution

```mermaid
graph TD
    subgraph "Centralized Critic Approach"
        O1["Observation 1"] --> A1["Actor 1"]
        O2["Observation 2"] --> A2["Actor 2"]
        
        A1 -->|"Action 1"| E["Environment"]
        A2 -->|"Action 2"| E
        
        E -->|"Global State"| CC["Centralized Critic"]
        E -->|"Joint Reward"| CC
        E -->|"New Observations"| O1
        E -->|"New Observations"| O2
        
        A1 -->|"Action 1"| CC
        A2 -->|"Action 2"| CC
        
        CC -->|"Critic Value"| A1
        CC -->|"Critic Value"| A2
    end
    
    style O1 fill:#f9f9f9
    style O2 fill:#f9f9f9
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style E fill:#f9f9f9
    style CC fill:#f9f9f9
```

#### 2. Value Decomposition (VD)

VD approaches decompose a centralized value function into individual value functions:

- Each agent maintains an individual value function
- A mixing network combines individual value functions to estimate the joint team value
- This enables efficient credit assignment while maintaining decentralized execution

```mermaid
graph TD
    subgraph "Value Decomposition Approach"
        O1["Observation 1"] --> Q1["Q-Network 1"]
        O2["Observation 2"] --> Q2["Q-Network 2"]
        
        Q1 -->|"Local Q-value 1"| MN["Mixing Network"]
        Q2 -->|"Local Q-value 2"| MN
        
        MN -->|"Global Q-value"| L["Loss Function"]
        
        G["Global State"] --> MN
        
        A1["Action 1"] -->|"Execute"| E["Environment"]
        A2["Action 2"] -->|"Execute"| E
        
        Q1 -->|"Select"| A1
        Q2 -->|"Select"| A2
        
        E -->|"Reward"| L
        E -->|"New Observations"| O1
        E -->|"New Observations"| O2
    end
    
    style O1 fill:#f9f9f9
    style O2 fill:#f9f9f9
    style Q1 fill:#f9f9f9
    style Q2 fill:#f9f9f9
    style MN fill:#f9f9f9
    style L fill:#f9f9f9
    style G fill:#f9f9f9
    style A1 fill:#f9f9f9
    style A2 fill:#f9f9f9
    style E fill:#f9f9f9
```

### Fully Centralized Learning

In fully centralized learning, the multi-agent system is treated as a single entity:

- All agents and their action spaces are combined into one meta-agent
- Standard single-agent RL algorithms are applied to this meta-agent
- This approach is only suitable for smaller systems with cooperative agents, as it becomes intractable for large agent numbers or competitive settings

Sources: docs/source/intro_marl/survey.rst, docs/source/intro_marl/marl.rst, docs/source/images/mappo.png, docs/source/images/vda2c.png, docs/source/images/maa2c.png, docs/source/images/iddpg.png

## Agent Relationships in MARL

The relationships between agents significantly influence the design and performance of MARL algorithms.

### Task Modes

Task modes define how agents work and learn together:

#### Cooperative Mode

In a strictly cooperative setting, agents share a common reward function and work together toward a shared goal:

- Agents receive the same global reward
- Success depends on coordinated actions
- Examples: team sports games, cooperative navigation

#### Collaborative Mode

In collaborative settings, agents have individual rewards but need to work together:

- Agents receive individual rewards but still need to coordinate
- Potential conflicts of interest may arise
- Examples: traffic systems, resource allocation problems

#### Competitive Mode

In competitive settings, agents have different or opposing objectives:

- Zero-sum games: one agent's gain equals another's loss
- Agents may act adversarially
- Examples: zero-sum games, adversarial environments

#### Mixed Mode

Many real-world scenarios involve a mixture of cooperation and competition:

- Agents may cooperate within teams but compete against other teams
- Allies and adversaries can change over time
- Examples: mixed cooperative-competitive games, economic markets

```mermaid
graph LR
    subgraph "Agent Relationships"
        TM["Task Mode"] --> CM1["Cooperative"]
        TM --> CM2["Collaborative"]
        TM --> CM3["Competitive"]
        TM --> CM4["Mixed"]
        
        AT["Agent Types"] --> AT1["Homogeneous Agents"]
        AT --> AT2["Heterogeneous Agents"]
    end
    
    style TM fill:#f9f9f9
    style CM1 fill:#f9f9f9
    style CM2 fill:#f9f9f9
    style CM3 fill:#f9f9f9
    style CM4 fill:#f9f9f9
    style AT fill:#f9f9f9
    style AT1 fill:#f9f9f9
    style AT2 fill:#f9f9f9
```

### Agent Types

The similarity between agents also impacts algorithm design:

#### Homogeneous Agents

Homogeneous agents share the same policy architecture and capabilities:

- Agents differ only in their observations and possibly their specific roles
- Parameter sharing between agents is common
- Training can be more efficient due to shared experiences

#### Heterogeneous Agents

Heterogeneous agents may have different capabilities, observations, or action spaces:

- Different agents may have different architectures or parameters
- Agents may have different roles or abilities
- Learning becomes more complex due to specialized policies

Sources: docs/source/intro_marl/survey.rst, docs/source/images/relation.png

## MARL Environments and Tasks

MARL research and applications span diverse environments, from simple abstract simulations to complex real-world problems.

### Matrix Games and Grid Worlds

Simple environments that help test and develop fundamental MARL concepts:

- **Matrix Games**: Simplified environments with discrete state and action spaces
- **Two-step Games**: Tests if agents can learn to cooperate by sacrificing individual rewards
- **Grid Worlds**: 2D environments with grid-based movement and observations

These environments are useful for testing coordination, cooperation, and credit assignment.

### Gaming and Physical Simulations

More complex environments that bridge abstract concepts with real-world challenges:

- **StarCraft Multi-Agent Challenge (SMAC)**: Cooperative discrete control
- **Multi-Agent MuJoCo (MAMuJoCo)**: Continuous control in physics-based environments
- **Multi-Agent Particle Environment (MPE)**: Scenarios with various task modes
- **Pommerman**: Tests adversarial agent behavior

These environments allow for more realistic testing of MARL algorithms with manageable computational requirements.

### Real-World Applications

Tasks oriented toward practical applications:

- **Traffic Systems**: Coordinating traffic signals and autonomous vehicles
- **Autonomous Driving**: Multi-agent navigation and collision avoidance
- **Supply Chain Management**: Coordinating multiple decision-makers in logistics
- **Robotics**: Coordinating multiple robots for collaborative tasks

These applications demonstrate how MARL can address complex real-world problems.

```mermaid
graph LR
    subgraph "MARL Tasks by Complexity"
        Task1["Matrix Games"] --> Task2["Grid Worlds"]
        Task2 --> Task3["Gaming Simulations"]
        Task3 --> Task4["Physical Simulations"]
        Task4 --> Task5["Real-World Applications"]
    end
    
    style Task1 fill:#f9f9f9
    style Task2 fill:#f9f9f9
    style Task3 fill:#f9f9f9
    style Task4 fill:#f9f9f9
    style Task5 fill:#f9f9f9
```

The following table summarizes common MARL environments and their characteristics:

| Environment Type | Examples | Task Modes | Control Type | Key Challenges |
|------------------|----------|------------|--------------|----------------|
| Matrix Games | Two-step Game | Cooperative | Discrete | Credit assignment, Cooperation |
| Grid Worlds | LBF, RWARE, MAgent | Mixed | Discrete | Sparse rewards, Many agents |
| Gaming Simulations | SMAC, Pommerman, Hanabi | Cooperative, Mixed | Discrete | Partial observability, Coordination |
| Physical Simulations | MAMuJoCo, MPE | Cooperative, Mixed | Continuous | Continuous control, Physics modeling |
| Real-World | Traffic systems, Football | Collaborative | Mixed | Reality gap, Safety constraints |

Sources: docs/source/intro_marl/survey.rst, docs/source/images/gaming.jpg, docs/source/images/realworld.jpg

## Knowledge Sharing in MARL

Knowledge sharing mechanisms enable agents to learn more efficiently by leveraging shared experiences and information.

### Agent-Level Knowledge Sharing

At the agent level, knowledge sharing focuses on enhancing sample efficiency and learning speed:

- **Parameter Sharing**: Agents share neural network parameters, enabling faster learning through shared experiences
- **Experience Replay Sharing**: Agents share experiences in their replay buffers
- **Policy Distillation**: Knowledge transfer from trained to untrained agents

This approach is particularly useful for homogeneous agents with similar roles.

### Scenario-Level Knowledge Sharing

At the scenario level, knowledge sharing aims to develop multi-task MARL frameworks:

- **Transformer-Based Architectures**: Enable knowledge transfer across different scenarios
- **Meta-Learning Approaches**: Help agents quickly adapt to new scenarios within the same domain
- **Curriculum Learning**: Progressively increasing scenario difficulty for better generalization

This level of sharing helps agents efficiently adapt to new scenarios within the same domain.

### Task-Level Knowledge Sharing

At the task level, the goal is to develop general strategies applicable across different domains:

- **Transfer Learning**: Transferring knowledge from one task domain to another
- **Common Principles**: Identifying fundamental strategies applicable across different tasks
- **General Intelligence**: Moving toward artificial general intelligence through comprehensive task understanding

This is the most challenging level of knowledge sharing but offers the greatest potential for general AI advancement.

```mermaid
graph TD
    subgraph "Knowledge Sharing Hierarchy"
        KS["Knowledge Sharing"] --> AL["Agent Level"]
        KS --> SL["Scenario Level"]
        KS --> TL["Task Level"]
        
        AL --> AL1["Parameter Sharing"]
        AL --> AL2["Experience Sharing"]
        AL --> AL3["Policy Distillation"]
        
        SL --> SL1["Transformer Architecture"]
        SL --> SL2["Meta-Learning"]
        SL --> SL3["Curriculum Learning"]
        
        TL --> TL1["Transfer Learning"]
        TL --> TL2["Common Principles"]
        TL --> TL3["General Intelligence"]
    end
    
    style KS fill:#f9f9f9
    style AL fill:#f9f9f9
    style SL fill:#f9f9f9
    style TL fill:#f9f9f9
    style AL1 fill:#f9f9f9
    style AL2 fill:#f9f9f9
    style AL3 fill:#f9f9f9
    style SL1 fill:#f9f9f9
    style SL2 fill:#f9f9f9
    style SL3 fill:#f9f9f9
    style TL1 fill:#f9f9f9
    style TL2 fill:#f9f9f9
    style TL3 fill:#f9f9f9
```

Sources: docs/source/intro_marl/survey.rst

## MARL Algorithm Categories

MARL algorithms can be categorized based on their learning approaches and coordination mechanisms. The following diagram illustrates the main MARL algorithm categories available in MARLlib:

```mermaid
graph TD
    subgraph "MARL Algorithm Categories"
        MARL["MARL Algorithms"] --> IL["Independent Learning"]
        MARL --> CTDE["Centralized Training Decentralized Execution"]
        MARL --> FC["Fully Centralized"]
        
        IL --> IL1["Independent Q-Learning (IQL)"]
        IL --> IL2["Independent Actor-Critic (IA2C)"]
        IL --> IL3["Independent DDPG (IDDPG)"]
        IL --> IL4["Independent PPO (IPPO)"]
        
        CTDE --> CC["Centralized Critic"]
        CTDE --> VD["Value Decomposition"]
        
        CC --> CC1["Multi-Agent A2C (MAA2C)"]
        CC --> CC2["Multi-Agent DDPG (MADDPG)"]
        CC --> CC3["Multi-Agent PPO (MAPPO)"]
        CC --> CC4["COMA"]
        CC --> CC5["HAPPO"]
        
        VD --> VD1["Value Decomposition Networks (VDN)"]
        VD --> VD2["QMIX"]
        VD --> VD3["FACMAC"]
        VD --> VD4["Value Decomposition A2C (VDA2C)"]
        VD --> VD5["Value Decomposition PPO (VDPPO)"]
    end
    
    style MARL fill:#f9f9f9
    style IL fill:#f9f9f9
    style CTDE fill:#f9f9f9
    style FC fill:#f9f9f9
    style IL1 fill:#f9f9f9
    style IL2 fill:#f9f9f9
    style IL3 fill:#f9f9f9
    style IL4 fill:#f9f9f9
    style CC fill:#f9f9f9
    style VD fill:#f9f9f9
    style CC1 fill:#f9f9f9
    style CC2 fill:#f9f9f9
    style CC3 fill:#f9f9f9
    style CC4 fill:#f9f9f9
    style CC5 fill:#f9f9f9
    style VD1 fill:#f9f9f9
    style VD2 fill:#f9f9f9
    style VD3 fill:#f9f9f9
    style VD4 fill:#f9f9f9
    style VD5 fill:#f9f9f9
```

This classification reflects the core design principles of different MARL approaches and helps in selecting appropriate algorithms for specific tasks:

- **Independent Learning**: Simple, scalable, but potentially suboptimal in strongly coordinated tasks
- **Centralized Critic**: Balances coordination with decentralized execution, applicable to various task types
- **Value Decomposition**: Particularly effective for cooperative tasks with global rewards
- **Fully Centralized**: Simple but limited to small-scale cooperative settings

For detailed information about specific algorithm implementations in MARLlib, see [Algorithms](#3).

Sources: docs/source/intro_marl/survey.rst, docs/source/images/mappo.png, docs/source/images/vda2c.png, docs/source/images/maa2c.png, docs/source/images/iddpg.png

## Current Challenges and Future Directions

MARL research continues to address several key challenges:

### Scalability
- Handling large numbers of agents efficiently
- Reducing the exponential growth of joint action spaces
- Developing scalable coordination mechanisms

### Sample Efficiency
- Reducing the data requirements for learning effective policies
- Developing more efficient exploration strategies in multi-agent settings
- Leveraging shared knowledge to accelerate learning

### Non-Stationarity
- Addressing the changing behavior of other learning agents
- Developing stable learning algorithms in dynamic multi-agent environments
- Balancing adaptation with stability

### Credit Assignment
- Determining the contribution of each agent to team success
- Designing reward structures that promote effective coordination
- Balancing individual and team objectives

The future of MARL is moving toward more general, adaptable, and efficient algorithms that can:
- Transfer knowledge across different tasks and domains
- Scale to large numbers of agents and complex environments
- Bridge the gap between simulation and real-world applications
- Incorporate human knowledge and preferences

Sources: docs/source/intro_marl/marl.rst, docs/source/intro_marl/survey.rst

## MARL in the Context of MARLlib

MARLlib implements many of the MARL concepts and algorithms discussed in this background. The library organizes algorithms according to the categorization presented earlier and provides standardized interfaces for different environments.

```mermaid
graph TD
    subgraph "MARLlib Architecture"
        MAU["MARLlib API User"] --> MAE["MARLlib Environment API"]
        MAU --> MAA["MARLlib Algorithm API"]
        MAU --> MAM["MARLlib Model API"]
        MAU --> MAT["MARLlib Training API"]
        
        MAE --> EIMP["Environment Implementations"]
        MAA --> AIMP["Algorithm Implementations"]
        MAM --> MIMP["Model Implementations"]
        
        EIMP --> EIL["Independent Learning Environments"]
        EIMP --> ECC["Centralized Critic Environments"]
        EIMP --> EVD["Value Decomposition Environments"]
        
        AIMP --> AIL["Independent Learning Algorithms"]
        AIMP --> ACC["Centralized Critic Algorithms"]
        AIMP --> AVD["Value Decomposition Algorithms"]
        
        MIMP --> MIL["Independent Learning Models"]
        MIMP --> MCC["Centralized Critic Models"]
        MIMP --> MVD["Value Decomposition Models"]
    end
    
    style MAU fill:#f9f9f9
    style MAE fill:#f9f9f9
    style MAA fill:#f9f9f9
    style MAM fill:#f9f9f9
    style MAT fill:#f9f9f9
    style EIMP fill:#f9f9f9
    style AIMP fill:#f9f9f9
    style MIMP fill:#f9f9f9
    style EIL fill:#f9f9f9
    style ECC fill:#f9f9f9
    style EVD fill:#f9f9f9
    style AIL fill:#f9f9f9
    style ACC fill:#f9f9f9
    style AVD fill:#f9f9f9
    style MIL fill:#f9f9f9
    style MCC fill:#f9f9f9
    style MVD fill:#f9f9f9
```

MARLlib provides implementations of algorithms from all major MARL categories discussed in this background document, along with support for various multi-agent environments and tasks.

For detailed information about MARLlib's implementation of these concepts, see [Core Architecture](#1.2) and [Algorithms](#3).

Sources: docs/source/intro_marl/survey.rst, docs/source/intro_marl/marl.rst

---

# Page: Paper References

# Paper References

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [docs/source/resources/awesome.rst](docs/source/resources/awesome.rst)
- [marllib/envs/base_env/config/overcooked.yaml](marllib/envs/base_env/config/overcooked.yaml)
- [marllib/envs/base_env/overcooked.py](marllib/envs/base_env/overcooked.py)
- [marllib/envs/global_reward_env/overcooked_fcoop.py](marllib/envs/global_reward_env/overcooked_fcoop.py)
- [setup.py](setup.py)

</details>



This page provides a comprehensive list of academic papers that form the theoretical foundation of MARLlib. These references are organized by environment and include tags to indicate specific sub-topics within multi-agent reinforcement learning. For information about general MARL background, see [MARL Background](#6.1).

## Paper Classification System

MARLlib's paper references are organized using a tagging system that identifies key focus areas in multi-agent reinforcement learning research. The following tags are used throughout this document:

- **[B]** Basic - Core MARL algorithms and foundational techniques
- **[S]** Information Sharing - Communication and information exchange between agents
- **[RG]** Behavior/Role Grouping - Techniques for agent role assignment and grouping
- **[I]** Imitation - Learning from demonstrations or other agents
- **[G]** Graph - Graph-based representations and methods
- **[E]** Exploration - Exploration strategies for MARL
- **[R]** Robust - Robust MARL methods against adversaries or uncertainty
- **[P]** Reward Shaping - Modified reward structures to enhance learning
- **[F]** Offline - Offline MARL methods using pre-collected data
- **[T]** Tree Search - Monte Carlo Tree Search and related planning methods
- **[MT]** Multi-task - Methods for handling multiple tasks or transfer learning

The following diagram shows how these research areas relate to MARLlib's algorithm categories:

```mermaid
graph LR
    subgraph "Research Areas"
        B["[B] Basic"]
        S["[S] Information Sharing"]
        RG["[RG] Behavior/Role Grouping"]
        I["[I] Imitation"]
        G["[G] Graph"]
        E["[E] Exploration"]
        R["[R] Robust"]
        P["[P] Reward Shaping"]
        F["[F] Offline"]
        T["[T] Tree Search"]
        MT["[MT] Multi-task"]
    end
    
    subgraph "MARLlib Algorithm Categories"
        IL["Independent Learning"]
        CC["Centralized Critic"]
        VD["Value Decomposition"]
    end
    
    B --> IL
    B --> CC
    B --> VD
    S --> CC
    RG --> IL
    RG --> CC
    G --> IL
    G --> CC
    E --> IL
    E --> VD
    R --> IL
    R --> CC
    P --> IL
    P --> VD
```

Sources: [docs/source/resources/awesome.rst:1-14]()

## Environment-Based Paper Organization

MARLlib's algorithm implementations are based on and evaluated in several multi-agent environments. Below, we list key papers organized by environment.

### Multi-Particle Environment (MPE)

MPE is a simple multi-agent particle world with continuous observation and discrete action spaces.

Key papers:
- **MADDPG** - "Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments" (2017)
- **QMIX** - "QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning" (2018)
- **MAPPO** - "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games" (2021)

```mermaid
flowchart TD
    MPE["Multi-Particle Environment"]
    
    MPE --> MADDPG["MADDPG (2017)\nMulti-Agent Actor-Critic"]
    MPE --> TARMAC["TARMAC (2019)\nTargeted Communication"]
    MPE --> SQDDPG["SQDDPG (2020)\nShared Experience Actor-Critic"]
    MPE --> MAPPO["MAPPO (2021)\nMulti-Agent PPO"]
    
    subgraph "Algorithm Type"
        MADDPG -.- CC["Centralized Critic"]
        TARMAC -.- S["Information Sharing"]
        SQDDPG -.- CC
        MAPPO -.- CC
    end
```

Sources: [docs/source/resources/awesome.rst:16-38]()

### StarCraft Multi-Agent Challenge (SMAC)

SMAC is based on the StarCraft II game and focuses on micromanagement challenges where each unit is controlled by an independent agent.

Key papers:
- **VDN** - "Value-Decomposition Networks For Cooperative Multi-Agent Learning" (2017)
- **QMIX** - "QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning" (2018)
- **COMA** - "Counterfactual Multi-Agent Policy Gradients" (2018)
- **MAVEN** - "MAVEN: Multi-Agent Variational Exploration" (2019)
- **ROMA** - "ROMA: Multi-Agent Reinforcement Learning with Emergent Roles" (2020)
- **FACMAC** - "FACMAC: Factored Multi-Agent Centralised Policy Gradients" (2020)

```mermaid
flowchart TD
    SMAC["StarCraft Multi-Agent Challenge"]
    
    SMAC --> VDN["VDN (2017)\nValue Decomposition Networks"]
    SMAC --> QMIX["QMIX (2018)\nMonotonic Value Function"]
    SMAC --> COMA["COMA (2018)\nCounterfactual Multi-Agent Policy Gradients"]
    SMAC --> MAVEN["MAVEN (2019)\nMulti-Agent Variational Exploration"]
    SMAC --> ROMA["ROMA (2020)\nEmergent Roles"]
    SMAC --> FACMAC["FACMAC (2020)\nFactored Multi-Agent Centralised Policy Gradients"]
    
    subgraph "Algorithm Categories"
        VDN -.- VD["Value Decomposition"]
        QMIX -.- VD
        COMA -.- CC["Centralized Critic"]
        MAVEN -.- E["Exploration"]
        ROMA -.- RG["Role Grouping"]
        FACMAC -.- CC
    end
```

Sources: [docs/source/resources/awesome.rst:40-91]()

### Multi-Agent MuJoCo (MAMuJoCo)

MAMuJoCo extends the MuJoCo continuous control environment to multi-agent settings where agents control different joints or body parts.

Key papers:
- **FACMAC** - "FACMAC: Factored Multi-Agent Centralised Policy Gradients" (2020)
- **HAPPO** - "Trust Region Policy Optimisation in Multi-Agent Reinforcement Learning" (2021)
- **MAPPO** - "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games" (2021)

Sources: [docs/source/resources/awesome.rst:94-102]()

### Google Research Football

This environment provides a challenging multi-agent environment based on football (soccer) simulation.

Key papers:
- "Adaptive Inner-reward Shaping in Sparse Reward Games" (2020)
- "Factored action spaces in deep reinforcement learning" (2021)
- "Celebrating Diversity in Shared Multi-Agent Reinforcement Learning" (2021)

Sources: [docs/source/resources/awesome.rst:104-113]()

### Other Environments

MARLlib also supports and references papers for several other environments:

- **Pommerman**: A multi-agent game based on Bomberman
- **LBF & RWARE**: Level-based foraging and multi-agent warehouse environments
- **MetaDrive**: Traffic simulation environment
- **Hanabi**: Cooperative card game environment
- **MAgent**: Large-scale multi-agent grid world
- **Overcooked**: Cooperative cooking game

Sources: [docs/source/resources/awesome.rst:115-180](), [marllib/envs/base_env/overcooked.py:1-103](), [marllib/envs/base_env/config/overcooked.yaml:1-32]()

## Algorithm Implementation References

MARLlib implements several key MARL algorithms based on the papers listed above. The following diagram shows the relationship between paper categories and algorithm implementations:

```mermaid
graph TD
    subgraph "Algorithm Categories"
        IL["Independent Learning"]
        CC["Centralized Critic"]
        VD["Value Decomposition"]
    end
    
    subgraph "Algorithm Implementations"
        IL --> IPPO["IPPO\nIndependent PPO"]
        IL --> IA2C["IA2C\nIndependent A2C"]
        IL --> IDDPG["IDDPG\nIndependent DDPG"]
        IL --> IQL["IQL\nIndependent Q-Learning"]
        
        CC --> MAPPO["MAPPO\nMulti-Agent PPO"]
        CC --> MADDPG["MADDPG\nMulti-Agent DDPG"]
        CC --> MAA2C["MAA2C\nMulti-Agent A2C"]
        CC --> COMA["COMA\nCounterfactual Multi-Agent"]
        CC --> HAPPO["HAPPO\nHeterogeneous-Agent PPO"]
        
        VD --> VDN["VDN\nValue Decomposition Network"]
        VD --> QMIX["QMIX"]
        VD --> FACMAC["FACMAC\nFactored Multi-Agent"]
    end
    
    subgraph "Key Papers"
        P1["VDN - Sunehag et al. (2017)"]
        P2["QMIX - Rashid et al. (2018)"]
        P3["COMA - Foerster et al. (2018)"]
        P4["MADDPG - Lowe et al. (2017)"]
        P5["MAPPO - Yu et al. (2021)"]
        P6["FACMAC - Peng et al. (2020)"]
        P7["HAPPO - Kuba et al. (2021)"]
    end
    
    P1 --> VDN
    P2 --> QMIX
    P3 --> COMA
    P4 --> MADDPG
    P5 --> MAPPO
    P6 --> FACMAC
    P7 --> HAPPO
```

Sources: [docs/source/resources/awesome.rst:1-180]()

### Key Algorithm Papers

| Algorithm | Paper Title | Year | Authors | Category |
|-----------|-------------|------|---------|----------|
| VDN | Value-Decomposition Networks For Cooperative Multi-Agent Learning | 2017 | Sunehag et al. | Value Decomposition |
| QMIX | QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning | 2018 | Rashid et al. | Value Decomposition |
| MADDPG | Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments | 2017 | Lowe et al. | Centralized Critic |
| COMA | Counterfactual Multi-Agent Policy Gradients | 2018 | Foerster et al. | Centralized Critic |
| MAPPO | The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games | 2021 | Yu et al. | Centralized Critic |
| FACMAC | FACMAC: Factored Multi-Agent Centralised Policy Gradients | 2020 | Peng et al. | Value Decomposition |
| HAPPO | Trust Region Policy Optimisation in Multi-Agent Reinforcement Learning | 2021 | Kuba et al. | Centralized Critic |

Sources: [docs/source/resources/awesome.rst:19-102]()

## New Environment Papers

In addition to the algorithms, MARLlib also references recent papers introducing new multi-agent environments that could be incorporated in future versions:

- **SMACv2** - "SMACv2: A New Benchmark for Cooperative Multi-Agent Reinforcement Learning" (2022)
- **MATE** - "MATE: Benchmarking Multi-Agent Reinforcement Learning in Distributed Target Coverage Control" (2022)
- **Nocturne** - "Nocturne: a scalable driving benchmark for bringing multi-agent learning one step closer to the real world" (2022)
- **GoBigger** - "GoBigger: A Scalable Platform for Cooperative-Competitive Multi-Agent Interactive Simulation" (2023)

Sources: [docs/source/resources/awesome.rst:181-187]()

## Research Area Table

The following table summarizes the major research areas in MARL covered by MARLlib's referenced papers:

| Research Area | Description | Example Algorithms | Key Papers |
|---------------|-------------|-------------------|------------|
| Independent Learning | Agents learn independently with no parameter sharing | IPPO, IA2C, IDDPG | "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games" (2021) |
| Centralized Critic | Centralized training with decentralized execution | MAPPO, MADDPG, HAPPO | "Multi-Agent Actor-Critic for Mixed Cooperative-Competitive Environments" (2017) |
| Value Decomposition | Decompose joint value function into individual components | QMIX, VDN, FACMAC | "QMIX: Monotonic Value Function Factorisation for Deep Multi-Agent Reinforcement Learning" (2018) |
| Communication | Information exchange between agents | TARMAC, ATOC | "Tarmac: Targeted multi-agent communication" (2019) |
| Role Discovery | Agents learn specialized roles | ROMA | "ROMA: Multi-Agent Reinforcement Learning with Emergent Roles" (2020) |
| Graph-based Methods | Leverage graph structures for agent interactions | MAGNet | "Multi-Agent Game Abstraction via Graph Attention Neural Network" (2020) |
| Exploration | Enhanced exploration strategies | MAVEN | "MAVEN: Multi-Agent Variational Exploration" (2019) |

Sources: [docs/source/resources/awesome.rst:1-180]()

---

# Page: Roadmap & Future Work

# Roadmap & Future Work

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/source/images/env_voltage.png](docs/source/images/env_voltage.png)
- [marllib/envs/base_env/__init__.py](marllib/envs/base_env/__init__.py)
- [marllib/envs/base_env/config/gymnasium_mpe.yaml](marllib/envs/base_env/config/gymnasium_mpe.yaml)
- [marllib/envs/base_env/config/sisl.yaml](marllib/envs/base_env/config/sisl.yaml)
- [marllib/envs/base_env/gymnasium_mpe.py](marllib/envs/base_env/gymnasium_mpe.py)
- [marllib/envs/base_env/mpe.py](marllib/envs/base_env/mpe.py)
- [marllib/envs/base_env/sisl.py](marllib/envs/base_env/sisl.py)
- [marllib/envs/global_reward_env/__init__.py](marllib/envs/global_reward_env/__init__.py)
- [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py](marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py)
- [marllib/envs/global_reward_env/sisl_fcoop.py](marllib/envs/global_reward_env/sisl_fcoop.py)

</details>



This page outlines the development roadmap for MARLlib, highlighting past achievements, current development priorities, and future directions. It provides users and contributors with a clear picture of where MARLlib is heading and what features to expect in upcoming releases.

## Current Status and Progress

MARLlib has successfully reached its v1.0.0 milestones and is currently working toward v2.0.0. The project has expanded significantly in terms of supported environments, implemented algorithms, and core features.

### Roadmap to v1.0.0 (Completed)

MARLlib v1.0.0 achieved all its planned milestones:

| Milestone | Description | Status |
|-----------|-------------|--------|
| Environment Diversity | 10 diverse environments available | ✅ Completed |
| Algorithm Implementation | 18 algorithms available strictly under CDTE and Dec-POMDP | ✅ Completed |
| Experimental Validation | Learning curves released on over 1000 experiments covering four popular multi-agent tasks | ✅ Completed |
| API-Based Usage | Clean, consistent API for all library features | ✅ Completed |

Sources: [ROADMAP.md:3-7]()

### Roadmap to v2.0.0 (In Progress)

The project is currently working toward v2.0.0, with several completed and pending milestones:

| Milestone | Description | Status |
|-----------|-------------|--------|
| Test Infrastructure | Test suites with coverage monitoring | ✅ Completed |
| Platform Support | Support for Windows OS / MacOS | 🔄 In Progress |
| Manual Inference | Support for manual inference capability | 🔄 In Progress |
| New Environments | New environment integrations | ⚠️ Partially Completed |
| Transformer Support | Support for Transformer-based architectures | 🔄 In Progress |
| MultiDiscrete Actions | Support for MultiDiscrete action spaces | ✅ Completed |

Sources: [ROADMAP.md:9-24]()

## Environment Expansion

### Current Environment Status Diagram

```mermaid
graph TD
    subgraph "Environment Support Status"
        ImplementedEnvs["Implemented Environments"]
        PendingEnvs["Pending Environments"]
        
        ImplementedEnvs --> MPE["MPE"]
        ImplementedEnvs --> SMAC["SMAC"]
        ImplementedEnvs --> MAMuJoCo["MAMuJoCo"]
        ImplementedEnvs --> Football["Football"]
        ImplementedEnvs --> MAgent["MAgent"]
        ImplementedEnvs --> Hanabi["Hanabi"]
        ImplementedEnvs --> RWARE["RWARE"]
        ImplementedEnvs --> LBF["LBF"]
        ImplementedEnvs --> Pommerman["Pommerman"]
        ImplementedEnvs --> MetaDrive["MetaDrive"]
        ImplementedEnvs --> MATE["MATE"]
        ImplementedEnvs --> GoBigger["GoBigger"]
        ImplementedEnvs --> Voltage["Voltage Control"]
        ImplementedEnvs --> Overcooked["Overcooked"]
        ImplementedEnvs --> AirCombat["CloseAirCombat"]
        ImplementedEnvs --> HNS["Hide and Seek"]
        ImplementedEnvs --> SISL["SISL"]
        ImplementedEnvs --> GymnasiumMPE["Gymnasium MPE"]
        ImplementedEnvs --> GymnasiumMAMuJoCo["Gymnasium MAMuJoCo"]
        
        PendingEnvs --> MeltingPot["MeltingPot"]
    end
```

MARLlib has significantly expanded its environment support, with both classic multi-agent environments and newer ones available. As part of the v2.0.0 roadmap, several new environments have been successfully integrated:

1. **MATE**: An adversarial tracking environment
2. **GoBigger**: A competitive multi-agent game
3. **Voltage Control**: A power network control environment
4. **Overcooked**: A collaborative cooking environment
5. **CloseAirCombat**: An air combat simulation
6. **HideAndSeek**: A hide-and-seek game environment
7. **SISL**: Social Intelligence Spectrum Lab environments

Still pending implementation is:
- **MeltingPot**: DeepMind's multi-agent environment suite

Each environment is registered in both standard and cooperative (global reward) versions to support different learning approaches.

Sources: [ROADMAP.md:13-21](), [marllib/envs/base_env/__init__.py:23-155](), [marllib/envs/global_reward_env/__init__.py:23-135]()

### Environment Registry Implementation

```mermaid
flowchart TD
    subgraph "Environment Registry System"
        MakeEnv["marl.make_env()"]
        ENV_REGISTRY["ENV_REGISTRY"]
        COOP_ENV_REGISTRY["COOP_ENV_REGISTRY"]
        
        MakeEnv --> CheckCoop{"isCooperative?"}
        CheckCoop -->|"Yes"| COOP_ENV_REGISTRY
        CheckCoop -->|"No"| ENV_REGISTRY
        
        ENV_REGISTRY --> BaseEnvClass["Base Environment Classes"]
        COOP_ENV_REGISTRY --> CoopEnvClass["Cooperative Environment Classes"]
        
        BaseEnvClass --> EnvInstantiation["Environment Instantiation"]
        CoopEnvClass --> EnvInstantiation
    end
```

The environment expansion is managed through the dual registry system:
- `ENV_REGISTRY`: Stores standard environment implementations
- `COOP_ENV_REGISTRY`: Stores cooperative variants (with shared rewards)

Each new environment is added to both registries, with the cooperative variant typically extending the base implementation to provide global reward sharing.

Sources: [marllib/envs/base_env/__init__.py:23-155](), [marllib/envs/global_reward_env/__init__.py:23-135](), [marllib/envs/global_reward_env/gymnasium_mpe_fcoop.py:23-48](), [marllib/envs/global_reward_env/sisl_fcoop.py:23-40]()

## Algorithm Development Roadmap

MARLlib has successfully implemented 18 multi-agent reinforcement learning algorithms across different categories. Future algorithm development will focus on:

1. Integration of transformer-based architectures for improved handling of complex observations and agent interactions
2. Support for more advanced value decomposition methods
3. Adaptation of existing algorithms to work with new environment types
4. Optimization for large-scale multi-agent systems

## Technical Improvements

```mermaid
graph TD
    subgraph "Technical Improvement Roadmap"
        Testing["Testing Infrastructure"]
        PlatformSupport["Cross-Platform Support"]
        ManualInference["Manual Inference Support"]
        ActionSpaces["Action Space Support"]
        
        Testing --> TestSuites["Test Suites"]
        Testing --> CoverageReporting["Coverage Reporting"]
        
        PlatformSupport --> Windows["Windows OS"]
        PlatformSupport --> MacOS["macOS"]
        
        ManualInference --> ModelSaving["Model Saving"]
        ManualInference --> ModelLoading["Model Loading"]
        ManualInference --> Deployment["Deployment Tools"]
        
        ActionSpaces --> Discrete["Discrete"]
        ActionSpaces --> Continuous["Continuous"]
        ActionSpaces --> MultiDiscrete["MultiDiscrete"]
    end
    
    style Testing fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PlatformSupport fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ManualInference fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ActionSpaces fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Technical improvements in the roadmap include:

1. **Testing Infrastructure**: 
   - Comprehensive test suites have been implemented
   - Coverage reporting to ensure code quality

2. **Cross-Platform Support**:
   - Work in progress to fully support Windows and macOS in addition to Linux

3. **Manual Inference**:
   - Development of tools for model saving, loading, and deployment
   - Addressing issue #86 for better inference capabilities

4. **Action Space Support**:
   - MultiDiscrete action space support has been completed
   - Further optimization of discrete and continuous action spaces

Sources: [ROADMAP.md:9-24]()

## How to Contribute

MARLlib welcomes contributions to help advance the roadmap. Areas where contributions are particularly valuable include:

### New Tasks/Environments

Contributors can implement new multi-agent environments by:
1. Creating a new environment adapter under `marllib/envs/base_env/`
2. Creating a cooperative variant under `marllib/envs/global_reward_env/`
3. Registering the environment in both registries
4. Adding appropriate configuration files

### New Algorithms

To contribute new MARL algorithms:
1. Implement the algorithm under `/marllib/marl/algos`
2. Follow the existing algorithm structure and API conventions
3. Provide documentation and examples for the new algorithm

### Bug Fixes and Enhancements

Bugs and enhancements can be contributed through pull requests and are highly appreciated.

Sources: [CONTRIBUTING.md:11-27]()

## Next Steps Beyond v2.0.0

After completing the v2.0.0 roadmap, potential areas for future development include:

1. **Advanced Architectures**: Further integration of state-of-the-art deep learning architectures, including transformers and graph neural networks

2. **Curriculum Learning**: Integration of curriculum learning approaches for more effective multi-agent training

3. **Auto-tuning**: Development of automated hyperparameter tuning specifically optimized for multi-agent systems

4. **Scalability Improvements**: Further optimization for large-scale multi-agent simulations with hundreds or thousands of agents

5. **Integration with Real-world Systems**: Tools and interfaces for deploying MARL solutions in real-world applications

6. **Extended Benchmarking**: More comprehensive benchmark suites across diverse multi-agent scenarios