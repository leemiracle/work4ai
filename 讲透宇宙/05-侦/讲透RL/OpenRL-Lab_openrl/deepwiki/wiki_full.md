# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gallery.md](Gallery.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [openrl/__init__.py](openrl/__init__.py)

</details>



OpenRL is an open-source general reinforcement learning research framework built on PyTorch. It provides a unified platform for training various reinforcement learning tasks including single-agent, multi-agent, offline RL, self-play, and natural language processing. This document introduces the core architecture, main components, and basic usage patterns of OpenRL.

For detailed installation instructions, see [Installation and Setup](#1.1). For a quick tutorial on how to start using OpenRL, see [Quick Start Guide](#1.2).

## Purpose and Scope

OpenRL aims to provide a simple-to-use, flexible, efficient, and sustainable platform for reinforcement learning research and applications. The framework employs modular design and high-level abstraction, allowing users to train various agents through a unified interface while maintaining the ability to customize key components.

Unlike many specialized reinforcement learning frameworks that focus on specific domains or algorithms, OpenRL offers a comprehensive solution that supports:

- Single-agent and multi-agent reinforcement learning
- Natural language processing tasks with reinforcement learning
- Offline reinforcement learning with expert datasets
- Self-play training for competitive environments
- Integration with various environments and model architectures

Sources: [README.md:44-47](), [README.md:161-180]()

## Framework Architecture

### High-Level Architecture

```mermaid
graph TD
    User["User Code"] --> A["OpenRL Framework"]
    
    subgraph "Core Components"
        A --> B["Environments"]
        A --> C["Neural Networks"]
        A --> D["Agents"]
        A --> E["Algorithms"]
        A --> F["Training Infrastructure"]
    end
    
    B --> B1["Gymnasium"]
    B --> B2["PettingZoo"]
    B --> B3["MuJoCo"]
    B --> B4["MPE"]
    B --> B5["NLP"]
    B --> B6["Custom Environments"]
    
    C --> C1["PolicyNetworkGPT"]
    C --> C2["ValueNetworkGPT"]
    C --> C3["QNetwork"]
    C --> C4["VDNNetwork"]
    
    D --> D1["PPOAgent"]
    D --> D2["DQNAgent"]
    D --> D3["VDNAgent"]
    
    E --> E1["PPOAlgorithm"]
    E --> E2["DQNAlgorithm"]
    E --> E3["VDNAlgorithm"]
    
    F --> F1["Callbacks"]
    F --> F2["Drivers"]
    F --> F3["Replay Buffers"]
    F --> F4["Self-Play"]
    F --> F5["Vectorized Environments"]
```

OpenRL follows a modular architecture with five core components:

1. **Environments**: Interfaces with various simulation environments including Gymnasium, PettingZoo, MuJoCo, MPE, and custom NLP environments.
2. **Neural Networks**: Defines policy, value, and Q-networks that implement different architectures including transformers.
3. **Agents**: Implements training agents like PPO, DQN, and VDN that coordinate the training process.
4. **Algorithms**: Contains the reinforcement learning algorithms that determine how agents learn.
5. **Training Infrastructure**: Provides support systems like callbacks, drivers, replay buffers, and vectorized environments.

Sources: [README.md:48-92]()

### Environment Management System

```mermaid
flowchart TD
    make["make(id, env_num, asynchronous, ...)"] --> envType{"Environment Type?"}
    
    envType -->|"Gymnasium"| gym["make_gym_envs"]
    envType -->|"PettingZoo"| pz["make_PettingZoo_envs"]
    envType -->|"MPE"| mpe["make_mpe_envs"]
    envType -->|"NLP"| nlp["make_nlp_envs"]
    envType -->|"Other Custom"| other["Other env creators"]
    
    gym --> build["build_envs"]
    pz --> build
    mpe --> build
    nlp --> build
    other --> build
    
    build --> vecEnvType{"asynchronous?"}
    
    vecEnvType -->|"Yes"| async["AsyncVectorEnv"]
    vecEnvType -->|"No"| sync["SyncVectorEnv"]
    
    async --> baseEnv["BaseVecEnv"]
    sync --> baseEnv
    
    baseEnv --> wrappers["Environment Wrappers"]
    wrappers --> rewWrapper["RewardWrapper"]
    rewWrapper --> monitorWrapper["VecMonitorWrapper"]
```

The environment system uses a central factory method (`make`) to create and configure environments. Based on the environment ID, it selects the appropriate environment type and builds vectorized environments that can be either synchronous or asynchronous. The system also applies wrappers to customize behavior such as reward shaping and monitoring.

Sources: [README.md:77-86]()

### Training Pipeline

```mermaid
flowchart TD
    subgraph "User Code"
        A["Initialize Environment"]
        B["Create Neural Network"]
        C["Create Agent"]
        D["Train Agent"]
    end
    
    subgraph "Training System"
        E["Agent.train"]
        F{"Driver Type"}
        F -->|"On-Policy"| G["OnPolicyDriver"]
        F -->|"Off-Policy"| H["OffPolicyDriver"]
        
        G --> I["actor_rollout"]
        H --> J["actor_rollout"]
        
        I --> K["add2buffer"]
        J --> L["add2buffer"]
        
        K --> M["compute_returns"]
        M --> N["PPOAlgorithm.train"]
        
        L --> O["OffPolicyReplayData"]
        O --> P["DQN/VDNAlgorithm.train"]
        
        N --> Q["Update Policy/Value Networks"]
        P --> R["Update Q-Networks"]
    end
    
    subgraph "Callback System"
        S["Callbacks"]
        S --> T["on_training_start"]
        S --> U["on_step"]
        S --> V["on_training_end"]
    end
    
    A --> B --> C --> D
    D --> E
    E --> F
    S -.-> E
```

The training pipeline in OpenRL follows a four-step process:
1. **Initialize Environment**: Create the environment using the `make` function
2. **Create Neural Network**: Initialize the appropriate network architecture
3. **Create Agent**: Set up the agent with the network
4. **Train Agent**: Execute the training process

During training, agents use either on-policy or off-policy drivers to collect experiences from the environment. These experiences are added to buffers, processed (e.g., computing returns for PPO), and then used to update the neural networks. The callback system provides hooks for customizing and monitoring the training process.

Sources: [README.md:246-264](), [README.md:250-279]()

## Supported Algorithms and Environments

OpenRL supports a wide range of reinforcement learning algorithms and environments, making it versatile for different research and application needs.

### Supported Algorithms

| Algorithm | Description | Type |
|-----------|-------------|------|
| PPO | Proximal Policy Optimization | On-policy |
| Dual-clip PPO | PPO with dual clipping mechanism | On-policy |
| MAPPO | Multi-agent PPO | On-policy, Multi-agent |
| JRPO | Joint-ratio Policy Optimization | On-policy, Multi-agent |
| GAIL | Generative Adversarial Imitation Learning | Imitation Learning |
| BC | Behavior Cloning | Imitation Learning |
| A2C | Advantage Actor-Critic | On-policy |
| Self-Play | Training against generated opponents | Self-play |
| DQN | Deep Q-Network | Off-policy, Value-based |
| MAT | Multi-Agent Transformer | Multi-agent |
| VDN | Value-Decomposition Network | Off-policy, Multi-agent |
| SAC | Soft Actor-Critic | Off-policy, Continuous action |
| DDPG | Deep Deterministic Policy Gradient | Off-policy, Continuous action |

Sources: [README.md:95-109](), [Gallery.md:32-50]()

### Supported Environments

OpenRL integrates with numerous environments across different domains:

- Standard RL environments (Gymnasium, Atari, MuJoCo)
- Multi-agent environments (PettingZoo, MPE, StarCraft II, SMACv2)
- Natural language environments (Chat Bot)
- Physics simulation environments (Omniverse Isaac Gym, DeepMind Control)
- Game environments (Snake, Super Mario Bros, Gym Retro)
- Custom environments (GridWorld, Crafter)

Sources: [README.md:111-130](), [Gallery.md:54-77]()

## Basic Usage Pattern

Using OpenRL follows a simple four-step pattern:

```python
from openrl.envs.common import make               # 1. Import required modules
from openrl.modules.common import PPONet as Net
from openrl.runners.common import PPOAgent as Agent

env = make("CartPole-v1", env_num=9)              # 2. Create environment
net = Net(env)                                    # 3. Create neural network
agent = Agent(net)                                # 4. Initialize agent
agent.train(total_time_steps=20000)               # 5. Start training
```

The framework provides a consistent interface across different algorithms and environments, allowing users to easily switch between them by changing the imported modules and environment IDs.

For testing a trained agent:

```python
env = make("CartPole-v1", env_num=9, render_mode="group_human")  # Create test environment
agent.set_env(env)                                               # Set environment for agent
obs, info = env.reset()                                          # Initialize environment
while True:
    action, _ = agent.act(obs)                                   # Agent predicts action
    obs, r, done, info = env.step(action)                        # Environment steps
    if any(done): break
env.close()                                                      # Close environment
```

Sources: [README.md:250-286]()

## Unique Features

OpenRL distinguishes itself from other reinforcement learning frameworks through several unique features:

1. **Unified Interface**: A simple, consistent API for all tasks from single-agent to multi-agent to NLP
2. **NLP/RLHF Support**: Built-in capabilities for reinforcement learning from human feedback on language models
3. **DeepSpeed Integration**: Support for efficient large-scale model training
4. **Arena**: Tools for evaluating agents in competitive environments
5. **Cross-Framework Compatibility**: Can load models from other frameworks like Stable-baselines3
6. **Comprehensive Multi-agent Support**: Specialized tools and algorithms for multi-agent training

Sources: [README.md:161-180](), [README.md:51-92]()

## Conclusion

OpenRL provides a comprehensive, flexible, and easy-to-use framework for reinforcement learning research and applications. Its modular architecture, support for various algorithms and environments, and unique features make it a versatile tool for both beginners and experienced researchers. The framework continues to be actively maintained and developed by the OpenRL-Lab team, with ongoing contributions from the open-source community.

For information on installing OpenRL, see [Installation and Setup](#1.1). For a step-by-step guide to start using OpenRL, see [Quick Start Guide](#1.2).

Sources: [README.md:44-47](), [README.md:132-139]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gallery.md](Gallery.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/selfplay/opponent_templates/tictactoe_opponent/info.json](examples/selfplay/opponent_templates/tictactoe_opponent/info.json)
- [examples/selfplay/selfplay.yaml](examples/selfplay/selfplay.yaml)
- [openrl/__init__.py](openrl/__init__.py)
- [openrl/configs/utils.py](openrl/configs/utils.py)
- [openrl/selfplay/callbacks/selfplay_api.py](openrl/selfplay/callbacks/selfplay_api.py)
- [setup.py](setup.py)
- [tests/test_selfplay/test_train_selfplay.py](tests/test_selfplay/test_train_selfplay.py)

</details>



This page provides detailed instructions for installing OpenRL and setting up your environment for reinforcement learning tasks. For information about how to use OpenRL once installed, see [Quick Start Guide](#1.2).

## Overview

OpenRL is a unified reinforcement learning framework with several installation methods to accommodate different user needs. This document covers system requirements, installation options, dependency management, verification steps, and Docker deployment.

Sources: [README.md:181-209]()

## System Requirements

Before installing OpenRL, ensure your system meets the following requirements:

- **Python**: Version 3.8 or newer
- **Operating Systems**: Compatible with Windows, macOS, and Linux
- **Optional**: NVIDIA GPU with CUDA support for accelerated training

Sources: [openrl/__init__.py:10-18](), [setup.py:138]()

## Installation Methods

```mermaid
flowchart TD
    Start["Start Installation"]
    Install["OpenRL Installation"]
    
    Start --> Method{"Choose\nInstallation Method"}
    
    Method -->|"Simple\n(Recommended)"| Pip["pip install openrl"]
    Method -->|"With Conda"| Conda["conda install -c openrl openrl"]
    Method -->|"From Source\n(Development)"| Source["git clone + pip install -e ."]
    Method -->|"Containerized"| Docker["Docker Image"]
    
    Pip --> Install
    Conda --> Install
    Source --> Install
    Docker --> Install
    
    Install --> Verify["Verify Installation:\nopenrl --version"]
    
    Verify --> Extensions{"Install\nExtensions?"}
    
    Extensions -->|"Yes"| OptionalDeps["Install Optional Dependencies:\npip install openrl[extension]"]
    Extensions -->|"No"| Finish["Start Using OpenRL"]
    
    OptionalDeps --> Finish
```

### Using pip (Recommended)

The simplest way to install OpenRL is using pip:

```bash
pip install openrl
```

This will install OpenRL with its core dependencies.

### Using conda

If you use Anaconda or Miniconda, you can install OpenRL via conda:

```bash
conda install -c openrl openrl
```

### From Source Code

For developers who want to modify the source code, install from the repository:

```bash
git clone https://github.com/OpenRL-Lab/openrl.git
cd openrl
pip install -e .
```

The `-e` flag installs the package in "editable" mode, allowing you to modify the source code without reinstalling.

### Using Docker

OpenRL provides Docker images with and without GPU support.

For CPU-only environments:

```bash
sudo docker pull openrllab/openrl-cpu
sudo docker run -it openrllab/openrl-cpu
```

For GPU-accelerated training:

```bash
sudo docker pull openrllab/openrl
sudo docker run -it --gpus all --net host openrllab/openrl
```

Sources: [README.md:181-209](), [README.md:211-243](), [Makefile:30-34]()

## Verifying Installation

After installation, verify that OpenRL is correctly installed by checking its version:

```bash
openrl --version
```

You can also run a simple test with the CartPole environment:

```bash
openrl --mode train --env CartPole-v1
```

Sources: [README.md:204-206](), [README.md:297-299]()

## Optional Dependencies

OpenRL provides several optional dependencies for extended functionality. The table below lists the main extension packages:

| Extension | Purpose | Installation Command |
|-----------|---------|----------------------|
| `nlp` | Natural language processing tasks | `pip install openrl[nlp]` |
| `selfplay` | Self-play training functionality | `pip install openrl[selfplay]` |
| `atari` | Support for Atari environments | `pip install openrl[atari]` |
| `super_mario` | Super Mario Bros environments | `pip install openrl[super_mario]` |
| `retro` | Gym Retro environments | `pip install openrl[retro]` |
| `mpe` | Multi-agent Particle Environment | `pip install openrl[mpe]` |

You can install multiple extensions simultaneously. For example:

```bash
pip install openrl[selfplay,nlp]
```

```mermaid
flowchart TD
    subgraph "OpenRL Core Dependencies"
        Core["Core Dependencies"]
        Core --> Gymnasium["gymnasium>=0.29"]
        Core --> Torch["torch"]
        Core --> Wandb["wandb"]
        Core --> Basic["Basic Libraries\n(click, tqdm, etc)"]
    end
    
    subgraph "Optional Extensions"
        Extensions["Optional Extensions"]
        
        Extensions --> NLP["NLP Extension\n(transformers, datasets, nltk)"]
        Extensions --> Selfplay["Selfplay Extension\n(ray, async_timeout)"]
        Extensions --> GameEnvs["Game Environments\n(atari, super_mario, retro)"]
        Extensions --> MARL["Multi-Agent\n(pettingzoo[classic,mpe])"]
    end

    User["User Installation"] --> Core
    User --> Extensions
```

Sources: [setup.py:25-97]()

## Setup for Specific Functionality

### Self-Play Training Setup

To use the self-play functionality, install the selfplay extension and configure the API server:

1. Install the required dependencies:
   ```bash
   pip install openrl[selfplay]
   ```

2. Configure your self-play settings in a YAML file similar to:
   ```yaml
   selfplay_api:
     host: 127.0.0.1
     port: 13486
   callbacks:
     - id: "SelfplayAPI"
       args: {
           host: 127.0.0.1,
           port: 13486,
           sample_strategy: "RandomOpponent",
       }
     - id: "SelfplayCallback"
       args: {
           "save_freq": 100,
           "opponent_pool_path": "./opponent_pool/",
           "api_address": "http://127.0.0.1:13486/selfplay/",
       }
   ```

Sources: [examples/selfplay/selfplay.yaml:1-28](), [openrl/selfplay/callbacks/selfplay_api.py:27-80](), [tests/test_selfplay/test_train_selfplay.py:19-80]()

### GPU Setup

For GPU-accelerated training:

1. Ensure you have a compatible NVIDIA GPU
2. Install CUDA and cuDNN appropriate for your PyTorch version
3. Verify GPU availability in your code:

```python
import torch
device = "cuda" if torch.cuda.is_available() else "cpu"
# Use device in your network initialization
net = Net(env, device=device)
```

Sources: [tests/test_selfplay/test_train_selfplay.py:74]()

## Dependency Structure

The following diagram illustrates how OpenRL's dependencies are organized:

```mermaid
graph TB
    subgraph "OpenRL Framework"
        Core["Core Framework"]
        
        subgraph "Core Dependencies"
            Gym["gymnasium / gym"]
            Torch["PyTorch"]
            Vis["Visualization Tools\n(wandb, tensorboardX)"]
            Utils["Utilities\n(tqdm, click, etc)"]
        end
        
        subgraph "Optional Extensions"
            NLP["NLP\n(transformers, datasets)"]
            MARL["Multi-Agent\n(pettingzoo)"]
            Selfplay["Self-Play\n(ray, async_timeout)"]
            Games["Game Environments\n(atari, super_mario)"]
            Physics["Physics Simulators\n(mujoco)"]
        end
        
        Core --> Gym
        Core --> Torch
        Core --> Vis
        Core --> Utils
        
        Core -.-> NLP
        Core -.-> MARL
        Core -.-> Selfplay
        Core -.-> Games
        Core -.-> Physics
    end
    
    User["User Application"] --> Core
```

Sources: [setup.py:25-97](), [README.md:112-130]()

## Troubleshooting

### Common Issues

1. **Python Version Errors**
   - Error: `OpenRL requires Python 3.8 or newer`
   - Solution: Upgrade your Python installation or create a new environment with a supported version

2. **Missing Dependencies**
   - Error: `No module named 'xxx'`
   - Solution: Install the missing package with `pip install xxx` or the relevant extension package

3. **CUDA/GPU Issues**
   - Error: `CUDA error: no kernel image is available for execution on the device`
   - Solution: Ensure your PyTorch version is compatible with your CUDA installation

4. **Self-Play API Connection Issues**
   - Error: `Failed to set sample strategy`
   - Solution: Check if the port is available and not blocked by a firewall

### Getting Help

If you encounter issues not covered here:

- Check the [GitHub Issues](https://github.com/OpenRL-Lab/openrl/issues)
- Join the community channels:
  - Discord: [OpenRL Discord](https://discord.gg/qMbVT2qBhr)
  - Slack: [OpenRL Slack](https://join.slack.com/t/openrlhq/shared_invite/zt-1tqwpvthd-Eeh0IxQ~DIaGqYXoW2IUQg)
  - QQ Group: Available in the documentation

Sources: [README.md:328-343](), [openrl/selfplay/callbacks/selfplay_api.py:55-63]()

## Building From Source (For Developers)

If you're contributing to OpenRL, these commands might be useful:

```bash
# Format code
make format

# Run linting
make lint

# Run tests
make test

# Build documentation
make doc
```

Sources: [Makefile:9-52]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Gallery.md](Gallery.md)
- [Makefile](Makefile)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [examples/cartpole/train_ppo.py](examples/cartpole/train_ppo.py)
- [examples/mpe/train_ppo.py](examples/mpe/train_ppo.py)
- [openrl/__init__.py](openrl/__init__.py)
- [openrl/envs/vec_env/__init__.py](openrl/envs/vec_env/__init__.py)
- [openrl/runners/common/base_agent.py](openrl/runners/common/base_agent.py)
- [openrl/utils/type_aliases.py](openrl/utils/type_aliases.py)

</details>



This guide provides a quick introduction to OpenRL, a unified reinforcement learning framework that supports various training tasks including single-agent, multi-agent, offline RL, self-play, and natural language processing. It covers installation, basic usage, and a simple example to get you started with reinforcement learning using OpenRL.

For detailed information on specific features, please refer to other relevant wiki pages such as:
- For multi-agent training, see [Multi-Agent System](#3)
- For natural language processing, see [NLP Environments](#2.4)
- For customizing environments, see [Custom Environments](#2.3)

## Installation

You can install OpenRL using pip:

```bash
pip install openrl
```

If you're using Anaconda or Miniconda, you can install via conda:

```bash
conda install -c openrl openrl
```

For development purposes, you can install from source:

```bash
git clone https://github.com/OpenRL-Lab/openrl.git && cd openrl
pip install -e .
```

After installation, verify the installation by checking the version:

```bash
openrl --version
```

Sources: [README.md:181-206]()

## Basic Workflow

OpenRL follows a simple and consistent workflow for training reinforcement learning agents:

```mermaid
flowchart LR
    subgraph "Basic OpenRL Workflow"
        A["Create Environment"] --> B["Initialize Model"]
        B --> C["Initialize Agent"]
        C --> D["Start Training"]
        D --> E["Evaluate Agent"]
    end
```

Sources: [README.md:246-265]()

## Training Your First Agent

Here's a simple example to train an agent on the CartPole environment using the PPO algorithm:

```python
from openrl.envs.common import make
from openrl.modules.common import PPONet as Net
from openrl.runners.common import PPOAgent as Agent

# 1. Create environment (CartPole with 9 parallel environments)
env = make("CartPole-v1", env_num=9)

# 2. Create neural network
net = Net(env)

# 3. Initialize agent
agent = Agent(net)

# 4. Start training (20,000 steps)
agent.train(total_time_steps=20000)
```

This simple example demonstrates the four essential steps in the OpenRL workflow: create environment, initialize model, initialize agent, and start training.

Sources: [README.md:250-264](), [examples/cartpole/train_ppo.py:11-29]()

## Training and Evaluation Flow

The following diagram illustrates how components interact during the training and evaluation process:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Env as "Environment"
    participant Net as "Neural Network"
    participant Agent as "Agent"
    
    User->>Env: make("CartPole-v1", env_num=9)
    User->>Net: Net(env)
    User->>Agent: Agent(net)
    User->>Agent: agent.train(total_time_steps=20000)
    
    loop Training
        Agent->>Env: env.reset()
        Env-->>Agent: observations
        Agent->>Net: compute actions
        Net-->>Agent: actions
        Agent->>Env: env.step(actions)
        Env-->>Agent: observations, rewards, done flags
        Agent->>Net: update network parameters
    end
    
    User->>Env: make("CartPole-v1", render_mode="group_human")
    User->>Agent: agent.set_env(env)
    
    loop Evaluation
        User->>Env: env.reset()
        Env-->>User: observations
        User->>Agent: agent.act(obs)
        Agent->>Net: compute actions
        Net-->>Agent: actions
        Agent-->>User: actions
        User->>Env: env.step(actions)
        Env-->>User: observations, rewards, done flags
    end
```

Sources: [examples/cartpole/train_ppo.py:11-56](), [README.md:266-286]()

## Components and Their Relationships

```mermaid
graph TD
    subgraph "OpenRL Components in Quick Start Example"
        User["User Code"]
        Environment["make('CartPole-v1')"]
        Network["PPONet"]
        Agent["PPOAgent"]
        
        User -->|"creates"| Environment
        User -->|"creates"| Network
        User -->|"creates"| Agent
        User -->|"calls train()"| Agent
        
        Environment -->|"provides observation space"| Network
        Environment -->|"provides action space"| Network
        Network -->|"uses"| Agent
        Agent -->|"interacts with"| Environment
        Agent -->|"updates"| Network
    end
```

Sources: [README.md:250-265]()

## Evaluating a Trained Agent

After training, you can evaluate the agent by having it interact with the environment:

```python
# Create a test environment with rendering enabled
env = make("CartPole-v1", env_num=9, render_mode="group_human")

# Set the agent to use this environment
agent.set_env(env)

# Initialize the environment
obs, info = env.reset()

while True:
    # Agent selects actions based on observations
    action, _ = agent.act(obs)
    
    # Environment takes a step using the actions
    obs, reward, done, info = env.step(action)
    
    # Break if any environment is done
    if any(done): 
        break

# Close the environment
env.close()
```

This code creates a test environment with visualization enabled, allows the agent to interact with it, and visualizes the results.

Sources: [README.md:266-286](), [examples/cartpole/train_ppo.py:32-51]()

## Using the Command Line Interface

OpenRL also provides a command-line interface for quick experimentation:

```bash
# Train an agent on CartPole
openrl --mode train --env CartPole-v1
```

Sources: [README.md:296-300]()

## Environment System

OpenRL uses vectorized environments to run multiple instances in parallel:

```mermaid
graph TD
    subgraph "Environment Creation System"
        Make["make(id, env_num, asynchronous, ...)"]
        VecEnv["BaseVecEnv"]
        SyncVec["SyncVectorEnv"]
        AsyncVec["AsyncVectorEnv"]
        Wrapper["Environment Wrappers"]
        
        Make -->|"creates"| VecEnv
        VecEnv -->|"is either"| SyncVec
        VecEnv -->|"is either"| AsyncVec
        VecEnv -->|"wrapped by"| Wrapper
    end
```

The `make` function is a central factory that creates vectorized environments. These can be synchronous or asynchronous, and various wrappers can be applied to customize behavior.

Sources: [openrl/envs/vec_env/__init__.py:1-49]()

## Next Steps

After mastering the basics, you can explore more advanced features:

1. **Multi-agent training**: OpenRL supports training multiple agents in cooperative or competitive settings.

2. **Natural language processing**: Train language models using reinforcement learning.

3. **Custom environments**: Integrate your own environments into OpenRL.

4. **Advanced configuration**: Customize training parameters, callbacks, and logging.

5. **Algorithms**: Explore different algorithms like PPO, DQN, VDN, SAC, and more.

For detailed guides on these topics, refer to the corresponding wiki pages or the official [documentation](https://openrl-docs.readthedocs.io/).

Sources: [README.md:307-315](), [Gallery.md:32-52]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/envs/__init__.py](openrl/envs/__init__.py)
- [openrl/envs/common/build_envs.py](openrl/envs/common/build_envs.py)
- [openrl/envs/common/registration.py](openrl/envs/common/registration.py)
- [openrl/envs/mpe/rendering.py](openrl/envs/mpe/rendering.py)
- [openrl/envs/vec_env/async_venv.py](openrl/envs/vec_env/async_venv.py)
- [openrl/utils/callbacks/checkpoint_callback.py](openrl/utils/callbacks/checkpoint_callback.py)
- [openrl/utils/evaluation.py](openrl/utils/evaluation.py)
- [tests/test_env/test_vec_env/test_async_env.py](tests/test_env/test_vec_env/test_async_env.py)

</details>



The Environment System in OpenRL provides a unified interface for creating, managing, and interacting with reinforcement learning environments. It serves as the foundation for agent-environment interactions in the framework, abstracting away the differences between various environment types and providing consistent vectorization capabilities for parallel execution.

This document focuses on the core architecture and functionality of the environment system. For specific details on environment registration, see [Environment Registration](#2.1). For information about vectorized environments implementation, see [Vectorized Environments](#2.2).

## Core Architecture

The Environment System in OpenRL follows a layered architecture that provides flexibility in supporting various environment types while maintaining a consistent interface for agent interaction.

```mermaid
flowchart TB
    subgraph "Environment System Overview"
        make["make() Factory Function"]
        make --> envType{Environment Type?}
        
        envType -->|"Gymnasium"| gym["make_gym_envs()"]
        envType -->|"PettingZoo"| pz["make_PettingZoo_envs()"]
        envType -->|"MPE"| mpe["make_mpe_envs()"]
        envType -->|"NLP"| nlp["make_nlp_envs()"]
        envType -->|"Custom"| custom["make_custom_envs()"]
        
        gym --> build["build_envs()"]
        pz --> build
        mpe --> build
        nlp --> build
        custom --> build
        
        build --> vecChoice{Vectorization Type}
        
        vecChoice -->|"Asynchronous=True"| async["AsyncVectorEnv"]
        vecChoice -->|"Asynchronous=False"| sync["SyncVectorEnv"]
        
        async --> baseVec["BaseVecEnv"]
        sync --> baseVec
        
        baseVec --> rewWrap["RewardWrapper"]
        rewWrap --> monWrap["VecMonitorWrapper"]
    end
```

Sources: [openrl/envs/common/registration.py:35-182](), [openrl/envs/common/build_envs.py:11-72]()

The central component of the environment system is the `make()` function, which serves as a factory method for creating environments based on their ID. It supports a wide range of environment types from various libraries and applies the appropriate vectorization and wrappers.

## Environment Types and Registry

OpenRL supports multiple environment types through a registry-based approach. Environment IDs are mapped to specific environment creation functions based on their type.

```mermaid
classDiagram
    class "Environment Registry" {
        +mpe_all_envs
        +nlp_all_envs
        +super_mario_all_envs
        +connect_all_envs
        +toy_all_envs
        +gridworld_all_envs
        +offline_all_envs
        +pettingzoo_all_envs
    }
    
    class "Environment Creation Functions" {
        +make_gym_envs()
        +make_PettingZoo_envs()
        +make_mpe_envs()
        +make_nlp_envs()
        +make_toy_envs()
        +make_gridworld_envs()
        +make_offline_envs()
        +make_custom_envs()
    }
    
    "Environment Registry" --> "Environment Creation Functions" : maps IDs to
    "Environment Creation Functions" --> "build_envs()" : creates env factories
```

Sources: [openrl/envs/__init__.py:1-29](), [openrl/envs/common/registration.py:64-165]()

The environment registry is organized as lists of environment IDs grouped by their type. When creating an environment, the `make()` function checks which registry the environment ID belongs to and calls the appropriate creation function.

### Supported Environment Types

OpenRL provides built-in support for a variety of environment types:

| Environment Type | Description | Examples |
|-----------------|-------------|----------|
| Gymnasium | Standard single-agent environments | CartPole, MuJoCo |
| PettingZoo | Multi-agent environments | TicTacToe, Snakes |
| MPE | Multi-agent Particle Environments | simple_spread |
| NLP | Natural Language Processing environments | daily_dialog, fake_dialog_data |
| Toy | Simple environments for testing | BitFlippingEnv, IdentityEnv |
| Gridworld | Grid-based environments | GridWorldEnv |
| Offline | Environments for offline RL | OfflineEnv |
| Custom | User-defined environments | Any custom implementation |

Sources: [openrl/envs/__init__.py:1-29](), [openrl/envs/common/registration.py:64-165]()

## Vectorized Environment Implementation

One of the key features of OpenRL's environment system is its vectorization capability, which enables parallel execution of multiple environment instances. This is particularly useful for improving sample efficiency during training.

```mermaid
flowchart TB
    subgraph "Vectorized Environment System"
        BaseVecEnv["BaseVecEnv (Abstract Base Class)"]
        
        BaseVecEnv --> SyncVec["SyncVectorEnv"]
        BaseVecEnv --> AsyncVec["AsyncVectorEnv"]
        
        SyncVec --> |"Sequential Execution"| envs1["Environment Instances"]
        
        AsyncVec --> |"Parallel Execution"| proc["Multiprocessing"]
        proc --> pipes["Parent/Child Pipes"]
        pipes --> envs2["Environment Instances"]
        
        AsyncVec --- commMethods["Communication Methods:
        - reset_send/fetch
        - step_send/fetch
        - call_send/fetch"]
    end
```

Sources: [openrl/envs/vec_env/async_venv.py:45-680](), [openrl/envs/common/registration.py:167-170]()

OpenRL offers two types of vectorized environments:

1. **SyncVectorEnv**: Executes environments sequentially in a single process. Simpler implementation but does not leverage parallel processing.

2. **AsyncVectorEnv**: Executes environments in parallel using multiple processes. Provides improved performance but adds complexity due to inter-process communication.

The `AsyncVectorEnv` implementation stands out for its sophistication in handling parallel execution:

- Uses Python's `multiprocessing` module to create worker processes
- Communication between the main process and worker processes happens through pipes
- Implements an asynchronous API with separate `_send` and `_fetch` methods for operations
- Handles shared memory for efficient observation transfer
- Provides error handling for worker process failures

The state machine for `AsyncVectorEnv` operations:

```mermaid
stateDiagram-v2
    [*] --> DEFAULT: Initialize
    DEFAULT --> WAITING_RESET: reset_send()
    DEFAULT --> WAITING_STEP: step_send()
    DEFAULT --> WAITING_CALL: call_send()
    
    WAITING_RESET --> DEFAULT: reset_fetch()
    WAITING_STEP --> DEFAULT: step_fetch()
    WAITING_CALL --> DEFAULT: call_fetch()
    
    DEFAULT --> [*]: close()
```

Sources: [openrl/envs/vec_env/async_venv.py:38-43](), [openrl/envs/vec_env/async_venv.py:186-190]()

## Environment Creation Process

The environment creation process in OpenRL follows a consistent pattern regardless of the environment type:

```mermaid
sequenceDiagram
    participant User
    participant make as "make() Function"
    participant buildEnvs as "build_envs()"
    participant vecEnv as "Vectorized Environment"
    participant wrappers as "Environment Wrappers"
    
    User->>make: Call with environment ID
    make->>make: Determine environment type
    make->>buildEnvs: Create environment factory functions
    buildEnvs->>buildEnvs: Apply any specified wrappers
    buildEnvs->>make: Return env_fns list
    make->>vecEnv: Create SyncVectorEnv or AsyncVectorEnv
    make->>wrappers: Apply RewardWrapper
    make->>wrappers: Apply VecMonitorWrapper (if add_monitor=True)
    make->>User: Return wrapped vectorized environment
```

Sources: [openrl/envs/common/registration.py:35-182](), [openrl/envs/common/build_envs.py:11-72]()

The `make()` function serves as the entry point for environment creation:

```python
def make(
    id: str,                        # Environment ID
    env_num: int = 1,               # Number of parallel environments
    asynchronous: bool = False,     # Whether to use async or sync vectorization
    add_monitor: bool = True,       # Whether to add VecMonitorWrapper
    render_mode: Optional[str] = None,  # Rendering mode
    make_custom_envs: Optional[Callable] = None,  # Custom environment creation function
    auto_reset: bool = True,        # Whether to auto-reset environments
    **kwargs                        # Additional arguments for environment creation
) -> BaseVecEnv:
```

Sources: [openrl/envs/common/registration.py:35-44]()

## Integration with Other Systems

The Environment System integrates with several other components of the OpenRL framework:

```mermaid
flowchart TB
    subgraph "Environment System Integration"
        envSystem["Environment System"]
        
        envSystem <--> agent["Agent System"]
        envSystem <--> reward["Reward System"]
        envSystem <--> monitor["Monitoring System"]
        envSystem <--> callback["Callback System"]
        
        agent --- evaluate["evaluate_policy()"]
        callback --- checkpoint["CheckpointCallback"]
        
        reward --- rewardWrapper["RewardWrapper"]
        monitor --- vecMonitor["VecMonitorWrapper"]
    end
```

Sources: [openrl/envs/common/registration.py:172-181](), [openrl/utils/evaluation.py:13-165](), [openrl/utils/callbacks/checkpoint_callback.py:25-103]()

Key integration points include:

1. **Agent Integration**: Agents interact with environments through the standard `reset()` and `step()` methods
2. **Reward System**: Custom reward functions can be applied through the `RewardWrapper`
3. **Monitoring**: Performance metrics are collected through the `VecMonitorWrapper`
4. **Callback System**: Environment states can trigger callbacks during training
5. **Evaluation**: The environment system is used by the `evaluate_policy()` function to evaluate agent performance

## Conclusion

The Environment System in OpenRL provides a robust and flexible foundation for reinforcement learning experimentation. By abstracting away the differences between environment types and providing consistent vectorization capabilities, it enables researchers and practitioners to focus on algorithm development rather than environment management.

Key strengths of the system include:

- Unified interface for diverse environment types
- Efficient parallelization through vectorized environments
- Extensibility through custom environments and wrappers
- Integration with monitoring and reward systems

For extending the environment system with custom environments, see [Custom Environments](#2.3).

Sources: [openrl/envs/common/registration.py:17-182](), [openrl/envs/vec_env/async_venv.py:17-876]()

---

# Page: Environment Registration

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/envs/__init__.py](openrl/envs/__init__.py)
- [openrl/envs/common/build_envs.py](openrl/envs/common/build_envs.py)
- [openrl/envs/common/registration.py](openrl/envs/common/registration.py)

</details>



This page documents the environment registration system in OpenRL, which is responsible for creating and configuring reinforcement learning environments. The system provides a unified interface for working with various environment types (Gymnasium, PettingZoo, MPE, NLP, etc.) through a centralized factory function.

For information about creating custom environments, see [Custom Environments](#2.3). For details on vectorized environments, see [Vectorized Environments](#2.2).

## Overview of Environment Registration

OpenRL's environment registration system allows users to create environments using a simple, consistent API regardless of the underlying environment implementation. The system is built around the `make` function, which serves as a central factory method that:

1. Identifies the environment type based on the provided ID
2. Creates the appropriate environment(s)
3. Vectorizes the environments for parallel execution
4. Applies wrappers to customize behavior

```mermaid
flowchart TD
    A["make(id, env_num, asynchronous, ...)"] --> B{"Determine Environment Type"}
    B -->|"Gymnasium"| C1["make_gym_envs"]
    B -->|"PettingZoo"| C2["make_PettingZoo_envs"]
    B -->|"MPE"| C3["make_mpe_envs"]
    B -->|"NLP"| C4["make_nlp_envs"]
    B -->|"Custom"| C5["make_custom_envs"]
    
    C1 --> D["build_envs"]
    C2 --> D
    C3 --> D
    C4 --> D
    C5 --> D
    
    D --> E["Create Environment Functions"]
    E --> F{"asynchronous?"}
    
    F -->|"Yes"| G1["AsyncVectorEnv"]
    F -->|"No"| G2["SyncVectorEnv"]
    
    G1 --> H["Apply Wrappers"]
    G2 --> H
    
    H --> I["Return BaseVecEnv"]
```

Sources: [openrl/envs/common/registration.py:35-182](). [openrl/envs/common/build_envs.py:11-72]()

## The `make` Function

The `make` function is the primary entry point for creating environments in OpenRL:

```mermaid
classDiagram
    class make {
        +make(id: str, env_num: int, asynchronous: bool, add_monitor: bool, render_mode: str, make_custom_envs: Callable, auto_reset: bool, **kwargs) BaseVecEnv
    }
    
    note for make "Main factory function for creating environments\nReturns a vectorized environment"
```

Sources: [openrl/envs/common/registration.py:35-44]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `id` | `str` | (required) | The environment identifier |
| `env_num` | `int` | `1` | Number of environments to create |
| `asynchronous` | `bool` | `False` | Whether to use asynchronous or synchronous vectorization |
| `add_monitor` | `bool` | `True` | Whether to add monitoring wrapper |
| `render_mode` | `Optional[str]` | `None` | Rendering mode (e.g., "human", "rgb_array") |
| `make_custom_envs` | `Optional[Callable]` | `None` | Custom function to create environments |
| `auto_reset` | `bool` | `True` | Whether to automatically reset environments after done |
| `**kwargs` | | | Additional arguments passed to the environment constructor |

Sources: [openrl/envs/common/registration.py:35-44]()

## Environment Type Determination

The `make` function determines the type of environment to create based on the `id` parameter using a series of conditionals:

1. If `make_custom_envs` is provided, it uses that function to create environments
2. Otherwise, it checks the `id` against various environment registries:
   - PyBullet drones environments (starting with "pybullet_drones/")
   - Snake environments (starting with "snakes_")
   - Old Gymnasium environments (starting with "GymV21Environment-v0:" or "GymV26Environment-v0:")
   - Standard Gymnasium environments (registered in `gym.envs.registry`)
   - MPE environments (listed in `openrl.envs.mpe_all_envs`)
   - NLP environments (listed in `openrl.envs.nlp_all_envs`)
   - Toy environments (listed in `openrl.envs.toy_all_envs`)
   - Super Mario environments (starting with a prefix in `openrl.envs.super_mario_all_envs`)
   - Connect environments (listed in `openrl.envs.connect_all_envs`)
   - Gridworld environments (listed in `openrl.envs.gridworld_all_envs`)
   - Offline environments (listed in `openrl.envs.offline_all_envs`)
   - Crafter environments (starting with "Crafter")
   - PettingZoo environments (listed in `openrl.envs.pettingzoo_all_envs` or `pettingzoo_env_dict`)

The system then calls the appropriate environment-specific maker function (e.g., `make_gym_envs`, `make_PettingZoo_envs`, etc.).

Sources: [openrl/envs/common/registration.py:64-165](). [openrl/envs/__init__.py:1-29]()

## Environment Creation Process

The environment creation process follows these steps:

```mermaid
sequenceDiagram
    participant User
    participant make as "make()"
    participant EnvMaker as "Environment-Specific Maker"
    participant build_envs as "build_envs()"
    participant VecEnv as "Vector Environment"
    participant Wrappers as "Environment Wrappers"
    
    User->>make: Call with environment ID
    make->>make: Determine environment type
    make->>EnvMaker: Call appropriate maker function
    EnvMaker->>build_envs: Create environment functions
    build_envs->>make: Return list of environment functions
    make->>VecEnv: Create SyncVectorEnv or AsyncVectorEnv
    make->>Wrappers: Apply RewardWrapper
    make->>Wrappers: Apply VecMonitorWrapper (if add_monitor=True)
    make->>User: Return wrapped vector environment
```

Sources: [openrl/envs/common/registration.py:35-182](). [openrl/envs/common/build_envs.py:11-72]()

### The `build_envs` Function

The `build_envs` function is a helper used by environment-specific makers to create a list of environment creation functions. It handles:

1. Creating multiple environment instances
2. Setting the render mode for each environment
3. Applying any specified wrappers
4. Handling environment-specific parameters

```python
def build_envs(
    make,
    id: str,
    env_num: int = 1,
    render_mode: Optional[Union[str, List[str]]] = None,
    disable_env_checker: Optional[bool] = None,
    wrappers: Optional[Union[Callable[[Env], Env], List[Callable[[Env], Env]]]] = None,
    need_env_id: bool = False,
    **kwargs,
) -> List[Callable[[], Env]]:
    # ...
    return env_fns
```

Sources: [openrl/envs/common/build_envs.py:11-72]()

## Vectorized Environments

After determining the environment type and creating the environment functions, the `make` function creates a vectorized environment using either `AsyncVectorEnv` or `SyncVectorEnv` based on the `asynchronous` parameter:

```python
if asynchronous:
    env = AsyncVectorEnv(env_fns, render_mode=render_mode, auto_reset=auto_reset)
else:
    env = SyncVectorEnv(env_fns, render_mode=render_mode, auto_reset=auto_reset)
```

Sources: [openrl/envs/common/registration.py:167-170]()

## Environment Wrappers

After creating the vectorized environment, the `make` function applies wrappers to customize environment behavior:

1. **RewardWrapper**: Modifies the reward signal based on a specified reward class
2. **VecMonitorWrapper**: Collects statistics and information about the environment

```python
reward_class = cfg.reward_class if cfg else None
reward_class = RewardFactory.get_reward_class(reward_class, env)
env = RewardWrapper(env, reward_class)

if add_monitor:
    vec_info_class = cfg.vec_info_class if cfg else None
    vec_info_class = VecInfoFactory.get_vec_info_class(vec_info_class, env)
    env = VecMonitorWrapper(vec_info_class, env)
```

Sources: [openrl/envs/common/registration.py:172-180]()

## Using the Environment Registration System

To create an environment using the OpenRL environment registration system, you simply call the `make` function with the appropriate environment ID and parameters:

```python
# Create a single CartPole environment
env = openrl.envs.make("CartPole-v1")

# Create 8 parallel CartPole environments with asynchronous execution
env = openrl.envs.make("CartPole-v1", env_num=8, asynchronous=True)

# Create a PettingZoo environment
env = openrl.envs.make("tictactoe_v3")

# Create an NLP environment
env = openrl.envs.make("daily_dialog")
```

The returned environment is a vectorized environment that implements the `BaseVecEnv` interface, providing methods like `reset()`, `step()`, and `render()` with a consistent API regardless of the underlying environment type.

Sources: [openrl/envs/common/registration.py:35-44]()

## Supported Environment Types

OpenRL supports a wide range of environment types, including:

| Environment Category | Identifier Format | Examples |
|----------------------|------------------|----------|
| Gymnasium | Standard Gym ID | "CartPole-v1", "MountainCar-v0" |
| PettingZoo | PettingZoo ID | "tictactoe_v3", "snakes_1v1" |
| MPE | MPE name | "simple_spread" |
| NLP | NLP name | "daily_dialog", "fake_dialog_data" |
| Super Mario | Prefix + ID | "SuperMarioBros-v0" |
| Connect | Connect name | "connect3", "connect4" |
| Toy | Toy name | "BitFlippingEnv", "IdentityEnv" |
| Gridworld | Gridworld name | "GridWorldEnv", "GridWorldEnvRandomGoal" |
| Offline | Offline name | "OfflineEnv" |
| Crafter | Prefix "Crafter" | "Crafter-v1" |

Sources: [openrl/envs/__init__.py:1-29](). [openrl/envs/common/registration.py:64-165]()

---

# Page: Vectorized Environments

# Vectorized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [openrl/envs/mpe/rendering.py](openrl/envs/mpe/rendering.py)
- [openrl/envs/vec_env/async_venv.py](openrl/envs/vec_env/async_venv.py)
- [openrl/supports/opendata/utils/opendata_utils.py](openrl/supports/opendata/utils/opendata_utils.py)
- [openrl/utils/callbacks/checkpoint_callback.py](openrl/utils/callbacks/checkpoint_callback.py)
- [openrl/utils/evaluation.py](openrl/utils/evaluation.py)
- [tests/test_env/test_mpe_env.py](tests/test_env/test_mpe_env.py)
- [tests/test_env/test_vec_env/test_async_env.py](tests/test_env/test_vec_env/test_async_env.py)
- [tests/test_examples/test_train_cartpole.py](tests/test_examples/test_train_cartpole.py)
- [tests/test_examples/test_train_mpe.py](tests/test_examples/test_train_mpe.py)

</details>



Vectorized environments in OpenRL provide an efficient mechanism for running multiple environment instances in parallel. This parallelization significantly speeds up data collection during training by simultaneously executing multiple environment copies, which is critical for sample-efficient reinforcement learning. This page documents the architecture, implementation, and usage of vectorized environments in OpenRL.

For information about creating custom environments, see [Custom Environments](#2.3).

## 1. Architecture Overview

Vectorized environments in OpenRL are designed around a base abstract class (`BaseVecEnv`) with two concrete implementations: synchronous (`SyncVectorEnv`) and asynchronous (`AsyncVectorEnv`). These implementations allow running multiple copies of an environment either sequentially in a single process or in parallel across multiple processes.

```mermaid
classDiagram
    class BaseVecEnv {
        +parallel_env_num
        +observation_space
        +action_space
        +reset()
        +step()
        +close()
    }
    
    class SyncVectorEnv {
        +envs
        +_reset()
        +_step()
        +close_extras()
    }
    
    class AsyncVectorEnv {
        +processes
        +parent_pipes
        +shared_memory
        +_reset()
        +_step()
        +reset_send()
        +reset_fetch()
        +step_send()
        +step_fetch()
        +close_extras()
    }
    
    BaseVecEnv <|-- SyncVectorEnv
    BaseVecEnv <|-- AsyncVectorEnv
```

Sources: [openrl/envs/vec_env/async_venv.py:44-45](), [openrl/utils/evaluation.py:9]()

## 2. Execution Flow of Vectorized Environments

The following diagram illustrates how vectorized environments are integrated into the training process:

```mermaid
flowchart TD
    subgraph "Environment Creation"
        make["make(env_id, env_num, asynchronous)"] --> envType{asynchronous?}
        envType -->|True| asyncEnv[AsyncVectorEnv]
        envType -->|False| syncEnv[SyncVectorEnv]
        asyncEnv --> baseEnv[BaseVecEnv]
        syncEnv --> baseEnv
    end
    
    subgraph "Training Loop"
        agent["Agent.train()"] --> driver[Driver]
        driver --> dataCollection["Collect experiences\n(using vectorized environments)"]
        dataCollection --> step["env.step(actions)"]
        step --> update["Update policy"]
        update --> dataCollection
    end
    
    baseEnv --> dataCollection
```

Sources: [openrl/envs/vec_env/async_venv.py:45-188]()

## 3. Types of Vectorized Environments

### 3.1 Synchronous Vector Environment (SyncVectorEnv)

SyncVectorEnv runs multiple environments sequentially in a single process. It's simpler but doesn't leverage parallel processing capabilities.

**Key characteristics:**
- All environments run in the same process
- No interprocess communication overhead
- Simpler implementation with fewer failure modes
- Blocking operation (the next environment doesn't start until the current one completes)

### 3.2 Asynchronous Vector Environment (AsyncVectorEnv)

AsyncVectorEnv runs multiple environments in parallel using Python's multiprocessing. It's more efficient for compute-heavy environments but introduces complexity with interprocess communication.

**Key characteristics:**
- Environments run in separate processes
- Non-blocking operation for improved throughput
- Uses pipes for interprocess communication
- Supports shared memory for efficient observation handling
- More complex error handling due to distributed execution

```mermaid
flowchart TD
    subgraph "Main Process"
        agent["Agent"] --> asyncEnv["AsyncVectorEnv"]
        asyncEnv --> pipe1["Parent Pipe 1"]
        asyncEnv --> pipe2["Parent Pipe 2"]
        asyncEnv --> pipeN["Parent Pipe N"]
    end
    
    subgraph "Worker Processes"
        pipe1 --> worker1["Worker Process 1\nEnvironment 1"]
        pipe2 --> worker2["Worker Process 2\nEnvironment 2"] 
        pipeN --> workerN["Worker Process N\nEnvironment N"]
    end
    
    subgraph "Communication Flow"
        direction LR
        send["1. Send commands\n(reset, step, etc.)"] --> receive["2. Execute commands\nin workers"]
        receive --> return["3. Return results\n(observations, rewards, etc.)"]
    end
```

Sources: [openrl/envs/vec_env/async_venv.py:44-188](), [openrl/envs/vec_env/async_venv.py:731-875]()

## 4. Implementation Details

### 4.1 Asynchronous Communication Protocol

The AsyncVectorEnv uses a command-based protocol for communication between the main process and worker processes:

| Command | Purpose | Data Format |
|---------|---------|-------------|
| `reset` | Reset environments | `kwargs` for reset |
| `step` | Step environments with actions | `action` array |
| `seed` | Set environment seeds | Seed value |
| `close` | Close environments | None |
| `_check_spaces` | Verify observation/action spaces | Spaces tuple |
| `_call` | Call arbitrary environment methods | Method name and arguments |
| `_setattr` | Set environment attributes | Attribute name and value |
| `_func_exec` | Execute arbitrary functions | Function and arguments |

The communication flow for a step operation follows this pattern:

1. **Main process sends command**: `pipe.send(("step", action))`
2. **Worker executes command**: Runs `env.step(action)`
3. **Worker sends result**: `pipe.send(((observation, reward, terminated, info), True))`
4. **Main process processes result**: Aggregates results across all environments

Sources: [openrl/envs/vec_env/async_venv.py:304-344](), [openrl/envs/vec_env/async_venv.py:345-430](), [openrl/envs/vec_env/async_venv.py:731-875]()

### 4.2 Shared Memory Support

For environments with large observation spaces (like images), AsyncVectorEnv offers shared memory support to avoid copying large data between processes:

```mermaid
flowchart LR
    subgraph "Main Process"
        asyncEnv["AsyncVectorEnv"]
        sharedMem["Shared Memory Buffer"]
    end
    
    subgraph "Worker Processes"
        worker1["Worker 1"] --> write1["Write to Shared Memory"]
        worker2["Worker 2"] --> write2["Write to Shared Memory"]
        workerN["Worker N"] --> writeN["Write to Shared Memory"]
    end
    
    write1 --> sharedMem
    write2 --> sharedMem
    writeN --> sharedMem
    
    sharedMem --> read["Main Process Reads\nDirectly from Shared Memory"]
```

Shared memory usage is controlled by the `shared_memory` parameter when creating the AsyncVectorEnv:

- When enabled (`shared_memory=True`), observation data is written directly to shared memory buffers
- The main process reads observations directly from shared memory without copying data
- This is especially beneficial for large observations (like images)

Sources: [openrl/envs/vec_env/async_venv.py:56-148](), [openrl/envs/vec_env/async_venv.py:747-757]()

### 4.3 Error Handling

AsyncVectorEnv includes robust error handling for worker process failures:

1. **Error detection**: Workers catch exceptions and send them through a dedicated error queue
2. **Error propagation**: The main process checks for errors after each operation
3. **Graceful failure**: When a worker fails, the main process shuts it down and raises the exception

This ensures that failures in individual environments don't silently corrupt the training process.

Sources: [openrl/envs/vec_env/async_venv.py:518-536](), [openrl/envs/vec_env/async_venv.py:871-873]()

## 5. Usage Examples

### 5.1 Creating Vectorized Environments

To create vectorized environments, use the `make` function with the `env_num` and `asynchronous` parameters:

```python
# Create a synchronous vectorized environment with 4 copies
env = make("CartPole-v1", env_num=4, asynchronous=False)

# Create an asynchronous vectorized environment with 8 copies
env = make("simple_spread", env_num=8, asynchronous=True)
```

Sources: [tests/test_examples/test_train_cartpole.py:41](), [tests/test_examples/test_train_mpe.py:31-35]()

### 5.2 Basic Interaction

Interaction with vectorized environments follows the standard gym interface, but with batched inputs and outputs:

```python
# Reset all environments
observations, info = env.reset()

# Take actions in all environments
actions = env.random_action()  # Or generate actions from your policy
next_observations, rewards, dones, info = env.step(actions)

# Close environments when done
env.close()
```

Sources: [tests/test_env/test_mpe_env.py:31-33](), [openrl/utils/evaluation.py:95-108]()

## 6. Performance Considerations

### 6.1 Synchronous vs. Asynchronous

Choose between synchronous and asynchronous environments based on:

- **Environment complexity**: For compute-intensive environments, asynchronous is generally better
- **Number of environments**: With more environments, asynchronous provides better parallelism
- **System resources**: Asynchronous requires more CPU cores to be effective
- **Debugging needs**: Synchronous environments are easier to debug

### 6.2 Shared Memory Optimization

For environments with large observation spaces:

- Enable shared memory (`shared_memory=True`) to avoid copying large data between processes
- Shared memory works with standard Gymnasium spaces (Box, Discrete, Dict, etc.) but not custom spaces
- For custom observation spaces, you'll need to use `shared_memory=False`

Sources: [openrl/envs/vec_env/async_venv.py:56-56](), [openrl/envs/vec_env/async_venv.py:140-148]()

### 6.3 Error Handling Considerations

AsyncVectorEnv includes robust error handling, but there are some best practices:

- Always call `env.close()` when done to clean up worker processes
- Be aware that errors in worker processes are propagated to the main process
- Consider using timeouts (`timeout` parameter in fetch methods) to avoid hanging due to worker process issues

Sources: [openrl/envs/vec_env/async_venv.py:432-474](), [openrl/envs/vec_env/async_venv.py:538-541]()

## 7. Integration with Training

Vectorized environments are central to efficient training in OpenRL. The training infrastructure uses them to:

1. **Collect experiences in parallel**: Multiple environments generate training data simultaneously
2. **Evaluate policies**: Test policy performance across multiple environments for more robust evaluation
3. **Support self-play**: In multi-agent settings, vectorized environments can run multiple instances of agents competing/cooperating

The framework is designed to seamlessly work with vectorized environments at all stages of the RL pipeline.

Sources: [openrl/utils/evaluation.py:13-165](), [tests/test_examples/test_train_cartpole.py:40-54]()

---

# Page: Custom Environments

# Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/crafter/README.md](examples/crafter/README.md)
- [examples/crafter/crafter_ppo.yaml](examples/crafter/crafter_ppo.yaml)
- [examples/crafter/render_crafter.py](examples/crafter/render_crafter.py)
- [examples/crafter/train_crafter.py](examples/crafter/train_crafter.py)
- [examples/custom_env/pettingzoo_env.py](examples/custom_env/pettingzoo_env.py)
- [examples/custom_env/rock_paper_scissors.py](examples/custom_env/rock_paper_scissors.py)
- [openrl/envs/crafter/__init__.py](openrl/envs/crafter/__init__.py)
- [openrl/envs/crafter/crafter.py](openrl/envs/crafter/crafter.py)
- [openrl/envs/vec_env/sync_venv.py](openrl/envs/vec_env/sync_venv.py)
- [openrl/envs/wrappers/base_wrapper.py](openrl/envs/wrappers/base_wrapper.py)
- [openrl/envs/wrappers/extra_wrappers.py](openrl/envs/wrappers/extra_wrappers.py)
- [openrl/envs/wrappers/util.py](openrl/envs/wrappers/util.py)
- [openrl/selfplay/wrappers/base_multiplayer_wrapper.py](openrl/selfplay/wrappers/base_multiplayer_wrapper.py)
- [openrl/selfplay/wrappers/random_opponent_wrapper.py](openrl/selfplay/wrappers/random_opponent_wrapper.py)

</details>



This document explains how to create and integrate custom environments with the OpenRL framework. Custom environments allow you to define your own reinforcement learning tasks that aren't available in standard libraries like Gymnasium or PettingZoo. For information about using pre-built environments, see [Environment System](#2).

## Environment Integration Architecture

OpenRL provides a flexible system for integrating various types of environments, including custom ones. Understanding this architecture helps when creating your own environments.

```mermaid
flowchart TD
    subgraph "Environment Types"
        Gymnasium["Gymnasium Environments"]
        PettingZoo["PettingZoo Environments"]
        MPE["MPE Environments"]
        Custom["Custom Environments"]
    end
    
    subgraph "Registration & Creation"
        register["register()"]
        make["make()"]
    end
    
    subgraph "Vector Environment System"
        sync["SyncVectorEnv"]
        async["AsyncVectorEnv"]
    end
    
    subgraph "Wrappers"
        baseWrapper["BaseWrapper"]
        obsWrapper["BaseObservationWrapper"]
        rewardWrapper["BaseRewardWrapper"]
        multiWrapper["BaseMultiPlayerWrapper"]
    end
    
    Gymnasium --> register
    PettingZoo --> register
    MPE --> register
    Custom --> register
    
    register --> make
    make --> |"asynchronous=False"| sync
    make --> |"asynchronous=True"| async
    
    sync --> baseWrapper
    async --> baseWrapper
    baseWrapper --> obsWrapper
    baseWrapper --> rewardWrapper
    baseWrapper --> multiWrapper
    
    obsWrapper --> Agent["OpenRL Agents"]
    rewardWrapper --> Agent
    multiWrapper --> Agent
```

Sources: [openrl/envs/common/__init__.py](), [openrl/envs/vec_env/sync_venv.py:35-355](), [openrl/envs/wrappers/base_wrapper.py:26-113]()

## Creating Custom Environments

There are two main approaches to creating custom environments in OpenRL:

1. **Implementing from scratch**: Create a completely new environment by implementing the required interfaces
2. **Wrapping existing environments**: Adapt an existing environment by wrapping it with custom behavior

### Implementing from Scratch

When implementing from scratch, you need to follow one of these base interfaces:

- **Gymnasium Interface**: For single-agent environments
- **PettingZoo Interface**: For multi-agent environments

Here's an example of creating a custom environment following the PettingZoo interface:

```mermaid
classDiagram
    class AECEnv {
        +reset(seed, options)
        +step(action)
        +render()
        +observe(agent)
        +close()
    }
    
    class RockPaperScissors {
        +metadata
        +possible_agents
        +agent_name_mapping
        +_action_spaces
        +_observation_spaces
        +render_mode
        +observation_space(agent)
        +action_space(agent)
        +reset(seed, options)
        +step(action)
        +observe(agent)
        +render()
        +close()
    }
    
    AECEnv <|-- RockPaperScissors
```

Sources: [examples/custom_env/rock_paper_scissors.py:48-231]()

The key components to implement include:

1. **Spaces Definition**: Define observation and action spaces
   ```python
   # Action space (usually a Discrete or Box space)
   self._action_spaces = {agent: Discrete(3) for agent in self.possible_agents}
   
   # Observation space
   self._observation_spaces = {agent: Discrete(4) for agent in self.possible_agents}
   ```

2. **Reset Method**: Initialize the environment state
   ```python
   def reset(self, seed=None, options=None):
       # Initialize state variables
       self.agents = self.possible_agents[:]
       self.rewards = {agent: 0 for agent in self.agents}
       self._cumulative_rewards = {agent: 0 for agent in self.agents}
       self.terminations = {agent: False for agent in self.agents}
       self.truncations = {agent: False for agent in self.agents}
       self.infos = {agent: {} for agent in self.agents}
       self.state = {agent: NONE for agent in self.agents}
       self.observations = {agent: NONE for agent in self.agents}
       # ...
   ```

3. **Step Method**: Handle state transitions based on actions
   ```python
   def step(self, action):
       # Update environment state based on action
       # Calculate rewards
       # Determine if episode is complete
       # ...
   ```

4. **Observation Method**: Return observations for agents
   ```python
   def observe(self, agent):
       # Return observation for the specified agent
       # ...
   ```

Sources: [examples/custom_env/rock_paper_scissors.py:86-230]()

### Wrapping Existing Environments

For modifying existing environments, you can create a wrapper:

```mermaid
classDiagram
    class Wrapper {
        +env
        +observation_space
        +action_space
        +reset(seed, options)
        +step(action)
    }
    
    class CrafterWrapper {
        +env_name
        +env
        +rand_seed
        +reset(seed, options)
        +step(action)
        +convert_observation(observation)
    }
    
    Wrapper <|-- CrafterWrapper
```

Sources: [openrl/envs/crafter/crafter.py:27-85]()

The key components of a wrapper include:

1. **Initialization**: Set up the wrapped environment and modify spaces if needed
   ```python
   def __init__(self, name, render_mode=None, **kwargs):
       self.env = crafter.Env()
       # Additional setup...
       super().__init__(self.env)
       
       # Potentially modify spaces
       self.observation_space = gym.spaces.Box(...)
       self.action_space = gym.spaces.Discrete(...)
   ```

2. **Step Method**: Modify environment step behavior
   ```python
   def step(self, action):
       obs, reward, done, truncated, info = self.env.step(action)
       # Modify observations, rewards, etc.
       obs = self.convert_observation(obs)
       return obs, reward, done, truncated, info
   ```

3. **Reset Method**: Modify environment reset behavior
   ```python
   def reset(self, seed=None, options=None, **kwargs):
       obs, info = self.env.reset(seed, options)
       # Modify observations, infos, etc.
       obs = self.convert_observation(obs)
       return obs, info
   ```

Sources: [openrl/envs/crafter/crafter.py:27-85]()

## Base Wrapper Types

OpenRL provides several base wrapper types that you can extend for your custom environments:

| Wrapper Type | Description | Key Method to Override |
|--------------|-------------|------------------------|
| `BaseWrapper` | Basic wrapper for any environment | `step(action)` |
| `BaseObservationWrapper` | Modifies observations | `observation(observation)` |
| `BaseRewardWrapper` | Modifies rewards | `reward(reward)` |
| `BaseMultiPlayerWrapper` | Handles multi-agent settings | `get_opponent_action(...)` |

Sources: [openrl/envs/wrappers/base_wrapper.py:26-113](), [openrl/selfplay/wrappers/base_multiplayer_wrapper.py:31-170]()

### Observation Wrappers

Observation wrappers modify the observations returned by the environment. Common use cases include:

- Converting observation formats
- Adding information to observations
- Normalizing observations

Example implementation:

```python
class FlattenObservation(BaseObservationWrapper):
    def __init__(self, env: gym.Env):
        BaseObservationWrapper.__init__(self, env)
        self.observation_space = spaces.flatten_space(env.observation_space)

    def observation(self, observation):
        return flatten(self.env.observation_space, self.agent_num, observation)
```

Sources: [openrl/envs/wrappers/extra_wrappers.py:137-159]()

### Reward Wrappers

Reward wrappers modify the rewards returned by the environment:

```python
class ZeroRewardWrapper(BaseRewardWrapper):
    def reward(self, reward: ArrayType) -> ArrayType:
        return np.zeros_like(reward)
```

Sources: [openrl/envs/wrappers/extra_wrappers.py:361-363]()

### Multi-player Wrappers

For multi-agent environments, special wrappers can handle opponent modeling:

```python
class RandomOpponentWrapper(BaseMultiPlayerWrapper):
    def get_opponent_action(self, player_name, observation, reward, termination, truncation, info):
        mask = None
        if isinstance(observation, dict) and "action_mask" in observation:
            mask = observation["action_mask"]
        action_space = self.env.action_space(player_name)

        if isinstance(action_space, list):
            action = []
            for space in action_space:
                action.append(space.sample(mask))
        else:
            action = action_space.sample(mask)

        return action
```

Sources: [openrl/selfplay/wrappers/random_opponent_wrapper.py:28-44]()

## Registering Custom Environments

To use your custom environment with OpenRL, you need to register it:

```mermaid
sequenceDiagram
    participant User
    participant register as "register()"
    participant make as "make()"
    participant Env as "Custom Environment"
    participant Wrapper as "Environment Wrappers"
    participant VecEnv as "Vectorized Environment"
    
    User->>register: register("CustomEnvName", CustomEnvClass)
    User->>make: make("CustomEnvName", env_num=10)
    make->>Env: Create multiple instances
    make->>Wrapper: Apply wrappers
    make->>VecEnv: Create vectorized environment
    VecEnv->>User: Return environment
```

Sources: [examples/custom_env/pettingzoo_env.py:19-35]()

### Registration Process

1. **Import your environment class and registration function**:
   ```python
   from your_module import YourEnvironment
   from openrl.envs.PettingZoo.registration import register  # For PettingZoo environments
   # OR
   from openrl.envs.gym.registration import register  # For Gymnasium environments
   ```

2. **Register your environment with a name**:
   ```python
   register("YourEnvironmentName", YourEnvironment)
   ```

3. **Create the environment using `make`**:
   ```python
   from openrl.envs.common import make
   
   env = make(
       "YourEnvironmentName",
       env_num=10,  # Number of parallel environments
       asynchronous=True,  # Use AsyncVectorEnv for parallel execution
       # Additional parameters passed to your environment
   )
   ```

Sources: [examples/custom_env/pettingzoo_env.py:19-35]()

## Complex Custom Environment Example

### Rock-Paper-Scissors Environment

The Rock-Paper-Scissors example demonstrates a complete multi-agent environment implementation:

```python
class RockPaperScissors(AECEnv):
    metadata = {"render_modes": ["human"], "name": "rps_v2"}
    
    def __init__(self, id, render_mode=None):
        self.possible_agents = ["player_" + str(r) for r in range(2)]
        self.agent_name_mapping = dict(
            zip(self.possible_agents, list(range(len(self.possible_agents))))
        )
        self._action_spaces = {agent: Discrete(3) for agent in self.possible_agents}
        self._observation_spaces = {
            agent: Discrete(4) for agent in self.possible_agents
        }
        self.render_mode = render_mode
```

Key implementation details:

1. **Game Logic**: Actions (rock, paper, scissors) and rewards based on game rules
   ```python
   REWARD_MAP = {
       (ROCK, ROCK): (0, 0),
       (ROCK, PAPER): (-1, 1),
       (ROCK, SCISSORS): (1, -1),
       # ...
   }
   ```

2. **Agent Iteration**: Uses PettingZoo's agent selector for turn-based execution
   ```python
   self._agent_selector = agent_selector(self.agents)
   self.agent_selection = self._agent_selector.next()
   ```

3. **Integration with OpenRL**: Using registration and random opponent wrapper
   ```python
   register("RockPaperScissors", RockPaperScissors)
   
   env = make(
       "RockPaperScissors",
       env_num=10,
       opponent_wrappers=[RandomOpponentWrapper],
   )
   ```

Sources: [examples/custom_env/rock_paper_scissors.py:48-231](), [examples/custom_env/pettingzoo_env.py:19-35]()

## Vectorized Environment Integration

Custom environments are used with OpenRL's vectorized environment system to enable parallel execution:

```mermaid
flowchart TD
    subgraph "Custom Environment Creation"
        CustomEnv["Custom Environment"]
        Registration["register(name, class)"]
        Make["make(name, env_num, asynchronous)"]
    end
    
    subgraph "Vectorization"
        SyncVecEnv["SyncVectorEnv"]
        AsyncVecEnv["AsyncVectorEnv"]
        envs["env1, env2, ..., envN"]
    end
    
    subgraph "Environment Operations"
        reset["reset()"]
        step["step(actions)"]
        wrappers["Apply Wrappers"]
    end
    
    CustomEnv --> Registration
    Registration --> Make
    Make --> |"asynchronous=False"| SyncVecEnv
    Make --> |"asynchronous=True"| AsyncVecEnv
    
    SyncVecEnv --> envs
    AsyncVecEnv --> envs
    
    envs --> reset
    envs --> step
    envs --> wrappers
```

Sources: [openrl/envs/vec_env/sync_venv.py:35-355]()

The vectorized environment system:

1. Creates multiple copies of your environment for parallel execution
2. Handles synchronization between environments
3. Batches observations, actions, and rewards
4. Applies common wrappers to all environments

When your custom environment is integrated with this system, it gets these benefits automatically.

## Best Practices

When creating custom environments for OpenRL:

1. **Follow the relevant interface** (Gymnasium or PettingZoo) completely
2. **Consider vectorization compatibility** by ensuring your environment can be reset and stepped consistently
3. **Use wrappers for common modifications** rather than building them into your environment
4. **Handle randomness properly** by using the provided seed in reset
5. **Document spaces clearly** to ensure compatibility with neural networks

## Conclusion

Creating custom environments in OpenRL allows you to define new reinforcement learning tasks while leveraging the framework's powerful training infrastructure. Whether you're implementing an environment from scratch or wrapping an existing one, OpenRL provides the tools to integrate it smoothly into the training pipeline.

For environments with special requirements, consider extending the appropriate base wrapper classes to modify observations, rewards, or multi-agent behavior.

---

# Page: NLP Environments

# NLP Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/envs/nlp/daily_dialog_env.py](openrl/envs/nlp/daily_dialog_env.py)
- [openrl/envs/nlp/fake_dialog_env.py](openrl/envs/nlp/fake_dialog_env.py)
- [openrl/envs/nlp/rewards/intent.py](openrl/envs/nlp/rewards/intent.py)
- [openrl/envs/nlp/rewards/kl_penalty.py](openrl/envs/nlp/rewards/kl_penalty.py)
- [openrl/envs/nlp/utils/metrics/meteor.py](openrl/envs/nlp/utils/metrics/meteor.py)
- [openrl/envs/vec_env/wrappers/reward_wrapper.py](openrl/envs/vec_env/wrappers/reward_wrapper.py)
- [openrl/modules/networks/policy_network_gpt.py](openrl/modules/networks/policy_network_gpt.py)
- [openrl/modules/networks/value_network_gpt.py](openrl/modules/networks/value_network_gpt.py)
- [openrl/modules/utils/valuenorm.py](openrl/modules/utils/valuenorm.py)
- [openrl/rewards/nlp_reward.py](openrl/rewards/nlp_reward.py)

</details>



This document describes the Natural Language Processing (NLP) environments in OpenRL, which enable users to train reinforcement learning agents on language-based tasks. These environments provide a standardized interface for text generation tasks such as dialogue systems. For information about other environment types in OpenRL, see [Environment System](#2).

## Overview

OpenRL's NLP environments allow reinforcement learning agents to generate and improve text through interaction with specialized environments. The primary environment implementation is `DailyDialogEnv`, which is designed for conversational dialogue tasks. These environments follow the Gymnasium API standard while handling the complexities of tokenized text processing.

```mermaid
graph TD
    subgraph "NLP Environment Architecture"
        NLPEnv["NLP Environment Classes"]
        Rewards["Reward Functions"]
        Networks["NLP Neural Networks"]
        
        NLPEnv --> DailyDialog["DailyDialogEnv"]
        NLPEnv --> FakeDialog["FakeDialogEnv (Testing)"]
        
        Rewards --> KLPenalty["KLPenalty"]
        Rewards --> Intent["Intent"]
        Rewards --> Meteor["Meteor"]
        
        Networks --> PolicyNet["PolicyNetworkGPT"]
        Networks --> ValueNet["ValueNetworkGPT"]
        
        DailyDialog --> Rewards
        DailyDialog --> Networks
    end
```

Sources:
- [openrl/envs/nlp/daily_dialog_env.py]()
- [openrl/envs/nlp/fake_dialog_env.py]()
- [openrl/rewards/nlp_reward.py]()
- [openrl/modules/networks/policy_network_gpt.py]()
- [openrl/modules/networks/value_network_gpt.py]()

## Environment Implementation

### DailyDialogEnv

The main NLP environment in OpenRL is the `DailyDialogEnv` class, which implements a Gymnasium-compatible environment for training agents on dialogue generation tasks. The environment uses a transformer-based tokenizer (typically from the Hugging Face library) to encode and decode text.

```mermaid
flowchart LR
    subgraph "DailyDialogEnv Workflow"
        Reset["reset()"] --> Sample["Sample dialogue from dataset"]
        Sample --> InitObs["Initialize observation"]
        InitObs --> ReturnObs["Return tokenized observation"]
        
        Step["step(action)"] --> UpdateObs["Update observation with new token"]
        UpdateObs --> CheckDone["Check if episode is done"]
        CheckDone --> ComputeReward["Compute reward if done"]
        ComputeReward --> ReturnStep["Return obs, reward, done, info"]
    end
```

The environment handles the following key tasks:
- Tokenizing and encoding text inputs
- Managing dialogue context
- Processing actions (token IDs) from the agent
- Computing rewards through specialized reward functions
- Providing observations in the format expected by transformer models

Sources:
- [openrl/envs/nlp/daily_dialog_env.py:16-220]()

### Observation and Action Spaces

The observation space in `DailyDialogEnv` is a dictionary space with two key components:

```python
DictSpace({
    "input_encoded_pt": Box(low=0, high=vocab_size, shape=(max_text_length + max_steps,)),
    "input_attention_mask_pt": Box(low=0, high=1, shape=(max_text_length + max_steps,))
})
```

Where:
- `input_encoded_pt` contains the token IDs of the input text
- `input_attention_mask_pt` contains the attention mask (1 for tokens, 0 for padding)

The action space is a `Discrete` space representing the vocabulary size of the tokenizer:

```python
Discrete(n=vocab_size)
```

Sources:
- [openrl/envs/nlp/daily_dialog_env.py:73-95]()

## Reward Functions

OpenRL provides several specialized reward functions for NLP tasks:

### KL Penalty

The `KLPenalty` module computes the Kullback-Leibler divergence between the agent's policy and a reference language model. This penalizes the agent for diverging too far from the reference model's language distribution, encouraging coherent text generation.

```mermaid
flowchart TD
    subgraph "KLPenalty Workflow"
        Input["Input: Observations, Actions, Action Log Probs"] --> LoadRef["Load reference model"]
        LoadRef --> ComputeLogits["Compute reference model logits"]
        ComputeLogits --> CalcDist["Calculate probability distribution"]
        CalcDist --> ComputeKL["Compute KL divergence"]
        ComputeKL --> ScaleReward["Scale reward by alpha"]
        ScaleReward --> Return["Return negative KL as reward"]
    end
```

The `KLPenalty` class dynamically adjusts the penalty coefficient (`alpha`) based on the average KL divergence, aiming to maintain a target KL value.

Sources:
- [openrl/envs/nlp/rewards/kl_penalty.py:28-188]()

### Intent Reward

The `Intent` reward function evaluates whether the generated text matches a target dialogue intent. It uses a pre-trained classifier model to predict the intent of the generated text and rewards the agent when this matches the target intent.

```mermaid
flowchart TD
    subgraph "Intent Reward Workflow"
        Input["Input: Generated texts, Target intents"] --> TokenizeText["Tokenize text inputs"]
        TokenizeText --> ClassifierModel["Run intent classifier model"]
        ClassifierModel --> GetPredictions["Get predicted intents"]
        GetPredictions --> Compare["Compare with target intents"]
        Compare --> CalculateReward["Calculate reward based on match"]
        CalculateReward --> Return["Return reward and info"]
    end
```

Sources:
- [openrl/envs/nlp/rewards/intent.py:27-149]()

### METEOR

OpenRL also includes the METEOR metric for evaluating text generation quality, which compares generated text to reference texts based on exact matches, stemmed matches, and synonyms.

Sources:
- [openrl/envs/nlp/utils/metrics/meteor.py]()
- [openrl/envs/nlp/rewards/meteor.py]()

## Neural Network Architecture

OpenRL provides specialized neural network architectures for NLP tasks, designed to work with transformer-based language models:

### PolicyNetworkGPT

`PolicyNetworkGPT` is a policy network implementation for GPT-style language models. It takes tokenized text as input and produces a probability distribution over the next token.

Key features:
- Loads a pre-trained transformer model from Hugging Face
- Supports DeepSpeed, data parallel, and model parallel modes
- Handles tokenized observations and attention masks
- Uses categorical distribution for action sampling

Sources:
- [openrl/modules/networks/policy_network_gpt.py:38-217]()

### ValueNetworkGPT

`ValueNetworkGPT` is a value network implementation based on GPT-style language models. It estimates the value (expected return) of a given language state.

Key features:
- Shares architecture with the policy network but adds a value head
- Processes the same observation format as the policy network
- Returns state value estimates for PPO training
- Supports value normalization

Sources:
- [openrl/modules/networks/value_network_gpt.py:37-149]()

## Integration with Reward System

The NLP environments integrate with OpenRL's reward system through the `RewardWrapper` class. The `NLPReward` class implements both step-level and batch-level rewards:

```mermaid
flowchart TD
    subgraph "NLP Reward System"
        Env["Environment"] --> |"observations,\nactions"| RW["RewardWrapper"]
        RW --> |"step data"| NLPReward["NLPReward"]
        
        NLPReward --> StepReward["step_reward()"]
        NLPReward --> BatchReward["batch_rewards()"]
        
        StepReward --> KLPen["KLPenalty"]
        BatchReward --> IntentAcc["Intent Accuracy"]
        
        KLPen --> UpdatedR["Updated rewards"]
        IntentAcc --> UpdatedR
    end
```

- Step rewards (like KL penalty) are calculated at each environment step
- Batch rewards (like intent matching) are calculated at the end of episodes
- The system maintains information needed to adjust reward coefficients (like KL alpha)

Sources:
- [openrl/rewards/nlp_reward.py:12-129]()
- [openrl/envs/vec_env/wrappers/reward_wrapper.py:28-60]()

## Training Configuration

Training NLP agents typically requires specific configuration parameters. OpenRL provides template YAML configuration files for NLP training:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| `model_path` | Path to pre-trained language model | `rajkumarrrk/gpt2-fine-tuned-on-daily-dialog` |
| `tokenizer_path` | Path to tokenizer | `gpt2` |
| `data_path` | Path to dialogue dataset | `daily_dialog` |
| `use_deepspeed` | Whether to use DeepSpeed for acceleration | `true` |
| `ref_model` | Reference model for KL penalty | `rajkumarrrk/gpt2-fine-tuned-on-daily-dialog` |
| `intent_model` | Model for intent classification | `rajkumarrrk/roberta-daily-dialog-intent-classifier` |

Sources:
- [examples/nlp/nlp_ppo.yaml]()
- [examples/nlp/nlp_ppo_ds.yaml]()

## Training Examples

Here's an example showing how to set up and train a PPO agent on a dialogue task:

```python
# Create environment
env = make(
    "daily_dialog",
    env_num=5,
    asynchronous=True,
    cfg=cfg,
)

# Create neural networks
model_dict = {"policy": PolicyNetworkGPT, "critic": ValueNetworkGPT}
net = Net(env, device="cuda", cfg=cfg, model_dict=model_dict)

# Initialize agent
agent = Agent(net, use_wandb=True)

# Start training
agent.train(total_time_steps=100000)
agent.save("./ppo_agent")
```

For larger models, DeepSpeed integration is available to optimize memory usage and enable training of larger models:

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

Sources:
- [examples/nlp/train_ppo.py:11-42]()
- [examples/nlp/README.md:1-26]()

## Conclusion

OpenRL's NLP environments provide a comprehensive framework for training reinforcement learning agents on natural language generation tasks. The system integrates transformer-based language models with RL algorithms like PPO, enabling techniques such as RLHF (Reinforcement Learning from Human Feedback) for fine-tuning language models based on reward signals.

---

# Page: Agents and Algorithms

# Agents and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/drivers/onpolicy_driver.py](openrl/drivers/onpolicy_driver.py)
- [openrl/drivers/rl_driver.py](openrl/drivers/rl_driver.py)
- [openrl/modules/common/ppo_net.py](openrl/modules/common/ppo_net.py)
- [openrl/runners/common/ppo_agent.py](openrl/runners/common/ppo_agent.py)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)

</details>



This document provides an overview of the reinforcement learning agents and algorithms available in the OpenRL framework. It explains the architecture of agents, their relationship with algorithms, and how they work together during the training process. For environment-related information, see [Environment System](#2), and for training infrastructure details, see [Training Infrastructure](#4).

## 1. Overview of Agent Architecture

In OpenRL, agents are high-level components that encapsulate the reinforcement learning process. They coordinate environment interactions, network updates, and training procedures. Each agent implements a specific algorithm and provides a consistent interface for training and inference.

```mermaid
classDiagram
    class BaseAgent {
        <<abstract>>
        +act()
        +train()
        +reset()
    }
    
    class RLAgent {
        +net: BaseNet
        +_env: Environment
        +_cfg: Config
        +save()
        +load()
        +set_env()
    }
    
    class PPOAgent {
        +train()
        +act()
    }
    
    class DQNAgent {
        +train()
        +act()
    }
    
    class VDNAgent {
        +train()
        +act()
    }
    
    BaseAgent <|-- RLAgent
    RLAgent <|-- PPOAgent
    RLAgent <|-- DQNAgent
    RLAgent <|-- VDNAgent
```

The agent hierarchy starts with a base agent class that defines the fundamental interface. The `RLAgent` class extends this with functionality common to all reinforcement learning agents, while specialized agents like `PPOAgent`, `DQNAgent`, and `VDNAgent` implement specific algorithms.

Sources: [openrl/runners/common/rl_agent.py:35-214](), [openrl/runners/common/ppo_agent.py:39-158]()

## 2. Agents and Neural Networks

Agents work with neural networks that implement the policy and/or value functions. Each agent type is associated with a specific network architecture suited for the corresponding algorithm.

```mermaid
flowchart TD
    subgraph "Agent"
        A["RLAgent"] --> B["PPOAgent"]
        A --> C["DQNAgent"]
        A --> D["VDNAgent"]
    end
    
    subgraph "Neural Network"
        E["BaseNet"] --> F["PPONet"]
        E --> G["QNetwork"]
        E --> H["VDNNetwork"]
    end
    
    subgraph "Module"
        I["BaseModule"] --> J["PPOModule"]
        I --> K["DQNModule"]
        I --> L["VDNModule"]
    end
    
    B --- F
    C --- G
    D --- H
    
    F --- J
    G --- K
    H --- L
```

Each agent contains a network component that handles the neural network operations. For example, the `PPOAgent` uses `PPONet`, which contains a `PPOModule` that implements the actual network architecture.

Sources: [openrl/runners/common/ppo_agent.py:40-62](), [openrl/modules/common/ppo_net.py:50-144]()

## 3. The Training Process

The training process involves interaction between the agent, algorithm, environment, and data buffer. The following diagram illustrates this process for the PPO algorithm:

```mermaid
sequenceDiagram
    participant Agent as "PPOAgent"
    participant Driver as "OnPolicyDriver"
    participant Env as "Environment"
    participant Buffer as "ReplayBuffer"
    participant Algorithm as "PPOAlgorithm"
    
    Agent->>Driver: run()
    Driver->>Env: reset()
    Env-->>Driver: initial observations
    Driver->>Buffer: init_buffer(observations)
    
    loop For each episode
        loop For each step in episode_length
            Driver->>Algorithm: get_actions(observations)
            Algorithm-->>Driver: actions, values, log_probs
            Driver->>Env: step(actions)
            Env-->>Driver: next_obs, rewards, dones, infos
            Driver->>Buffer: add2buffer(data)
        end
        
        Driver->>Algorithm: compute_returns()
        Driver->>Algorithm: train(buffer.data)
        Algorithm-->>Driver: train_infos
        Driver->>Buffer: after_update()
    end
    
    Driver-->>Agent: training complete
```

During training, the agent creates an appropriate driver (on-policy for PPO, off-policy for DQN/VDN), which handles the interaction loop between the environment and the algorithm. The driver collects experiences from the environment, stores them in a buffer, and periodically updates the policy using the algorithm.

Sources: [openrl/runners/common/ppo_agent.py:64-132](), [openrl/drivers/onpolicy_driver.py:32-279](), [openrl/drivers/rl_driver.py:27-180]()

## 4. Available Algorithms

OpenRL provides several reinforcement learning algorithms that can be used with appropriate agents:

| Algorithm | Description | Agent Type | Suitable Environments |
|-----------|-------------|------------|------------------------|
| PPO (Proximal Policy Optimization) | On-policy algorithm using a clipped surrogate objective function | PPOAgent | Continuous and discrete action spaces |
| DQN (Deep Q-Network) | Off-policy algorithm for value-based learning | DQNAgent | Discrete action spaces |
| VDN (Value Decomposition Network) | Multi-agent algorithm for cooperative tasks | VDNAgent | Multi-agent environments |

Each algorithm is implemented as a separate class that inherits from `BaseAlgorithm`. For detailed explanations of each algorithm, refer to the corresponding subpages: [PPO](#3.1), [DQN](#3.2), and [VDN](#3.3).

## 5. Using Callbacks with Agents

OpenRL provides a comprehensive callback system that allows you to monitor and control the training process. Callbacks can be used to implement features like model checkpointing, early stopping, and evaluation.

```mermaid
flowchart TD
    subgraph "Callback Hierarchy"
        A["BaseCallback"] --> B["EventCallback"]
        A --> C["CallbackList"]
        A --> D["ConvertCallback"]
        B --> E["EvalCallback"]
        B --> F["EveryNTimesteps"]
    end
    
    subgraph "Stopping Conditions"
        G["StopTrainingOnRewardThreshold"]
        H["StopTrainingOnMaxEpisodes"]
        I["StopTrainingOnNoModelImprovement"]
    end
    
    subgraph "Other Callbacks"
        J["CheckpointCallback"]
        K["ProgressBarCallback"]
    end
    
    E --- G
    E --- H
    E --- I
    F --- J
```

Callbacks are triggered at specific points during training, such as before/after steps, rollouts, or training. Multiple callbacks can be combined using `CallbackList` to create sophisticated monitoring and control logic.

Sources: [openrl/utils/callbacks/callbacks.py:14-309](), [openrl/utils/callbacks/callbacks_factory.py:1-68](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### 5.1 Example Callback Configuration

Here's an example of how to configure callbacks in a YAML file:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  - id: "StopTrainingOnMaxEpisodes"
    args: {
      "max_episodes": 25,
      "verbose": 1,
    }
  - id: "EvalCallback"
    args: {
      "eval_env": { "id": "CartPole-v1","env_num": 5 },
      "n_eval_episodes": 5,
      "eval_freq": 500,
      "log_path": "./results/eval_log_path",
      "best_model_save_path": "./results/best_model/",
      "deterministic": true,
      "render": false,
      "callbacks_on_new_best": [
        {
          id: "StopTrainingOnRewardThreshold",
          args: {
            "reward_threshold": 500,
            "verbose": 1,
          }
        }
      ]
    }
```

This configuration creates a progress bar, limits training to 25 episodes, and periodically evaluates the agent, stopping training if a reward threshold is reached.

Sources: [examples/cartpole/callbacks.yaml:1-64]()

## 6. Agent API Examples

### 6.1 Creating and Training a PPO Agent

```python
from openrl.envs.common import make
from openrl.modules.common import PPONet
from openrl.runners.common import PPOAgent

# Create environment
env = make("CartPole-v1", env_num=4)

# Create network
net = PPONet(env)

# Create agent
agent = PPOAgent(net, env)

# Train agent
agent.train(total_time_steps=10000)

# Save trained agent
agent.save("./trained_agent")
```

### 6.2 Using a Trained Agent for Inference

```python
from openrl.envs.common import make
from openrl.modules.common import PPONet
from openrl.runners.common import PPOAgent

# Create environment
env = make("CartPole-v1", env_num=1)

# Create network and agent
net = PPONet(env)
agent = PPOAgent(net, env)

# Load trained weights
agent.load("./trained_agent")

# Use agent for inference
obs = env.reset()
while True:
    action, _ = agent.act(obs, deterministic=True)
    obs, reward, done, info = env.step(action)
    if done:
        break
```

## 7. Advanced Features

### 7.1 RNN Support

OpenRL agents support recurrent neural networks for handling partially observable environments. The `PPONet` class demonstrates this with its handling of RNN states:

```python
# Reset RNN states when episodes end
def reset_rnn_states(rnn_states, episode_starts, env_num, agent_num, rnn_layers, hidden_size):
    episode_starts = np.repeat(copy.copy(episode_starts), agent_num)
    episode_starts = episode_starts[:, None, None]
    mask = 1 - episode_starts
    rnn_states *= mask
    return rnn_states
```

Sources: [openrl/modules/common/ppo_net.py:33-47](), [openrl/modules/common/ppo_net.py:112-119]()

### 7.2 Multi-Agent Support

OpenRL supports multi-agent environments through agents like `VDNAgent`. These agents can handle multiple agents cooperating or competing in the same environment, with specialized algorithms for multi-agent learning.

## 8. Summary

The Agents and Algorithms system is a core component of OpenRL, providing a flexible framework for implementing and experimenting with various reinforcement learning approaches. The modular design allows for easy extension with new algorithms while maintaining a consistent interface for training and inference.

---

# Page: PPO (Proximal Policy Optimization)

# PPO (Proximal Policy Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/gridworld.jpg](docs/images/gridworld.jpg)
- [docs/images/pong.png](docs/images/pong.png)
- [examples/atari/README.md](examples/atari/README.md)
- [examples/atari/atari_ppo.yaml](examples/atari/atari_ppo.yaml)
- [examples/atari/train_ppo.py](examples/atari/train_ppo.py)
- [openrl/configs/config.py](openrl/configs/config.py)
- [openrl/drivers/onpolicy_driver.py](openrl/drivers/onpolicy_driver.py)
- [openrl/drivers/rl_driver.py](openrl/drivers/rl_driver.py)
- [openrl/envs/wrappers/monitor.py](openrl/envs/wrappers/monitor.py)
- [openrl/modules/common/ppo_net.py](openrl/modules/common/ppo_net.py)
- [openrl/runners/common/ppo_agent.py](openrl/runners/common/ppo_agent.py)

</details>



This page describes the Proximal Policy Optimization (PPO) implementation in OpenRL. PPO is an on-policy reinforcement learning algorithm that uses a clipped surrogate objective to prevent excessively large policy updates, making it more stable and sample-efficient than many other policy gradient methods.

## Overview of PPO in OpenRL

PPO in OpenRL is implemented as a modular system with several key components that work together to provide a complete algorithm implementation. The framework follows an agent-based design where a `PPOAgent` coordinates the training process using a neural network model (`PPONet`) and an on-policy driver for experience collection.

```mermaid
graph TD
    subgraph "User API"
        A["Environment Creation (make)"] --> B["PPONet Creation"]
        B --> C["PPOAgent Creation"] 
        C --> D["agent.train()"]
    end
    
    subgraph "PPO Core Components"
        E["PPOAgent"] --> F["PPONet"]
        F --> G["PPOModule"]
        E --> H["OnPolicyDriver"]
        H --> I["PPOAlgorithm"]
        H --> J["ReplayBuffer"]
    end
    
    D --> E
    I --> K["Policy Network"]
    I --> L["Value Network"]
```

Sources: `openrl/runners/common/ppo_agent.py`, `openrl/modules/common/ppo_net.py`, `openrl/drivers/onpolicy_driver.py`

## Key Components

### PPOAgent

The `PPOAgent` class serves as the main interface for users. It initializes and coordinates the training process, and provides methods for action selection during evaluation.

Key responsibilities:
- Setting up the training environment
- Initializing algorithm components (network, buffer, trainer)
- Managing the training loop
- Providing inference capabilities (`act` method)

### PPONet

The `PPONet` class manages the neural network architecture for PPO. It provides methods for:
- Processing observations and selecting actions
- Managing recurrent state (if using recurrent networks)
- Initializing and resetting network states

### OnPolicyDriver

The `OnPolicyDriver` handles the training loop for PPO, coordinating:
- Experience collection through environment interaction
- Computing returns and advantages
- Updating the policy and value networks

## Training Process

The PPO training process in OpenRL follows these steps:

```mermaid
flowchart TD
    A["agent.train()"] --> B["Initialize Components"]
    B --> C["Reset Environment"] 
    C --> D["Collect Experiences (actor_rollout)"]
    D --> E["Compute Returns & Advantages"]
    E --> F["PPO Update (Multiple Epochs)"]
    F --> G["Reset Buffer"]
    G --> H["End of Episodes?"]
    H -->|No| D
    H -->|Yes| I["Return Trained Agent"]
    
    subgraph "Experience Collection"
        D1["Get Observations"] --> D2["Forward Through Policy Network"]
        D2 --> D3["Sample Actions"]
        D3 --> D4["Execute in Environment"]
        D4 --> D5["Store Transitions in Buffer"]
    end
    
    subgraph "PPO Update"
        F1["Mini-batch Sampling"] --> F2["Compute Policy Ratio"]
        F2 --> F3["Clip Ratio"]
        F3 --> F4["Calculate Policy & Value Losses"]
        F4 --> F5["Update Networks"]
    end
    
    D -.-> D1
    F -.-> F1
```

Sources: `openrl/drivers/onpolicy_driver.py`, `openrl/drivers/rl_driver.py`

### Experience Collection

The experience collection process begins in `OnPolicyDriver.actor_rollout()`, which:
1. Collects state observations from the environment
2. Gets actions from the policy network
3. Executes actions in the environment
4. Stores transitions (observations, actions, rewards, etc.) in the buffer

Key code paths:
- Action selection: `OnPolicyDriver.act()` [openrl/drivers/onpolicy_driver.py:235-279]()
- Experience storage: `OnPolicyDriver.add2buffer()` [openrl/drivers/onpolicy_driver.py:80-152]()

### Advantage Computation

After collecting a batch of experiences, the driver computes returns and advantages in `OnPolicyDriver.compute_returns()`:
- Uses Generalized Advantage Estimation (GAE) when enabled
- Bootstraps from the value function to estimate returns
- Computes advantages to guide policy updates

### PPO Update

The PPO update involves multiple optimization epochs on the collected data:
1. Computing the ratio between new and old policy probabilities
2. Clipping the ratio to prevent excessive updates (based on clip_param)
3. Computing policy loss, value loss, and entropy bonus
4. Updating networks via gradient descent

## Configuration Parameters

PPO in OpenRL has numerous configurable parameters:

| Parameter | Description | Default | Config Path |
|-----------|-------------|---------|------------|
| `ppo_epoch` | Number of optimization epochs per batch | 10 | `cfg.ppo_epoch` |
| `clip_param` | PPO clipping parameter | 0.2 | `cfg.clip_param` |
| `value_loss_coef` | Value function loss weight | 0.5 | `cfg.value_loss_coef` |
| `entropy_coef` | Entropy bonus coefficient | 0.01 | `cfg.entropy_coef` |
| `lr` | Learning rate | 5e-4 | `cfg.lr` |
| `gamma` | Discount factor | 0.99 | `cfg.gamma` |
| `gae_lambda` | GAE lambda parameter | 0.95 | `cfg.gae_lambda` |
| `use_gae` | Whether to use GAE | True | `cfg.use_gae` |
| `max_grad_norm` | Gradient clipping threshold | 10 | `cfg.max_grad_norm` |
| `num_mini_batch` | Number of mini-batches | 1 | `cfg.num_mini_batch` |
| `use_valuenorm` | Normalize value function | True | `cfg.use_valuenorm` |
| `use_adv_normalize` | Normalize advantages | False | `cfg.use_adv_normalize` |

Sources: `openrl/configs/config.py:668-776`

## Example Usage

Here's an example of using PPO to train an agent on Atari Pong:

```python
from openrl.envs.common import make
from openrl.envs.wrappers.atari_wrappers import NoopResetEnv, FireResetEnv, WarpFrame, ClipRewardEnv
from openrl.envs.wrappers.image_wrappers import TransposeImage
from openrl.modules.common import PPONet as Net
from openrl.runners.common import PPOAgent as Agent

# Environment wrappers for Atari
env_wrappers = [Monitor, NoopResetEnv, FireResetEnv, WarpFrame, ClipRewardEnv, TransposeImage]

# Create environment
env = make("ALE/Pong-v5", env_num=16, asynchronous=True, env_wrappers=env_wrappers)

# Create neural network
net = Net(env, device="cuda")

# Create agent and train
agent = Agent(net, use_wandb=True, project_name="Pong-v5")
agent.train(total_time_steps=5000000)

# Save the trained agent
agent.save("./ppo_agent/")
```

Sources: `examples/atari/train_ppo.py`

## Code Structure Diagram

The following diagram shows the code structure and flow during PPO training:

```mermaid
graph TD
    subgraph "User Code"
        A["Create Environment (make)"] --> B["Create PPONet"]
        B --> C["Create PPOAgent"]
        C --> D["agent.train()"]
    end
    
    D --> E["PPOAgent.train()" ]
    
    subgraph "Training Setup"
        E --> F["Create PPOAlgorithm"]
        E --> G["Create ReplayBuffer"]
        E --> H["Create OnPolicyDriver"]
        E --> I["Initialize Logger"]
    end
    
    subgraph "OnPolicyDriver"
        H --> J["_inner_loop()" ]
        J --> K["actor_rollout()"]
        K --> L["act(): Select Actions"]
        L --> M["env.step(): Execute Actions"]
        M --> N["add2buffer(): Store Experiences"]
        N --> O["compute_returns(): Calculate Advantages"]
        O --> P["learner_update(): Update Networks"]
    end
    
    subgraph "PPOAlgorithm" 
        P --> Q["PPOAlgorithm.train()"]
        Q --> R["Compute Policy Ratio"]
        R --> S["Clip Policy Ratio"]
        S --> T["Calculate Policy Loss"]
        S --> U["Calculate Value Loss"]
        T --> V["Add Entropy Bonus"]
        V --> W["Backpropagate & Update Networks"]
    end
```

Sources: `openrl/runners/common/ppo_agent.py`, `openrl/drivers/onpolicy_driver.py`

## Advanced Features

### Vectorized Environments

PPO in OpenRL uses vectorized environments for parallel data collection:

```mermaid
graph TD
    A["PPOAgent.train()"] --> B["OnPolicyDriver"]
    B --> C["BaseVecEnv (Vectorized Environment)"]
    C --> D1["Environment 1"]
    C --> D2["Environment 2"]
    C --> D3["..."]
    C --> Dn["Environment n"]
    
    D1 --> E["Parallel Experience Collection"]
    D2 --> E
    D3 --> E
    Dn --> E
    
    E --> F["Collected Batch of Experiences"]
    F --> G["PPO Update"]
```

Sources: `openrl/drivers/onpolicy_driver.py`

### Recurrent Neural Networks

For partially observable environments, PPO supports recurrent policies:

```mermaid
graph LR
    A["Observation"] --> B["Feature Extractor"]
    B --> C["RNN (GRU/LSTM)"]
    C <--> D["Hidden State"]
    C --> E["Policy Head"]
    C --> F["Value Head"]
    E --> G["Action Distribution"]
    F --> H["Value Estimate"]
```

Recurrent policies are configured via parameters:
- `use_recurrent_policy`: Enable recurrent networks
- `rnn_type`: Type of RNN ("gru" or "lstm")
- `recurrent_N`: Number of recurrent layers

Sources: `openrl/modules/common/ppo_net.py`

## Example Configuration

For Atari games, a common configuration is:

```yaml
seed: 0
lr: 2.5e-4
critic_lr: 2.5e-4
episode_length: 128
gamma: 0.99
ppo_epoch: 3
gain: 0.01
use_linear_lr_decay: true
use_share_model: true
entropy_coef: 0.01
hidden_size: 512
num_mini_batch: 8
clip_param: 0.2
value_loss_coef: 0.5
max_grad_norm: 10
use_recurrent_policy: false
use_valuenorm: true
use_adv_normalize: true
```

Sources: `examples/atari/atari_ppo.yaml`

## Conclusion

The PPO implementation in OpenRL provides a flexible, modular, and efficient framework for reinforcement learning. With its configurable parameters, support for vectorized environments, and integration with various neural network architectures, it serves as a powerful tool for a wide range of reinforcement learning tasks.

---

# Page: DQN (Deep Q-Network)

# DQN (Deep Q-Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/algorithms/dqn.py](openrl/algorithms/dqn.py)
- [openrl/buffers/__init__.py](openrl/buffers/__init__.py)
- [openrl/buffers/offpolicy_replay_data.py](openrl/buffers/offpolicy_replay_data.py)
- [openrl/drivers/offpolicy_driver.py](openrl/drivers/offpolicy_driver.py)
- [openrl/modules/dqn_module.py](openrl/modules/dqn_module.py)
- [openrl/modules/networks/q_network.py](openrl/modules/networks/q_network.py)
- [openrl/runners/common/dqn_agent.py](openrl/runners/common/dqn_agent.py)
- [tests/test_algorithm/test_dqn_algorithm.py](tests/test_algorithm/test_dqn_algorithm.py)

</details>



## Purpose and Scope

This page documents the Deep Q-Network (DQN) implementation in OpenRL. It covers the architecture, components, and interactions of the DQN algorithm, as well as how to use it for training agents. DQN is an off-policy reinforcement learning algorithm that uses a neural network to approximate the optimal action-value function (Q-function).

## Overview

DQN in OpenRL follows the standard implementation with several key improvements from the original algorithm, including:

- Target network for stability
- Experience replay for sample efficiency
- Configurable network architectures (MLP, CNN, RNN)
- Epsilon-greedy exploration with annealing

The implementation is modular and allows for customization of various components.

## Architecture

### DQN System Components

```mermaid
graph TD
    subgraph "High-Level Interface"
        A["DQNAgent"] --> B["train()"]
    end
    
    subgraph "Algorithm Components"
        C["DQNAlgorithm"] --> D["train()"]
        C --> E["dqn_update()"]
        C --> F["prepare_loss()"]
    end
    
    subgraph "Neural Network"
        G["DQNModule"] --> H["QNetwork"]
        G --> I["TargetQNetwork"]
        H --> J["get_actions()"]
        H --> K["evaluate_actions()"]
    end
    
    subgraph "Environment Interaction"
        L["OffPolicyDriver"] --> M["actor_rollout()"]
        L --> N["act()"]
        L --> O["add2buffer()"]
    end
    
    subgraph "Data Storage"
        P["OffPolicyReplayBuffer"] --> Q["OffPolicyReplayData"]
        Q --> R["feed_forward_generator()"]
    end
    
    A --> C
    A --> L
    A --> P
    L --> G
    L --> P
    C --> G
    C --> P
```

Sources: [openrl/runners/common/dqn_agent.py:36-133](), [openrl/algorithms/dqn.py:30-220](), [openrl/modules/dqn_module.py:31-146](), [openrl/drivers/offpolicy_driver.py:31-287](), [openrl/buffers/offpolicy_replay_data.py:32-366]()

### Training Flow

```mermaid
sequenceDiagram
    participant User
    participant Agent as DQNAgent
    participant Driver as OffPolicyDriver
    participant Env as Environment
    participant Buffer as OffPolicyReplayBuffer
    participant Algo as DQNAlgorithm
    participant QNet as QNetwork
    participant TargetQNet as TargetQNetwork
    
    User->>Agent: train(total_time_steps)
    Agent->>Driver: run()
    
    loop For each episode
        Driver->>QNet: get_actions(obs)
        QNet-->>Driver: q_values, actions
        
        Note over Driver,QNet: Epsilon-greedy exploration
        
        Driver->>Env: step(actions)
        Env-->>Driver: next_obs, rewards, dones
        Driver->>Buffer: insert(data)
        
        Driver->>Algo: train(buffer)
        Algo->>Buffer: feed_forward_generator()
        Buffer-->>Algo: batch of experiences
        
        Algo->>QNet: evaluate_actions(batch)
        QNet-->>Algo: current q_values
        Algo->>TargetQNet: evaluate_actions(next_states)
        TargetQNet-->>Algo: next q_values
        
        Note over Algo: Compute TD target: rewards + gamma * max(next_q_values)
        Note over Algo: Compute loss: MSE(current_q_values, td_targets)
        
        Algo->>QNet: update(loss)
        
        alt Every target_update_frequency steps
            Algo->>TargetQNet: load_state_dict(QNet.state_dict())
        end
    end
    
    Driver-->>Agent: Complete
    Agent-->>User: Trained Agent
```

Sources: [openrl/algorithms/dqn.py:178-220](), [openrl/drivers/offpolicy_driver.py:74-99](), [openrl/drivers/offpolicy_driver.py:138-219]()

## Key Components

### DQNAgent

`DQNAgent` is the high-level interface for creating and training DQN agents. It coordinates all components of the DQN system.

Key responsibilities:
- Initialize network, environment, and training components
- Configure the training process
- Provide a simple API for training and inference

```python
# Example usage
from openrl.runners.common.dqn_agent import DQNAgent

agent = DQNAgent(
    net=network,
    env="CartPole-v1",
    env_num=4
)
agent.train(total_time_steps=100000)
```

Sources: [openrl/runners/common/dqn_agent.py:36-133]()

### DQNModule

`DQNModule` serves as a bridge between the algorithm and the neural networks. It manages both the primary Q-network and the target Q-network.

Key responsibilities:
- Initialize and manage Q-networks
- Provide methods for action selection and evaluation
- Compute Q-values for states and actions

Sources: [openrl/modules/dqn_module.py:31-146]()

### QNetwork

`QNetwork` is the neural network that approximates the Q-function. It estimates the expected future rewards for taking actions in different states.

Architecture features:
- Support for various input types (vector, image, mixed)
- Optional recurrent layers (RNN, GRU, LSTM)
- Customizable hidden layer sizes

Sources: [openrl/modules/networks/q_network.py:31-114]()

### OffPolicyDriver

`OffPolicyDriver` manages the interaction between the agent and the environment. It handles action selection, data collection, and buffer management.

Key functions:
- `actor_rollout()`: Collects experiences from the environment
- `act()`: Selects actions using epsilon-greedy policy
- `add2buffer()`: Adds experiences to the replay buffer

Sources: [openrl/drivers/offpolicy_driver.py:31-287]()

### OffPolicyReplayBuffer

`OffPolicyReplayBuffer` stores and manages experience data for off-policy learning. It provides efficient sampling of experiences for training.

Key features:
- Batch sampling for efficient training
- Support for recurrent networks
- Storage of transitions (states, actions, rewards, next states)

Sources: [openrl/buffers/offpolicy_replay_data.py:32-366]()

### DQNAlgorithm

`DQNAlgorithm` implements the core DQN learning algorithm. It computes the loss function and updates the networks.

Key methods:
- `train()`: Main training loop
- `dqn_update()`: Updates the networks with a batch of data
- `prepare_loss()`: Computes the DQN loss (TD error)

Sources: [openrl/algorithms/dqn.py:30-220]()

## DQN Algorithm Details

The DQN implementation follows these key steps:

1. **Experience Collection**:
   - Select actions using epsilon-greedy policy
   - Interact with environment to collect (state, action, reward, next_state) tuples
   - Store experiences in replay buffer

2. **Training**:
   - Sample mini-batches from replay buffer
   - Compute Q-values for current states: Q(s, a)
   - Compute target Q-values: r + γ * max Q'(s', a')
   - Calculate loss: MSE(Q(s, a), target)
   - Update Q-network parameters
   - Periodically update target network

The core DQN loss calculation is implemented in the `prepare_loss` method:

```python
q_targets = rewards_batch + self.gamma * max_next_q_values * next_masks_batch
q_loss = torch.mean(F.mse_loss(q_values, q_targets.detach()))
```

Sources: [openrl/algorithms/dqn.py:139-176]()

## Epsilon-Greedy Exploration

The DQN implementation uses an epsilon-greedy policy for exploration, with annealing of the exploration rate over time:

```mermaid
graph LR
    A["Initial epsilon (high)"] --> B["Annealing period"]
    B --> C["Final epsilon (low)"]
    
    D["Random action"] <-.-> A
    E["Greedy action"] <-.-> C
    
    subgraph "Action Selection"
        F["Random number < epsilon?"] -- "Yes" --> D
        F -- "No" --> E
    end
```

The epsilon value is calculated based on the current step:

```
epsilon = epsilon_finish + (epsilon_start - epsilon_finish) / epsilon_anneal_time * current_step
```

This gradually transitions from exploration (random actions) to exploitation (greedy actions).

Sources: [openrl/drivers/offpolicy_driver.py:222-263]()

## Replay Buffer Implementation

The replay buffer system in OpenRL implements efficient data storage and sampling for off-policy learning:

```mermaid
graph TD
    A["Experience Collection"]
    B["OffPolicyReplayBuffer"]
    C["OffPolicyReplayData"]
    D["Batch Sampling"]
    E["Algorithm Training"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    subgraph "Buffer Data"
        F["Observations"]
        G["Actions"]
        H["Rewards"]
        I["Next Observations"]
        J["Masks/Dones"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
```

The buffer supports:
- Fixed-size storage with circular buffer behavior
- Batch sampling for efficient training
- Support for different observation and action spaces
- Compatibility with recurrent networks

Sources: [openrl/buffers/offpolicy_replay_data.py:32-366]()

## Configuration Options

DQN in OpenRL offers numerous configuration options to customize the algorithm:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `epsilon_start` | Initial exploration rate | 1.0 |
| `epsilon_finish` | Final exploration rate | 0.05 |
| `epsilon_anneal_time` | Steps to anneal epsilon | 100000 |
| `buffer_size` | Replay buffer capacity | 10000 |
| `gamma` | Discount factor | 0.99 |
| `train_interval` | Target network update frequency | 100 |
| `hidden_size` | Hidden layer size | 64 |
| `lr` | Learning rate | 0.001 |
| `recurrent_N` | Number of recurrent layers | 1 |
| `use_recurrent_policy` | Use recurrent network | False |

These parameters can be adjusted to optimize performance for different environments.

Sources: [openrl/drivers/offpolicy_driver.py:56-65](), [openrl/algorithms/dqn.py:30-42]()

## Usage Example

Here's a simple example of how to use DQN in OpenRL:

```python
from openrl.runners.common.dqn_agent import DQNAgent
from openrl.envs.common import make
from openrl.modules.dqn_module import DQNModule

# Create environment
env = make("CartPole-v1", env_num=4)

# Create DQN module
module = DQNModule(
    cfg=config,
    input_space=env.observation_space,
    act_space=env.action_space
)

# Create and train agent
agent = DQNAgent(net=module, env=env)
agent.train(total_time_steps=100000)

# Test the trained agent
obs = env.reset()
while True:
    action, _ = agent.act(obs)
    obs, reward, done, info = env.step(action)
    if done.any():
        break
```

Sources: [openrl/runners/common/dqn_agent.py:36-133](), [tests/test_algorithm/test_dqn_algorithm.py:45-85]()

## Related Systems

For information about other reinforcement learning algorithms in OpenRL, see:
- [PPO (Proximal Policy Optimization)](#3.1)
- [VDN (Value Decomposition Network)](#3.3)

For details on the training infrastructure that supports these algorithms, see:
- [Callback System](#4.1)
- [Replay Buffers](#4.2)
- [Drivers](#4.3)

---

# Page: VDN (Value Decomposition Network)

# VDN (Value Decomposition Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/mpe/mpe_vdn.yaml](examples/mpe/mpe_vdn.yaml)
- [examples/mpe/train_vdn.py](examples/mpe/train_vdn.py)
- [openrl/algorithms/vdn.py](openrl/algorithms/vdn.py)
- [openrl/modules/common/vdn_net.py](openrl/modules/common/vdn_net.py)
- [openrl/modules/networks/utils/vdn.py](openrl/modules/networks/utils/vdn.py)
- [openrl/modules/networks/vdn_network.py](openrl/modules/networks/vdn_network.py)
- [openrl/runners/common/vdn_agent.py](openrl/runners/common/vdn_agent.py)

</details>



Value Decomposition Network (VDN) is a multi-agent reinforcement learning algorithm implemented in OpenRL for cooperative tasks where multiple agents need to work together. VDN decomposes a team reward signal into individual agent Q-values by assuming the joint action-value function can be represented as a sum of individual agent value functions.

This page documents the VDN implementation in OpenRL, covering the algorithm architecture, component interaction, and usage in multi-agent environments.

## Core Concept

The fundamental idea behind VDN is to facilitate multi-agent learning by decomposing a shared team reward into individual agent contributions. This allows each agent to learn its own Q-function while still working toward the team objective.

```mermaid
flowchart TD
    subgraph "VDN Concept"
        Q_tot["Joint Q-value function"] --> sum["∑"]
        Q1["Agent 1 Q-value"] --> sum
        Q2["Agent 2 Q-value"] --> sum
        Qn["Agent n Q-value"] --> sum
    end
```

Sources: [openrl/modules/networks/utils/vdn.py:1-11]()

## Architecture Overview

The VDN implementation in OpenRL consists of several interconnected components that work together to enable training and execution of multi-agent policies.

```mermaid
flowchart TD
    subgraph "VDN System Architecture"
        VDNAgent["VDNAgent"] --> VDNNet["VDNNet"]
        VDNAgent --> Driver["OffPolicyDriver"]
        Driver --> VDNAlgorithm["VDNAlgorithm"]
        VDNNet --> VDNModule["VDNModule"]
        VDNModule --> VDNNetwork["VDNNetwork"]
        VDNNetwork --> VDNBase["VDNBase"]
        VDNAlgorithm --> ReplayBuffer["OffPolicyReplayBuffer"]
    end
```

Sources: 
- [openrl/runners/common/vdn_agent.py:35-130]()
- [openrl/modules/common/vdn_net.py:31-112]()
- [openrl/algorithms/vdn.py:30-261]()
- [openrl/modules/networks/vdn_network.py:32-212]()

## Key Components

### 1. VDN Algorithm

The `VDNAlgorithm` class implements the core training logic for VDN. It inherits from `BaseAlgorithm` and provides methods for updating the networks, preparing loss functions, and training.

Key methods:
- `vdn_update`: Updates networks based on sampled experiences
- `prepare_loss`: Calculates Q-value losses
- `train`: Processes data from the replay buffer

The algorithm uses Mean Squared Error (MSE) loss to update Q-values toward target values:

```mermaid
flowchart LR
    subgraph "VDN Algorithm Training Flow"
        sample["Sample from Buffer"] --> qval["Calculate Current Q-values"]
        qval --> joint["Sum Individual Q-values"]
        sample --> next["Calculate Next State Max Q-values"]
        next --> target["Calculate Target Q-values"]
        target --> loss["Calculate MSE Loss"]
        loss --> update["Update Networks"]
        update --> target_update["Update Target Network\n(periodically)"]
    end
```

Sources: [openrl/algorithms/vdn.py:45-219]()

### 2. VDN Network

The `VDNNetwork` class defines the neural network architecture used by VDN. It processes observations to output Q-values for each agent.

Key features:
- MLP, CNN, or mixed observation processing
- Optional recurrent layers (GRU/LSTM)
- Q-value output for each action
- Value decomposition via summation

```mermaid
flowchart TD
    subgraph "VDN Network Architecture"
        obs["Observations"] --> base["Base Network\n(MLP/CNN/Mixed)"]
        base --> rnn["Optional RNN Layer"]
        rnn --> q_out["Q-value Output Layer"]
        q_out --> reshape["Reshape by Agent"]
        reshape --> q_tot["VDNBase\n(Sum across agents)"]
    end
```

Sources: [openrl/modules/networks/vdn_network.py:32-212]()

### 3. VDN Base

The `VDNBase` is a simple module that implements the core value decomposition operation - summing the Q-values across agents:

```python
def forward(self, agent_qs):
    return torch.sum(agent_qs, dim=1, keepdim=True)
```

Sources: [openrl/modules/networks/utils/vdn.py:5-10]()

### 4. VDN Agent

The `VDNAgent` class provides a high-level API for training and using VDN models. It coordinates the interaction between environment, replay buffer, and algorithm.

Key methods:
- `train`: Train the agent using the VDN algorithm
- `act`: Select actions based on current observations

Sources: [openrl/runners/common/vdn_agent.py:35-130]()

## Usage Workflow

Below is a typical workflow for using VDN in OpenRL:

```mermaid
sequenceDiagram
    participant User
    participant VDNAgent
    participant Environment
    participant VDNNet
    participant VDNAlgorithm
    participant ReplayBuffer

    User->>Environment: Create multi-agent environment
    User->>VDNNet: Create neural network
    User->>VDNAgent: Initialize agent
    User->>VDNAgent: Call train()
    
    loop Training Process
        VDNAgent->>Environment: Reset environment
        loop Episode
            VDNAgent->>VDNNet: Get actions
            VDNNet->>VDNAgent: Return actions
            VDNAgent->>Environment: Execute actions
            Environment->>VDNAgent: Return observations, rewards, dones
            VDNAgent->>ReplayBuffer: Store transitions
        end
        VDNAgent->>ReplayBuffer: Sample batch
        ReplayBuffer->>VDNAlgorithm: Provide samples
        VDNAlgorithm->>VDNAlgorithm: Update Q-networks
    end
    
    User->>VDNAgent: Save trained agent
    User->>VDNAgent: Load for evaluation
    User->>VDNAgent: Evaluate policy
```

Sources:
- [examples/mpe/train_vdn.py:1-63]()
- [openrl/runners/common/vdn_agent.py:51-130]()

## Training Example

Here's how to train a VDN agent on a multi-agent environment:

```python
# Create environment
env = make("simple_spread", env_num=100, asynchronous=True)
env = MATWrapper(env)  # Apply multi-agent wrapper

# Create neural network
cfg_parser = create_config_parser()
cfg = cfg_parser.parse_args()
net = Net(env, cfg=cfg, device="cuda")

# Initialize and train agent
agent = Agent(net, use_wandb=True)
agent.train(total_time_steps=5000000)
agent.save("./vdn_agent/")
```

Configuration parameters for VDN can be specified in a YAML file:

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| lr | Learning rate | 7e-4 |
| episode_length | Maximum episode length | 200 |
| num_mini_batch | Number of mini-batches | 20 |
| use_valuenorm | Use value normalization | true |
| target_update_frequency | Update target network frequency | 500 |
| gamma | Discount factor | 0.99 |

Sources:
- [examples/mpe/train_vdn.py:12-33]()
- [examples/mpe/mpe_vdn.yaml:1-29]()

## Implementation Details

### Q-value Calculation

VDN calculates individual agent Q-values and then combines them by summation:

1. Each agent produces Q-values for its actions based on its observations
2. The Q-values are reshaped to identify individual agent values
3. The VDNBase module sums these values across the agent dimension
4. This sum represents the joint action-value function

```mermaid
flowchart TD
    subgraph "Q-value Calculation"
        obs["Agent Observations"] --> features["Extract Features"]
        features --> q_values["Individual Q-values\n(shape: batch_size × n_agent × n_actions)"]
        q_values --> gather["Gather Selected Action Values"]
        gather --> sum["Sum Values Across Agents"]
        sum --> q_tot["Joint Q-value"]
    end
```

Sources: [openrl/modules/networks/vdn_network.py:116-143]()

### Loss Calculation

The training process uses the following steps to calculate loss:

1. Calculate current Q-values for selected actions
2. Calculate maximum Q-values for the next state
3. Compute target Q-values: rewards + gamma × max next Q-values
4. Calculate MSE loss between current and target Q-values
5. Backpropagate and update the networks

Sources: [openrl/algorithms/vdn.py:182-219]()

## Conclusion

VDN is an effective algorithm for cooperative multi-agent reinforcement learning tasks in OpenRL. By decomposing the team reward into individual agent contributions, it enables agents to learn in a decentralized manner while still working toward the team objective.

For information about other multi-agent algorithms, see [Multi-Agent Training](#7.3).

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/algorithms/ppo.py](openrl/algorithms/ppo.py)
- [openrl/buffers/replay_data.py](openrl/buffers/replay_data.py)
- [openrl/modules/utils/util.py](openrl/modules/utils/util.py)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)
- [tests/test_buffer/test_generator.py](tests/test_buffer/test_generator.py)
- [tests/test_buffer/test_offpolicy_generator.py](tests/test_buffer/test_offpolicy_generator.py)

</details>



The Training Infrastructure in OpenRL provides the foundation for reinforcement learning agent training. This page documents the core components that facilitate agent training, including the callback system, replay buffers, and drivers. For information about specific reinforcement learning algorithms like PPO or DQN, see [Agents and Algorithms](#3).

## Overview

The training infrastructure in OpenRL serves as the backbone that coordinates all training activities. It handles environment interactions, collects and processes experience data, manages training state, and provides hooks for monitoring and customizing the training process.

```mermaid
flowchart TD
    subgraph "Training Infrastructure"
        direction TB
        Callbacks["Callback System"] --> |"monitors"| Train["Agent Training Process"]
        ReplayBuffers["Replay Buffers"] --> |"provides data to"| Alg["Training Algorithms"]
        Drivers["Drivers"] --> |"interact with"| Env["Environments"]
        Drivers --> |"collect data for"| ReplayBuffers
        Train --> |"uses"| Drivers
        Train --> |"updates"| Alg
        Alg --> |"updates"| NeuralNets["Neural Networks"]
    end
    
    Agent["Agent Class"] --> |"orchestrates"| Train
```

Sources: [openrl/runners/common/rl_agent.py:98-104](), [openrl/buffers/replay_data.py](), [openrl/algorithms/ppo.py]()

## Agent Training Process

The training process is orchestrated by the `train` method in agent classes (e.g., `RLAgent`). The method sets up the training environment, initializes callbacks, and then iteratively collects data and updates the policy according to the algorithm's logic.

```mermaid
sequenceDiagram
    participant User
    participant Agent
    participant Driver
    participant Environment
    participant Buffer
    participant Algorithm
    
    User->>Agent: train(total_time_steps)
    Agent->>Agent: _setup_train(callbacks)
    loop Until total_time_steps
        Agent->>Driver: collect experiences
        Driver->>Environment: step(actions)
        Environment->>Driver: observations, rewards, dones
        Driver->>Buffer: add experiences
        Agent->>Buffer: compute_returns
        Agent->>Algorithm: train(buffer)
        Algorithm->>Agent: updated policy
        Agent->>Callbacks: on_step()
    end
    Agent->>Callbacks: on_training_end()
```

Sources: [openrl/runners/common/rl_agent.py:99-104]()

## Callback System

The callback system provides hooks for monitoring and customizing the training process. Callbacks can be invoked at various stages of training, such as when training starts, at each step, or when training ends.

### Callback Architecture

```mermaid
classDiagram
    BaseCallback <|-- EventCallback
    BaseCallback <|-- CallbackList
    BaseCallback <|-- ConvertCallback
    EventCallback <|-- EvalCallback
    EventCallback <|-- EveryNTimesteps
    BaseCallback <|-- ProgressBarCallback
    BaseCallback <|-- CheckpointCallback
    BaseCallback <|-- StopTrainingOnRewardThreshold
    BaseCallback <|-- StopTrainingOnMaxEpisodes
    BaseCallback <|-- StopTrainingOnNoModelImprovement
    
    class BaseCallback {
        +agent
        +training_env
        +n_calls
        +num_time_steps
        +init_callback(agent)
        +on_training_start(locals, globals)
        +on_step()
        +on_training_end()
    }
    
    class EventCallback {
        +callback
        +_on_event()
    }
    
    class CallbackList {
        +callbacks
        +stop_logic
    }
```

Sources: [openrl/utils/callbacks/callbacks.py:14-258](), [openrl/utils/callbacks/callbacks_factory.py:14-68](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### Available Callbacks

OpenRL provides several built-in callbacks:

| Callback | Purpose |
|----------|---------|
| `ProgressBarCallback` | Displays a progress bar during training |
| `CheckpointCallback` | Saves models at regular intervals |
| `EvalCallback` | Evaluates the agent periodically during training |
| `StopTrainingOnRewardThreshold` | Stops when a reward threshold is reached |
| `StopTrainingOnMaxEpisodes` | Stops after a maximum number of episodes |
| `StopTrainingOnNoModelImprovement` | Stops when no improvement is seen |
| `EveryNTimesteps` | Triggers other callbacks every N timesteps |

Sources: [openrl/utils/callbacks/callbacks_factory.py:14-23](), [openrl/utils/callbacks/processbar_callback.py:35-66](), [openrl/utils/callbacks/eval_callback.py:53-285](), [openrl/utils/callbacks/stop_callback.py:23-154]()

### Example Configuration

Callbacks are typically configured through YAML files. Here's an example callback configuration:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  - id: "StopTrainingOnMaxEpisodes"
    args: {
      "max_episodes": 25,
      "verbose": 1,
    }
  - id: "CheckpointCallback"
    args: {
        "save_freq": 500,
        "save_path": "./results/checkpoints/",
        "name_prefix": "ppo",
        "save_replay_buffer": true,
        "verbose": 2,
    }
```

This configuration sets up three callbacks: a progress bar, a stop condition based on maximum episodes, and periodic checkpointing.

Sources: [examples/cartpole/callbacks.yaml:1-64]()

### Callback Initialization

Callbacks are initialized and managed by the agent during the `_setup_train` method:

```mermaid
flowchart TD
    setup["_setup_train()"] --> init["_init_callback()"]
    init --> convert["Convert list of callbacks to CallbackList"]
    init --> progressbar["Add ProgressBarCallback if enabled"]
    init --> config["Add callbacks from configuration"]
    init --> callback.init["callback.init_callback(agent)"]
```

Sources: [openrl/runners/common/rl_agent.py:106-136](), [openrl/runners/common/rl_agent.py:137-164]()

## Replay Buffers

Replay buffers are responsible for storing and managing experience data during training. The main implementation is in the `ReplayData` class.

### Data Structure

The replay buffer stores various types of data:

- Observations (for both policy and critic)
- Actions and action log probabilities
- Rewards
- Value predictions
- Masks (for episode termination)
- RNN states (if using recurrent policies)

```mermaid
classDiagram
    class ReplayData {
        +critic_obs
        +policy_obs
        +actions
        +action_log_probs
        +rewards
        +value_preds
        +returns
        +masks
        +rnn_states
        +rnn_states_critic
        +active_masks
        +step
        +insert()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator_v3()
    }
```

Sources: [openrl/buffers/replay_data.py:40-805]()

### Advantage Computation

The replay buffer can compute advantages and returns, which are essential for policy gradient algorithms like PPO:

```mermaid
flowchart LR
    subgraph "compute_returns"
        start["Start"] --> gae{"Use GAE?"}
        gae -->|"Yes"| compute_gae["Compute GAE"]
        gae -->|"No"| compute_returns["Compute Returns"]
        compute_gae --> end["End"]
        compute_returns --> end
    end
```

The Generalized Advantage Estimation (GAE) method provides a way to balance bias and variance in advantage estimation.

Sources: [openrl/buffers/replay_data.py:320-423](), [openrl/algorithms/ppo.py:383-409]()

### Data Generators

The buffer provides several data generators for different training scenarios:

1. `feed_forward_generator`: For standard feed-forward policies
2. `recurrent_generator_v3`: For recurrent policies
3. `naive_recurrent_generator`: For simpler recurrent architectures

These generators enable efficient mini-batch training by sampling from the collected experiences.

Sources: [openrl/buffers/replay_data.py:553-647](), [openrl/buffers/replay_data.py:425-551](), [openrl/algorithms/ppo.py:363-382]()

## Algorithm Integration

The training infrastructure seamlessly integrates with different reinforcement learning algorithms. Here's an example of integration with the PPO algorithm:

```mermaid
flowchart TD
    Buffer["Replay Buffer"] -->|"data generator"| PPO["PPO Algorithm"]
    PPO -->|"ppo_update()"| Model["Neural Network Model"]
    PPO -->|"cal_value_loss()"| ValueLoss["Value Loss Computation"]
    PPO -->|"prepare_loss()"| Loss["Policy & Value Losses"]
    Loss --> Backward["Backpropagation"]
    Backward --> Optimizer["Optimizer Step"]
```

The PPO algorithm uses the data from the replay buffer, computes policy and value losses, and updates the neural network model accordingly.

Sources: [openrl/algorithms/ppo.py:383-457](), [openrl/algorithms/ppo.py:46-176]()

## Test Infrastructure for Training Components

OpenRL provides comprehensive tests for the training infrastructure components to ensure their proper functioning:

```mermaid
flowchart LR
    TestGenerator["test_generator.py"] -->|"tests"| ReplayBuffer["Replay Buffer Generators"]
    TestOffPolicy["test_offpolicy_generator.py"] -->|"tests"| OffPolicyBuffer["Off-Policy Buffer"]
```

These tests verify the functionality of various buffer generators under different configurations.

Sources: [tests/test_buffer/test_generator.py:28-98](), [tests/test_buffer/test_offpolicy_generator.py:28-82]()

## Creating Custom Training Components

OpenRL's training infrastructure is designed to be extensible. Users can create custom callbacks, replay buffers, or even entire training algorithms by extending the base classes provided by the framework.

### Creating a Custom Callback

To create a custom callback, users need to inherit from `BaseCallback` and implement the `_on_step` method:

```python
from openrl.utils.callbacks.callbacks import BaseCallback

class MyCustomCallback(BaseCallback):
    def __init__(self, verbose=0):
        super().__init__(verbose)
        # Initialize your custom attributes here
        
    def _on_step(self) -> bool:
        # Implement your callback logic here
        # Return False to stop training, True to continue
        return True
```

Sources: [openrl/utils/callbacks/callbacks.py:14-132](), [openrl/utils/callbacks/callbacks_factory.py:26-67]()

## Conclusion

The training infrastructure in OpenRL provides a robust and flexible foundation for reinforcement learning experiments. It offers a comprehensive callback system for monitoring and customizing the training process, efficient replay buffers for experience management, and seamless integration with various reinforcement learning algorithms.

---

# Page: Callback System

# Callback System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)

</details>



The OpenRL Callback System provides a mechanism for monitoring, customizing, and controlling the reinforcement learning training process. Callbacks allow users to hook into various stages of the training lifecycle to perform actions such as logging metrics, saving model checkpoints, evaluating agent performance, and implementing early stopping conditions.

## Callback System Architecture

The callback system is built around a hierarchy of callback classes that provide different functionalities:

```mermaid
classDiagram
    class BaseCallback {
        +agent
        +training_env
        +n_calls
        +num_time_steps
        +verbose
        +init_callback(agent)
        +on_training_start(locals_, globals_)
        +on_rollout_start()
        +on_step()
        +on_rollout_end()
        +on_training_end()
    }
    
    class EventCallback {
        +callback
        +_on_event()
    }
    
    class CallbackList {
        +callbacks
        +stop_logic
    }
    
    class ConvertCallback {
        +callback
    }
    
    BaseCallback <|-- EventCallback
    BaseCallback <|-- CallbackList
    BaseCallback <|-- ConvertCallback
    
    class EvalCallback
    class ProgressBarCallback
    class CheckpointCallback
    class StopTrainingOnRewardThreshold
    class StopTrainingOnMaxEpisodes
    class StopTrainingOnNoModelImprovement
    class EveryNTimesteps
    
    EventCallback <|-- EvalCallback
    EventCallback <|-- EveryNTimesteps
    BaseCallback <|-- ProgressBarCallback
    BaseCallback <|-- CheckpointCallback
    BaseCallback <|-- StopTrainingOnRewardThreshold
    BaseCallback <|-- StopTrainingOnMaxEpisodes
    BaseCallback <|-- StopTrainingOnNoModelImprovement
```

Sources: [openrl/utils/callbacks/callbacks.py:14-309](), [openrl/utils/callbacks/callbacks_factory.py:14-23]()

### Callback Lifecycle

The diagram below illustrates how callbacks are integrated into the agent training process and the lifecycle events they can respond to:

```mermaid
sequenceDiagram
    participant User
    participant Agent as RLAgent
    participant Callback as Callback System
    participant Env as Environment

    User->>Agent: train(total_time_steps, callback)
    Agent->>Agent: _setup_train()
    Agent->>Callback: init_callback(agent)
    Agent->>Callback: on_training_start(locals_, globals_)
    
    loop Until done or stopped
        Agent->>Callback: on_rollout_start()
        Agent->>Env: step()
        Agent->>Callback: on_step()
        Note over Callback: Return False to stop training
        Agent->>Callback: on_rollout_end()
    end
    
    Agent->>Callback: on_training_end()
    Agent->>User: Return
```

Sources: [openrl/runners/common/rl_agent.py:99-104](), [openrl/runners/common/rl_agent.py:106-164](), [openrl/utils/callbacks/callbacks.py:55-105]()

## Core Callback Classes

### BaseCallback

`BaseCallback` is the foundation of the callback system, providing the interface that all callbacks must implement:

- **Initialization**: `init_callback(agent)` is called when the callback is first initialized with a reference to the agent.
- **Training Events**: 
  - `on_training_start(locals_, globals_)`: Called when training begins
  - `on_rollout_start()`: Called before collecting a batch of experiences
  - `on_step()`: Called after each environment step
  - `on_rollout_end()`: Called after a batch of experiences is collected
  - `on_training_end()`: Called when training ends

The most important method to implement is `_on_step()`, which should return `True` to continue training or `False` to stop.

Sources: [openrl/utils/callbacks/callbacks.py:14-132]()

### EventCallback

`EventCallback` is a callback that triggers another callback when a specific event occurs. It is the base class for callbacks like `EvalCallback` and `EveryNTimesteps`.

Sources: [openrl/utils/callbacks/callbacks.py:133-174]()

### CallbackList

`CallbackList` allows multiple callbacks to be used together. It includes a `stop_logic` parameter to control how to determine whether training should stop:
- `"OR"`: Stop if any callback returns `False`
- `"AND"`: Stop only if all callbacks return `False`

Sources: [openrl/utils/callbacks/callbacks.py:176-258]()

### ConvertCallback

`ConvertCallback` converts a simple function into a callback object, allowing for functional callbacks.

Sources: [openrl/utils/callbacks/callbacks.py:260-279]()

## Built-in Callbacks

OpenRL provides several built-in callbacks for common use cases:

```mermaid
flowchart TD
    subgraph "Monitoring"
        A["ProgressBarCallback<br>Display training progress"]
    end
    
    subgraph "Evaluation"
        B["EvalCallback<br>Periodic agent evaluation"]
    end
    
    subgraph "Checkpointing"
        C["CheckpointCallback<br>Save model periodically"]
    end
    
    subgraph "Early Stopping"
        D["StopTrainingOnRewardThreshold<br>Stop when reward hits threshold"]
        E["StopTrainingOnMaxEpisodes<br>Stop after max episodes"]
        F["StopTrainingOnNoModelImprovement<br>Stop if no improvement"]
    end
    
    subgraph "Utility"
        G["EveryNTimesteps<br>Trigger callback every N steps"]
    end
    
    H["Self-Play<br>SelfplayCallback"]
```

Sources: [openrl/utils/callbacks/callbacks_factory.py:14-23](), [openrl/utils/callbacks/processbar_callback.py:35-66](), [openrl/utils/callbacks/stop_callback.py:23-153](), [openrl/utils/callbacks/callbacks.py:282-309](), [openrl/utils/callbacks/eval_callback.py:53-284]()

### ProgressBarCallback

Displays a progress bar during training using the tqdm and rich packages.

Sources: [openrl/utils/callbacks/processbar_callback.py:35-66]()

### EvalCallback

Evaluates the agent periodically during training to track performance. Key features include:

- Periodic evaluation on a separate evaluation environment
- Saving the best model based on mean reward
- Triggering additional callbacks based on evaluation results

Sources: [openrl/utils/callbacks/eval_callback.py:53-284]()

### Early Stopping Callbacks

OpenRL provides several callbacks for implementing early stopping conditions:

1. **StopTrainingOnRewardThreshold**: Stops training when a specified reward threshold is reached
2. **StopTrainingOnMaxEpisodes**: Stops training after a maximum number of episodes
3. **StopTrainingOnNoModelImprovement**: Stops training if there's no improvement in model performance after a specified number of evaluations

Sources: [openrl/utils/callbacks/stop_callback.py:23-153]()

### EveryNTimesteps

Triggers a specified callback every N timesteps, useful for operations that don't need to happen on every step.

Sources: [openrl/utils/callbacks/callbacks.py:282-309]()

## Using Callbacks

### In Code

Callbacks can be passed directly to the agent's `train` method:

```python
from openrl.utils.callbacks import CallbackFactory
from openrl.utils.callbacks.callbacks import CallbackList
from openrl.utils.callbacks.eval_callback import EvalCallback
from openrl.utils.callbacks.checkpoint_callback import CheckpointCallback

# Create individual callbacks
eval_callback = EvalCallback(
    eval_env="CartPole-v1",
    n_eval_episodes=5,
    eval_freq=1000
)

checkpoint_callback = CheckpointCallback(
    save_freq=5000,
    save_path="./checkpoints/"
)

# Combine callbacks
callbacks = CallbackList([eval_callback, checkpoint_callback])

# Use in training
agent.train(total_time_steps=100000, callback=callbacks)
```

Sources: [openrl/runners/common/rl_agent.py:99-104](), [openrl/runners/common/rl_agent.py:138-164]()

### Using Configuration Files

OpenRL supports configuring callbacks through YAML files using the `CallbackFactory`:

```yaml
# Example YAML configuration
callbacks:
  - id: "ProgressBarCallback"
  - id: "EvalCallback"
    args:
      eval_env: 
        id: "CartPole-v1"
        env_num: 5
      n_eval_episodes: 5
      eval_freq: 1000
```

This configuration can be loaded automatically if specified in the agent's configuration:

```python
# Configuration will be loaded from the specified YAML file
agent = PPOAgent(cfg_path="config.yaml")
agent.train(total_time_steps=100000)
```

Sources: [openrl/utils/callbacks/callbacks_factory.py:26-67](), [examples/cartpole/callbacks.yaml:1-63]()

## Creating Custom Callbacks

To create a custom callback, extend the `BaseCallback` class and implement the necessary methods:

```python
from openrl.utils.callbacks.callbacks import BaseCallback

class MyCustomCallback(BaseCallback):
    def __init__(self, verbose=0):
        super().__init__(verbose=verbose)
        
    def _init_callback(self):
        # Called when the callback is initialized
        pass
        
    def _on_step(self):
        # Called after each step in the environment
        # Access agent info with self.agent
        # Access current timestep with self.num_time_steps
        
        # Return False to stop training
        return True
```

To use the custom callback with the `CallbackFactory`, register it:

```python
from openrl.utils.callbacks import CallbackFactory

# Register the custom callback
CallbackFactory.register("MyCustomCallback", MyCustomCallback)
```

Sources: [openrl/utils/callbacks/callbacks_factory.py:62-67]()

## Integration with Training

The callback system is integrated with the training process through the `RLAgent.train` method, which initializes callbacks and calls them at appropriate times during training.

```mermaid
flowchart TD
    subgraph "Agent Training Flow"
        A["agent.train(total_time_steps, callback)"] --> B["_setup_train()"]
        B --> C["_init_callback(callback, progress_bar)"]
        C --> D["Configure each callback"]
        D --> E["Initialize YAML-defined callbacks"]
        E --> F["callback.init_callback(agent)"]
        F --> G["Start training loop"]
        G --> H["callback.on_step()"]
        H --"True"--> G
        H --"False"--> I["End training"]
        I --> J["callback.on_training_end()"]
    end
```

Sources: [openrl/runners/common/rl_agent.py:106-164]()

## Example Callback Configuration

Here's a comprehensive example of configuring multiple callbacks using a YAML file:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  
  - id: "StopTrainingOnMaxEpisodes"
    args:
      max_episodes: 25
      verbose: 1
      
  - id: "CheckpointCallback"
    args:
      save_freq: 500
      save_path: "./results/checkpoints/"
      name_prefix: "ppo"
      
  - id: "EvalCallback"
    args:
      eval_env: 
        id: "CartPole-v1"
        env_num: 5
      n_eval_episodes: 5
      eval_freq: 500
      best_model_save_path: "./results/best_model/"
      callbacks_on_new_best:
        - id: "StopTrainingOnRewardThreshold"
          args:
            reward_threshold: 500
            verbose: 1
```

This example configures:
1. A progress bar for visualizing training progress
2. Automatic stopping after 25 episodes
3. Checkpointing every 500 timesteps
4. Evaluation every 500 timesteps with early stopping when reward threshold is met

Sources: [examples/cartpole/callbacks.yaml:1-63]()

## Callback Factory

The `CallbackFactory` simplifies the creation and configuration of callbacks:

```mermaid
flowchart TD
    subgraph "CallbackFactory System"
        A["CallbackFactory.get_callbacks(config)"] --> B{"Is config a dict or list?"}
        B -- "Dict" --> C["Convert to list"]
        B -- "List" --> D["Process each callback config"]
        C --> D
        D --> E["For each callback config"]
        E --> F{"Is callback ID registered?"}
        F -- "No" --> G["Raise ValueError"]
        F -- "Yes" --> H["Create callback with args"]
        H --> I["Return CallbackList"]
    end
```

The factory maintains a registry of available callbacks and can instantiate them from configuration dictionaries or lists.

Sources: [openrl/utils/callbacks/callbacks_factory.py:26-67]()

## Summary

The OpenRL Callback System provides a flexible framework for monitoring and customizing the training process. With a variety of built-in callbacks and the ability to create custom ones, users can implement complex training routines and monitoring setups that fit their specific needs.

Key aspects of the system include:
- A consistent interface for all callbacks through the `BaseCallback` class
- Built-in callbacks for common tasks like evaluation, checkpointing, and early stopping
- Support for combining multiple callbacks using `CallbackList`
- Integration with YAML-based configuration through the `CallbackFactory`
- Ability to extend the system with custom callbacks

For more information about specific training infrastructure components, see [Replay Buffers](#4.2) and [Drivers](#4.3).

---

# Page: Replay Buffers

# Replay Buffers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/algorithms/dqn.py](openrl/algorithms/dqn.py)
- [openrl/algorithms/ppo.py](openrl/algorithms/ppo.py)
- [openrl/buffers/__init__.py](openrl/buffers/__init__.py)
- [openrl/buffers/offpolicy_replay_data.py](openrl/buffers/offpolicy_replay_data.py)
- [openrl/buffers/replay_data.py](openrl/buffers/replay_data.py)
- [openrl/drivers/offpolicy_driver.py](openrl/drivers/offpolicy_driver.py)
- [openrl/modules/dqn_module.py](openrl/modules/dqn_module.py)
- [openrl/modules/networks/q_network.py](openrl/modules/networks/q_network.py)
- [openrl/modules/utils/util.py](openrl/modules/utils/util.py)
- [openrl/runners/common/dqn_agent.py](openrl/runners/common/dqn_agent.py)
- [tests/test_algorithm/test_dqn_algorithm.py](tests/test_algorithm/test_dqn_algorithm.py)
- [tests/test_buffer/test_generator.py](tests/test_buffer/test_generator.py)
- [tests/test_buffer/test_offpolicy_generator.py](tests/test_buffer/test_offpolicy_generator.py)

</details>



Replay buffers are a critical component of the OpenRL training infrastructure, serving as memory storage for agent experiences during environment interactions. They enable efficient sampling of past experiences for training reinforcement learning algorithms, particularly off-policy methods like DQN that require random sampling from historical data.

For information about how replay buffers fit into the broader training infrastructure, see [Training Infrastructure](#4), and for details on how drivers interact with replay buffers, see [Drivers](#4.3).

## Buffer Architecture

The replay buffer system in OpenRL follows a class hierarchy that provides flexibility for different reinforcement learning algorithms:

```mermaid
classDiagram
    class "ReplayData" {
        +numpy arrays for storing experiences
        +episode_length
        +n_rollout_threads
        +insert()
        +init_buffer()
        +after_update()
        +compute_returns()
        +feed_forward_generator()
        +recurrent_generator_v3()
    }
    
    class "OffPolicyReplayData" {
        +next_policy_obs
        +next_critic_obs
        +insert()
        +feed_forward_generator()
    }
    
    class "NormalReplayBuffer" {
        +data: ReplayData
        +get_buffer_size()
        +insert()
    }
    
    class "OffPolicyReplayBuffer" {
        +data: OffPolicyReplayData
        +insert()
        +feed_forward_generator()
    }
    
    ReplayData <|-- OffPolicyReplayData
    NormalReplayBuffer o-- ReplayData
    OffPolicyReplayBuffer o-- OffPolicyReplayData
```

Sources: [openrl/buffers/replay_data.py:40-785](), [openrl/buffers/offpolicy_replay_data.py:32-367](), [openrl/buffers/__init__.py:19-25]()

The core components of the buffer system are:

1. **ReplayData**: Base class that handles storage and retrieval of experiences including observations, actions, rewards, and states.
2. **OffPolicyReplayData**: Specialized implementation for off-policy algorithms that require storage of next states.
3. **Buffer Implementations**: Concrete buffer classes that wrap the data structures and provide interfaces for the rest of the system.

## Buffer Data Structure

Replay buffers store a variety of data types in an organized structure:

```mermaid
flowchart TD
    subgraph "ReplayData Structure"
        A["policy_obs [episode_length+1, n_threads, n_agents, obs_shape]"] --- D
        B["critic_obs [episode_length+1, n_threads, n_agents, obs_shape]"] --- D
        C["rnn_states [episode_length+1, n_threads, n_agents, layers, hidden_size]"] --- D
        D["Core Experience Data"]
        D --- E["actions [episode_length, n_threads, n_agents, act_shape]"]
        D --- F["rewards [episode_length, n_threads, n_agents, 1]"]
        D --- G["value_preds [episode_length+1, n_threads, n_agents, 1]"]
        D --- H["returns [episode_length+1, n_threads, n_agents, 1]"]
        D --- I["masks [episode_length+1, n_threads, n_agents, 1]"]
    end
    
    subgraph "OffPolicyReplayData Additional Fields"
        J["next_policy_obs [episode_length+1, n_threads, n_agents, obs_shape]"]
        K["next_critic_obs [episode_length+1, n_threads, n_agents, obs_shape]"]
    end
    
    D --> J
    D --> K
```

Sources: [openrl/buffers/replay_data.py:69-182](), [openrl/buffers/offpolicy_replay_data.py:58-97]()

Key attributes stored in the buffer:
- **Observations**: Both policy and critic observations (can be different for actor-critic methods)
- **Actions**: Taken by agents during environment interactions
- **Rewards**: Received from the environment
- **Value Predictions**: Estimated by the value function
- **States**: RNN hidden states (for recurrent policies)
- **Masks**: For handling episode terminations
- **Next Observations**: Next states after taking actions (for off-policy learning)

## Data Flow

The replay buffer is integrated into the training pipeline, with data flowing through it during the agent's interaction with the environment:

```mermaid
sequenceDiagram
    participant Driver as "OffPolicyDriver"
    participant Agent as "Agent"
    participant Environment as "Environment"
    participant Buffer as "ReplayBuffer"
    participant Algorithm as "DQN/VDN Algorithm"
    
    Driver->>Agent: Get actions
    Agent-->>Driver: Return actions
    Driver->>Environment: Step(actions)
    Environment-->>Driver: obs, rewards, dones, infos
    Driver->>Buffer: add2buffer(data)
    Note over Buffer: Stores experiences
    
    loop Training
        Driver->>Buffer: feed_forward_generator()
        Buffer-->>Algorithm: batches of experiences
        Algorithm->>Algorithm: compute losses
        Algorithm->>Algorithm: update networks
    end
    
    Driver->>Buffer: after_update()
    Note over Buffer: Reset buffer for next episode
```

Sources: [openrl/drivers/offpolicy_driver.py:74-219](), [openrl/algorithms/dqn.py:178-220]()

## Buffer Operations

### Insertion

The buffer `insert` method adds a new experience to the buffer:

```python
def insert(self, raw_obs, rnn_states, rnn_states_critic, actions, action_log_probs, 
           value_preds, rewards, masks, bad_masks=None, active_masks=None, action_masks=None):
    # Process and store observations
    # Store actions, rewards, states, etc.
    # Update the step counter
```

For off-policy algorithms, additional processing is required to maintain next state information:

```python
def insert(self, raw_obs, rnn_states, rnn_states_critic, actions, action_log_probs,
           value_preds, rewards, masks, bad_masks=None, active_masks=None, action_masks=None):
    # Process regular data
    # Additionally store next_critic_obs and next_policy_obs
    # Handle special cases for off-policy learning
```

Sources: [openrl/buffers/replay_data.py:245-284](), [openrl/buffers/offpolicy_replay_data.py:161-212]()

### Experience Sampling

Buffers provide generators that yield batches of data for training:

```python
def feed_forward_generator(self, advantages, num_mini_batch=None, mini_batch_size=None, critic_obs_process_func=None):
    # Calculate batch size
    # Create batch sampler
    # Reshape data
    # Yield batches of experiences
```

The off-policy version has specific adaptations for Q-learning:

```python
def feed_forward_generator(self, advantages, num_mini_batch=None, mini_batch_size=None, critic_obs_process_func=None):
    # Similar to base generator but with:
    # - Handling of next state observations
    # - Different batch structure for off-policy algorithms
```

Sources: [openrl/buffers/replay_data.py:553-646](), [openrl/buffers/offpolicy_replay_data.py:243-366]()

### Buffer Maintenance

After training updates, the buffer requires maintenance:

```python
def after_update(self):
    # Verify step counter is at expected position
    # Copy last frame's data to first position
    # Prepare buffer for new episode
```

Sources: [openrl/buffers/replay_data.py:300-318](), [openrl/buffers/offpolicy_replay_data.py:217-241]()

## Integration with Algorithms

The replay buffer is tightly integrated with off-policy algorithms like DQN:

```mermaid
flowchart LR
    subgraph "Training Loop"
        A["Collect experiences"] --> B["Store in buffer"]
        B --> C["Sample mini-batches"]
        C --> D["Compute TD errors"]
        D --> E["Update Q-network"]
        E --> F["Periodically update target network"]
        F --> A
    end
    
    subgraph "Buffer Interaction"
        B <--> G["OffPolicyReplayBuffer"]
        C <--> G
    end
    
    subgraph "Algorithm Components"
        D <--> H["DQNAlgorithm.prepare_loss()"]
        E <--> I["DQNAlgorithm.dqn_update()"]
        F <--> J["target_update_frequency"]
    end
```

Sources: [openrl/algorithms/dqn.py:44-134](), [openrl/drivers/offpolicy_driver.py:74-97]()

The DQN algorithm uses the buffer in its training method:

```python
def train(self, buffer, turn_on=True):
    # Reset training metrics
    for _ in range(self.num_mini_batch):
        data_generator = buffer.feed_forward_generator(
            None,
            num_mini_batch=self.num_mini_batch,
            mini_batch_size=self.mini_batch_size,
        )
        for sample in data_generator:
            (q_loss) = self.dqn_update(sample, turn_on)
            # Update metrics
```

Sources: [openrl/algorithms/dqn.py:178-220]()

## Support for Different Observation Types

The buffer system can handle different observation types:

1. **Standard Observations**: Simple array-based observations
2. **Mixed Observations**: Dictionary of named observations (useful for complex environments)

The code differentiates between these cases:

```python
if "Dict" in policy_obs_shape.__class__.__name__:
    self._mixed_obs = True
    # Initialize dictionary-based storage
else:
    # Initialize array-based storage
```

Sources: [openrl/buffers/replay_data.py:74-128]()

## Performance Considerations

Several mechanisms optimize buffer performance:

1. **Efficient Memory Usage**: Arrays pre-allocated to the exact size needed
2. **Batch Processing**: Data reshaping and selection optimized for batch processing
3. **Customizable Sampling**: Different sampling strategies for different algorithm requirements
4. **Vectorized Operations**: Numpy operations used for efficiency

## Usage in Training

To use a replay buffer in an agent training loop:

```python
# Example from DQNAgent
buffer = ReplayBuffer(
    self._cfg,
    self.agent_num,
    self._env.observation_space,
    self._env.action_space,
    data_client=None,
    episode_length=self._cfg.episode_length,
)

driver = Driver(
    config=self.config,
    trainer=trainer,
    buffer=buffer,
    agent=self,
    # Other parameters
)

driver.run()  # This will handle the data collection and training
```

Sources: [openrl/runners/common/dqn_agent.py:76-118]()

## Conclusion

The replay buffer system in OpenRL provides a flexible and efficient way to store and sample experiences for reinforcement learning algorithms. It supports both on-policy and off-policy algorithms, handles various observation types, and integrates smoothly with the overall training infrastructure.

---

# Page: Drivers

# Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/algorithms/dqn.py](openrl/algorithms/dqn.py)
- [openrl/buffers/__init__.py](openrl/buffers/__init__.py)
- [openrl/buffers/offpolicy_replay_data.py](openrl/buffers/offpolicy_replay_data.py)
- [openrl/drivers/offpolicy_driver.py](openrl/drivers/offpolicy_driver.py)
- [openrl/drivers/onpolicy_driver.py](openrl/drivers/onpolicy_driver.py)
- [openrl/drivers/rl_driver.py](openrl/drivers/rl_driver.py)
- [openrl/modules/common/ppo_net.py](openrl/modules/common/ppo_net.py)
- [openrl/modules/dqn_module.py](openrl/modules/dqn_module.py)
- [openrl/modules/networks/q_network.py](openrl/modules/networks/q_network.py)
- [openrl/runners/common/dqn_agent.py](openrl/runners/common/dqn_agent.py)
- [openrl/runners/common/ppo_agent.py](openrl/runners/common/ppo_agent.py)
- [tests/test_algorithm/test_dqn_algorithm.py](tests/test_algorithm/test_dqn_algorithm.py)

</details>



Drivers in OpenRL are core components that orchestrate the training process by handling environment interactions, data collection, and coordinating between agents, buffers, and algorithms. They manage the training loop and ensure data flows correctly between different parts of the system.

For information about the callback system that hooks into the training process, see [Callback System](#4.1). For information about how experience data is stored, see [Replay Buffers](#4.2).

## Driver Architecture

OpenRL implements a hierarchical driver system with a base driver class and specialized implementations for different reinforcement learning paradigms.

```mermaid
classDiagram
    class BaseDriver {
        <<abstract>>
    }
    
    class RLDriver {
        <<abstract>>
        +run()
        +reset_and_buffer_init()
        +learner_update()
        #_inner_loop()
        #add2buffer()
        #actor_rollout()
        #compute_returns()
        #act()
    }
    
    class OnPolicyDriver {
        +_inner_loop()
        +add2buffer()
        +actor_rollout()
        +compute_returns()
        +act()
    }
    
    class OffPolicyDriver {
        +_inner_loop()
        +add2buffer()
        +actor_rollout()
        +compute_returns()
        +act()
    }
    
    BaseDriver <|-- RLDriver
    RLDriver <|-- OnPolicyDriver
    RLDriver <|-- OffPolicyDriver
```

Sources: [openrl/drivers/rl_driver.py](), [openrl/drivers/onpolicy_driver.py](), [openrl/drivers/offpolicy_driver.py]()

### RLDriver Base Class

The `RLDriver` is an abstract base class that defines the common interface and functionality for all drivers. It handles:

1. Setting up the training environment
2. Managing the training loop
3. Coordinating interactions between agents, buffers, and algorithms

Key methods that must be implemented by subclasses include:

- `_inner_loop()`: Core training loop implementation
- `add2buffer()`: Adding collected data to the replay buffer
- `actor_rollout()`: Collecting environment data through agent interactions
- `compute_returns()`: Computing returns for learning
- `act()`: Getting actions from the agent for environment steps

Sources: [openrl/drivers/rl_driver.py:27-180]()

## Driver Types

OpenRL provides two specialized driver implementations for different reinforcement learning paradigms:

### On-Policy Driver

The `OnPolicyDriver` implements the driver logic for on-policy algorithms like PPO (Proximal Policy Optimization). On-policy methods learn from recently collected data and then discard it.

Key characteristics:
- Collects trajectories using the current policy
- Computes returns using value function estimations
- Updates the policy using collected data
- Discards data after the update

Sources: [openrl/drivers/onpolicy_driver.py:31-279]()

### Off-Policy Driver

The `OffPolicyDriver` implements driver logic for off-policy algorithms like DQN (Deep Q-Network) and VDN (Value Decomposition Network). Off-policy methods can learn from data collected by any policy.

Key characteristics:
- Supports experience replay for data efficiency
- Often uses ε-greedy exploration strategy
- Can update multiple times from stored experiences
- Maintains target networks for stability

Sources: [openrl/drivers/offpolicy_driver.py:31-287]()

## Training Workflow

The driver's `run()` method orchestrates the entire training process as shown in the diagram below:

```mermaid
flowchart TD
    subgraph "Driver Training Process"
        A["run()"]
        B["reset_and_buffer_init()"]
        C["_inner_loop()"]
        D["actor_rollout()"]
        E["learner_update()"]
        F["compute_returns()"]
        G["buffer.after_update()"]
        
        A --> B
        A --> |"for each episode"| C
        C --> D
        C --> E
        E --> F
        E --> |"training algorithm"| H["algorithm.train()"]
        E --> G
    end
    
    subgraph "External Components"
        I["Environment"]
        J["Agent"]
        K["Buffer"]
        L["Algorithm"]
    end
    
    D <--> I
    D <--> J
    D --> K
    F <--> K
    H <--> L
    G <--> K
```

Sources: [openrl/drivers/rl_driver.py:141-169](), [openrl/drivers/onpolicy_driver.py:57-78](), [openrl/drivers/offpolicy_driver.py:74-98]()

### Initialization

Training begins with environment initialization and buffer setup:

```python
def reset_and_buffer_init(self):
    returns = self.envs.reset()
    if isinstance(returns, tuple):
        obs, info = returns
    else:
        obs = returns
        info = None
    action_masks = prepare_action_masks(
        info, agent_num=self.num_agents, as_batch=False
    )
    self.buffer.init_buffer(obs.copy(), action_masks=action_masks)
```

Sources: [openrl/drivers/rl_driver.py:118-131]()

### Actor Rollout

The `actor_rollout()` method handles environment interaction, which differs between on-policy and off-policy drivers.

#### On-Policy Rollout

For on-policy methods like PPO, the driver:
1. Gets actions and values from the current policy
2. Executes actions in the environment
3. Collects observations, rewards, and other data
4. Stores the collected data in the replay buffer

Sources: [openrl/drivers/onpolicy_driver.py:154-203]()

#### Off-Policy Rollout

For off-policy methods like DQN, the driver implements exploration strategies (e.g., ε-greedy):

```python
def act(self, step: int):
    # ... (prepare observations)
    
    # Get Q-values from the network
    q_values, rnn_states = self.trainer.algo_module.get_actions(
        obs, rnn_states, masks
    )
    
    # Choose actions (with epsilon-greedy exploration)
    epsilon = np.min(
        (
            self.epsilon_finish 
            + (self.epsilon_start - self.epsilon_finish) 
            / self.epsilon_anneal_time 
            * (self.episode * self.episode_length + step),
            self.epsilon_start,
        )
    )
    
    # Take greedy action by default
    actions = np.expand_dims(q_values.argmax(axis=-1), axis=-1)
    
    # Explore randomly with probability epsilon
    if random.random() >= epsilon or self.first_insert_buffer:
        actions = np.random.randint(
            low=0, high=self.envs.action_space.n, size=actions.shape
        )
    
    return q_values, actions, rnn_states
```

Sources: [openrl/drivers/offpolicy_driver.py:221-284]()

## Buffer Interaction

Drivers handle adding data to the appropriate buffer type:

### On-Policy Buffer Interaction

The `OnPolicyDriver` adds complete trajectories to a buffer designed for on-policy learning:

```python
def add2buffer(self, data):
    obs = data["obs"]
    rewards = data["rewards"]
    dones = data["dones"]
    # ... (more data extraction)
    
    # Process episode terminations
    dones_env = np.all(dones, axis=1)
    if rnn_states is not None:
        rnn_states[dones_env] = np.zeros((...), dtype=np.float32)
    
    # Create masks for terminated episodes
    masks = np.ones((self.n_rollout_threads, self.num_agents, 1), dtype=np.float32)
    masks[dones_env] = np.zeros((...), dtype=np.float32)
    
    # Insert data into buffer
    self.buffer.insert(
        obs, rnn_states, rnn_states_critic, actions,
        action_log_probs, values, rewards, masks,
        active_masks=active_masks, bad_masks=bad_masks,
        action_masks=action_masks,
    )
```

Sources: [openrl/drivers/onpolicy_driver.py:80-152]()

### Off-Policy Buffer Interaction

The `OffPolicyDriver` manages data for experience replay:

```python
def add2buffer(self, data):
    (
        obs, rewards, dones, infos,
        q_values, actions, rnn_states,
    ) = data
    
    # Reset recurrent states for terminated episodes
    if self.algorithm_name == "DQN" or self.algorithm_name == "VDN":
        rnn_states[dones] = np.zeros((...), dtype=np.float32)
    
    # Create masks for terminated episodes
    masks = np.ones((self.n_rollout_threads, self.num_agents, 1), dtype=np.float32)
    masks[dones] = np.zeros((dones.sum(), 1), dtype=np.float32)
    
    # Insert data into buffer
    self.buffer.insert(
        obs, rnn_states, rnn_states_critic, actions,
        action_log_probs, q_values, rewards, masks,
    )
```

Sources: [openrl/drivers/offpolicy_driver.py:100-136]()

## Algorithm Integration

### On-Policy Algorithm Integration

For on-policy methods, the driver computes returns before updating:

```python
def compute_returns(self):
    # Get next state values from critic
    next_values = self.trainer.algo_module.get_values(
        self.buffer.data.get_batch_data("critic_obs", -1),
        np.concatenate(self.buffer.data.rnn_states_critic[-1]),
        np.concatenate(self.buffer.data.masks[-1]),
    )
    
    # Convert to numpy arrays and split by rollout threads
    next_values = np.array(
        np.split(_t2n(next_values), self.learner_n_rollout_threads)
    )
    
    # Compute returns using next values
    self.buffer.compute_returns(next_values, value_normalizer)
```

Sources: [openrl/drivers/onpolicy_driver.py:205-233]()

### Off-Policy Algorithm Integration

For off-policy methods like DQN, the driver processes the buffer data differently:

```python
def _inner_loop(self) -> bool:
    # Collect data through environment interaction
    rollout_infos = self.actor_rollout()
    
    # Update policy if buffer has enough data
    if self.buffer.get_buffer_size() >= 0:
        train_infos = self.learner_update()
    else:
        train_infos = {"q_loss": 0}
        
    # Process buffer after update
    self.buffer.after_update()
    
    # Log information
    if self.episode % self.log_interval == 0:
        self.logger.log_info(rollout_infos, step=self.total_num_steps)
        self.logger.log_info(train_infos, step=self.total_num_steps)
    
    return True
```

Sources: [openrl/drivers/offpolicy_driver.py:74-98]()

## Integration with Agents

The drivers provide a bridge between agent policies and environments. In the OpenRL framework, agents like `PPOAgent` and `DQNAgent` use drivers to handle the training process.

```mermaid
flowchart TD
    subgraph "User Code"
        A["Agent.train()"]
    end
    
    subgraph "Driver System"
        B["Create Driver"]
        C["Driver.run()"]
        D["Driver._inner_loop()"]
        E["Driver.actor_rollout()"]
        F["Driver.learner_update()"]
    end
    
    subgraph "Environment Interaction"
        G["Environment.step()"]
        H["Environment.reset()"]
    end
    
    subgraph "Algorithm"
        I["Algorithm.train()"]
    end
    
    subgraph "Buffer"
        J["Buffer.insert()"]
        K["Buffer.compute_returns()"]
        L["Buffer.after_update()"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E <--> G
    E <--> H
    E --> J
    F --> K
    F --> I
    F --> L
```

Sources: [openrl/runners/common/ppo_agent.py:64-133](), [openrl/runners/common/dqn_agent.py:52-120]()

## Usage Example

When training an agent, the appropriate driver is automatically selected based on the algorithm type. For instance, the `PPOAgent` uses `OnPolicyDriver` while `DQNAgent` uses `OffPolicyDriver`:

```python
# PPO Agent with OnPolicyDriver
def train(
    self: SelfAgent,
    total_time_steps: int,
    callback: MaybeCallback = None,
    train_algo_class: Type[BaseAlgorithm] = PPOAlgorithm,
    logger: Optional[Logger] = None,
    driver_class: Type[BaseDriver] = Driver,  # Driver is OnPolicyDriver
) -> None:
    # ... (setup code)
    
    driver = driver_class(
        config=self.config,
        trainer=trainer,
        buffer=buffer,
        agent=self,
        client=self.client,
        rank=self.rank,
        world_size=self.world_size,
        logger=logger,
        callback=callback,
    )
    
    callback.on_training_start(locals(), globals())
    driver.run()
    callback.on_training_end()
```

For off-policy algorithms like DQN:

```python
# DQN Agent with OffPolicyDriver
def train(
    self: SelfAgent,
    total_time_steps: int,
    callback: MaybeCallback = None,
    train_algo_class: Type[BaseAlgorithm] = DQNAlgorithm,
    logger: Optional[Logger] = None,
) -> None:
    # ... (setup code)
    
    driver = Driver(  # Driver is OffPolicyDriver
        config=self.config,
        trainer=trainer,
        buffer=buffer,
        agent=self,
        client=self.client,
        rank=self.rank,
        world_size=self.world_size,
        logger=logger,
        callback=callback,
    )
    
    callback.on_training_start(locals(), globals())
    driver.run()
    callback.on_training_end()
```

Sources: [openrl/runners/common/ppo_agent.py:64-133](), [openrl/runners/common/dqn_agent.py:52-120]()

## Summary

Drivers are a central component in OpenRL's training pipeline, responsible for:

1. Orchestrating the training process
2. Handling environment interactions
3. Collecting experience data
4. Managing data flow between agents, environments, buffers, and algorithms
5. Implementing exploration strategies
6. Computing returns for learning

The two main driver implementations, `OnPolicyDriver` and `OffPolicyDriver`, are tailored to the specific requirements of on-policy and off-policy algorithms respectively, ensuring efficient training for different reinforcement learning paradigms.

---

# Page: Self-Play System

# Self-Play System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/selfplay/opponent_templates/tictactoe_opponent/info.json](examples/selfplay/opponent_templates/tictactoe_opponent/info.json)
- [examples/selfplay/selfplay.yaml](examples/selfplay/selfplay.yaml)
- [examples/selfplay/test_env.py](examples/selfplay/test_env.py)
- [examples/selfplay/train_selfplay.py](examples/selfplay/train_selfplay.py)
- [openrl/configs/utils.py](openrl/configs/utils.py)
- [openrl/selfplay/callbacks/selfplay_api.py](openrl/selfplay/callbacks/selfplay_api.py)
- [openrl/selfplay/opponents/base_opponent.py](openrl/selfplay/opponents/base_opponent.py)
- [openrl/selfplay/sample_strategy/base_sample_strategy.py](openrl/selfplay/sample_strategy/base_sample_strategy.py)
- [openrl/selfplay/sample_strategy/last_opponent.py](openrl/selfplay/sample_strategy/last_opponent.py)
- [openrl/selfplay/sample_strategy/random_opponent.py](openrl/selfplay/sample_strategy/random_opponent.py)
- [openrl/selfplay/selfplay_api/base_api.py](openrl/selfplay/selfplay_api/base_api.py)
- [openrl/selfplay/selfplay_api/opponent_model.py](openrl/selfplay/selfplay_api/opponent_model.py)
- [openrl/selfplay/selfplay_api/selfplay_api.py](openrl/selfplay/selfplay_api/selfplay_api.py)
- [openrl/selfplay/selfplay_api/selfplay_client.py](openrl/selfplay/selfplay_api/selfplay_client.py)
- [setup.py](setup.py)
- [tests/test_selfplay/test_train_selfplay.py](tests/test_selfplay/test_train_selfplay.py)

</details>



The Self-Play System in OpenRL provides a framework for training agents by having them compete against previous versions of themselves or other agents. This approach is particularly valuable for developing strong policies in competitive environments, where the quality of opponents directly impacts learning outcomes. The system manages opponent selection, tracks performance metrics, and integrates seamlessly with the overall training process.

For information about training multiple agents in cooperative or competitive settings in general, see [Multi-Agent Training](#7.3).

## Architecture Overview

The Self-Play System uses a client-server architecture built on Ray Serve to manage the opponent pool and battle results. The system consists of several key components working together to provide self-play capabilities.

### Self-Play System Architecture Diagram

```mermaid
flowchart TD
    subgraph "Self-Play System"
        API["SelfplayAPIServer"]
        Client["SelfPlayClient"]
        OppPool["Opponent Pool"]
        SampleStrat["Sample Strategies"]
        Callbacks["SelfplayCallback"]
        Wrappers["Environment Wrappers"]
        
        API <--> OppPool
        API <--> SampleStrat
        Client <--> API
        Callbacks --> Client
        Wrappers --> Client
    end
    
    subgraph "Training System"
        Agent["Agent"]
        Env["Environment"]
        
        Agent --> Callbacks
        Agent --> Env
        Env --> Wrappers
    end
    
    subgraph "Sample Strategies"
        Random["RandomOpponent"]
        Last["LastOpponent"]
        Skill["TrueSkill-based (future)"]
        
        SampleStrat --> Random
        SampleStrat --> Last
        SampleStrat --> Skill
    end
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:1-129](), [openrl/selfplay/selfplay_api/selfplay_client.py:1-94](), [openrl/selfplay/sample_strategy/random_opponent.py:1-29](), [openrl/selfplay/sample_strategy/last_opponent.py:1-28](), [openrl/selfplay/callbacks/selfplay_api.py:1-81]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Wrapper as "OpponentPoolWrapper"
    participant Client as "SelfPlayClient"
    participant API as "SelfplayAPIServer"
    participant Pool as "Opponent Pool"
    
    Note over Agent,API: Training Setup Phase
    Agent->>API: Initialize Self-Play API (via callback)
    API->>API: Start Ray Serve server
    API->>API: Set sampling strategy
    
    Note over Agent,API: Training Loop
    Agent->>Env: Step in environment
    Env->>Wrapper: Process step
    Wrapper->>Client: Request opponent
    Client->>API: get_opponent()
    API->>Pool: Sample opponent using strategy
    Pool-->>API: Return selected opponent
    API-->>Client: Return opponent data
    Client-->>Wrapper: Provide opponent
    Wrapper-->>Env: Use opponent for interaction
    Env-->>Agent: Return observation, reward, etc.
    
    Note over Agent,API: After Episode
    Wrapper->>Client: Report battle results
    Client->>API: add_battle_result()
    API->>Pool: Update opponent TrueSkill ratings
    
    Note over Agent,API: Periodic Saving
    Agent->>Client: Save current model as opponent
    Client->>API: add_opponent()
    API->>Pool: Add to opponent pool
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:38-128](), [openrl/selfplay/selfplay_api/selfplay_client.py:23-93](), [openrl/selfplay/callbacks/selfplay_api.py:27-80]()

## Core Components

### SelfplayAPIServer

The `SelfplayAPIServer` is a Ray Serve application that manages the opponent pool and provides endpoints for:

1. Setting the sample strategy
2. Adding opponents to the pool
3. Retrieving opponents based on the current strategy
4. Tracking battle results

The server maintains a database of opponents and their performance metrics, including TrueSkill ratings that are updated after each battle.

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:36-129](), [openrl/selfplay/selfplay_api/base_api.py:52-59]()

### SelfPlayClient

The `SelfPlayClient` provides a convenient interface for interacting with the API server. It includes methods for:

```python
add_opponent(opponent_id, opponent_info)   # Add an opponent to the pool
get_opponent(opponent_players)             # Get opponent(s) for specified player(s)
set_sample_strategy(sample_strategy)       # Set the sampling strategy
add_battle_result(battle_info)             # Record battle results
```

Sources: [openrl/selfplay/selfplay_api/selfplay_client.py:23-93]()

### Opponent Model

The `OpponentModel` represents an opponent in the pool and tracks:

- Opponent ID and path
- Opponent type and information
- Battle history (wins, losses, draws)
- TrueSkill rating

```mermaid
classDiagram
    class OpponentModel {
        +string opponent_id
        +string opponent_path
        +Dict opponent_info
        +BattleHistory batch_history
        +TrueSkill rating
        +add_battle_result(result)
        +opponent_type()
    }
    
    class BattleHistory {
        +int num_games
        +int num_wins
        +int num_losses
        +int num_draws
        +List battle_results
        +update(result)
        +get_battle_info()
    }
    
    OpponentModel --> BattleHistory
```

Sources: [openrl/selfplay/selfplay_api/opponent_model.py:24-76]()

### Sample Strategies

The Self-Play System supports different strategies for selecting opponents from the pool:

1. **RandomOpponent**: Selects an opponent randomly from the pool
2. **LastOpponent**: Always selects the most recently added opponent
3. Additional strategies can be implemented by extending the `BaseSampleStrategy` class

Sources: [openrl/selfplay/sample_strategy/random_opponent.py:25-28](), [openrl/selfplay/sample_strategy/last_opponent.py:24-27](), [openrl/selfplay/sample_strategy/base_sample_strategy.py:26-32]()

## Setup and Installation

To use the Self-Play System, you need to install the necessary dependencies:

```bash
pip install "openrl[selfplay]"
```

This will install the required packages:
- Ray (with Ray Serve)
- PettingZoo
- TrueSkill
- Other dependencies

Sources: [setup.py:74-80]()

## Configuration

Self-play is configured via YAML configuration files. Here's an example configuration:

```yaml
globals:
  selfplay_api_host: 127.0.0.1
  selfplay_api_port: 13486

seed: 0
selfplay_api:
  host: 127.0.0.1
  port: 13486
lazy_load_opponent: true

callbacks:
  - id: "SelfplayAPI"
    args: {
        host: 127.0.0.1,
        port: 13486,
        sample_strategy: "RandomOpponent",
    }
  - id: "SelfplayCallback"
    args: {
        "save_freq": 100,
        "opponent_pool_path": "./opponent_pool/",
        "name_prefix": "opponent",
        "api_address": "http://127.0.0.1:13486/selfplay/",
        "opponent_template": "./opponent_templates/tictactoe_opponent",
        "clear_past_opponents": true,
        "copy_script_file": false,
        "verbose": 2,
    }
```

Key configuration options:
- `selfplay_api.host` and `selfplay_api.port`: Server address
- `lazy_load_opponent`: Optimization for loading opponents
- `callbacks`: Configuration for the SelfplayAPI and SelfplayCallback
- `sample_strategy`: Strategy for selecting opponents (e.g., "RandomOpponent", "LastOpponent")
- `save_freq`: How often to save the agent as an opponent
- `opponent_pool_path`: Directory to store opponent models
- `opponent_template`: Template for creating opponents

Sources: [examples/selfplay/selfplay.yaml:1-28]()

## Usage

### Basic Usage

To use self-play in your training process:

1. Create a configuration file with self-play settings
2. Use environment wrappers to enable self-play
3. Train your agent using the standard OpenRL training loop

Here's an example:

```python
# Load configuration
cfg_parser = create_config_parser()
cfg = cfg_parser.parse_args(["--config", "selfplay.yaml"])

# Create environment with self-play wrappers
env = make(
    "tictactoe_v3",
    env_num=10,
    asynchronous=True,
    opponent_wrappers=[RecordWinner, OpponentPoolWrapper],
    env_wrappers=[FlattenObservation],
    cfg=cfg,
)

# Create neural network and agent
net = Net(env, cfg=cfg, device="cuda" if torch.cuda.is_available() else "cpu")
agent = Agent(net)

# Train with self-play
agent.train(total_time_steps=20000)
```

Sources: [examples/selfplay/train_selfplay.py:14-39]()

### Environment Wrappers

Two key environment wrappers are used for self-play:

1. **OpponentPoolWrapper**: Selects opponents from the pool during training
2. **RecordWinner**: Tracks and reports match outcomes to update opponent ratings

These wrappers are applied to the environment when it's created using the `make` function.

Sources: [tests/test_selfplay/test_train_selfplay.py:63-71](), [examples/selfplay/train_selfplay.py:21-28]()

## Evaluation

After training with self-play, you can evaluate your agent against random opponents or other baselines:

```python
env = make(
    "tictactoe_v3",
    env_num=1,
    asynchronous=True,
    opponent_wrappers=[RandomOpponentWrapper],
    env_wrappers=[FlattenObservation],
    auto_reset=False,
)

# Load your trained agent
agent = Agent(net)
agent.load("./selfplay_agent/")
agent.set_env(env)

# Run evaluation episodes
total_reward = 0.0
ep_num = 5
for ep_now in range(ep_num):
    obs, info = env.reset()
    done = False
    
    while not np.any(done):
        action, _ = agent.act(obs, info, deterministic=True)
        obs, r, done, info = env.step(action)
        
        if np.any(done):
            total_reward += np.mean(r) > 0
            
print(f"win rate: {total_reward/ep_num}")
```

Sources: [examples/selfplay/train_selfplay.py:42-84]()

## Advanced Features

### TrueSkill Ratings

The Self-Play System uses Microsoft's TrueSkill algorithm to rate opponents based on their performance. These ratings are updated after each battle and can be used to select appropriate challengers.

```python
# From SelfplayAPIServer.add_battle_result
the_winner.rating, the_loser.rating = trueskill.rate_1vs1(
    the_winner.rating, the_loser.rating, drawn=drawn
)
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:124-126]()

### Battle History Tracking

The system maintains detailed battle statistics for each opponent:

- Total games played
- Number of wins, losses, and draws
- Win rate, loss rate, and draw rate

This information can be used to analyze agent performance over time.

Sources: [openrl/selfplay/selfplay_api/opponent_model.py:30-54]()

## Implementation Considerations

### Ray Serve Backend

The self-play system uses Ray Serve as its backend, providing:
- Scalable opponent management
- HTTP API for component communication
- Asynchronous operation

The server is automatically started and stopped as part of the training process through callbacks.

Sources: [openrl/selfplay/callbacks/selfplay_api.py:42-53](), [openrl/selfplay/callbacks/selfplay_api.py:72-80]()

### Opponent Templates

Opponent templates provide a structure for creating new opponents. They include:
- Type information
- Description
- Any necessary code or configuration

```json
{
  "opponent_type": "tictactoe_opponent",
  "description": "used for tictactoe game, need to load a neural network"
}
```

Sources: [examples/selfplay/opponent_templates/tictactoe_opponent/info.json:1-4]()

## Conclusion

The Self-Play System in OpenRL provides a robust framework for training agents through competition with themselves. By maintaining a pool of opponents at various skill levels and with different strategies, agents can continually improve against increasingly challenging opposition, leading to more robust and effective policies.

---

# Page: Opponent Pool Management

# Opponent Pool Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/selfplay/test_env.py](examples/selfplay/test_env.py)
- [examples/selfplay/train_selfplay.py](examples/selfplay/train_selfplay.py)
- [examples/snake/submissions/rule_v1/submission.py](examples/snake/submissions/rule_v1/submission.py)
- [openrl/envs/vec_env/wrappers/base_wrapper.py](openrl/envs/vec_env/wrappers/base_wrapper.py)
- [openrl/selfplay/opponents/base_opponent.py](openrl/selfplay/opponents/base_opponent.py)
- [openrl/selfplay/opponents/utils.py](openrl/selfplay/opponents/utils.py)
- [openrl/selfplay/sample_strategy/base_sample_strategy.py](openrl/selfplay/sample_strategy/base_sample_strategy.py)
- [openrl/selfplay/sample_strategy/last_opponent.py](openrl/selfplay/sample_strategy/last_opponent.py)
- [openrl/selfplay/sample_strategy/random_opponent.py](openrl/selfplay/sample_strategy/random_opponent.py)
- [openrl/selfplay/selfplay_api/base_api.py](openrl/selfplay/selfplay_api/base_api.py)
- [openrl/selfplay/selfplay_api/opponent_model.py](openrl/selfplay/selfplay_api/opponent_model.py)
- [openrl/selfplay/selfplay_api/selfplay_api.py](openrl/selfplay/selfplay_api/selfplay_api.py)
- [openrl/selfplay/selfplay_api/selfplay_client.py](openrl/selfplay/selfplay_api/selfplay_client.py)
- [openrl/selfplay/wrappers/opponent_pool_wrapper.py](openrl/selfplay/wrappers/opponent_pool_wrapper.py)

</details>



## Purpose and Scope

This document describes the opponent pool management system in OpenRL, which handles the creation, storage, selection, and tracking of opponents during self-play training. It is a key component of the [Self-Play System](#5) that enables agents to train against evolving opponents. For information about the overall self-play API and implementation, see [Self-Play API](#5.2).

## Overview

The opponent pool management system maintains a collection of opponent models that agents can train against. These opponents can be rule-based, previously trained models, or even external agents. The system tracks performance using the TrueSkill rating system, which allows for intelligent selection of appropriate opponents based on their relative strength.

```mermaid
flowchart TD
    subgraph "Opponent Pool Management System"
        OpponentPool["Opponent Pool"]
        SampleStrategy["Sample Strategy"]
        RatingSystem["TrueSkill Rating System"]
        BattleHistory["Battle History Tracking"]
    end

    TrainingAgent["Training Agent"] -- "Requests opponent" --> OpponentPool
    OpponentPool -- "Selects using" --> SampleStrategy
    OpponentPool -- "Returns opponent" --> TrainingAgent
    TrainingAgent -- "Battles" --> Opponent["Selected Opponent"]
    TrainingAgent -- "Reports results" --> BattleHistory
    BattleHistory -- "Updates" --> RatingSystem
    RatingSystem -- "Adjusts ratings in" --> OpponentPool
```

Sources: 
- [openrl/selfplay/selfplay_api/opponent_model.py:1-76]()
- [openrl/selfplay/selfplay_api/selfplay_api.py:1-129]()
- [openrl/selfplay/sample_strategy/base_sample_strategy.py:1-33]()

## Core Components

### Opponent Representation

Opponents are represented by the `OpponentModel` class which stores relevant information about an opponent:

```mermaid
classDiagram
    class OpponentModel {
        +opponent_id: str
        +opponent_path: Optional[str]
        +opponent_info: Dict
        +batch_history: BattleHistory
        +rating: trueskill.Rating
        +opponent_type: str
        +add_battle_result(result: BattleResult): void
    }

    class BattleHistory {
        +num_games: int
        +num_wins: int
        +num_losses: int
        +num_draws: int
        +battle_results: List[BattleResult]
        +update(result: BattleResult): void
        +get_battle_info(): Dict
    }

    class BattleResult {
        <<enumeration>>
        WIN
        LOSE
        DRAW
    }

    OpponentModel --> BattleHistory: has
    BattleHistory --> BattleResult: records
```

Sources:
- [openrl/selfplay/selfplay_api/opponent_model.py:18-76]()
- [openrl/selfplay/opponents/base_opponent.py:1-74]()

### Opponent Types and Loading

The system supports different types of opponents including standard opponents and JiDi opponents (a type of rule-based opponent). Opponents are loaded from disk using utility functions that handle their configuration and initialization.

```mermaid
flowchart LR
    subgraph "Opponent Loading System"
        LoadOpponent["load_opponent_from_path()"]
        CheckOpponent["check_opponent_template()"]
        GetOpponentInfo["get_opponent_info()"]
        GetOpponentFromPath["get_opponent_from_path()"]
    end

    OpponentPoolWrapper["OpponentPoolWrapper"] -- "requests opponent" --> GetOpponentFromPath
    GetOpponentFromPath -- "calls" --> CheckOpponent
    GetOpponentFromPath -- "calls" --> GetOpponentInfo
    GetOpponentFromPath -- "calls" --> LoadOpponent
    
    LoadOpponent -- "creates" --> BaseOpponent["BaseOpponent"]
    BaseOpponent -- "loaded as" --> StandardOpponent["Standard Opponent"]
    BaseOpponent -- "loaded as" --> JiDiOpponent["JiDi Opponent"]
```

Sources:
- [openrl/selfplay/opponents/utils.py:30-183]()
- [openrl/selfplay/opponents/base_opponent.py:23-73]()

### Sample Strategies

The system uses sampling strategies to select opponents from the pool. Different strategies provide different training dynamics.

```mermaid
classDiagram
    class BaseSampleStrategy {
        <<abstract>>
        +sample_opponent(opponents: ListDict): BaseOpponent
    }
    
    class RandomOpponent {
        +sample_opponent(opponents: ListDict): BaseOpponent
    }
    
    class LastOpponent {
        +sample_opponent(opponents: ListDict): BaseOpponent
    }
    
    BaseSampleStrategy <|-- RandomOpponent
    BaseSampleStrategy <|-- LastOpponent
```

Sources:
- [openrl/selfplay/sample_strategy/base_sample_strategy.py:1-33]()
- [openrl/selfplay/sample_strategy/random_opponent.py:1-29]()
- [openrl/selfplay/sample_strategy/last_opponent.py:1-28]()

## Self-Play API for Opponent Management

The opponent pool is managed through a REST API that provides endpoints for adding opponents, selecting opponents, and recording battle results. The API is implemented using FastAPI and is served using Ray Serve.

```mermaid
flowchart TD
    subgraph "Self-Play API Server"
        AddOpponent["POST /add_opponent"]
        GetOpponent["GET /get_opponent"]
        AddBattleResult["POST /add_battle_result"]
        SetSampleStrategy["POST /set_sample_strategy"]
    end

    OpponentPoolWrapper["OpponentPoolWrapper"] -- "uses" --> SelfPlayClient["SelfPlayClient"]
    SelfPlayClient -- "calls" --> AddOpponent
    SelfPlayClient -- "calls" --> GetOpponent
    SelfPlayClient -- "calls" --> AddBattleResult
    SelfPlayClient -- "calls" --> SetSampleStrategy
    
    AddOpponent -- "adds to" --> OpponentList["opponents: ListDict"]
    GetOpponent -- "samples from" --> OpponentList
    GetOpponent -- "uses" --> SampleStrategy["Sample Strategy"]
    AddBattleResult -- "updates" --> BattleHistories["Battle Histories"]
    AddBattleResult -- "updates" --> TrueSkillRatings["TrueSkill Ratings"]
    SetSampleStrategy -- "configures" --> SampleStrategy
```

Sources:
- [openrl/selfplay/selfplay_api/selfplay_api.py:1-129]()
- [openrl/selfplay/selfplay_api/selfplay_client.py:1-94]()
- [openrl/selfplay/selfplay_api/base_api.py:1-59]()

### API Endpoints

| Endpoint | Method | Purpose | Key Functions |
|----------|--------|---------|--------------|
| `/add_opponent` | POST | Add a new opponent to the pool | `SelfplayAPIServer.add_opponent()` |
| `/get_opponent` | GET | Get an opponent for training | `SelfplayAPIServer.get_opponent()` |
| `/add_battle_result` | POST | Record the result of a battle | `SelfplayAPIServer.add_battle_result()` |
| `/set_sample_strategy` | POST | Set the strategy for selecting opponents | `SelfplayAPIServer.set_sample_strategy()` |

Sources:
- [openrl/selfplay/selfplay_api/selfplay_api.py:39-128]()

## Integration with Environment

The opponent pool management system integrates with the OpenRL environment system through the `OpponentPoolWrapper`, which wraps environments to enable interaction with opponents from the pool.

```mermaid
flowchart TD
    subgraph "Environment Integration"
        OpponentPoolWrapper["OpponentPoolWrapper"]
        BaseMultiPlayerWrapper["BaseMultiPlayerWrapper"]
        VecEnvWrapper["VecEnvWrapper"]
    end

    VecEnvWrapper <-- "extends" --> BaseMultiPlayerWrapper
    BaseMultiPlayerWrapper <-- "extends" --> OpponentPoolWrapper
    
    OpponentPoolWrapper -- "communicates with" --> SelfPlayClient["SelfPlayClient"]
    OpponentPoolWrapper -- "gets opponent actions" --> GetOpponentAction["get_opponent_action()"]
    OpponentPoolWrapper -- "reports results" --> OnEpisodeEnd["on_episode_end()"]
    
    GetOpponentAction -- "uses" --> Opponent["Opponent"]
    OnEpisodeEnd -- "reports to" --> SelfPlayClient
```

Sources:
- [openrl/selfplay/wrappers/opponent_pool_wrapper.py:1-121]()
- [openrl/envs/vec_env/wrappers/base_wrapper.py:1-196]()

### Opponent Pool Wrapper

The `OpponentPoolWrapper` serves as the bridge between the environment and the opponent pool:

1. During reset, it gets an opponent from the pool
2. During step, it gets actions from the opponent
3. At the end of an episode, it reports battle results back to the pool

```mermaid
sequenceDiagram
    participant Env as Environment
    participant OPW as OpponentPoolWrapper
    participant SPC as SelfPlayClient
    participant API as SelfplayAPIServer

    Env->>OPW: reset()
    OPW->>SPC: get_opponent()
    SPC->>API: GET /get_opponent
    API-->>SPC: opponent info
    SPC-->>OPW: opponent info
    OPW->>OPW: load opponent
    OPW-->>Env: reset result
    
    Env->>OPW: step(action)
    OPW->>OPW: get_opponent_action()
    OPW-->>Env: step result
    
    Env->>OPW: episode_end
    OPW->>OPW: on_episode_end()
    OPW->>SPC: add_battle_result()
    SPC->>API: POST /add_battle_result
    API->>API: update ratings
    API-->>SPC: success
    SPC-->>OPW: success
```

Sources:
- [openrl/selfplay/wrappers/opponent_pool_wrapper.py:25-121]()
- [openrl/selfplay/selfplay_api/selfplay_client.py:23-93]()

## Battle Results and Rating System

After each battle, the results are reported back to the API server, which updates the TrueSkill ratings of the participants.

### Battle Results

Battles can end in one of three states:
- WIN: The agent defeated the opponent
- LOSE: The agent was defeated by the opponent
- DRAW: The battle ended in a tie

These results are tracked in the `BattleHistory` of each opponent, which keeps count of wins, losses, draws, and total games.

### TrueSkill Rating System

The system uses Microsoft's TrueSkill rating system to maintain a skill rating for each opponent. After each battle, the ratings are updated based on the outcome:

```python
# Update trueskill
the_winner.rating, the_loser.rating = trueskill.rate_1vs1(
    the_winner.rating, the_loser.rating, drawn=drawn
)
```

This allows the system to track the relative strength of opponents, which can be used by sampling strategies to select appropriate opponents for training.

Sources:
- [openrl/selfplay/selfplay_api/opponent_model.py:24-53]()
- [openrl/selfplay/selfplay_api/selfplay_api.py:85-127]()

## Example Usage

Here's an example of how the opponent pool management system is used in practice:

```mermaid
flowchart TD
    subgraph "Training Setup"
        CreateEnv["make('tictactoe_v3', opponent_wrappers=[OpponentPoolWrapper])"]
        CreateNet["Net(env)"]
        CreateAgent["Agent(net)"]
        Train["agent.train()"]
    end
    
    CreateEnv --> CreateNet
    CreateNet --> CreateAgent
    CreateAgent --> Train
    
    Train -- "during training" --> GetOpponent["Get opponent from pool"]
    Train -- "during training" --> Battles["Battles against opponents"]
    Battles -- "after each episode" --> ReportResults["Report battle results"]
    ReportResults --> UpdateRatings["Update opponent ratings"]
    UpdateRatings --> GetOpponent
```

Sources:
- [examples/selfplay/train_selfplay.py:1-90]()

### Example Configuration

To use the opponent pool management system, you need to:

1. Configure the self-play API server
2. Specify the opponent wrappers in the environment creation
3. Set the sample strategy

```python
# Configure the API server in the config file
cfg = cfg_parser.parse_args(["--config", "selfplay.yaml"])

# Use OpponentPoolWrapper when creating the environment
env = make(
    "tictactoe_v3",
    env_num=env_num,
    asynchronous=True,
    opponent_wrappers=[RecordWinner, OpponentPoolWrapper],
    env_wrappers=[FlattenObservation],
    cfg=cfg,
)
```

Sources:
- [examples/selfplay/train_selfplay.py:14-30]()

## Summary

The opponent pool management system in OpenRL provides a flexible and powerful framework for managing opponents in self-play training. It handles opponent creation, storage, selection, and rating, allowing for sophisticated self-play training scenarios. The system's modular design, with customizable sample strategies and rating mechanisms, enables users to tailor the self-play process to their specific needs.

---

# Page: Self-Play API

# Self-Play API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/selfplay/opponent_templates/tictactoe_opponent/info.json](examples/selfplay/opponent_templates/tictactoe_opponent/info.json)
- [examples/selfplay/selfplay.yaml](examples/selfplay/selfplay.yaml)
- [examples/selfplay/test_env.py](examples/selfplay/test_env.py)
- [examples/selfplay/train_selfplay.py](examples/selfplay/train_selfplay.py)
- [openrl/configs/utils.py](openrl/configs/utils.py)
- [openrl/selfplay/callbacks/selfplay_api.py](openrl/selfplay/callbacks/selfplay_api.py)
- [openrl/selfplay/opponents/base_opponent.py](openrl/selfplay/opponents/base_opponent.py)
- [openrl/selfplay/sample_strategy/base_sample_strategy.py](openrl/selfplay/sample_strategy/base_sample_strategy.py)
- [openrl/selfplay/sample_strategy/last_opponent.py](openrl/selfplay/sample_strategy/last_opponent.py)
- [openrl/selfplay/sample_strategy/random_opponent.py](openrl/selfplay/sample_strategy/random_opponent.py)
- [openrl/selfplay/selfplay_api/base_api.py](openrl/selfplay/selfplay_api/base_api.py)
- [openrl/selfplay/selfplay_api/opponent_model.py](openrl/selfplay/selfplay_api/opponent_model.py)
- [openrl/selfplay/selfplay_api/selfplay_api.py](openrl/selfplay/selfplay_api/selfplay_api.py)
- [openrl/selfplay/selfplay_api/selfplay_client.py](openrl/selfplay/selfplay_api/selfplay_client.py)
- [setup.py](setup.py)
- [tests/test_selfplay/test_train_selfplay.py](tests/test_selfplay/test_train_selfplay.py)

</details>



The Self-Play API provides a mechanism for managing and selecting opponents during training in competitive or adversarial environments. It enables agents to learn by competing against previous versions of themselves or other agents, following various opponent selection strategies. This page documents the API endpoints, client implementation, and integration with the OpenRL training process.

For information about opponent pool management specifically, see [Opponent Pool Management](#5.1).

## System Architecture

The Self-Play API is built on a client-server architecture using Ray Serve and FastAPI, allowing for efficient management of opponent models and battle records.

```mermaid
flowchart TD
    subgraph "Self-Play API System"
        APIServer["SelfplayAPIServer"]
        APIClient["SelfPlayClient"]
        SampleStrategy["Sample Strategies"]
        OpponentPool["Opponent Pool"]
        
        APIServer -- "manages" --> OpponentPool
        APIServer -- "uses" --> SampleStrategy
        APIClient -- "communicates via HTTP" --> APIServer
        SampleStrategy -- "selects from" --> OpponentPool
    end
    
    subgraph "Training System"
        Agent["Training Agent"]
        Callbacks["Callbacks"]
        Environment["Environment"]
        
        Agent -- "trains on" --> Environment
        Callbacks -- "monitors" --> Agent
        Callbacks -- "uses" --> APIClient
    end
    
    Environment -- "uses opponents from" --> OpponentPool
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py](), [openrl/selfplay/selfplay_api/selfplay_client.py](), [openrl/selfplay/callbacks/selfplay_api.py]()

## API Server

The Self-Play API server handles opponent storage, selection, and battle result tracking. It uses Ray Serve for deployment and FastAPI for the REST interface.

### Endpoints

The server provides the following endpoints:

| Endpoint | Method | Purpose | Parameters |
|----------|--------|---------|------------|
| `/set_sample_strategy` | POST | Configure opponent selection strategy | `sample_strategy` (string) |
| `/add_opponent` | POST | Add an opponent to the pool | `opponent_id` (string), `opponent_info` (dict) |
| `/get_opponent` | GET | Get an opponent based on strategy | None |
| `/add_battle_result` | POST | Record battle outcome & update ratings | `battle_info` (dict) |

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py:37-128]()

### Server Implementation

The server maintains an opponent pool and implements TrueSkill ratings to track opponent strength.

```mermaid
classDiagram
    class "SelfplayAPIServer" {
        -opponents: ListDict
        -training_agent: OpponentModel
        -sample_strategy: BaseSampleStrategy
        +set_sample_strategy(data)
        +add_opponent(data)
        +get_opponent()
        +add_battle_result(data)
    }
    
    class "OpponentModel" {
        +opponent_id: str
        +opponent_path: str
        +opponent_info: Dict
        +rating: trueskill.Rating
        +batch_history: BattleHistory
        +add_battle_result(result)
    }
    
    class "BaseSampleStrategy" {
        <<abstract>>
        +sample_opponent(opponents)
    }
    
    class "RandomOpponent" {
        +sample_opponent(opponents)
    }
    
    class "LastOpponent" {
        +sample_opponent(opponents)
    }
    
    "SelfplayAPIServer" -- "OpponentModel"
    "SelfplayAPIServer" -- "BaseSampleStrategy"
    "BaseSampleStrategy" <|-- "RandomOpponent"
    "BaseSampleStrategy" <|-- "LastOpponent"
```

Sources: [openrl/selfplay/selfplay_api/selfplay_api.py](), [openrl/selfplay/selfplay_api/opponent_model.py](), [openrl/selfplay/sample_strategy/base_sample_strategy.py](), [openrl/selfplay/sample_strategy/random_opponent.py](), [openrl/selfplay/sample_strategy/last_opponent.py]()

## API Client

The `SelfPlayClient` class provides methods to interact with the Self-Play API server. It handles HTTP requests to the server endpoints and processes responses.

### Client Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `add_opponent` | Register a new opponent | `opponent_id` (string), `opponent_info` (dict) |
| `get_opponent` | Retrieve opponents based on strategy | `opponent_players` (list) |
| `set_sample_strategy` | Configure selection strategy | `sample_strategy` (string) |
| `add_battle_result` | Report battle outcomes | `battle_info` (dict) |

Example usage:

```python
client = SelfPlayClient(host="127.0.0.1", port=10086)
client.set_sample_strategy("RandomOpponent")
client.add_opponent("opponent_1", {
    "opponent_path": "/path/to/model", 
    "opponent_type": "tictactoe_opponent"
})
opponent_info = client.get_opponent(["player_1"])
```

Sources: [openrl/selfplay/selfplay_api/selfplay_client.py:23-93]()

## Data Models

The API uses several data models to structure information:

### OpponentModel

The `OpponentModel` class represents an opponent in the self-play system and tracks:

- Opponent identification (ID and path)
- Opponent metadata (type and other info)
- Battle history (wins, losses, draws)
- TrueSkill rating for matchmaking

### Battle Results

Battle results are tracked using an enum and history class:

```python
class BattleResult(Enum):
    WIN = 0
    LOSE = 1
    DRAW = 2
```

The `BattleHistory` class maintains statistics about an opponent's performance over time.

Sources: [openrl/selfplay/selfplay_api/opponent_model.py:17-76]()

## Sample Strategies

The Self-Play API supports different opponent selection strategies through a strategy pattern:

| Strategy | Description |
|----------|-------------|
| `RandomOpponent` | Randomly selects an opponent from the pool |
| `LastOpponent` | Selects the most recently added opponent |

Custom strategies can be implemented by extending the `BaseSampleStrategy` class and implementing the `sample_opponent` method.

Sources: [openrl/selfplay/sample_strategy/random_opponent.py](), [openrl/selfplay/sample_strategy/last_opponent.py](), [openrl/selfplay/sample_strategy/base_sample_strategy.py]()

## Integration with Training

The Self-Play API integrates with the OpenRL training process through callbacks.

### SelfplayAPI Callback

The `SelfplayAPI` callback initializes and manages the API server during training:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Callback as "SelfplayAPI Callback"
    participant Server as "Ray Serve"
    participant API as "SelfplayAPIServer"
    
    Agent->>Callback: _init_callback()
    Callback->>Server: serve.start()
    Callback->>Server: serve.run(SelfplayAPIServer)
    Callback->>API: set_sample_strategy()
    
    loop Training
        Agent->>Callback: _on_step()
    end
    
    Agent->>Callback: _on_training_end()
    Callback->>Server: serve.delete()
    Callback->>Server: serve.shutdown()
```

Sources: [openrl/selfplay/callbacks/selfplay_api.py:27-80]()

### Configuration

The Self-Play API is typically configured through YAML files:

```yaml
selfplay_api:
  host: 127.0.0.1
  port: 13486
callbacks:
  - id: "SelfplayAPI"
    args: {
        host: 127.0.0.1,
        port: 13486,
        sample_strategy: "RandomOpponent",
    }
  - id: "SelfplayCallback"
    args: {
        "save_freq": 100,
        "opponent_pool_path": "./opponent_pool/",
        "name_prefix": "opponent",
        "api_address": "http://127.0.0.1:13486/selfplay/",
        "opponent_template": "./opponent_templates/tictactoe_opponent",
        "clear_past_opponents": true,
        "copy_script_file": false,
    }
```

Sources: [examples/selfplay/selfplay.yaml:1-28]()

## Usage Example

Here's how to set up a self-play training process:

1. Define configuration with Self-Play API settings
2. Create environment with appropriate wrappers
3. Train the agent with self-play callbacks

```python
# Load config with self-play settings
cfg_parser = create_config_parser()
cfg = cfg_parser.parse_args(["--config", "selfplay.yaml"])

# Create environment with opponent pool wrapper
env = make(
    "tictactoe_v3",
    env_num=env_num,
    asynchronous=True,
    opponent_wrappers=[RecordWinner, OpponentPoolWrapper],
    env_wrappers=[FlattenObservation],
    cfg=cfg,
)

# Create network and agent
net = Net(env, cfg=cfg, device="cuda" if torch.cuda.is_available() else "cpu")
agent = Agent(net)

# Train with self-play enabled via callbacks in config
agent.train(total_time_steps=20000)
```

Sources: [examples/selfplay/train_selfplay.py:14-39](), [tests/test_selfplay/test_train_selfplay.py:59-81]()

## Dependencies

The Self-Play API requires the following dependencies which can be installed using the `selfplay` extra:

```
pip install openrl[selfplay]
```

Dependencies include:
- ray[default] >= 2.7
- ray[serve]
- async_timeout
- pettingzoo[classic]
- trueskill

Sources: [setup.py:74-80]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/gridworld.jpg](docs/images/gridworld.jpg)
- [docs/images/pong.png](docs/images/pong.png)
- [examples/atari/README.md](examples/atari/README.md)
- [examples/atari/atari_ppo.yaml](examples/atari/atari_ppo.yaml)
- [examples/atari/train_ppo.py](examples/atari/train_ppo.py)
- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/configs/config.py](openrl/configs/config.py)
- [openrl/envs/wrappers/monitor.py](openrl/envs/wrappers/monitor.py)

</details>



## Purpose and Scope

The OpenRL Configuration System provides a centralized mechanism for configuring all aspects of the reinforcement learning training pipeline. It allows users to customize environment settings, neural network architectures, algorithm hyperparameters, logging behavior, and more. This system enables reproducible experiments and flexible configuration through both command-line arguments and structured YAML files.

## Configuration System Architecture

The configuration system is built on top of Python's `ArgumentParser` with extensions for YAML file support. It follows a hierarchical approach where command-line arguments can override values specified in YAML files, which in turn override default values.

### Configuration Flow

```mermaid
graph TD
    A["create_config_parser()"] --> B["ArgumentParser"]
    B --> C["Command Line Args"]
    B --> D["YAML Config File"]
    E["User Code"] --> F["Parse Arguments\ncfg_parser.parse_args()"]
    F --> G["Configuration Object (cfg)"]
    G --> H["Environment Creation\nmake(..., cfg=cfg)"]
    G --> I["Network Creation\nNet(..., cfg=cfg)"]
    G --> J["Agent Creation\nAgent(...)"]
    G --> K["Training Parameters"]
```

Sources:
- [openrl/configs/config.py:24-1263]()
- [examples/nlp/train_ppo.py:13-20]()
- [examples/atari/train_ppo.py:45-46]()

## Configuration Parser

The core component of the configuration system is the `create_config_parser()` function in `openrl/configs/config.py`, which creates a comprehensive `ArgumentParser` with all available configuration options.

```mermaid
graph TD
    A["create_config_parser()"] --> B["ArgumentParser"]
    B --> C["Add Basic Settings\nseed, experiment_name"]
    B --> D["Environment Settings\nenv_name, num_agents"]
    B --> E["Network Settings\nhidden_size, layer_N"]
    B --> F["Algorithm Settings\nlr, gamma, clip_param"]
    B --> G["Evaluation Settings\nuse_eval, eval_interval"]
    B --> H["Advanced Settings\nself_play, distributed_type"]
    I["Initialization"] --> J["cfg_parser = create_config_parser()"]
    J --> K["cfg = cfg_parser.parse_args()"]
    K --> L["Use cfg in code"]
```

Sources:
- [openrl/configs/config.py:24-33]()
- [openrl/configs/config.py:31-32]() - YAML config support

The configuration options are organized into logical categories:

| Category | Examples | Description |
|----------|----------|-------------|
| Basic Settings | `seed`, `experiment_name` | Core experiment control parameters |
| Environment Settings | `env_name`, `num_agents` | Environment configuration |
| Network Architecture | `hidden_size`, `layer_N`, `activation_id` | Neural network structure |
| Algorithm Settings | `lr`, `gamma`, `clip_param` | Algorithm hyperparameters |
| Evaluation Settings | `use_eval`, `eval_interval` | Evaluation behavior |
| Advanced Settings | `self_play`, `distributed_type` | Special features |

Sources:
- [openrl/configs/config.py:32-425]() - Basic and environment settings
- [openrl/configs/config.py:460-637]() - Network architecture settings
- [openrl/configs/config.py:638-782]() - Algorithm settings
- [openrl/configs/config.py:822-862]() - Evaluation settings

## YAML Configuration Files

OpenRL supports configuration through YAML files, which provide a structured and readable format for defining complex configurations.

### Example: Atari PPO Configuration

```yaml
seed: 0
lr: 2.5e-4
critic_lr: 2.5e-4
episode_length: 128
gamma: 0.99
ppo_epoch: 3
gain: 0.01
use_linear_lr_decay: true
use_share_model: true
entropy_coef: 0.01
hidden_size: 512
num_mini_batch: 8
clip_param: 0.2
value_loss_coef: 0.5
max_grad_norm: 10
```

Sources:
- [examples/atari/atari_ppo.yaml:1-17]()

### Example: NLP Task Configuration

```yaml
seed: 0
lr: 1e-7
critic_lr: 1e-7
model_path: rajkumarrrk/gpt2-fine-tuned-on-daily-dialog
env:
  args: {
    'tokenizer_path': 'gpt2',
    'data_path': 'daily_dialog',
  }
vec_info_class:
  id: "NLPVecInfo"
reward_class: 
  id: "NLPReward"
  args: {
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

Sources:
- [examples/nlp/nlp_ppo.yaml:1-28]()

## Using Configurations in Code

The configuration is used throughout OpenRL to initialize components and control training:

```mermaid
graph TD
    A["Program Entry Point"] --> B["Configuration Loading"]
    B -->|"create_config_parser()"| C["Parse Arguments"]
    C -->|"cfg = cfg_parser.parse_args()"| D["Configuration Object"]
    D --> E["Environment Creation\nmake('env_name', cfg=cfg)"]
    D --> F["Network Creation\nNet(env, cfg=cfg)"]
    D --> G["Agent Creation\nAgent(net, ...)"]
    G --> H["Training Loop\nagent.train(total_time_steps=cfg.num_env_steps)"]
    D --> I{"Use Configuration Values"}
    I --> J["Algorithm parameters\n(lr, gamma, etc.)"]
    I --> K["Network parameters\n(hidden_size, etc.)"]
    I --> L["Training parameters\n(episode_length, etc.)"]
```

Sources:
- [examples/nlp/train_ppo.py:13-38]()
- [examples/atari/train_ppo.py:45-64]()

Example code showing configuration usage:

```python
# Create configuration parser
cfg_parser = create_config_parser()

# Parse configuration from YAML file
cfg = cfg_parser.parse_args(["--config", "atari_ppo.yaml"])

# Use configuration to create environment
env = make("ALE/Pong-v5", env_num=16, cfg=cfg, asynchronous=True)

# Create neural network with configuration
net = Net(env, cfg=cfg, device="cuda")

# Create and train agent
agent = Agent(net, use_wandb=True)
agent.train(total_time_steps=5000000)
```

Sources:
- [examples/atari/train_ppo.py:45-64]()

## Key Configuration Categories

### Basic Configuration

Core parameters for experiment control:

```python
parser.add_argument("--seed", type=int, default=0, help="Random seed.")
parser.add_argument("--experiment_name", type=str, default="", 
                   help="an identifier to distinguish different experiment.")
parser.add_argument("--run_dir", type=str, default=None, 
                   help="root dir to save curves, logs and models.")
```

Sources:
- [openrl/configs/config.py:32-344]()

### Environment Configuration

Parameters for customizing environments:

```python
parser.add_argument("--env_name", type=str, default="StarCraft2", 
                   help="specify the name of environment")
parser.add_argument("--scenario_name", type=str, default="default", 
                   help="specify the name of scenario")
parser.add_argument("--num_agents", type=int, default=1, help="number of players")
parser.add_argument("--n_rollout_threads", type=int, default=32, 
                   help="Number of parallel envs for training rollout")
```

Sources:
- [openrl/configs/config.py:423-442]()
- [examples/nlp/nlp_ppo.yaml:15-20]() - Environment arguments example

### Network Architecture Configuration

Parameters controlling neural network design:

```python
parser.add_argument("--hidden_size", type=int, default=64, 
                   help="Dimension of hidden layers for actor/critic networks")
parser.add_argument("--layer_N", type=int, default=1, 
                   help="Number of layers for actor/critic networks")
parser.add_argument("--activation_id", type=int, default=1, 
                   help="choose 0 to use tanh, 1 to use relu, 2 to use leaky relu, 3 to use selu")
parser.add_argument("--use_recurrent_policy", type=bool, default=False, 
                   help="use a recurrent policy")
```

Sources:
- [openrl/configs/config.py:460-637]()
- [examples/atari/atari_ppo.yaml:11-13]() - Network configuration example

### Algorithm Configuration

Algorithm-specific parameters:

```python
parser.add_argument("--algorithm_name", type=str, default="ppo", 
                   help="The algorithm name.")
parser.add_argument("--lr", type=float, default=5e-4, 
                   help="learning rate (default: 5e-4)")
parser.add_argument("--gamma", type=float, default=0.99, 
                   help="discount factor for rewards (default: 0.99)")
parser.add_argument("--clip_param", type=float, default=0.2, 
                   help="ppo clip parameter (default: 0.2)")
parser.add_argument("--ppo_epoch", type=int, default=10, 
                   help="number of ppo epochs (default: 15)")
```

Sources:
- [openrl/configs/config.py:638-782]()
- [examples/atari/atari_ppo.yaml:2-15]() - Algorithm parameters

### Evaluation and Logging

Parameters for evaluation and logging:

```python
parser.add_argument("--use_eval", action="store_true", default=False, 
                   help="start evaluation alongside with training")
parser.add_argument("--eval_interval", type=int, default=25, 
                   help="time duration between contiunous twice evaluation progress.")
parser.add_argument("--log_interval", type=int, default=5, 
                   help="time duration between contiunous twice log printing.")
parser.add_argument("--wandb_entity", type=str, default=None, 
                   help="entity for collecting training data.")
```

Sources:
- [openrl/configs/config.py:822-862]()
- [examples/atari/atari_ppo.yaml:17-25]() - Logging configuration

## Advanced Configuration Features

### Deep Learning Framework Integration

OpenRL supports integration with advanced deep learning frameworks like DeepSpeed:

```python
# Parse configuration with DeepSpeed support
cfg_parser = create_config_parser()
try:
    import deepspeed
    cfg_parser = deepspeed.add_config_arguments(cfg_parser)
except:
    print("choose not to use deepspeed in the nlp task")
cfg = cfg_parser.parse_args()
```

YAML configuration for DeepSpeed:

```yaml
use_deepspeed: true
use_fp16: false
use_offload: false
deepspeed_config: ds_config.json
```

Sources:
- [examples/nlp/train_ppo.py:13-20]() - DeepSpeed configuration parsing
- [examples/nlp/nlp_ppo_ds.yaml:15-18]() - DeepSpeed YAML configuration
- [examples/nlp/ds_config.json:1-9]() - DeepSpeed configuration file

### Self-Play Configuration

Configuration options for self-play training:

```python
parser.add_argument("--self_play", action="store_true", default=False, 
                   help="whether to use selfplay")
parser.add_argument("--selfplay_algo", type=str, default="WeightExistEnemy", 
                   help="choose selfplay algorithm")
parser.add_argument("--max_enemy_num", type=int, default=-1, 
                   help="upper bound of enemy model's number exclusive of existing enemies")
```

Sources:
- [openrl/configs/config.py:163-204]() - Self-play configuration

### Distributed Training Configuration

Parameters for distributed training:

```python
parser.add_argument("--distributed_type", type=str, default="sync", 
                   help="distributed type to use actors.", choices=["sync", "async"])
parser.add_argument("--program_type", type=str, default="local", 
                   help="running type of current program.", 
                   choices=["local", "whole", "actor", "learner", "server", 
                           "server_learner", "local_evaluator", "remote_evaluator"])
parser.add_argument("--actor_num", type=int, default=1, help="number of actors")
```

Sources:
- [openrl/configs/config.py:239-307]() - Distributed training configuration

## Command Line Usage

### Basic Command Line Usage

Running with default configuration:

```bash
python train_ppo.py
```

Specifying parameters directly via command line:

```bash
python train_ppo.py --seed 42 --lr 0.0003 --hidden_size 256
```

Using a configuration file:

```bash
python train_ppo.py --config atari_ppo.yaml
```

Overriding configuration file values:

```bash
python train_ppo.py --config atari_ppo.yaml --seed 42 --lr 0.0003
```

Sources:
- [examples/atari/README.md:22-26]()
- [examples/nlp/README.md:3-7]()

### DeepSpeed Usage

For NLP tasks with DeepSpeed:

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

Sources:
- [examples/nlp/README.md:9-13]()

## Best Practices

1. **Create Environment-Specific Configurations**: Create separate YAML files for different environments or tasks

2. **Parameter Hierarchies**: Use a base YAML for common parameters and override specific values with command-line arguments

3. **Documentation**: Add comments to YAML files to document important parameter choices

4. **Version Control**: Store configuration files in version control alongside code

5. **Experiment Tracking**: Use the `experiment_name` parameter to distinguish different runs and `wandb_entity` for tracking experiments

6. **Debug Configuration**: To debug configuration issues, print out the parsed configuration object

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/cartpole/train_ppo.py](examples/cartpole/train_ppo.py)
- [examples/mpe/train_ppo.py](examples/mpe/train_ppo.py)
- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/envs/vec_env/__init__.py](openrl/envs/vec_env/__init__.py)
- [openrl/runners/common/base_agent.py](openrl/runners/common/base_agent.py)
- [openrl/utils/type_aliases.py](openrl/utils/type_aliases.py)

</details>



This document showcases practical examples of using the OpenRL framework for various reinforcement learning tasks. It demonstrates how to set up, train, and evaluate agents across different environments, including classic control problems, natural language processing tasks, and multi-agent scenarios.

For information about environment registration and configuration, see [Environment System](#2). For details on specific algorithms, see [Agents and Algorithms](#3).

## Common Application Structure

All OpenRL applications follow a similar high-level structure, regardless of the specific domain:

```mermaid
flowchart TD
    A["Environment Creation"] --> B["Neural Network Setup"]
    B --> C["Agent Initialization"]
    C --> D["Training Phase"]
    D --> E["Model Saving"]
    E --> F["Evaluation Phase"]
```

Let's explore this structure through concrete examples.

## Classic Control Example: CartPole

The CartPole example demonstrates training an agent for a simple classic control task using the Proximal Policy Optimization (PPO) algorithm.

```mermaid
flowchart TD
    subgraph "CartPole Training Process"
        A["make('CartPole-v1', env_num=9)"] --> B["Net(env, cfg)"]
        B --> C["Agent(net, use_wandb=True)"]
        C --> D["agent.train(total_time_steps=20000)"]
        D --> E["Environment Close"]
    end
    
    subgraph "CartPole Evaluation"
        F["make('CartPole-v1', render_mode)"] --> G["agent.set_env(env)"]
        G --> H["env.reset()"]
        H --> I["Evaluation Loop"]
        I -->|"agent.act(obs)"| J["env.step(action)"]
        J -->|"New Observation"| I
    end
    
    E -.-> G
```

### Implementation Details

The training process for CartPole includes:

1. Creating multiple parallel environments (9 instances)
2. Setting up a neural network with default architecture for the environment
3. Training for 20,000 timesteps with WandB logging

```python
# Create environment with 9 parallel instances
env = make("CartPole-v1", env_num=9)

# Create neural network and agent
net = Net(env, cfg=cfg)
agent = Agent(net, use_wandb=True, project_name="CartPole-v1")

# Train and save
agent.train(total_time_steps=20000)
```

The evaluation process demonstrates how to load the trained agent and test it in the environment:

```python
# Create environment for evaluation (with optional rendering)
env = make("CartPole-v1", render_mode=render_mode, env_num=9, asynchronous=True)
agent.set_env(env)

# Run evaluation loop
obs, info = env.reset()
while not np.any(done):
    action, _ = agent.act(obs, deterministic=True)
    obs, r, done, info = env.step(action)
```

Sources: [examples/cartpole/train_ppo.py:11-29](), [examples/cartpole/train_ppo.py:32-51]()

## NLP Training Example: Dialog Generation

OpenRL supports training language models using reinforcement learning. This example demonstrates how to train a GPT-2 model on a dialog task using PPO.

```mermaid
flowchart TD
    subgraph "NLP Training Pipeline"
        A["Configuration Setup"] --> B{"DeepSpeed?"}
        B -->|"Yes"| C1["Add DeepSpeed Config"]
        B -->|"No"| C2["Standard Config"]
        
        C1 --> D["make('daily_dialog', env_num=5)"]
        C2 --> D
        
        D --> E["Create Policy & Value Networks"]
        E --> F["Agent Initialization"]
        F --> G["agent.train(total_time_steps=100000)"]
        G --> H["agent.save('./ppo_agent')"]
    end
    
    H --> I["chat.py: Interactive Dialog"]
```

### Training Configuration

The NLP example uses specialized components:

1. Dialog environment (`daily_dialog`)
2. Custom policy and value networks for language models:
   - `PolicyNetworkGPT` for generating responses
   - `ValueNetworkGPT` for evaluating state value

3. Configuration via YAML files:
   - Standard configuration (`nlp_ppo.yaml`)
   - DeepSpeed-enabled configuration (`nlp_ppo_ds.yaml`)

The training code sets up these components:

```python
# Create environment
env = make("daily_dialog", env_num=env_num, asynchronous=True, cfg=cfg)

# Create specialized networks for NLP
model_dict = {"policy": PolicyNetwork, "critic": ValueNetwork}
net = Net(env, device="cuda", cfg=cfg, model_dict=model_dict)

# Initialize and train agent
agent = Agent(net, use_wandb=True)
agent.train(total_time_steps=100000)
agent.save("./ppo_agent")
```

### DeepSpeed Integration

For better performance on large language models, OpenRL integrates with DeepSpeed, which provides:

- Model parallelism
- Optimizer state partitioning
- Gradient accumulation
- Mixed precision training

The configuration in `nlp_ppo_ds.yaml` includes:

```yaml
use_deepspeed: true
use_fp16: false
use_offload: false
deepspeed_config: ds_config.json
```

To run with DeepSpeed:

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

### Reward Configuration for NLP

The NLP training uses a specialized reward system defined in the configuration:

```yaml
reward_class: 
  id: "NLPReward"
  args: {
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

This reward module evaluates the quality of generated responses based on reference models.

Sources: [examples/nlp/train_ppo.py:11-42](), [examples/nlp/nlp_ppo.yaml:1-28](), [examples/nlp/nlp_ppo_ds.yaml:1-36](), [examples/nlp/README.md:1-25]()

## Multi-Agent Training Example: MPE

OpenRL supports multi-agent reinforcement learning through environments like Multi-agent Particle Environment (MPE).

```mermaid
flowchart TD
    subgraph "Multi-Agent Training"
        A["make('simple_spread', env_num=100)"] --> B["Net(env, cfg, device='cuda')"]
        B --> C["Agent(net, use_wandb=True)"]
        C --> D["agent.train(total_time_steps=5000000)"]
        D --> E["agent.save('./ppo_agent/')"]
    end
    
    subgraph "Multi-Agent Evaluation"
        F["make('simple_spread', render_mode)"] --> G["agent.load('./ppo_agent/')"]
        G --> H["agent.set_env(env)"]
        H --> I["env.reset(seed=0)"]
        I --> J["Evaluation Loop"]
        J -->|"agent.act(obs)"| K["env.step(action)"]
        K -->|"New Observations"| J
    end
    
    E -.-> G
```

### Implementation Details

The multi-agent training process uses a larger number of parallel environments (100) and trains for more steps (5 million) due to the complexity of multi-agent coordination:

```python
# Create multi-agent environment
env_num = 100
env = make("simple_spread", env_num=env_num, asynchronous=True)

# Set up network and agent
net = Net(env, cfg=cfg, device="cuda")
agent = Agent(net, use_wandb=True)

# Train for longer due to complexity
agent.train(total_time_steps=5000000)
agent.save("./ppo_agent/")
```

For evaluation, the agent is tested in a rendering environment to visualize the learned coordination behavior:

```python
# Create rendering environment
render_model = "group_human"
env = make("simple_spread", render_mode=render_model, env_num=env_num)

# Load and setup agent
agent.load("./ppo_agent/")
agent.set_env(env)

# Evaluate
obs, info = env.reset(seed=0)
while not np.any(done):
    action, _ = agent.act(obs, deterministic=True)
    obs, r, done, info = env.step(action)
```

Sources: [examples/mpe/train_ppo.py:11-29](), [examples/mpe/train_ppo.py:32-52]()

## Common Patterns Across Examples

All example applications in OpenRL follow these common patterns:

| Stage | Common Pattern | Customization Options |
|-------|----------------|------------------------|
| Environment Creation | `make(env_id, env_num, asynchronous)` | Environment-specific args, rendering options |
| Network Setup | `Net(env, cfg, device)` | Custom network architectures via `model_dict` |
| Agent Creation | `Agent(net, use_wandb)` | Project naming, algorithm-specific options |
| Training | `agent.train(total_time_steps)` | Learning rates, batch sizes via config |
| Evaluation | `agent.act(obs, deterministic=True)` | Rendering modes, evaluation metrics |

The OpenRL framework provides a consistent API across different domains, making it easy to adapt solutions from one domain to another.

---

# Page: Classic Control (CartPole)

# Classic Control (CartPole)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/gridworld.jpg](docs/images/gridworld.jpg)
- [docs/images/pong.png](docs/images/pong.png)
- [examples/atari/README.md](examples/atari/README.md)
- [examples/atari/atari_ppo.yaml](examples/atari/atari_ppo.yaml)
- [examples/atari/train_ppo.py](examples/atari/train_ppo.py)
- [examples/cartpole/train_ppo.py](examples/cartpole/train_ppo.py)
- [examples/mpe/train_ppo.py](examples/mpe/train_ppo.py)
- [openrl/configs/config.py](openrl/configs/config.py)
- [openrl/envs/vec_env/__init__.py](openrl/envs/vec_env/__init__.py)
- [openrl/envs/wrappers/monitor.py](openrl/envs/wrappers/monitor.py)
- [openrl/runners/common/base_agent.py](openrl/runners/common/base_agent.py)
- [openrl/utils/type_aliases.py](openrl/utils/type_aliases.py)

</details>



## Purpose and Scope

This document covers the implementation and usage of the CartPole environment in OpenRL, a classic control problem commonly used to benchmark reinforcement learning algorithms. We'll walk through how to train and evaluate an agent on this environment using the Proximal Policy Optimization (PPO) algorithm, which is one of the core algorithms provided by OpenRL.

## What is CartPole?

CartPole is a classic control problem where the agent must learn to balance a pole attached to a cart by applying appropriate horizontal forces to the cart. It represents one of the simplest environments for testing reinforcement learning algorithms while still providing enough complexity to demonstrate learning capabilities.

### Environment Properties

**CartPole Environment Details:**

| Property           | Description                                        |
|--------------------|----------------------------------------------------|
| Observation Space  | 4 continuous values (cart position, cart velocity, pole angle, pole velocity) |
| Action Space       | 2 discrete actions (push left or push right)       |
| Reward Structure   | +1 for each timestep the pole remains upright      |
| Episode Termination| Pole angle > 15°, cart position > 2.4 units, or episode length = 500 |
| Success Criteria   | Average reward of 475+ over 100 consecutive episodes |

**Environment Visualization:**

```mermaid
graph TD
    subgraph "CartPole Environment"
        Cart["Cart"] --- Pole["Pole"]
        
        actions["Actions"]
        actions -->|"0: Push Left"| Cart
        actions -->|"1: Push Right"| Cart
        
        subgraph "State Components"
            s1["Cart Position"]
            s2["Cart Velocity"]
            s3["Pole Angle"]
            s4["Pole Angular Velocity"]
        end
        
        Cart -.-> s1
        Cart -.-> s2
        Pole -.-> s3
        Pole -.-> s4
        
        r["Reward: +1 per timestep"]
    end
```

Sources: [examples/cartpole/train_ppo.py:11-29]()

## Using CartPole in OpenRL

The workflow for training a reinforcement learning agent on the CartPole environment consists of the following steps:

```mermaid
flowchart TD
    A["Create Environment: make('CartPole-v1')"] --> B["Create Neural Network: PPONet"]
    B --> C["Initialize Agent: PPOAgent"]
    C --> D["Train Agent: agent.train()"]
    D --> E["Evaluate Agent"]
    
    subgraph "Environment Creation"
        A --> A1["SyncVectorEnv or AsyncVectorEnv"]
        A1 --> A2["Multiple CartPole instances"]
    end
    
    subgraph "Network Architecture"
        B --> B1["Policy Network"]
        B --> B2["Value Network"]
    end
    
    subgraph "Training Process"
        D --> D1["Collect Experiences"]
        D1 --> D2["Compute Advantages"]
        D2 --> D3["Update Policy & Value Networks"]
    end
    
    subgraph "Evaluation"
        E --> E1["Reset Environment"]
        E1 --> E2["Agent Selects Actions"]
        E2 --> E3["Environment Returns Rewards"]
    end
```

Sources: [examples/cartpole/train_ppo.py:11-29](), [openrl/envs/vec_env/__init__.py:1-50]()

## Training A CartPole Agent

### Step-by-Step Guide

1. **Create the environment** with parallel execution:
   ```python
   from openrl.envs.common import make
   env = make("CartPole-v1", env_num=9)
   ```

2. **Create the neural network**:
   ```python
   from openrl.modules.common import PPONet as Net
   net = Net(env, cfg=cfg)
   ```

3. **Initialize the agent**:
   ```python
   from openrl.runners.common import PPOAgent as Agent
   agent = Agent(net, use_wandb=True, project_name="CartPole-v1")
   ```

4. **Train the agent**:
   ```python
   agent.train(total_time_steps=20000)
   ```

Sources: [examples/cartpole/train_ppo.py:11-29]()

### Key Configuration Parameters

OpenRL provides many configuration parameters that can be customized for training the CartPole agent. Here are some important ones:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `env_num` | Number of parallel environments | Specified by user (9 in example) |
| `total_time_steps` | Total training steps | Specified by user (20000 in example) |
| `hidden_size` | Dimension of hidden layers | 64 |
| `lr` | Learning rate | 5e-4 |
| `gamma` | Discount factor | 0.99 |
| `gae_lambda` | GAE lambda parameter | 0.95 |
| `clip_param` | PPO clip parameter | 0.2 |
| `ppo_epoch` | Number of PPO update epochs | 10 |
| `use_gae` | Use Generalized Advantage Estimation | True |
| `entropy_coef` | Entropy coefficient for exploration | 0.01 |
| `value_loss_coef` | Value loss coefficient | 0.5 |

Sources: [openrl/configs/config.py:664-749]()

## Evaluating a Trained Agent

After training, you can evaluate your agent's performance using the following code:

```python
def evaluation(agent):
    # Create an environment for testing (can set render_mode to visualize)
    env = make("CartPole-v1", render_mode=None, env_num=9, asynchronous=True)
    
    # Set up the evaluation environment
    agent.set_env(env)
    
    # Initialize the environment
    obs, info = env.reset()
    done = False
    step = 0
    
    # Run until the episode terminates
    while not np.any(done):
        # Get deterministic actions
        action, _ = agent.act(obs, deterministic=True)
        obs, r, done, info = env.step(action)
        step += 1
        if step % 50 == 0:
            print(f"{step}: reward:{np.mean(r)}")
    env.close()
```

A successful agent should maintain balance for the full 500 timesteps of the CartPole-v1 environment, achieving a total reward of 500.

Sources: [examples/cartpole/train_ppo.py:32-52]()

## Monitoring Performance

OpenRL includes monitoring capabilities to track and visualize agent performance metrics:

```mermaid
flowchart LR
    A["Monitor Wrapper"] --> B["Track Episode Returns"]
    A --> C["Track Episode Lengths"]
    A --> D["Track Timing Information"]
    
    B --> E["Visualization via WandB"]
    C --> E
    D --> E
    
    F["PPOAgent"] --> G["Training Callbacks"]
    G --> H["Monitor Training Progress"]
    H --> E
```

The `Monitor` wrapper included in OpenRL automatically captures metrics like episode returns, episode lengths, and execution time. When using the `use_wandb=True` parameter with `PPOAgent`, these metrics are automatically uploaded to Weights & Biases for visualization.

Sources: [openrl/envs/wrappers/monitor.py:17-124](), [examples/cartpole/train_ppo.py:24]()

## Advanced Usage

### Customizing the Training Process

You can customize various aspects of the training process by modifying the configuration parameters:

1. **Using a configuration file**:
   ```python
   cfg_parser = create_config_parser()
   cfg = cfg_parser.parse_args(["--config", "custom_config.yaml"])
   ```

2. **Customizing specific parameters**:
   ```python
   # Increase network complexity
   cfg.hidden_size = 128
   
   # Adjust learning rate
   cfg.lr = 1e-4
   
   # Modify PPO specific parameters
   cfg.clip_param = 0.1
   cfg.ppo_epoch = 5
   ```

3. **Using GPU acceleration**:
   ```python
   net = Net(env, cfg=cfg, device="cuda")
   ```

Sources: [openrl/configs/config.py:24-1262](), [examples/cartpole/train_ppo.py:13-22]()

## Integration with Other OpenRL Components

The CartPole example demonstrates OpenRL's modular design, which allows easy switching between different environments and algorithms:

```mermaid
graph TD
    subgraph "Environment Selection"
        CP["CartPole-v1"]
        AT["Atari Games"]
        MPE["Multi-Agent Particle Env"]
        NLP["NLP Environments"]
    end
    
    subgraph "Algorithm Selection"
        PPO["PPOAgent/PPONet"]
        DQN["DQNAgent/DQNNet"]
        VDN["VDNAgent/VDNNet"]
    end
    
    subgraph "Training Infrastructure"
        VecEnv["Vectorized Environments"]
        Callbacks["Training Callbacks"]
        Monitor["Performance Monitoring"]
    end
    
    CP --> VecEnv
    AT --> VecEnv
    MPE --> VecEnv
    NLP --> VecEnv
    
    VecEnv --> PPO
    VecEnv --> DQN
    VecEnv --> VDN
    
    PPO --> Callbacks
    DQN --> Callbacks
    VDN --> Callbacks
    
    Callbacks --> Monitor
```

The same training pattern shown in the CartPole example can be applied to other environments by simply changing the environment ID passed to the `make` function and selecting an appropriate algorithm.

Sources: [examples/mpe/train_ppo.py:1-57](), [examples/atari/train_ppo.py:1-102]()

## Conclusion

The CartPole environment provides a good starting point for understanding and using the OpenRL framework. The simplicity of the environment allows for quick experimentation with different reinforcement learning techniques, while the comprehensive configuration system enables fine-tuning of the training process to achieve optimal performance.

---

# Page: NLP Training

# NLP Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/nlp/README.md](examples/nlp/README.md)
- [examples/nlp/ds_config.json](examples/nlp/ds_config.json)
- [examples/nlp/eval_ds_config.json](examples/nlp/eval_ds_config.json)
- [examples/nlp/nlp_ppo.yaml](examples/nlp/nlp_ppo.yaml)
- [examples/nlp/nlp_ppo_ds.yaml](examples/nlp/nlp_ppo_ds.yaml)
- [examples/nlp/train_ppo.py](examples/nlp/train_ppo.py)
- [openrl/envs/nlp/daily_dialog_env.py](openrl/envs/nlp/daily_dialog_env.py)
- [openrl/envs/nlp/fake_dialog_env.py](openrl/envs/nlp/fake_dialog_env.py)
- [openrl/envs/nlp/rewards/intent.py](openrl/envs/nlp/rewards/intent.py)
- [openrl/envs/nlp/rewards/kl_penalty.py](openrl/envs/nlp/rewards/kl_penalty.py)
- [openrl/envs/nlp/utils/metrics/meteor.py](openrl/envs/nlp/utils/metrics/meteor.py)
- [openrl/envs/vec_env/wrappers/reward_wrapper.py](openrl/envs/vec_env/wrappers/reward_wrapper.py)
- [openrl/modules/networks/policy_network_gpt.py](openrl/modules/networks/policy_network_gpt.py)
- [openrl/modules/networks/value_network_gpt.py](openrl/modules/networks/value_network_gpt.py)
- [openrl/modules/utils/valuenorm.py](openrl/modules/utils/valuenorm.py)
- [openrl/rewards/nlp_reward.py](openrl/rewards/nlp_reward.py)

</details>



This document covers the process of training language models using reinforcement learning within the OpenRL framework. It explains how to set up and configure NLP environments, reward functions, and neural network architectures specific to language tasks. For general reinforcement learning training, see [Training Infrastructure](#4).

## 1. Overview of NLP Training in OpenRL

OpenRL provides a specialized system for training language models using reinforcement learning. This approach allows language models to be fine-tuned based on desired behaviors rather than just supervised learning. The system supports tasks such as dialog generation, text summarization, and other text generation tasks with reinforcement signals.

The NLP training pipeline integrates pre-trained language models (such as GPT-2), custom reward functions, and reinforcement learning algorithms like PPO to optimize language generation according to specific objectives.

```mermaid
flowchart TD
    subgraph "NLP Training System"
        A["NLP Environment (DailyDialogEnv)"] --> B["Language Model"]
        B --> C["Actions (Token Generation)"]
        C --> D["Environment Step"]
        D --> E["Reward Computation"]
        E --> F["RL Algorithm (PPO)"]
        F --> B
    end
    
    subgraph "Reward Components"
        E --> G["KL Penalty"]
        E --> H["Intent Matching"]
        E --> I["Text Metrics (METEOR)"]
    end
```

Sources: 
- [examples/nlp/train_ppo.py]()
- [openrl/envs/nlp/daily_dialog_env.py]()
- [openrl/rewards/nlp_reward.py]()

## 2. System Architecture

The NLP training system in OpenRL consists of several interconnected components that work together to enable reinforcement learning on language tasks:

```mermaid
graph TD
    subgraph "NLP Training Architecture"
        Start["Training Script"] --> Config["Configuration (YAML)"]
        Config --> EnvSetup["Environment Setup"]
        EnvSetup --> NNet["Neural Network Creation"]
        NNet --> Agent["Agent Initialization"]
        Agent --> Train["Training Process"]
    end
    
    subgraph "Environment Components"
        EnvSetup --> DailyDialogEnv["DailyDialogEnv"]
        DailyDialogEnv --> Tokenizer["Tokenizer"]
        DailyDialogEnv --> TextSampler["PrioritySampler"]
        DailyDialogEnv --> ObsCreation["Observation Creation"]
        EnvSetup --> RewardWrapper["RewardWrapper"]
        RewardWrapper --> NLPReward["NLPReward"]
        NLPReward --> KLPenalty["KLPenalty"]
        NLPReward --> Intent["Intent"]
        NLPReward --> Meteor["Meteor (Optional)"]
    end
    
    subgraph "Network Components"
        NNet --> PolicyNetworkGPT["PolicyNetworkGPT"]
        NNet --> ValueNetworkGPT["ValueNetworkGPT"]
        PolicyNetworkGPT --> PretrainedLM["Pre-trained LM"]
        ValueNetworkGPT --> PretrainedLM
    end
    
    subgraph "Algorithm"
        Agent --> PPOAgent["PPOAgent"]
        PPOAgent --> Buffer["Experience Buffer"]
        PPOAgent --> PPOAlgorithm["PPO Algorithm"]
    end
```

Sources:
- [examples/nlp/train_ppo.py]()
- [openrl/envs/nlp/daily_dialog_env.py]()
- [openrl/rewards/nlp_reward.py]()
- [openrl/modules/networks/policy_network_gpt.py]()
- [openrl/modules/networks/value_network_gpt.py]()

## 3. NLP Environment

The main environment for NLP training is `DailyDialogEnv`, which is designed for dialog generation tasks. This environment handles:

1. Text tokenization
2. Managing dialog context and history
3. Converting text to observations and actions
4. Tracking episode state and termination conditions

### 3.1 Environment Structure

The `DailyDialogEnv` inherits from Gymnasium's `Env` class and implements the standard environment interface:

```mermaid
classDiagram
    class DailyDialogEnv {
        +__init__(cfg, max_episode_length, priority_scale, max_prompt_length, terminate_on_eos, context_start_token, prompt_truncation_side)
        +set_reward(reward_fn)
        +step(action)
        +reset(seed, options)
        +render()
        +close()
        +add_sample(sample, weight)
        +get_current_info()
        +get_text()
        -__current_sample
        -__current_obs
        -__time_step
        -reward_function
    }
    
    class Observation {
        +init_from_sample(sample, tokenizer, max_length, ...)
        +update(action, tokenizer)
        +to_dict()
        +prompt_or_input_text
        +context_text
        +target_or_reference_texts
        +meta_info
    }
    
    DailyDialogEnv --> Observation : uses
```

Sources:
- [openrl/envs/nlp/daily_dialog_env.py:16-221]()

### 3.2 Observation and Action Spaces

The environment defines specific observation and action spaces for language tasks:

- **Observation Space**: A dictionary space containing tokenized inputs and attention masks
- **Action Space**: A discrete space representing the vocabulary of the tokenizer

```python
self.observation_space = DictSpace({
    "input_encoded_pt": spaces.Box(
        low=0,
        high=self._vocab_size,
        shape=(self._max_text_length + self.max_steps,),
    ),
    "input_attention_mask_pt": spaces.Box(
        low=0, high=1, shape=(self._max_text_length + self.max_steps,)
    ),
})
self.action_space = Discrete(n=self._vocab_size)
```

Sources:
- [openrl/envs/nlp/daily_dialog_env.py:75-96]()

### 3.3 Environment Step Process

When `step(action)` is called, the environment:

1. Increments the time step counter
2. Updates the observation with the new action (token)
3. Determines if the episode is done
4. Computes rewards if the episode is done
5. Returns the updated observation, reward, done flag, and info dictionary

Sources:
- [openrl/envs/nlp/daily_dialog_env.py:123-164]()

## 4. Reward Functions

OpenRL provides several reward functions for NLP training, each serving a different purpose:

### 4.1 NLPReward

The `NLPReward` class serves as a container for various reward components and manages how they are applied:

```mermaid
classDiagram
    class NLPReward {
        +__init__(env, ref_model, intent_model, use_deepspeed, ref_ds_config, intent_ds_config)
        +step_reward(data)
        +batch_rewards(buffer)
        -inner_rew_funcs
        -step_rew_funcs
        -batch_rew_funcs
        -rew_infos
        -env_infos
    }
    
    class KLPenalty {
        +__init__(action_space, ref_model, apply_model_parallel, use_deepspeed, ds_config)
        +update_alpha(kl_div)
        +__call__(data, past_model_kwargs)
        -_prepare_inputs_for_model(model, input_ids, model_kwargs)
    }
    
    class Intent {
        +__init__(intent_model, intent_coeff, use_deepspeed, ds_config)
        +__call__(data)
    }
    
    class Meteor {
        +__init__(meteor_coeff, test)
        +__call__(data)
    }
    
    NLPReward --> KLPenalty : uses
    NLPReward --> Intent : uses
    NLPReward --> Meteor : uses
```

Sources:
- [openrl/rewards/nlp_reward.py:12-129]()

### 4.2 KL Penalty

The `KLPenalty` reward function encourages the trained model to stay close to a reference model while learning from reinforcement:

1. It loads a reference language model
2. Computes KL divergence between the trained model's action probabilities and the reference model's
3. Provides negative reward proportional to this divergence
4. Adaptively adjusts the penalty coefficient based on the average KL divergence

```python
kl_div = action_log_probs.copy() - ref_log_prob.detach().cpu().numpy()
rew = -self._alpha * kl_div
```

Sources:
- [openrl/envs/nlp/rewards/kl_penalty.py:28-188]()

### 4.3 Intent Rewards

The `Intent` reward function rewards the model for generating text that matches a target intent:

1. Takes generated text and extracts input for an intent classifier
2. Processes text through a pre-trained intent classifier model
3. Compares the predicted intent with the target intent
4. Provides a reward if they match

```python
score = (np.array(pred_labels) == np.array(target_intents)) * 1.0
rewards = score * self._intent_coeff
```

Sources:
- [openrl/envs/nlp/rewards/intent.py:27-149]()

### 4.4 Optional Meteor Rewards

The `Meteor` reward can optionally be used for tasks where text similarity to a reference is important:

1. Computes the METEOR score between generated text and reference text
2. Provides a reward proportional to this score

Sources:
- [openrl/envs/nlp/utils/metrics/meteor.py:1-172]()
- [openrl/rewards/nlp_reward.py:28-34]() (commented out in the current implementation)

## 5. Neural Network Models

OpenRL provides specialized neural network models for NLP reinforcement learning:

### 5.1 PolicyNetworkGPT

The `PolicyNetworkGPT` class wraps a pre-trained language model (like GPT-2) and adapts it for policy learning:

```mermaid
classDiagram
    class BasePolicyNetwork {
        <<abstract>>
        +forward(forward_type, *args, **kwargs)
    }
    
    class PolicyNetworkGPT {
        +__init__(cfg, input_space, action_space, device, use_half, disable_drop_out, extra_args)
        +forward(forward_type, *args, **kwargs)
        +forward_original(raw_obs, rnn_states, masks, action_masks, deterministic)
        +eval_actions(obs, rnn_states, action, masks, action_masks, active_masks)
        +get_policy_values(obs, rnn_states, masks)
        -_prepare_inputs_for_model(model, input_ids, model_kwargs)
        -_policy_model
        -_action_dist
        -use_deepspeed
        -use_model_parallel
        -use_data_parallel
    }
    
    BasePolicyNetwork <|-- PolicyNetworkGPT
```

The policy network:
1. Loads a pre-trained language model
2. Defines a categorical distribution over the action space (vocabulary)
3. Implements forward methods for action sampling during rollout
4. Implements evaluation methods for PPO updates

Sources:
- [openrl/modules/networks/policy_network_gpt.py:38-217]()

### 5.2 ValueNetworkGPT

The `ValueNetworkGPT` class similarly wraps a pre-trained language model, but adapts it for value function estimation:

```mermaid
classDiagram
    class BaseValueNetwork {
        <<abstract>>
        +forward(critic_obs, rnn_states, masks)
    }
    
    class ValueNetworkGPT {
        +__init__(cfg, input_space, action_space, use_half, device, extra_args)
        +forward(critic_obs, rnn_states, masks)
        -_prepare_inputs_for_model(model, input_ids, model_kwargs)
        -_value_model
        -_value_head
        -value_normalizer
        -use_deepspeed
        -use_model_parallel
        -use_data_parallel
    }
    
    BaseValueNetwork <|-- ValueNetworkGPT
```

The value network:
1. Loads a pre-trained language model
2. Adds a value head (linear layer) on top of the language model's hidden states
3. Optionally uses value normalization
4. Computes state values for advantage estimation in PPO

Sources:
- [openrl/modules/networks/value_network_gpt.py:37-149]()

## 6. Training Process

The NLP training process combines all these components:

### 6.1 Training Flow

```mermaid
sequenceDiagram
    participant TS as TrainingScript
    participant ENV as Environment
    participant RM as RewardModule
    participant PA as PPOAgent
    participant PN as PolicyNetwork
    participant VN as ValueNetwork
    
    TS->>ENV: 1. Create environment
    TS->>PN: 2. Create policy network
    TS->>VN: 3. Create value network
    TS->>PA: 4. Initialize agent with networks
    TS->>PA: 5. Start training
    
    loop For each update
        PA->>ENV: 6. Collect experiences
        ENV->>PN: 7. Get actions
        PN-->>ENV: 8. Return actions
        ENV->>RM: 9. Compute step rewards
        RM-->>ENV: 10. Return rewards
        ENV-->>PA: 11. Return experiences
        PA->>RM: 12. Compute batch rewards
        RM->>PA: 13. Update buffer rewards
        PA->>PN: 14. Update policy network
        PA->>VN: 15. Update value network
    end
```

Sources:
- [examples/nlp/train_ppo.py:11-46]()
- [openrl/rewards/nlp_reward.py:56-129]()

### 6.2 Training Script Example

Here's a simplified version of how training is initiated:

```python
# Create environment
env = make(
    "daily_dialog",
    env_num=env_num,
    asynchronous=True,
    cfg=cfg,
)

# Create neural networks
model_dict = {"policy": PolicyNetwork, "critic": ValueNetwork}
net = Net(env, device="cuda", cfg=cfg, model_dict=model_dict)

# Initialize agent
agent = Agent(net, use_wandb=True)

# Start training
agent.train(total_time_steps=100000)
agent.save("./ppo_agent")
```

Sources:
- [examples/nlp/train_ppo.py:11-46]()

## 7. Configuration Options

OpenRL provides flexible configuration options for NLP training through YAML files:

### 7.1 Basic Configuration

The basic configuration includes parameters for:
- Learning rates
- PPO hyperparameters
- Environment settings
- Reward function configurations

```yaml
seed: 0
lr: 1e-7
critic_lr: 1e-7
run_dir: ./run_results/
log_interval: 1
use_valuenorm: true
use_adv_normalize: true
wandb_entity: "openrl-lab"
ppo_epoch: 5
episode_length: 128
num_mini_batch: 20

model_path: rajkumarrrk/gpt2-fine-tuned-on-daily-dialog
env:
  args: {
    'tokenizer_path': 'gpt2',
    'data_path': 'daily_dialog',
  }
reward_class: 
  id: "NLPReward"
  args: {
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

Sources:
- [examples/nlp/nlp_ppo.yaml:1-29]()

### 7.2 DeepSpeed Configuration

For training larger models, DeepSpeed integration is available through additional configuration:

```yaml
use_deepspeed: true
use_fp16: false
use_offload: false
deepspeed_config: ds_config.json

reward_class: 
  id: "NLPReward"
  args: { 
    "use_deepspeed": true,
    "ref_ds_config": "eval_ds_config.json",
    "ref_model": "rajkumarrrk/gpt2-fine-tuned-on-daily-dialog",
    "intent_ds_config": "eval_ds_config.json",
    "intent_model": "rajkumarrrk/roberta-daily-dialog-intent-classifier",
  }
```

The DeepSpeed configuration file (`ds_config.json`) contains settings for:
- Batch sizes
- Zero optimization stage
- FP16 precision options
- CPU offloading options

Sources:
- [examples/nlp/nlp_ppo_ds.yaml:15-36]()
- [examples/nlp/ds_config.json:1-9]()
- [examples/nlp/eval_ds_config.json:1-10]()

## 8. Running Training

### 8.1 Basic Training Command

```bash
python train_ppo.py --config nlp_ppo.yaml
```

### 8.2 Training with DeepSpeed

```bash
deepspeed train_ppo.py --config nlp_ppo_ds.yaml
```

Sources:
- [examples/nlp/README.md:1-26]()

## 9. Reward Wrapper and Integration

The `RewardWrapper` class connects the environment with the reward functions:

```mermaid
classDiagram
    class VecEnvWrapper {
        <<abstract>>
        +__init__(env)
        +step(action, extra_data)
    }
    
    class RewardWrapper {
        +__init__(env, reward_class)
        +step(action, extra_data)
        +batch_rewards(buffer)
        -reward_class
    }
    
    class BaseReward {
        <<abstract>>
        +step_reward(data)
        +batch_rewards(buffer)
    }
    
    class NLPReward {
        +step_reward(data)
        +batch_rewards(buffer)
    }
    
    VecEnvWrapper <|-- RewardWrapper
    BaseReward <|-- NLPReward
    RewardWrapper --> NLPReward : uses
```

The reward wrapper:
1. Intercepts the environment step method
2. Passes action and observation data to the reward functions
3. Applies step-level rewards
4. Handles batch-level rewards after episodes are complete

Sources:
- [openrl/envs/vec_env/wrappers/reward_wrapper.py:28-60]()
- [openrl/rewards/nlp_reward.py:12-129]()

## 10. Conclusion

OpenRL's NLP training system provides a comprehensive framework for training language models with reinforcement learning. By combining pre-trained language models, custom reward functions, and the PPO algorithm, it enables optimization of language generation for specific objectives like dialog generation with intent matching.

The system is highly modular, allowing users to swap out different language models, reward functions, and training configurations. DeepSpeed integration enables scaling to larger language models through efficient distributed training.

---

# Page: Multi-Agent Training

# Multi-Agent Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/custom_env/pettingzoo_env.py](examples/custom_env/pettingzoo_env.py)
- [examples/custom_env/rock_paper_scissors.py](examples/custom_env/rock_paper_scissors.py)
- [examples/mpe/mpe_vdn.yaml](examples/mpe/mpe_vdn.yaml)
- [examples/mpe/train_vdn.py](examples/mpe/train_vdn.py)
- [openrl/algorithms/vdn.py](openrl/algorithms/vdn.py)
- [openrl/envs/vec_env/sync_venv.py](openrl/envs/vec_env/sync_venv.py)
- [openrl/envs/wrappers/base_wrapper.py](openrl/envs/wrappers/base_wrapper.py)
- [openrl/envs/wrappers/extra_wrappers.py](openrl/envs/wrappers/extra_wrappers.py)
- [openrl/envs/wrappers/util.py](openrl/envs/wrappers/util.py)
- [openrl/modules/common/vdn_net.py](openrl/modules/common/vdn_net.py)
- [openrl/modules/networks/utils/vdn.py](openrl/modules/networks/utils/vdn.py)
- [openrl/modules/networks/vdn_network.py](openrl/modules/networks/vdn_network.py)
- [openrl/runners/common/vdn_agent.py](openrl/runners/common/vdn_agent.py)
- [openrl/selfplay/wrappers/base_multiplayer_wrapper.py](openrl/selfplay/wrappers/base_multiplayer_wrapper.py)
- [openrl/selfplay/wrappers/random_opponent_wrapper.py](openrl/selfplay/wrappers/random_opponent_wrapper.py)

</details>



This page documents the multi-agent reinforcement learning training capabilities in OpenRL. It covers how to set up, configure, and train agents in environments with multiple collaborating or competing agents. For single-agent training, see [Classic Control Training](#7.1), and for Natural Language Processing training, see [NLP Training](#7.2).

## Multi-Agent Architecture Overview

The OpenRL framework provides comprehensive support for training in multi-agent environments through specialized algorithms, network architectures, and environment wrappers. The multi-agent training system integrates with the overall training infrastructure while providing specific components for handling multiple agents.

```mermaid
flowchart TD
    subgraph "Multi-Agent Training System"
        MAEnv["Multi-Agent Environment"]
        MAAlg["Multi-Agent Algorithms"]
        MANet["Multi-Agent Networks"]
        MAWrap["Multi-Agent Wrappers"]
        
        MAEnv --> MAWrap
        MAWrap --> MAAlg
        MANet --> MAAlg
    end
    
    subgraph "Environment Types"
        PZ["PettingZoo\nEnvironments"]
        MPE["Multi-agent Particle\nEnvironments (MPE)"]
        Custom["Custom Multi-agent\nEnvironments"]
        
        PZ --> MAEnv
        MPE --> MAEnv
        Custom --> MAEnv
    end
    
    subgraph "Agent Interaction Modes"
        Coop["Cooperative"]
        Comp["Competitive"]
        Mixed["Mixed"]
        
        Coop --> MAEnv
        Comp --> MAEnv
        Mixed --> MAEnv
    end
    
    subgraph "Algorithm Types"
        VDN["Value Decomposition\nNetwork (VDN)"]
        
        VDN --> MAAlg
    end
    
    subgraph "Training Components"
        Driver["OffPolicyDriver"]
        Buffer["OffPolicyReplayBuffer"]
        
        Driver <--> MAAlg
        Buffer <--> Driver
    end
```

Sources: [openrl/algorithms/vdn.py](), [openrl/runners/common/vdn_agent.py](), [openrl/modules/networks/vdn_network.py](), [openrl/selfplay/wrappers/base_multiplayer_wrapper.py]()

## Supported Multi-Agent Environments

OpenRL supports various multi-agent environments through a common interface. These environments can be broadly categorized as follows:

### PettingZoo Environments

PettingZoo is a Python library for conducting research in multi-agent reinforcement learning, providing a wide variety of environments with a common API. OpenRL can use any environment from PettingZoo.

```mermaid
flowchart LR
    subgraph "PettingZoo Integration"
        id1["Environment Registration"] --> id2["make_PettingZoo_envs"]
        id2 --> id3["build_envs"]
        id3 --> id4["VectorEnv Creation"]
        id4 --> id5["Environment Wrappers"]
    end

    subgraph "Wrappers"
        id6["BaseMultiPlayerWrapper"] --> id7["RandomOpponentWrapper"]
    end

    id5 --> id6
```

Sources: [openrl/envs/PettingZoo/registration.py](), [openrl/selfplay/wrappers/base_multiplayer_wrapper.py](), [openrl/selfplay/wrappers/random_opponent_wrapper.py]()

### Multi-agent Particle Environments (MPE)

MPE provides simple multi-agent particle world environments with continuous observation and discrete action spaces.

```mermaid
flowchart TD
    subgraph "MPE Example: simple_spread"
        id1["Environment Creation"] --> id2["make('simple_spread')"]
        id2 --> id3["MATWrapper"]
        id3 --> id4["VDNNet"]
        id4 --> id5["VDNAgent"]
        id5 --> id6["Training Loop"]
    end
    
    subgraph "MPE Configuration"
        id7["env_num: Number of parallel environments"]
        id8["asynchronous: Parallel execution mode"]
        id9["num_agents: Number of agents in environment"]
    end
    
    id7 --> id2
    id8 --> id2
    id9 --> id4
```

Sources: [examples/mpe/train_vdn.py](), [examples/mpe/mpe_vdn.yaml]()

### Custom Multi-Agent Environments

You can create custom multi-agent environments by implementing the PettingZoo AEC (Agent-Environment Cycle) interface. The example `RockPaperScissors` environment demonstrates this approach.

```mermaid
flowchart TD
    subgraph "Custom Environment Creation"
        id1["Implement AECEnv"] --> id2["Define observation_space"]
        id2 --> id3["Define action_space"]
        id3 --> id4["Implement step & reset methods"]
        id4 --> id5["Register environment"]
    end
    
    subgraph "Environment Registration"
        id6["register('RockPaperScissors', RockPaperScissors)"]
        id7["make('RockPaperScissors')"]
    end
    
    id5 --> id6
    id6 --> id7
```

Sources: [examples/custom_env/rock_paper_scissors.py](), [examples/custom_env/pettingzoo_env.py]()

## Multi-Agent Algorithms

OpenRL currently implements the Value Decomposition Network (VDN) algorithm for multi-agent reinforcement learning. VDN is particularly useful for cooperative multi-agent tasks.

### Value Decomposition Network (VDN)

VDN decomposes a centralized value function into a sum of individual agent value functions, allowing for decentralized execution with centralized training.

```mermaid
flowchart TD
    subgraph "VDN Architecture"
        id1["Observations"] --> id2["Individual Agent Networks"]
        id2 --> id3["Agent Q-values"]
        id3 --> id4["VDNBase: Sum Q-values"]
        id4 --> id5["Joint Q-value"]
    end
    
    subgraph "VDN Training Flow"
        id6["Environment Interaction"] --> id7["OffPolicyReplayBuffer"]
        id7 --> id8["VDNAlgorithm.train"]
        id8 --> id9["Prepare Loss"]
        id9 --> id10["Update Networks"]
        id10 --> id11["Update Target Network"]
    end
    
    id5 --> id6
    id11 -.-> id2
```

Sources: [openrl/algorithms/vdn.py](), [openrl/modules/networks/vdn_network.py](), [openrl/modules/networks/utils/vdn.py]()

Key components of the VDN implementation:

1. **VDNBase**: A simple module that sums individual agent Q-values into a team reward
   ```python
   # VDNBase simply sums agent Q-values
   def forward(self, agent_qs):
       return torch.sum(agent_qs, dim=1, keepdim=True)
   ```

2. **VDNNetwork**: Neural network architecture for VDN
   - Processes observations for each agent
   - Outputs Q-values for each agent
   - Combines them through VDNBase

3. **VDNAlgorithm**: Training logic for VDN
   - Handles replay buffer sampling
   - Computes target Q-values
   - Updates networks

Sources: [openrl/modules/networks/utils/vdn.py:5-10](), [openrl/modules/networks/vdn_network.py:32-212](), [openrl/algorithms/vdn.py:30-261]()

## Training Multi-Agent Systems

Training multi-agent systems in OpenRL follows a similar pattern to single-agent training but with specific components designed for multi-agent scenarios.

### Setup and Configuration

```mermaid
flowchart TB
    subgraph "Multi-Agent Training Setup"
        id1["Environment Creation"] --> id2["Network Initialization"]
        id2 --> id3["Agent Creation"]
        id3 --> id4["Training Configuration"]
        id4 --> id5["Training Execution"]
    end
    
    subgraph "Key Configuration Parameters"
        id6["num_agents: Number of agents"]
        id7["episode_length: Maximum episode length"]
        id8["hidden_size: Network hidden layer size"]
        id9["target_update_frequency: Target network update interval"]
    end
    
    id6 --> id4
    id7 --> id4
    id8 --> id2
    id9 --> id5
```

Sources: [examples/mpe/train_vdn.py](), [examples/mpe/mpe_vdn.yaml](), [openrl/runners/common/vdn_agent.py]()

### Example Training Workflow

The following example demonstrates how to train agents in the "simple_spread" MPE environment using VDN:

1. Create environment:
   ```python
   env = make(
       "simple_spread",
       env_num=100,  # Number of parallel environments
       asynchronous=True,  # Run environments in parallel
   )
   env = MATWrapper(env)  # Apply multi-agent wrapper
   ```

2. Initialize neural network:
   ```python
   cfg_parser = create_config_parser()
   cfg = cfg_parser.parse_args()
   net = VDNNet(env, cfg=cfg, device="cuda")
   ```

3. Create agent and train:
   ```python
   agent = VDNAgent(net, use_wandb=True)
   agent.train(total_time_steps=5000000)
   agent.save("./vdn_agent/")
   ```

4. Evaluate trained agent:
   ```python
   env = make("simple_spread", env_num=9, asynchronous=False)
   env = MATWrapper(env)
   agent.load("./vdn_agent/")
   agent.set_env(env)
   
   obs, info = env.reset(seed=0)
   done = False
   while not np.any(done):
       action, _ = agent.act(obs, deterministic=True)
       obs, r, done, info = env.step(action)
   ```

Sources: [examples/mpe/train_vdn.py:12-58]()

## Self-Play and Opponent Modeling

OpenRL provides wrappers for self-play training and opponent modeling in multi-agent environments.

```mermaid
flowchart TD
    subgraph "Opponent Wrapper Hierarchy"
        id1["BaseMultiPlayerWrapper"] --> id2["RandomOpponentWrapper"]
        id1 --> id3["Other Opponent Wrappers..."]
    end
    
    subgraph "BaseMultiPlayerWrapper Methods"
        id4["get_opponent_action (abstract)"] 
        id5["reset: Reset environment & select players"]
        id6["step: Handle action flow between agents"]
    end
    
    id4 --> id1
    id5 --> id1
    id6 --> id1
    
    subgraph "Random Opponent Implementation"
        id7["get_opponent_action: Sample random actions"]
    end
    
    id7 --> id2
```

Sources: [openrl/selfplay/wrappers/base_multiplayer_wrapper.py](), [openrl/selfplay/wrappers/random_opponent_wrapper.py]()

### Random Opponents

The `RandomOpponentWrapper` provides a simple baseline where opponent agents select random actions:

```python
# Using RandomOpponentWrapper in a custom environment
env = make(
    "RockPaperScissors",
    env_num=10,
    opponent_wrappers=[RandomOpponentWrapper],  # Specify opponent wrapper
)
```

The `get_opponent_action` method samples random actions from the action space:

```python
def get_opponent_action(self, player_name, observation, reward, termination, truncation, info):
    action_space = self.env.action_space(player_name)
    action = action_space.sample()  # Sample random action
    return action
```

Sources: [examples/custom_env/pettingzoo_env.py:20-35](), [openrl/selfplay/wrappers/random_opponent_wrapper.py:27-44]()

## Custom Multi-Agent Environment Example

The `RockPaperScissors` environment demonstrates how to create a custom multi-agent environment compatible with OpenRL.

```mermaid
flowchart TD
    subgraph "RockPaperScissors Environment"
        id1["Initialize Environment"]
        id2["Reset Environment"] 
        id3["Step Function"]
        id4["Reward Calculation"]
        
        id1 --> id2
        id2 --> id3
        id3 --> id4
        id4 --> id3
    end
    
    subgraph "Key Components"
        id5["agents: List of agent names"]
        id6["state: Current agent moves"]
        id7["observations: Agent observations"]
        id8["REWARD_MAP: (action1, action2) to rewards mapping"]
    end
    
    id5 --> id1
    id6 --> id3
    id7 --> id3
    id8 --> id4
    
    subgraph "Actions"
        id9["ROCK = 0"]
        id10["PAPER = 1"]
        id11["SCISSORS = 2"]
    end
    
    id9 --> id8
    id10 --> id8
    id11 --> id8
```

Sources: [examples/custom_env/rock_paper_scissors.py]()

### Training with Custom Environment

Here's the workflow for training with a custom multi-agent environment:

1. Implement a multi-agent environment using the PettingZoo API
2. Register the environment with OpenRL
3. Create the environment with desired wrappers
4. Initialize network and agent
5. Train the agent

```python
# Register environment
register("RockPaperScissors", RockPaperScissors)

# Create environment with random opponents
env = make(
    "RockPaperScissors",
    env_num=10,
    opponent_wrappers=[RandomOpponentWrapper],
)

# Initialize and train an agent using this environment
train_and_test(env)
```

Sources: [examples/custom_env/pettingzoo_env.py]()

## Summary

OpenRL provides a comprehensive framework for multi-agent reinforcement learning with:

1. Support for various multi-agent environments (PettingZoo, MPE, custom)
2. Implementation of the VDN algorithm for cooperative tasks
3. Flexible opponent modeling through wrappers
4. Vectorized environment support for parallel training

When implementing multi-agent training, the key components to configure are:
- Environment type and parameters
- Number of agents
- Neural network architecture
- Training algorithm and hyperparameters

For cooperative tasks, the VDN algorithm provides an effective approach by decomposing a joint Q-value into individual agent components while maintaining centralized training.

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [openrl/supports/opengpu/gpu_info.py](openrl/supports/opengpu/gpu_info.py)
- [openrl/supports/opengpu/manager.py](openrl/supports/opengpu/manager.py)
- [openrl/utils/logger.py](openrl/utils/logger.py)
- [tests/test_supports/test_opendata/test_opendata.py](tests/test_supports/test_opendata/test_opendata.py)
- [tests/test_supports/test_opengpu/test_gpuinfo.py](tests/test_supports/test_opengpu/test_gpuinfo.py)
- [tests/test_supports/test_opengpu/test_manager.py](tests/test_supports/test_opengpu/test_manager.py)

</details>



## Purpose and Scope

This document covers advanced features and optimization techniques in the OpenRL framework, focusing on GPU resource management and logging/visualization tools. These components are crucial for efficient training of reinforcement learning models, especially in large-scale or distributed environments.

For basic usage and core features, see [Overview](#1). For environment and agent configurations, refer to [Environment System](#2) and [Agents and Algorithms](#3) respectively.

## 8.1 GPU Management

OpenRL provides a flexible GPU management system that allows efficient allocation and utilization of GPU resources during training. This system automatically detects available GPUs, monitors their usage, and assigns them to different components based on configuration.

### 8.1.1 GPU Detection and Information

OpenRL uses the `GPUInfo` class to collect and represent information about available GPUs:

```mermaid
flowchart TD
    U["User Code"] --> A["LocalGPUManager"]
    A --> B["get_local_GPU_info()"]
    B --> C["Detect available GPUs"]
    C -->|"For each GPU"| D["GPUInfo"]
    D --> E["GPU ID"]
    D --> F["Memory Total"]
    D --> G["Memory Used"]
    D --> H["Memory Free"]
    D --> I["Product Name"]
    J["os.environ['CUDA_VISIBLE_DEVICES']"] -.->|"Optional filter"| C
    K["Sort GPUs by<br>available memory"] --> L["Return GPU List"]
```

The system detects available GPUs using the `gpustat` tool, collects information about each device, and sorts them by available memory to prioritize GPUs with more resources.

Sources: [openrl/supports/opengpu/gpu_info.py:30-63](), [openrl/supports/opengpu/gpu_info.py:66-137]()

### 8.1.2 GPU Allocation Strategies

OpenRL supports different strategies for allocating GPUs to learners and workers:

```mermaid
flowchart TD
    A["LocalGPUManager"] --> B{gpu_usage_type}
    B -->|"auto"| C["Distribute GPUs<br>across learners/workers"]
    B -->|"single"| D["Assign all to first GPU"]
    C --> E["get_learner_gpu(learner_id)"]
    D --> E
    C --> F["get_worker_gpu(worker_id)"]
    D --> F
    G["disable_cuda=True"] -.->|"Override"| H["Return None<br>(Use CPU)"]
    E --> I["Return GPU ID"]
    F --> I
    E -.->|"If no GPU"| H
    F -.->|"If no GPU"| H
```

The `LocalGPUManager` provides methods to obtain GPU assignments for learners and workers based on the configured strategy:

- **auto**: Distributes GPUs across learners and workers for parallel processing
- **single**: Assigns all components to the first available GPU

Sources: [openrl/supports/opengpu/manager.py:110-192]()

### 8.1.3 Configuration Example

To configure GPU usage in OpenRL, you can set the following parameters in your training configuration:

```python
parser.add_argument("--disable_cuda", action="store_true", help="Disable CUDA")
parser.add_argument(
    "--gpu_usage_type", 
    type=str, 
    default="auto",
    choices=["auto", "single"], 
    help="GPU usage strategy"
)
parser.add_argument("--learner_num", type=int, default=1, help="Number of learners")
```

When `disable_cuda` is set to True, the system will fall back to CPU-only computation regardless of GPU availability.

Sources: [openrl/supports/opengpu/manager.py:111-134]()

## 8.2 Logging and Visualization

OpenRL provides a comprehensive logging system that supports multiple backends for tracking experiment progress, visualizing results, and debugging.

### 8.2.1 Logger Architecture

The `Logger` class integrates with different logging backends and provides a unified interface for logging training information:

```mermaid
flowchart TD
    A["Agent Training"] --> B["Logger"]
    B --> C["_init()"]
    C --> D["Setup log directories"]
    C --> E{Backend Selection}
    E -->|"use_wandb=True"| F["wandb.init()"]
    E -->|"use_tensorboard=True"| G["SummaryWriter()"]
    B --> H["log_info(infos, step)"]
    H --> I["Format metrics"]
    I -->|"If enabled"| J["wandb.log()"]
    I -->|"If enabled"| K["writter.add_scalars()"]
    I -->|"If log_to_terminal"| L["logging.info()"]
    B --> M["log_learner_info(learner_id, infos, step)"]
```

The logger is initialized with the experiment configuration and provides methods to log metrics and information during training.

Sources: [openrl/utils/logger.py:31-65](), [openrl/utils/logger.py:66-156]()

### 8.2.2 Logging Backends

OpenRL supports the following logging backends:

| Backend | Description | Configuration Parameter |
|---------|-------------|-------------------------|
| File Logging | Writes logs to a text file | Enabled by default when `log_path` is provided |
| Terminal Output | Displays logs in the console | Controlled by `log_to_terminal` |
| Weights & Biases | Integrates with wandb for experiment tracking | `use_wandb=True` |
| TensorBoard | Integrates with TensorBoard for visualization | `use_tensorboard=True` |

Each backend can be configured independently, allowing for flexible logging setups.

Sources: [openrl/utils/logger.py:46-47](), [openrl/utils/logger.py:66-156]()

### 8.2.3 Logging Methods

The logger provides several methods for logging different types of information:

```mermaid
flowchart TD
    A["Logger"] --> B["info(msg)"]
    A --> C["log_info(infos, step)"]
    A --> D["log_learner_info(learner_id, infos, step)"]
    C --> E["General metrics"]
    D --> F["Learner-specific metrics"]
    E --> G["Format: key: value"]
    F --> H["Format: Learner_{id}/key: value"]
```

- `info(msg)`: Logs a simple message
- `log_info(infos, step)`: Logs a dictionary of metrics with a step counter
- `log_learner_info(learner_id, infos, step)`: Logs metrics specific to a learner

Sources: [openrl/utils/logger.py:163-207]()

### 8.2.4 Configuration Example

To configure logging in OpenRL, you can initialize the `Logger` with parameters like:

```python
logger = Logger(
    cfg=config,
    project_name="openrl",
    scenario_name="cartpole",
    wandb_entity="your_entity",
    exp_name="experiment_1",
    log_path="./logs",
    use_wandb=True,
    use_tensorboard=False,
    log_level=logging.INFO,
    log_to_terminal=True
)
```

This creates a logger that outputs to both terminal and Weights & Biases, with an INFO log level.

Sources: [openrl/utils/logger.py:32-44]()

## 8.3 Advanced Data Handling

OpenRL includes a data handling system (`opendata`) that provides utilities for loading and managing datasets for training and evaluation.

### 8.3.1 Data Path Management

The `data_abs_path` function handles different data source prefixes:

```python
# Local path
data_path = data_abs_path("./data")

# Server data path with custom fallback
data_path = data_abs_path("data_server://dataset", fallback_dir="/tmp")
```

This allows for flexible data source configuration across different environments.

Sources: [openrl/supports/opendata/utils/opendata_utils.py]() (referenced in [tests/test_supports/test_opendata/test_opendata.py:29-42]())

### 8.3.2 Dataset Loading

The `load_dataset` function provides a standardized interface for loading datasets:

```python
# Load training data
train_data = load_dataset("path/to/dataset", "train")

# Load validation data
val_data = load_dataset("path/to/dataset", "validation")
```

Sources: [openrl/supports/opendata/utils/opendata_utils.py]() (referenced in [tests/test_supports/test_opendata/test_opendata.py:45-58]())

## 8.4 Runtime Optimization Tips

### 8.4.1 GPU Memory Management

When training large models, consider the following optimization strategies:

1. Use the `auto` GPU usage type for multi-GPU systems to distribute the workload
2. Monitor GPU memory usage with the `log_info` method to detect memory leaks
3. For very large models, consider gradient accumulation to reduce memory requirements

### 8.4.2 Distributed Training

For large-scale experiments, OpenRL supports distributed training with multiple workers:

1. Configure the `learner_num` parameter based on available GPU resources
2. Use asynchronous environment vectorization for improved throughput
3. Monitor learner-specific metrics using `log_learner_info`

## Summary

This page covered the advanced features of OpenRL that are essential for optimizing performance and monitoring training:

1. **GPU Management**: Efficient detection and allocation of GPU resources for training
2. **Logging and Visualization**: Comprehensive logging system with multiple backend support
3. **Data Handling**: Utilities for managing and loading datasets
4. **Optimization Tips**: Strategies for improving training performance

For details on implementing custom components or extending these systems, see [Development and Testing](#9).

---

# Page: GPU Management

# GPU Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/supports/opengpu/gpu_info.py](openrl/supports/opengpu/gpu_info.py)
- [openrl/supports/opengpu/manager.py](openrl/supports/opengpu/manager.py)
- [tests/test_supports/test_opendata/test_opendata.py](tests/test_supports/test_opendata/test_opendata.py)
- [tests/test_supports/test_opengpu/test_gpuinfo.py](tests/test_supports/test_opengpu/test_gpuinfo.py)
- [tests/test_supports/test_opengpu/test_manager.py](tests/test_supports/test_opengpu/test_manager.py)

</details>



## Purpose and Scope

This document describes how OpenRL manages GPU resources for reinforcement learning training. It covers the GPU detection, allocation strategies, and configuration options available to optimize GPU usage during training. For information about logging and visualization of GPU metrics, see [Logging and Visualization](#8.2).

## Overview of GPU Management in OpenRL

OpenRL provides a GPU management system through the `opengpu` module, which handles GPU resource detection, allocation, and monitoring. This system allows users to efficiently utilize available GPU resources for training reinforcement learning agents across various hardware configurations.

```mermaid
flowchart TD
    A["User Code"] --> B["LocalGPUManager"]
    B --> C["get_local_GPU_info()"]
    C --> D["gpustat command"]
    D --> E["GPU Information"]
    E --> F["Sorted GPUInfo objects"]
    
    B --> G["GPU Allocation Methods"]
    G --> H["get_gpu()"]
    G --> I["get_learner_gpu(learner_id)"]
    G --> J["get_learner_gpus()"]
    G --> K["get_worker_gpu(worker_id)"]
    
    L["Configuration Options"] --> B
    L --> L1["disable_cuda"]
    L --> L2["gpu_usage_type"]
    L --> L3["learner_num"]
```

Sources: [openrl/supports/opengpu/manager.py:110-192](openrl/supports/opengpu/manager.py:110-192), [openrl/supports/opengpu/gpu_info.py:66-137](openrl/supports/opengpu/gpu_info.py:66-137)

## GPU Information Collection

OpenRL uses the `gpustat` tool to gather information about available GPUs on the local system. This information includes:

- GPU ID
- Product name
- Total memory
- Used memory
- Free memory

The system respects the `CUDA_VISIBLE_DEVICES` environment variable, allowing users to specify which GPUs should be available to the training process.

```mermaid
flowchart TD
    A["get_local_GPU_info()"] --> B{"Check if gpustat exists"}
    B -->|Yes| C["Run gpustat --json"]
    B -->|No| D["Return empty list"]
    
    C --> E{"Check CUDA_VISIBLE_DEVICES"}
    E -->|Set| F["Filter GPUs based on environment variable"]
    E -->|Not Set| G["Use all available GPUs"]
    
    F --> H["Create GPUInfo objects"]
    G --> H
    
    H --> I["Sort GPUs by available memory (descending)"]
    I --> J["Return sorted GPU list"]
```

Sources: [openrl/supports/opengpu/gpu_info.py:66-137](openrl/supports/opengpu/gpu_info.py:66-137)

## GPU Management Classes

### GPUInfo Class

The `GPUInfo` class represents information about a single GPU device:

| Attribute | Description |
|-----------|-------------|
| `gpu_id` | The logical GPU ID (may differ from real ID if CUDA_VISIBLE_DEVICES is set) |
| `real_id` | The actual GPU ID in the system |
| `product_name` | The name of the GPU model |
| `memory_total` | Total GPU memory in GB |
| `memory_used` | Used GPU memory in GB |
| `memory_free` | Free GPU memory in GB |

Sources: [openrl/supports/opengpu/gpu_info.py:30-64](openrl/supports/opengpu/gpu_info.py:30-64)

### LocalGPUManager Class

The `LocalGPUManager` class is responsible for managing local GPU resources and allocating them to learners and workers:

```mermaid
classDiagram
    class LocalGPUManager {
        +__init__(args: argparse.Namespace)
        +get_gpu() -> int
        +get_learner_gpu(learner_id: int) -> Union[int, None]
        +get_learner_gpus() -> List[int]
        +get_worker_gpu(worker_id: int) -> int
        +log_info()
        -args: argparse.Namespace
        -gpus: List[GPUInfo]
        -learner_num: int
    }
    
    class GPUInfo {
        +gpu_id: int
        +real_id: int
        +product_name: str
        +memory_total: int
        +memory_used: int
        +memory_free: int
        +__str__()
        +__lt__(other)
    }
    
    LocalGPUManager --> GPUInfo: uses
```

Sources: [openrl/supports/opengpu/manager.py:110-200](openrl/supports/opengpu/manager.py:110-200), [openrl/supports/opengpu/gpu_info.py:30-64](openrl/supports/opengpu/gpu_info.py:30-64)

## GPU Allocation Strategies

OpenRL supports several GPU allocation strategies through the `gpu_usage_type` configuration parameter:

1. **Auto Mode** (`gpu_usage_type="auto"`): In this mode, the system automatically assigns GPUs to learners and workers based on availability. Different learners may be assigned to different GPUs.

2. **Single Mode** (`gpu_usage_type="single"`): All learners and workers use the same GPU (the first one).

The allocation strategy also respects the `disable_cuda` flag, which, when set to `True`, causes no GPU to be used (CPU-only mode).

```mermaid
flowchart TD
    A["LocalGPUManager.get_learner_gpu(learner_id)"] --> B{"disable_cuda or no GPUs?"}
    B -->|Yes| C["Return None (use CPU)"]
    B -->|No| D{"Check gpu_usage_type"}
    
    D -->|"auto"| E["Return GPU based on learner_id"]
    D -->|"single"| F["Return first GPU"]
    D -->|Other| G["Warning: Unknown type, return None"]
    
    H["LocalGPUManager.get_worker_gpu(worker_id)"] --> I{"disable_cuda or no GPUs?"}
    I -->|Yes| J["Return None (use CPU)"]
    I -->|No| K["worker_id += learner_num"]
    K --> L{"Check gpu_usage_type"}
    
    L -->|"auto"| M["Return GPU based on worker_id"]
    L -->|"single"| N["Return first GPU"]
    L -->|Other| O["Warning: Unknown type, return None"]
```

Sources: [openrl/supports/opengpu/manager.py:138-192](openrl/supports/opengpu/manager.py:138-192)

## Configuration Parameters

The GPU management system is configured through the following parameters, which are passed to the `LocalGPUManager` constructor as an `argparse.Namespace` object:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `disable_cuda` | Whether to disable CUDA and use CPU only | `False` |
| `gpu_usage_type` | GPU allocation strategy ("auto" or "single") | `"auto"` |
| `learner_num` | Number of learners | `0` |

Examples of configuration:

```python
# Example 1: Use all available GPUs automatically
args = argparse.Namespace(
    disable_cuda=False,
    gpu_usage_type="auto",
    learner_num=2
)

# Example 2: Use a single GPU for all processes
args = argparse.Namespace(
    disable_cuda=False,
    gpu_usage_type="single",
    learner_num=2
)

# Example 3: Disable CUDA and use CPU only
args = argparse.Namespace(
    disable_cuda=True,
    gpu_usage_type="auto",
    learner_num=2
)
```

Sources: [openrl/supports/opengpu/manager.py:111-115](openrl/supports/opengpu/manager.py:111-115), [tests/test_supports/test_opengpu/test_manager.py:42-63](tests/test_supports/test_opengpu/test_manager.py:42-63)

## GPU Management Workflow

The following diagram illustrates the typical workflow for GPU management in OpenRL:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Agent as "Agent"
    participant LGPM as "LocalGPUManager"
    participant GI as "get_local_GPU_info()"
    
    User->>Agent: Create Agent(args)
    Agent->>LGPM: Create LocalGPUManager(args)
    LGPM->>GI: Fetch GPU information
    GI-->>LGPM: Return sorted list of GPUs
    
    Note over LGPM: Store GPU information
    
    Agent->>LGPM: get_learner_gpu(learner_id)
    LGPM-->>Agent: Return appropriate GPU ID
    
    User->>Agent: train()
    
    Agent->>LGPM: get_worker_gpu(worker_id)
    LGPM-->>Agent: Return appropriate GPU ID
    
    Note over Agent: Train with allocated GPUs
```

Sources: [openrl/supports/opengpu/manager.py:110-200](openrl/supports/opengpu/manager.py:110-200), [tests/test_supports/test_opengpu/test_manager.py:66-79](tests/test_supports/test_opengpu/test_manager.py:66-79)

## Integration with Training Infrastructure

GPU management in OpenRL is integrated with the training infrastructure to ensure efficient resource utilization. The `LocalGPUManager` is typically created during agent initialization and is used to determine which GPU(s) should be used for various components of the training process.

```mermaid
flowchart TD
    A["User Code"] --> B["Agent Initialization"]
    B --> C["LocalGPUManager Creation"]
    C --> D["GPU Information Collection"]
    
    B --> E["Neural Network Creation"]
    E --> F{"Use GPU?"}
    F -->|Yes| G["Allocate Network to GPU"]
    F -->|No| H["Use CPU"]
    
    B --> I["Worker Creation"]
    I --> J["get_worker_gpu()"]
    J --> K["Worker GPU Assignment"]
    
    B --> L["Learner Creation"]
    L --> M["get_learner_gpu()"]
    M --> N["Learner GPU Assignment"]
```

Sources: [openrl/supports/opengpu/manager.py:126-192](openrl/supports/opengpu/manager.py:126-192)

## Best Practices and Considerations

When configuring GPU usage in OpenRL, consider the following best practices:

1. **Resource Allocation**: Choose the appropriate `gpu_usage_type` based on your hardware setup and training requirements. Use "auto" for multi-GPU systems to take advantage of all available resources, or "single" for single-GPU systems or when you want to control which GPU is used.

2. **Memory Requirements**: Be mindful of memory requirements when training multiple agents on the same GPU. The `GPUInfo` class provides memory usage information that can help determine whether a GPU has sufficient resources.

3. **Environment Variable**: You can use the `CUDA_VISIBLE_DEVICES` environment variable to control which GPUs are visible to OpenRL.

4. **Logging**: Use the `log_info()` method to log GPU information for debugging and monitoring purposes.

Sources: [openrl/supports/opengpu/manager.py:194-199](openrl/supports/opengpu/manager.py:194-199), [openrl/supports/opengpu/gpu_info.py:95-102](openrl/supports/opengpu/gpu_info.py:95-102)

---

# Page: Logging and Visualization

# Logging and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [examples/cartpole/callbacks.yaml](examples/cartpole/callbacks.yaml)
- [openrl/runners/common/rl_agent.py](openrl/runners/common/rl_agent.py)
- [openrl/utils/callbacks/__init__.py](openrl/utils/callbacks/__init__.py)
- [openrl/utils/callbacks/callbacks.py](openrl/utils/callbacks/callbacks.py)
- [openrl/utils/callbacks/callbacks_factory.py](openrl/utils/callbacks/callbacks_factory.py)
- [openrl/utils/callbacks/eval_callback.py](openrl/utils/callbacks/eval_callback.py)
- [openrl/utils/callbacks/processbar_callback.py](openrl/utils/callbacks/processbar_callback.py)
- [openrl/utils/callbacks/stop_callback.py](openrl/utils/callbacks/stop_callback.py)
- [openrl/utils/logger.py](openrl/utils/logger.py)

</details>



This document provides a comprehensive overview of the logging and visualization system in OpenRL. It covers how to configure logging outputs, monitor training progress, and visualize results using different backends. The document also details the callback system that enables customization of training loops with various monitoring and visualization capabilities.

## 1. Overview of Logging and Visualization in OpenRL

OpenRL provides a flexible logging and visualization system that allows users to track training progress, evaluate agent performance, and visualize results. The system consists of two main components:

1. **Logger System**: Handles the recording and output of training metrics and information
2. **Callback System**: Provides hooks into the training process for monitoring, evaluation, and visualization

```mermaid
flowchart TD
    subgraph "OpenRL Logging & Visualization System"
        Logger["Logger Class"] --> LogBackends
        LogBackends --> WandbLog["Weights & Biases"]
        LogBackends --> TensorboardLog["TensorBoard"]
        LogBackends --> FileLog["File Logging"]
        
        Callbacks["Callback System"] --> CallbackTypes
        CallbackTypes --> Monitoring["Monitoring Callbacks"]
        CallbackTypes --> Evaluation["Evaluation Callbacks"]
        CallbackTypes --> Visualization["Visualization Callbacks"]
        CallbackTypes --> Control["Training Control Callbacks"]
        
        Logger -.-> Callbacks
    end
```

Sources: [openrl/utils/logger.py:31-207](), [openrl/utils/callbacks/callbacks.py:14-310](), [openrl/utils/callbacks/callbacks_factory.py:1-67]()

## 2. Logger System

The Logger system in OpenRL is responsible for recording and outputting training metrics and information. It supports multiple backends, including Weights & Biases, TensorBoard, and file-based logging.

### 2.1 Logger Architecture

The core of the logging system is the `Logger` class which provides methods for logging information during training.

```mermaid
classDiagram
    class Logger {
        +use_wandb: bool
        +use_tensorboard: bool
        +log_level: int
        +log_path: str
        +project_name: str
        +scenario_name: str
        +exp_name: str
        +init()
        +info(msg: str)
        +log_info(infos: Dict, step: int)
        +log_learner_info(learner_id: int, infos: Dict, step: int)
        +close()
    }

    class LogInfo {
        +metrics: Dict
        +step: int
    }
    
    Logger --> LogInfo : logs
```

Sources: [openrl/utils/logger.py:31-166]()

### 2.2 Logger Configuration

The Logger can be configured through various parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `use_wandb` | Enable logging to Weights & Biases | `False` |
| `use_tensorboard` | Enable logging to TensorBoard | `False` |
| `log_level` | Logging level (DEBUG, INFO, etc.) | `logging.DEBUG` |
| `log_path` | Path to save log files | `None` |
| `project_name` | Project name for wandb | `"openrl"` |
| `scenario_name` | Scenario name for wandb | `"openrl"` |
| `wandb_entity` | Organization entity for wandb | `"openrl"` |
| `exp_name` | Experiment name | From config |
| `log_to_terminal` | Whether to log to terminal | `True` |

The logger is automatically initialized when an agent is created, using the agent's configuration.

Sources: [openrl/utils/logger.py:32-64](), [openrl/runners/common/rl_agent.py:44-98]()

### 2.3 Logging Methods

The Logger provides several methods for logging information:

- `info(msg)`: Log a message at INFO level
- `log_info(infos, step)`: Log a dictionary of metrics at a specific timestep
- `log_learner_info(learner_id, infos, step)`: Log metrics for a specific learner

Example usage in an agent:

```python
# Inside an agent's train method
self.logger.log_info({"reward": mean_reward, "loss": mean_loss}, step=timestep)
```

Sources: [openrl/utils/logger.py:166-207]()

## 3. Callback System

The callback system in OpenRL provides hooks into the training process, enabling monitoring, evaluation, and customization of the training loop. Callbacks are called at various stages during training, such as at the start/end of training, at each timestep, or at specific intervals.

### 3.1 Callback Architecture

OpenRL implements a hierarchical callback system with base classes that can be extended for custom callbacks.

```mermaid
classDiagram
    class BaseCallback {
        +agent: BaseAgent
        +training_env
        +n_calls: int
        +num_time_steps: int
        +verbose: int
        +init_callback(agent)
        +on_training_start(locals_, globals_)
        +on_step(): bool
        +on_training_end()
    }
    
    class EventCallback {
        +callback: BaseCallback
        +_on_event(): bool
    }
    
    class CallbackList {
        +callbacks: List[BaseCallback]
        +stop_logic: str
    }
    
    class ConvertCallback {
        +callback: Callable
    }
    
    BaseCallback <|-- EventCallback
    BaseCallback <|-- CallbackList
    BaseCallback <|-- ConvertCallback
    
    class ProgressBarCallback {
        +pbar
    }
    
    class EvalCallback {
        +eval_env
        +n_eval_episodes: int
        +eval_freq: int
        +best_mean_reward: float
    }
    
    class CheckpointCallback {
        +save_freq: int
        +save_path: str
    }
    
    class StopCallback {
        <<interface>>
    }
    
    BaseCallback <|-- ProgressBarCallback
    EventCallback <|-- EvalCallback
    BaseCallback <|-- CheckpointCallback
    BaseCallback <|-- StopCallback
    
    StopCallback <|-- StopTrainingOnRewardThreshold
    StopCallback <|-- StopTrainingOnMaxEpisodes
    StopCallback <|-- StopTrainingOnNoModelImprovement
```

Sources: [openrl/utils/callbacks/callbacks.py:14-310](), [openrl/utils/callbacks/eval_callback.py:53-284](), [openrl/utils/callbacks/stop_callback.py:23-153](), [openrl/utils/callbacks/processbar_callback.py:35-66]()

### 3.2 Callback Lifecycle

The callback system integrates with the agent's training loop:

```mermaid
sequenceDiagram
    participant Agent
    participant Callback
    participant Environment

    Agent->>Callback: init_callback(agent)
    Agent->>Callback: on_training_start(locals, globals)
    
    loop For each step in training
        Agent->>Environment: step(action)
        Environment-->>Agent: observation, reward, done, info
        Agent->>Callback: on_step()
        alt if callback returns False
            Callback-->>Agent: Stop training
        end
    end
    
    Agent->>Callback: on_training_end()
```

Sources: [openrl/utils/callbacks/callbacks.py:14-310](), [openrl/runners/common/rl_agent.py:106-164]()

### 3.3 Available Callbacks

OpenRL provides several built-in callbacks:

#### 3.3.1 Monitoring and Visualization Callbacks

| Callback | Description |
|----------|-------------|
| `ProgressBarCallback` | Displays a progress bar using tqdm and rich |
| `EvalCallback` | Evaluates the agent periodically during training |

#### 3.3.2 Utility Callbacks

| Callback | Description |
|----------|-------------|
| `CheckpointCallback` | Saves the agent at regular intervals |
| `EveryNTimesteps` | Triggers callbacks every N timesteps |
| `CallbackList` | Combines multiple callbacks |

#### 3.3.3 Training Control Callbacks

| Callback | Description |
|----------|-------------|
| `StopTrainingOnRewardThreshold` | Stops training when a reward threshold is reached |
| `StopTrainingOnMaxEpisodes` | Stops training after a maximum number of episodes |
| `StopTrainingOnNoModelImprovement` | Stops when no improvement is observed after N evaluations |

Sources: [openrl/utils/callbacks/callbacks_factory.py:14-23](), [openrl/utils/callbacks/stop_callback.py:23-153](), [openrl/utils/callbacks/eval_callback.py:53-284](), [openrl/utils/callbacks/processbar_callback.py:35-66]()

### 3.4 Callback Factory

The `CallbackFactory` is a utility for creating and registering callbacks. It provides methods to create callbacks from configuration dictionaries.

```mermaid
flowchart LR
    Config["Callback Config"] --> CallbackFactory["CallbackFactory.get_callbacks()"]
    CallbackFactory --> CallbackList["CallbackList"]
    
    subgraph "Available Callbacks"
        cb1["CheckpointCallback"]
        cb2["EvalCallback"]
        cb3["StopTrainingOnRewardThreshold"]
        cb4["ProgressBarCallback"]
        cb5["Other Callbacks..."]
    end
    
    CallbackFactory -.-> cb1
    CallbackFactory -.-> cb2
    CallbackFactory -.-> cb3
    CallbackFactory -.-> cb4
    CallbackFactory -.-> cb5
```

Sources: [openrl/utils/callbacks/callbacks_factory.py:26-67]()

## 4. Configuring Callbacks

Callbacks can be configured using YAML files, which are then passed to the agent during training.

### 4.1 Callback Configuration Example

The following example shows how to configure callbacks in a YAML file:

```yaml
callbacks:
  - id: "ProgressBarCallback"
  - id: "StopTrainingOnMaxEpisodes"
    args: {
      "max_episodes": 25,
      "verbose": 1,
    }
  - id: "CheckpointCallback"
    args: {
        "save_freq": 500,
        "save_path": "./results/checkpoints/",
        "name_prefix": "ppo",
        "save_replay_buffer": True,
         "verbose": 2,
    }
  - id: "EvalCallback"
    args: {
      "eval_env": { "id": "CartPole-v1","env_num": 5 },
      "n_eval_episodes": 5,
      "eval_freq": 500,
      "log_path": "./results/eval_log_path",
      "best_model_save_path": "./results/best_model/",
      "deterministic": True,
      "render": False,
      "asynchronous": True,
      "stop_logic": "OR",
      "callbacks_on_new_best": [
        {
          id: "StopTrainingOnRewardThreshold",
          args: {
            "reward_threshold": 500,
            "verbose": 1,
          }
        } ],
    }
```

This configuration:
1. Shows a progress bar during training
2. Stops training after 25 episodes
3. Saves checkpoints every 500 timesteps
4. Evaluates the agent every 500 timesteps, and stops training if the reward exceeds 500

Sources: [examples/cartpole/callbacks.yaml:1-65]()

### 4.2 Integrating Callbacks in Training

Callbacks are integrated into the agent's training method. The agent sets up the callbacks and calls them at appropriate points during training.

```mermaid
flowchart TD
    subgraph "Agent.train() Method"
        setup["_setup_train()"] --> init["Initialize Callbacks"]
        init --> trainLoop["Training Loop"]
        trainLoop --> onStep["call callback.on_step()"]
        onStep --> decision{"Continue Training?"}
        decision -->|Yes| trainLoop
        decision -->|No| end["End Training"]
    end
    
    subgraph "Callback Processing"
        onStep --> processCallbacks["Process Multiple Callbacks"]
        processCallbacks --> logResults["Log Results"]
        logResults --> visualize["Generate Visualizations"]
    end
```

Sources: [openrl/runners/common/rl_agent.py:106-136]()

## 5. Integration with External Tools

OpenRL supports integration with popular visualization and experiment tracking tools.

### 5.1 Weights & Biases Integration

The Logger class integrates with Weights & Biases (wandb) for experiment tracking and visualization:

1. Enable wandb by setting `use_wandb=True` in the agent configuration or when creating the agent
2. Set the wandb project name, entity, and experiment name in the configuration
3. Training metrics will be automatically logged to wandb

```python
# Example agent initialization with wandb enabled
agent = PPOAgent(
    env="CartPole-v1",
    use_wandb=True,
    project_name="my_project",
    wandb_entity="my_username"
)
```

Sources: [openrl/utils/logger.py:132-147]()

### 5.2 TensorBoard Integration

For TensorBoard integration:

1. Enable TensorBoard by setting `use_tensorboard=True` and `use_wandb=False`
2. Provide a `log_path` for the TensorBoard logs
3. Metrics will be logged to TensorBoard during training

The TensorBoard logs can be viewed using:

```bash
tensorboard --logdir=<log_path>
```

Sources: [openrl/utils/logger.py:148-154]()

## 6. Evaluation and Visualization

The `EvalCallback` is a key component for evaluation and visualization in OpenRL. It periodically evaluates the agent and logs metrics.

### 6.1 EvalCallback Features

- Evaluates the agent every `eval_freq` timesteps
- Runs `n_eval_episodes` episodes for evaluation
- Logs evaluation metrics including:
  - Episode rewards (mean and std)
  - Episode lengths (mean and std)
  - Success rate (if applicable)
- Saves the best model based on mean reward
- Supports early stopping based on reward threshold or lack of improvement

```mermaid
flowchart TD
    EvalCallback["EvalCallback"] --> Evaluate["Evaluate Agent"]
    Evaluate --> LogMetrics["Log Metrics"]
    LogMetrics --> CheckBest["Check for Best Model"]
    CheckBest -->|New Best| SaveModel["Save Best Model"]
    CheckBest --> EarlyStop["Check Early Stopping Conditions"]
    EarlyStop -->|Stop| EndTraining["End Training"]
    EarlyStop -->|Continue| Evaluate
    
    subgraph "Metrics Visualization"
        LogMetrics --> WandB["WandB Dashboard"]
        LogMetrics --> Tensorboard["TensorBoard"]
        LogMetrics --> Console["Console Output"]
    end
```

Sources: [openrl/utils/callbacks/eval_callback.py:53-284]()

## 7. Best Practices

### 7.1 Recommended Callback Combinations

For most training scenarios, these callback combinations are recommended:

1. **Basic Monitoring**:
   - `ProgressBarCallback`
   - `CheckpointCallback`

2. **Training with Evaluation**:
   - `ProgressBarCallback`
   - `EvalCallback`
   - `CheckpointCallback`

3. **Training with Early Stopping**:
   - `ProgressBarCallback`
   - `EvalCallback` with `callbacks_on_new_best` containing `StopTrainingOnRewardThreshold`

### 7.2 Logging Best Practices

1. Use wandb for comprehensive experiment tracking and visualization
2. Set appropriate `eval_freq` based on training length (typically 5-10% of total timesteps)
3. Save checkpoints regularly to resume training if needed
4. Use descriptive experiment names for better organization

Sources: [examples/cartpole/callbacks.yaml:1-65](), [openrl/utils/callbacks/eval_callback.py:53-284]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [Project.md](Project.md)
- [openrl/supports/opendata/utils/opendata_utils.py](openrl/supports/opendata/utils/opendata_utils.py)
- [tests/test_env/test_mpe_env.py](tests/test_env/test_mpe_env.py)
- [tests/test_examples/test_train_cartpole.py](tests/test_examples/test_train_cartpole.py)
- [tests/test_examples/test_train_mpe.py](tests/test_examples/test_train_mpe.py)

</details>



This document provides a comprehensive guide for developers who want to contribute to the OpenRL framework and test their changes. It covers the development workflow, testing infrastructure, and how to write effective tests for OpenRL components. For specific details about the testing framework implementation, see [Testing Framework](#9.1). For information about research projects built with OpenRL, see [Research Projects](#9.2).

## Development Workflow

### Setting Up Development Environment

To start developing with OpenRL, you need to set up a proper development environment:

```bash
# Clone the repository
git clone https://github.com/OpenRL-Lab/openrl.git
cd openrl

# Install in development mode with test dependencies
pip install -e .
pip install -e ".[test]"
```

### Contribution Process

The diagram below illustrates the standard contribution workflow for OpenRL:

```mermaid
flowchart TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Setup Dev Environment"]
    C --> D["Create Feature Branch"]
    D --> E["Make Code Changes"]
    E --> F["Write/Update Tests"]
    F --> G["Run Tests Locally"]
    G --> H{"Tests Pass?"}
    H -- "No" --> F
    H -- "Yes" --> I["Submit Pull Request"]
    I --> J["CI Pipeline Runs Tests"]
    J --> K{"CI Tests Pass?"}
    K -- "No" --> F
    K -- "Yes" --> L["Code Review"]
    L --> M{"Review Approved?"}
    M -- "No" --> E
    M -- "Yes" --> N["Merge to Main"]
```

Sources: [.github/workflows/unit_test.yml:1-43]()

### Issue Reporting

OpenRL provides structured templates for reporting issues:

1. **Bug Reports**: Use the bug report template to provide reproduction steps, error messages, and system information.
2. **Feature Requests**: Use the feature request template to describe and motivate new features.
3. **Documentation Issues**: Use the documentation template to report documentation problems.

Sources: [.github/ISSUE_TEMPLATE/bug_report.yml:1-62](), [.github/ISSUE_TEMPLATE/feature_request.yml:1-32](), [.github/ISSUE_TEMPLATE/documentation.yml:1-21]()

## Testing Framework

### Testing Directory Structure

OpenRL's test suite is organized hierarchically by component type:

```mermaid
flowchart TD
    A["tests/"] --> B["test_env/"]
    A --> C["test_examples/"]
    A --> D["Other Test Categories"]
    
    B --> B1["test_mpe_env.py"]
    B --> B2["Other Environment Tests"]
    
    C --> C1["test_train_cartpole.py"]
    C --> C2["test_train_mpe.py"]
    C --> C3["Other Training Tests"]
```

Sources: [tests/test_env/test_mpe_env.py:1-62](), [tests/test_examples/test_train_mpe.py:1-54](), [tests/test_examples/test_train_cartpole.py:1-59]()

### Test Execution

Tests are executed using pytest with various options:

```bash
# Run all tests
pytest tests

# Run specific test category
pytest tests/test_env/

# Run tests with specific marker
pytest tests -m unittest

# Run with coverage reporting
pytest tests --cov=openrl --cov-report=xml
```

### Continuous Integration

OpenRL uses GitHub Actions for continuous integration. The workflow is defined in the unit_test.yml file and runs automatically on pull requests.

```mermaid
flowchart TD
    A["Pull Request"] --> B["GitHub Actions Workflow"]
    B --> C["Setup Python Matrix"]
    C --> D["Python 3.8"]
    C --> E["Python 3.11"]
    
    D --> F["Install Dependencies"]
    E --> F
    
    F --> G["Run pytest"]
    G --> H["Generate Coverage Report"]
    H --> I["Upload to Codecov"]
    
    G --> J{"Tests Pass?"}
    J -- "No" --> K["PR Blocked"]
    J -- "Yes" --> L["PR Ready for Review"]
```

The CI workflow:
1. Runs on Python 3.8 and 3.11
2. Installs OpenRL with test dependencies
3. Executes tests with pytest
4. Generates and uploads coverage reports

Sources: [.github/workflows/unit_test.yml:1-43]()

## Writing Tests for OpenRL

### Test Structure and Markers

Tests in OpenRL use pytest markers for categorization. The most common marker is `@pytest.mark.unittest`:

```python
@pytest.mark.unittest
def test_mpe():
    # Test implementation
```

### Using Fixtures

Fixtures provide reusable test components and parameter configurations:

```mermaid
flowchart LR
    A["@pytest.fixture"] --> B["config"]
    B --> C["create_config_parser()"]
    C --> D["parse_args()"]
    
    E["test_function"] --> F["Takes fixture as parameter"]
    F --> B
    
    G["Configuration Parameters"] --> H["--episode_length"]
    G --> I["--use_recurrent_policy"]
    G --> J["--use_joint_action_loss"]
```

Sources: [tests/test_examples/test_train_mpe.py:15-25](), [tests/test_examples/test_train_cartpole.py:30-36]()

### Testing Environments

Environment tests typically follow this pattern:

```mermaid
flowchart TD
    A["test_mpe_env()"] --> B["make('simple_spread')"]
    B --> C["env.reset()"]
    C --> D["env.step()"]
    D --> E["Assert Environment Properties"]
    E --> F["env.close()"]
    
    G["Environment Properties"] --> H["env.agent_num"]
    G --> I["env.parallel_env_num"]
```

A typical environment test:
1. Creates an environment with `make()`
2. Resets the environment
3. Performs random actions
4. Verifies environment properties
5. Closes the environment

Sources: [tests/test_env/test_mpe_env.py:27-35]()

### Testing Agents and Training

Agent tests verify training and inference functionality:

```mermaid
flowchart TD
    A["test_train_cartpole()"] --> B["make('CartPole-v1')"]
    B --> C["Create PPONet"]
    C --> D["Create PPOAgent"]
    D --> E["agent.train()"]
    E --> F["env.reset()"]
    F --> G["agent.act()"]
    G --> H["env.step()"]
    H --> I["Calculate Reward"]
    I --> J["Assert Performance"]
```

A typical agent test:
1. Creates an environment
2. Initializes a network and agent
3. Trains for a small number of steps
4. Evaluates agent performance
5. Asserts performance meets a threshold

Sources: [tests/test_examples/test_train_cartpole.py:40-54](), [tests/test_examples/test_train_mpe.py:28-50]()

## Research Projects

OpenRL has been used in several research projects. For a detailed list, see [Research Projects](#9.2). Major projects include:

| Project | Description | Paper |
|---------|-------------|-------|
| MQE | Multi-agent Quadruped Environment for MARL | [MQE: Unleashing the Power of Interaction with Multi-agent Quadruped Environment](https://arxiv.org/abs/2403.16015) |
| LLMArena | Framework for evaluating LLM capabilities in dynamic multi-agent environments | [LLMArena: Assessing Capabilities of Large Language Models in Dynamic Multi-Agent Environments](https://arxiv.org/abs/2402.16499) |
| TiZero | RL agent for Google Research Football | [TiZero: Mastering Multi-Agent Football with Curriculum Learning and Self-Play](https://arxiv.org/abs/2302.07515) |
| DGPO | Framework for discovering multiple strategies | [DGPO: Discovering Multiple Strategies with Diversity-Guided Policy Optimization](https://arxiv.org/abs/2207.05631) |

Sources: [Project.md:1-43]()

## Best Practices for Development and Testing

1. **Write Tests First**: Consider writing tests before implementing new features to ensure they meet requirements.

2. **Keep Tests Fast**: Minimize training steps and environment interactions to keep test execution time short.

3. **Test Edge Cases**: Test error handling, boundary conditions, and invalid inputs.

4. **Use Appropriate Markers**: Use markers to categorize tests for selective execution.

5. **Maintain Test Independence**: Each test should be independent and not rely on state from other tests.

6. **Follow Test Naming Conventions**: Name tests with `test_` prefix followed by a descriptive name.

7. **Verify Main APIs**: Ensure core APIs like `make()`, `Agent.train()`, and `Agent.act()` are thoroughly tested.

8. **Use CI for Verification**: Rely on the CI pipeline to catch issues across different Python versions.

Sources: [tests/test_examples/test_train_cartpole.py:40-54](), [tests/test_env/test_mpe_env.py:27-35]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/unit_test.yml](.github/workflows/unit_test.yml)
- [openrl/supports/opendata/utils/opendata_utils.py](openrl/supports/opendata/utils/opendata_utils.py)
- [tests/test_env/test_mpe_env.py](tests/test_env/test_mpe_env.py)
- [tests/test_examples/test_train_cartpole.py](tests/test_examples/test_train_cartpole.py)
- [tests/test_examples/test_train_mpe.py](tests/test_examples/test_train_mpe.py)

</details>



This document describes the testing infrastructure used in OpenRL and provides guidance on writing tests for OpenRL components. The testing framework ensures the reliability and correctness of the codebase, facilitates continuous integration, and helps developers contribute with confidence.

## Overview

OpenRL uses pytest as its primary testing framework. Tests are organized in a structured directory hierarchy that mirrors the functionality being tested, with comprehensive test coverage across environments, agents, algorithms, and utilities.

```mermaid
graph TD
    subgraph "OpenRL Testing Framework"
        pytest["pytest"] --> testTypes["Test Types"]
        pytest --> testConfig["Test Configuration"]
        pytest --> cicd["CI/CD Integration"]
        
        testTypes --> unitTests["Unit Tests"]
        testTypes --> integrationTests["Integration Tests"]
        testTypes --> functionalTests["Functional Tests"]
        
        testConfig --> markers["Test Markers"]
        testConfig --> fixtures["Fixtures"]
        
        cicd --> githubActions["GitHub Actions"]
        githubActions --> coverage["Coverage Reporting"]
    end
```

Sources: [.github/workflows/unit_test.yml](), [tests/test_examples/test_train_mpe.py](), [tests/test_env/test_mpe_env.py]()

## Directory Structure

The tests are organized in a hierarchical structure that matches the components being tested, making it easy to locate and create tests for specific functionality.

```mermaid
graph TD
    root["tests/"] --> envTests["test_env/"]
    root --> exampleTests["test_examples/"]
    root --> otherComponents["Other component tests"]
    
    envTests --> mpeEnv["test_mpe_env.py"]
    envTests --> otherEnvs["Other environment tests"]
    
    exampleTests --> trainMPE["test_train_mpe.py"]
    exampleTests --> trainCartpole["test_train_cartpole.py"]
    exampleTests --> otherExamples["Other example tests"]
```

Sources: [tests/test_env/test_mpe_env.py](), [tests/test_examples/test_train_mpe.py](), [tests/test_examples/test_train_cartpole.py]()

## CI/CD Integration

OpenRL uses GitHub Actions for continuous integration, automatically running tests on pull requests to ensure code quality and prevent regressions.

```mermaid
flowchart TD
    pr["Pull Request Created"] --> workflow["GitHub Actions Workflow Triggered"]
    workflow --> setup["Setup Environment"]
    setup --> installDeps["Install Dependencies"]
    installDeps --> runTests["Run Unit Tests with pytest"]
    runTests --> coverage["Generate Coverage Report"]
    coverage --> uploadCoverage["Upload to Codecov"]
    coverage --> results{"Tests Pass?"}
    results -->|Yes| merge["Ready to Merge"]
    results -->|No| fix["Fix Issues"]
```

Sources: [.github/workflows/unit_test.yml]()

## Test Configuration

### Test Markers

OpenRL uses pytest markers to categorize tests and control their execution. The primary marker used is `unittest`, which identifies unit tests.

```python
@pytest.mark.unittest
def test_function():
    # Test implementation
```

Sources: [tests/test_env/test_mpe_env.py:27-28](), [tests/test_examples/test_train_cartpole.py:39-40]()

### Fixtures

Fixtures are used for setting up test preconditions and shared resources. They help reduce duplicate code and make tests more maintainable.

```python
@pytest.fixture(scope="module", params=["param1", "param2"])
def config(request):
    # Setup code
    return config_object
```

Sources: [tests/test_examples/test_train_mpe.py:15-25](), [tests/test_examples/test_train_cartpole.py:30-36]()

## Writing Tests for OpenRL Components

### Environment Tests

Tests for environments verify that the environment correctly implements the expected interface and behaviors.

```mermaid
graph TD
    envTest["Environment Test"] --> makeEnv["Create Environment\n(make function)"]
    makeEnv --> resetEnv["Reset Environment"]
    resetEnv --> verifyObs["Verify Observation Format"]
    verifyObs --> takeAction["Take Random Action"]
    takeAction --> verifyStep["Verify Step Results\n(obs, reward, done, info)"]
    verifyStep --> verifyProperties["Verify Environment Properties"]
    verifyProperties --> cleanup["Close Environment"]
```

Sources: [tests/test_env/test_mpe_env.py]()

Key components to test in environments:
- Environment creation with different parameters
- Reset functionality
- Step functionality with actions
- Render methods
- Environment-specific properties and behaviors

Example environment test:

```python
@pytest.mark.unittest
def test_mpe():
    env_num = 3  # Test with multiple parallel environments
    env = make("simple_spread", env_num=env_num)  # Create environment
    obs, info = env.reset()  # Test reset
    obs, reward, done, info = env.step(env.random_action())  # Test step
    assert env.agent_num == 3  # Verify environment properties
    assert env.parallel_env_num == env_num
    env.close()  # Cleanup
```

### Agent and Algorithm Tests

Tests for agents and algorithms verify training behavior, saving/loading functionality, and correct agent-environment interactions.

```mermaid
graph TD
    agentTest["Agent Training Test"] --> setupEnv["Setup Environment"]
    setupEnv --> createNet["Create Neural Network"]
    createNet --> createAgent["Create Agent"]
    createAgent --> train["Train Agent (short duration)"]
    train --> save["Save Agent"]
    save --> load["Load Agent"]
    load --> evaluate["Evaluate Agent Performance"]
    evaluate --> assertions["Assert Expected Behavior"]
```

Sources: [tests/test_examples/test_train_mpe.py](), [tests/test_examples/test_train_cartpole.py]()

Key components to test in agents and algorithms:
- Agent creation and initialization
- Training process (short duration for tests)
- Model saving and loading
- Agent-environment interaction
- Performance assertions where applicable

Example agent test:

```python
@pytest.mark.unittest
def test_train_cartpole(config):
    env = make("CartPole-v1", env_num=9)
    agent = Agent(Net(env, cfg=config))
    agent.train(total_time_steps=20000)  # Short training run
    
    # Evaluate performance
    agent.set_env(env)
    obs, info = env.reset()
    done = False
    total_reward = 0
    while not np.any(done):
        action, _ = agent.act(obs, deterministic=True)
        obs, r, done, info = env.step(action)
        total_reward += np.mean(r)
    assert total_reward >= 450, "CartPole-v1 should be solved."
    env.close()
```

## Running Tests

### Running Tests Locally

To run tests locally, use the pytest command with appropriate options:

```bash
# Run all unit tests
python -m pytest tests -m unittest

# Run specific test file
python -m pytest tests/test_env/test_mpe_env.py

# Run tests with coverage reporting
python -m pytest tests --cov=openrl --cov-report=term-missing
```

### Running Tests via GitHub Actions

Tests are automatically run via GitHub Actions when a pull request is created or updated. The workflow is defined in the unit_test.yml file and includes:

1. Setting up the environment with different Python versions
2. Installing system dependencies
3. Installing OpenRL and test dependencies
4. Running pytest with coverage reporting
5. Uploading coverage results to Codecov

```yaml
# Key parameters from GitHub Actions workflow
python-version: [3.8, 3.11]  # Tests run on multiple Python versions
timeout: 40 minutes           # Maximum test duration
coverage: enabled            # Coverage reporting to Codecov
```

Sources: [.github/workflows/unit_test.yml]()

## Code Coverage and Reporting

OpenRL measures test coverage using pytest-cov and reports it to Codecov for visualization and tracking.

```mermaid
flowchart LR
    tests["Tests"] --> pytestCov["pytest-cov"]
    pytestCov --> xmlReport["XML Coverage Report"]
    xmlReport --> codecov["Codecov"]
    codecov --> metrics["Coverage Metrics"]
    codecov --> trends["Coverage Trends"]
    codecov --> ui["UI for Browsing Coverage"]
```

Sources: [.github/workflows/unit_test.yml:33-42]()

## Best Practices for Testing OpenRL Components

1. **Test isolation**: Each test should be independent and not rely on the state from other tests.

2. **Use fixtures for common setup**: Leverage pytest fixtures for setting up common test environments and configurations.

3. **Keep tests fast**: Tests should execute quickly to facilitate rapid development cycles.

4. **Test both success and failure cases**: Ensure functions handle both valid and invalid inputs appropriately.

5. **Use appropriate markers**: Use markers like `@pytest.mark.unittest` to categorize tests.

6. **Test realistic scenarios**: For end-to-end or integration tests, simulate realistic usage patterns.

7. **Cover edge cases**: Test boundary conditions and unexpected inputs.

8. **Assert specific outcomes**: Make assertions specific to verify exactly what should happen, not just that no errors occur.

## Example Test Implementations

### Environment Test Example

```python
@pytest.mark.unittest
def test_mpe_render():
    render_model = "human"
    env_num = 2
    env = make(
        "simple_spread", render_mode=render_model, env_num=env_num, asynchronous=False
    )

    env.reset(seed=0)  # Use fixed seed for reproducibility
    done = False
    step = 0
    total_reward = 0
    while not np.any(done):
        obs, r, done, info = env.step(env.random_action())
        step += 1
        total_reward += np.mean(r)

    env.close()
```

Sources: [tests/test_env/test_mpe_env.py:38-57]()

### Training Test Example

```python
@pytest.mark.unittest
def test_train_mpe(config):
    env_num = 2
    env = make(
        "simple_spread",
        env_num=env_num,
        asynchronous=True,
    )
    net = Net(env, cfg=config)
    agent = Agent(net)
    agent.train(total_time_steps=30)  # Short training for testing
    agent.save("./ppo_agent/")  # Test saving
    agent.load("./ppo_agent/")  # Test loading
    agent.set_env(env)
    
    # Test inference
    obs, info = env.reset(seed=0)
    step = 0
    while step < 5:
        action, _ = agent.act(obs, deterministic=True)
        obs, r, done, info = env.step(action)
        if np.any(done):
            break
        step += 1
    env.close()
```

Sources: [tests/test_examples/test_train_mpe.py:28-50]()

## Test Execution Flow

The following diagram illustrates the complete flow of test execution in the OpenRL testing framework:

```mermaid
sequenceDiagram
    participant Developer
    participant pytest as "pytest Framework"
    participant TestFile as "Test Files"
    participant OpenRL as "OpenRL Components"
    participant Coverage as "Coverage Collection"
    
    Developer->>pytest: Run tests
    pytest->>TestFile: Load and parse test files
    TestFile->>pytest: Register tests and fixtures
    
    loop For each test
        pytest->>TestFile: Run test setup
        TestFile->>OpenRL: Initialize components
        OpenRL-->>TestFile: Return initialized objects
        TestFile->>OpenRL: Execute test operations
        OpenRL-->>TestFile: Return results
        TestFile->>pytest: Assert expected outcomes
        Coverage->>OpenRL: Track executed code
    end
    
    pytest-->>Developer: Report test results
    Coverage-->>Developer: Generate coverage report
```

Sources: [.github/workflows/unit_test.yml](), [tests/test_examples/test_train_mpe.py](), [tests/test_env/test_mpe_env.py]()

## Summary

The OpenRL testing framework provides a robust infrastructure for testing all aspects of the library. By following the patterns and best practices described in this document, developers can contribute high-quality, well-tested code to the OpenRL project, ensuring its reliability and correctness.

---

# Page: Research Projects

# Research Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/documentation.yml](.github/ISSUE_TEMPLATE/documentation.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [Project.md](Project.md)

</details>



## Purpose and Scope

This page documents significant research projects that have been built using the OpenRL framework. These projects demonstrate the versatility and capabilities of OpenRL across diverse domains including multi-agent reinforcement learning, language models, game AI, and strategy diversity. For information about contributing to OpenRL development, see [Development and Testing](#9).

## Research Projects Overview

The OpenRL framework has been used in a variety of research projects spanning different domains in reinforcement learning. The following diagram illustrates the categories of research projects currently utilizing OpenRL:

```mermaid
graph TD
    OpenRL["OpenRL Framework"] --> MARL["Multi-Agent RL Projects"]
    OpenRL --> LLM["Large Language Model Projects"]
    OpenRL --> Game["Game AI Projects"]
    OpenRL --> Diversity["Strategy Diversity Projects"]
    
    MARL --> MQE["MQE: Multi-agent Quadruped Environment"]
    LLM --> LLMArena["LLMArena: Multi-Agent LLM Evaluation"]
    Game --> TiZero["TiZero: Football Game AI"]
    Diversity --> DGPO["DGPO: Diversity-Guided Policy Optimization"]
```

Sources: [Project.md]()

## Research Projects and OpenRL Components Integration

The following diagram illustrates how each research project connects to specific components within the OpenRL framework:

```mermaid
graph TD
    subgraph "OpenRL Components"
        EnvSystem["Environment System"]
        Agents["Agents & Algorithms"]
        SelfPlay["Self-Play System"]
        TrainInfra["Training Infrastructure"]
    end
    
    subgraph "Research Projects"
        MQE["MQE: Multi-agent Quadruped Environment"]
        LLMArena["LLMArena: LLM Multi-Agent Evaluation"]
        TiZero["TiZero: Football Game AI"]
        DGPO["DGPO: Diversity-Guided Policy Optimization"]
    end
    
    EnvSystem --> VecEnv["VectorizedEnvironments"]
    EnvSystem --> CustomEnv["CustomEnvironments"]
    
    Agents --> PPOAlgo["PPOAlgorithm"]
    Agents --> DQNAlgo["DQNAlgorithm"]
    
    SelfPlay --> OpponentPool["OpponentPoolManagement"]
    
    TrainInfra --> Callbacks["Callbacks"]
    TrainInfra --> Drivers["Drivers"]
    
    MQE -.-> CustomEnv
    MQE -.-> VecEnv
    
    LLMArena -.-> CustomEnv
    
    TiZero -.-> PPOAlgo
    TiZero -.-> OpponentPool
    TiZero -.-> Callbacks
    
    DGPO -.-> PPOAlgo
    DGPO -.-> Drivers
```

Sources: [Project.md]()

## Research Projects Summary

The following table summarizes the key research projects built with OpenRL:

| Project | Domain | Key Innovation | Year | Publication Venue |
|---------|--------|---------------|------|-------------------|
| MQE | Multi-agent RL | Quadruped environment for MARL | 2024 | arXiv |
| LLMArena | LLM Evaluation | Multi-agent dynamic environments for LLMs | 2024 | arXiv |
| TiZero | Game AI | Football agent using distributed self-play | 2023 | AAMAS |
| DGPO | Strategy Diversity | Discovering multiple diverse strategies | 2024 | AAAI |

Sources: [Project.md]()

## Detailed Project Descriptions

### MQE: Multi-agent Quadruped Environment

MQE (Multi-agent Quadruped Environment) is a platform for developing and evaluating multi-agent reinforcement learning (MARL) algorithms in realistic and dynamic scenarios involving quadruped robots.

```mermaid
graph TD
    MQE["MQE Environment"] --> Physics["Physics Simulation"]
    MQE --> Tasks["Task Scenarios"]
    MQE --> Agents["Multiple Quadruped Agents"]
    
    Tasks --> Locomotion["Locomotion Tasks"]
    Tasks --> Cooperation["Cooperation Tasks"]
    Tasks --> Competition["Competition Tasks"]
    
    MQE --> OpenRL["OpenRL Integration"]
    OpenRL --> EnvRegister["Environment Registration"]
    OpenRL --> MATraining["MARL Training Components"]
```

**Key Features:**
- Realistic physics simulation of quadruped robots
- Multi-agent scenarios and interactions
- Benchmark for MARL algorithm development

**Paper:** MQE: Unleashing the Power of Interaction with Multi-agent Quadruped Environment (arXiv, 2024)  
**Authors:** Ziyan Xiong, Bo Chen, Shiyu Huang, Wei-Wei Tu, Zhaofeng He, Yang Gao  
**Links:** [GitHub](https://github.com/ziyanx02/multiagent-quadruped-environment), [Project Page](https://ziyanx02.github.io/multiagent-quadruped-environment/)

Sources: [Project.md:6-13]()

### LLMArena: Multi-Agent LLM Evaluation

LLMArena is a framework for evaluating Large Language Models (LLMs) in multi-agent dynamic environments. It provides an extensible platform to assess various capabilities of LLMs in interactive scenarios.

```mermaid
graph TD
    LLMArena["LLMArena Framework"] --> Environments["Dynamic Environments"]
    LLMArena --> Agents["LLM-based Agents"]
    LLMArena --> Evaluation["Capability Evaluation"]
    
    Environments --> Scenarios["Interaction Scenarios"]
    Agents --> LLMs["Various LLM Models"]
    Evaluation --> Metrics["Performance Metrics"]
    
    LLMArena --> OpenRL["OpenRL Integration"]
    OpenRL --> NLPEnvs["NLP Environments"]
    OpenRL --> PolicyNetworkGPT["PolicyNetworkGPT"]
```

**Key Features:**
- Dynamic multi-agent environments for LLM testing
- Extensible framework for capability assessment
- Realistic interaction scenarios

**Paper:** LLMArena: Assessing Capabilities of Large Language Models in Dynamic Multi-Agent Environments (arXiv, 2024)  
**Authors:** Junzhe Chen, Xuming Hu, Shuodi Liu, Shiyu Huang, Wei-Wei Tu, Zhaofeng He, Lijie Wen  
**Links:** [GitHub](https://github.com/THU-BPM/LLMArena)

Sources: [Project.md:15-21]()

### TiZero: Football Game AI

TiZero is a reinforcement learning agent designed for the Google Research Football full game. It utilizes distributed self-play training to master multi-agent football environments.

```mermaid
graph TD
    subgraph "TiZero Implementation"
        TiZero["TiZero Agent"] --> Algorithm["RL Algorithm"]
        TiZero --> SelfPlay["Self-Play Training"]
        TiZero --> Environment["Google Research Football"]
        
        Algorithm --> PolicyNetwork["Policy Network"]
        Algorithm --> ValueNetwork["Value Network"]
        
        SelfPlay --> Distribution["Distributed Training"]
        SelfPlay --> OpponentPool["Opponent Pool"]
    end
    
    subgraph "OpenRL Components Used"
        OpponentMgmt["Self-Play.OpponentPoolManagement"]
        PPO["Agents.PPOAgent"]
        VecEnv["Environments.VectorizedEnvironments"]
        Callbacks["Training.Callbacks"]
    end
    
    TiZero --> PPO
    Environment --> VecEnv
    SelfPlay --> OpponentMgmt
    Distribution --> Callbacks
```

**Key Features:**
- Advanced football AI agent using RL
- Distributed self-play training
- Multi-agent coordination

**Paper:** TiZero: Mastering Multi-Agent Football with Curriculum Learning and Self-Play (AAMAS, 2023)  
**Authors:** Fanqi Lin, Shiyu Huang, Tim Pearce, Wenze Chen, Wei-Wei Tu  
**Links:** [GitHub](https://github.com/OpenRL-Lab/TiZero)

Sources: [Project.md:23-29]()

### DGPO: Diversity-Guided Policy Optimization

DGPO is an on-policy framework for discovering multiple diverse strategies for the same reinforcement learning task, rather than focusing on a single optimal solution.

```mermaid
graph TD
    subgraph "DGPO Framework"
        DGPO["DGPO Framework"] --> Diversity["Diversity Mechanism"]
        DGPO --> PolicyOpt["Policy Optimization"]
        DGPO --> StrategyDisc["Strategy Discovery"]
        
        Diversity --> Metrics["Diversity Metrics"]
        PolicyOpt --> Algorithm["RL Algorithm"]
        StrategyDisc --> Multiple["Multiple Solutions"]
    end
    
    subgraph "OpenRL Components Used"
        PPO["Algorithms.PPOAlgorithm"]
        OnPolicyD["Drivers.OnPolicyDriver"]
        Networks["Neural Networks"]
        Training["Training Infrastructure"]
    end
    
    DGPO --> PPO
    PolicyOpt --> OnPolicyD
    Algorithm --> Networks
    StrategyDisc --> Training
```

**Key Features:**
- Multiple strategy discovery
- Diversity-guided optimization
- On-policy framework

**Paper:** DGPO: Discovering Multiple Strategies with Diversity-Guided Policy Optimization (AAAI, 2024)  
**Authors:** Wenze Chen, Shiyu Huang, Yuan Chiang, Tim Pearce, Wei-Wei Tu, Ting Chen, Jun Zhu  
**Links:** [GitHub](https://github.com/OpenRL-Lab/DGPO)

Sources: [Project.md:32-40]()

## Contributing Your Research Project

If you use OpenRL in your research projects, you can contribute to the ecosystem by adding your project to the official list. This helps showcase the versatility of OpenRL and provides visibility for your research.

```mermaid
graph LR
    Researcher["Researcher"] --> Develop["Develop Project with OpenRL"]
    Develop --> Publish["Publish Paper/Code"]
    Publish --> Submit["Submit to OpenRL Project List"]
    Submit --> Community["Join OpenRL Research Community"]
```

To add your project:
1. Fork the OpenRL repository
2. Add your project details to the Project.md file
3. Create a pull request with your addition
4. Include the following information:
   - Project name and brief description
   - Paper citation with link
   - Authors
   - GitHub repository or project website

Sources: [Project.md:3-4]()