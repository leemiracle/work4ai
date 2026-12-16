<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [imgs/3drones.gif](imgs/3drones.gif)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Drone Swarm RL repository, a multi-agent reinforcement learning system designed for training autonomous drone swarms using Microsoft AirSim simulator and Stable-Baselines3. The system implements both single-agent and multi-agent training paradigms using Proximal Policy Optimization (PPO) algorithms in simulated 3D environments.

This overview covers the high-level architecture, key components, and implementation approaches. For detailed setup instructions, see [Getting Started](#2). For specific technical implementation details, see [System Architecture](#3) and [API Reference](#6).

## System Overview

The Drone Swarm RL system is a research platform that enables training autonomous drone policies through reinforcement learning in photorealistic simulation environments. The system connects Python-based RL training algorithms with the AirSim physics simulator running in Unreal Engine 4, creating a bridge between machine learning frameworks and high-fidelity flight simulation.

The repository supports two distinct training paradigms:
- **Single-Agent Training**: Individual drone policy optimization using standard Gymnasium environments
- **Multi-Agent Training**: Coordinated swarm behavior learning using modified PettingZoo parallel environments

### Core System Diagram

```mermaid
graph TB
    subgraph "Training Configuration"
        CONFIG["config.yml"]
        SETTINGS["settings.json"]
    end
    
    subgraph "Python RL Environment"
        TRAIN_PY["train.py"]
        EVAL_PY["evaluate.py"]
        ENV_REG["__init__.py<br/>Environment Registration"]
        AIRSIM_ENV["AirSimDroneEnv"]
    end
    
    subgraph "Neural Networks"
        BASIC_CNN["BasicCNN"]
        NATURE_CNN["NatureCNN"] 
        CUSTOM_EXT["CustomCombinedExtractor"]
    end
    
    subgraph "AirSim Integration"
        CLIENT_PY["client.py<br/>VehicleClient<br/>MultirotorClient"]
        TYPES_PY["types.py<br/>Vector3r<br/>Pose<br/>MultirotorState"]
        UTILS_PY["utils.py<br/>Image Processing"]
    end
    
    subgraph "External Systems"
        UE4["Unreal Engine 4"]
        AIRSIM_SIM["AirSim Simulator"]
        SB3["Stable-Baselines3<br/>PPO Algorithm"]
        PETTINGZOO["PettingZoo<br/>Multi-Agent API"]
    end
    
    CONFIG --> TRAIN_PY
    CONFIG --> EVAL_PY
    SETTINGS --> AIRSIM_SIM
    
    TRAIN_PY --> ENV_REG
    EVAL_PY --> ENV_REG
    ENV_REG --> AIRSIM_ENV
    
    AIRSIM_ENV --> CLIENT_PY
    CLIENT_PY --> TYPES_PY
    CLIENT_PY --> UTILS_PY
    
    TRAIN_PY --> BASIC_CNN
    TRAIN_PY --> NATURE_CNN
    TRAIN_PY --> CUSTOM_EXT
    
    TRAIN_PY --> SB3
    AIRSIM_ENV --> PETTINGZOO
    
    CLIENT_PY --> AIRSIM_SIM
    AIRSIM_SIM --> UE4
```

**Sources**: [README.md:1-153](), [LICENSE:1-37]()

## Implementation Approaches

The system provides two distinct implementation approaches, each optimized for different research scenarios and computational requirements.

### Single-Agent Implementation

The single-agent approach trains individual drone policies using standard reinforcement learning frameworks. This implementation uses:
- Python 3.9.16 environment with Stable-Baselines3
- Gymnasium API for environment standardization  
- Direct AirSim client integration for single drone control
- CNN-based feature extraction from RGB and depth camera inputs

### Multi-Agent Implementation  

The multi-agent approach enables coordinated swarm behavior training through parallel environment execution. Key characteristics include:
- Python 3.11.3 environment with modified PettingZoo and SuperSuit libraries
- Parallel agent execution with synchronized observation collection
- Shared neural network architectures across agents
- Custom observation stacking for temporal information integration

### Training Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Configuration Phase"
        CONFIG_LOAD["Load config.yml"] 
        ENV_SETUP["Setup Conda Environment"]
        AIRSIM_COPY["Copy airsim/ to PythonClient"]
        UE4_LAUNCH["Launch UE4 + AirSim"]
    end
    
    subgraph "Environment Initialization"
        ENV_REG_CALL["gymnasium.register<br/>airsim-env-v0"]
        ENV_CREATE["gymnasium.make<br/>AirSimDroneEnv"]
        CLIENT_CONNECT["VehicleClient.connect"]
        DRONE_SPAWN["MultirotorClient.enableApiControl"]
    end
    
    subgraph "Training Loop"
        RESET_CALL["env.reset()"]
        OBS_COLLECT["getMultirotorState<br/>simGetImages"]
        CNN_EXTRACT["BasicCNN.forward<br/>NatureCNN.forward"]
        PPO_ACTION["PPO.predict"]
        ACTION_EXEC["moveByVelocityAsync"]
        REWARD_CALC["compute_reward"]
        POLICY_UPDATE["PPO.learn"]
    end
    
    subgraph "Evaluation"
        MODEL_LOAD["PPO.load<br/>saved_policy/"]
        EVAL_RUN["evaluate.py"]
        TRAJ_VIS["Trajectory Visualization"]
        RESULTS_SAVE["evaluations.npz"]
    end
    
    CONFIG_LOAD --> ENV_SETUP
    ENV_SETUP --> AIRSIM_COPY  
    AIRSIM_COPY --> UE4_LAUNCH
    UE4_LAUNCH --> ENV_REG_CALL
    ENV_REG_CALL --> ENV_CREATE
    ENV_CREATE --> CLIENT_CONNECT
    CLIENT_CONNECT --> DRONE_SPAWN
    DRONE_SPAWN --> RESET_CALL
    RESET_CALL --> OBS_COLLECT
    OBS_COLLECT --> CNN_EXTRACT
    CNN_EXTRACT --> PPO_ACTION
    PPO_ACTION --> ACTION_EXEC
    ACTION_EXEC --> REWARD_CALC
    REWARD_CALC --> POLICY_UPDATE
    POLICY_UPDATE --> RESET_CALL
    POLICY_UPDATE --> MODEL_LOAD
    MODEL_LOAD --> EVAL_RUN
    EVAL_RUN --> TRAJ_VIS
    TRAJ_VIS --> RESULTS_SAVE
```

**Sources**: [README.md:43-131]()

## Technology Stack

The system integrates multiple technologies to create a comprehensive RL training platform:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **AirSim Simulator** | Physics simulation, sensor modeling | Microsoft AirSim with UE4 backend |
| **Reinforcement Learning** | Policy optimization algorithms | Stable-Baselines3 PPO implementation |
| **Multi-Agent Framework** | Parallel agent coordination | Modified PettingZoo and SuperSuit |
| **Environment API** | Standardized RL interface | Gymnasium environment registration |
| **Neural Networks** | Feature extraction from observations | Custom CNN architectures (`BasicCNN`, `NatureCNN`) |
| **Configuration Management** | Training parameter control | YAML-based configuration files |
| **Visualization** | Training monitoring and evaluation | TensorBoard integration, trajectory plotting |

### Key Software Dependencies

The system requires specific versions of core dependencies to ensure compatibility:

**Single-Agent Environment** (Python 3.9.16):
- `stable-baselines3` for PPO algorithm implementation
- `gymnasium` for environment standardization
- `airsim` Python client for simulator communication

**Multi-Agent Environment** (Python 3.11.3):  
- Modified `pettingzoo` for parallel multi-agent environments
- Modified `supersuit` for observation preprocessing
- Custom environment wrappers for swarm coordination

**Sources**: [README.md:36-82]()

## Repository Structure

The codebase is organized into distinct modules supporting both single and multi-agent implementations:

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        LICENSE_FILE["LICENSE"]
        OLD_EXP["old_experiments/"]
    end
    
    subgraph "Single Agent Module"
        SA_ENV["single_agent/environment.yml"]
        SA_SETTINGS["single_agent/settings/"]
        SA_AIRSIM["single_agent/airsim/"]
    end
    
    subgraph "Multi Agent Module"  
        MA_ENV["multi_agent/environment.yml"]
        MA_LIBS["multi_agent/modified_libs/"]
        MA_SETTINGS["multi_agent/settings/"]
        MA_AIRSIM["multi_agent/airsim/"]
    end
    
    subgraph "Core AirSim Components"
        TRAIN_SCRIPT["train.py"]
        EVAL_SCRIPT["evaluate.py"] 
        CLIENT_MODULE["client.py"]
        TYPES_MODULE["types.py"]
        UTILS_MODULE["utils.py"]
        ENV_INIT["__init__.py"]
    end
    
    SA_AIRSIM --> TRAIN_SCRIPT
    SA_AIRSIM --> EVAL_SCRIPT
    SA_AIRSIM --> CLIENT_MODULE
    
    MA_AIRSIM --> TRAIN_SCRIPT
    MA_AIRSIM --> EVAL_SCRIPT
    MA_AIRSIM --> CLIENT_MODULE
    
    CLIENT_MODULE --> TYPES_MODULE
    CLIENT_MODULE --> UTILS_MODULE
    TRAIN_SCRIPT --> ENV_INIT
```

**Sources**: [README.md:14-34]()

The airsim modules contain the core implementation that must be copied into the AirSim PythonClient directory for integration with the simulator. This architecture allows the Python RL training code to communicate directly with the AirSim C++ backend through MessagePack RPC protocols.

---

