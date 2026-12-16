# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dopamine/colab/utils.py](dopamine/colab/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



Dopamine is a research framework for fast prototyping of reinforcement learning algorithms, designed to fill the need for a small, easily understood codebase in which users can freely experiment with new ideas. This page provides a high-level overview of the Dopamine framework, its architecture, components, and design philosophy.

For detailed installation instructions, see [Installation and Setup](#1.1). For specific agent implementations, see [Agent Implementations](#2).

## Framework Purpose and Design Philosophy

Dopamine is built around four core design principles:

1. **Easy experimentation**: Enables researchers to run benchmark experiments with minimal setup
2. **Flexible development**: Provides a clean structure for implementing and testing new research ideas
3. **Compact and reliable**: Offers battle-tested algorithm implementations with minimal dependencies
4. **Reproducible**: Facilitates result reproducibility following established best practices

```mermaid
graph TD
    A["Dopamine Framework"] --> B["Easy Experimentation"]
    A --> C["Flexible Development"]
    A --> D["Compact and Reliable"]
    A --> E["Reproducible"]
    
    B --> B1["Benchmark environments"]
    B --> B2["Configurable experiments"]
    
    C --> C1["Modular architecture"]
    C --> C2["Extensible agent designs"]
    
    D --> D1["Validated implementations"]
    D --> D2["Minimal dependencies"]
    
    E --> E1["Deterministic execution"]
    E --> E2["Standardized logging"]
```

Sources: [README.md:11-24]()

## Framework Architecture

Dopamine is organized around three primary components: **Agents**, **Environments**, and **Experiment Runners**. These are supported by auxiliary systems for configuration, logging, and checkpointing.

```mermaid
graph TD
    subgraph "Dopamine Core Components"
        Agents --> JAXAgents["JAX-based Agents"]
        Agents --> TFAgents["TensorFlow-based Agents"]
        
        Environments --> AtariEnv["Atari Environments"]
        Environments --> GymEnv["Gym Environments"]
        Environments --> MuJoCoEnv["MuJoCo Environments"]
        
        Runners["Experiment Runners"] --> DiscreteRunner["Discrete Domain Runner"]
        Runners --> ContinuousRunner["Continuous Domain Runner"]
        
        Config["Gin Configuration"] --> Agents
        Config --> Environments
        Config --> Runners
        
        ReplayBuffer["Replay Buffer System"] --> Agents
        
        Logger["Logging System"] --> Runners
        Checkpointer["Checkpointing System"] --> Runners
    end
    
    subgraph "External Dependencies"
        JAX["JAX Library"]
        TF["TensorFlow Library"]
        GymLib["Gym/Gymnasium"]
        ALE["Arcade Learning Environment"]
        MuJoCo["MuJoCo Physics Engine"]
    end
    
    JAXAgents --> JAX
    TFAgents --> TF
    AtariEnv --> ALE
    GymEnv --> GymLib
    MuJoCoEnv --> MuJoCo
```

Sources: [README.md:26-38](), [setup.py:30-50]()

## Core Components

### Agents

Dopamine implements a variety of reinforcement learning algorithms, with the primary focus on JAX-based implementations. The agent implementations follow a hierarchical structure, with base classes providing common functionality.

```mermaid
graph TD
    subgraph "JAX-based Agents"
        JaxDQNAgent["JaxDQNAgent"] --> JaxRainbowAgent["JaxRainbowAgent"]
        JaxDQNAgent --> JaxQuantileAgent["JaxQuantileAgent"]
        JaxDQNAgent --> JaxImplicitQuantileAgent["JaxImplicitQuantileAgent"]
        JaxDQNAgent --> JaxFullRainbowAgent["JaxFullRainbowAgent"]
        
        JaxSACAgent["JaxSACAgent"]
        JaxPPOAgent["JaxPPOAgent"]
    end
    
    subgraph "TensorFlow-based Agents"
        DQNAgent["DQNAgent"] --> RainbowAgent["RainbowAgent"]
        DQNAgent --> QuantileAgent["QuantileAgent"]
        DQNAgent --> ImplicitQuantileAgent["ImplicitQuantileAgent"]
    end
```

The framework currently supports the following algorithms:
- **DQN** (Deep Q-Networks)
- **C51** (Categorical DQN)
- **Rainbow** (Combination of DQN improvements)
- **IQN** (Implicit Quantile Networks)
- **SAC** (Soft Actor-Critic)
- **PPO** (Proximal Policy Optimization)

Sources: [README.md:26-38]()

### Environments

Dopamine provides interfaces to various reinforcement learning environments, with particular focus on Atari games. It also supports standard Gym environments and continuous control tasks with MuJoCo.

```mermaid
graph LR
    subgraph "Environment Creation"
        createAtariEnv["create_atari_environment()"]
        createGymEnv["create_gym_environment()"]
        
        AtariPreproc["AtariPreprocessing"]
        GymPreproc["GymPreprocessing"]
        
        createAtariEnv --> AtariPreproc
        createGymEnv --> GymPreproc
    end
    
    subgraph "Supported Environments"
        AtariGames["Atari Games (60+ games)"]
        GymEnvs["Gym/Gymnasium Environments"]
        MuJoCoEnvs["MuJoCo Environments"]
        
        AtariPreproc --> AtariGames
        GymPreproc --> GymEnvs
        GymPreproc --> MuJoCoEnvs
    end
```

The framework supports a wide range of Atari games (over 60 titles) and common MuJoCo environments such as Ant, HalfCheetah, Hopper, Humanoid, and Walker2d.

Sources: [dopamine/colab/utils.py:34-96]()

### Experiment Runners

Runners orchestrate the training and evaluation process, managing interactions between agents and environments, logging statistics, and saving checkpoints.

```mermaid
graph TD
    subgraph "Experiment Execution Flow"
        RunnerInit["Initialize Runner"] --> AgentInit["Initialize Agent"]
        AgentInit --> EnvInit["Initialize Environment"]
        EnvInit --> TrainLoop["Training Loop"]
        
        TrainLoop --> Collect["Collect Experience"]
        Collect --> Store["Store in Replay Buffer"]
        Store --> Sample["Sample Batches"]
        Sample --> Update["Update Agent"]
        Update --> Eval["Periodic Evaluation"]
        
        Eval --> Log["Log Statistics"]
        Log --> Checkpoint["Save Checkpoint"]
        Checkpoint --> NextIter["Next Iteration"]
        NextIter --> TrainLoop
    end
```

The runner system handles:
- Training loops and evaluation episodes
- Experience collection and replay buffer management
- Metrics logging and checkpoint saving
- Configuration through Gin

Sources: [dopamine/colab/utils.py:149-177](), [dopamine/colab/utils.py:196-218]()

## Configuration and Reproducibility

Dopamine uses Gin-config for flexible configuration of experiments, allowing researchers to modify hyperparameters without changing code.

```mermaid
graph TD
    subgraph "Configuration System"
        GinConfig["Gin Configuration Files"]
        CLIParams["Command-line Parameters"]
        
        GinConfig --> BindAgents["Agent Bindings"]
        GinConfig --> BindEnv["Environment Bindings"]
        GinConfig --> BindRunner["Runner Bindings"]
        
        CLIParams --> GinConfig
        
        BindAgents --> ExperimentExec["Experiment Execution"]
        BindEnv --> ExperimentExec
        BindRunner --> ExperimentExec
    end
    
    subgraph "Reproducibility Features"
        Seed["Random Seed Control"]
        Checkpointing["Periodic Checkpointing"]
        Logging["Standardized Logging"]
        
        ExperimentExec --> Seed
        ExperimentExec --> Checkpointing
        ExperimentExec --> Logging
    end
```

Reproducibility is ensured through:
- Deterministic training through random seed control
- Standardized environment preprocessing
- Consistent logging format for metrics
- Comprehensive checkpointing system

Sources: [setup.py:30-33](), [dopamine/colab/utils.py:149-177]()

## Supported Technologies and Dependencies

Dopamine depends on several key libraries:

| Library | Purpose | Version Requirement |
|---------|---------|---------------------|
| JAX/Flax | Primary implementation of newer agents | >= 0.3.16/0.5.3 |
| TensorFlow | Legacy agent implementations | >= 2.2.0 |
| Gin-config | Configuration system | >= 0.3.0 |
| Gym/Gymnasium | Environment interfaces | <= 0.25.2/>=1.0.0 |
| ALE-py | Atari Learning Environment | >= 0.10.1 |
| NumPy | Numerical operations | >= 1.16.4 |
| TensorBoard | Visualization tool | Compatible version |

Sources: [setup.py:30-50](), [requirements.txt:1-56]()

## Extensions and Tools

Dopamine includes various tools and extensions:

- **Colab notebooks**: Interactive examples for getting started
- **Visualization tools**: For analyzing agent performance
- **Baselines**: Pre-trained models and benchmark results
- **Specialized agents**: Data-efficient variants (Atari 100k) and offline RL implementations

Sources: [README.md:119-120](), [dopamine/colab/utils.py:99-146]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dopamine/colab/utils.py](dopamine/colab/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides detailed instructions for installing the Dopamine reinforcement learning framework and setting up the necessary environment to run experiments. Dopamine is designed to be customized, so understanding the installation options is important for getting started properly.

For information about the framework architecture and core components, see [Framework Architecture](#1.2).

## Overview

Dopamine provides three primary installation methods:

1. **Docker containers** - Easiest method with pre-configured environments
2. **Source installation** - Recommended for most users who plan to modify the code
3. **Pip installation** - Simpler but less flexible for customization

Before installation, you'll need to set up the reinforcement learning environments you intend to use.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        docker["Docker Container"]
        source["Source Installation"]
        pip["Pip Installation"]
    end
    
    subgraph "Prerequisites"
        sys["System Requirements"]
        env["Environment Setup"]
        
        env --> atari["Atari Environments"]
        env --> mujoco["MuJoCo Environments"]
    end
    
    subgraph "Verification"
        test["Run Tests"]
        colab["Try Colab Notebooks"]
    end
    
    Prerequisites --> "Installation Methods"
    "Installation Methods" --> Verification
```

Sources: [README.md:42-101]()

## Prerequisites

### System Requirements

Dopamine requires:
- Python 3.5 or higher (but less than 4.0)
- Sufficient disk space for dependencies (~2GB)
- A virtual environment is strongly recommended

### Atari Environment Setup

If you plan to use Atari environments:

1. These environments are provided by the [ale_py](https://github.com/Farama-Foundation/Arcade-Learning-Environment) package which will be installed automatically
2. You may need manual steps to install OpenAI's `baselines` package for certain functionality

### MuJoCo Environment Setup

For MuJoCo environments:

1. Install MuJoCo and obtain a license from the [MuJoCo website](https://github.com/openai/mujoco-py#install-mujoco)
2. Install the mujoco-py package: `pip install mujoco-py`

Sources: [README.md:51-68]()

## Dependencies

Dopamine relies on several key libraries for its functionality:

```mermaid
graph TD
    subgraph "Core Dependencies"
        dopamine["dopamine_rl"]
        
        tf["tensorflow >= 2.2.0"]
        jax["jax >= 0.1.72"]
        flax["flax >= 0.2.0"]
        gin["gin-config >= 0.3.0"]
        tfp["tensorflow-probability >= 0.13.0"]
    end
    
    subgraph "Environment Dependencies"
        gym["gym <= 0.25.2"]
        gymm["gymnasium >= 1.0.0"] 
        ale["ale_py >= 0.10.1"]
        pillow["Pillow >= 7.0.0"]
        opencv["opencv-python >= 3.4.8.29"]
    end
    
    subgraph "Utility Dependencies"
        numpy["numpy >= 1.16.4"]
        pandas["pandas >= 0.24.2"]
        tqdm["tqdm >= 4.64.1"]
        absl["absl-py >= 0.9.0"]
    end
    
    dopamine --> tf
    dopamine --> jax
    dopamine --> flax
    dopamine --> gin
    dopamine --> tfp
    
    dopamine --> gym
    dopamine --> gymm
    dopamine --> ale
    dopamine --> pillow
    dopamine --> opencv
    
    dopamine --> numpy
    dopamine --> pandas
    dopamine --> tqdm
    dopamine --> absl
```

The key dependencies can be grouped into:

1. **Core ML frameworks**: TensorFlow and JAX with Flax
2. **Environment libraries**: Gym (classic and new Gymnasium), ALE-py for Atari
3. **Configuration**: Gin-config for experiment configuration
4. **Utilities**: NumPy, Pandas, etc.

Sources: [setup.py:30-49](), [requirements.txt:1-56]()

## Installation Methods

### Docker Installation

Using Docker is the simplest way to get started with Dopamine:

1. Make sure Docker is installed on your system
2. Follow the Docker instructions at: https://google.github.io/dopamine/docker/

This method provides a pre-configured environment with all dependencies already installed.

### Installation from Source (Recommended)

Source installation is recommended for most users, especially those who plan to modify the codebase:

1. Clone the repository:
   ```bash
   git clone https://github.com/google/dopamine
   ```

2. Install the dependencies:
   ```bash
   pip install -r dopamine/requirements.txt
   ```

3. Make sure your Python path includes the repository root:
   ```bash
   export PYTHONPATH=$PYTHONPATH:/path/to/dopamine
   ```

Sources: [README.md:70-90]()

### Installation with Pip

For a simpler installation without direct access to the source code:

```bash
pip install dopamine-rl
```

Note: The pip installation is less flexible for customization, so it's only recommended if you don't need to modify the source code.

Sources: [README.md:92-101]()

## Installation Workflow

The following diagram illustrates the typical workflow for setting up Dopamine:

```mermaid
sequenceDiagram
    participant User
    participant System
    participant Dopamine
    participant Environments
    
    User->>System: Install Python (>=3.5, <4.0)
    User->>System: Set up virtual environment (recommended)
    
    alt Using Docker
        User->>System: Install Docker
        User->>System: Pull Dopamine Docker image
    else From Source (Recommended)
        User->>System: Clone repository
        User->>System: pip install -r requirements.txt
        User->>System: Set PYTHONPATH
    else With Pip
        User->>System: pip install dopamine-rl
    end
    
    User->>Environments: Install environment prerequisites
    
    alt Using Atari
        User->>Environments: Install ale_py (automatic)
        User->>Environments: Setup OpenAI baselines (if needed)
    else Using MuJoCo
        User->>Environments: Install MuJoCo
        User->>Environments: Get MuJoCo license
        User->>Environments: pip install mujoco-py
    end
    
    User->>Dopamine: Verify installation with tests
```

Sources: [README.md:42-106](), [setup.py:30-49]()

## Verifying Installation

After installation, you can verify that everything is working correctly:

1. Set the Python path (if installed from source):
   ```bash
   export PYTHONPATH=$PYTHONPATH:/path/to/dopamine
   ```

2. Run a test:
   ```bash
   python -m tests.dopamine.atari_init_test
   ```

3. Try running one of the Colab notebooks from the `dopamine/colab` directory

Sources: [README.md:103-106]()

## Supported Environments

Dopamine supports several reinforcement learning environments:

| Environment Type | Supported Environments | Required Packages |
|------------------|------------------------|-------------------|
| Atari            | 60+ Atari 2600 games (see list below) | ale_py, opencv-python |
| MuJoCo           | Ant, HalfCheetah, Hopper, Humanoid, Walker2d | mujoco-py |
| Gym              | Various classic control problems | gym |
| Gymnasium        | Modern version of Gym environments | gymnasium |

A full list of supported Atari games can be found in the codebase.

Sources: [dopamine/colab/utils.py:34-95](), [dopamine/colab/utils.py:96]()

## Common Issues and Troubleshooting

### Package Conflicts

If you encounter dependency conflicts:

1. Use a clean virtual environment
2. Install the packages in the order specified in requirements.txt
3. Pay attention to the version constraints in setup.py

### Environment Issues

For Atari environment problems:
- Ensure ROMs are properly installed
- Check that ale_py is configured correctly

For MuJoCo issues:
- Verify your MuJoCo license is valid and properly installed
- Check that mujoco-py is built against the correct version of MuJoCo

Sources: [README.md:57-68](), [setup.py:30-49]()

## Next Steps

After installation, you can:

1. Explore the Colab notebooks to understand how to use Dopamine
2. Run baseline experiments with the provided agents
3. Create your own agents by extending the existing classes

For more information on running experiments, see [Experiment Running](#4).

---

# Page: Framework Architecture

# Framework Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [dopamine/colab/utils.py](dopamine/colab/utils.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides a technical overview of the Dopamine framework architecture, explaining its core components, design principles, and how they interact. For specific agent implementations, see [Agent Implementations](#2), and for environment details, see [Environments](#3).

## Core Architecture Principles

Dopamine is designed as a research framework for reinforcement learning with four key design principles:

1. **Easy experimentation**: Simple interfaces for running benchmark experiments
2. **Flexible development**: Modular design allowing for modification of components
3. **Compact and reliable**: Focused implementations of battle-tested algorithms
4. **Reproducible**: Structured to facilitate reproducible research

The framework primarily uses JAX for implementing agents, with legacy TensorFlow implementations maintained for backward compatibility.

Sources: [README.md:11-24](), [setup.py:52-54]()

## High-Level Architecture

The Dopamine framework consists of three core components that interact to create a complete reinforcement learning system.

```mermaid
graph TD
    subgraph "Core Components"
        Agent["Agent Classes"]
        Environment["Environment Wrappers"]
        Runner["Experiment Runners"]
        Replay["Replay Buffers"]
        Config["Gin Configuration"]
        Logger["Logging System"]
    end

    Agent -- "interacts with" --> Environment
    Runner -- "manages" --> Agent
    Runner -- "creates" --> Environment
    Agent -- "stores experience in" --> Replay
    Config -- "configures" --> Agent
    Config -- "configures" --> Runner
    Config -- "configures" --> Environment
    Runner -- "uses" --> Logger
    
    subgraph "Extension Points"
        Networks["Network Architectures"]
        Preprocessing["Observation Preprocessing"]
        CustomAgents["Custom Agents"]
        CustomEnvironments["Custom Environments"]
    end
    
    Agent -- "contains" --> Networks
    Environment -- "uses" --> Preprocessing
    CustomAgents -- "extends" --> Agent
    CustomEnvironments -- "extends" --> Environment
```

Sources: [README.md:18-24](). [setup.py:30-50]()

## Core Components

### 1. Agents

Agents are the central component of the framework, implementing reinforcement learning algorithms. All agents share a common interface but have different implementations based on the algorithm they use.

Key agent characteristics:
- JAX-based implementations are preferred (e.g., `JaxDQNAgent`, `JaxRainbowAgent`)
- Legacy TensorFlow implementations are maintained (e.g., `DQNAgent`)
- Agents handle algorithm-specific logic like network updates and action selection

```mermaid
classDiagram
    class "BaseAgent" {
        +step(observation, reward, is_terminal)
        +end_episode(reward)
        +begin_episode(observation)
    }
    
    class "JaxDQNAgent" {
        -replay_buffer
        -network_def
        -optimizer
        +_train_step()
        +_sync_target_network()
        +_select_action()
    }
    
    class "JaxRainbowAgent" {
        -network_def
        -num_atoms
        -_build_networks_and_optimizer()
        +_train_step()
    }
    
    class "SAC/PPO Agents" {
        +continuous_control
    }
    
    BaseAgent <|-- "JaxDQNAgent"
    JaxDQNAgent <|-- "JaxRainbowAgent"
    BaseAgent <|-- "SAC/PPO Agents"
```

Sources: [README.md:26-38]()

### 2. Environments

Environments provide the interface between agents and simulated worlds (like Atari games or MuJoCo physics simulations). Dopamine includes wrappers and preprocessing for different environment types.

Key environment features:
- Support for Atari games (primary focus)
- Support for Gym, MuJoCo, and other environments
- Standardized preprocessing and observation handling

Sources: [README.md:54-69](), [dopamine/colab/utils.py:34-96]()

### 3. Experiment Runners

Runners orchestrate the training process, coordinating agents and environments. They handle:
- Training and evaluation loops
- Checkpointing
- Logging metrics
- Configuration management

Sources: [dopamine/colab/utils.py:149-177]()

## Data Flow and Execution Model

The typical execution flow in Dopamine follows a well-defined pattern from initialization to training:

```mermaid
sequenceDiagram
    participant "Runner" as runner
    participant "Agent" as agent
    participant "Environment" as env
    participant "ReplayBuffer" as replay
    participant "Logger" as logger
    
    Note over runner: Initialization Phase
    runner->>agent: Create agent
    runner->>env: Create environment
    agent->>replay: Initialize replay buffer
    
    Note over runner: Training Loop
    loop For n iterations
        runner->>agent: begin_episode()
        loop Until episode ends
            agent->>env: Select action
            env->>agent: Return observation, reward
            agent->>replay: Store transition
            
            alt Training step
                agent->>replay: Sample batch
                agent->>agent: Update networks
            end
        end
        
        runner->>logger: Log statistics
        
        Note over runner: Evaluation Phase
        loop For m eval episodes
            runner->>agent: Evaluate (no training)
            agent->>env: Select actions
        end
        
        runner->>logger: Log evaluation metrics
        runner->>runner: Checkpoint experiment
    end
```

Sources: [dopamine/colab/utils.py:221-253]()

## Configuration System

Dopamine uses Gin-config for dependency injection and parameter configuration, enabling flexible experiment setup without code changes.

Key configuration features:
- Configuration files define hyperparameters for agents and runners
- Supports command-line parameter overrides
- Facilitates reproducibility through configuration versioning

Sources: [setup.py:32](), [requirements.txt:8]()

## JAX Implementation Focus

The framework has shifted to JAX for agent implementations due to:

1. **Performance**: JAX's just-in-time compilation improves training speed
2. **Functional design**: Pure functions help with reproducibility
3. **Auto-differentiation**: Simplifies gradient-based optimization

Legacy TensorFlow implementations are maintained for backward compatibility but new development occurs primarily in JAX.

Sources: [README.md:36-38]()

## Replay Memory System

Replay buffers store experience for off-policy learning algorithms:

```mermaid
graph TD
    subgraph "Replay System"
        RB["ReplayBuffer"]
        URB["UniformReplayBuffer"]
        PRB["PrioritizedReplayBuffer"]
        TA["TransitionAccumulator"]
    end
    
    RB --> URB
    RB --> PRB
    TA -- "adds transitions to" --> RB
    
    subgraph "Used By Agents"
        Agent["Agent"] -- "samples from" --> RB
        Agent -- "adds experience via" --> TA
    end
    
    subgraph "Data Types"
        Transition["Transition Types:
        - Observation
        - Action
        - Reward
        - Terminal
        - Next Observation"]
    end
    
    TA -- "accumulates" --> Transition
    RB -- "stores" --> Transition
```

Sources: [dopamine/colab/utils.py:98-110]()

## Extension Points

Dopamine is designed to be extensible at several key points:

1. **Custom agents**: Create new agent classes by extending base agent classes
2. **Custom environments**: Wrap new environments to work with Dopamine
3. **Custom networks**: Implement new neural network architectures
4. **Custom metrics**: Add additional logging and visualization

These extension points allow researchers to experiment with new algorithms while leveraging the framework's infrastructure.

Sources: [README.md:11-13]()

## Dependencies and Requirements

The framework relies on several key dependencies:

| Component | Primary Dependencies | Purpose |
|-----------|---------------------|---------|
| Core | JAX, FLAX | Neural network implementation and optimization |
| Environments | Gymnasium, ALE-py | Environment interfaces and Atari support |
| Configuration | Gin-config | Parameter configuration and dependency injection |
| Visualization | Matplotlib, TensorBoard | Experiment monitoring and results visualization |
| Utilities | NumPy, TensorFlow (legacy) | Data manipulation and backward compatibility |

Sources: [setup.py:30-50](), [requirements.txt:1-56]()

## Framework Evolution

Dopamine has evolved from its original TensorFlow-based implementation to a primarily JAX-based framework. This shift reflects the research community's move toward functional programming patterns in reinforcement learning research.

The framework maintains backward compatibility while focusing new development on JAX-based implementations.

Sources: [README.md:36-38]()

---

# Page: Agent Implementations

# Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)
- [dopamine/jax/agents/dqn/dqn_agent.py](dopamine/jax/agents/dqn/dqn_agent.py)
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py](dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py)
- [dopamine/jax/agents/quantile/quantile_agent.py](dopamine/jax/agents/quantile/quantile_agent.py)
- [dopamine/jax/agents/rainbow/rainbow_agent.py](dopamine/jax/agents/rainbow/rainbow_agent.py)
- [dopamine/jax/networks.py](dopamine/jax/networks.py)
- [tests/dopamine/jax/agents/dqn/dqn_agent_test.py](tests/dopamine/jax/agents/dqn/dqn_agent_test.py)
- [tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py](tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py)
- [tests/dopamine/jax/agents/quantile/quantile_agent_test.py](tests/dopamine/jax/agents/quantile/quantile_agent_test.py)
- [tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py](tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py)

</details>



This page provides an overview of the reinforcement learning agent implementations in the Dopamine framework. Dopamine implements several state-of-the-art value-based RL algorithms, primarily focused on discrete action domains with JAX-based implementations. For information about running experiments with these agents, see [Experiment Running](#4).

## Agent Architecture Overview

Dopamine agents follow a common architecture pattern, with DQN serving as the base agent from which more complex agents inherit. All agents implement standard reinforcement learning operations such as observing states, selecting actions, storing transitions, and learning from experience.

```mermaid
graph TD
    subgraph "Agent Inheritance Hierarchy"
        JaxDQNAgent["JaxDQNAgent (Base)"]
        JaxRainbowAgent["JaxRainbowAgent"]
        JaxQuantileAgent["JaxQuantileAgent"]
        JaxImplicitAgent["JaxImplicitQuantileAgent"]
        JaxFullRainbowAgent["JaxFullRainbowAgent"]
        
        JaxDQNAgent --> JaxRainbowAgent
        JaxDQNAgent --> JaxQuantileAgent
        JaxDQNAgent --> JaxImplicitAgent
        JaxDQNAgent --> JaxFullRainbowAgent
    end
    
    subgraph "Legacy Agents"
        DQNAgent["DQNAgent (TF)"]
        RainbowAgent["RainbowAgent (TF)"]
        IQNAgent["ImplicitQuantileAgent (TF)"]
    end
    
    subgraph "Continuous Control"
        PPOAgent["PPOAgent"]
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:62-132](). [dopamine/jax/agents/dqn/dqn_agent.py:255-269]().

## Agent Component Architecture

Each agent in Dopamine consists of several key components that work together to implement the reinforcement learning algorithm:

```mermaid
graph TD
    subgraph "Agent Components"
        Network["Neural Network (Policy/Value)"]
        ReplayBuffer["Replay Buffer"]
        Optimizer["Optimizer"]
        TrainFn["Train Function"]
        SelectActionFn["Action Selection Function"]
        
        Agent["Agent Class"] --> Network
        Agent --> ReplayBuffer
        Agent --> Optimizer
        Agent --> TrainFn
        Agent --> SelectActionFn
        
        ReplayBuffer --> TransitionAccumulator["Transition Accumulator"]
        ReplayBuffer --> SamplingDistribution["Sampling Distribution"]
        
        SamplingDistribution --> UniformSampling["Uniform Sampling"]
        SamplingDistribution --> PrioritizedSampling["Prioritized Sampling"]
    end
    
    subgraph "Agent Interface"
        BeginEpisode["begin_episode()"]
        Step["step()"]
        EndEpisode["end_episode()"]
        TrainStep["_train_step()"]
        StoreTransition["_store_transition()"]
        
        Agent --> BeginEpisode
        Agent --> Step
        Agent --> EndEpisode
        Agent --> TrainStep
        Agent --> StoreTransition
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:400-422](). [dopamine/jax/agents/dqn/dqn_agent.py:551-602]().

## Core Agent: JaxDQNAgent

The `JaxDQNAgent` is the foundation for most agents in Dopamine. It implements the Deep Q-Network algorithm using JAX.

### Initialization and Setup
The agent initializes with network parameters, replay buffer, and other configurations:

```mermaid
sequenceDiagram
    participant Runner as "Runner"
    participant Agent as "JaxDQNAgent"
    participant Network as "Network"
    participant ReplayBuffer as "ReplayBuffer"
    
    Runner->>Agent: __init__(num_actions, ...)
    Agent->>Agent: _build_networks_and_optimizer()
    Agent->>Network: init(rng, x=state)
    Agent->>Agent: _build_replay_buffer()
    Agent->>ReplayBuffer: Create buffer
    Agent->>Agent: Reset state and initialize variables
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:258-395](). [dopamine/jax/agents/dqn/dqn_agent.py:400-421]().

### Agent Operation Flow

The core agent operation cycle consists of:

```mermaid
graph TD
    subgraph "Agent Operation Cycle"
        Begin["begin_episode(observation)"] --> Reset["Reset state"]
        Reset --> RecordObs["Record observation"]
        RecordObs --> SelectAction["Select action"]
        SelectAction --> ReturnAction["Return action"]
        
        Step["step(reward, observation)"] --> StoreLast["Store last observation"]
        StoreLast --> RecordNew["Record new observation"]
        RecordNew --> StoreTrans["Store transition"]
        StoreTrans --> Train["Train step"]
        Train --> SelNextAct["Select next action"]
        SelNextAct --> RetNextAct["Return next action"]
        
        End["end_episode(reward)"] --> StoreFinal["Store final transition"]
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:460-491](). [dopamine/jax/agents/dqn/dqn_agent.py:492-528](). [dopamine/jax/agents/dqn/dqn_agent.py:529-550]().

### Action Selection

Action selection uses an epsilon-greedy policy that balances exploration and exploitation:

```mermaid
graph TD
    subgraph "Action Selection Process"
        CalcEps["Calculate epsilon"] --> GenRandom["Generate random number p"]
        GenRandom --> Decision{"p <= epsilon?"}
        Decision -->|Yes| Random["Select random action"]
        Decision -->|No| Greedy["Select greedy action (argmax Q)"]
        Random --> Return["Return selected action"]
        Greedy --> Return
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:194-251](). [dopamine/jax/agents/dqn/dqn_agent.py:170-191]().

### Training Step

The training step is performed periodically and involves sampling from the replay buffer, computing the loss, and updating the network parameters:

```mermaid
graph TD
    subgraph "Training Process"
        Check{"Replay buffer filled & update period?"}
        Check -->|Yes| Sample["Sample from replay buffer"]
        Sample --> Process["Preprocess states"]
        Process --> TrainFn["Call train function"]
        TrainFn --> Compute["Compute loss"]
        Compute --> Update["Update online parameters"]
        Update --> LogMetrics["Log metrics"]
        LogMetrics --> SyncCheck{"Target update period?"}
        SyncCheck -->|Yes| Sync["Sync target weights"]
        SyncCheck -->|No| Incr["Increment training steps"]
        Sync --> Incr
        Check -->|No| Incr
    end
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:551-602](). [dopamine/jax/agents/dqn/dqn_agent.py:110-148]().

## Key Agent Implementations

### JaxDQNAgent

The `JaxDQNAgent` implements the classic DQN algorithm with target networks and experience replay.

Key characteristics:
- Uses a simple Q-network to estimate action values
- Employs target network for stable learning
- Uses epsilon-greedy exploration
- Supports both MSE and Huber loss functions

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:255-738]().

### JaxRainbowAgent

`JaxRainbowAgent` extends `JaxDQNAgent` to include three key Rainbow improvements:

- **Distributional RL**: Models value distribution with categorical distribution
- **Prioritized Replay**: Samples important transitions more frequently
- **N-step returns**: Uses multi-step bootstrap targets

```python
# Key Rainbow parameters
num_atoms: int  # Number of atoms for categorical distribution
vmin: float  # Minimum value of support
vmax: float  # Maximum value of support
replay_scheme: str  # 'prioritized' or 'uniform'
```

Sources: [dopamine/jax/agents/rainbow/rainbow_agent.py:207-532]().

### JaxQuantileAgent

`JaxQuantileAgent` implements Quantile Regression DQN, which uses a different approach to distributional RL:

- Uses quantile regression to directly estimate the quantiles of the value distribution
- Each quantile represents a specific percentile of the return distribution
- Applies the quantile Huber loss for training

```python
# Key Quantile agent parameters
num_atoms: int  # Number of quantiles
kappa: float  # Huber loss cutoff parameter
```

Sources: [dopamine/jax/agents/quantile/quantile_agent.py:131-324]().

### JaxImplicitQuantileAgent

The `JaxImplicitQuantileAgent` implements Implicit Quantile Networks (IQN), which further advances quantile-based distributional RL:

- Samples arbitrary quantile levels during training and evaluation
- Uses a network architecture that learns a quantile embedding
- Provides better approximation of the full value distribution

```python
# Key IQN parameters
num_tau_samples: int  # Number of online quantile samples for loss
num_tau_prime_samples: int  # Number of target quantile samples 
num_quantile_samples: int  # Number of quantile samples for computing Q-values
quantile_embedding_dim: int  # Embedding dimension for quantile input
double_dqn: bool  # Whether to use double DQN for target selection
```

Sources: [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:279-526]().

## Network Architectures

Dopamine provides several network architectures for different agents:

| Network Type | Used By | Description |
|--------------|---------|-------------|
| `NatureDQNNetwork` | DQN | Standard CNN following the Nature DQN paper |
| `RainbowNetwork` | Rainbow | CNN with distributional output (logits, probabilities) |
| `QuantileNetwork` | Quantile | CNN with quantile output representation |
| `ImplicitQuantileNetwork` | IQN | Network with quantile embedding |
| `FullRainbowNetwork` | Full Rainbow | Supports noisy nets, dueling networks, distributional RL |
| `ClassicControlDQNNetwork` | DQN | MLP for classic control problems |

Sources: [dopamine/jax/networks.py:152-179](). [dopamine/jax/networks.py:297-333](). [dopamine/jax/networks.py:432-468](). [dopamine/jax/networks.py:380-428](). [dopamine/jax/networks.py:544-606]().

## Agent Creation and Registration

The `create_agent` function is used to instantiate agents based on a string identifier:

```mermaid
flowchart TD
    subgraph "Agent Creation Process"
        CreateAgent["create_agent()"] --> CheckName{"agent_name?"}
        CheckName -->|"dqn"| CreateDQN["Create DQNAgent"]
        CheckName -->|"rainbow"| CreateRainbow["Create RainbowAgent"]
        CheckName -->|"jax_dqn"| CreateJaxDQN["Create JaxDQNAgent"]
        CheckName -->|"jax_rainbow"| CreateJaxRainbow["Create JaxRainbowAgent"]
        CheckName -->|"jax_quantile"| CreateQuantile["Create JaxQuantileAgent"]
        CheckName -->|"jax_implicit_quantile"| CreateIQN["Create JaxImplicitQuantileAgent"]
        CheckName -->|"full_rainbow"| CreateFullRainbow["Create JaxFullRainbowAgent"]
        CheckName -->|"ppo"| CreatePPO["Create PPOAgent"]
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:62-132]().

## Loss Functions and Training

Different agents use different loss functions to update their networks:

1. **DQN**: Uses MSE or Huber loss on the TD error
2. **Rainbow**: Uses cross-entropy loss on the distributional output
3. **Quantile**: Uses quantile Huber loss which is asymmetric based on quantile level
4. **IQN**: Uses quantile Huber loss with sampled quantile levels

Training is typically performed using JAX's `jit` compilation for efficiency.

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:110-148](). [dopamine/jax/agents/rainbow/rainbow_agent.py:54-99](). [dopamine/jax/agents/quantile/quantile_agent.py:64-127](). [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:105-205]().

## Action Selection in Different Agents

While all agents use epsilon-greedy exploration during training, the way they compute Q-values differs:

1. **DQN**: Directly uses Q-values from the network
2. **Rainbow**: Computes expected value from the categorical distribution
3. **Quantile**: Takes the mean of quantile values
4. **IQN**: Samples quantiles and takes the mean of the quantile values

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:194-251](). [dopamine/jax/agents/rainbow/rainbow_agent.py:146-204](). [dopamine/jax/agents/quantile/quantile_agent.py:131-324](). [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:208-275]().

## Checkpointing and Metrics

All agents implement standard interfaces for checkpointing and metrics:

```python
# Checkpointing
bundle_and_checkpoint(checkpoint_dir, iteration_number)  # Save agent state
unbundle(checkpoint_dir, iteration_number, bundle_dictionary)  # Load agent state

# Metrics logging
_summary_writer  # TensorFlow summary writer for metrics
collector_dispatcher  # More general metrics collection system
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:661-731](). [dopamine/discrete_domains/run_experiment.py:622-639]().

## Future Extensions

Additional agents can be added to Dopamine by:

1. Creating a new agent class, typically inheriting from an existing agent
2. Implementing the necessary network architecture
3. Registering the agent in the `create_agent` function
4. Creating appropriate configuration files

For details on creating custom environments to use with these agents, see [Environments](#3).

---

# Page: JAX DQN and Variants

# JAX DQN and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/jax/agents/dqn/__init__.py](dopamine/jax/agents/dqn/__init__.py)
- [dopamine/jax/agents/dqn/configs/dqn.gin](dopamine/jax/agents/dqn/configs/dqn.gin)
- [dopamine/jax/agents/dqn/configs/dqn_acrobot.gin](dopamine/jax/agents/dqn/configs/dqn_acrobot.gin)
- [dopamine/jax/agents/dqn/configs/dqn_cartpole.gin](dopamine/jax/agents/dqn/configs/dqn_cartpole.gin)
- [dopamine/jax/agents/dqn/dqn_agent.py](dopamine/jax/agents/dqn/dqn_agent.py)
- [dopamine/jax/agents/implicit_quantile/__init__.py](dopamine/jax/agents/implicit_quantile/__init__.py)
- [dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin](dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin)
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py](dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py)
- [dopamine/jax/agents/quantile/quantile_agent.py](dopamine/jax/agents/quantile/quantile_agent.py)
- [dopamine/jax/agents/rainbow/rainbow_agent.py](dopamine/jax/agents/rainbow/rainbow_agent.py)
- [dopamine/jax/networks.py](dopamine/jax/networks.py)
- [dopamine/utils/test_utils.py](dopamine/utils/test_utils.py)
- [tests/dopamine/jax/agents/dqn/dqn_agent_test.py](tests/dopamine/jax/agents/dqn/dqn_agent_test.py)
- [tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py](tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py)
- [tests/dopamine/jax/agents/quantile/quantile_agent_test.py](tests/dopamine/jax/agents/quantile/quantile_agent_test.py)
- [tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py](tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py)

</details>



This document covers the JAX implementation of the Deep Q-Network (DQN) algorithm and its distributional variants in the Dopamine reinforcement learning framework. It focuses on the architecture, components, and relationships between the base DQN agent and its extensions (Rainbow, Quantile Regression DQN, and Implicit Quantile Networks). For information about the Full Rainbow agent with all DQN enhancements, see [Full Rainbow Agent](#2.2).

## Agent Hierarchy

The following diagram shows the inheritance relationships between the DQN-based agents in Dopamine's JAX implementation:

```mermaid
graph TD
    JaxDQNAgent --> JaxRainbowAgent
    JaxDQNAgent --> JaxQuantileAgent
    JaxDQNAgent --> JaxImplicitQuantileAgent
    
    JaxDQNAgent["JaxDQNAgent"]
    JaxRainbowAgent["JaxRainbowAgent"]
    JaxQuantileAgent["JaxQuantileAgent"]
    JaxImplicitQuantileAgent["JaxImplicitQuantileAgent"]
```

Sources:
- [dopamine/jax/agents/dqn/dqn_agent.py](/)
- [dopamine/jax/agents/rainbow/rainbow_agent.py](/)
- [dopamine/jax/agents/quantile/quantile_agent.py](/)
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py](/)

## Base DQN Agent

The `JaxDQNAgent` is the foundation for all DQN variants in Dopamine. It provides a compact implementation of the DQN algorithm using JAX for high performance computation.

### Architecture and Components

```mermaid
graph TD
    subgraph "JaxDQNAgent Components"
        Network["Network (NatureDQNNetwork)"]
        ReplayBuffer["Replay Buffer"]
        Optimizer["Optimizer (Adam by default)"]
        SelectAction["select_action()"]
        Train["train()"]
        TargetUpdate["_sync_weights()"]
    end
    
    Environment --> Observation["State/Observation"]
    Observation --> Agent["JaxDQNAgent"]
    Agent --> ReplayBuffer
    Agent --> SelectAction
    SelectAction --> Action
    Action --> Environment
    ReplayBuffer --> Train
    Train --> Network
    Train --> TargetUpdate
```

Sources:
- [dopamine/jax/agents/dqn/dqn_agent.py:255-278](/)
- [dopamine/jax/networks.py:150-179](/)

### Key Functions

- **Initialization**: The agent is initialized with network architecture, optimization parameters, and exploration settings.
- **Action Selection**: Uses an epsilon-greedy strategy to balance exploration and exploitation.
- **Training Process**: Samples transitions from the replay buffer, computes TD targets, and updates the network weights.
- **Target Network Update**: Periodically syncs the target network with the online network to stabilize training.

#### Action Selection

The `select_action` function implements epsilon-greedy exploration:

```mermaid
graph LR
    Start["select_action()"] --> EpsilonCheck["epsilon > random?"]
    EpsilonCheck -->|"Yes"| RandomAction["Random action"]
    EpsilonCheck -->|"No"| NetworkForward["Forward pass through network"]
    NetworkForward --> Argmax["argmax(Q-values)"]
    RandomAction --> ReturnAction["Return action"]
    Argmax --> ReturnAction
```

Sources:
- [dopamine/jax/agents/dqn/dqn_agent.py:194-251](/)

#### Training Process

The `train` function handles network updates:

```mermaid
graph TD
    Start["train()"] --> Sample["Sample transitions from replay buffer"]
    Sample --> QValues["Compute Q(s,a) for selected actions"]
    QValues --> TargetQ["Compute target Q-values using target network"]
    TargetQ --> ComputeLoss["Compute loss (MSE or Huber)"]
    ComputeLoss --> UpdateWeights["Update network weights"]
    UpdateWeights --> Return["Return optimizer state, updated params, loss"]
```

Sources:
- [dopamine/jax/agents/dqn/dqn_agent.py:110-148](/)

### Agent Step Process

The `step` method handles the agent's interaction with the environment:

```mermaid
sequenceDiagram
    participant Agent as JaxDQNAgent
    participant ReplayBuffer
    participant Network as Online Network
    participant TargetNetwork as Target Network
    
    Note over Agent: Receive reward and observation
    Agent->>Agent: Record observation
    
    alt if not eval_mode
        Agent->>ReplayBuffer: Store transition
        Agent->>Agent: _train_step()
        
        alt if time to update
            Agent->>ReplayBuffer: Sample batch
            Agent->>Network: Forward pass
            Agent->>TargetNetwork: Calculate target values
            Agent->>Agent: Update network weights
        end
        
        alt if time to sync target
            Agent->>TargetNetwork: Sync weights from online network
        end
    end
    
    Agent->>Network: select_action(state)
    Note over Agent: Return action
```

Sources:
- [dopamine/jax/agents/dqn/dqn_agent.py:492-527](/)
- [dopamine/jax/agents/dqn/dqn_agent.py:551-602](/)

## Network Architectures and Relationships

The various DQN agents use different network architectures based on their specific requirements:

```mermaid
graph TD
    subgraph "Network Architectures"
        NatureDQN["NatureDQNNetwork"]
        Rainbow["RainbowNetwork"]
        Quantile["QuantileNetwork"]
        ImplicitQuantile["ImplicitQuantileNetwork"]
    end
    
    JaxDQNAgent --> NatureDQN
    JaxRainbowAgent --> Rainbow
    JaxQuantileAgent --> Quantile
    JaxImplicitQuantileAgent --> ImplicitQuantile
    
    NatureDQN --> DQNOutput["DQNNetworkType(q_values)"]
    Rainbow --> RainbowOutput["RainbowNetworkType(q_values, logits, probabilities)"]
    Quantile --> QuantileOutput["RainbowNetworkType(q_values, logits, probabilities)"]
    ImplicitQuantile --> IQNOutput["ImplicitQuantileNetworkType(quantile_values, quantiles)"]
```

Sources:
- [dopamine/jax/networks.py:152-179](/)
- [dopamine/jax/networks.py:298-333](/)
- [dopamine/jax/networks.py:433-468](/)
- [dopamine/jax/networks.py:380-428](/)

## Key Parameters and Configuration

Common configuration parameters for all DQN variants:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_actions` | Number of actions the agent can take | Environment-dependent |
| `gamma` | Discount factor | 0.99 |
| `update_horizon` | Number of steps for n-step returns | 1 |
| `min_replay_history` | Minimum transitions before training | 20,000 |
| `update_period` | Steps between network updates | 4 |
| `target_update_period` | Steps between target network updates | 8,000 |
| `epsilon_train` | Final epsilon value for training | 0.01 |
| `epsilon_eval` | Epsilon value for evaluation | 0.001 |
| `epsilon_decay_period` | Steps to decay epsilon | 250,000 |

Sources:
- [dopamine/jax/agents/dqn/configs/dqn.gin:9-16](/)

## Rainbow Agent

The `JaxRainbowAgent` extends the base DQN with distributional RL and prioritized replay.

### Key Components

```mermaid
graph TD
    subgraph "JaxRainbowAgent Extensions"
        CategoricalDist["Categorical Distribution"]
        Support["Support Vector"]
        PrioritizedReplay["Prioritized Replay"]
        ProjectDistribution["project_distribution()"]
    end
    
    JaxDQNAgent --> JaxRainbowAgent
    CategoricalDist --> JaxRainbowAgent
    Support --> JaxRainbowAgent
    PrioritizedReplay --> JaxRainbowAgent
    
    CategoricalDist --> ProjectDistribution
    Support --> ProjectDistribution
```

Sources:
- [dopamine/jax/agents/rainbow/rainbow_agent.py:208-278](/)
- [dopamine/jax/agents/rainbow/rainbow_agent.py:492-532](/)

### Distribution Projection

Rainbow uses a categorical distribution to represent value functions. The `project_distribution` function projects the Bellman update onto a fixed support:

```mermaid
graph LR
    Supports["supports"] --> Project["project_distribution()"]
    Weights["weights"] --> Project
    TargetSupport["target_support"] --> Project
    Project --> ProjectedDistribution["projected distribution"]
```

Sources:
- [dopamine/jax/agents/rainbow/rainbow_agent.py:492-532](/)

### Training Process

The training process for Rainbow differs from the base DQN:

```mermaid
graph TD
    Start["train()"] --> Sample["Sample transitions"]
    Sample --> TargetDist["Calculate target distribution"]
    TargetDist --> ProjectDist["Project target distribution onto support"]
    ProjectDist --> CrossEntropy["Calculate cross-entropy loss"]
    CrossEntropy --> UpdatePriorities["Update replay priorities"]
    UpdatePriorities --> UpdateNetwork["Update network parameters"]
```

Sources:
- [dopamine/jax/agents/rainbow/rainbow_agent.py:54-99](/)
- [dopamine/jax/agents/rainbow/rainbow_agent.py:411-466](/)

## Quantile Agent

The `JaxQuantileAgent` implements Quantile Regression DQN, representing value distributions through quantiles.

### Key Components

```mermaid
graph TD
    subgraph "JaxQuantileAgent Components"
        QuantileRep["Quantile Representation"]
        QuantileLoss["Quantile Huber Loss"]
        NumAtoms["num_atoms (quantiles)"]
        Kappa["kappa (Huber loss parameter)"]
    end
    
    JaxDQNAgent --> JaxQuantileAgent
    QuantileRep --> JaxQuantileAgent
    QuantileLoss --> JaxQuantileAgent
    NumAtoms --> JaxQuantileAgent
    Kappa --> JaxQuantileAgent
```

Sources:
- [dopamine/jax/agents/quantile/quantile_agent.py:131-158](/)

### Training Process

The training process for Quantile Regression DQN:

```mermaid
graph TD
    Start["train()"] --> Sample["Sample transitions"]
    Sample --> TargetQuantiles["Calculate target quantiles"]
    TargetQuantiles --> BellmanErrors["Calculate Bellman errors"]
    BellmanErrors --> QuantileLoss["Calculate quantile huber loss"]
    QuantileLoss --> UpdatePriorities["Update replay priorities"]
    UpdatePriorities --> UpdateNetwork["Update network parameters"]
```

Sources:
- [dopamine/jax/agents/quantile/quantile_agent.py:64-127](/)

## Implicit Quantile Agent

The `JaxImplicitQuantileAgent` implements Implicit Quantile Networks (IQN), providing a more flexible approach to distributional RL.

### Key Components

```mermaid
graph TD
    subgraph "JaxImplicitQuantileAgent Components"
        TauSamples["num_tau_samples"]
        TauPrimeSamples["num_tau_prime_samples"]
        QuantileSamples["num_quantile_samples"]
        EmbeddingDim["quantile_embedding_dim"]
    end
    
    JaxDQNAgent --> JaxImplicitQuantileAgent
    TauSamples --> JaxImplicitQuantileAgent
    TauPrimeSamples --> JaxImplicitQuantileAgent
    QuantileSamples --> JaxImplicitQuantileAgent
    EmbeddingDim --> JaxImplicitQuantileAgent
```

Sources:
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:279-307](/)

### Quantile Embedding Process

IQN uses a special network that embeds sampled quantile fractions to produce value estimates:

```mermaid
graph LR
    State["state input"] --> Network["ImplicitQuantileNetwork"]
    QuantileFractions["sampled quantile fractions (τ)"] --> Network
    RandomSeed["rng"] --> Network
    Network --> QuantileValues["quantile_values"]
    Network --> Quantiles["quantiles"]
```

Sources:
- [dopamine/jax/networks.py:380-428](/)

### Training Process

The training process for Implicit Quantile Networks:

```mermaid
graph TD
    Start["train()"] --> SampleTaus["Sample τ and τ' quantile fractions"]
    SampleTaus --> CurrentValues["Compute current quantile values"]
    SampleTaus --> TargetValues["Compute target quantile values"]
    CurrentValues --> QuantileLoss["Calculate quantile huber loss"]
    TargetValues --> QuantileLoss
    QuantileLoss --> UpdateNetwork["Update network parameters"]
```

Sources:
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py:105-205](/)

## Default Configuration Examples

Each agent type comes with default configurations optimized for Atari environments:

### DQN Default Configuration
```
JaxDQNAgent.gamma = 0.99
JaxDQNAgent.update_horizon = 1
JaxDQNAgent.min_replay_history = 20,000
JaxDQNAgent.update_period = 4
JaxDQNAgent.target_update_period = 8,000
JaxDQNAgent.epsilon_train = 0.01
JaxDQNAgent.epsilon_eval = 0.001
JaxDQNAgent.epsilon_decay_period = 250,000
JaxDQNAgent.optimizer = 'adam'
```

Sources:
- [dopamine/jax/agents/dqn/configs/dqn.gin:9-23](/)

### Implicit Quantile Default Configuration
```
JaxImplicitQuantileAgent.kappa = 1.0
JaxImplicitQuantileAgent.num_tau_samples = 64
JaxImplicitQuantileAgent.num_tau_prime_samples = 64
JaxImplicitQuantileAgent.num_quantile_samples = 32
JaxImplicitQuantileAgent.gamma = 0.99
JaxImplicitQuantileAgent.update_horizon = 3
JaxImplicitQuantileAgent.optimizer = 'adam'
```

Sources:
- [dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin:8-22](/)

---

# Page: Full Rainbow Agent

# Full Rainbow Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py](dopamine/jax/agents/full_rainbow/full_rainbow_agent.py)
- [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py](dopamine/labs/atari_100k/atari_100k_rainbow_agent.py)

</details>



## Overview

The Full Rainbow Agent is a comprehensive implementation of the Rainbow algorithm in JAX, combining multiple improvements to Deep Q-Network (DQN) for enhanced performance in reinforcement learning tasks. This page documents the `JaxFullRainbowAgent` class, which implements all components of the Rainbow algorithm as described in the paper "Rainbow: Combining Improvements in Deep Reinforcement Learning" by Hessel et al. (2018).

For information about continuous control agents like SAC, see [Continuous Control Agents](#2.3). For the legacy TensorFlow implementations, see [Legacy TensorFlow Agents](#2.4).

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:15-28]()

## Rainbow Components

The Full Rainbow Agent combines the following six key improvements to the original DQN algorithm:

1. **n-step updates** - Uses multi-step returns for more efficient credit assignment
2. **Prioritized replay** - Samples important transitions more frequently
3. **Distributional RL** - Models value distributions instead of expected values
4. **Double DQN** - Reduces overestimation bias in Q-value updates
5. **Noisy networks** - Provides parameter-space noise for exploration
6. **Dueling networks** - Separates state value and advantage estimations

Each component addresses different limitations of the original DQN algorithm, and their combination results in significantly improved performance.

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:15-28]()

## Agent Architecture

```mermaid
classDiagram
    class "JaxDQNAgent" {
        +network
        +preprocess_fn()
        +begin_episode()
        +step()
        +_train_step()
    }
    class "JaxFullRainbowAgent" {
        +_num_atoms
        +_support
        +_double_dqn
        +_noisy
        +_dueling
        +_distributional
        +_mse_loss
        +_num_updates_per_train_step
        +_training_step_update()
        +_build_replay_buffer()
        +_store_transition()
    }
    class "Atari100kRainbowAgent" {
        +_data_augmentation
        +train_preprocess_fn
        +reset_all()
        +log_transition()
    }
    "JaxDQNAgent" <|-- "JaxFullRainbowAgent"
    "JaxFullRainbowAgent" <|-- "Atari100kRainbowAgent"
```

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:247-299](), [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py:133-145]()

## Implementation Details

### Class Structure and Initialization

The `JaxFullRainbowAgent` inherits from `JaxDQNAgent` and adds Rainbow-specific attributes and methods. The initialization parameters allow for enabling or disabling individual Rainbow components:

```python
@gin.configurable
class JaxFullRainbowAgent(dqn_agent.JaxDQNAgent):
  def __init__(
      self,
      num_actions,
      noisy=True,
      dueling=True,
      double_dqn=True,
      distributional=True,
      mse_loss=False,
      num_updates_per_train_step=1,
      network=networks.FullRainbowNetwork,
      num_atoms=51,
      vmax=10.0,
      vmin=None,
      epsilon_fn=dqn_agent.linearly_decaying_epsilon,
      replay_scheme='prioritized',
      summary_writer=None,
      seed=None,
      preprocess_fn=None,
  ):
```

Key member variables:
- `_support`: Distribution support for distributional RL (linspace between vmin and vmax)
- `_double_dqn`: Flag for using Double DQN
- `_noisy`: Flag for using noisy networks
- `_dueling`: Flag for using dueling architecture
- `_distributional`: Flag for using distributional RL
- `_num_updates_per_train_step`: Number of gradient updates per training step

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:247-338]()

### Action Selection

The agent selects actions using either ε-greedy exploration (with standard networks) or through the intrinsic noise of noisy networks:

```mermaid
flowchart TD
    A["select_action()"] --> B{"eval_mode?"}
    B -- "Yes" --> C["epsilon = epsilon_eval"]
    B -- "No" --> D["epsilon = epsilon_fn(...)"]
    C --> E{"p <= epsilon?"}
    D --> E
    E -- "Yes" --> F["random_action"]
    E -- "No" --> G["best_action"]
    G --> H["Apply network to state"]
    H --> I["Find action with highest Q-value"]
    F --> J["Return selected action"]
    I --> J
```

When using noisy networks (`_noisy=True`), the `epsilon_fn` is replaced with `zero_epsilon`, which sets exploration to zero, relying instead on the network's parameter noise for exploration.

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:50-94]()

### Training Process

The training process follows these steps:

1. Sample a batch of transitions from the replay buffer
2. Calculate target Q-values or distributions using the target network
3. Update the online network parameters to minimize the loss
4. Update transition priorities in the replay buffer (for prioritized replay)
5. Periodically synchronize the target network with the online network

```mermaid
flowchart TD
    A["_training_step_update()"] --> B["_sample_from_replay_buffer()"]
    B --> C["Preprocess states and next_states"]
    C --> D{"Using prioritized replay?"}
    D -- "Yes" --> E["Calculate loss_weights from sampling probabilities"]
    D -- "No" --> F["Use uniform loss_weights"]
    E --> G["train()"]
    F --> G
    G --> H["Update optimizer_state and online_params"]
    H --> I{"Using prioritized replay?"}
    I -- "Yes" --> J["Update priorities in replay buffer"]
    I -- "No" --> K["Log statistics"]
    J --> K
```

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:118-195](), [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:367-441]()

### Loss Function

The loss function depends on whether distributional RL is enabled:

- With distributional RL: Softmax cross-entropy loss between predicted and target distributions
- Without distributional RL: MSE or Huber loss between predicted and target Q-values

The target calculation uses Double DQN when enabled, which separates action selection (using the online network) from value estimation (using the target network).

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:148-172](), [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:201-243]()

### Replay Buffer

The Full Rainbow agent uses a prioritized replay buffer by default, which samples transitions based on their TD error:

```python
def _build_replay_buffer(self):
  """Creates the replay buffer used by the agent."""
  if self._replay_scheme not in ['uniform', 'prioritized']:
    raise ValueError('Invalid replay scheme: {}'.format(self._replay_scheme))

  transition_accumulator = accumulator.TransitionAccumulator(
      stack_size=self.stack_size,
      update_horizon=self.update_horizon,
      gamma=self.gamma,
  )
  sampling_distribution = samplers.PrioritizedSamplingDistribution(
      seed=self._seed
  )
  return replay_buffer.ReplayBuffer(
      transition_accumulator=transition_accumulator,
      sampling_distribution=sampling_distribution,
  )
```

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:350-366]()

## Extension for Atari 100k

The Full Rainbow agent is extended for the Atari 100k benchmark through the `Atari100kRainbowAgent` class, which adds data augmentation techniques to improve sample efficiency:

```mermaid
flowchart TD
    A["drq_image_augmentation()"] --> B["Pad images"]
    B --> C["_per_image_random_crop()"]
    C --> D["_intensity_aug()"]
    D --> E["Return augmented observations"]
```

Key features of the Atari 100k agent:
- Image augmentation with random cropping and intensity scaling
- Separate preprocessing functions for training and evaluation
- Methods for handling batch environments

Sources: [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py:77-129](), [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py:133-169]()

## Usage Example

The Full Rainbow agent can be configured through Gin bindings for different tasks. Here's an example of key configuration options:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `noisy` | Whether to use noisy networks | `True` |
| `dueling` | Whether to use dueling architecture | `True` |
| `double_dqn` | Whether to use Double DQN | `True` |
| `distributional` | Whether to use distributional RL | `True` |
| `num_atoms` | Number of atoms for value distribution | `51` |
| `vmax` | Maximum value for distribution support | `10.0` |
| `vmin` | Minimum value for distribution support | `-10.0` |
| `replay_scheme` | Replay buffer sampling scheme | `'prioritized'` |
| `num_updates_per_train_step` | Number of updates per training step | `1` |

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:247-299]()

## Performance Characteristics

The Full Rainbow agent combines multiple DQN improvements to achieve state-of-the-art performance on various benchmarks. Each component contributes differently to performance:

- **Distributional RL**: Improves value estimation quality
- **Prioritized Replay**: Improves sample efficiency
- **Double DQN**: Reduces overestimation bias
- **Noisy Networks**: Provides more directed exploration
- **Dueling Architecture**: Better value function approximation
- **N-step Returns**: Faster reward propagation

When used with data augmentation in the Atari 100k benchmark, the agent can achieve strong performance with only 100k environment steps, which is 1/20 of the data used in standard Atari benchmarks.

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:15-28](), [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py:133-145]()

## Comparison with Other Agents

| Agent | Features | Use Case |
|-------|----------|----------|
| **DQN** | Value-based, experience replay, target network | Simple discrete action tasks |
| **Rainbow** | DQN + all six improvements | Advanced discrete action tasks |
| **Full Rainbow** | Complete Rainbow implementation in JAX | High-performance research experiments |
| **Atari 100k Rainbow** | Full Rainbow + data augmentation | Data-efficient Atari learning |
| **SAC/PPO** | Policy gradient methods | Continuous control tasks |

Sources: [dopamine/jax/agents/full_rainbow/full_rainbow_agent.py:15-28](), [dopamine/labs/atari_100k/atari_100k_rainbow_agent.py:133-145]()

---

# Page: Continuous Control Agents

# Continuous Control Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/continuous_domains/run_experiment.py](dopamine/continuous_domains/run_experiment.py)
- [dopamine/continuous_domains/train.py](dopamine/continuous_domains/train.py)
- [dopamine/jax/agents/sac/configs/sac.gin](dopamine/jax/agents/sac/configs/sac.gin)
- [dopamine/jax/agents/sac/sac_agent.py](dopamine/jax/agents/sac/sac_agent.py)
- [dopamine/jax/continuous_networks.py](dopamine/jax/continuous_networks.py)
- [tests/dopamine/continuous_domains/run_experiment_test.py](tests/dopamine/continuous_domains/run_experiment_test.py)
- [tests/dopamine/jax/agents/sac/sac_agent_test.py](tests/dopamine/jax/agents/sac/sac_agent_test.py)
- [tests/dopamine/jax/continuous_networks_test.py](tests/dopamine/jax/continuous_networks_test.py)

</details>



## Purpose and Scope

This document describes the continuous control agent implementations in Dopamine, specifically focusing on agents designed to handle environments with continuous action spaces rather than discrete actions. These agents utilize specialized network architectures and algorithms tailored for continuous control tasks. For information about discrete action agents like DQN and its variants, see [JAX DQN and Variants](#2.1).

## Overview of Continuous Control in Dopamine

Continuous control in reinforcement learning deals with problems where the action space is continuous (real-valued) rather than discrete. Examples include robotic control, where joint torques are continuous values, or vehicle control with continuous steering and acceleration.

```mermaid
graph TD
    subgraph "Continuous Control System"
        CA["Continuous Agents"] --> SAC["SAC Agent"]
        CA --> PPO["PPO Agent"]
        CA --> CALE["CALE Extensions"]
        
        SAC --> ACN["ActorCritic Networks"]
        PPO --> PPOACN["PPO Networks"]
        
        ACN --> Actor["Actor Network"]
        ACN --> Critic["Critic Network"]
        
        CR["Continuous Runners"] --> CTR["ContinuousTrainRunner"]
        CR --> CTRE["ContinuousRunner"]
    end
    
    ENV["Environments"] --> GYM["Gym/MuJoCo"]
    ENV --> BRAX["Brax"]
    
    GYM --> CA
    BRAX --> CA
    
    CA --> CR
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:2px;
    class SAC,ACN,CR core;
```

Sources:
- [dopamine/jax/agents/sac/sac_agent.py:286-703]()
- [dopamine/continuous_domains/run_experiment.py:136-341]()

## Implemented Continuous Control Agents

Dopamine currently implements the following continuous control agents:

| Agent | Algorithm | Key Features |
|-------|-----------|--------------|
| SAC   | Soft Actor-Critic | Entropy regularization, dual critic networks, temperature parameter optimization |
| PPO   | Proximal Policy Optimization | Trust region optimization, clipped objective function |

There are also experimental extensions including SAC-CALE and PPO-CALE variants that are available in the labs directory.

Sources:
- [dopamine/continuous_domains/run_experiment.py:42-108]()

## Soft Actor-Critic (SAC) Agent

### Overview

The SAC agent implements the Soft Actor-Critic algorithm, based on "Soft Actor-Critic Algorithms and Applications" by Tuomas Haarnoja et al. This is an off-policy actor-critic algorithm that incorporates entropy maximization to encourage exploration.

```mermaid
graph TD
    subgraph "SACAgent Components"
        SAC["SACAgent"] --> AN["Actor Network"]
        SAC --> CNs["Critic Networks"]
        SAC --> RB["Replay Buffer"]
        SAC --> Alpha["Temperature Parameter"]
        
        CNs --> Q1["Q-Network 1"]
        CNs --> Q2["Q-Network 2"]
        CNs --> TQ["Target Q-Networks"]
        
        SAC --> Train["Training Step"]
        Train --> CriticLoss["Critic Loss"]
        Train --> PolicyLoss["Policy Loss"]
        Train --> AlphaLoss["Alpha Loss"]
        
        SAC --> Action["Action Selection"]
    end
    
    subgraph "Optimization"
        CriticLoss --> Optimizer["Network Optimizer"]
        PolicyLoss --> Optimizer
        AlphaLoss --> AlphaOpt["Alpha Optimizer"]
        
        Optimizer --> Params["Network Parameters"]
        AlphaOpt --> AlphaParam["Alpha Parameter"]
    end
```

Sources:
- [dopamine/jax/agents/sac/sac_agent.py:286-446]()

### Implementation Details

The SAC agent in Dopamine uses:

1. **Dual Critics**: Two Q-networks to reduce overestimation bias
2. **Automatic Temperature Tuning**: Optimizes the entropy regularization coefficient (alpha)
3. **Target Networks**: Uses "soft" target updates by default
4. **JAX Implementation**: Leverages JAX for efficient computation and optimization

The core learning happens in the `train` function [dopamine/jax/agents/sac/sac_agent.py:71-258](), which updates:
- The critic networks to minimize TD error
- The actor network to maximize expected return and entropy
- The temperature parameter (alpha) to achieve a target entropy

### Configuration

SAC agent can be configured using Gin, with key parameters including:

```
SACAgent.reward_scale_factor = 0.1
SACAgent.network = @continuous_networks.ActorCriticNetwork
SACAgent.num_layers = 2
SACAgent.hidden_units = 256
SACAgent.gamma = 0.99
SACAgent.update_horizon = 1
SACAgent.min_replay_history = 10_000  # agent steps
SACAgent.update_period = 1
SACAgent.target_update_type = 'soft'
SACAgent.target_smoothing_coefficient = 0.005
SACAgent.target_entropy = None  # Defaults to -num_action_dims/2
```

Sources:
- [dopamine/jax/agents/sac/configs/sac.gin:1-29]()
- [dopamine/jax/agents/sac/sac_agent.py:290-424]()

## Network Architectures for Continuous Control

Dopamine provides specialized network architectures for continuous control through the `continuous_networks.py` module.

```mermaid
graph TD
    subgraph "Continuous Network Architecture"
        ACN["ActorCriticNetwork"] --> AN["ActorNetwork"]
        ACN --> CN1["CriticNetwork 1"]
        ACN --> CN2["CriticNetwork 2"]
        
        AN --> Distribution["Action Distribution"]
        AN --> TransformDist["Transform Distribution"]
        
        subgraph "Actor Methods"
            AM["actor()"] --> Action["action()"]
            AM --> LogProb["log_probability()"]
        end
        
        subgraph "Critic Methods"
            CM["critic()"] --> Q1["q_value_1()"]
            CM --> Q2["q_value_2()"]
        end
        
        ACN --> AM
        ACN --> CM
    end
    
    subgraph "PPO Network Architecture"
        PPOACN["PPOActorCriticNetwork"] --> PPOAN["PPOActorNetwork"]
        PPOACN --> PPOCN["PPOCriticNetwork"]
        
        PPOAN --> PPODist["Action Distribution"]
        PPOAN --> PPOEntropy["Entropy Calculation"]
        
        PPOACN --> PPOAM["actor()"]
        PPOACN --> PPOCM["critic()"]
    end
```

Sources:
- [dopamine/jax/continuous_networks.py:126-310]()
- [dopamine/jax/continuous_networks.py:314-495]()

### Actor Networks

The actor network in continuous control generates a probability distribution over the action space:

1. `ActorNetwork`: Outputs a mean action, a sampled action, and the log probability of the sampled action
2. `PPOActorNetwork`: Specialized actor for PPO that also computes action entropy

Both networks use fully-connected layers with configurable activation functions and transform the output distribution to match the specified action limits.

Sources:
- [dopamine/jax/continuous_networks.py:126-184]()
- [dopamine/jax/continuous_networks.py:314-380]()

### Critic Networks

The critic networks estimate the value of state-action pairs:

1. `CriticNetwork`: A standard critic that outputs a single Q-value 
2. `PPOCriticNetwork`: A specialized critic for PPO

For SAC, two instances of the critic network are used to reduce overestimation bias, a common problem in Q-learning methods.

Sources:
- [dopamine/jax/continuous_networks.py:187-212]()
- [dopamine/jax/continuous_networks.py:383-408]()

### Combined Actor-Critic Networks

Dopamine provides combined networks that integrate both actor and critic components:

1. `ActorCriticNetwork`: Combined network for SAC with methods to access the actor and dual critics
2. `PPOActorCriticNetwork`: Combined network for PPO

These combined networks facilitate parameter sharing and simplify the agent implementation.

Sources:
- [dopamine/jax/continuous_networks.py:215-310]()
- [dopamine/jax/continuous_networks.py:412-495]()

## Running Continuous Control Experiments

Dopamine provides specialized runners for continuous control tasks:

```mermaid
graph TD
    subgraph "Experiment Running Flow"
        CE["create_continuous_runner()"] --> CR["ContinuousRunner"]
        CE --> CTR["ContinuousTrainRunner"]
        
        Train["train.py"] --> CE
        
        CR --> Init["Initialize Environment/Agent"]
        CR --> RunIter["_run_one_iteration()"]
        RunIter --> TrainPhase["_run_train_phase()"]
        RunIter --> EvalPhase["_run_eval_phase()"]
        
        TrainPhase --> CE1["Collect Experience"]
        TrainPhase --> TE1["Train Agent"]
        EvalPhase --> CE2["Collect Experience"]
        
        CTR --> InitTrain["Initialize Environment/Agent"]
        CTR --> RunIterTrain["_run_one_iteration()"]
        RunIterTrain --> TrainOnly["_run_train_phase()"]
    end
    
    subgraph "Agent Creation"
        CAF["create_continuous_agent()"] --> SAC["sac_agent.SACAgent"]
        CAF --> PPO["ppo_agent.PPOAgent"]
        CAF --> Extensions["CALE Extensions"]
    end
    
    CE --> CAF
```

Sources:
- [dopamine/continuous_domains/run_experiment.py:111-342]()
- [dopamine/continuous_domains/train.py:18-61]()

### Creating and Configuring Agents

Agents are created using the `create_continuous_agent` function [dopamine/continuous_domains/run_experiment.py:42-108](), which takes:

1. An environment instance
2. The agent name ("sac" or "ppo")
3. An optional summary writer for logging

Configuration is handled through Gin, allowing for flexible parameter settings without code changes.

```python
# Example configuration for SAC
create_gym_environment.environment_name = 'HalfCheetah'
create_gym_environment.version = 'v2'
create_continuous_runner.schedule = 'continuous_train_and_eval'
create_continuous_agent.agent_name = 'sac'
```

Sources:
- [dopamine/jax/agents/sac/configs/sac.gin:30-40]()
- [dopamine/continuous_domains/run_experiment.py:42-108]()

### Training and Evaluation

Dopamine provides two runners for continuous control:

1. `ContinuousRunner`: Alternates between training and evaluation phases
2. `ContinuousTrainRunner`: Focuses solely on training, no evaluation

The training process involves:

1. Collecting experience from the environment
2. Storing transitions in the replay buffer
3. Sampling batches for training
4. Updating the actor and critic networks
5. Periodically updating target networks
6. Logging metrics and checkpointing

Sources:
- [dopamine/continuous_domains/run_experiment.py:136-264]()
- [dopamine/continuous_domains/run_experiment.py:264-341]()

## Handling Action Limits

Continuous control agents must respect the action limits of the environment. The SAC agent transforms the action distribution to ensure actions fall within the specified limits:

1. The environment's action limits are provided to the agent during initialization
2. The actor network uses these limits to transform its output distribution
3. This transformation is done using a tanh squashing function followed by scaling and shifting

```python
# From ActorNetwork.__call__
lower_action_limit = jnp.asarray(self.action_limits[0], dtype=jnp.float32)
upper_action_limit = jnp.asarray(self.action_limits[1], dtype=jnp.float32)
mean = (lower_action_limit + upper_action_limit) / 2.0
magnitude = (upper_action_limit - lower_action_limit) / 2.0
mode = magnitude * jnp.tanh(dist.mode()) + mean
dist = _transform_distribution(dist, mean, magnitude)
```

Sources:
- [dopamine/jax/continuous_networks.py:166-174]()
- [dopamine/jax/agents/sac/sac_agent.py:398-405]()

## Training Process Walkthrough

The training process for SAC involves several steps:

1. **Sample from Replay Buffer**: Get a batch of transitions
2. **Calculate Critic Loss**: Compute the TD error for both critic networks
   ```
   q_value_1, q_value_2 = critic(state, action)
   target = reward + gamma * (min(target_q_1, target_q_2) - alpha * log_prob)
   critic_loss = MSE(q_value_1, target) + MSE(q_value_2, target)
   ```
3. **Calculate Policy Loss**: Compute the loss for the actor
   ```
   policy_loss = E[alpha * log_prob - Q(s, a)]
   ```
4. **Calculate Alpha Loss**: Update the temperature parameter
   ```
   alpha_loss = log_alpha * (entropy - target_entropy)
   ```
5. **Update Networks**: Apply gradients to all networks
6. **Update Target Networks**: Soft update the target critic networks

This process repeats continuously throughout training, with periodic evaluation if using `ContinuousRunner`.

Sources:
- [dopamine/jax/agents/sac/sac_agent.py:124-206]()
- [dopamine/jax/agents/sac/sac_agent.py:563-629]()

---

# Page: Legacy TensorFlow Agents

# Legacy TensorFlow Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)

</details>



## Purpose and Scope

This document provides information about the original TensorFlow-based agent implementations in the Dopamine framework. While Dopamine has transitioned to primarily using JAX-based agents for improved performance and flexibility, the TensorFlow implementations remain available for backward compatibility and legacy support. For information about the newer JAX-based implementations, see [JAX DQN and Variants](#2.1).

## Overview of TensorFlow Agents

Dopamine's original reinforcement learning agents were implemented using TensorFlow 1.x. These implementations served as the foundation for the framework before the transition to JAX. The legacy TensorFlow agent implementations include:

- DQN (Deep Q-Network)
- Rainbow
- Implicit Quantile Network (IQN)

These implementations share common architectural elements but differ in their specific algorithmic approaches to reinforcement learning.

```mermaid
graph TD
    subgraph "TensorFlow Agent Hierarchy"
        tf_base_agent["BaseAgent<br/>(Abstract Base Class)"]
        tf_dqn["DQNAgent"]
        tf_rainbow["RainbowAgent"]
        tf_iqn["ImplicitQuantileAgent"]
        
        tf_base_agent --> tf_dqn
        tf_dqn --> tf_rainbow
        tf_dqn --> tf_iqn
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:38-40]()

## Agent Creation and Integration

TensorFlow agents are created through the `create_agent` function, which instantiates the appropriate agent based on the specified agent name. When using TensorFlow agents, the function requires a TensorFlow session as well as the environment.

```mermaid
flowchart TD
    subgraph "TensorFlow Agent Integration"
        create_agent_fn["create_agent()"]
        tf_session["TensorFlow Session"]
        environment["Environment"]
        
        subgraph "TensorFlow Agents"
            dqn["DQNAgent"]
            rainbow["RainbowAgent"]
            iqn["ImplicitQuantileAgent"]
        end
        
        create_agent_fn -- "agent_name='dqn'" --> dqn
        create_agent_fn -- "agent_name='rainbow'" --> rainbow
        create_agent_fn -- "agent_name='implicit_quantile'" --> iqn
        
        tf_session --> dqn
        tf_session --> rainbow
        tf_session --> iqn
        
        environment --> dqn
        environment --> rainbow
        environment --> iqn
        
        runner["Runner"]
        checkpointer["Checkpointer"]
        replay_buffer["ReplayBuffer"]
        
        dqn --> runner
        rainbow --> runner
        iqn --> runner
        
        runner --> checkpointer
        runner --> replay_buffer
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:62-132]()

## TensorFlow Agent Implementations

### DQN Agent

The DQN (Deep Q-Network) agent is the foundational agent in Dopamine. It implements the algorithm described in the seminal paper by Mnih et al. (2015), which combines Q-Learning with deep neural networks.

Key features:
- Experience replay buffer
- Target network for stable learning
- Nature CNN architecture for Atari games
- Epsilon-greedy exploration policy

### Rainbow Agent

The Rainbow agent combines several improvements to the DQN algorithm as described by Hessel et al. (2018):

Key features:
- Distributional RL (C51)
- Dueling network architecture
- Prioritized experience replay
- Multi-step learning
- Noisy networks for exploration

### Implicit Quantile Agent

The Implicit Quantile Network (IQN) agent implements the algorithm described by Dabney et al. (2018), which extends distributional RL through implicit quantile networks.

Key features:
- Distributional RL beyond fixed categorical distributions
- Implicit representation of the return distribution
- Sample-based representation of quantile functions

## Comparison with JAX Implementations

The following table compares the Legacy TensorFlow agents with their JAX counterparts:

| Agent Type | TensorFlow Implementation | JAX Implementation |
|------------|---------------------------|-------------------|
| DQN | `dqn_agent.DQNAgent` | `jax_dqn_agent.JaxDQNAgent` |
| Rainbow | `rainbow_agent.RainbowAgent` | `jax_rainbow_agent.JaxRainbowAgent` |
| Implicit Quantile | `implicit_quantile_agent.ImplicitQuantileAgent` | `jax_implicit_quantile_agent.JaxImplicitQuantileAgent` |

Sources: [dopamine/discrete_domains/run_experiment.py:30-40](), [dopamine/discrete_domains/run_experiment.py:87-103]()

## Using Legacy TensorFlow Agents

To use a legacy TensorFlow agent in an experiment, you need to specify the agent name when creating the experiment runner:

```mermaid
flowchart LR
    subgraph "Experiment Flow for TensorFlow Agents"
        config["Gin Configuration<br/>agent_name='dqn'/'rainbow'/'implicit_quantile'"]
        create_runner["create_runner()"]
        runner["Runner"]
        create_agent["create_agent()"]
        tf_agent["TensorFlow Agent"]
        
        config --> create_runner
        create_runner --> runner
        runner --> create_agent
        create_agent --> tf_agent
        
        env["Environment"]
        env --> tf_agent
        sess["TensorFlow Session"]
        sess --> tf_agent
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:136-158]()

### Special Considerations for TensorFlow Agents

When using legacy TensorFlow agents, be aware of the following:

1. **Session Management**: TensorFlow agents require a TensorFlow session, which is managed by the agent itself.

2. **Checkpointing Compatibility**: Checkpoints created with TensorFlow agents are not compatible with JAX agents and vice versa.

3. **Terminal Signal Limitations**: As noted in the code comment, TensorFlow agents do not handle the terminal signal in the same way as JAX agents:

```python
# TODO(joshgreaves): Add terminal signal to TF dopamine agents
self._agent.end_episode(reward)
```

Sources: [dopamine/discrete_domains/run_experiment.py:384-388]()

4. **Deprecated Status**: The legacy TensorFlow agents are maintained for backward compatibility but are not actively developed:

```python
logging.warning(
    'DEPRECATION WARNING: Logger is being deprecated. '
    'Please switch to CollectorDispatcher!'
)
```

Sources: [dopamine/discrete_domains/run_experiment.py:301-305]()

## Migration from TensorFlow to JAX

If you're using legacy TensorFlow agents and wish to migrate to the JAX implementations, consider the following workflow:

```mermaid
flowchart TD
    subgraph "Migration from TensorFlow to JAX"
        tf_config["TensorFlow Experiment Configuration"]
        identify["Identify TensorFlow Agent"]
        find_jax["Find JAX Equivalent<br/>DQN → JaxDQN<br/>Rainbow → JaxRainbow<br/>IQN → JaxImplicitQuantile"]
        update_config["Update Gin Configuration<br/>agent_name='jax_dqn'/'jax_rainbow'/etc."]
        retrain["Retrain Model from Scratch<br/>(Checkpoints not compatible)"]
        
        tf_config --> identify
        identify --> find_jax
        find_jax --> update_config
        update_config --> retrain
    end
```

## Conclusion

Legacy TensorFlow agents remain an important part of the Dopamine framework for backward compatibility and historical reference. While new projects are encouraged to use the JAX-based implementations for better performance and active development, understanding the TensorFlow agents provides valuable context for the evolution of the framework and enables maintenance of existing projects built on these implementations.

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/__init__.py](dopamine/discrete_domains/__init__.py)
- [dopamine/discrete_domains/atari_lib.py](dopamine/discrete_domains/atari_lib.py)
- [dopamine/discrete_domains/gym_lib.py](dopamine/discrete_domains/gym_lib.py)
- [dopamine/discrete_domains/legacy_networks.py](dopamine/discrete_domains/legacy_networks.py)
- [dopamine/labs/environments/brax/__init__.py](dopamine/labs/environments/brax/__init__.py)
- [dopamine/labs/environments/brax/brax_lib.py](dopamine/labs/environments/brax/brax_lib.py)
- [dopamine/labs/environments/brax/sac_brax.gin](dopamine/labs/environments/brax/sac_brax.gin)
- [dopamine/labs/environments/brax/train.py](dopamine/labs/environments/brax/train.py)

</details>



This page documents the environment interfaces and wrappers in the Dopamine reinforcement learning framework. Environments represent the tasks or problems that reinforcement learning agents interact with. Dopamine provides a unified interface for working with various environment types, including specialized preprocessing and configuration options for each.

For information about specific environment implementations like Atari, see [Atari Environments](#3.1). For other environment types, see [Other Environments](#3.2).

## Environment Types and Creation

Dopamine supports multiple environment types through dedicated creation functions, each providing appropriate preprocessing and wrappers to maintain a consistent interface across environment types.

```mermaid
graph TD
    subgraph "Environment Creation Functions"
        create_atari_env["create_atari_environment()"]
        create_gym_env["create_gym_environment()"]
        create_brax_env["create_brax_environment()"]
    end
    
    subgraph "Environment Wrappers"
        AtariPreproc["AtariPreprocessing"]
        GymPreproc["GymPreprocessing"]
        BraxEnv["BraxEnv"]
        GameOver["GameOverWrapper"]
    end
    
    subgraph "Environment Backends"
        ALE["Arcade Learning Environment (ALE)"]
        Gym["Gymnasium/Gym"]
        Brax["Brax Physics Engine"]
    end
    
    create_atari_env --> AtariPreproc
    create_gym_env --> GymPreproc
    create_brax_env --> BraxEnv
    
    AtariPreproc --> ALE
    GymPreproc --> Gym
    BraxEnv --> Brax
    
    create_atari_env -.-> GameOver
    
    Agent["Agent"] --> create_atari_env
    Agent --> create_gym_env
    Agent --> create_brax_env
    
    style Agent stroke-dasharray: 5 5
```

Sources: [dopamine/discrete_domains/atari_lib.py:69-148](), [dopamine/discrete_domains/gym_lib.py:59-101](), [dopamine/labs/environments/brax/brax_lib.py:76-79]()

### Supported Environment Types

Dopamine provides specialized support for the following environment types:

| Environment Type | Creation Function | Wrapper Class | Action Space | Example Environments |
|------------------|-------------------|---------------|--------------|----------------------|
| Atari | `create_atari_environment` | `AtariPreprocessing` | Discrete | Pong, Breakout, Space Invaders |
| Gym | `create_gym_environment` | `GymPreprocessing` | Discrete/Continuous | CartPole, MountainCar, LunarLander |
| MuJoCo | `create_gym_environment` | `GymPreprocessing` | Continuous | Ant, HalfCheetah, Hopper, Humanoid |
| Brax | `create_brax_environment` | `BraxEnv` | Continuous | Ant, Humanoid, Fetch |

Sources: [dopamine/discrete_domains/atari_lib.py:69-148](), [dopamine/discrete_domains/gym_lib.py:59-101](), [dopamine/labs/environments/brax/brax_lib.py:76-79]()

## Common Environment Interface

All environment wrappers in Dopamine implement a consistent interface to standardize agent-environment interactions:

```mermaid
classDiagram
    class EnvironmentInterface {
        +observation_space
        +action_space
        +reward_range
        +metadata
        +reset() ObservationType
        +step(action) Tuple~ObservationType, float, bool, dict~
        +close()
    }
    
    class AtariPreprocessing {
        +environment
        +frame_skip
        +terminal_on_life_loss
        +screen_size
        +game_over
        +lives
        +screen_buffer
        +reset()
        +step(action)
        -_fetch_grayscale_observation(output)
        -_pool_and_resize()
    }
    
    class GymPreprocessing {
        +environment
        +game_over
        +use_legacy_gym
        +reset()
        +step(action)
    }
    
    class BraxEnv {
        +env
        +game_over
        +_rng
        +_state
        +reset()
        +step(action)
    }
    
    EnvironmentInterface <|-- AtariPreprocessing
    EnvironmentInterface <|-- GymPreprocessing
    EnvironmentInterface <|-- BraxEnv
```

Sources: [dopamine/discrete_domains/atari_lib.py:458-667](), [dopamine/discrete_domains/gym_lib.py:446-487](), [dopamine/labs/environments/brax/brax_lib.py:30-73]()

## Environment Preprocessing

Each environment type requires specific preprocessing to standardize observations and implement features like frame skipping.

### Atari Preprocessing

The `AtariPreprocessing` class implements image preprocessing for Atari 2600 agents following the guidelines in Machado et al. (2018):

```mermaid
flowchart TD
    subgraph "AtariPreprocessing"
        A["Environment Reset/Step"] --> B["Frame Skipping (default: 4)"]
        B --> C["Grayscale Conversion"]
        C --> D["Max-Pooling of Last 2 Frames"]
        D --> E["Resize to 84x84"]
        E --> F["Return Observation"]
        
        G["Optional: Terminal on Life Loss"]
    end
```

Key preprocessing options:
- **Frame skipping**: Default 4 frames, controls action frequency
- **Terminal on life loss**: Optionally treats life loss as episode termination
- **Observation processing**: Grayscale, max-pooling, and resizing to 84x84 pixels

Sources: [dopamine/discrete_domains/atari_lib.py:458-667]()

### Gym Preprocessing

The `GymPreprocessing` class provides a simpler wrapper for Gym environments:

- Handles API differences between legacy Gym and newer Gymnasium
- Properly identifies true termination vs. time limit truncation
- Maintains the `game_over` flag to identify true termination states

Sources: [dopamine/discrete_domains/gym_lib.py:446-487]()

## Environment Creation Process

The environment creation functions encapsulate the process of creating and configuring environments with appropriate preprocessing.

### Atari Environment Creation

```mermaid
flowchart TD
    A["create_atari_environment()"] --> B{"use_legacy_gym?"}
    
    B -- "Yes" --> C["Create legacy Gym ALE environment"]
    B -- "No" --> D["Create Gymnasium ALE environment"]
    
    C --> E{"use_ppo_preprocessing?"}
    D --> E
    
    E -- "Yes" --> F["Apply PPO-specific preprocessing"]
    E -- "No" --> G["Apply standard AtariPreprocessing"]
    
    F --> H["Return wrapped environment"]
    G --> H
```

Configuration options:
- `game_name`: Name of the Atari 2600 domain
- `sticky_actions`: Enable probabilistic action repetition (default: True)
- `use_legacy_gym`: Use the legacy Gym API instead of Gymnasium (default: False)
- `use_ppo_preprocessing`: Use PPO-specific preprocessing pipeline (default: False)
- `continuous_action_threshold`: Optional threshold for continuous actions

Sources: [dopamine/discrete_domains/atari_lib.py:69-148]()

### Gym Environment Creation

```mermaid
flowchart TD
    A["create_gym_environment()"] --> B{"use_legacy_gym?"}
    
    B -- "Yes" --> C["Create legacy Gym environment"]
    B -- "No" --> D["Create Gymnasium environment"]
    
    C --> E{"use_ppo_preprocessing?"}
    D --> F["Strip TimeLimit wrapper"]
    
    E -- "Yes" --> G["Apply PPO-specific preprocessing"]
    E -- "No" --> F
    
    F --> H["Apply GymPreprocessing wrapper"]
    G --> H
    
    H --> I["Return wrapped environment"]
```

Configuration options:
- `environment_name`: Name of the environment to run
- `version`: Version of the environment to run (default: 'v0')
- `use_legacy_gym`: Use the legacy Gym API (default: False)
- `use_ppo_preprocessing`: Use PPO-specific preprocessing (default: False)

Sources: [dopamine/discrete_domains/gym_lib.py:59-101]()

## Integration with Agents

Environments interact with agents following a standard interface pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Runner
    participant Environment
    
    Runner->>Environment: create environment
    Runner->>Agent: initialize with environment specs
    
    loop For each step
        Agent->>Environment: step(action)
        Environment->>Agent: observation, reward, done, info
        Agent->>Agent: update policy
    end
    
    loop For each episode
        Agent->>Environment: reset()
        Environment->>Agent: initial observation
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:577-629](), [dopamine/discrete_domains/gym_lib.py:478-487]()

## Environment-Specific Network Architectures

Different environment types often require specific network architectures to efficiently process their observations.

### Atari Observation Processing Networks

Atari environments use convolutional network architectures to process image observations:

```mermaid
flowchart TD
    subgraph "NatureDQNNetwork"
        A["Input (84x84x4)"] --> B["Conv2D (32 filters, 8x8, stride 4)"]
        B --> C["Conv2D (64 filters, 4x4, stride 2)"]
        C --> D["Conv2D (64 filters, 3x3, stride 1)"]
        D --> E["Flatten"]
        E --> F["Dense (512 units)"]
        F --> G["Dense (num_actions units)"]
        G --> H["Q-values"]
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:179-249]()

### Gym Environment Networks

Classic control environments use fully connected networks with optional normalization:

```mermaid
flowchart TD
    subgraph "BasicDiscreteDomainNetwork"
        A["State Input"] --> B["Normalize [-1, 1]"]
        B --> C["Dense (512 units)"]
        C --> D["Dense (512 units)"]
        D --> E["Dense (num_actions units)"]
        E --> F["Output"]
    end
```

Sources: [dopamine/discrete_domains/gym_lib.py:104-164]()

## Environment Reference

### Atari Preprocessing Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `frame_skip` | 4 | Number of frames to skip between agent actions |
| `terminal_on_life_loss` | False | Whether to treat life loss as episode termination |
| `screen_size` | 84 | Size of the resized observation (square) |
| `use_legacy_gym` | False | Whether to use legacy Gym API |

Sources: [dopamine/discrete_domains/atari_lib.py:475-492]()

### MuJoCo Environments

Dopamine supports the following MuJoCo environments via the Gym interface:

```python
MUJOCO_GAMES = ('Ant', 'HalfCheetah', 'Hopper', 'Humanoid', 'Walker2d')
```

Sources: [dopamine/discrete_domains/gym_lib.py:56]()

### Network Type Constants

Dopamine defines observation shape and data type constants for various environments:

```python
# Cartpole
CARTPOLE_OBSERVATION_SHAPE = (4, 1)
CARTPOLE_OBSERVATION_DTYPE = tf.float64
CARTPOLE_STACK_SIZE = 1

# Acrobot
ACROBOT_OBSERVATION_SHAPE = (6, 1)
ACROBOT_OBSERVATION_DTYPE = tf.float64
ACROBOT_STACK_SIZE = 1

# LunarLander
LUNAR_OBSERVATION_SHAPE = (8, 1)
LUNAR_OBSERVATION_DTYPE = tf.float64
LUNAR_STACK_SIZE = 1

# MountainCar
MOUNTAINCAR_OBSERVATION_SHAPE = (2, 1)
MOUNTAINCAR_OBSERVATION_DTYPE = tf.float64
MOUNTAINCAR_STACK_SIZE = 1
```

Sources: [dopamine/discrete_domains/gym_lib.py:42-53]()

## Conclusion

Dopamine's environment interfaces provide a unified way to interact with various reinforcement learning environments. The framework includes specialized preprocessing and wrappers for different environment types, with particular emphasis on Atari games. The environment creation functions and wrapper classes ensure that all environments present a consistent interface to agents, simplifying the development of reinforcement learning algorithms.

---

# Page: Atari Environments

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/__init__.py](dopamine/discrete_domains/__init__.py)
- [dopamine/discrete_domains/atari_lib.py](dopamine/discrete_domains/atari_lib.py)
- [dopamine/discrete_domains/gym_lib.py](dopamine/discrete_domains/gym_lib.py)
- [dopamine/discrete_domains/legacy_networks.py](dopamine/discrete_domains/legacy_networks.py)

</details>



This page documents the Atari environment integration in Dopamine. Atari 2600 games have become a standard benchmark in reinforcement learning research, and Dopamine provides specialized utilities for preprocessing and interfacing with these environments. This document explains how Atari environments are created, configured, and preprocessed to make them suitable for reinforcement learning agents.

For information about other environments supported by Dopamine, see [Other Environments](#3.2).

## Overview

Dopamine's Atari integration follows the guidelines proposed by Machado et al. (2017), "Revisiting the Arcade Learning Environment: Evaluation Protocols and Open Problems for General Agents." This includes standard preprocessing operations that have become conventional in reinforcement learning research with Atari games.

```mermaid
flowchart TD
    subgraph "Atari Environment System"
        AtariEnv["Atari Environment"]
        AtariPreproc["AtariPreprocessing Class"]
        EnvCreation["create_atari_environment()"]
        GameOver["GameOverWrapper"]
        
        EnvCreation --> AtariEnv
        AtariEnv --> AtariPreproc
        AtariPreproc --> GameOver
    end
    
    subgraph "Integration Points"
        Networks["Network Architectures"]
        Agents["Dopamine Agents"]
        Config["Gin Configuration"]
        
        AtariPreproc -.-> Networks
        Config --> EnvCreation
        AtariEnv --> Agents
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:15-37](), [dopamine/discrete_domains/atari_lib.py:70-148]()

## Environment Creation

The main entry point for creating Atari environments is the `create_atari_environment` function, which is gin-configurable to allow for flexible configuration.

```mermaid
flowchart LR
    subgraph "create_atari_environment"
        Input["Input Parameters:
        - game_name
        - sticky_actions
        - use_legacy_gym
        - use_ppo_preprocessing
        - continuous_action_threshold"]
        
        Creation["Create Gym Environment"]
        Preprocessing["Apply Preprocessing:
        AtariPreprocessing or
        PPO-specific preprocessing"]
        
        Output["Preprocessed Atari Environment"]
        
        Input --> Creation
        Creation --> Preprocessing
        Preprocessing --> Output
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:70-148]()

### Key Parameters

- `game_name`: The name of the Atari 2600 game (e.g., "Pong", "Breakout").
- `sticky_actions`: Whether to use sticky actions (actions persisting with 0.25 probability), which introduces mild stochasticity.
- `use_legacy_gym`: Whether to use the legacy Gym API instead of the newer Gymnasium API.
- `use_ppo_preprocessing`: Whether to use PPO-specific preprocessing instead of DQN-style preprocessing.
- `continuous_action_threshold`: If set, uses the continuous version of ALE (Arcade Learning Environment) with the specified threshold.

Example usage:

```python
# Using gin configuration
import gin
gin.bind_parameter('create_atari_environment.game_name', 'Pong')
environment = create_atari_environment()

# Direct usage
environment = create_atari_environment(game_name='Breakout', sticky_actions=True)
```

Sources: [dopamine/discrete_domains/atari_lib.py:70-148]()

## Atari Preprocessing

Dopamine implements standard preprocessing operations for Atari frames through the `AtariPreprocessing` class. This preprocessing pipeline is critical for making raw Atari frames suitable for deep learning models.

```mermaid
flowchart TD
    subgraph "AtariPreprocessing Pipeline"
        RawFrame["Raw Atari Frame
        (210x160x3 RGB)"]
        
        Grayscale["Convert to Grayscale"]
        FrameSkip["Frame Skipping
        (Default: 4 frames)"]
        MaxPool["Max-Pooling
        (Last 2 frames)"]
        Resize["Resize Image
        (Default: 84x84)"]
        
        LifeLoss["Terminal Signal on
        Life Loss (Optional)"]
        
        ProcessedFrame["Processed Frame
        (84x84x1 Grayscale)"]
        
        RawFrame --> FrameSkip
        FrameSkip --> Grayscale
        Grayscale --> MaxPool
        MaxPool --> Resize
        Resize --> ProcessedFrame
        LifeLoss -.-> ProcessedFrame
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:458-667]()

### Preprocessing Steps

1. **Frame Skipping**: The agent only sees and acts on every nth frame (default: 4), accumulating rewards in between.
2. **Grayscale Conversion**: RGB frames are converted to grayscale to reduce dimensionality.
3. **Max-Pooling**: Takes the maximum pixel values over the last two frames to capture moving objects (like flickering sprites).
4. **Resizing**: Downsamples the image to 84x84 pixels, the standard input size for DQN-style networks.
5. **Terminal Signal on Life Loss (Optional)**: Provides a terminal signal when the agent loses a life, encouraging the agent to learn to avoid life loss.

Sources: [dopamine/discrete_domains/atari_lib.py:458-667]()

### Implementation

The `AtariPreprocessing` class implements the above preprocessing steps and provides an interface that matches the Gym environment API:

```
reset(): Resets the environment and returns the initial observation.
step(action): Applies the action, returns observation, reward, is_terminal, info.
render(mode): Renders the current screen before preprocessing.
```

The implementation bypasses the Gym observation system and directly fetches grayscale images from the ALE (Arcade Learning Environment) for improved efficiency.

Sources: [dopamine/discrete_domains/atari_lib.py:475-645]()

## Network Architectures for Atari

Dopamine provides several network architectures specifically designed for Atari domains. These networks expect inputs in the format produced by the `AtariPreprocessing` class.

```mermaid
flowchart TD
    subgraph "Atari Network Architectures"
        Input["Input: 84x84x1 or
        84x84x4 (stacked frames)"]
        
        NatureDQN["NatureDQNNetwork"]
        Rainbow["RainbowNetwork"]
        IQN["ImplicitQuantileNetwork"]
        
        Output1["Q-Values"]
        Output2["Distribution Parameters
        (Logits, Probabilities)"]
        Output3["Quantile Values"]
        
        Input --> NatureDQN
        Input --> Rainbow
        Input --> IQN
        
        NatureDQN --> Output1
        Rainbow --> Output1
        Rainbow --> Output2
        IQN --> Output3
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:179-455]()

### Nature DQN Network

The `NatureDQNNetwork` implements the convolutional neural network architecture from the Nature DQN paper (Mnih et al., 2015). It consists of:

- 3 convolutional layers:
  - 32 filters of size 8x8 with stride 4
  - 64 filters of size 4x4 with stride 2
  - 64 filters of size 3x3 with stride 1
- A fully connected layer with 512 units
- An output layer with one unit per action

Sources: [dopamine/discrete_domains/atari_lib.py:179-249]()

### Rainbow Network

The `RainbowNetwork` extends the DQN architecture to output a distribution over Q-values as used in the Rainbow agent. It shares the same convolutional architecture as the Nature DQN Network but outputs:

- Q-values (expected returns)
- Logits (unnormalized probabilities)
- Probabilities for value distribution

Sources: [dopamine/discrete_domains/atari_lib.py:252-340]()

### Implicit Quantile Network

The `ImplicitQuantileNetwork` implements the network architecture for IQN (Implicit Quantile Networks) agents. It includes:

- The same convolutional layers as DQN
- An additional embedding network for quantiles
- Element-wise multiplication between state and quantile embeddings

Sources: [dopamine/discrete_domains/atari_lib.py:343-455]()

## Game Over Handling

Dopamine provides the `GameOverWrapper` class to properly handle game over signals. This wrapper:

- Distinguishes between true game over events and terminations due to time limits
- Sets `game_over` to `True` only for genuine game overs, not for truncations due to time limits

This distinction is important because agents should learn differently from true terminal states versus artificial terminations.

Sources: [dopamine/discrete_domains/atari_lib.py:670-693]()

## Integration with Gin Configuration

Atari environments in Dopamine are highly configurable through Gin, allowing for easy experiment configuration without code changes.

Example Gin configuration for Atari:

```
# Configure the environment
create_atari_environment.game_name = 'Pong'
create_atari_environment.sticky_actions = True

# Configure the preprocessing
AtariPreprocessing.terminal_on_life_loss = True
AtariPreprocessing.frame_skip = 4
AtariPreprocessing.screen_size = 84
```

Sources: [dopamine/discrete_domains/atari_lib.py:70-71](), [dopamine/discrete_domains/atari_lib.py:458-459]()

## Constants and Network Types

Dopamine defines several constants and network type namedtuples for Atari environments:

### Constants
- `NATURE_DQN_OBSERVATION_SHAPE = (84, 84)`: Size of downscaled Atari frame
- `NATURE_DQN_DTYPE = tf.uint8`: Datatype for observations
- `NATURE_DQN_STACK_SIZE = 4`: Number of frames in the state stack

### Network Types
- `DQNNetworkType`: Contains Q-values
- `RainbowNetworkType`: Contains Q-values, logits, and probabilities
- `ImplicitQuantileNetworkType`: Contains quantile values and quantiles

These constants and network types help ensure consistency across different components of the framework.

Sources: [dopamine/discrete_domains/atari_lib.py:55-65]()

## Example: Complete Environment Setup Flow

The following diagram illustrates the complete flow of setting up an Atari environment in Dopamine:

```mermaid
sequenceDiagram
    participant Agent as Agent
    participant Creator as create_atari_environment
    participant ALE as Arcade Learning Environment
    participant Preproc as AtariPreprocessing
    
    Agent->>Creator: Call with game_name
    Creator->>ALE: Create environment
    Creator->>ALE: Configure sticky actions
    Creator->>ALE: Set up frame skipping
    
    alt use_ppo_preprocessing
        Creator->>ALE: Apply PPO preprocessing wrappers
    else standard preprocessing
        Creator->>Preproc: Wrap environment in AtariPreprocessing
    end
    
    Creator->>Agent: Return preprocessed environment
    
    Agent->>Preproc: reset()
    Preproc->>ALE: reset()
    ALE->>Preproc: raw frame
    Preproc->>Preproc: _fetch_grayscale_observation()
    Preproc->>Preproc: _pool_and_resize()
    Preproc->>Agent: preprocessed observation
    
    loop Training
        Agent->>Preproc: step(action)
        Preproc->>ALE: step(action)
        ALE->>Preproc: raw frames, reward, terminal
        Preproc->>Preproc: Process frames
        Preproc->>Agent: processed observation, accumulated reward, is_terminal, info
    end
```

Sources: [dopamine/discrete_domains/atari_lib.py:70-148](), [dopamine/discrete_domains/atari_lib.py:458-667]()

## Conclusion

Dopamine's Atari environment integration provides a standardized, efficient way to use Atari games as reinforcement learning environments. The preprocessing pipeline follows best practices established in the research community, and the environment API is designed to integrate seamlessly with Dopamine's agent implementations.

For users looking to use Atari environments with Dopamine, the primary entry point is the `create_atari_environment` function, which can be configured either directly or through Gin configuration.

---

# Page: Other Environments

# Other Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/__init__.py](dopamine/discrete_domains/__init__.py)
- [dopamine/discrete_domains/atari_lib.py](dopamine/discrete_domains/atari_lib.py)
- [dopamine/discrete_domains/gym_lib.py](dopamine/discrete_domains/gym_lib.py)
- [dopamine/discrete_domains/legacy_networks.py](dopamine/discrete_domains/legacy_networks.py)
- [dopamine/labs/environments/brax/__init__.py](dopamine/labs/environments/brax/__init__.py)
- [dopamine/labs/environments/brax/brax_lib.py](dopamine/labs/environments/brax/brax_lib.py)
- [dopamine/labs/environments/brax/sac_brax.gin](dopamine/labs/environments/brax/sac_brax.gin)
- [dopamine/labs/environments/brax/train.py](dopamine/labs/environments/brax/train.py)

</details>



This page documents the non-Atari environments supported by Dopamine, including standard Gym environments, MuJoCo continuous control environments, and Brax physics-based environments. For information about Atari-specific environments, see [Atari Environments](#3.1).

## Environment Support Overview

Dopamine supports multiple environment types beyond Atari games to enable research across a variety of reinforcement learning domains. These include:

1. **Gym Environments** - Classic control problems like CartPole, Acrobot, and MountainCar
2. **MuJoCo Environments** - Continuous control physics simulations like Ant, HalfCheetah, and Humanoid
3. **Brax Environments** - Accelerated physics environments that run efficiently on accelerators

The diagram below illustrates the environment hierarchy in Dopamine:

```mermaid
graph TD
    subgraph "Environment Types"
        AtariEnv["Atari Environments"]
        GymEnv["Gym Environments"]
        MuJoCoEnv["MuJoCo Environments"]
        BraxEnv["Brax Environments"]
    end

    subgraph "Creation Functions"
        createAtari["create_atari_environment"]
        createGym["create_gym_environment"]
        createBrax["create_brax_environment"]
    end

    subgraph "Environment Wrappers"
        AtariPreproc["AtariPreprocessing"]
        GymPreproc["GymPreprocessing"]
        BraxWrapper["BraxEnv"]
    end

    createAtari --> AtariPreproc
    createGym --> GymPreproc
    createBrax --> BraxWrapper

    AtariPreproc --> AtariEnv
    GymPreproc --> GymEnv
    GymPreproc --> MuJoCoEnv
    BraxWrapper --> BraxEnv

    Runner["Experiment Runner"] --> createAtari
    Runner --> createGym
    Runner --> createBrax
```

Sources: [dopamine/discrete_domains/gym_lib.py:60-101](), [dopamine/discrete_domains/atari_lib.py:70-148](), [dopamine/labs/environments/brax/brax_lib.py:30-79]()

## Gym Environments

Gym environments encompass classic control problems and other standard reinforcement learning benchmarks. Dopamine provides wrappers and network architectures specifically designed for these environments.

### Creating Gym Environments

The `create_gym_environment` function creates and configures Gym environments for use with Dopamine:

```mermaid
flowchart LR
    subgraph "create_gym_environment"
        A["Input:\nenvironment_name,\nversion"] --> B["Create environment\n(legacy or new Gym API)"]
        B --> C["Optional preprocessing\n(for PPO)"]
        C --> D["Wrap with GymPreprocessing"]
        D --> E["Return wrapped\nenvironment"]
    end
```

Sources: [dopamine/discrete_domains/gym_lib.py:60-101]()

Key parameters for `create_gym_environment`:
- `environment_name`: Name of the Gym environment (e.g., 'CartPole', 'Acrobot')
- `version`: Environment version (typically 'v0' or 'v1')
- `use_legacy_gym`: Whether to use the legacy Gym API instead of Gymnasium
- `use_ppo_preprocessing`: Whether to apply PPO-specific preprocessing like observation and reward normalization

### Gym Environment Types and Network Architectures

Dopamine provides specialized network architectures for various Gym environments:

| Environment | Network Types | Input Normalization |
|-------------|---------------|---------------------|
| CartPole | DQN, Rainbow, Fourier | Min: [-2.4, -5.0, -π/12, -2π]<br>Max: [2.4, 5.0, π/12, 2π] |
| Acrobot | DQN, Rainbow, Fourier | Min: [-1.0, -1.0, -1.0, -1.0, -5.0, -5.0]<br>Max: [1.0, 1.0, 1.0, 1.0, 5.0, 5.0] |
| MountainCar | DQN | Min: [-1.2, -0.07]<br>Max: [0.6, 0.07] |
| LunarLander | DQN | No normalization |

Sources: [dopamine/discrete_domains/gym_lib.py:36-53](), [dopamine/discrete_domains/gym_lib.py:105-444]()

### GymPreprocessing Wrapper

The `GymPreprocessing` class wraps Gym environments to make them compatible with Dopamine's API:

```mermaid
classDiagram
    class GymPreprocessing {
        +environment
        +game_over: bool
        +use_legacy_gym: bool
        +observation_space
        +action_space
        +reward_range
        +metadata
        +reset()
        +step(action)
    }
```

The wrapper standardizes environment interactions, handling differences between legacy Gym and newer Gymnasium APIs, and provides a consistent game termination signal via the `game_over` flag.

Sources: [dopamine/discrete_domains/gym_lib.py:447-487]()

## MuJoCo Environments

MuJoCo (Multi-Joint dynamics with Contact) environments are a subset of Gym environments specifically designed for continuous control tasks. Dopamine supports MuJoCo environments through the same interface as other Gym environments.

```mermaid
graph TD
    subgraph "MuJoCo Environments"
        Ant["Ant"]
        HalfCheetah["HalfCheetah"]
        Hopper["Hopper"]
        Humanoid["Humanoid"]
        Walker["Walker2d"]
    end

    GymInterface["create_gym_environment"] --> MuJoCoEnv["MuJoCo Environment"]
    MuJoCoEnv --> GymWrapper["GymPreprocessing"]
    GymWrapper --> Agent["Continuous Control Agent\n(e.g., SAC Agent)"]

    Ant --> MuJoCoEnv
    HalfCheetah --> MuJoCoEnv
    Hopper --> MuJoCoEnv
    Humanoid --> MuJoCoEnv
    Walker --> MuJoCoEnv
```

Sources: [dopamine/discrete_domains/gym_lib.py:56-57](), [dopamine/discrete_domains/gym_lib.py:60-101]()

MuJoCo environments are accessed using the standard Gym interface, but they differ from classic control problems in that they:
1. Require continuous action spaces
2. Have higher-dimensional state and action spaces
3. Are designed for physics-based locomotion and manipulation tasks

## Brax Environments

Brax is a differentiable physics engine that can efficiently simulate rigid body dynamics on accelerators like GPUs and TPUs. Dopamine provides integration with Brax environments through a custom wrapper.

### Creating Brax Environments

The `create_brax_environment` function initializes a Brax environment:

```mermaid
flowchart LR
    subgraph "create_brax_environment"
        A["Input:\nenv_name,\nseed"] --> B["Create BraxEnv\ninstance"]
        B --> C["Return\nwrapped environment"]
    end
```

Sources: [dopamine/labs/environments/brax/brax_lib.py:76-79]()

### BraxEnv Wrapper

The `BraxEnv` class adapts Brax environments to Dopamine's expected interface:

```mermaid
classDiagram
    class BraxEnv {
        +env
        +game_over: bool
        +_rng: PRNGKey
        +_state
        +observation_space
        +action_space
        +reward_range
        +metadata
        +reset()
        +step(action)
    }
```

This wrapper handles state management, random seed handling, and provides a consistent API for interacting with Brax environments.

Sources: [dopamine/labs/environments/brax/brax_lib.py:30-73]()

### Using Brax with Dopamine Agents

Brax environments are typically paired with continuous control agents like SAC (Soft Actor-Critic):

```mermaid
flowchart TD
    subgraph "Brax Integration"
        createBrax["create_brax_environment"] --> BraxEnv
        BraxEnv --> createAgent["create_brax_agent"]
        createAgent --> SACAgent["SACAgent"]
        BraxEnv --> BraxRunner["create_brax_runner"]
        BraxRunner --> ContinuousRunner["ContinuousRunner"]
    end
```

The `create_brax_agent` function configures an appropriate agent for Brax environments:

```python
# Example agent creation for Brax
sac_agent.SACAgent(
    action_shape=(environment.action_space,),
    action_limits=(-1 * onp.ones(environment.action_space), onp.ones(environment.action_space)),
    observation_shape=environment.observation_space,
    action_dtype=onp.float32,
    observation_dtype=onp.float64,
    summary_writer=summary_writer,
)
```

Sources: [dopamine/labs/environments/brax/brax_lib.py:83-103](), [dopamine/labs/environments/brax/brax_lib.py:107-119]()

## Common Environment Interface

All environment types in Dopamine implement a common interface to ensure compatibility with agents:

```mermaid
classDiagram
    class EnvironmentInterface {
        +observation_space
        +action_space
        +reward_range
        +metadata
        +game_over: bool
        +reset()
        +step(action)
    }
    
    AtariPreprocessing --|> EnvironmentInterface
    GymPreprocessing --|> EnvironmentInterface
    BraxEnv --|> EnvironmentInterface
```

Key methods and properties for environment compatibility:
- `observation_space`: Shape of observations returned by the environment
- `action_space`: Shape or number of valid actions
- `reset()`: Resets the environment and returns initial observation
- `step(action)`: Executes action and returns (observation, reward, done, info)
- `game_over`: Flag indicating true termination (vs timeout)

Sources: [dopamine/discrete_domains/atari_lib.py:459-668](), [dopamine/discrete_domains/gym_lib.py:447-487](), [dopamine/labs/environments/brax/brax_lib.py:30-73]()

## Network Architecture Selection

Dopamine provides specialized network architectures for different environment types. These networks handle the unique input/output requirements of each environment:

```mermaid
graph TD
    subgraph "Network Selection Based on Environment"
        EnvType["Environment Type"] --> |"Atari"| NatureDQN["NatureDQNNetwork\nRainbowNetwork\nImplicitQuantileNetwork"]
        EnvType --> |"CartPole"| CartpoleNet["CartpoleDQNNetwork\nCartpoleRainbowNetwork\nCartpoleFourierDQNNetwork"]
        EnvType --> |"Acrobot"| AcrobotNet["AcrobotDQNNetwork\nAcrobotRainbowNetwork\nAcrobotFourierDQNNetwork"]
        EnvType --> |"MountainCar"| MountainNet["MountainCarDQNNetwork"]
        EnvType --> |"LunarLander"| LunarNet["LunarLanderDQNNetwork"]
        EnvType --> |"MuJoCo/Brax"| ContinuousNet["ActorCriticNetwork"]
    end
```

Each network architecture is designed to handle the specific observation space and normalization requirements of its target environment:

- **Basic Discrete Domain Network**: Foundation for Gym environments, normalizes inputs to [-1, 1]
- **Fourier Network Architecture**: Alternative approach using Fourier basis functions
- **Actor-Critic Networks**: Used for continuous control environments

Sources: [dopamine/discrete_domains/gym_lib.py:105-444](), [dopamine/discrete_domains/legacy_networks.py:25-245]()

## Using Other Environments in Experiments

To use alternative environments in Dopamine experiments, you need to:

1. Select the appropriate environment creation function:
   ```python
   # For Gym environments
   environment_fn = lambda: gym_lib.create_gym_environment('CartPole')
   
   # For Brax environments
   environment_fn = lambda: brax_lib.create_brax_environment('ant')
   ```

2. Configure network and agent parameters:
   ```python
   # Gin configuration example
   create_gym_environment.environment_name = 'CartPole'
   create_gym_environment.version = 'v0'
   
   # For Brax
   create_brax_environment.env_name = 'ant'
   ```

3. Select an appropriate runner:
   - `dopamine.discrete_domains.run_experiment.Runner` for discrete environments
   - `dopamine.continuous_domains.run_experiment.ContinuousRunner` for continuous environments

Sources: [dopamine/discrete_domains/gym_lib.py:60-101](), [dopamine/labs/environments/brax/brax_lib.py:76-119](), [dopamine/labs/environments/brax/sac_brax.gin:1-44]()

---

# Page: Experiment Running

# Experiment Running

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/logger.py](dopamine/discrete_domains/logger.py)
- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)
- [tests/dopamine/atari_init_test.py](tests/dopamine/atari_init_test.py)
- [tests/dopamine/discrete_domains/run_experiment_test.py](tests/dopamine/discrete_domains/run_experiment_test.py)
- [tests/dopamine/tests/gin_config_test.py](tests/dopamine/tests/gin_config_test.py)
- [tests/dopamine/tests/integration_test.py](tests/dopamine/tests/integration_test.py)

</details>



This page documents the experiment running system in Dopamine, which provides a framework for setting up, executing, and tracking reinforcement learning experiments. This system handles the lifecycle of experiments, including initialization, training/evaluation loops, checkpointing, and metrics collection.

For information about specific runner implementations, see [Runner System](#4.1). For details on how to configure experiments, see [Configuration with Gin](#4.2).

## Overview

The experiment running system in Dopamine provides a standardized way to train and evaluate reinforcement learning agents across various environments. It manages the interaction between agents and environments, collects performance metrics, and handles experiment resumption through checkpointing.

```mermaid
flowchart TB
    subgraph "Experiment Setup"
        GinConfig["Gin Configuration"] --> RunnerCreation["Runner Creation"]
        RunnerCreation --> AgentCreation["Agent Creation"]
        AgentCreation --> EnvCreation["Environment Creation"]
    end
    
    subgraph "Experiment Execution"
        RunExperiment["run_experiment()"] --> RunIteration["_run_one_iteration()"]
        RunIteration --> RunTrainPhase["_run_train_phase()"]
        RunIteration --> RunEvalPhase["_run_eval_phase()"]
        RunTrainPhase --> RunOnePhase["_run_one_phase()"]
        RunEvalPhase --> RunOnePhase
        RunOnePhase --> RunEpisode["_run_one_episode()"]
        RunOnePhase --> RunContinuedEpisode["_run_continued_episode()"]
    end
    
    subgraph "Experiment Tracking"
        RunIteration --> LogExperiment["_log_experiment()"]
        RunIteration --> CheckpointExperiment["_checkpoint_experiment()"]
        LogExperiment --> Logger["Logger"]
        CheckpointExperiment --> Checkpointer["Checkpointer"]
        RunIteration --> CollectorDispatcher["CollectorDispatcher"]
    end
    
    Experiment["Runner.run_experiment()"] --> RunExperiment
```

Sources: 
- [dopamine/discrete_domains/run_experiment.py:714-739]()
- [dopamine/discrete_domains/run_experiment.py:572-620]()
- [dopamine/discrete_domains/run_experiment.py:515-570]()

## Key Components

### Runner

The `Runner` class is the central component for conducting experiments. It orchestrates the interaction between the agent and environment, manages training and evaluation phases, and handles checkpointing and logging.

```mermaid
classDiagram
    class Runner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        +run_experiment()
        -_run_one_iteration(iteration)
        -_run_train_phase(statistics)
        -_run_eval_phase(statistics)
        -_run_one_phase(min_steps, statistics, run_mode_str)
        -_run_one_episode()
        -_run_continued_episode(start_step_count, max_step_count)
        -_initialize_episode()
        -_run_one_step(action)
        -_end_episode(reward, terminal)
        -_checkpoint_experiment(iteration)
        -_log_experiment(iteration, statistics)
    }
    
    class TrainRunner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        -_run_one_iteration(iteration)
    }
    
    Runner <|-- TrainRunner
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:162-741]()
- [dopamine/discrete_domains/run_experiment.py:742-846]()

#### Initialization

The `Runner` initializes all necessary components for an experiment:

1. Environment for agent interaction
2. Agent with specific algorithm implementation
3. Checkpointer for saving/loading experiment state
4. Logger for recording metrics
5. TensorBoard summary writer for visualization
6. Collector dispatcher for metrics collection

```python
runner = Runner(
    base_dir,                # Directory to store experiment data
    create_agent_fn,         # Function to create the agent
    create_environment_fn,   # Function to create the environment
    checkpoint_file_prefix,  # Prefix for checkpoint files
    logging_file_prefix,     # Prefix for log files
    log_every_n,             # Frequency of logging
    num_iterations,          # Number of iterations to run
    training_steps,          # Steps per training phase
    evaluation_steps,        # Steps per evaluation phase
    max_steps_per_episode    # Maximum steps per episode
)
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:181-269]()

### Running an Experiment

The main method for executing an experiment is `run_experiment()`, which runs the experiment for the specified number of iterations.

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant Runner as "Runner"
    participant Agent as "Agent"
    participant Environment as "Environment"
    participant Logger as "Logger"
    participant Checkpointer as "Checkpointer"
    
    Main->>Runner: create_runner(base_dir, schedule)
    Main->>Runner: run_experiment()
    
    loop For each iteration
        Runner->>Runner: _run_one_iteration(iteration)
        Runner->>Runner: _run_train_phase(statistics)
        
        loop Until training_steps
            Runner->>Agent: Set eval_mode = False
            Runner->>Environment: reset()
            Environment-->>Runner: initial_observation
            Runner->>Agent: begin_episode(initial_observation)
            Agent-->>Runner: action
            
            loop Until episode end
                Runner->>Environment: step(action)
                Environment-->>Runner: observation, reward, is_terminal
                Runner->>Agent: step(reward, observation)
                Agent-->>Runner: next_action
            end
            
            Runner->>Agent: end_episode(reward)
        end
        
        Runner->>Runner: _run_eval_phase(statistics)
        
        loop Until evaluation_steps
            Runner->>Agent: Set eval_mode = True
            Runner->>Environment: reset()
            Environment-->>Runner: initial_observation
            Runner->>Agent: begin_episode(initial_observation)
            Agent-->>Runner: action
            
            loop Until episode end
                Runner->>Environment: step(action)
                Environment-->>Runner: observation, reward, is_terminal
                Runner->>Agent: step(reward, observation)
                Agent-->>Runner: next_action
            end
            
            Runner->>Agent: end_episode(reward)
        end
        
        Runner->>Logger: _log_experiment(iteration, statistics)
        Runner->>Agent: bundle_and_checkpoint(checkpoint_dir, iteration)
        Agent-->>Runner: checkpoint_data
        Runner->>Checkpointer: save_checkpoint(iteration, checkpoint_data)
    end
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:714-739]()
- [dopamine/discrete_domains/run_experiment.py:515-546]()
- [dopamine/discrete_domains/run_experiment.py:548-570]()
- [dopamine/discrete_domains/run_experiment.py:390-429]()

### Training and Evaluation

The experiment alternates between training and evaluation phases:

1. **Training Phase**: The agent interacts with the environment and learns from experience.
   - The agent's `eval_mode` is set to `False`
   - Runs for `training_steps` steps across multiple episodes
   - Updates the neural network based on experiences

2. **Evaluation Phase**: The agent's performance is evaluated without learning.
   - The agent's `eval_mode` is set to `True`
   - Runs for `evaluation_steps` steps across multiple episodes
   - No network updates during this phase

Sources:
- [dopamine/discrete_domains/run_experiment.py:515-546]()
- [dopamine/discrete_domains/run_experiment.py:548-570]()

### Episode Handling

Episodes are managed through two key methods:

1. `_run_one_episode()`: Runs a single episode from start to finish, with a maximum number of steps defined by `max_steps_per_episode`.

2. `_run_continued_episode()`: Allows for episodes to continue across iterations, which is useful for very long episodes or when training with a fixed number of steps rather than episodes.

```mermaid
flowchart TD
    subgraph "Episode Execution"
        Initialize["_initialize_episode()"] --> FirstAction["Get first action"]
        FirstAction --> EpisodeLoop["Episode loop"]
        
        EpisodeLoop --> RunStep["_run_one_step(action)"]
        RunStep --> UpdateReward["Update total reward"]
        UpdateReward --> ClipReward["Clip reward (optional)"]
        
        ClipReward --> CheckTermination{"Is terminal or\nmax steps reached?"}
        CheckTermination -->|"Yes"| EndEpisode["_end_episode(reward)"]
        CheckTermination -->|"No, but lost life"| ArtificialTermination["Signal artificial end"]
        CheckTermination -->|"No"| AgentStep["agent.step(reward, observation)"]
        
        ArtificialTermination --> BeginAgain["agent.begin_episode(observation)"]
        BeginAgain --> EpisodeLoop
        AgentStep --> EpisodeLoop
    end
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:390-429]()
- [dopamine/discrete_domains/run_experiment.py:430-468]()

### Checkpointing and Logging

The experiment runner includes systems for checkpointing and logging:

1. **Checkpointing**: Saves the state of the experiment (including agent parameters) to disk, allowing experiments to be resumed.
   - Implemented in the `_checkpoint_experiment()` method
   - Uses the `Checkpointer` class to manage checkpoint files

2. **Logging**: Records metrics and statistics about the experiment.
   - Traditional logging with the `Logger` class (being deprecated)
   - Modern metrics collection with the `CollectorDispatcher`
   - TensorBoard integration for visualization

Sources:
- [dopamine/discrete_domains/run_experiment.py:699-713]()
- [dopamine/discrete_domains/run_experiment.py:685-698]()
- [dopamine/discrete_domains/run_experiment.py:622-684]()

### TrainRunner

The `TrainRunner` is a specialized version of `Runner` that only performs the training phase without evaluation. This is useful for cases where evaluation is not needed or is performed separately.

The key differences from the base `Runner` class:
- Only runs the training phase in `_run_one_iteration()`
- Simplified TensorBoard summary generation (only training metrics)

Sources:
- [dopamine/discrete_domains/run_experiment.py:742-846]()

## Configuration with Gin

Dopamine uses the Gin configuration framework for flexible parameter injection. This allows for modifying experiment parameters without changing the code.

### Loading Configurations

Configurations are loaded using the `load_gin_configs()` function, which accepts:
- `gin_files`: List of paths to Gin configuration files
- `gin_bindings`: List of parameter bindings to override values in the config files

```python
run_experiment.load_gin_configs(
    ['dopamine/jax/agents/dqn/configs/dqn.gin'],
    ['Runner.training_steps=100000', 'Runner.evaluation_steps=20000']
)
```

Sources:
- [dopamine/discrete_domains/run_experiment.py:47-58]()
- [tests/dopamine/tests/gin_config_test.py:73-84]()

### Configurable Components

Many components in the experiment running system are Gin-configurable:

1. **Runner** - Controls experiment execution parameters
   - `training_steps` - Number of steps per training phase
   - `evaluation_steps` - Number of steps per evaluation phase
   - `num_iterations` - Total number of iterations
   - `max_steps_per_episode` - Maximum steps per episode

2. **Agent creation** - Configures which agent to use and its parameters
   - `agent_name` - Name of the agent type to create
   - Agent-specific parameters (e.g., `epsilon_decay_period`, `update_horizon`)

3. **Environment creation** - Configures the environment
   - Environment-specific parameters (e.g., `game_name`, `sticky_actions`)

Sources:
- [dopamine/discrete_domains/run_experiment.py:136-158]()
- [dopamine/discrete_domains/run_experiment.py:61-132]()
- [tests/dopamine/tests/gin_config_test.py:49-58]()

## Example: Running an Experiment

Here's a simple workflow for running an experiment in Dopamine:

1. **Setup Configuration**: Create or modify Gin configuration files
2. **Initialize Runner**: Create a runner with appropriate parameters
3. **Run Experiment**: Call `run_experiment()` on the runner
4. **Analyze Results**: Examine logs, checkpoints, and TensorBoard summaries

```python
import gin
from dopamine.discrete_domains import run_experiment
from dopamine.discrete_domains import atari_lib

# Load configuration
gin_files = ['dopamine/jax/agents/dqn/configs/dqn.gin']
gin_bindings = [
    'create_agent.agent_name = "jax_dqn"',
    'Runner.num_iterations = 200',
    'Runner.training_steps = 250000',
    'Runner.evaluation_steps = 125000'
]
run_experiment.load_gin_configs(gin_files, gin_bindings)

# Create and run the experiment
base_dir = '/tmp/dopamine_experiment'
runner = run_experiment.create_runner(base_dir)
runner.run_experiment()
```

Sources:
- [tests/dopamine/tests/integration_test.py:47-58]()
- [tests/dopamine/tests/integration_test.py:88-95]()

## Integration with Other Systems

The experiment running system integrates with several other components in Dopamine:

1. **Agents**: Through the `create_agent_fn` parameter, which creates a specific agent type
2. **Environments**: Through the `create_environment_fn` parameter, which creates the environment
3. **Checkpointing**: Through the `Checkpointer` class for saving and loading experiment state
4. **Logging**: Through the `Logger` and `CollectorDispatcher` for recording metrics
5. **TensorBoard**: For visualizing experiment progress and results

Sources:
- [dopamine/discrete_domains/run_experiment.py:265-277]()
- [dopamine/discrete_domains/run_experiment.py:307-354]()

## Summary

The experiment running system in Dopamine provides a flexible and powerful framework for conducting reinforcement learning experiments. It handles the complexities of agent-environment interaction, training and evaluation loops, metrics collection, and experiment resumption, allowing researchers to focus on algorithm development rather than experimental infrastructure.

The system is highly configurable through Gin, making it easy to modify experiment parameters without changing the code. This facilitates rapid iteration and experimentation, which is essential for reinforcement learning research.

---

# Page: Runner System

# Runner System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/run_experiment.py](dopamine/discrete_domains/run_experiment.py)
- [dopamine/labs/atari_100k/atari_100k_runner.py](dopamine/labs/atari_100k/atari_100k_runner.py)
- [dopamine/labs/atari_100k/configs/DrQ.gin](dopamine/labs/atari_100k/configs/DrQ.gin)
- [dopamine/labs/atari_100k/configs/DrQ_eps.gin](dopamine/labs/atari_100k/configs/DrQ_eps.gin)
- [dopamine/labs/atari_100k/configs/OTRainbow.gin](dopamine/labs/atari_100k/configs/OTRainbow.gin)

</details>



The Runner System is the central orchestration component in Dopamine that controls the execution of reinforcement learning experiments. It manages the interactions between agents and environments, handles training and evaluation phases, collects statistics, and coordinates checkpointing and logging. This document explains the design and usage of the Runner System in Dopamine.

For information about the Experiment Configuration system with Gin, see [Configuration with Gin](#4.2). For details about checkpointing and logging mechanisms, see [Checkpointing and Logging](#4.3). For information about the Replay Memory System, see [Replay Memory System](#4.4).

## 1. Core Runner Architecture

The Runner System is built around the `Runner` class which provides the foundation for executing reinforcement learning experiments. It handles all aspects of experiment execution, from initialization to completion, including the training and evaluation loop, checkpoint management, and statistics collection.

```mermaid
classDiagram
    class Runner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        +run_experiment()
        -_run_train_phase()
        -_run_eval_phase()
        -_run_one_iteration()
        -_run_one_phase()
        -_run_one_episode()
        -_initialize_episode()
        -_checkpoint_experiment()
    }
    
    class TrainRunner {
        +__init__(base_dir, create_agent_fn, create_environment_fn)
        -_run_one_iteration()
        -_save_tensorboard_summaries()
    }
    
    class DataEfficientAtariRunner {
        +__init__(base_dir, create_agent_fn, game_name, num_eval_episodes)
        +run_experiment()
        -_run_parallel()
        -_run_one_phase()
    }
    
    Runner <|-- TrainRunner
    Runner <|-- DataEfficientAtariRunner
    
    class Agent {
        +begin_episode()
        +step()
        +end_episode()
        +bundle_and_checkpoint()
    }
    
    class Environment {
        +reset()
        +step()
    }
    
    Runner --> Agent : creates and manages
    Runner --> Environment : creates and manages
```

Sources: [dopamine/discrete_domains/run_experiment.py:162-741](), [dopamine/discrete_domains/run_experiment.py:742-845](), [dopamine/labs/atari_100k/atari_100k_runner.py:46-590]()

### 1.1 Core Components

The Runner System consists of the following key components:

1. **Runner Class**: The base runner class that manages the full experiment lifecycle.
2. **TrainRunner Class**: A specialized runner that only performs training without evaluation.
3. **DataEfficientAtariRunner**: A specialized runner for data-efficient RL research with the Atari 100k benchmark.
4. **Factory Functions**: Helper functions like `create_runner()` and `create_agent()` that facilitate creating instances.

The Runner class is designed to be configurable via Gin, allowing for easy parameter adjustment without code changes.

Sources: [dopamine/discrete_domains/run_experiment.py:135-158](), [dopamine/discrete_domains/run_experiment.py:61-132]()

### 1.2 Initialization Process

```mermaid
sequenceDiagram
    participant Client
    participant CreateRunner as "create_runner()"
    participant Runner as "Runner"
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Checkpointer as "Checkpointer"
    
    Client->>CreateRunner: base_dir, schedule
    CreateRunner->>Runner: create instance
    Runner->>Runner: _create_directories()
    Runner->>Env: create_environment_fn()
    Runner->>Agent: create_agent_fn(session, environment)
    Runner->>Checkpointer: initialize checkpointer
    Checkpointer->>Checkpointer: get_latest_checkpoint_number()
    alt checkpoint exists
        Checkpointer->>Checkpointer: load_checkpoint()
        Checkpointer->>Agent: unbundle(experiment_data)
        Checkpointer->>Runner: return start_iteration
    end
    Runner->>Client: return configured runner
```

The initialization process includes:
1. Creating the necessary directories for checkpoints and logs
2. Initializing the environment
3. Creating the agent
4. Setting up checkpointing and potentially resuming from a previous checkpoint
5. Initializing the logging system

Sources: [dopamine/discrete_domains/run_experiment.py:181-254](), [dopamine/discrete_domains/run_experiment.py:307-353]()

## 2. Execution Flow

The Runner System follows a structured execution flow that alternates between training and evaluation phases across multiple iterations.

```mermaid
flowchart TD
    subgraph "run_experiment()"
        Start["Start Experiment"] --> LoadCheckpoint["Load Checkpoint (if exists)"]
        LoadCheckpoint --> IterLoop["For each iteration"]
        IterLoop --> RunIter["_run_one_iteration()"]
        RunIter --> Log["Log Experiment"]
        Log --> Checkpoint["Checkpoint Experiment"]
        Checkpoint --> IterLoop
        IterLoop --> End["End Experiment"]
    end
    
    subgraph "_run_one_iteration()"
        RunIter --> TrainPhase["_run_train_phase()"]
        TrainPhase --> EvalPhase["_run_eval_phase()"]
        EvalPhase --> Stats["Return Statistics"]
    end
    
    subgraph "_run_train_phase()"
        TrainPhase --> DisableEval["Set agent.eval_mode = False"]
        DisableEval --> RunTrain["_run_one_phase(training_steps)"]
        RunTrain --> ComputeStats["Compute Training Statistics"]
    end
    
    subgraph "_run_eval_phase()"
        EvalPhase --> EnableEval["Set agent.eval_mode = True"]
        EnableEval --> RunEval["_run_one_phase(evaluation_steps)"]
        RunEval --> ComputeEvalStats["Compute Evaluation Statistics"]
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:714-739](), [dopamine/discrete_domains/run_experiment.py:572-620](), [dopamine/discrete_domains/run_experiment.py:515-546](), [dopamine/discrete_domains/run_experiment.py:548-570]()

### 2.1 Training and Evaluation Cycle

The Runner alternates between training and evaluation phases:

1. **Training Phase**: The agent learns from interactions with the environment, with the `eval_mode` flag set to `False`. This phase runs for a fixed number of steps defined by `training_steps`.

2. **Evaluation Phase**: The agent is evaluated without learning (exploration is still possible but at a lower rate), with the `eval_mode` flag set to `True`. This phase runs for a fixed number of steps defined by `evaluation_steps`.

The following table shows the main differences between training and evaluation phases:

| Phase | Learning | Agent Mode | Steps Parameter | Purpose |
|-------|---------|------------|-----------------|---------|
| Training | Enabled | `eval_mode = False` | `training_steps` | Agent learns from experiences |
| Evaluation | Disabled | `eval_mode = True` | `evaluation_steps` | Performance assessment |

Sources: [dopamine/discrete_domains/run_experiment.py:515-546](), [dopamine/discrete_domains/run_experiment.py:548-570]()

### 2.2 Episode and Step Execution

```mermaid
flowchart TD
    subgraph "_run_one_phase()"
        RunPhase["_run_one_phase()"] --> WhileLoop["while step_count < min_steps"]
        WhileLoop --> RunEpisode["_run_one_episode()"]
        RunEpisode --> UpdateStats["Update Statistics"]
        UpdateStats --> WhileLoop
        WhileLoop --> ReturnStats["Return step_count, sum_returns, num_episodes"]
    end
    
    subgraph "_run_one_episode()"
        RunEpisode --> InitEp["_initialize_episode()"]
        InitEp --> AgentBegin["agent.begin_episode(initial_observation)"]
        AgentBegin --> WhileTrue["while True"]
        WhileTrue --> RunStep["_run_one_step(action)"]
        RunStep --> CheckTerminal{"is_terminal?"}
        CheckTerminal -->|"Yes"| EndEpisode["_end_episode(reward, is_terminal)"]
        CheckTerminal -->|"No"| AgentStep["action = agent.step(reward, observation)"]
        AgentStep --> CheckGameOver{"game_over or max_steps reached?"}
        CheckGameOver -->|"Yes"| Break["Break"]
        CheckGameOver -->|"No"| WhileTrue
        Break --> EndEpisode2["_end_episode(reward, is_terminal)"]
        EndEpisode --> AgentBeginNew["action = agent.begin_episode(observation)"]
        AgentBeginNew --> WhileTrue
        EndEpisode2 --> Return["Return step_number, total_reward"]
    end
```

Each episode consists of:
1. Initializing the episode
2. Executing steps until a terminal state or maximum steps is reached
3. Handling terminal states (including life loss in Atari games)
4. Collecting rewards and statistics

Sources: [dopamine/discrete_domains/run_experiment.py:470-513](), [dopamine/discrete_domains/run_experiment.py:390-428](), [dopamine/discrete_domains/run_experiment.py:355-389]()

### 2.3 Statistics Collection

The Runner collects various statistics during execution:

1. **Episode Statistics**:
   - Episode lengths
   - Episode returns (total rewards)

2. **Phase Statistics**:
   - Average return per episode
   - Number of episodes
   - Average steps per second (training performance)

These statistics are stored in the `IterationStatistics` object and are used for logging, visualization, and as return values for the experiment.

Sources: [dopamine/discrete_domains/run_experiment.py:497-513](), [dopamine/discrete_domains/run_experiment.py:533-546](), [dopamine/discrete_domains/run_experiment.py:564-570]()

## 3. Runner Variants

Dopamine provides several Runner variants for different use cases:

```mermaid
graph TD
    subgraph "Runner Variants"
        BaseRunner["Runner
        (train_and_eval)"] 
        
        TrainOnly["TrainRunner
        (training only)"]
        
        DataEff["DataEfficientAtariRunner
        (Atari 100k)"]
        
        LoggedDataEff["LoggedDataEfficientAtariRunner
        (with replay logging)"]
        
        BaseRunner --> TrainOnly
        BaseRunner --> DataEff
        DataEff --> LoggedDataEff
    end
    
    subgraph "Use Cases"
        UC1["Standard RL Experiments"]
        UC2["Training without Evaluation"]
        UC3["Data-Efficient RL Research"]
        UC4["Offline RL with Recorded Data"]
        
        UC1 --- BaseRunner
        UC2 --- TrainOnly
        UC3 --- DataEff
        UC4 --- LoggedDataEff
    end
```

Sources: [dopamine/discrete_domains/run_experiment.py:135-158](), [dopamine/discrete_domains/run_experiment.py:162-741](), [dopamine/discrete_domains/run_experiment.py:742-845](), [dopamine/labs/atari_100k/atari_100k_runner.py:46-590](), [dopamine/labs/atari_100k/atari_100k_runner.py:593-613]()

### 3.1 TrainRunner

The `TrainRunner` is a variant that only performs the training phase without evaluation. It inherits from the base `Runner` class but overrides the `_run_one_iteration` method to skip the evaluation phase. This is useful for scenarios where:

- You only need to train an agent without regular evaluation
- You want to perform evaluation externally or less frequently
- You want to maximize training throughput

Sources: [dopamine/discrete_domains/run_experiment.py:742-845]()

### 3.2 DataEfficientAtariRunner

The `DataEfficientAtariRunner` is designed specifically for data-efficient reinforcement learning research with the Atari 100k benchmark. Key differences include:

1. Runs a fixed number of episodes rather than steps during evaluation
2. Supports parallel evaluation across multiple environments
3. Enforces strict data collection caps
4. Tracks and reports normalized scores
5. Provides mechanisms for handling agent state with multiple environments

This runner is used in research that focuses on sample efficiency, where agents must learn with limited environment interactions.

Sources: [dopamine/labs/atari_100k/atari_100k_runner.py:46-590]()

### 3.3 LoggedDataEfficientAtariRunner

The `LoggedDataEfficientAtariRunner` extends the `DataEfficientAtariRunner` with capabilities for loading and saving replay buffer data. This enables:

- Running experiments with pre-recorded experiences
- Saving agent experiences for later use
- Supporting offline RL research

Sources: [dopamine/labs/atari_100k/atari_100k_runner.py:593-613]()

## 4. Configuration

The Runner System is highly configurable through Gin, allowing users to adjust parameters without modifying code.

### 4.1 Common Configuration Parameters

Here are the main configuration parameters for the base `Runner`:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_dir` | (required) | Base directory for all output files |
| `create_agent_fn` | (required) | Function to create the agent |
| `create_environment_fn` | `atari_lib.create_atari_environment` | Function to create the environment |
| `checkpoint_file_prefix` | `'ckpt'` | Prefix for checkpoint files |
| `logging_file_prefix` | `'log'` | Prefix for log files |
| `log_every_n` | `1` | Frequency of writing logs |
| `num_iterations` | `200` | Number of iterations to run |
| `training_steps` | `250000` | Number of training steps per iteration |
| `evaluation_steps` | `125000` | Number of evaluation steps per iteration |
| `max_steps_per_episode` | `27000` | Maximum steps per episode |
| `clip_rewards` | `True` | Whether to clip rewards to [-1, 1] |

For the `DataEfficientAtariRunner`, additional parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_eval_episodes` | `100` | Number of episodes for evaluation |
| `max_noops` | `30` | Maximum number of no-ops at episode start |
| `parallel_eval` | `True` | Whether to use parallel evaluation |
| `num_eval_envs` | `100` | Number of environments for evaluation |
| `num_train_envs` | `1` | Number of environments for training |

Sources: [dopamine/discrete_domains/run_experiment.py:181-254](), [dopamine/labs/atari_100k/atari_100k_runner.py:53-105](), [dopamine/labs/atari_100k/configs/DrQ.gin:1-49](), [dopamine/labs/atari_100k/configs/DrQ_eps.gin:1-50](), [dopamine/labs/atari_100k/configs/OTRainbow.gin:1-50]()

### 4.2 Sample Configuration

Here's an example of how the Runner is configured via Gin for the DrQ agent on the Atari 100k benchmark:

```
# Runner configuration
Runner.num_iterations = 10
Runner.training_steps = 10_000  # agent steps
MaxEpisodeEvalRunner.num_eval_episodes = 100  # agent episodes
Runner.max_steps_per_episode = 27_000  # agent steps

# Environment configuration
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = False
AtariPreprocessing.terminal_on_life_loss = True
```

Sources: [dopamine/labs/atari_100k/configs/DrQ.gin:38-42](), [dopamine/labs/atari_100k/configs/DrQ.gin:35-37]()

## 5. Integration with Other Systems

The Runner System integrates with various other components in the Dopamine framework:

```mermaid
graph TD
    subgraph "Runner System"
        Runner["Runner Class"]
    end
    
    subgraph "Agent System"
        Agent["Agent"]
        Agent --> Networks["Neural Networks"]
        Agent --> ReplayBuffer["Replay Buffer"]
    end
    
    subgraph "Environment System"
        Env["Environment"]
        Env --> Preprocessing["Preprocessing"]
    end
    
    subgraph "Metrics System"
        Metrics["CollectorDispatcher"]
        Metrics --> Logger["Logger"]
        Metrics --> TensorBoard["TensorBoard"]
    end
    
    subgraph "Checkpointing System"
        Checkpointer["Checkpointer"]
        Checkpointer --> CheckpointFiles["Checkpoint Files"]
    end
    
    Runner --> Agent : "create_agent_fn()"
    Runner --> Env : "create_environment_fn()"
    Runner --> Metrics : "writes statistics"
    Runner --> Checkpointer : "saves experiment state"
    
    Agent --> Runner : "step(), begin_episode(), end_episode()"
    Env --> Runner : "reset(), step()"
```

Sources: [dopamine/discrete_domains/run_experiment.py:253-266](), [dopamine/discrete_domains/run_experiment.py:699-713](), [dopamine/discrete_domains/run_experiment.py:307-353]()

### 5.1 Agent Integration

The Runner interacts with agents through a defined interface:

1. `begin_episode(observation)`: Starts a new episode with an initial observation
2. `step(reward, observation)`: Processes a step and returns the next action
3. `end_episode(reward)`: Finalizes an episode with the last reward
4. `bundle_and_checkpoint()`: Saves the agent's state during checkpointing

This interface allows the Runner to be agent-agnostic, supporting any agent implementation that follows this protocol.

Sources: [dopamine/discrete_domains/run_experiment.py:355-362](), [dopamine/discrete_domains/run_experiment.py:377-388](), [dopamine/discrete_domains/run_experiment.py:705-707]()

### 5.2 Environment Integration

The Runner interacts with environments through the standard Gym interface:

1. `reset()`: Resets the environment to start a new episode
2. `step(action)`: Executes an action and returns observation, reward, done, info

Additionally, the Runner applies preprocessing through environment wrappers and handles environment variations like life loss in Atari games.

Sources: [dopamine/discrete_domains/run_experiment.py:361-362](), [dopamine/discrete_domains/run_experiment.py:364-375](), [dopamine/discrete_domains/run_experiment.py:390-428]()

### 5.3 Metrics and Logging Integration

The Runner collects and reports metrics through two systems:

1. **Legacy Logger System**: Writes logs to files with experiment statistics
2. **CollectorDispatcher System**: A newer system that collects metrics and sends them to various destinations

The Runner also supports TensorBoard integration for visualizing metrics during and after experiments.

Sources: [dopamine/discrete_domains/run_experiment.py:269-282](), [dopamine/discrete_domains/run_experiment.py:594-619](), [dopamine/discrete_domains/run_experiment.py:622-683](), [dopamine/discrete_domains/run_experiment.py:685-698]()

## 6. Usage Examples

### 6.1 Basic Usage

The simplest way to use the Runner System is through the `create_runner` factory function:

```python
# Initialize parameters
base_dir = '/tmp/dopamine_experiment'

# Create and run the experiment
runner = create_runner(base_dir)
runner.run_experiment()
```

### 6.2 Custom Agent and Environment

For custom agents and environments:

```python
# Define creation functions
def create_custom_agent(sess, environment):
    return MyCustomAgent(sess, num_actions=environment.action_space.n)

def create_custom_environment():
    return MyCustomEnvironment()

# Create and run the experiment
runner = Runner(
    base_dir='/tmp/dopamine_experiment',
    create_agent_fn=create_custom_agent,
    create_environment_fn=create_custom_environment
)
runner.run_experiment()
```

Sources: [dopamine/discrete_domains/run_experiment.py:135-158](), [dopamine/discrete_domains/run_experiment.py:61-132](), [dopamine/discrete_domains/run_experiment.py:714-739]()

## 7. Common Use Cases and Patterns

### 7.1 Standard Reinforcement Learning Experiments

For standard RL experiments with alternating training and evaluation:

```python
# Use the default Runner with continuous train and eval
runner = create_runner(base_dir, schedule='continuous_train_and_eval')
runner.run_experiment()
```

### 7.2 Training-Only Experiments

For experiments focused only on training:

```python
# Use the TrainRunner for training without evaluation
runner = create_runner(base_dir, schedule='continuous_train')
runner.run_experiment()
```

### 7.3 Data-Efficient RL Research

For data-efficient RL research with the Atari 100k benchmark:

```python
# Use the DataEfficientAtariRunner
runner = DataEfficientAtariRunner(
    base_dir=base_dir,
    create_agent_fn=create_agent_fn,
    game_name='Pong',
    num_eval_episodes=100
)
runner.run_experiment()
```

Sources: [dopamine/discrete_domains/run_experiment.py:135-158](), [dopamine/labs/atari_100k/atari_100k_runner.py:53-105]()

---

# Page: Configuration with Gin

# Configuration with Gin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/logger.py](dopamine/discrete_domains/logger.py)
- [dopamine/jax/agents/dqn/__init__.py](dopamine/jax/agents/dqn/__init__.py)
- [dopamine/jax/agents/dqn/configs/dqn.gin](dopamine/jax/agents/dqn/configs/dqn.gin)
- [dopamine/jax/agents/dqn/configs/dqn_acrobot.gin](dopamine/jax/agents/dqn/configs/dqn_acrobot.gin)
- [dopamine/jax/agents/dqn/configs/dqn_cartpole.gin](dopamine/jax/agents/dqn/configs/dqn_cartpole.gin)
- [dopamine/jax/agents/implicit_quantile/__init__.py](dopamine/jax/agents/implicit_quantile/__init__.py)
- [dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin](dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin)
- [dopamine/utils/test_utils.py](dopamine/utils/test_utils.py)
- [tests/dopamine/atari_init_test.py](tests/dopamine/atari_init_test.py)
- [tests/dopamine/discrete_domains/run_experiment_test.py](tests/dopamine/discrete_domains/run_experiment_test.py)
- [tests/dopamine/tests/gin_config_test.py](tests/dopamine/tests/gin_config_test.py)
- [tests/dopamine/tests/integration_test.py](tests/dopamine/tests/integration_test.py)

</details>



This document provides a comprehensive overview of how the Dopamine reinforcement learning framework uses Gin for configuration. Gin is a lightweight dependency injection framework that allows for flexible configuration of experiments without modifying code. In Dopamine, Gin is used to configure agents, environments, replay buffers, and experiment runners.

For information about the Runner system that executes experiments, see [Runner System](#4.1). For details on how experiment results are saved, see [Checkpointing and Logging](#4.3).

## 1. Introduction to Gin Configuration

Gin allows Dopamine to separate the implementation of reinforcement learning algorithms from their configuration, making it easy to change hyperparameters and experiment settings. This separation enables:

1. **Reproducibility**: Experiments can be replicated precisely by using the same Gin configuration files
2. **Flexibility**: Parameters can be modified without changing any code
3. **Simplified experimentation**: New parameter combinations can be tested without recompiling

```mermaid
graph TD
    subgraph "Dopamine Configuration System"
        GinFiles[".gin Files"] --> GinConfigLoader["load_gin_configs()"]
        GinBindings["Command-line bindings"] --> GinConfigLoader
        
        GinConfigLoader --> GinRegistry["Gin Registry"]
        
        GinRegistry --> AgentConfig["Agent Configuration"]
        GinRegistry --> EnvConfig["Environment Configuration"]
        GinRegistry --> RunnerConfig["Runner Configuration"]
        GinRegistry --> BufferConfig["Replay Buffer Configuration"]
    end
    
    subgraph "Dopamine Execution"
        RunnerConfig --> Runner["Runner.run_experiment()"]
        AgentConfig --> Agent["Agent Classes"]
        EnvConfig --> Environment["Environment Classes"]
        BufferConfig --> ReplayBuffer["Replay Buffer Classes"]
        
        Runner --> Agent
        Runner --> Environment
        Agent --> ReplayBuffer
    end
```

Sources: [tests/dopamine/tests/gin_config_test.py:15-29](), [tests/dopamine/discrete_domains/run_experiment_test.py:105-115]()

## 2. The Gin Configuration System

Gin works by binding configuration parameters to classes, functions, and constants. In Dopamine, many components are made configurable through the `@gin.configurable` decorator, which allows their parameters to be set via Gin configuration files.

### 2.1 How Gin is Integrated in Dopamine

Key components made configurable with Gin include:

- Agent classes (e.g., `JaxDQNAgent`, `JaxRainbowAgent`, `JaxImplicitQuantileAgent`)
- Environment creation functions (e.g., `create_atari_environment`, `create_gym_environment`)
- Experiment runners (e.g., `Runner`, `TrainRunner`)
- Replay buffers (e.g., `ReplayBuffer`)
- Logger (e.g., `Logger`)

```mermaid
flowchart LR
    subgraph "Gin Config Files"
        DQNConfig["dqn.gin"]
        RainbowConfig["rainbow.gin"]
        IQNConfig["implicit_quantile.gin"] 
        EnvConfig["environment configs"]
    end
    
    subgraph "Dopamine Objects with @gin.configurable"
        JaxDQNAgent["@JaxDQNAgent"]
        JaxRainbowAgent["@JaxRainbowAgent"]
        JaxIQNAgent["@JaxImplicitQuantileAgent"]
        Runner["@Runner"]
        CreateEnv["@create_atari_environment"]
        ReplayBuffer["@ReplayBuffer"]
    end
    
    DQNConfig --> JaxDQNAgent
    RainbowConfig --> JaxRainbowAgent
    IQNConfig --> JaxIQNAgent
    EnvConfig --> CreateEnv
    DQNConfig --> Runner
    DQNConfig --> ReplayBuffer
    RainbowConfig --> Runner
    RainbowConfig --> ReplayBuffer
```

Sources: [tests/dopamine/tests/gin_config_test.py:49-60](), [dopamine/discrete_domains/logger.py:29-31]()

## 3. Loading Gin Configurations

Dopamine loads Gin configurations through the `load_gin_configs` function in the `run_experiment` module. This function takes two parameters:
- `gin_files`: A list of paths to .gin configuration files
- `gin_bindings`: A list of Gin parameter bindings in string format

### 3.1 Configuration Loading Process

```mermaid
sequenceDiagram
    participant Main as "Main Program"
    participant LoadConfig as "load_gin_configs()"
    participant GinParser as "gin.parse_config_files_and_bindings()"
    participant Runner as "Runner Creation"
    participant Agent as "Agent Creation"
    
    Main->>LoadConfig: Call with gin_files and gin_bindings
    LoadConfig->>GinParser: Parse files and bindings
    GinParser-->>LoadConfig: Configuration registered
    LoadConfig-->>Main: Configuration loaded
    Main->>Runner: Create Runner
    Runner->>Agent: Create Agent with specified configuration
```

Here's an example of loading Gin configurations from the code:

```python
# Example of loading Gin configurations
gin_files = ['dopamine/jax/agents/dqn/configs/dqn.gin']
gin_bindings = [
    'ReplayBuffer.max_capacity = 100',
    "create_agent.agent_name = 'jax_dqn'",
]
run_experiment.load_gin_configs(gin_files, gin_bindings)
```

Sources: [tests/dopamine/tests/gin_config_test.py:53-58](), [tests/dopamine/discrete_domains/run_experiment_test.py:105-115]()

## 4. Configuring Dopamine Components

### 4.1 Configuring Agents

Agent parameters are configured through Gin by binding values to their class properties. The tests verify that these parameters are correctly set:

```mermaid
graph TD
    subgraph "Agent Configuration Parameters"
        Gamma["gamma (discount factor)"]
        UpdateHorizon["update_horizon (n-step returns)"]
        MinReplayHistory["min_replay_history (warmup steps)"]
        UpdatePeriod["update_period (training frequency)"]
        TargetUpdatePeriod["target_update_period (target network sync)"]
        EpsilonTrain["epsilon_train (exploration rate during training)"]
        EpsilonEval["epsilon_eval (exploration rate during evaluation)"]
        EpsilonDecay["epsilon_decay_period (exploration decay schedule)"]
        Optimizer["optimizer (optimization algorithm)"]
        LearningRate["learning_rate (for optimizer)"]
    end
    
    DQNGin["dqn.gin"] --> Gamma
    DQNGin --> UpdateHorizon
    DQNGin --> MinReplayHistory
    DQNGin --> UpdatePeriod
    DQNGin --> TargetUpdatePeriod
    DQNGin --> EpsilonTrain
    DQNGin --> EpsilonEval
    DQNGin --> EpsilonDecay
    DQNGin --> Optimizer
    DQNGin --> LearningRate
```

For example, the default DQN configuration sets these parameters:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| gamma | 0.99 | Discount factor for future rewards |
| update_horizon | 1 | Number of steps for n-step returns |
| min_replay_history | 20,000 | Steps before training begins |
| update_period | 4 | Steps between network updates |
| target_update_period | 8,000 | Steps between target network updates |
| epsilon_train | 0.01 | Exploration rate during training |
| epsilon_eval | 0.001 | Exploration rate during evaluation |
| epsilon_decay_period | 250,000 | Steps to decay epsilon from 1.0 to epsilon_train |

Sources: [tests/dopamine/tests/gin_config_test.py:174-192](), [dopamine/jax/agents/dqn/configs/dqn.gin:9-23]()

### 4.2 Configuring Environments

Environments are configured through their creation functions:

```mermaid
graph LR
    subgraph "Environment Creation Functions"
        AtariEnv["create_atari_environment"]
        GymEnv["create_gym_environment"]
    end
    
    subgraph "Environment Parameters"
        GameName["game_name (e.g., 'Pong')"]
        StickyActions["sticky_actions (true/false)"]
        EnvName["environment_name (e.g., 'CartPole')"]
        Version["version (e.g., 'v0')"]
    end
    
    AtariEnv --> GameName
    AtariEnv --> StickyActions
    GymEnv --> EnvName
    GymEnv --> Version
```

For example, configuring the Atari environment in a .gin file:

```
# Atari environment configuration
atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
```

Sources: [dopamine/jax/agents/dqn/configs/dqn.gin:25-27](), [dopamine/jax/agents/dqn/configs/dqn_cartpole.gin:27-28]()

### 4.3 Configuring Replay Buffers

Replay buffers are essential components in off-policy reinforcement learning algorithms and are also configurable through Gin:

```
# Replay buffer configuration
ReplayBuffer.max_capacity = 1_000_000
ReplayBuffer.batch_size = 32
```

Sources: [dopamine/jax/agents/dqn/configs/dqn.gin:36-37](), [tests/dopamine/tests/gin_config_test.py:277-287]()

### 4.4 Configuring Experiment Runners

Experiment runners control the overall training and evaluation loop and can be configured with parameters like:

```
# Runner configuration
Runner.num_iterations = 200
Runner.training_steps = 250_000  # agent steps
Runner.evaluation_steps = 125_000  # agent steps
Runner.max_steps_per_episode = 27_000  # agent steps
```

Sources: [dopamine/jax/agents/dqn/configs/dqn.gin:31-34](), [tests/dopamine/discrete_domains/run_experiment_test.py:173-182]()

## 5. Overriding Default Configurations

One of the most powerful features of Gin is the ability to override configuration parameters without modifying the configuration files. This is done through Gin bindings, which can be provided as command-line arguments.

### 5.1 Using Gin Bindings

Gin bindings are strings in the format `'ConfigurableClass.parameter = value'` or `'parameter = value'`:

```python
# Example of overriding configurations with Gin bindings
gin_bindings = [
    'Runner.log_every_n = 1729',
    'ReplayBuffer.max_capacity = 100',  # Override to prevent OOM
    "create_agent.agent_name = 'jax_dqn'",
]
```

Sources: [tests/dopamine/tests/gin_config_test.py:69-78](), [tests/dopamine/discrete_domains/run_experiment_test.py:105-115]()

### 5.2 Overriding Runner Parameters

The test files show examples of overriding Runner parameters:

```python
# Overriding Runner parameters
gin_bindings = [
    'TrainRunner.base_dir = "/path/to/base_dir"',
    'Runner.log_every_n = 1729',
]
```

This allows for easy customization of experiment parameters without modifying the configuration files.

Sources: [tests/dopamine/tests/gin_config_test.py:69-78](), [tests/dopamine/integration_test.py:47-57]()

## 6. Example Configuration Files

Dopamine includes several example Gin configuration files for different agents and environments. Here are some examples:

### 6.1 DQN Configuration for Atari

This configuration file sets up a DQN agent for Atari environments:

```
# File: dopamine/jax/agents/dqn/configs/dqn.gin
JaxDQNAgent.gamma = 0.99
JaxDQNAgent.update_horizon = 1
JaxDQNAgent.min_replay_history = 20_000
JaxDQNAgent.update_period = 4
JaxDQNAgent.target_update_period = 8_000
JaxDQNAgent.epsilon_train = 0.01
JaxDQNAgent.epsilon_eval = 0.001
JaxDQNAgent.epsilon_decay_period = 250_000
JaxDQNAgent.optimizer = 'adam'
create_optimizer.learning_rate = 6.25e-5
create_optimizer.eps = 1.5e-4

atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
create_runner.schedule = 'continuous_train'
create_agent.agent_name = 'jax_dqn'
create_agent.debug_mode = True
Runner.num_iterations = 200
Runner.training_steps = 250_000
Runner.evaluation_steps = 125_000
Runner.max_steps_per_episode = 27_000

ReplayBuffer.max_capacity = 1_000_000
ReplayBuffer.batch_size = 32
```

Sources: [dopamine/jax/agents/dqn/configs/dqn.gin:1-38]()

### 6.2 DQN Configuration for CartPole

This configuration file sets up a DQN agent for the CartPole environment:

```
# File: dopamine/jax/agents/dqn/configs/dqn_cartpole.gin
JaxDQNAgent.observation_shape = %gym_lib.CARTPOLE_OBSERVATION_SHAPE
JaxDQNAgent.observation_dtype = %jax_networks.CARTPOLE_OBSERVATION_DTYPE
JaxDQNAgent.stack_size = %gym_lib.CARTPOLE_STACK_SIZE
JaxDQNAgent.network = @networks.ClassicControlDQNNetwork
JaxDQNAgent.gamma = 0.99
JaxDQNAgent.update_horizon = 1
JaxDQNAgent.min_replay_history = 500
JaxDQNAgent.update_period = 4
JaxDQNAgent.target_update_period = 100
JaxDQNAgent.epsilon_fn = @dqn_agent.identity_epsilon
JaxDQNAgent.optimizer = 'adam'
create_optimizer.learning_rate = 0.001
create_optimizer.eps = 3.125e-4

ClassicControlDQNNetwork.min_vals = %jax_networks.CARTPOLE_MIN_VALS
ClassicControlDQNNetwork.max_vals = %jax_networks.CARTPOLE_MAX_VALS

create_gym_environment.environment_name = 'CartPole'
create_gym_environment.version = 'v0'
create_runner.schedule = 'continuous_train'
create_agent.agent_name = 'jax_dqn'
create_agent.debug_mode = True
TrainRunner.create_environment_fn = @gym_lib.create_gym_environment
Runner.num_iterations = 100
Runner.training_steps = 1_000
Runner.evaluation_steps = 1_000
Runner.max_steps_per_episode = 200

ReplayBuffer.max_capacity = 50_000
ReplayBuffer.batch_size = 128
```

Sources: [dopamine/jax/agents/dqn/configs/dqn_cartpole.gin:1-40]()

### 6.3 Implicit Quantile Configuration

This configuration file sets up an Implicit Quantile agent for Atari environments:

```
# File: dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin
JaxImplicitQuantileAgent.kappa = 1.0
JaxImplicitQuantileAgent.num_tau_samples = 64
JaxImplicitQuantileAgent.num_tau_prime_samples = 64
JaxImplicitQuantileAgent.num_quantile_samples = 32
JaxImplicitQuantileAgent.gamma = 0.99
JaxImplicitQuantileAgent.update_horizon = 3
JaxImplicitQuantileAgent.min_replay_history = 20_000
JaxImplicitQuantileAgent.update_period = 4
JaxImplicitQuantileAgent.target_update_period = 8_000
JaxImplicitQuantileAgent.epsilon_train = 0.01
JaxImplicitQuantileAgent.epsilon_eval = 0.001
JaxImplicitQuantileAgent.epsilon_decay_period = 250_000
JaxImplicitQuantileAgent.optimizer = 'adam'
create_optimizer.learning_rate = 0.00005
create_optimizer.eps = 0.0003125

atari_lib.create_atari_environment.game_name = 'Pong'
atari_lib.create_atari_environment.sticky_actions = True
create_runner.schedule = 'continuous_train'
create_agent.agent_name = 'jax_implicit_quantile'
create_agent.debug_mode = True
Runner.num_iterations = 200
Runner.training_steps = 250_000
Runner.evaluation_steps = 125_000
Runner.max_steps_per_episode = 27_000

ReplayBuffer.max_capacity = 1_000_000
ReplayBuffer.batch_size = 32
```

Sources: [dopamine/jax/agents/implicit_quantile/configs/implicit_quantile.gin:1-37]()

## 7. Configuration Flow in Dopamine

The following diagram illustrates how Gin configuration integrates with the overall experiment flow in Dopamine:

```mermaid
sequenceDiagram
    participant User
    participant Train as "train.py"
    participant GinLoader as "load_gin_configs()"
    participant RunnerCreator as "create_runner()"
    participant AgentCreator as "create_agent()"
    participant EnvCreator as "create_environment()"
    participant Runner as "Runner.run_experiment()"
    participant Agent as "Agent"
    
    User->>Train: Execute with gin_files and gin_bindings
    Train->>GinLoader: Load configuration
    GinLoader-->>Train: Configuration loaded
    Train->>RunnerCreator: Create runner with base_dir
    RunnerCreator->>AgentCreator: Create agent function
    RunnerCreator->>EnvCreator: Create environment function
    RunnerCreator-->>Train: Runner created
    Train->>Runner: Call run_experiment()
    Runner->>EnvCreator: Create environment
    Runner->>AgentCreator: Create agent
    AgentCreator-->>Runner: Agent created with Gin config
    Runner->>Agent: Training and evaluation
    Runner-->>Train: Experiment complete
```

Sources: [tests/dopamine/integration_test.py:88-95](), [tests/dopamine/discrete_domains/run_experiment_test.py:525-571]()

## 8. Best Practices

### 8.1 Configuration Organization

1. **Separate core algorithm parameters from environment parameters**: 
   Keep agent-specific parameters separate from environment-specific parameters in your configuration files.

2. **Use modular configuration files**:
   Break down configurations into logical units (e.g., agent, environment, runner).

### 8.2 Parameter Tuning

1. **Override only what you need**:
   When experimenting, only override the parameters you want to change, keeping the rest at their default values.

2. **Document parameter meanings**:
   Add comments to your Gin files explaining what each parameter does.

### 8.3 Testing Configurations

1. **Verify configuration loading**:
   Use the testing patterns in the codebase to verify that your configurations load correctly.

2. **Check parameter values**:
   Verify that the parameters are set correctly by examining the created objects.

Sources: [tests/dopamine/tests/gin_config_test.py:174-192](), [tests/dopamine/tests/gin_config_test.py:217-239]()

## 9. Conclusion

Gin configuration provides a powerful and flexible way to set up and run experiments in Dopamine. By separating configuration from implementation, it enables researchers to experiment with different hyperparameters and settings without modifying the codebase. This promotes reproducibility and makes it easier to share and compare experiment configurations.

Understanding how Gin works in Dopamine is essential for effectively using the framework and conducting reinforcement learning research with it.

Sources: [tests/dopamine/discrete_domains/run_experiment_test.py:105-115](), [tests/dopamine/tests/gin_config_test.py:15-29]()

---

# Page: Checkpointing and Logging

# Checkpointing and Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/discrete_domains/checkpointer.py](dopamine/discrete_domains/checkpointer.py)
- [dopamine/discrete_domains/train.py](dopamine/discrete_domains/train.py)
- [dopamine/metrics/collector.py](dopamine/metrics/collector.py)
- [dopamine/metrics/console_collector.py](dopamine/metrics/console_collector.py)
- [dopamine/metrics/pickle_collector.py](dopamine/metrics/pickle_collector.py)
- [dopamine/metrics/statistics_instance.py](dopamine/metrics/statistics_instance.py)
- [dopamine/metrics/tensorboard_collector.py](dopamine/metrics/tensorboard_collector.py)
- [tests/dopamine/discrete_domains/checkpointer_test.py](tests/dopamine/discrete_domains/checkpointer_test.py)
- [tests/dopamine/discrete_domains/logger_test.py](tests/dopamine/discrete_domains/logger_test.py)
- [tests/dopamine/metrics/console_collector_test.py](tests/dopamine/metrics/console_collector_test.py)
- [tests/dopamine/metrics/pickle_collector_test.py](tests/dopamine/metrics/pickle_collector_test.py)
- [tests/dopamine/metrics/tensorboard_collector_test.py](tests/dopamine/metrics/tensorboard_collector_test.py)
- [tests/dopamine/tests/train_runner_integration_test.py](tests/dopamine/tests/train_runner_integration_test.py)
- [tests/dopamine/utils/agent_visualizer_test.py](tests/dopamine/utils/agent_visualizer_test.py)

</details>



This page documents Dopamine's checkpointing and logging systems, which are essential components for saving experiment state and tracking metrics during reinforcement learning training. For information about how to configure and run experiments, see [Runner System](#4.1) and [Configuration with Gin](#4.2). For details on replay memory, see [Replay Memory System](#4.4).

## Overview

Dopamine provides two main subsystems for preserving training state and recording performance:

1. **Checkpointing System**: Saves and restores agent state, enabling experiment resumption and reproducibility
2. **Logging System**: Records training statistics and performance metrics in various formats

Together, these systems enable reproducible experiments, easy debugging, and comprehensive analysis of agent performance.

### System Architecture

```mermaid
graph TD
    subgraph "Experiment Execution"
        Runner["Runner"]
        TrainingLoop["Training Loop"]
        EvaluationLoop["Evaluation Loop"]
    end
    
    subgraph "Checkpointing System"
        Checkpointer["Checkpointer"]
        CheckpointFiles["Checkpoint Files"]
        SentinelFiles["Sentinel Files"]
    end
    
    subgraph "Logging System"
        StatisticsInstance["StatisticsInstance"]
        Collectors["Collectors"]
        ConsoleCollector["ConsoleCollector"]
        TensorboardCollector["TensorboardCollector"]
        PickleCollector["PickleCollector"]
    end
    
    Runner --> TrainingLoop
    Runner --> EvaluationLoop
    TrainingLoop --> Checkpointer
    TrainingLoop --> StatisticsInstance
    EvaluationLoop --> StatisticsInstance
    Checkpointer --> CheckpointFiles
    Checkpointer --> SentinelFiles
    StatisticsInstance --> Collectors
    Collectors --> ConsoleCollector
    Collectors --> TensorboardCollector
    Collectors --> PickleCollector
```

Sources:
- [dopamine/discrete_domains/checkpointer.py:15-43]()
- [dopamine/metrics/collector.py:15-28]()
- [dopamine/metrics/statistics_instance.py:15-28]()

## Checkpointing System

The Checkpointing system allows Dopamine agents to save their state at regular intervals and load from previous checkpoints. This enables experiment resumption, reproducibility, and comparisons between different iterations of training.

### Checkpointer Class

The core component is the `Checkpointer` class, which provides mechanisms to:
- Save agent state at specified intervals
- Load agent state from a previous checkpoint
- Clean up old checkpoints to manage disk space

```mermaid
classDiagram
    class Checkpointer {
        +__init__(base_directory, checkpoint_file_prefix, sentinel_file_identifier, checkpoint_frequency, checkpoint_duration, keep_every)
        +save_checkpoint(iteration_number, data)
        +load_checkpoint(iteration_number)
        -_clean_up_old_checkpoints(iteration_number)
        -_generate_filename(file_prefix, iteration_number)
        -_save_data_to_file(data, filename)
        -_load_data_from_file(filename)
    }
```

Sources:
- [dopamine/discrete_domains/checkpointer.py:94-221]()

### Configuration Options

The `Checkpointer` class is configurable with Gin, allowing customization of:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `base_directory` | Directory where checkpoints are saved | (Required) |
| `checkpoint_file_prefix` | Prefix for checkpoint files | `'ckpt'` |
| `sentinel_file_identifier` | Prefix for sentinel files | `'checkpoint'` |
| `checkpoint_frequency` | How often to save checkpoints (iterations) | `1` |
| `checkpoint_duration` | How many checkpoints to keep | `4` |
| `keep_every` | Keep checkpoints divisible by this value | `None` |

Sources:
- [dopamine/discrete_domains/checkpointer.py:98-117]()

### Checkpoint File Structure

The Checkpointer creates two types of files for each checkpoint:
1. **Checkpoint files** (`ckpt.{iteration_number}`): Contains the pickled agent state
2. **Sentinel files** (`sentinel_checkpoint_complete.{iteration_number}`): Indicates a successful checkpoint

```mermaid
graph TD
    subgraph "Checkpoint Directory Structure"
        BaseDir["base_directory/"]
        CheckpointFiles["Checkpoint Files (ckpt.#)"]
        SentinelFiles["Sentinel Files (sentinel_checkpoint_complete.#)"]
        
        BaseDir --> CheckpointFiles
        BaseDir --> SentinelFiles
        
        CheckpointFiles --> CP6["ckpt.6"]
        CheckpointFiles --> CP7["ckpt.7"]
        CheckpointFiles --> CP8["ckpt.8"]
        CheckpointFiles --> CP9["ckpt.9"]
        
        SentinelFiles --> SP6["sentinel_checkpoint_complete.6"]
        SentinelFiles --> SP7["sentinel_checkpoint_complete.7"]
        SentinelFiles --> SP8["sentinel_checkpoint_complete.8"]
        SentinelFiles --> SP9["sentinel_checkpoint_complete.9"]
    end
```

The sentinel files serve as markers that a checkpoint was successfully completed, which helps detect incomplete or corrupted checkpoints.

Sources:
- [dopamine/discrete_domains/checkpointer.py:15-43]()
- [tests/dopamine/discrete_domains/checkpointer_test.py:106-125]()

### Checkpoint Lifecycle

```mermaid
sequenceDiagram
    participant Runner
    participant Checkpointer
    participant FileSystem
    
    Runner->>Checkpointer: save_checkpoint(iteration, data)
    alt iteration % checkpoint_frequency == 0
        Checkpointer->>FileSystem: Save data to checkpoint file
        Checkpointer->>FileSystem: Create sentinel file
        Checkpointer->>Checkpointer: _clean_up_old_checkpoints()
        Checkpointer->>FileSystem: Remove stale checkpoint files
    end
    
    Runner->>Checkpointer: load_checkpoint(iteration)
    Checkpointer->>FileSystem: Check if file exists
    FileSystem->>Checkpointer: Return file status
    alt File exists
        Checkpointer->>FileSystem: Load checkpoint data
        FileSystem->>Checkpointer: Return data
        Checkpointer->>Runner: Return unpickled data
    else File doesn't exist
        Checkpointer->>Runner: Return None
    end
```

Sources:
- [dopamine/discrete_domains/checkpointer.py:149-171]()
- [dopamine/discrete_domains/checkpointer.py:208-221]()

### Managing Checkpoint Files

The `_clean_up_old_checkpoints` method automatically removes older checkpoint files based on the `checkpoint_duration` and `checkpoint_frequency` parameters. This prevents excessive disk space usage while preserving recent checkpoints.

The `keep_every` parameter allows preserving checkpoints at specific intervals for long-term comparison, regardless of the cleaning policy.

Sources:
- [dopamine/discrete_domains/checkpointer.py:172-200]()
- [tests/dopamine/discrete_domains/checkpointer_test.py:158-225]()

## Logging System

Dopamine's logging system collects and stores performance metrics and statistics during training. It uses a collector architecture to support multiple output formats simultaneously.

### Statistics and Collectors

The core components of the logging system are:

1. **StatisticsInstance**: A data class that holds metric information (name, value, step)
2. **Collector**: Base class for all logging collectors
3. **Specialized Collectors**: Implementations targeting different output formats

```mermaid
classDiagram
    class StatisticsInstance {
        +name: str
        +value: Any
        +step: int
        +type: str
    }
    
    class Collector {
        <<abstract>>
        +__init__(base_dir, extra_supported_types)
        +get_name()* : str
        +check_type(data_type) : bool
        +write(statistics)* : None
        +flush() : None
        +close() : None
    }
    
    class ConsoleCollector {
        +__init__(base_dir, save_to_file)
        +get_name() : str
        +write(statistics) : None
        +close() : None
    }
    
    class TensorboardCollector {
        +__init__(base_dir)
        +get_name() : str
        +write(statistics) : None
        +flush() : None
    }
    
    class PickleCollector {
        +__init__(base_dir)
        +get_name() : str
        +write(statistics) : None
        +flush() : None
    }
    
    Collector <|-- ConsoleCollector
    Collector <|-- TensorboardCollector
    Collector <|-- PickleCollector
```

Sources:
- [dopamine/metrics/statistics_instance.py:15-28]()
- [dopamine/metrics/collector.py:15-74]()
- [dopamine/metrics/console_collector.py:15-59]()
- [dopamine/metrics/tensorboard_collector.py:15-48]()
- [dopamine/metrics/pickle_collector.py:15-58]()

### Available Collectors

Dopamine provides three main collectors:

1. **ConsoleCollector**: Outputs statistics to the console and optionally to a log file
2. **TensorboardCollector**: Records metrics for visualization in TensorBoard
3. **PickleCollector**: Stores metrics in pickle files for offline analysis

Each collector handles a specific output format and can be configured independently.

Sources:
- [dopamine/metrics/console_collector.py:15-59]()
- [dopamine/metrics/tensorboard_collector.py:15-48]()
- [dopamine/metrics/pickle_collector.py:15-58]()

### Data Flow in the Logging System

```mermaid
graph TD
    subgraph "Agent/Runner"
        Metrics["Training/Evaluation Metrics"]
    end
    
    subgraph "Logging System"
        StatInstance["StatisticsInstance Objects"]
        Dispatcher["Collector Dispatcher"]
    end
    
    subgraph "Output Formats"
        Console["Console Output"]
        TensorBoard["TensorBoard Files"]
        Pickle["Pickle Files"]
    end
    
    Metrics --> StatInstance
    StatInstance --> Dispatcher
    Dispatcher --> ConsoleCol["ConsoleCollector"]
    Dispatcher --> TBCol["TensorboardCollector"]
    Dispatcher --> PickleCol["PickleCollector"]
    
    ConsoleCol --> Console
    TBCol --> TensorBoard
    PickleCol --> Pickle
```

Sources:
- [dopamine/metrics/collector.py:15-74]()
- [tests/dopamine/metrics/console_collector_test.py:27-112]()
- [tests/dopamine/metrics/tensorboard_collector_test.py:26-100]()
- [tests/dopamine/metrics/pickle_collector_test.py:27-93]()

## Integration with Experiment Runners

Checkpointing and logging are integrated into Dopamine's experiment runners, which manage the complete training lifecycle.

```mermaid
sequenceDiagram
    participant main as "Main Entry Point"
    participant runner as "Runner"
    participant agent as "Agent"
    participant checkpointer as "Checkpointer"
    participant collectors as "Collectors"
    
    main->>runner: create_runner(base_dir)
    main->>runner: run_experiment()
    
    loop for iteration in num_iterations
        runner->>agent: begin_episode()
        loop for step in training_steps
            runner->>agent: step(observation, reward)
            agent->>runner: Return action
        end
        
        runner->>collectors: Report training statistics
        
        runner->>agent: begin_episode() (evaluation mode)
        loop for step in evaluation_steps
            runner->>agent: step(observation, reward)
            agent->>runner: Return action
        end
        
        runner->>collectors: Report evaluation statistics
        
        alt iteration % checkpoint_frequency == 0
            runner->>checkpointer: save_checkpoint(iteration, bundle_data)
        end
        
        collectors->>collectors: flush()
    end
```

When an experiment starts, the runner:
1. Creates a Checkpointer instance
2. Sets up Collectors for logging
3. Attempts to load the latest checkpoint (if resuming)
4. Executes the training and evaluation loop
5. Periodically saves checkpoints and logs statistics

Sources:
- [dopamine/discrete_domains/train.py:15-69]()
- [tests/dopamine/tests/train_runner_integration_test.py:29-78]()

## Best Practices

### Checkpointing

1. **Set appropriate checkpoint frequency**: For shorter experiments, save more frequently; for longer experiments, save less frequently to conserve disk space
2. **Use `keep_every` for long-term analysis**: Set `keep_every` to preserve milestone checkpoints (e.g., every 100 iterations)
3. **Backup critical checkpoints**: The automatic cleanup will remove older checkpoints based on settings

### Logging

1. **Use multiple collectors**: Combine console, TensorBoard, and pickle logging for comprehensive tracking
2. **Set appropriate logging intervals**: Balance detail against performance overhead
3. **Review TensorBoard logs during training**: This allows early detection of training issues

Sources:
- [dopamine/discrete_domains/checkpointer.py:15-43]()
- [tests/dopamine/discrete_domains/logger_test.py:96-117]()

## Utility Functions

The checkpointing system includes a utility function `get_latest_checkpoint_number` to identify the most recent valid checkpoint when resuming training:

```python
latest_checkpoint = checkpointer.get_latest_checkpoint_number(base_directory)
if latest_checkpoint >= 0:
    # Load from checkpoint
    checkpoint_data = checkpointer.load_checkpoint(latest_checkpoint)
```

This function scans the sentinel files to ensure it only loads from complete, valid checkpoints.

Sources:
- [dopamine/discrete_domains/checkpointer.py:58-91]()
- [tests/dopamine/discrete_domains/checkpointer_test.py:77-104]()

---

# Page: Replay Memory System

# Replay Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/jax/agents/dqn/dqn_agent.py](dopamine/jax/agents/dqn/dqn_agent.py)
- [dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py](dopamine/jax/agents/implicit_quantile/implicit_quantile_agent.py)
- [dopamine/jax/agents/quantile/quantile_agent.py](dopamine/jax/agents/quantile/quantile_agent.py)
- [dopamine/jax/agents/rainbow/rainbow_agent.py](dopamine/jax/agents/rainbow/rainbow_agent.py)
- [dopamine/jax/networks.py](dopamine/jax/networks.py)
- [dopamine/jax/replay_memory/accumulator.py](dopamine/jax/replay_memory/accumulator.py)
- [dopamine/jax/replay_memory/elements.py](dopamine/jax/replay_memory/elements.py)
- [dopamine/jax/replay_memory/replay_buffer.py](dopamine/jax/replay_memory/replay_buffer.py)
- [dopamine/jax/replay_memory/samplers.py](dopamine/jax/replay_memory/samplers.py)
- [dopamine/jax/replay_memory/sum_tree.py](dopamine/jax/replay_memory/sum_tree.py)
- [dopamine/labs/atari_100k/configs/SPR.gin](dopamine/labs/atari_100k/configs/SPR.gin)
- [dopamine/labs/atari_100k/normalization_utils.py](dopamine/labs/atari_100k/normalization_utils.py)
- [dopamine/labs/atari_100k/replay_memory/deterministic_sum_tree.py](dopamine/labs/atari_100k/replay_memory/deterministic_sum_tree.py)
- [dopamine/labs/atari_100k/replay_memory/subsequence_replay_buffer.py](dopamine/labs/atari_100k/replay_memory/subsequence_replay_buffer.py)
- [dopamine/labs/atari_100k/spr_agent.py](dopamine/labs/atari_100k/spr_agent.py)
- [dopamine/labs/atari_100k/spr_networks.py](dopamine/labs/atari_100k/spr_networks.py)
- [dopamine/labs/moes/architectures/networks.py](dopamine/labs/moes/architectures/networks.py)
- [dopamine/labs/moes/architectures/routers.py](dopamine/labs/moes/architectures/routers.py)
- [dopamine/labs/moes/architectures/types.py](dopamine/labs/moes/architectures/types.py)
- [tests/dopamine/jax/agents/dqn/dqn_agent_test.py](tests/dopamine/jax/agents/dqn/dqn_agent_test.py)
- [tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py](tests/dopamine/jax/agents/implicit_quantile/implicit_quantile_agent_test.py)
- [tests/dopamine/jax/agents/quantile/quantile_agent_test.py](tests/dopamine/jax/agents/quantile/quantile_agent_test.py)
- [tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py](tests/dopamine/jax/agents/rainbow/rainbow_agent_test.py)

</details>



This document describes Dopamine's replay memory system, a crucial component of modern reinforcement learning algorithms that stores and samples experiences for agent training. The replay memory enables various sampling strategies and preprocessing operations for effective learning from past experiences.

For information about the experiment runners that use these replay systems, see [Runner System](#4.1). For details on checkpointing and logging, see [Checkpointing and Logging](#4.3).

## 1. Overview and Architecture

The replay memory system in Dopamine provides a set of components to store, process, and sample transitions experienced by reinforcement learning agents. It supports both uniform and prioritized sampling strategies, as well as features like n-step returns and state stacking.

```mermaid
flowchart TD
    A["Agent"] -->|"store transition"| B["TransitionAccumulator"]
    B -->|"processed transitions"| C["ReplayBuffer"]
    C -->|"sample batch"| D["SamplingDistribution"]
    D -->|"sample indices"| C
    C -->|"transitions for training"| A
    
    subgraph "Sampling Distributions"
        E["UniformSamplingDistribution"]
        F["PrioritizedSamplingDistribution"]:::prioritized
        F -->|"uses"| G["SumTree"]
    end
    
    D --- E
    D --- F
    
    classDef prioritized stroke-dasharray: 5 5;
```

**Components of the Replay Memory System:**

1. **TransitionAccumulator**: Processes raw transitions to prepare them for storage
2. **ReplayBuffer**: Main storage class that manages transitions
3. **SamplingDistribution**: Interface for different sampling strategies
4. **SumTree**: Efficient data structure for prioritized sampling

Sources: [dopamine/jax/replay_memory/replay_buffer.py:38-53](). [dopamine/jax/replay_memory/accumulator.py:32-41](). [dopamine/jax/replay_memory/samplers.py:38-64]().

## 2. Transition Elements and Storage

At the core of the replay system are the data structures that represent transitions in the environment.

### 2.1 Transition Types

```mermaid
classDiagram
    class TransitionElement {
        +observation
        +action
        +reward
        +is_terminal
        +episode_end
    }
    
    class ReplayElement {
        +state
        +action
        +reward
        +next_state
        +is_terminal
        +episode_end
        +pack()
        +unpack()
        +is_compressed
    }
    
    TransitionElement --> ReplayElement: processed by accumulator
```

The replay memory system works with two key data types:

1. **TransitionElement**: A raw transition as experienced by the agent, containing:
   - `observation`: The current observation from the environment
   - `action`: The action taken by the agent
   - `reward`: The reward received
   - `is_terminal`: Whether this state is terminal
   - `episode_end`: Whether this is the end of an episode (can differ from terminal)

2. **ReplayElement**: A processed transition ready for storage and sampling, containing:
   - Stacked states (current and next)
   - Action, reward, terminal flags
   - Support for compression/decompression

Sources: [dopamine/jax/replay_memory/elements.py:28-34](), [dopamine/jax/replay_memory/elements.py:97-139]().

### 2.2 TransitionAccumulator

The `TransitionAccumulator` transforms individual `TransitionElement`s into `ReplayElement`s by:

1. Stacking consecutive observations to form states
2. Computing n-step returns
3. Ensuring valid transitions are produced for training

```python
# Example of adding a transition to an accumulator
accumulator = TransitionAccumulator(
    stack_size=4,         # Number of frames to stack
    update_horizon=3,     # Steps for n-step returns
    gamma=0.99            # Discount factor
)

# When a transition is added:
transition = TransitionElement(
    observation=current_observation,
    action=selected_action,
    reward=received_reward,
    is_terminal=is_terminal_state
)

# The accumulator processes it and may yield valid replay elements
for replay_element in accumulator.accumulate(transition):
    replay_buffer.add(replay_element)
```

Sources: [dopamine/jax/replay_memory/accumulator.py:43-215]().

## 3. ReplayBuffer

The `ReplayBuffer` is the main class responsible for storing experiences and providing samples for training.

```mermaid
flowchart LR
    A["TransitionElement"] -->|"accumulate()"| B["TransitionAccumulator"]
    B -->|"yield replay elements"| C["ReplayBuffer"]
    C -->|"add()"| D["SamplingDistribution"]
    C -->|"sample()"| E["Agent training"]
    D -->|"provides indices"| C
    E -->|"update priorities"| D
    
    subgraph "Internal ReplayBuffer Structure"
        F["OrderedDict[ReplayItemID, ReplayElement]"]
    end
    
    C --- F
```

### 3.1 Key Features

- **FIFO Queue**: Maintains transitions in an ordered dictionary
- **Compression**: Optionally compresses states to save memory
- **Max Capacity**: Automatically removes oldest transitions when full
- **Integration with sampling**: Works with different sampling distributions

```python
# Example usage of ReplayBuffer
buffer = ReplayBuffer(
    transition_accumulator=TransitionAccumulator(...),
    sampling_distribution=UniformSamplingDistribution(...),
    batch_size=32,
    max_capacity=1000000
)

# Add a processed transition
buffer.add(replay_element)

# Sample a batch for training
batch = buffer.sample()
```

Sources: [dopamine/jax/replay_memory/replay_buffer.py:38-313]().

## 4. Sampling Distributions

Dopamine provides two main sampling strategies for replay memory:

### 4.1 Uniform Sampling

The `UniformSamplingDistribution` samples transitions with equal probability:

- Simple and unbiased sampling
- Maintains efficient mapping between global IDs and local indices
- No prioritization of important experiences

Sources: [dopamine/jax/replay_memory/samplers.py:67-194]().

### 4.2 Prioritized Experience Replay

The `PrioritizedSamplingDistribution` implements prioritized experience replay (PER):
- Samples transitions based on their TD-error
- Uses a SumTree data structure for efficient sampling
- Updates priorities after learning

```mermaid
flowchart TD
    A["PrioritizedSamplingDistribution"] -->|"uses"| B["SumTree"]
    B -->|"store priorities"| C["Binary tree structure"]
    D["Agent"] -->|"update priorities"| A
    A -->|"sample based on priority"| B
    B -->|"return indices"| A
    
    subgraph "SumTree Operations"
        E["set(index, priority)"]
        F["query(value)"]
        G["get(index)"]
    end
    
    B --- E
    B --- F
    B --- G
```

The `SumTree` data structure enables:
- O(log n) time complexity for updates
- O(log n) time complexity for sampling
- Efficient priority-based sampling

Sources: [dopamine/jax/replay_memory/samplers.py:267-442](), [dopamine/jax/replay_memory/sum_tree.py:25-164]().

## 5. Integration with Agents

The replay memory system is a core component used by all value-based agents in Dopamine. Here's how it's integrated with these agents:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant TransitionAccumulator
    participant ReplayBuffer
    
    Agent->>Environment: Take action
    Environment->>Agent: Return observation, reward
    Agent->>TransitionAccumulator: Store transition
    TransitionAccumulator->>ReplayBuffer: Add processed transition
    
    loop Training
        Agent->>ReplayBuffer: Sample batch
        ReplayBuffer->>Agent: Return transitions
        Agent->>Agent: Update network
        Agent->>ReplayBuffer: Update priorities (if using PER)
    end
```

### 5.1 DQN Agent Integration

```python
# DQN Agent creates its replay buffer during initialization
def _build_replay_buffer(self):
    """Creates the replay buffer used by the agent."""
    transition_accumulator = accumulator.TransitionAccumulator(
        stack_size=self.stack_size,
        update_horizon=self.update_horizon,
        gamma=self.gamma,
    )
    sampling_distribution = samplers.UniformSamplingDistribution(
        seed=self._seed
    )
    return replay_buffer.ReplayBuffer(
        transition_accumulator=transition_accumulator,
        sampling_distribution=sampling_distribution,
    )
```

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:408-421]().

### 5.2 Rainbow Agent Integration

The Rainbow agent uses prioritized experience replay:

```python
def _build_replay_buffer(self):
    """Creates the replay buffer used by the agent."""
    if self._replay_scheme not in ['uniform', 'prioritized']:
        raise ValueError('Invalid replay scheme: {}'.format(self._replay_scheme))

    transition_accumulator = accumulator.TransitionAccumulator(
        stack_size=self.stack_size,
        update_horizon=self.update_horizon,
        gamma=self.gamma,
    )
    sampling_distribution = samplers.PrioritizedSamplingDistribution(
        seed=self._seed
    )
    return replay_buffer.ReplayBuffer(
        transition_accumulator=transition_accumulator,
        sampling_distribution=sampling_distribution,
    )
```

Sources: [dopamine/jax/agents/rainbow/rainbow_agent.py:318-334]().

## 6. Advanced Features

### 6.1 N-step Returns

The replay memory system supports n-step returns, which are calculated by the `TransitionAccumulator`:

```python
# N-step return calculation (simplified)
reward = transition.reward
for i in range(1, self._update_horizon):
    if i >= len(self._trajectory) or self._trajectory[i].is_terminal:
        break
    reward += self._gamma**i * self._trajectory[i].reward
```

This allows agents to learn from longer reward sequences, potentially speeding up learning.

Sources: [dopamine/jax/replay_memory/accumulator.py:127-217]().

### 6.2 Compression

To reduce memory usage, the replay system can compress state observations:

```python
def compress(buffer: npt.NDArray) -> npt.NDArray:
    """Compress a numpy array using snappy."""
    # Compress the numpy array using snappy
    if not buffer.flags['C_CONTIGUOUS']:
        buffer = buffer.copy(order='C')
    compressed = np.frombuffer(snappy.compress(buffer), dtype=np.uint8)
    # Construct the numpy structured array
    return np.array(
        (compressed, buffer.shape, buffer.dtype.str),
        dtype=[
            ('data', 'u1', compressed.shape),
            ('shape', 'i4', (len(buffer.shape),)),
            ('dtype', f'S{len(buffer.dtype.str)}'),
        ],
    )
```

Sources: [dopamine/jax/replay_memory/elements.py:50-74]().

### 6.3 Specialized Replay Buffers

#### Subsequence Replay Buffer

For algorithms that work with sequences of transitions (like recurrent models), Dopamine provides a specialized `SubsequenceReplayBuffer`:

- Samples subsequences of transitions rather than individual transitions
- Maintains episode boundaries
- Supports special algorithms like Self-Predictive Representations (SPR)

```python
# Sampling subsequences instead of individual transitions
def sample_transition_batch(self, batch_size=None, indices=None):
    """Returns a batch of subsequences from the replay memory."""
    if batch_size is None:
        batch_size = self._batch_size
    if indices is None:
        indices = self.sample_index_batch(batch_size)
    assert len(indices) == batch_size
    
    # Retrieve subsequences for each index
    transition_elements = []
    for start_index in indices:
        end_index = start_index + self._subseq_length
        transition_elements.append(self._get_transition_elements(start_index, end_index))
```

Sources: [dopamine/labs/atari_100k/replay_memory/subsequence_replay_buffer.py:1-985]().

## 7. Practical Considerations

### 7.1 Memory Usage

Replay buffers can consume significant amounts of memory, especially for agents with:
- High-dimensional observations (like images)
- Large buffer sizes (millions of transitions)
- Large stack sizes

The compression feature helps mitigate this, but users should still be aware of memory requirements.

### 7.2 Configuration Tips

Common configuration parameters for replay memory:

| Parameter | Description | Typical Values |
|-----------|-------------|----------------|
| `max_capacity` | Maximum number of transitions | 1,000,000 |
| `batch_size` | Number of transitions per sample | 32 - 256 |
| `stack_size` | Number of frames to stack | 4 |
| `update_horizon` | Steps for n-step returns | 1 - 10 |
| `gamma` | Discount factor | 0.99 |

Sources: [dopamine/jax/agents/dqn/dqn_agent.py:258-348]().

## 8. Summary

The replay memory system in Dopamine provides a flexible and efficient way to store and sample transitions for reinforcement learning agents. Key takeaways:

1. The system consists of accumulators, replay buffers, and sampling distributions
2. It supports both uniform and prioritized experience replay
3. Advanced features include n-step returns, frame stacking, and compression
4. Specialized buffers are available for sequence-based algorithms

Understanding how the replay memory works is essential for configuring and extending Dopamine's agents for optimal performance.

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/colab/__init__.py](dopamine/colab/__init__.py)
- [dopamine/colab/agent_visualizer.ipynb](dopamine/colab/agent_visualizer.ipynb)
- [dopamine/colab/agents.ipynb](dopamine/colab/agents.ipynb)
- [dopamine/colab/cartpole.ipynb](dopamine/colab/cartpole.ipynb)
- [dopamine/colab/load_statistics.ipynb](dopamine/colab/load_statistics.ipynb)
- [dopamine/colab/tensorboard.ipynb](dopamine/colab/tensorboard.ipynb)
- [dopamine/utils/agent_visualizer.py](dopamine/utils/agent_visualizer.py)
- [dopamine/utils/atari_plotter.py](dopamine/utils/atari_plotter.py)
- [dopamine/utils/bar_plotter.py](dopamine/utils/bar_plotter.py)
- [dopamine/utils/example_viz.py](dopamine/utils/example_viz.py)
- [dopamine/utils/example_viz_lib.py](dopamine/utils/example_viz_lib.py)
- [dopamine/utils/line_plotter.py](dopamine/utils/line_plotter.py)
- [dopamine/utils/plotter.py](dopamine/utils/plotter.py)

</details>



This page covers the supporting tools and utilities provided by the Dopamine framework for creating, visualizing, and analyzing reinforcement learning agents. These tools enhance the usability of Dopamine by providing convenient interfaces for experimentation, visualization, and analysis capabilities.

## Overview

Dopamine includes several auxiliary tools to help researchers and practitioners work with the framework more effectively. These tools fall into three main categories:

1. **Colab Integration**: Jupyter notebooks that demonstrate how to use Dopamine in Google Colab
2. **Visualization Tools**: Components for visualizing agent behavior, states, and statistics
3. **Metrics and Statistics**: Tools for tracking and analyzing agent performance

The diagram below shows how these utilities fit into the overall Dopamine architecture:

```mermaid
graph TD
    subgraph "Dopamine Tools & Utilities"
        Colab["Colab Integration"]
        Viz["Visualization Tools"]
        Metrics["Metrics & Statistics"]
    end

    subgraph "Core Components"
        Agents
        Environments
        Runners
    end

    Colab --> Agents
    Colab --> Environments
    Colab --> Runners
    
    Viz --> Agents
    Metrics --> Runners
    Runners --> Metrics
```

Sources: 
- [dopamine/utils/example_viz_lib.py]()
- [dopamine/colab/agents.ipynb]()
- [dopamine/colab/cartpole.ipynb]()

## Colab Integration

Dopamine provides a set of Jupyter notebooks that can be run in Google Colab, allowing users to experiment with the framework without requiring local setup. These notebooks demonstrate various aspects of using Dopamine.

### Available Notebooks

| Notebook | Description |
|----------|-------------|
| `agents.ipynb` | Demonstrates how to create and train custom agents |
| `cartpole.ipynb` | Shows how to train agents on the Cartpole environment |
| `agent_visualizer.ipynb` | Illustrates agent visualization capabilities |
| `load_statistics.ipynb` | Shows how to load and plot experiment statistics |
| `tensorboard.ipynb` | Demonstrates integration with TensorBoard |

### Example: Creating a Custom Agent

The `agents.ipynb` notebook demonstrates how to create a modified version of a DQN agent and how to build an agent from scratch. This provides a helpful starting point for researchers looking to implement their own algorithms.

For example, to create a DQN agent that selects actions randomly:

```mermaid
graph TD
    subgraph "Custom Agent Creation"
        A["DQNAgent Base Class"] --> B["MyRandomDQNAgent"]
        B --> C["Override step() Method"]
        C --> D["Return Random Action"]
    end
```

Sources:
- [dopamine/colab/agents.ipynb]()
- [dopamine/colab/cartpole.ipynb]()
- [dopamine/colab/agent_visualizer.ipynb]()
- [dopamine/colab/load_statistics.ipynb]()
- [dopamine/colab/tensorboard.ipynb]()

## Visualization Tools

Dopamine provides a suite of visualization tools to help understand agent behavior and performance. These tools are built around a pluggable architecture that allows for different types of visualizations.

### Visualization Components

The following diagram shows the architecture of the visualization system:

```mermaid
graph TD
    subgraph "Agent Visualizer System"
        AV["AgentVisualizer"] --> AP["AtariPlotter"]
        AV --> LP["LinePlotter"]
        AV --> BP["BarPlotter"]
        
        P["Plotter Base Class"] --> AP
        P --> LP
        P --> BP
        
        LP --> LD["Line Data"]
        BP --> BD["Bar Data"]
        AP --> E["Environment"]
    end
    
    subgraph "Usage"
        EVL["example_viz_lib.py"] --> AV
        EVL --> MDA["MyDQNAgent"]
        EVL --> MRA["MyRainbowAgent"]
        EVL --> MR["MyRunner"]
    end
```

The visualization system is built on these key components:

1. **Plotter (`plotter.py`)**: Abstract base class for all plotters, providing common functionality.
2. **AtariPlotter (`atari_plotter.py`)**: Renders Atari game frames.
3. **LinePlotter (`line_plotter.py`)**: Generates line plots (e.g., for Q-values over time).
4. **BarPlotter (`bar_plotter.py`)**: Creates bar plots (e.g., for probability distributions).
5. **AgentVisualizer (`agent_visualizer.py`)**: Combines multiple plotters to create visualizations of agent behavior.

### Visualizing Agent Behavior

The example visualization tools in `example_viz_lib.py` illustrate how to create visualizations of agents. The process typically involves:

1. Creating a subclass of an agent with added visualization capabilities.
2. Creating a custom Runner to generate visualizations.
3. Using the AgentVisualizer to combine different plots.

Example usage to visualize a Rainbow agent on Space Invaders:

```mermaid
sequenceDiagram
    participant User
    participant example_viz as "example_viz.py"
    participant example_viz_lib as "example_viz_lib.py"
    participant MyRainbowAgent
    participant MyRunner
    participant AgentVisualizer
    
    User->>example_viz: Run with arguments
    example_viz->>example_viz_lib: run(agent, game, num_steps, root_dir, restore_ckpt)
    example_viz_lib->>MyRainbowAgent: Create agent with visualization capabilities
    example_viz_lib->>MyRunner: Create runner with agent
    example_viz_lib->>MyRunner: visualize()
    MyRunner->>AgentVisualizer: Create with multiple plotters
    loop For each step
        MyRunner->>MyRainbowAgent: step()
        MyRainbowAgent-->>MyRunner: Returns action, updates visualization data
        MyRunner->>AgentVisualizer: visualize()
        AgentVisualizer-->>MyRunner: Generates/saves frame
    end
    MyRunner->>AgentVisualizer: generate_video()
    AgentVisualizer-->>User: Creates MP4 video file
```

Sources:
- [dopamine/utils/example_viz_lib.py]()
- [dopamine/utils/example_viz.py]()
- [dopamine/utils/agent_visualizer.py]()
- [dopamine/utils/plotter.py]()
- [dopamine/utils/atari_plotter.py]()
- [dopamine/utils/line_plotter.py]()
- [dopamine/utils/bar_plotter.py]()
- [dopamine/colab/agent_visualizer.ipynb]()

## Metrics and Statistics

Dopamine includes tools for collecting, storing, and analyzing metrics and statistics from reinforcement learning experiments. These tools help researchers understand agent performance and behavior.

### Loading and Analyzing Statistics

The `load_statistics.ipynb` notebook demonstrates how to load experiment statistics and visualize them. This is useful for comparing the performance of different agents or analyzing the effect of different hyperparameters.

The primary components involved in metrics collection and analysis are:

1. **Logging System**: Integrated into the Runner classes to record performance metrics.
2. **Statistics Loading Utilities**: Tools for loading and processing logged statistics.
3. **Visualization Functions**: For plotting statistics and comparing experiments.

```mermaid
graph TD
    subgraph "Metrics and Statistics System"
        LS["Logging System"] --> SF["Statistics Files"]
        SF --> LU["Loading Utilities"]
        LU --> VF["Visualization Functions"]
        VF --> P["Performance Plots"]
    end
    
    subgraph "Integration Points"
        Runners --> LS
        LU --> TB["TensorBoard Integration"]
        Colab["Colab Notebooks"] --> LU
    end
```

### TensorBoard Integration

The `tensorboard.ipynb` notebook shows how to use TensorBoard to visualize Dopamine baselines. This integration provides a powerful way to explore training data and compare different algorithms.

Sources:
- [dopamine/colab/load_statistics.ipynb]()
- [dopamine/colab/tensorboard.ipynb]()

## Usage Examples

### Creating a Visualization

To create a visualization of an agent's behavior, you would typically:

1. Subclass an agent to add visualization-specific methods
2. Create a custom Runner to handle visualization
3. Set up the visualization system with appropriate plotters

For example, to visualize a Rainbow agent:

```mermaid
graph TD
    subgraph "Visualization Creation Process"
        S1["1. Subclass RainbowAgent<br/>to add visualization methods"] --> S2
        S2["2. Create custom Runner<br/>with visualization capabilities"] --> S3
        S3["3. Set up AgentVisualizer<br/>with AtariPlotter, LinePlotter, etc."] --> S4
        S4["4. Run agent with<br/>visualization enabled"] --> S5
        S5["5. Generate video from<br/>captured frames"]
    end
```

This process is demonstrated in the `example_viz_lib.py` file, which provides a complete example of how to set up a visualization system.

### Analyzing Experiment Results

To analyze experiment results, you can use the metrics and statistics tools:

1. Run experiments and collect statistics
2. Load statistics using the provided utilities
3. Plot and compare results using the visualization functions

The `load_statistics.ipynb` notebook provides a detailed example of how to perform this analysis.

Sources:
- [dopamine/utils/example_viz_lib.py]()
- [dopamine/colab/load_statistics.ipynb]()

## Implementation Details

### Visualization Components

#### Base Plotter Class

The `Plotter` class in [dopamine/utils/plotter.py]() serves as an abstract base class for all plotters. It provides common functionality and defines the interface that all plotters must implement.

Key methods and properties:
- `__init__(parameter_dict)`: Initializes plotter with parameters.
- `draw()`: Abstract method that derived classes must implement.
- `_setup_plot()`: Helper function for matplotlib-based plotters.

#### Specialized Plotters

Dopamine includes several specialized plotters:

1. **AtariPlotter**: Renders Atari game frames.
   - Defined in [dopamine/utils/atari_plotter.py]()
   - Uses Pygame to render game states.

2. **LinePlotter**: Creates line plots for time-series data.
   - Defined in [dopamine/utils/line_plotter.py]()
   - Useful for visualizing Q-values over time.

3. **BarPlotter**: Generates bar plots for distributions.
   - Defined in [dopamine/utils/bar_plotter.py]()
   - Useful for visualizing probability distributions.

#### Agent Visualizer

The `AgentVisualizer` class in [dopamine/utils/agent_visualizer.py]() combines multiple plotters to create a composite visualization. It handles:

- Setting up the visualization environment
- Coordinating between different plotters
- Saving frames to disk
- Generating videos from saved frames

### Colab Integration

The Colab notebooks are designed to be self-contained and easy to use. They include:

- Setup code to install necessary dependencies
- Examples of common operations with Dopamine
- Visualization of results and agent behavior

The notebooks serve as interactive documentation, allowing users to experiment with Dopamine in a browser without requiring a local setup.

Sources:
- [dopamine/utils/plotter.py]()
- [dopamine/utils/atari_plotter.py]()
- [dopamine/utils/line_plotter.py]()
- [dopamine/utils/bar_plotter.py]()
- [dopamine/utils/agent_visualizer.py]()
- [dopamine/colab/agents.ipynb]()
- [dopamine/colab/cartpole.ipynb]()
- [dopamine/colab/agent_visualizer.ipynb]()
- [dopamine/colab/load_statistics.ipynb]()
- [dopamine/colab/tensorboard.ipynb]()

## Extending the Tools and Utilities

Dopamine's tools and utilities are designed to be extensible. Researchers can create custom visualizations, metrics, and analysis tools by building on the existing components.

### Creating Custom Plotters

To create a custom plotter, subclass the `Plotter` base class and implement the required `draw()` method. This allows for specialized visualizations tailored to specific research needs.

### Integrating with Other Tools

The Dopamine utilities can be integrated with other tools and frameworks. For example:

- Custom statistics can be exported to other analysis tools
- Visualizations can be extended to work with custom environments
- New notebooks can be created to demonstrate specific use cases

Sources:
- [dopamine/utils/plotter.py]()
- [dopamine/utils/example_viz_lib.py]()

## Summary

Dopamine provides a rich set of tools and utilities that enhance the framework's usability and help researchers understand and analyze reinforcement learning agents. These tools include:

1. **Colab Integration**: Interactive notebooks demonstrating Dopamine functionality.
2. **Visualization Tools**: Components for visualizing agent behavior and performance.
3. **Metrics and Statistics**: Utilities for analyzing experimental results.

These tools are designed to be extensible, allowing researchers to create custom visualizations and analysis methods tailored to their specific needs.

---

# Page: Colab Integration

# Colab Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/colab/__init__.py](dopamine/colab/__init__.py)
- [dopamine/colab/agents.ipynb](dopamine/colab/agents.ipynb)
- [dopamine/colab/cartpole.ipynb](dopamine/colab/cartpole.ipynb)
- [dopamine/colab/load_statistics.ipynb](dopamine/colab/load_statistics.ipynb)
- [dopamine/colab/tensorboard.ipynb](dopamine/colab/tensorboard.ipynb)

</details>



The Colab Integration component of Dopamine provides a suite of Jupyter notebooks and utility functions that facilitate using the Dopamine reinforcement learning framework in Google Colab. These notebooks serve as interactive tutorials and examples, allowing users to experiment with Dopamine without requiring local installation and setup.

## Overview

The Colab Integration consists of several Jupyter notebooks that demonstrate key capabilities of the Dopamine framework:

1. **Agent Creation and Training** - Creating custom agents and training them
2. **Standard Environment Training** - Training agents on environments like Cartpole
3. **Results Analysis** - Loading and visualizing experiment statistics
4. **Tensorboard Integration** - Visualizing training metrics through Tensorboard

These notebooks can be run directly in Google Colab, providing a seamless introduction to Dopamine.

**Diagram: Colab Integration Components**
```mermaid
graph TB
    subgraph "Dopamine Colab Integration"
        A["agents.ipynb"] --> U["utils.py"]
        C["cartpole.ipynb"] --> U
        L["load_statistics.ipynb"] --> U
        T["tensorboard.ipynb"] --> U
    end
    
    subgraph "Core Dopamine"
        U --> R["run_experiment.py"]
        U --> AG["Agents (DQN, Rainbow, etc.)"]
        U --> E["Environments"]
    end
    
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style L fill:#f9f9f9
    style T fill:#f9f9f9
    style U fill:#f9f9f9
    style R fill:#f9f9f9
    style AG fill:#f9f9f9
    style E fill:#f9f9f9
```

Sources: [dopamine/colab/agents.ipynb](), [dopamine/colab/cartpole.ipynb](), [dopamine/colab/load_statistics.ipynb](), [dopamine/colab/tensorboard.ipynb]()

## Jupyter Notebooks

### Agent Creation (agents.ipynb)

The `agents.ipynb` notebook demonstrates two key capabilities:

1. **Modifying Existing Agents**: Shows how to extend Dopamine's built-in agents by creating a `MyRandomDQNAgent` that inherits from `DQNAgent` but chooses actions randomly.

2. **Creating New Agents from Scratch**: Demonstrates building a completely new agent `StickyAgent` that implements all required agent interfaces.

**Diagram: Agent Extension Pattern**
```mermaid
graph TD
    subgraph "Example 1: Extending DQNAgent"
        D["dqn_agent.DQNAgent"] --> R["MyRandomDQNAgent"]
        R -->|"Overrides"| S["step()"]
    end
    
    subgraph "Example 2: Creating from Scratch"
        O["Object"] --> SA["StickyAgent"]
        SA --> B["begin_episode()"]
        SA --> E["end_episode()"]
        SA --> ST["step()"]
        SA --> BC["bundle_and_checkpoint()"]
        SA --> U["unbundle()"]
    end
    
    style D fill:#f9f9f9
    style R fill:#f9f9f9
    style S fill:#f9f9f9
    style O fill:#f9f9f9
    style SA fill:#f9f9f9
    style B fill:#f9f9f9
    style E fill:#f9f9f9
    style ST fill:#f9f9f9
    style BC fill:#f9f9f9
    style U fill:#f9f9f9
```

Sources: [dopamine/colab/agents.ipynb:102-116](), [dopamine/colab/agents.ipynb:219-252]()

### Cartpole Training (cartpole.ipynb)

The `cartpole.ipynb` notebook demonstrates how to train DQN and C51 agents on the Cartpole environment. It illustrates:

1. Setting up appropriate configurations with Gin
2. Creating and running training experiments
3. Loading and visualizing training results

The notebook provides a foundation for training agents on non-Atari gym environments.

**Diagram: Cartpole Training Flow**
```mermaid
graph LR
    subgraph "Cartpole.ipynb Flow"
        C["Configuration"] -->|"Gin Config"| AG["Agent Creation"]
        AG --> R["Runner Creation"]
        R --> T["Training"]
        T --> VIS["Visualization"]
    end
    
    style C fill:#f9f9f9
    style AG fill:#f9f9f9
    style R fill:#f9f9f9
    style T fill:#f9f9f9
    style VIS fill:#f9f9f9
```

Sources: [dopamine/colab/cartpole.ipynb:97-139](), [dopamine/colab/cartpole.ipynb:153-157](), [dopamine/colab/cartpole.ipynb:180-229]()

### Loading Statistics (load_statistics.ipynb)

The `load_statistics.ipynb` notebook shows how to load and visualize experiment data. It demonstrates two approaches:

1. **High-level API**: Using Dopamine's colab utils to load baselines and plot them
2. **Raw Statistics**: Loading the raw experiment statistics for custom plotting

This notebook is particularly useful for analyzing and comparing performance across different agents and experiments.

**Diagram: Loading Statistics Pipeline**
```mermaid
graph TB
    subgraph "Example 1: Using Dopamine Utilities"
        L1["Load Baseline Data"] --> P1["Plot with Dopamine Utils"]
    end
    
    subgraph "Example 2: Raw Statistics"
        L2["Load Raw Data"] --> P2["Custom Plotting"]
    end
    
    style L1 fill:#f9f9f9
    style P1 fill:#f9f9f9
    style L2 fill:#f9f9f9
    style P2 fill:#f9f9f9
```

Sources: [dopamine/colab/load_statistics.ipynb:114-118](), [dopamine/colab/load_statistics.ipynb:132-151]()

### Tensorboard Visualization (tensorboard.ipynb)

The `tensorboard.ipynb` notebook demonstrates how to visualize Dopamine baselines with Tensorboard directly within Colab, without requiring local Tensorboard installation. This provides a convenient way to explore training metrics in depth.

**Diagram: Tensorboard Integration Flow**
```mermaid
graph LR
    subgraph "Tensorboard.ipynb Flow"
        D["Download Logs"] --> L["Load TensorBoard Extension"]
        L --> S["Select Game"]
        S --> V["Visualize Metrics"]
    end
    
    style D fill:#f9f9f9
    style L fill:#f9f9f9
    style S fill:#f9f9f9
    style V fill:#f9f9f9
```

Sources: [dopamine/colab/tensorboard.ipynb:53-57](), [dopamine/colab/tensorboard.ipynb:72-78]()

## Core Utilities

The Colab integration relies on utility functions in the `dopamine.colab.utils` module. Key functions include:

1. **Data Loading**: Functions to load experiment data
2. **Visualization**: Functions to plot experiment results
3. **Baseline Loading**: Functions to load benchmark results for comparison

**Diagram: Utility Functions Flow**
```mermaid
graph TD
    subgraph "Colab Utils"
        R["read_experiment()"] --> LB["load_baselines()"]
        LB --> P["Plotting Functions"]
    end
    
    subgraph "Notebooks"
        A["agents.ipynb"] --> R
        C["cartpole.ipynb"] --> R
        L["load_statistics.ipynb"] --> LB
        T["tensorboard.ipynb"]
    end
    
    style R fill:#f9f9f9
    style LB fill:#f9f9f9
    style P fill:#f9f9f9
    style A fill:#f9f9f9
    style C fill:#f9f9f9
    style L fill:#f9f9f9
    style T fill:#f9f9f9
```

Sources: [dopamine/colab/load_statistics.ipynb:114-118](), [dopamine/colab/agents.ipynb:166-167](), [dopamine/colab/cartpole.ipynb:272-280]()

## Using the Notebooks

To use these notebooks, users can:

1. Open the desired notebook in Google Colab
2. Run the cells in sequence
3. Modify parameters as needed to customize experiments
4. Visualize and analyze results

This provides a convenient way to experiment with Dopamine without requiring local setup.

### Example: Creating a Custom Agent

The following table outlines the key steps for creating a custom agent based on the `agents.ipynb` notebook:

| Step | Description | Code Example |
|------|-------------|--------------|
| 1 | Install Dopamine | `!pip install -U dopamine-rl` |
| 2 | Import necessary packages | `from dopamine.jax.agents.dqn import dqn_agent` |
| 3 | Create agent class | `class MyRandomDQNAgent(dqn_agent.DQNAgent):` |
| 4 | Override methods | `def step(self, reward, observation):` |
| 5 | Create agent factory | `def create_random_dqn_agent(unused_sess, environment, summary_writer=None):` |
| 6 | Set up Gin configuration | `gin.parse_config(random_dqn_config, skip_unknown=False)` |
| 7 | Create runner | `random_dqn_runner = run_experiment.TrainRunner(LOG_PATH, create_random_dqn_agent)` |
| 8 | Train agent | `random_dqn_runner.run_experiment()` |
| 9 | Load and visualize results | Using `colab_utils.read_experiment()` |

Sources: [dopamine/colab/agents.ipynb:49-52](), [dopamine/colab/agents.ipynb:102-116](), [dopamine/colab/agents.ipynb:150-152]()

## Conclusion

The Colab Integration component of Dopamine provides a seamless way to experiment with reinforcement learning algorithms through interactive Jupyter notebooks. These notebooks cover the key aspects of the Dopamine framework, from creating and training agents to visualizing and analyzing results.

By running these notebooks in Google Colab, users can quickly get started with Dopamine without the need for local installation, making it an ideal entry point for those new to the framework.

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/colab/agent_visualizer.ipynb](dopamine/colab/agent_visualizer.ipynb)
- [dopamine/utils/agent_visualizer.py](dopamine/utils/agent_visualizer.py)
- [dopamine/utils/atari_plotter.py](dopamine/utils/atari_plotter.py)
- [dopamine/utils/bar_plotter.py](dopamine/utils/bar_plotter.py)
- [dopamine/utils/example_viz.py](dopamine/utils/example_viz.py)
- [dopamine/utils/example_viz_lib.py](dopamine/utils/example_viz_lib.py)
- [dopamine/utils/line_plotter.py](dopamine/utils/line_plotter.py)
- [dopamine/utils/plotter.py](dopamine/utils/plotter.py)

</details>



## Purpose and Scope

This document details the visualization tools available in the Dopamine reinforcement learning framework. These tools enable researchers to visually analyze agent behavior, generate videos of agent performance, and visualize important metrics such as Q-values, cumulative rewards, and probability distributions. This page focuses specifically on the visualization components and their usage. For information about metrics collection and statistics tracking, see [Metrics and Statistics](#5.3).

## Overview

Dopamine provides a modular visualization system that allows users to create rich visual representations of agent behavior during environment interaction. The system can generate both individual frames and complete videos, combining game renderings with various metrics plots.

```mermaid
graph TD
    subgraph "Visualization System Architecture"
        AgentVisualizer["AgentVisualizer"] --> Plotter["Plotter (abstract)"]
        Plotter --> AtariPlotter["AtariPlotter"]
        Plotter --> LinePlotter["LinePlotter"]
        Plotter --> BarPlotter["BarPlotter"]
        
        AgentVisualizer --> SaveFrame["save_frame()"]
        AgentVisualizer --> GenerateVideo["generate_video()"]
        
        SaveFrame --> ImageFiles["PNG Image Files"]
        GenerateVideo --> VideoFile["MP4 Video"]
        
        CustomAgents["Custom Agent Classes"] --> DataFunctions["Data Provider Functions"]
        DataFunctions --> LinePlotter
        DataFunctions --> BarPlotter
    end
```

Sources: [dopamine/utils/agent_visualizer.py](), [dopamine/utils/plotter.py](), [dopamine/utils/atari_plotter.py](), [dopamine/utils/line_plotter.py](), [dopamine/utils/bar_plotter.py]()

## Visualization Components

### Plotter Classes Hierarchy

Dopamine implements a hierarchical structure of plotter classes that handle different visualization aspects:

```mermaid
classDiagram
    class Plotter {
        <<abstract>>
        +parameters
        +__init__(parameter_dict)
        +_setup_plot()
        +draw()*
        +x()
        +y()
    }
    
    class AtariPlotter {
        +game_surface
        +__init__(parameter_dict)
        +draw()
    }
    
    class LinePlotter {
        +fig
        +plot
        +plot_surface
        +__init__(parameter_dict)
        +draw()
    }
    
    class BarPlotter {
        +fig
        +plot
        +plot_surface
        +__init__(parameter_dict)
        +draw()
    }
    
    Plotter <|-- AtariPlotter
    Plotter <|-- LinePlotter
    Plotter <|-- BarPlotter
```

Sources: [dopamine/utils/plotter.py](), [dopamine/utils/atari_plotter.py](), [dopamine/utils/line_plotter.py](), [dopamine/utils/bar_plotter.py]()

### Core Components

#### Plotter

The `Plotter` class is the abstract base class for all visualization plotters. It defines the common interface and functionality:

- **Parameters**: Each plotter maintains a dictionary of parameters that control its appearance and behavior
- **Abstract draw() method**: All subclasses must implement this method to generate their visual content
- **Position properties**: `x` and `y` properties determine where the plotter's output appears in the final visualization

Sources: [dopamine/utils/plotter.py:32-95]()

#### AtariPlotter

The `AtariPlotter` class renders Atari game frames. It uses Pygame for rendering and can scale images to desired dimensions.

Key parameters:
- `environment`: The Atari environment to render
- `input_width/height`: Dimensions of the original game frame
- `width/height`: Output dimensions after scaling

Sources: [dopamine/utils/atari_plotter.py:29-72]()

#### LinePlotter

The `LinePlotter` class generates line plots using matplotlib. It's typically used to visualize time-series data like Q-values or cumulative rewards.

Key parameters:
- `get_line_data_fn`: A callback function that returns line data to plot
- `colors`: List of colors for the lines
- Various styling parameters (fontsize, bg_color, etc.)

Sources: [dopamine/utils/line_plotter.py:41-117]()

#### BarPlotter

The `BarPlotter` class creates bar plots using matplotlib. It's useful for visualizing distributions, such as the action probability distributions in Rainbow agents.

Key parameters:
- `get_bar_data_fn`: A callback function that returns bar data to plot
- `colors`: List of colors for the bars
- Various styling parameters (similar to LinePlotter)

Sources: [dopamine/utils/bar_plotter.py:41-114]()

#### AgentVisualizer

The `AgentVisualizer` class combines multiple plotters into a single visualization and can generate both image frames and videos.

```mermaid
sequenceDiagram
    participant User
    participant AgentVisualizer
    participant Plotters as "Multiple Plotters"
    participant Filesystem
    
    User->>AgentVisualizer: create(plotters, record_path, ...)
    User->>AgentVisualizer: visualize()
    loop For each plotter
        AgentVisualizer->>Plotters: draw()
        Plotters-->>AgentVisualizer: return surface
        AgentVisualizer->>AgentVisualizer: blit to screen
    end
    AgentVisualizer->>AgentVisualizer: save_frame()
    AgentVisualizer->>Filesystem: write PNG file
    User->>AgentVisualizer: generate_video()
    AgentVisualizer->>Filesystem: call ffmpeg to create MP4
```

Key methods:
- `visualize()`: Combines plotter outputs and saves a frame
- `save_frame()`: Saves the current visualization frame to disk
- `generate_video()`: Creates a video from saved frames using ffmpeg

Sources: [dopamine/utils/agent_visualizer.py:38-146]()

## Custom Agent Implementation for Visualization

To visualize agent behavior, you need to create custom agent classes that expose the data to be visualized. The `example_viz_lib.py` file provides examples:

### MyDQNAgent for Q-value visualization

`MyDQNAgent` extends the standard `DQNAgent` to track Q-values and rewards for visualization:

```mermaid
classDiagram
    class DQNAgent {
        +step(reward, observation)
        +_select_action()
    }
    
    class MyDQNAgent {
        +q_values[]
        +rewards[]
        +step(reward, observation)
        +_select_action()
        +get_q_values()
        +get_rewards()
        +reload_checkpoint()
    }
    
    DQNAgent <|-- MyDQNAgent
```

Key methods:
- `step()`: Records rewards
- `_select_action()`: Records Q-values 
- `get_q_values()`: Returns recorded Q-values for plotting
- `get_rewards()`: Returns cumulative rewards for plotting

Sources: [dopamine/utils/example_viz_lib.py:51-100]()

### MyRainbowAgent for distribution visualization

`MyRainbowAgent` extends `RainbowAgent` to track rewards and expose probability distributions:

```mermaid
classDiagram
    class RainbowAgent {
        +step(reward, observation)
    }
    
    class MyRainbowAgent {
        +rewards[]
        +step(reward, observation)
        +get_probabilities()
        +get_rewards()
        +reload_checkpoint()
    }
    
    RainbowAgent <|-- MyRainbowAgent
```

Key methods:
- `step()`: Records rewards
- `get_probabilities()`: Returns action probability distributions
- `get_rewards()`: Returns cumulative rewards for plotting

Sources: [dopamine/utils/example_viz_lib.py:103-144]()

## Runner Implementation for Visualization

The custom `MyRunner` class in `example_viz_lib.py` demonstrates how to set up and run visualization:

```mermaid
flowchart TD
    subgraph "MyRunner Visualization Flow"
        A["Create MyRunner"] --> B["Runner loads agent from checkpoint"]
        B --> C["Create plotters (Atari, Reward, Q-value)"]
        C --> D["Create AgentVisualizer"]
        D --> E["Run environment steps"]
        E --> F["Call visualize() at each step"]
        F --> G["Generate video at the end"]
    end
```

Key methods:
- `visualize()`: Sets up plotters, creates `AgentVisualizer`, and runs the environment to generate visualizations

Sources: [dopamine/utils/example_viz_lib.py:147-250]()

## Usage Examples

### Command Line Usage

The `example_viz.py` script provides a command-line interface for generating visualizations:

```
python example_viz.py \
        --agent='rainbow' \
        --game='SpaceInvaders' \
        --num_steps=1000 \
        --root_dir='/tmp/dopamine' \
        --restore_checkpoint=path/to/checkpoint
```

Key parameters:
- `agent`: The type of agent ('dqn' or 'rainbow')
- `game`: The Atari game to visualize
- `num_steps`: Number of environment steps to visualize
- `restore_checkpoint`: Path to a trained agent checkpoint

Sources: [dopamine/utils/example_viz.py:1-77]()

### Google Colab Integration

The `agent_visualizer.ipynb` notebook demonstrates how to use the visualization tools in Google Colab:

1. Install Dopamine
2. Download a pre-trained agent checkpoint
3. Generate the visualization video
4. Display the video in the notebook
5. Optionally inspect individual frames

Sources: [dopamine/colab/agent_visualizer.ipynb:1-149]()

## Running the Visualization System

The core function that ties everything together is the `run` function in `example_viz_lib.py`:

```mermaid
flowchart TD
    subgraph "Visualization System Execution"
        A["run(agent, game, num_steps, root_dir, restore_ckpt)"] --> B["Parse Gin configuration"]
        B --> C["Create custom runner"]
        C --> D["Call runner.visualize()"]
        D --> E["Create plotters"]
        E --> F["Create AgentVisualizer"]
        F --> G["Run environment loop"]
        G --> H["Generate video"]
    end
```

This function:
1. Configures the environment using Gin
2. Creates a custom runner with the appropriate agent type
3. Calls the runner's `visualize` method to generate frames
4. Creates a video from the generated frames

Sources: [dopamine/utils/example_viz_lib.py:278-300]()

## Common Visualization Patterns

### Q-value Visualization

For DQN-based agents, the system visualizes:
- The Atari game screen
- A plot of cumulative rewards
- A line plot showing Q-values for each action over time

### Probability Distribution Visualization

For Rainbow agents, the system visualizes:
- The Atari game screen
- A plot of cumulative rewards
- A bar plot showing the probability distribution over returns for each action

Sources: [dopamine/utils/example_viz_lib.py:183-216]()

## Summary

Dopamine's visualization tools provide a powerful way to understand agent behavior and performance. By extending the standard agent classes and leveraging the plotter system, researchers can generate insightful visualizations that combine environment renderings with various metrics. The system is designed to be modular and extensible, allowing for customization to meet specific research needs.

---

# Page: Metrics and Statistics

# Metrics and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/metrics/collector.py](dopamine/metrics/collector.py)
- [dopamine/metrics/console_collector.py](dopamine/metrics/console_collector.py)
- [dopamine/metrics/pickle_collector.py](dopamine/metrics/pickle_collector.py)
- [dopamine/metrics/statistics_instance.py](dopamine/metrics/statistics_instance.py)
- [dopamine/metrics/tensorboard_collector.py](dopamine/metrics/tensorboard_collector.py)
- [tests/dopamine/metrics/console_collector_test.py](tests/dopamine/metrics/console_collector_test.py)
- [tests/dopamine/metrics/pickle_collector_test.py](tests/dopamine/metrics/pickle_collector_test.py)
- [tests/dopamine/metrics/tensorboard_collector_test.py](tests/dopamine/metrics/tensorboard_collector_test.py)

</details>



## Purpose and Overview

The Metrics and Statistics system in Dopamine provides a flexible framework for collecting, recording, and visualizing performance metrics from reinforcement learning experiments. This system enables researchers to track agent performance, debug issues, and compare different algorithms efficiently. 

This document covers the core components of the metrics system, including the statistics representation, collector architecture, and available collector implementations. For information about checkpointing and experiment logging, see [Checkpointing and Logging](#4.3).

## Core Architecture

The metrics system is built around two primary components:
1. `StatisticsInstance` - A data class representing individual metrics
2. `Collector` - An abstract interface with concrete implementations for different logging targets

```mermaid
graph TD
    subgraph "Metrics System Architecture"
        RL["RL Agent/Runner"]
        SI["StatisticsInstance"]
        BC["Collector (Base Class)"]
        
        RL -->|"generates"| SI
        SI -->|"passed to"| BC
        
        BC -->|"inherited by"| TC["TensorboardCollector"]
        BC -->|"inherited by"| CC["ConsoleCollector"]
        BC -->|"inherited by"| PC["PickleCollector"]
        
        TC -->|"writes to"| TB["TensorBoard Files"]
        CC -->|"writes to"| Con["Console Output"]
        CC -->|"optionally writes to"| Log["Log File"]
        PC -->|"writes to"| PF["Pickle Files"]
    end
```

Sources: [dopamine/metrics/statistics_instance.py](), [dopamine/metrics/collector.py](), [dopamine/metrics/tensorboard_collector.py](), [dopamine/metrics/console_collector.py](), [dopamine/metrics/pickle_collector.py]()

## Statistics Representation

The fundamental data structure in the metrics system is the `StatisticsInstance` class. This simple dataclass represents a single metric observation with the following attributes:

| Attribute | Type | Description |
|-----------|------|-------------|
| `name`    | str  | Name identifier for the statistic |
| `value`   | Any  | The value of the statistic (typically numerical) |
| `step`    | int  | The iteration or step when the statistic was recorded |
| `type`    | str  | Type of the statistic (defaults to 'scalar') |

```python
@dataclasses.dataclass
class StatisticsInstance:
  """Statistics to be passed to each of the collectors."""
  name: str
  value: Any
  step: int
  type: str = 'scalar'
```

Currently, the metrics system primarily supports scalar values, but the architecture allows for extension to other types of data.

Sources: [dopamine/metrics/statistics_instance.py:21-28]()

## Collector Base Class

The `Collector` abstract base class serves as the foundation for all metric collectors. It defines the interface that specific collector implementations must follow:

```mermaid
classDiagram
    class Collector {
        <<abstract>>
        +__init__(base_dir, extra_supported_types)
        +get_name()* str
        +check_type(data_type) bool
        +write(statistics)* None
        +flush() None
        +close() None
    }
    
    class TensorboardCollector {
        +__init__(base_dir)
        +get_name() str
        +write(statistics) None
        +flush() None
    }
    
    class ConsoleCollector {
        +__init__(base_dir, save_to_file)
        +get_name() str
        +write(statistics) None
        +close() None
    }
    
    class PickleCollector {
        +__init__(base_dir)
        +get_name() str
        +write(statistics) None
        +flush() None
    }
    
    Collector <|-- TensorboardCollector
    Collector <|-- ConsoleCollector
    Collector <|-- PickleCollector
```

Each collector is responsible for:
1. Creating and managing its output directory under `base_dir/metrics/{collector_name}`
2. Implementing the `write()` method to process statistics
3. Optionally implementing `flush()` to ensure data is written to storage
4. Optionally implementing `close()` to clean up resources

Sources: [dopamine/metrics/collector.py:38-73]()

## Collector Implementations

Dopamine provides three collector implementations out of the box:

### TensorboardCollector

The `TensorboardCollector` exports statistics to TensorBoard, a popular visualization tool for machine learning experiments.

```mermaid
graph TD
    subgraph "TensorboardCollector Flow"
        SI["StatisticsInstance"]
        TBC["TensorboardCollector"]
        SW["TF Summary Writer"]
        TB["TensorBoard Files"]
        
        SI -->|"passed to"| TBC
        TBC -->|"creates"| SW
        TBC -->|"uses"| SW
        SW -->|"writes to"| TB
    end
```

Key features:
- Creates a TensorFlow summary writer to write metrics
- Supports scalar values through `tf.summary.scalar`
- Provides a `flush()` method to ensure data is written to disk

Sources: [dopamine/metrics/tensorboard_collector.py:23-47]()

### ConsoleCollector

The `ConsoleCollector` outputs statistics to the console and optionally to a log file.

```mermaid
graph TD
    subgraph "ConsoleCollector Flow"
        SI["StatisticsInstance"]
        CC["ConsoleCollector"]
        Log["Logging Module"]
        F["Optional Log File"]
        
        SI -->|"passed to"| CC
        CC -->|"writes to"| Log
        CC -->|"optionally writes to"| F
    end
```

Key features:
- Outputs metrics in a human-readable format with iteration numbers
- Can be configured to save logs to a file
- Supports Gin configuration for customization

Sources: [dopamine/metrics/console_collector.py:28-58]()

### PickleCollector

The `PickleCollector` saves statistics to pickle files in a format compatible with Dopamine's traditional logging system.

```mermaid
graph TD
    subgraph "PickleCollector Flow"
        SI["StatisticsInstance"]
        PC["PickleCollector"]
        Mem["In-memory Dictionary"]
        PF["Pickle Files"]
        
        SI -->|"passed to"| PC
        PC -->|"accumulates in"| Mem
        PC -->|"flushes to"| PF
    end
```

Key features:
- Accumulates statistics in memory in a nested dictionary structure
- Organizes metrics by iteration for easy analysis
- Saves data in a format compatible with existing Dopamine visualization tools

Sources: [dopamine/metrics/pickle_collector.py:28-57]()

## Integration with Reinforcement Learning Pipeline

The metrics system integrates with Dopamine's reinforcement learning pipeline, particularly with agents and experiment runners.

```mermaid
graph TD
    subgraph "Metrics in RL Pipeline"
        Agent["RL Agent"]
        Runner["Experiment Runner"]
        CD["Collector Dispatcher"]
        Collectors["Collector Implementations"]
        
        Agent -->|"generates metrics during training"| SI["StatisticsInstance"]
        Runner -->|"generates metrics during evaluation"| SI
        
        SI -->|"passed to"| CD
        CD -->|"dispatches to"| Collectors
        
        Collectors -->|"write to various outputs"| Out["Output Destinations"]
    end
```

Typically, metrics are:
1. Generated during agent training (e.g., loss values, Q-values)
2. Generated during environment evaluation (e.g., episode returns, episode lengths)
3. Collected as `StatisticsInstance` objects
4. Passed to appropriate collectors for recording

Sources: [dopamine/metrics/statistics_instance.py](), [dopamine/metrics/collector.py]()

## Usage Example

Here's a typical pattern for using the metrics system:

```python
# Create a statistics instance
stat = StatisticsInstance(name="episode_return", value=100.5, step=1000)

# Pass to a collector
tensorboard_collector = TensorboardCollector(base_dir="/path/to/logs")
tensorboard_collector.write([stat])

# After several writes, flush to ensure data is saved
tensorboard_collector.flush()

# When finished, close the collector
tensorboard_collector.close()
```

The system is designed to be flexible and extensible. By implementing custom collectors that inherit from the base `Collector` class, researchers can export metrics to any desired destination or format.

Sources: [dopamine/metrics/collector.py](), [dopamine/metrics/tensorboard_collector.py](), [tests/dopamine/metrics/tensorboard_collector_test.py:45-63]()

## Data Organization

The metrics system organizes data in a structured manner to facilitate analysis:

| Collector Type | Data Organization | File Location |
|----------------|-------------------|---------------|
| TensorboardCollector | TensorFlow event files | `base_dir/metrics/tensorboard/` |
| ConsoleCollector | Human-readable logs | `base_dir/metrics/console/console.log` (optional) |
| PickleCollector | Nested dictionaries by iteration | `base_dir/metrics/pickle/pickle_{number}.pkl` |

Each collector creates its own subdirectory under `base_dir/metrics/` to keep the different output formats organized and separate.

Sources: [dopamine/metrics/tensorboard_collector.py:31-32](), [dopamine/metrics/console_collector.py:34-35](), [dopamine/metrics/pickle_collector.py:54-56]()

## Extending the Metrics System

The architecture of the metrics system makes it easy to extend with custom collectors. To create a new collector:

1. Subclass the `Collector` abstract base class
2. Implement the required methods: `get_name()` and `write()`
3. Optionally implement `flush()` and `close()` if needed

Custom collectors can support different output formats, integrate with external monitoring systems, or implement specialized visualization techniques.

Sources: [dopamine/metrics/collector.py:38-73]()

---

# Page: Research Extensions

# Research Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/labs/atari_100k/README.md](dopamine/labs/atari_100k/README.md)
- [dopamine/labs/atari_100k/configs/DER.gin](dopamine/labs/atari_100k/configs/DER.gin)
- [dopamine/labs/atari_100k/eval_run_experiment.py](dopamine/labs/atari_100k/eval_run_experiment.py)
- [dopamine/labs/atari_100k/train.py](dopamine/labs/atari_100k/train.py)
- [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin](dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin)
- [dopamine/labs/offline_rl/jax/networks.py](dopamine/labs/offline_rl/jax/networks.py)
- [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py](dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py)
- [dopamine/labs/offline_rl/jax/train.py](dopamine/labs/offline_rl/jax/train.py)
- [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py](dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py)
- [tests/dopamine/labs/atari_100k/train_test.py](tests/dopamine/labs/atari_100k/train_test.py)
- [tests/dopamine/labs/offline_rl/jax/offline_agent_test.py](tests/dopamine/labs/offline_rl/jax/offline_agent_test.py)

</details>



This document provides an overview of the specialized research components and experimental extensions available in the Dopamine framework. These extensions build upon the core reinforcement learning functionality to address specific research challenges and incorporate recent advances in the field.

For information about the core agent implementations, see [Agent Implementations](#2). For experiment running basics, see [Experiment Running](#4).

## Atari 100k Benchmark

The Atari 100k benchmark evaluates agents after training on only 100k environment steps (400k frames of interaction), representing a more data-efficient evaluation protocol compared to the traditional 200M frames used in standard Atari benchmarks. This benchmark was introduced in the "Model-based Reinforcement Learning for Atari" paper by Kaiser et al. (2019) and has become a standard for evaluating data-efficient RL algorithms.

Dopamine provides implementations of several state-of-the-art agents for this benchmark:

```mermaid
graph TD
    subgraph "Atari100k Agents"
        FullRainbow["JaxFullRainbowAgent"]
        Atari100kRainbow["Atari100kRainbowAgent"] --> DER["DER \n(Data Efficient Rainbow)"]
        Atari100kRainbow --> OTRainbow["OTRainbow \n(Over-trained Rainbow)"]
        Atari100kRainbow --> DrQ["DrQ \n(Data-regularized Q)"]
        Atari100kRainbow --> DrQEps["DrQ(ε)"]
        
        SPR["SPRAgent"]
    end

    FullRainbow --> Atari100kRainbow
    
    subgraph "Evaluation"
        MaxEpisodeEval["MaxEpisodeEvalRunner"]
        DataEfficientRunner["DataEfficientAtariRunner"]
    end
```

Sources: [dopamine/labs/atari_100k/README.md](), [dopamine/labs/atari_100k/train.py:38-43](), [dopamine/labs/atari_100k/train.py:70-87]()

### Agent Variants

1. **DER (Data Efficient Rainbow)**: An optimized Rainbow agent with parameter settings designed for sample efficiency.
   
2. **OTRainbow (Over-trained Rainbow)**: Based on Kielak (2020), this agent uses longer training on a limited amount of data.
   
3. **DrQ (Data-regularized Q)**: Incorporates image augmentation as a regularization technique to improve sample efficiency.
   
4. **DrQ(ε)**: A variant of DrQ with modified exploration strategy as described in Agarwal et al. (2021).
   
5. **SPR (Self-Predictive Representations)**: Uses self-supervised representation learning to improve sample efficiency.

All Atari 100k agents are built upon the `JaxFullRainbowAgent` with specific optimizations for data efficiency.

Sources: [dopamine/labs/atari_100k/README.md:7-11](), [dopamine/labs/atari_100k/train.py:70-75]()

### Evaluation Method

The Atari 100k benchmark uses a specialized evaluation runner that differs from the standard evaluation in Dopamine:

1. **MaxEpisodeEvalRunner**: Evaluates agents based on a fixed number of episodes rather than a fixed number of steps.
   - Uses 100 evaluation episodes by default
   - Incorporates random no-op starts for evaluation

2. **DataEfficientAtariRunner**: A more optimized runner that ensures precise training step counts and parallel evaluation for faster runs.

Sources: [dopamine/labs/atari_100k/eval_run_experiment.py:26-127](), [dopamine/labs/atari_100k/train.py:108-116]()

### Usage

To run an Atari 100k agent, use the entry point in `dopamine/labs/atari_100k/train.py` with the appropriate configuration file:

```
python -um dopamine.labs.atari_100k.train \
  --base_dir /tmp/dopamine_runs \
  --gin_files dopamine/labs/atari_100k/configs/DER.gin
```

Agent configurations can be found in the `dopamine/labs/atari_100k/configs/` directory.

Sources: [dopamine/labs/atari_100k/README.md:17-25](), [dopamine/labs/atari_100k/train.py:92-117]()

## Offline Reinforcement Learning

Offline RL (or batch RL) focuses on learning policies from fixed datasets of previously collected experiences without further environment interaction. This is particularly important for applications where online interaction is expensive, risky, or impractical.

Dopamine's offline RL extensions provide implementations of several modern offline RL algorithms and components:

```mermaid
graph TD
    subgraph "Offline Agents"
        OD["OfflineDQNAgent"]
        ODR3["OfflineJaxDR3Agent"]
        ORainbow["OfflineJaxRainbowAgent"]
        OCQL["OfflineClassyCQLAgent"]
        RCB["JaxReturnConditionedBCAgent"]
    end
    
    subgraph "Replay System"
        JFR["JaxFixedReplayBuffer"]
        JFRT["JaxFixedReplayBufferTFDS"]
        TRLU["TFDS RLU Datasets"]
        
        JFR --- JFRT
        JFRT --- TRLU
    end
    
    subgraph "Networks"
        PRN["ParameterizedRainbowNetwork"]
        DQNR["JAXDQNNetworkWithRepresentations"]
        IEN["ImpalaEncoder"]
        
        PRN --> IEN
    end
    
    OD --> JFR
    ODR3 --> JFR
    ORainbow --> JFR
    OCQL --> JFRT
    OCQL --> PRN
    RCB --> JFR
```

Sources: [dopamine/labs/offline_rl/jax/train.py:62-105](), [dopamine/labs/offline_rl/jax/networks.py:110-276](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-240]()

### Agent Implementations

1. **OfflineJaxDQNAgent**: Basic DQN agent adapted for offline learning.

2. **OfflineJaxDR3Agent**: Incorporates DR3 (Decorrelate Representation via Regularized Optimization) for better representation learning in offline settings.

3. **OfflineJaxRainbowAgent**: Offline variant of the Rainbow agent.

4. **OfflineClassyCQLAgent**: Combines TD learning with behavioral cloning (similar to Conservative Q-Learning) and supports various distribution representation techniques:
   - Different target types: Q-learning, SARSA, or Monte Carlo returns
   - Various histogram loss functions: HL-Gauss, Two-hot, Binary cross-entropy, or Scalar Q-values

5. **JaxReturnConditionedBCAgent**: Behavioral cloning agent conditioned on expected returns.

Sources: [dopamine/labs/offline_rl/jax/train.py:79-88](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-314](), [tests/dopamine/labs/offline_rl/jax/offline_agent_test.py:73-82]()

### Replay System for Offline RL

Offline RL requires loading pre-collected datasets, which Dopamine handles via:

1. **JaxFixedReplayBuffer**: Loads data from stored transitions.

2. **JaxFixedReplayBufferTFDS**: Integrates with TensorFlow Datasets (TFDS) to load standard offline RL datasets.

3. **RLU TFDS Utilities**: Helper functions for working with RL Unplugged datasets, particularly Atari datasets, including:
   - Converting episodes to transitions
   - Adding return-to-go calculations
   - Creating subsampled datasets
   - Batch processing utilities

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:385-426](), [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:21-188]()

### Network Architectures for Offline RL

1. **ParameterizedRainbowNetwork**: A flexible network architecture supporting:
   - Distributional representations
   - Optional dueling architecture
   - Choice between CNN or IMPALA encoders
   - Return conditioning

2. **ImpalaEncoder**: An encoder architecture based on the IMPALA deep RL agent, featuring:
   - Stacked residual blocks
   - Scalable width parameter
   - Proper representation normalization

Sources: [dopamine/labs/offline_rl/jax/networks.py:110-276](), [dopamine/labs/offline_rl/jax/networks.py:47-83]()

### Usage

To run an offline RL experiment, use the entry point in `dopamine/labs/offline_rl/jax/train.py` with the appropriate configuration:

```
python -um dopamine.labs.offline_rl.jax.train \
  --base_dir /tmp/offline_dopamine_runs \
  --gin_files dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin \
  --agent_name jax_classy_cql \
  --replay_dir /path/to/dataset
```

Sources: [dopamine/labs/offline_rl/jax/train.py:92-154](), [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin]()

## Advanced Network Architectures

Dopamine includes several advanced network architectures designed for reinforcement learning research:

```mermaid
flowchart TD
    subgraph "Network Components"
        direction TB
        Encoders["Encoders"]
        ValueHeads["Value Heads"]
        LossFunctions["Loss Functions"]
        
        Encoders --- ValueHeads
        ValueHeads --- LossFunctions
    end
    
    subgraph "Encoders"
        direction TB
        CNN["CNNEncoder \n(DQN-style)"]
        IMP["ImpalaEncoder \n(Residual blocks)"]
        Stack["Stack \n(Pooling and conv blocks)"]
        
        IMP --> Stack
    end
    
    subgraph "Value Heads"
        direction TB
        Standard["Standard Q-values"]
        Dueling["Dueling Architecture"]
        Distributional["Distributional (C51)"]
        ClassyDist["Classy Distribution"]
    end
    
    subgraph "Loss Functions"
        direction TB
        HL_Gauss["HL_Gauss"]
        TwoHot["TwoHot"]
        BC["BinaryCrossEntropy"]
        Scalar["Scalar Q-values"]
    end
```

Sources: [dopamine/labs/offline_rl/jax/networks.py:85-109](), [dopamine/labs/offline_rl/jax/networks.py:110-132](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:41-46]()

### Key Network Architectures

1. **CNNEncoder**: A standard convolutional encoder similar to the DQN network architecture:
   - Configurable channels, kernels, and strides
   - Scalable width parameter

2. **ImpalaEncoder**: An encoder architecture based on the IMPALA agent:
   - Stacked residual blocks with pooling
   - Better gradient flow for deep networks
   - Scalable width and depth parameters

3. **ParameterizedRainbowNetwork**: A flexible network combining various components:
   - Choice of encoder architecture
   - Optional distributional representation
   - Support for value transformation (histogram losses)
   - Return conditioning for return-based agents

4. **Distributional Representations**:
   - Gaussian histogram loss (HL_Gauss)
   - Two-hot encoding for improved value approximation
   - Binary cross-entropy losses
   - Standard scalar Q-values

Sources: [dopamine/labs/offline_rl/jax/networks.py:85-109](), [dopamine/labs/offline_rl/jax/networks.py:110-132](), [dopamine/labs/offline_rl/jax/networks.py:211-276](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:41-46](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:272-302]()

## Integration with Other Systems

Dopamine's research extensions are designed to integrate with other machine learning frameworks and systems:

1. **TensorFlow Datasets (TFDS)**: Integration with TFDS for loading standard offline RL datasets, particularly from the RL Unplugged collection.

2. **JAX Optimization Libraries**: Uses JAX and Optax for efficient optimization and automatic differentiation.

3. **Gin Configuration**: All research extensions leverage Gin configuration for flexible hyperparameter tuning without code changes.

4. **Checkpoint and Logging System**: Integration with TensorBoard for tracking training progress and visualizing results.

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:385-426](), [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:101-165](), [dopamine/labs/atari_100k/train.py:92-116]()

## Future Directions

The research extensions in Dopamine continue to evolve with the field of reinforcement learning. Some areas of active development include:

1. **More Data-Efficient Algorithms**: Further improvements to sample efficiency in RL agents.

2. **Additional Offline RL Methods**: Implementations of newer offline RL algorithms as they are developed.

3. **Advanced Representation Learning**: Integration of more sophisticated representation learning techniques.

4. **Real-World Applications**: Extensions to handle more complex and realistic environments beyond Atari.

---

# Page: Atari 100k

# Atari 100k

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/labs/atari_100k/README.md](dopamine/labs/atari_100k/README.md)
- [dopamine/labs/atari_100k/atari_100k_runner.py](dopamine/labs/atari_100k/atari_100k_runner.py)
- [dopamine/labs/atari_100k/configs/DER.gin](dopamine/labs/atari_100k/configs/DER.gin)
- [dopamine/labs/atari_100k/configs/DrQ.gin](dopamine/labs/atari_100k/configs/DrQ.gin)
- [dopamine/labs/atari_100k/configs/DrQ_eps.gin](dopamine/labs/atari_100k/configs/DrQ_eps.gin)
- [dopamine/labs/atari_100k/configs/OTRainbow.gin](dopamine/labs/atari_100k/configs/OTRainbow.gin)
- [dopamine/labs/atari_100k/eval_run_experiment.py](dopamine/labs/atari_100k/eval_run_experiment.py)
- [dopamine/labs/atari_100k/train.py](dopamine/labs/atari_100k/train.py)
- [tests/dopamine/labs/atari_100k/train_test.py](tests/dopamine/labs/atari_100k/train_test.py)

</details>



## Purpose and Scope

The Atari 100k benchmark is a data-efficient reinforcement learning evaluation protocol where agents are trained for only 100,000 environment steps (equivalent to 400,000 frames of interaction) and then evaluated. This system represents Dopamine's implementation of various data-efficient RL algorithms designed specifically for this benchmark. It focuses on achieving high performance with limited training samples rather than unlimited environment interactions.

For the implementation of core RL algorithms used as building blocks for these data-efficient variants, see [Agent Implementations](#2).

Sources: [dopamine/labs/atari_100k/README.md:1-45]()

## System Overview

The Atari 100k module in Dopamine implements several state-of-the-art data-efficient reinforcement learning algorithms. It provides specialized components for training, evaluating, and benchmarking agents under the Atari 100k protocol.

```mermaid
graph TD
    subgraph "Atari 100k System"
        Training["train.py<br>Entry Point"] --> Agents
        Training --> Runners
        
        subgraph "Agents"
            A100kAgent["Atari100kRainbowAgent"]
            SPRAgent["SPRAgent"]
        end
        
        subgraph "Runners"
            DEAR["DataEfficientAtariRunner"]
            LegacyRunner["MaxEpisodeEvalRunner"]
            LoggedRunner["LoggedDataEfficientAtariRunner"]
        end
        
        subgraph "Configurations"
            DERConfig["DER.gin"]
            DrQConfig["DrQ.gin"]
            DrQEpsConfig["DrQ_eps.gin"]
            OTRainbowConfig["OTRainbow.gin"]
        end
        
        Configurations --> Training
    end
    
    CoreDopamine["Core Dopamine Framework"] --> Agents
    CoreDopamine --> Runners
```

The system consists of three main components:
1. **Agents**: Specialized agent implementations for data-efficient learning
2. **Runners**: Custom experiment runners that enforce the 100k step limit and proper evaluation
3. **Configurations**: Pre-defined gin configuration files for different algorithmic approaches

Sources: [dopamine/labs/atari_100k/train.py:15-121](), [dopamine/labs/atari_100k/README.md:1-45]()

## Supported Data-Efficient Agents

The Atari 100k framework supports several agent types that have been specifically optimized for data-efficient learning:

| Agent Name | Description | Key Features |
|------------|-------------|--------------|
| DER | Data Efficient Rainbow | Modified Rainbow agent with adjusted hyperparameters and update frequency |
| OTRainbow | Over-trained Rainbow | Rainbow variant that performs multiple updates per step (8x) |
| DrQ | Data-regularized Q | Uses data augmentation to improve sample efficiency |
| DrQ(ε) | DrQ with epsilon exploration | Variant of DrQ with different exploration strategy |
| SPR | Self-Predictive Representations | Uses self-supervised representation learning |

All agents (except SPR) are based on the `Atari100kRainbowAgent` class, which extends the full Rainbow implementation with data-efficiency improvements.

```mermaid
graph TD
    JaxDQNAgent["JaxDQNAgent"] --> JaxRainbowAgent["JaxRainbowAgent"]
    JaxRainbowAgent --> JaxFullRainbowAgent["JaxFullRainbowAgent"]
    JaxFullRainbowAgent --> Atari100kRainbowAgent["Atari100kRainbowAgent"]
    
    subgraph "Agent Variants"
        DER["DER<br>data_augmentation=False"]
        OTRainbow["OTRainbow<br>num_updates_per_train_step=8"]
        DrQ["DrQ<br>data_augmentation=True"]
        DrQEps["DrQ(ε)<br>epsilon_train=0.01"]
    end
    
    Atari100kRainbowAgent --> DER
    Atari100kRainbowAgent --> OTRainbow
    Atari100kRainbowAgent --> DrQ
    Atari100kRainbowAgent --> DrQEps
    
    JaxDQNAgent --> SPRAgent["SPRAgent<br>(Separate implementation)"]
```

### Key Parameter Differences

The table below highlights the key parameter differences between the agent variants:

| Parameter | DER | OTRainbow | DrQ | DrQ(ε) |
|-----------|-----|-----------|-----|--------|
| `update_horizon` | 10 | 3 | 10 | 10 |
| `min_replay_history` | 1,600 | 20,000 | 1,600 | 1,600 |
| `update_period` | 1 | 1 | 1 | 1 |
| `target_update_period` | 2,000 | 500 | 1 | 1 |
| `epsilon_train` | 0.01 | 0.01 | 0.1 | 0.01 |
| `epsilon_decay_period` | 2,000 | 50,000 | 5,000 | 5,000 |
| `noisy` | True | False | False | False |
| `distributional` | True | True | False | False |
| `num_updates_per_train_step` | 1 | 8 | 1 | 1 |
| `data_augmentation` | False | False | True | True |

Sources: [dopamine/labs/atari_100k/configs/DER.gin:1-50](), [dopamine/labs/atari_100k/configs/OTRainbow.gin:1-51](), [dopamine/labs/atari_100k/configs/DrQ.gin:1-50](), [dopamine/labs/atari_100k/configs/DrQ_eps.gin:1-51]()

## Runner System

The Atari 100k module introduces specialized runners to handle the unique requirements of the data-efficient RL evaluation protocol.

### DataEfficientAtariRunner

The primary runner in the Atari 100k system is the `DataEfficientAtariRunner`, which enforces a strict cap on the number of training steps and provides parallel evaluation capabilities.

```mermaid
flowchart TD
    RunExperiment["run_experiment()"] --> RunIterations["Run 10 Iterations"]
    RunIterations --> RunOneIteration["_run_one_iteration()"]
    RunOneIteration --> TrainPhase["_run_train_phase()"]
    TrainPhase --> EvalPhase["_run_eval_phase()"]
    
    TrainPhase --> RunParallel["_run_parallel()<br>Training Environments"]
    EvalPhase --> RunParallelEval["_run_parallel()<br>Evaluation Environments"]
    
    RunParallel --> CollectExperience["Collect Experiences"]
    CollectExperience --> AgentUpdate["Agent Updates"]
    
    RunParallelEval --> CollectEpisodes["Collect 100 Episodes"]
    CollectEpisodes --> ComputeMetrics["Compute Metrics"]
```

Key features of `DataEfficientAtariRunner`:

1. **Strict Step Counting**: Ensures exactly 100k environment steps (400k frames) are used for training
2. **Parallel Environments**: Supports running multiple environments in parallel for more efficient evaluation
3. **Episode-Based Evaluation**: Evaluates agents based on 100 complete episodes after training
4. **No-op Starts**: Implements random no-op starts at the beginning of episodes for more robust evaluation

The runner also handles:
- Checkpointing and logging of experiment progress
- Computing and reporting normalized scores for cross-game comparison (optional)
- Integration with TensorBoard for visualizing training progress

Sources: [dopamine/labs/atari_100k/atari_100k_runner.py:46-621]()

### Legacy MaxEpisodeEvalRunner

For compatibility and simpler debugging, the system also includes a legacy runner (`MaxEpisodeEvalRunner`) that doesn't use parallel evaluation environments. This runner is easier to understand but slower and doesn't guarantee that a precise number of training steps will be collected.

Sources: [dopamine/labs/atari_100k/eval_run_experiment.py:15-127](), [dopamine/labs/atari_100k/train.py:44-57]()

## Training and Evaluation Process

The Atari 100k training and evaluation process follows a specific protocol to ensure reproducibility and fair comparison across implementations.

```mermaid
graph TD
    Start["Start Experiment"] --> CreateAgent["Create Agent<br>create_agent()"]
    CreateAgent --> CreateRunner["Create Runner<br>DataEfficientAtariRunner"]
    CreateRunner --> RunExperiment["Run Experiment<br>run_experiment()"]
    
    RunExperiment --> TrainPhase["Train Phase<br>Collect 100k steps<br>(400k frames)"]
    TrainPhase --> EvalPhase["Evaluation Phase<br>Run 100 episodes"]
    EvalPhase --> LogResults["Log Results<br>Average returns"]
    LogResults --> NextIter["Next Iteration?"]
    NextIter -->|"Yes"| TrainPhase
    NextIter -->|"No"| End["End Experiment"]
    
    subgraph "Environment Interaction"
        Environment -->|"obs"| Agent
        Agent -->|"action"| Environment
        Environment -->|"reward"| Agent
        Agent --> UpdateNetwork["Update Network<br>with Data Augmentation"]
    end
```

### Training Configuration

The training process has several standardized settings across all agents:

- **Training Steps**: 100,000 environment steps (400,000 frames)
- **Maximum Episode Length**: 27,000 steps per episode
- **Evaluation Protocol**: 100 complete episodes after training
- **Replay Buffer Size**: 1,000,000 transitions (effectively unbounded)
- **Batch Size**: 32 transitions per update
- **No Sticky Actions**: The benchmark specifically disables sticky actions

Sources: [dopamine/labs/atari_100k/train.py:15-121](), [dopamine/labs/atari_100k/configs/DER.gin:35-49]()

## Usage and Configuration

To run an Atari 100k experiment, use the `train.py` entry point with the appropriate gin configuration file:

```bash
python -um dopamine.labs.atari_100k.train \
  --base_dir /tmp/dopamine_runs \
  --gin_files dopamine/labs/atari_100k/configs/DER.gin
```

You can select which agent to run through the `--agent` flag:

```bash
python -um dopamine.labs.atari_100k.train \
  --base_dir /tmp/dopamine_runs \
  --gin_files dopamine/labs/atari_100k/configs/DER.gin \
  --agent DER
```

Available agents include: `DER`, `DrQ`, `OTRainbow`, `DrQ_eps`, and `SPR`.

Sources: [dopamine/labs/atari_100k/README.md:16-25](), [dopamine/labs/atari_100k/train.py:38-48]()

## Performance Considerations

When running Atari 100k experiments, there are several important considerations:

1. **Runner Selection**: The legacy runner (`MaxEpisodeEvalRunner`) is easier to understand but slower and less precise than `DataEfficientAtariRunner`.

2. **Parallel Evaluation**: Using parallel evaluation environments (`parallel_eval=True`) significantly speeds up the evaluation phase but requires more memory.

3. **Random Seed**: The random seed is set based on the run number (`--run_number` flag) to ensure reproducibility across experiments.

4. **Normalized Scores**: For comparing performance across different games, the system can log normalized scores that account for different score ranges in different games.

Sources: [dopamine/labs/atari_100k/train.py:44-57](), [dopamine/labs/atari_100k/atari_100k_runner.py:57-79]()

## References

The Atari 100k benchmark and the agents implemented in this system are based on several academic papers:

1. **DER** (Data Efficient Rainbow): "When to use parametric models in reinforcement learning?" (van Hasselt et al., 2019)
2. **OTRainbow** (Over-trained Rainbow): "Importance of using appropriate baselines for evaluation of data-efficiency in deep reinforcement learning for Atari" (Kielak, 2020)
3. **DrQ** (Data-regularized Q): "Image Augmentation Is All You Need: Regularizing Deep Reinforcement Learning from Pixels" (Yarats et al., 2020)
4. **DrQ(ε)**: "Deep Reinforcement Learning at the Edge of the Statistical Precipice" (Agarwal et al., 2021)
5. **SPR** (Self-Predictive Representations): Implemented as a specialized agent type

The original Atari 100k benchmark was introduced in "Model-based reinforcement learning for Atari" (Kaiser et al., 2019).

Sources: [dopamine/labs/atari_100k/README.md:26-44]()

---

# Page: Offline RL

# Offline RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin](dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin)
- [dopamine/labs/offline_rl/jax/networks.py](dopamine/labs/offline_rl/jax/networks.py)
- [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py](dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py)
- [dopamine/labs/offline_rl/jax/train.py](dopamine/labs/offline_rl/jax/train.py)
- [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py](dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py)
- [tests/dopamine/labs/offline_rl/jax/offline_agent_test.py](tests/dopamine/labs/offline_rl/jax/offline_agent_test.py)

</details>



This document provides an overview of the Offline Reinforcement Learning (Offline RL) implementation in Dopamine. Offline RL focuses on learning policies from fixed datasets without additional environment interaction, unlike traditional online RL. This system enables researchers to train and evaluate RL agents using pre-collected datasets, which is particularly useful for scenarios where environment interaction is expensive or impractical.

## 1. Overview

Offline RL (also known as batch RL) differs from traditional RL in that the agent cannot interact with the environment to collect new experiences. Instead, it learns entirely from a fixed dataset of previously collected transitions. Dopamine's implementation focuses on JAX-based agents designed to work with fixed replay buffers populated from external data sources.

```mermaid
graph TD
    subgraph "Offline RL System Architecture"
        OfflineAgents["Offline Agents"] --> FixedReplay["Fixed Replay Buffer"]
        OfflineAgents --> Networks["Network Architectures"]
        FixedReplay --> DataSources["Data Sources"]
        DataSources --> TFDS["TFDS/RLU Datasets"]
        DataSources --> FixedData["Fixed Replay Data"]
        Runner["FixedReplayRunner"] --> OfflineAgents
    end
```

Sources: [dopamine/labs/offline_rl/jax/train.py:15-158](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:15-460]()

## 2. Agent Implementations

Dopamine provides several offline RL agent implementations, each with different characteristics and learning approaches.

### 2.1 Agent Types

```mermaid
graph TD
    subgraph "Offline Agent Hierarchy"
        OfflineJaxDQN["OfflineJaxDQNAgent"] --> JaxDQN["JaxDQNAgent"]
        OfflineJaxDR3["OfflineJaxDR3Agent"] --> OfflineJaxDQN
        OfflineJaxRainbow["OfflineJaxRainbowAgent"] --> OfflineJaxDQN
        ReturnConditionedBC["JaxReturnConditionedBCAgent"] --> OfflineJaxDQN
        OfflineClassyCQL["OfflineClassyCQLAgent"] --> FullRainbow["JaxFullRainbowAgent"]
    end
```

Sources: [dopamine/labs/offline_rl/jax/train.py:37-43](), [dopamine/labs/offline_rl/jax/train.py:79-88]()

The key agent implementations include:

| Agent | Description | Base Class | Key Features |
|-------|-------------|------------|-------------|
| `OfflineJaxDQNAgent` | Basic offline DQN agent | `JaxDQNAgent` | Fixed replay buffer, basic Q-learning |
| `OfflineJaxDR3Agent` | DR3 regularized agent | `OfflineJaxDQNAgent` | DR3 regularization to prevent OOD errors |
| `OfflineJaxRainbowAgent` | Rainbow variant for offline RL | `OfflineJaxDQNAgent` | Distributional RL, double Q-learning |
| `JaxReturnConditionedBCAgent` | Behavior cloning agent | `OfflineJaxDQNAgent` | Conditions on expected returns |
| `OfflineClassyCQLAgent` | CQL-based agent | `JaxFullRainbowAgent` | Multiple loss functions, CQL regularization |

Sources: [dopamine/labs/offline_rl/jax/train.py:62-105](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-431]()

### 2.2 OfflineClassyCQLAgent

The `OfflineClassyCQLAgent` is one of the more sophisticated implementations, combining Conservative Q-Learning with classification-based distributional RL. It supports multiple target types and loss functions.

```mermaid
graph TD
    subgraph "OfflineClassyCQLAgent Components"
        Agent["OfflineClassyCQLAgent"] --> TargetTypes["Target Types"]
        Agent --> LossFunctions["Loss Functions"]
        Agent --> NetworkDef["ParameterizedRainbowNetwork"]
        
        TargetTypes --> MAXQ["MAXQ (Q-learning)"]
        TargetTypes --> SARSA["SARSA"]
        TargetTypes --> MC["Monte Carlo (RTG)"]
        
        LossFunctions --> HLGauss["HL_GAUSS"]
        LossFunctions --> TwoHot["TWO_HOT"]
        LossFunctions --> BCE["BINARY_CROSSENTROPY"]
        LossFunctions --> Scalar["SCALAR"]
    end
```

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:41-51](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-431]()

Key features of the `OfflineClassyCQLAgent`:

- **Target Types** (line 48-51): 
  - `MAXQ`: Standard Q-learning with max operator
  - `SARSA`: Using next state-action pairs
  - `MC`: Using return-to-go values for Monte Carlo targets

- **Loss Functions** (line 41-46):
  - `HL_GAUSS`: Gaussian histogram loss
  - `TWO_HOT`: Two-hot encoding loss
  - `SCALAR`: Standard scalar Q-values
  - `BINARY_CROSSENTROPY`: Binary cross entropy loss

- The agent uses a combination of TD learning, behavior cloning, and conservative Q-learning to prevent overestimation when learning from offline data.

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:208-431]()

## 3. Data Handling

Offline RL relies heavily on pre-collected datasets. Dopamine provides two primary approaches for data handling.

### 3.1 Fixed Replay Buffer

The `JaxFixedReplayBuffer` loads and manages transitions from pre-stored replay data. Unlike traditional replay buffers that are updated during training, this buffer remains fixed with the pre-collected dataset.

### 3.2 TFDS Integration

For larger datasets, Dopamine integrates with TensorFlow Datasets (TFDS) through `JaxFixedReplayBufferTFDS`, which streams data from RLU (Reinforcement Learning Unplugged) datasets without loading the entire dataset into memory.

```mermaid
graph TD
    subgraph "Data Handling System"
        OfflineAgent["Offline Agent"] --> BufferType["Buffer Type"]
        BufferType --> FixedReplay["JaxFixedReplayBuffer"]
        BufferType --> TFDS["JaxFixedReplayBufferTFDS"]
        
        TFDS --> TFDSUtils["TFDS Atari Utils"]
        TFDSUtils --> DatasetLoader["create_atari_ds_loader()"]
        TFDSUtils --> BatchToTransition["BatchToTransition"]
        
        FixedReplay --> DataDir["Replay Data Directory"]
    end
```

Sources: [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:15-188](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:385-426]()

The TFDS integration includes several key components:

- `BatchToTransition`: Converts batched data into RL transitions (s, a, r, s', a')
- `create_atari_ds_loader()`: Creates a dataset loader for Atari games
- `build_tfds_replay()`: Builds a TFDS replay buffer with proper stacking and horizon

Sources: [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:21-59](), [dopamine/labs/offline_rl/rlu_tfds/tfds_atari_utils.py:167-188]()

## 4. Network Architectures

Dopamine's offline RL implementation includes specialized network architectures designed for offline learning.

### 4.1 Key Network Types

```mermaid
graph TD
    subgraph "Network Architectures"
        Networks --> JAXDQNWithRep["JAXDQNNetworkWithRepresentations"]
        Networks --> ImpalaWithRep["ImpalaNetworkWithRepresentations"]
        Networks --> ParameterizedRainbow["ParameterizedRainbowNetwork"]
        
        JAXDQNWithRep --> NetworkType["NetworkType"]
        ImpalaWithRep --> NetworkType
        ParameterizedRainbow --> ClassyNetworkType["ClassyNetworkType"]
        
        ParameterizedRainbow --> Encoders["Encoders"]
        Encoders --> CNNEncoder["CNNEncoder"]
        Encoders --> ImpalaEncoder["ImpalaEncoder"]
    end
```

Sources: [dopamine/labs/offline_rl/jax/networks.py:15-277]()

The main network components include:

1. **Network Types**:
   - `NetworkType`: Standard namedtuple with q_values and representation fields
   - `ClassyNetworkType`: Extended namedtuple with additional logits and probabilities fields

2. **Network Implementations**:
   - `JAXDQNNetworkWithRepresentations`: Standard Nature DQN architecture that also outputs the penultimate layer representation
   - `ImpalaNetworkWithRepresentations`: Impala-style network with residual blocks
   - `ParameterizedRainbowNetwork`: Flexible network for distributional RL with support for different encoders

3. **Encoders**:
   - `CNNEncoder`: Convolutional encoder based on DQN architecture
   - `ImpalaEncoder`: Encoder based on the IMPALA architecture
   - `Stack`: Building block for residual networks used in the IMPALA encoder

Sources: [dopamine/labs/offline_rl/jax/networks.py:28-31](), [dopamine/labs/offline_rl/jax/networks.py:176-208](), [dopamine/labs/offline_rl/jax/networks.py:132-172](), [dopamine/labs/offline_rl/jax/networks.py:212-276]()

### 4.2 Return Conditioning

One notable feature is the ability to condition networks on expected returns:

```python
def transform_and_concat_return(x, return_to_condition):
  """Transforms and concatenates the return to the image."""
  transformed_reward = jnp.log(jnp.abs(return_to_condition) + 1) / 20.0
  transformed_reward *= jnp.sign(return_to_condition)
  tiled_reward = jnp.tile(transformed_reward, [*x.shape[:-1], 1])
  return jnp.concatenate([x, tiled_reward], axis=-1)
```

This is particularly useful for the `JaxReturnConditionedBCAgent` which conditions its policy on expected returns.

Sources: [dopamine/labs/offline_rl/jax/networks.py:39-44]()

## 5. Training and Evaluation

The training process for offline RL agents follows a different pattern from online agents, focusing entirely on learning from fixed datasets without environment interaction.

### 5.1 Training Process

```mermaid
flowchart TD
    subgraph "Offline Training Process"
        Init["Initialize Agent"] --> LoadData["Load Fixed Dataset"]
        LoadData --> SampleBatch["Sample Batch from Dataset"]
        SampleBatch --> ComputeTarget["Compute Target Values"]
        ComputeTarget --> UpdateNetwork["Update Network Parameters"]
        UpdateNetwork --> CheckSync["Check for Target Network Sync"]
        CheckSync --> SampleBatch
    end
```

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:315-383]()

The training function in `OfflineClassyCQLAgent` illustrates the core training logic:

1. Sample a batch of transitions from the fixed replay buffer
2. Preprocess states and next states
3. Compute target values based on the chosen target type (MAXQ, SARSA, or MC)
4. Update the network parameters using the chosen loss function
5. Periodically sync the target network parameters
6. Log training statistics

Sources: [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:315-383](), [dopamine/labs/offline_rl/jax/offline_classy_cql_agent.py:119-205]()

### 5.2 Configuration Options

Dopamine uses Gin for configuration. Key configuration options for offline RL include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `target_type` | Type of target to use (MAXQ, SARSA, MC) | MAXQ |
| `hl_loss_type` | Type of loss function | HL_GAUSS |
| `td_coefficient` | Weight for TD error | 1.0 |
| `bc_coefficient` | Weight for behavior cloning loss | 0.1 |
| `use_tfds` | Whether to use TFDS for data loading | True |
| `replay_dir` | Directory containing replay data | None |

Sources: [dopamine/labs/offline_rl/jax/configs/jax_classy_cql.gin:1-50](), [dopamine/labs/offline_rl/jax/train.py:45-56]()

## 6. Running Experiments

The entry point for running offline RL experiments is `train.py`, which sets up the agent, data loading, and experimental configuration.

```mermaid
flowchart TD
    subgraph "Experiment Flow"
        Args["Parse Arguments"] --> CreateDir["Create Replay Directory"]
        CreateDir --> LoadGin["Load Gin Configs"]
        LoadGin --> CreateAgent["Create Offline Agent"]
        CreateAgent --> RunExperiment["Run Experiment"]
        
        subgraph "Agent Creation"
            AgentName["Select Agent Type"] --> ReplayDir["Set Replay Data Dir"]
            ReplayDir --> InitAgent["Initialize Agent"]
        end
    end
```

Sources: [dopamine/labs/offline_rl/jax/train.py:123-152]()

The main steps for running an experiment are:

1. Select an agent type (e.g., 'jax_dqn', 'jax_dr3', 'jax_rainbow', 'jax_classy_cql')
2. Specify the replay data directory
3. Load Gin configuration files
4. Create the agent with appropriate parameters
5. Initialize the `FixedReplayRunner`
6. Run the experiment

Sources: [dopamine/labs/offline_rl/jax/train.py:37-43](), [dopamine/labs/offline_rl/jax/train.py:62-105](), [dopamine/labs/offline_rl/jax/train.py:123-152]()

## 7. Conclusion

Dopamine's Offline RL system provides a flexible framework for experimenting with offline reinforcement learning algorithms. It includes implementations of several state-of-the-art approaches like CQL and DR3, along with utilities for working with fixed datasets and pre-collected experiences. The system is designed to be modular, allowing researchers to easily implement and test new offline RL algorithms.

For information about other research extensions in Dopamine, see [Research Extensions](#6), [Atari 100k](#6.1), and [Advanced Network Architectures](#6.3).

---

# Page: Advanced Network Architectures

# Advanced Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dopamine/jax/replay_memory/accumulator.py](dopamine/jax/replay_memory/accumulator.py)
- [dopamine/jax/replay_memory/elements.py](dopamine/jax/replay_memory/elements.py)
- [dopamine/jax/replay_memory/replay_buffer.py](dopamine/jax/replay_memory/replay_buffer.py)
- [dopamine/jax/replay_memory/samplers.py](dopamine/jax/replay_memory/samplers.py)
- [dopamine/jax/replay_memory/sum_tree.py](dopamine/jax/replay_memory/sum_tree.py)
- [dopamine/labs/moes/README.md](dopamine/labs/moes/README.md)
- [dopamine/labs/moes/agents/dqn_moe_agent.py](dopamine/labs/moes/agents/dqn_moe_agent.py)
- [dopamine/labs/moes/agents/full_rainbow_moe_agent.py](dopamine/labs/moes/agents/full_rainbow_moe_agent.py)
- [dopamine/labs/moes/agents/losses.py](dopamine/labs/moes/agents/losses.py)
- [dopamine/labs/moes/agents/rainbow_100k_moe_agent.py](dopamine/labs/moes/agents/rainbow_100k_moe_agent.py)
- [dopamine/labs/moes/agents/types.py](dopamine/labs/moes/agents/types.py)
- [dopamine/labs/moes/architectures/moe.py](dopamine/labs/moes/architectures/moe.py)
- [dopamine/labs/moes/architectures/networks.py](dopamine/labs/moes/architectures/networks.py)
- [dopamine/labs/moes/architectures/routers.py](dopamine/labs/moes/architectures/routers.py)
- [dopamine/labs/moes/architectures/softmoe.py](dopamine/labs/moes/architectures/softmoe.py)
- [dopamine/labs/moes/architectures/types.py](dopamine/labs/moes/architectures/types.py)
- [dopamine/labs/redo/weight_recyclers.py](dopamine/labs/redo/weight_recyclers.py)

</details>



This page documents specialized neural network architectures implemented in Dopamine for reinforcement learning research. These architectures go beyond standard neural networks to provide improved parameter efficiency, scalability, and performance. This document focuses on two key advanced architectures: Mixture of Experts (MoE) and Weight Recycling.

For information about specific agent implementations using these architectures, see [Agent Implementations](#2), and for information about data-efficient architectures specifically designed for the Atari 100k benchmark, see [Atari 100k](#6.1).

## Mixture of Experts (MoE)

Mixture of Experts (MoE) is a neural network architecture that routes input to specialized sub-networks (experts) and combines their outputs. MoEs enable scaling the parameter count of neural networks without increasing the computational cost proportionally, as only a subset of experts is active for each input.

### MoE Architecture Overview

```mermaid
flowchart TD
    subgraph "MoE Architecture"
        Input["Input Tokens"] --> Router["Router"]
        Router --> |"Dispatching Weights"| E1["Expert 1"]
        Router --> |"Dispatching Weights"| E2["Expert 2"]
        Router --> |"Dispatching Weights"| E3["Expert 3"]
        E1 --> |"Expert Output"| Combiner["Combiner"]
        E2 --> |"Expert Output"| Combiner
        E3 --> |"Expert Output"| Combiner
        Combiner --> Output["Output"]
    end
```

Sources:
- [dopamine/labs/moes/architectures/moe.py:16-127]()
- [dopamine/labs/moes/architectures/softmoe.py:16-146]()

### Key Components

#### 1. Routers

Routers determine which experts should process each input token and with what weight. Dopamine implements several routing strategies:

```mermaid
classDiagram
    class Router {
        +__call__(x, num_experts, k, key) RouterReturn
    }
    class TopKRouter {
        +k: int
        +num_experts: int
        +noisy_routing: bool
        +noise_std: float
        +__call__(x, num_experts, k, key) RouterReturn
    }
    class RandomRouter {
        +num_experts: int
        +k: int
        +__call__(x, num_experts, k, key) RouterReturn
    }
    Router <|-- TopKRouter
    Router <|-- RandomRouter
```

Sources:
- [dopamine/labs/moes/architectures/routers.py:16-112]()

#### 2. MoE Types

Dopamine implements different MoE variants:

| MoE Type | Description | Implementation |
|----------|-------------|----------------|
| Standard MoE | Basic MoE with top-k expert selection | `MoE` class |
| SoftMoE | Uses soft dispatching with all experts | `SoftMoE` class |
| Baseline | Regular network without experts | Used as comparison |
| Simplicial Embedding | Uses simplicial geometry | Special handling in network classes |

Sources:
- [dopamine/labs/moes/architectures/moe.py:29-127]()
- [dopamine/labs/moes/architectures/softmoe.py:32-146]()
- [dopamine/labs/moes/architectures/networks.py:139-146]()

#### 3. Experts

Experts are the specialized sub-networks that process the data. Dopamine provides two main types:

```mermaid
classDiagram
    class ExpertModel {
        +expert_hidden_size: int
        +rng_key: jax.Array
        +maintain_token_size: bool
        +noisy: bool
        +eval_mode: bool
        +__call__(x)
    }
    class BigExpertModel {
        +expert_hidden_size: int
        +rng_key: jax.Array
        +maintain_token_size: bool
        +noisy: bool
        +eval_mode: bool
        +nn_scale: int
        +num_actions: int
        +encoder_type: str
        +__call__(x)
    }
```

Sources:
- [dopamine/labs/moes/architectures/networks.py:34-128]()

### MoE Network Implementations

Dopamine provides several MoE network implementations for reinforcement learning:

1. **ImpalaMoE**: Based on the Impala architecture with MoE additions
2. **NatureDQNMoE**: Based on the Nature DQN CNN with MoE additions
3. **FullRainbowMoENetwork**: Complete Rainbow algorithm with MoE components

```mermaid
flowchart TD
    subgraph "Network Architecture"
        direction LR
        Input["Input State"] --> Encoder["CNN Encoder"]
        Encoder --> MoERouting["MoE Routing Layer\n(TopKRouter/SoftMoE)"]
        MoERouting --> |"Route 1"| Expert1["Expert1\n(ExpertModel)"]
        MoERouting --> |"Route 2"| Expert2["Expert2\n(ExpertModel)"]
        MoERouting --> |"Route N"| ExpertN["ExpertN\n(ExpertModel)"]
        Expert1 --> Combiner["Output Combiner"]
        Expert2 --> Combiner
        ExpertN --> Combiner
        Combiner --> DenseLayer["Final Dense Layer"]
        DenseLayer --> QValues["Q-Values / Policy"]
    end
```

Sources:
- [dopamine/labs/moes/architectures/networks.py:194-321]()
- [dopamine/labs/moes/architectures/networks.py:324-457]()
- [dopamine/labs/moes/architectures/networks.py:493-667]()

### Routing Types and Mechanisms

Dopamine supports different routing strategies in MoE networks:

| Routing Type | Description | Class Enum |
|--------------|-------------|------------|
| PER_PIXEL | Routes each pixel/element separately | `RoutingType.PER_PIXEL` |
| PER_FEATUREMAP | Routes entire feature maps together | `RoutingType.PER_FEATUREMAP` |
| PER_SAMPLE | Routes the entire input sample together | `RoutingType.PER_SAMPLE` |
| PER_PATCH | Routes image patches separately | `RoutingType.PER_PATCH` |

Sources:
- [dopamine/labs/moes/architectures/networks.py:130-146]()

### Data Flow and Return Types

MoE components use specialized data structures to handle the routing information and outputs:

```mermaid
classDiagram
    class RouterReturn {
        +output: jax.Array
        +probabilities: jax.Array
        +top_expert_weights: jax.Array
        +top_experts: jax.Array
    }
    class MoEModuleReturn {
        +values: jax.Array
        +router_out: RouterReturn
        +experts_hidden: jax.Array
    }
    class MoENetworkReturn {
        +q_values: jax.Array
        +moe_out: MoEModuleReturn
        +logits: jax.Array
        +probabilities: jax.Array
        +hidden_act: jax.Array
    }
    class BaselineNetworkReturn {
        +q_values: jax.Array
        +hidden_act: jax.Array
        +logits: jax.Array
        +probabilities: jax.Array
    }
    MoEModuleReturn *-- RouterReturn
    MoENetworkReturn *-- MoEModuleReturn
```

Sources:
- [dopamine/labs/moes/architectures/types.py:15-127]()

### Integration with RL Agents

MoE architectures are integrated into Dopamine's RL agents with specialized agent implementations:

1. **JaxFullRainbowMoEAgent**: Full Rainbow agent with MoE networks
2. **Atari100kRainbowMoEAgent**: Atari 100k benchmark agent with MoE networks 
3. **DQNMoEAgent**: Standard DQN agent with MoE networks

These agents use specialized training procedures that include MoE-specific loss functions for load balancing and routing optimization.

Sources:
- [dopamine/labs/moes/agents/full_rainbow_moe_agent.py:16-399]()
- [dopamine/labs/moes/agents/rainbow_100k_moe_agent.py:16-327]()
- [dopamine/labs/moes/agents/dqn_moe_agent.py:16-451]()

### MoE Auxiliary Losses

MoE networks include auxiliary losses to ensure balanced expert utilization:

1. **Entropy Loss**: Maximizes entropy of expert assignment for load balancing
2. **Importance Loss**: Minimizes variance in expert utilization
3. **Load Loss**: Ensures balanced expert workload distribution

Sources:
- [dopamine/labs/moes/agents/losses.py:16-218]()
- [dopamine/labs/moes/agents/types.py:15-130]()

## Weight Recycling (ReDo)

Weight Recycling, also known as ReDo, is a technique to reinitialize parts of the network corresponding to "dead" neurons during training. This improves training efficiency by reactivating parts of the network that are no longer contributing to learning.

### Weight Recycling Process

```mermaid
flowchart TD
    subgraph "Weight Recycling Process"
        Detect["Detect Dead Neurons"] --> Mask["Create Masks for\nIncoming/Outgoing Weights"]
        Mask --> Reinit["Reinitialize Weights\n(Random or Zero)"]
        Reinit --> ResetOpt["Reset Optimizer State\nfor Recycled Weights"]
        ResetOpt --> Continue["Continue Training"]
    end
```

Sources:
- [dopamine/labs/redo/weight_recyclers.py:15-746]()

### Dead Neuron Detection

Dead neurons are detected through various scoring mechanisms:

```mermaid
flowchart LR
    subgraph "Dead Neuron Detection"
        direction TB
        Input["Layer Activations"] --> Score["Compute\nNeuron Scores"]
        Score --> Threshold["Apply Dead Neuron\nThreshold"]
        Threshold --> DeadMask["Generate Dead\nNeuron Mask"]
    end
```

The base implementation uses average absolute activation values as the score metric. Neurons with scores below a threshold are considered dead.

Sources:
- [dopamine/labs/redo/weight_recyclers.py:302-326]()

### Recycler Implementations

Dopamine provides several weight recycling implementations:

| Recycler | Description |
|----------|-------------|
| `BaseRecycler` | Base class for weight recycling |
| `LayerReset` | Resets entire layers periodically |
| `NeuronRecycler` | Recycles individual dead neurons |
| `NeuronRecyclerScheduled` | Scheduled recycling with different strategies |

Sources:
- [dopamine/labs/redo/weight_recyclers.py:125-193]()
- [dopamine/labs/redo/weight_recyclers.py:330-389]()
- [dopamine/labs/redo/weight_recyclers.py:392-697]()
- [dopamine/labs/redo/weight_recyclers.py:700-746]()

### Reinitialization Strategies

Dead neuron weights can be reinitialized using different strategies:

1. **Random Reinitialization**: Weights are reset to new random values
   - With optional weight scaling based on non-recycled neurons
2. **Zero Reinitialization**: Weights are reset to zero

```mermaid
flowchart TD
    subgraph "Weight Reinitialization"
        deadNeuron["Dead Neuron Detected"] --> createMasks["Create Weight Masks"]
        createMasks --> resetIncoming["Reset Incoming Weights\n(Random)"]
        createMasks --> resetOutgoing["Reset Outgoing Weights\n(Random or Zero)"]
        resetIncoming --> resetBias["Reset Neuron Bias\nto Zero"]
        resetOutgoing --> resetBias
        resetBias --> resetOptState["Reset Optimizer State\nfor Recycled Weights"]
    end
```

Sources:
- [dopamine/labs/redo/weight_recyclers.py:56-111]()
- [dopamine/labs/redo/weight_recyclers.py:474-565]()

### Scheduled Recycling

`NeuronRecyclerScheduled` implements more sophisticated recycling strategies:

| Strategy | Description |
|----------|-------------|
| `redo` | Standard ReDo approach based on activation magnitude |
| `random` | Randomly select neurons to recycle |
| `redo_inverted` | Recycle neurons with highest activations |
| `cbp` | Continual Backprop-style recycling |

The recycling rate is often scheduled to decrease over time, allowing for more stability later in training.

Sources:
- [dopamine/labs/redo/weight_recyclers.py:700-746]()

### Integration with Training Loop

Weight recycling is integrated into the training loop through these key steps:

1. Collect intermediate activations during forward pass
2. Periodically check if recycling should occur based on step count
3. Compute neuron scores and identify dead neurons
4. Create masks for incoming and outgoing weights of dead neurons
5. Reinitialize weights according to the selected strategy
6. Reset optimizer state for recycled weights
7. Continue training with the recycled network

Sources:
- [dopamine/labs/redo/weight_recyclers.py:165-194]()
- [dopamine/labs/redo/weight_recyclers.py:467-567]()

## Memory and Sampling Systems

Both MoE and Weight Recycling architectures are supported by Dopamine's efficient memory and sampling systems:

### Replay Memory

The replay buffer system provides efficient storage and retrieval of experiences, with features like:

1. Compression of stored states
2. Prioritized experience replay using sum trees
3. Efficient sampling for batched learning

```mermaid
classDiagram
    class ReplayBuffer {
        +add(transition)
        +sample(size)
        +update(keys, priorities)
    }
    class SamplingDistribution {
        +add(key)
        +update(keys)
        +remove(key)
        +sample(size)
    }
    class UniformSamplingDistribution {
        +sample(size)
    }
    class PrioritizedSamplingDistribution {
        +priority_exponent: float
        +max_capacity: int
        +_sum_tree: SumTree
        +sample(size)
    }
    ReplayBuffer --> SamplingDistribution: uses
    SamplingDistribution <|-- UniformSamplingDistribution
    SamplingDistribution <|-- PrioritizedSamplingDistribution
    PrioritizedSamplingDistribution --> SumTree: uses
```

Sources:
- [dopamine/jax/replay_memory/replay_buffer.py:16-270]()
- [dopamine/jax/replay_memory/samplers.py:16-320]()
- [dopamine/jax/replay_memory/sum_tree.py:16-164]()

## Conclusion

Dopamine's advanced network architectures provide researchers with powerful tools to explore parameter-efficient and scalable reinforcement learning. Mixture of Experts enables selective activation of network components, while Weight Recycling helps revitalize dead parts of the network during training. These architectures can be integrated with various RL algorithms like DQN, Rainbow, and more specialized variants.

For practical usage examples, refer to the various agent implementations provided in the Dopamine framework.