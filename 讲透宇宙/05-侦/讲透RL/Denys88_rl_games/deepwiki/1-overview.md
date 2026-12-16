<!-- source: DeepWiki mcp.deepwiki.com · repo Denys88/rl_games · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/CONFIG_PARAMS.md](docs/CONFIG_PARAMS.md)
- [docs/ISAAC_GYM.md](docs/ISAAC_GYM.md)
- [docs/OTHER.md](docs/OTHER.md)
- [docs/SMAC.md](docs/SMAC.md)
- [docs/pictures/brax/brax_ant.jpg](docs/pictures/brax/brax_ant.jpg)
- [docs/pictures/brax/brax_humanoid.jpg](docs/pictures/brax/brax_humanoid.jpg)
- [docs/pictures/dqn_vs_dddqn.png](docs/pictures/dqn_vs_dddqn.png)
- [pyproject.toml](pyproject.toml)
- [rl_games/envs/diambra/diambra.py](rl_games/envs/diambra/diambra.py)
- [rl_games/torch_runner.py](rl_games/torch_runner.py)
- [runner.py](runner.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

RL Games is a high-performance reinforcement learning framework implemented in PyTorch that provides scalable training for various RL algorithms across multiple environment types. This document provides a high-level overview of the framework's architecture, core systems, and capabilities.

For detailed information about specific topics, see:
- Getting started and installation: [Getting Started](#2)
- Detailed architecture explanations: [Core Architecture](#3)
- Algorithm-specific documentation: [Algorithms](#4)
- Environment integration guides: [Environments](#6)
- Configuration parameters: [Configuration System](#7)

Sources: [README.md:1-50](), [torch_runner.py:37-182](), [runner.py:1-80]()

## Framework Architecture

RL Games follows a modular, factory-pattern architecture that separates concerns between training orchestration, algorithm implementations, neural networks, and environment management.

### System Overview

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["runner.py<br/>Command Line Interface"]
        TorchRunner["torch_runner.Runner<br/>Training Orchestrator"]
    end
    
    subgraph "Algorithm Factory"
        AlgoFactory["algo_factory<br/>ObjectFactory"]
        A2CCont["a2c_continuous.A2CAgent"]
        A2CDisc["a2c_discrete.DiscreteA2CAgent"] 
        SAC["sac_agent.SACAgent"]
    end
    
    subgraph "Player Factory"
        PlayerFactory["player_factory<br/>ObjectFactory"]
        PpoCont["players.PpoPlayerContinuous"]
        PpoDisc["players.PpoPlayerDiscrete"]
        SACPlayer["players.SACPlayer"]
    end
    
    subgraph "Configuration"
        YAMLConfig["YAML Configuration Files"]
        RewardShaper["tr_helpers.DefaultRewardsShaper"]
        AlgoObserver["algo_observer.DefaultAlgoObserver"]
    end
    
    CLI --> TorchRunner
    YAMLConfig --> TorchRunner
    TorchRunner --> AlgoFactory
    TorchRunner --> PlayerFactory
    AlgoFactory --> A2CCont
    AlgoFactory --> A2CDisc
    AlgoFactory --> SAC
    PlayerFactory --> PpoCont
    PlayerFactory --> PpoDisc
    PlayerFactory --> SACPlayer
    TorchRunner --> RewardShaper
    TorchRunner --> AlgoObserver
```

Sources: [torch_runner.py:37-73](), [runner.py:42-69]()

### Training vs Inference Flow

```mermaid
graph LR
    subgraph "Training Mode"
        TrainArgs["args['train'] = True"]
        RunTrain["Runner.run_train()"]
        AlgoAgent["Algorithm Agent<br/>(A2CAgent/SACAgent)"]
        AgentTrain["agent.train()"]
    end
    
    subgraph "Inference Mode" 
        PlayArgs["args['play'] = True"]
        RunPlay["Runner.run_play()"]
        PlayerAgent["Player Agent<br/>(PpoPlayer/SACPlayer)"]
        PlayerRun["player.run()"]
    end
    
    subgraph "Shared Systems"
        ConfigLoad["Runner.load_config()"]
        Restore["_restore(agent, args)"]
        SigmaOverride["_override_sigma(agent, args)"]
    end
    
    TrainArgs --> RunTrain
    PlayArgs --> RunPlay
    ConfigLoad --> RunTrain
    ConfigLoad --> RunPlay
    RunTrain --> AlgoAgent
    RunPlay --> PlayerAgent
    AlgoAgent --> Restore
    PlayerAgent --> Restore
    AlgoAgent --> SigmaOverride
    PlayerAgent --> SigmaOverride
    AlgoAgent --> AgentTrain
    PlayerAgent --> PlayerRun
```

Sources: [torch_runner.py:138-182](), [torch_runner.py:18-35]()

## Core Systems

### Algorithm Implementation

The framework implements several reinforcement learning algorithms with a common base structure:

| Algorithm | Class | File | Purpose |
|-----------|-------|------|---------|
| A2C Continuous | `A2CAgent` | `a2c_continuous.py` | PPO for continuous action spaces |
| A2C Discrete | `DiscreteA2CAgent` | `a2c_discrete.py` | PPO for discrete action spaces |
| SAC | `SACAgent` | `sac_agent.py` | Soft Actor-Critic for continuous control |

Sources: [torch_runner.py:57-59]()

### Environment Integration

RL Games supports multiple environment backends through a unified interface:

- **Isaac Gym**: GPU-accelerated physics simulation
- **Atari Games**: Classic arcade games via EnvPool or Ray
- **Brax**: JAX-based physics simulation  
- **MuJoCo**: Continuous control environments
- **SMAC**: StarCraft II multi-agent environments

Sources: [README.md:18-41]()

### Neural Network System

The framework uses a factory pattern for building neural networks:

```mermaid
graph TB
    subgraph "Model Building Pipeline"
        Config["Network Configuration<br/>(YAML)"]
        ModelBuilder["model_builder.ModelBuilder"]
        NetworkBuilder["network_builder.NetworkBuilder"]
        
        Config --> ModelBuilder
        ModelBuilder --> NetworkBuilder
    end
    
    subgraph "Network Components"
        CNN["Convolutional Layers"]
        MLP["Multi-Layer Perceptron"]
        RNN["LSTM/GRU Networks"]
        Normalization["Running Mean/Std"]
    end
    
    subgraph "Model Types"
        A2CModels["A2C Model Variants"]
        SACModels["SAC Models"]
        CentralValue["Central Value Networks"]
    end
    
    NetworkBuilder --> CNN
    NetworkBuilder --> MLP
    NetworkBuilder --> RNN
    NetworkBuilder --> Normalization
    
    CNN --> A2CModels
    MLP --> A2CModels
    RNN --> A2CModels
    MLP --> SACModels
    Normalization --> A2CModels
    Normalization --> SACModels
    
    A2CModels --> CentralValue
```

Sources: Documentation from system diagrams provided

## Key Entry Points

### Command Line Interface

The primary entry point is [runner.py]() which provides command-line access to training and inference:

```bash
python runner.py --train --file rl_games/configs/ppo_cartpole.yaml
python runner.py --play --file rl_games/configs/ppo_cartpole.yaml --checkpoint nn/model.pth
```

Key command-line arguments:
- `--train` / `--play`: Training vs inference mode
- `--file`: Path to YAML configuration file  
- `--checkpoint`: Model checkpoint for loading/saving
- `--seed`: Random seed override
- `--num_actors`: Environment count override

Sources: [runner.py:8-28]()

### Runner Class

The `torch_runner.Runner` class orchestrates the entire training/inference pipeline:

- **Initialization**: Registers algorithm and player factories
- **Configuration Loading**: Processes YAML configs and sets up random seeds
- **Factory Management**: Creates agents and players based on algorithm names
- **Multi-GPU Support**: Handles distributed training setup

Sources: [torch_runner.py:37-182]()

## Configuration System

RL Games uses YAML-based configuration with hierarchical parameter organization:

```mermaid
graph TB
    subgraph "Configuration Structure"
        YAMLFile["*.yaml Config File"]
        ParamsBlock["params:<br/>- algo<br/>- config"]
        AlgoBlock["algo:<br/>- name: 'a2c_continuous'<br/>- model params"]
        ConfigBlock["config:<br/>- training params<br/>- env_config<br/>- network"]
    end
    
    subgraph "Processing"
        LoadConfig["Runner.load_config()"]
        RewardShaper["DefaultRewardsShaper"]
        EnvConfig["Environment-specific config"]
        SeedHandling["Multi-GPU seed management"]
    end
    
    YAMLFile --> ParamsBlock
    ParamsBlock --> AlgoBlock
    ParamsBlock --> ConfigBlock
    ConfigBlock --> LoadConfig
    LoadConfig --> RewardShaper
    LoadConfig --> EnvConfig
    LoadConfig --> SeedHandling
```

Sources: [torch_runner.py:77-132](), [README.md:172-268]()

## Supported Capabilities

### Algorithms
- **PPO (A2C)**: Proximal Policy Optimization with continuous/discrete variants
- **SAC**: Soft Actor-Critic for continuous control
- **Self-Play**: Multi-agent competitive training
- **Multi-Agent**: Centralized/decentralized critic variants

### Environments  
- **GPU-Accelerated**: Isaac Gym, Brax, EnvPool
- **Classic RL**: Atari, MuJoCo, Box2D
- **Multi-Agent**: SMAC (StarCraft II)
- **Procedural**: Procgen environments

### Features
- **Multi-GPU Training**: Distributed training support via `torch.distributed`
- **Experiment Tracking**: Weights & Biases, TensorBoard integration  
- **Model Export**: ONNX format for deployment
- **Observation Processing**: Normalization, frame stacking, reward shaping

Sources: [README.md:44-51](), [setup.py:36-48]()

---

