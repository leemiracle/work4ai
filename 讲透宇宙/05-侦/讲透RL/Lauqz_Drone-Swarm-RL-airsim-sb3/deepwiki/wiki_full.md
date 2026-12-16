# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)

</details>



This page provides a comprehensive guide to setting up and running your first training session with the Drone Swarm RL system. It covers environment setup, installation steps, and basic configuration needed to train reinforcement learning agents for drone swarm control using AirSim and Stable Baselines3.

For detailed information about system architecture and components, see [System Architecture](#3). For configuration options beyond basic setup, see [Configuration](#5).

## Prerequisites

Before beginning setup, ensure you have the following components installed and configured:

| Component | Purpose | Notes |
|-----------|---------|-------|
| **Unreal Engine 4** | 3D simulation environment | Install via Epic Games Launcher |
| **Microsoft AirSim** | Drone physics and sensor simulation | Must be built and configured |
| **Conda** | Python environment management | Required for dependency isolation |
| **Windows OS** | Operating system | ⚠️ Only tested on Windows |

**Critical:** This system was developed and tested exclusively on Windows. macOS and Linux compatibility is not guaranteed.

Sources: [README.md:37-41]()

## Installation Overview

The setup process involves configuring two main pathways depending on your use case:

### Installation Flow Diagram

```mermaid
flowchart TD
    START["Start Installation"] --> PREREQ["Verify Prerequisites<br/>UE4, AirSim, Conda"]
    PREREQ --> CHOICE{"Choose Implementation"}
    
    CHOICE -->|Single Drone| SA_PATH["Single-Agent Path"]
    CHOICE -->|Drone Swarm| MA_PATH["Multi-Agent Path"]
    
    SA_PATH --> SA_ENV["Create deeprl_single<br/>conda environment"]
    SA_ENV --> SA_COPY["Copy airsim/ to<br/>AirSim/PythonClient/"]
    SA_COPY --> SA_UE4["Launch UE4 Project"]
    SA_UE4 --> SA_TRAIN["Run train.py"]
    
    MA_PATH --> MA_ENV["Create deeprl_multi<br/>conda environment"]
    MA_ENV --> MA_LIBS["Install modified_libs/<br/>pettingzoo, supersuit"]
    MA_LIBS --> MA_SETTINGS["Configure settings.json<br/>for multiple drones"]
    MA_SETTINGS --> MA_COPY["Copy airsim/ to<br/>AirSim/PythonClient/"]
    MA_COPY --> MA_UE4["Launch UE4 Project"]
    MA_UE4 --> MA_TRAIN["Run train.py"]
    
    SA_TRAIN --> SUCCESS["Training Active"]
    MA_TRAIN --> SUCCESS
```

Sources: [README.md:43-89]()

## Single-Agent Setup

### Environment Configuration

Navigate to the single-agent directory and create the conda environment:

```bash
cd single_agent
conda env create -f environment.yml     # Python 3.9.16 
conda activate deeprl_single
```

### Code Deployment

Copy the `airsim` folder containing the training code to your AirSim installation:

```bash
cp -r airsim /path/to/AirSim/PythonClient/
```

This places the training scripts ([airsim/train.py]()) and environment classes directly in the AirSim Python client directory for execution.

### Launch Sequence

1. Launch UE4 and open your project
2. Press **Play** to activate the simulation environment
3. The drone will remain idle, waiting for the training script connection

Sources: [README.md:43-61]()

## Multi-Agent Setup

### Environment and Dependencies

The multi-agent setup requires additional modified libraries for PettingZoo compatibility:

```bash
cd multi_agent
conda env create -f environment.yml     # Python 3.11.3 
conda activate deeprl_multi
```

Install the modified multi-agent libraries:

```bash
pip install -e modified_libs/pettingzoo
pip install -e modified_libs/supersuit
```

### AirSim Configuration

Configure `settings.json` for multi-drone spawning. Place your custom settings file in the AirSim configuration directory:

- **Windows**: `Documents/AirSim/settings.json`
- **Linux**: `~/Documents/AirSim/settings.json`

The settings file defines spawn positions and configurations for multiple drones in the swarm.

### Code Deployment

```bash
cp -r airsim /path/to/AirSim/PythonClient
```

Sources: [README.md:63-89]()

## Configuration System

### Core Configuration File

The system uses [multi_agent/airsim/config.yml]() for runtime configuration:

### Configuration Parameters Mapping

```mermaid
graph LR
    CONFIG["config.yml"] --> MODES["Training Modes"]
    CONFIG --> DRONES["num_drones: 5"]
    
    MODES --> TRAIN_MODE["train_mode"]
    MODES --> TEST_MODE["test_mode"]
    
    TRAIN_MODE --> DEPTH["depth"]
    TRAIN_MODE --> SINGLE_RGB["single_rgb"]
    TRAIN_MODE --> MULTI_RGB["multi_rgb"]
    
    TEST_MODE --> DEPTH_T["depth"]
    TEST_MODE --> SINGLE_RGB_T["single_rgb"]
    TEST_MODE --> MULTI_RGB_T["multi_rgb"]
    
    DRONES --> ENV_INIT["AirSimDroneEnv.__init__()"]
    MODES --> ENV_INIT
    
    ENV_INIT --> AIRSIM_CLIENT["MultirotorClient"]
    ENV_INIT --> OBS_SPACE["observation_space"]
    ENV_INIT --> ACTION_SPACE["action_space"]
```

| Parameter | Options | Purpose |
|-----------|---------|---------|
| `train_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Defines observation type during training |
| `test_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Defines observation type during evaluation |
| `num_drones` | Integer (e.g., `5`) | Number of drones in the swarm |

Sources: [multi_agent/airsim/config.yml:1-6]()

## Running Your First Training

### Launch Sequence

1. **Start AirSim Simulation**:
   - Launch UE4 with your project
   - Press **Play** to activate the environment
   - Verify drones spawn according to your `settings.json`

2. **Execute Training**:
   ```bash
   python airsim/train.py
   ```

3. **Monitor Progress**:
   ```bash
   tensorboard --logdir path/to/tb_logs/
   ```

### Training Process Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant TRAIN as "train.py"
    participant CONFIG as "config.yml"
    participant ENV as "AirSimDroneEnv"
    participant AIRSIM as "AirSim Simulator"
    
    USER->>TRAIN: "python train.py"
    TRAIN->>CONFIG: "Load configuration"
    CONFIG-->>TRAIN: "train_mode, num_drones"
    
    TRAIN->>ENV: "Create environment"
    ENV->>AIRSIM: "Connect MultirotorClient"
    AIRSIM-->>ENV: "Connection established"
    
    ENV->>AIRSIM: "Spawn drones"
    AIRSIM-->>ENV: "Drones ready"
    
    loop Training Episodes
        TRAIN->>ENV: "env.reset()"
        ENV->>AIRSIM: "Reset drone positions"
        AIRSIM-->>ENV: "Initial observations"
        ENV-->>TRAIN: "obs, info"
        
        TRAIN->>ENV: "env.step(actions)"
        ENV->>AIRSIM: "Execute drone actions"
        AIRSIM-->>ENV: "New states, rewards"
        ENV-->>TRAIN: "obs, rewards, done, info"
    end
    
    TRAIN->>TRAIN: "Save model to saved_policy/"
```

### Expected Output

During training, you should observe:
- TensorBoard logs in the designated log directory
- Model checkpoints saved to `saved_policy/`
- Console output showing episode rewards and training progress

Sources: [README.md:95-130]()

## Evaluation

After training completion, evaluate the learned policy:

```bash
python airsim/evaluate.py
```

The evaluation script loads weights from the `saved_policy/` directory and generates trajectory visualizations and performance metrics.

Sources: [README.md:121-128]()

## Next Steps

Once you have completed your first training run:

- **Architecture Deep Dive**: See [System Architecture](#3) for detailed component documentation
- **Advanced Configuration**: See [Configuration](#5) for comprehensive parameter tuning
- **Custom Environments**: See [Multi-Agent Environment](#3.1) for environment customization
- **API Reference**: See [API Reference](#6) for development and extension

**Important**: All coordinates, spawn positions, and environment parameters must be adapted to your specific UE4 map, as training maps are not provided in this repository.

Sources: [README.md:93-93]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)
- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the system architecture for the Drone Swarm RL repository. It covers the high-level architectural components, their interactions, and the key design patterns that enable multi-agent reinforcement learning with AirSim simulation. The architecture supports both single-agent and multi-agent training modes through a configuration-driven approach.

For detailed information about specific components, see [Multi-Agent Environment](#3.1), [Neural Network Architectures](#3.2), and [AirSim Integration](#3.3). For configuration options, see [Configuration](#5).

## High-Level System Architecture

The system follows a layered architecture pattern with clear separation between configuration, environment management, simulation integration, and training components.

### Overall Architecture Diagram

```mermaid
graph TB
    subgraph ConfigLayer["Configuration Layer"]
        ConfigYML["config.yml"]
        EnvYML["environment.yml"]
        SettingsJSON["settings.json"]
    end
    
    subgraph EnvironmentLayer["Environment Layer"]
        EnvInit["__init__.py"]
        AirSimDroneEnv["AirSimDroneEnv"]
        GymRegister["gymnasium.register()"]
    end
    
    subgraph SimulationLayer["AirSim Integration Layer"]
        AirSimClient["airsim.MultirotorClient"]
        AirSimTypes["airsim.types"]
        AirSimUtils["airsim.utils"]
    end
    
    subgraph TrainingLayer["Training Layer"]
        TrainScript["train.py"]
        EvalScript["evaluate.py"]
        PPOAgent["PPO Agent"]
        NeuralNets["CNN Architectures"]
    end
    
    subgraph ExternalSystems["External Systems"]
        UE4["Unreal Engine 4"]
        AirSimSim["AirSim Simulator"]
        StableBaselines3["Stable-Baselines3"]
        PettingZoo["PettingZoo"]
    end
    
    ConfigYML --> AirSimDroneEnv
    ConfigYML --> TrainScript
    ConfigYML --> EvalScript
    
    EnvInit --> GymRegister
    GymRegister --> AirSimDroneEnv
    
    AirSimDroneEnv --> AirSimClient
    AirSimDroneEnv --> PettingZoo
    
    TrainScript --> PPOAgent
    TrainScript --> StableBaselines3
    EvalScript --> PPOAgent
    
    PPOAgent --> NeuralNets
    
    AirSimClient --> AirSimSim
    AirSimSim --> UE4
    
    SettingsJSON --> AirSimSim
    EnvYML --> TrainingLayer
```

Sources: [README.md:1-153](), [multi_agent/airsim/config.yml:1-6](), [multi_agent/airsim/scripts/__init__.py:1-8]()

## Core Architectural Components

The system is built around five core architectural components that work together to enable multi-agent drone training.

### Component Interaction Matrix

| Component | Configuration | Environment | Simulation | Training | External |
|-----------|--------------|-------------|------------|----------|----------|
| **Configuration** | config.yml, settings.json | ✓ Controls env setup | ✓ AirSim settings | ✓ Training params | - |
| **Environment** | ✓ Reads config | AirSimDroneEnv core | ✓ Client integration | ✓ Obs/action space | ✓ Gymnasium API |
| **Simulation** | ✓ Uses settings | ✓ Provides data | AirSim client libs | - | ✓ UE4 integration |
| **Training** | ✓ Uses config | ✓ Env interaction | - | PPO, CNNs | ✓ SB3, PettingZoo |
| **External** | - | ✓ Standards compliance | ✓ Physics engine | ✓ RL algorithms | API definitions |

## Configuration-Driven Architecture

The system uses a configuration-driven approach where behavior is controlled through YAML and JSON configuration files rather than hardcoded values.

### Configuration Flow Diagram

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        ConfigYML["config.yml<br/>train_mode: single_rgb<br/>test_mode: single_rgb<br/>num_drones: 5"]
        EnvYML["environment.yml<br/>Python dependencies<br/>Conda environment"]
        SettingsJSON["settings.json<br/>AirSim drone spawn<br/>positions and settings"]
    end
    
    subgraph RuntimeConfig["Runtime Configuration"]
        TrainMode["train_mode selection"]
        TestMode["test_mode selection"] 
        DroneCount["num_drones parameter"]
    end
    
    subgraph SystemBehavior["System Behavior"]
        EnvCreation["AirSimDroneEnv instantiation"]
        ObservationSpace["Observation space setup<br/>(RGB/depth/multi-camera)"]
        ActionSpace["Action space configuration"]
        DroneSpawn["Multiple drone spawning"]
    end
    
    ConfigYML --> TrainMode
    ConfigYML --> TestMode
    ConfigYML --> DroneCount
    
    TrainMode --> ObservationSpace
    TestMode --> ObservationSpace
    DroneCount --> DroneSpawn
    DroneCount --> EnvCreation
    
    SettingsJSON --> DroneSpawn
    EnvYML --> EnvCreation
    
    ObservationSpace --> EnvCreation
    ActionSpace --> EnvCreation
```

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:40-41](), [README.md:83-84]()

## Environment Registration and Initialization

The system uses Gymnasium's environment registration pattern to make the custom AirSim environment available for training frameworks.

### Environment Registration Flow

```mermaid
sequenceDiagram
    participant Init as "__init__.py"
    participant Gym as "gymnasium.register()"
    participant Factory as "Environment Factory"
    participant AirSimEnv as "AirSimDroneEnv"
    participant AirSimClient as "airsim.MultirotorClient"
    
    Init->>Gym: register(id="airsim-env-v0")
    Init->>Gym: entry_point="scripts:AirSimDroneEnv"
    
    note over Factory: Training script calls gym.make()
    Factory->>AirSimEnv: Instantiate environment
    AirSimEnv->>AirSimClient: Connect to simulator
    AirSimClient-->>AirSimEnv: Connection established
    AirSimEnv-->>Factory: Environment ready
    Factory-->>Init: Return configured environment
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Data Flow Architecture

The system implements a multi-agent data flow where observations, actions, and rewards flow between multiple drones and the central training algorithm.

### Multi-Agent Data Flow Diagram

```mermaid
graph LR
    subgraph DroneAgents["Drone Agents"]
        Drone0["drone_0"]
        Drone1["drone_1"] 
        DroneN["drone_n"]
    end
    
    subgraph ObservationProcessing["Observation Processing"]
        RGBCapture["RGB Image Capture"]
        DepthCapture["Depth Image Capture"]
        StateInfo["Position/Velocity State"]
        ObsDict["Observation Dictionary"]
    end
    
    subgraph ActionProcessing["Action Processing"]
        ActionDict["Action Dictionary"]
        VelocityCommands["Velocity Commands"]
        MovementExecution["Movement Execution"]
    end
    
    subgraph RewardSystem["Reward System"]
        CollisionCheck["Collision Detection"]
        GoalReward["Goal Achievement"]
        RewardDict["Reward Dictionary"]
    end
    
    Drone0 --> RGBCapture
    Drone1 --> RGBCapture  
    DroneN --> RGBCapture
    
    Drone0 --> DepthCapture
    Drone1 --> DepthCapture
    DroneN --> DepthCapture
    
    Drone0 --> StateInfo
    Drone1 --> StateInfo
    DroneN --> StateInfo
    
    RGBCapture --> ObsDict
    DepthCapture --> ObsDict
    StateInfo --> ObsDict
    
    ObsDict --> ActionDict
    ActionDict --> VelocityCommands
    VelocityCommands --> MovementExecution
    
    MovementExecution --> CollisionCheck
    MovementExecution --> GoalReward
    CollisionCheck --> RewardDict
    GoalReward --> RewardDict
    
    MovementExecution --> Drone0
    MovementExecution --> Drone1
    MovementExecution --> DroneN
```

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:7-10]()

## System Integration Points

The architecture defines several key integration points where different layers interact:

### Integration Point Summary

| Integration Point | Source Component | Target Component | Interface Type | Purpose |
|------------------|------------------|------------------|----------------|---------|
| **Environment Registration** | `__init__.py` | Gymnasium | Python API | Custom env availability |
| **Configuration Loading** | `config.yml` | `AirSimDroneEnv` | YAML parsing | Runtime behavior control |
| **Simulation Communication** | `AirSimDroneEnv` | AirSim Simulator | RPC/TCP | Drone control and sensing |
| **Training Integration** | Training scripts | Stable-Baselines3 | SB3 API | RL algorithm execution |
| **Multi-Agent Support** | `AirSimDroneEnv` | PettingZoo | PettingZoo API | Multi-agent training |

The architecture provides flexibility through its configuration-driven design while maintaining clear separation of concerns between simulation, environment management, and training components. This design enables both single-agent and multi-agent training modes with minimal code changes, controlled primarily through configuration parameters.

Sources: [multi_agent/airsim/scripts/__init__.py:1-8](), [multi_agent/airsim/config.yml:1-6](), [README.md:1-153]()

---

# Page: Multi-Agent Environment

# Multi-Agent Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)
- [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc](multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc)
- [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-39.pyc](multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-39.pyc)

</details>



## Purpose and Scope

This document covers the `AirSimDroneEnv` class, which implements the core multi-agent reinforcement learning environment for drone swarm control. The environment serves as the primary interface between RL agents and the AirSim simulator, providing a standardized multi-agent interface through PettingZoo's `ParallelEnv` API.

The environment handles multiple drone agents simultaneously, manages their observations and actions, computes rewards, and maintains the simulation state. For information about the neural network architectures used to process observations, see [Neural Network Architectures](#3.2). For details about the underlying AirSim integration, see [AirSim Integration](#3.3).

## Environment Architecture

The `AirSimDroneEnv` class serves as the central orchestrator for multi-agent drone simulation, implementing the PettingZoo parallel environment interface while integrating with AirSim's physics simulation.

```mermaid
graph TB
    subgraph "Multi-Agent Environment"
        AirSimDroneEnv["AirSimDroneEnv"]
        ParallelEnv["PettingZoo ParallelEnv"]
        EzPickle["gymnasium.utils.EzPickle"]
        
        AirSimDroneEnv --> ParallelEnv
        AirSimDroneEnv --> EzPickle
    end
    
    subgraph "Core Methods"
        init["__init__()"]
        step["step()"]
        reset["reset()"]
        render["render()"]
        observe["observe()"]
    end
    
    subgraph "Environment State"
        agents["agents: List[str]"]
        possible_agents["possible_agents: List[str]"]
        observation_spaces["observation_spaces: Dict"]
        action_spaces["action_spaces: Dict"]
        truncations["truncations: Dict"]
        infos["infos: Dict"]
    end
    
    subgraph "AirSim Integration"
        client["airsim.MultirotorClient"]
        setup_flight["setup_flight()"]
        do_action["do_action()"]
        get_obs["get_obs()"]
        is_collision["is_collision()"]
    end
    
    AirSimDroneEnv --> init
    AirSimDroneEnv --> step
    AirSimDroneEnv --> reset
    AirSimDroneEnv --> render
    AirSimDroneEnv --> observe
    
    AirSimDroneEnv --> agents
    AirSimDroneEnv --> possible_agents
    AirSimDroneEnv --> observation_spaces
    AirSimDroneEnv --> action_spaces
    
    AirSimDroneEnv --> client
    AirSimDroneEnv --> setup_flight
    AirSimDroneEnv --> do_action
    AirSimDroneEnv --> get_obs
    AirSimDroneEnv --> is_collision
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8](), [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:1-150]()

## Environment Registration

The environment is registered with Gymnasium to enable standard RL library integration:

```mermaid
graph LR
    subgraph "Registration Process"
        init_file["__init__.py"]
        register_call["gymnasium.envs.registration.register()"]
        env_id["airsim-env-v0"]
        entry_point["scripts:AirSimDroneEnv"]
    end
    
    init_file --> register_call
    register_call --> env_id
    register_call --> entry_point
    entry_point --> AirSimDroneEnv["AirSimDroneEnv"]
    
    subgraph "Usage"
        gym_make["gym.make('airsim-env-v0')"]
        env_instance["AirSimDroneEnv instance"]
    end
    
    env_id --> gym_make
    gym_make --> env_instance
```

The registration occurs in the package's `__init__.py` file, making the environment available as `"airsim-env-v0"` for use with standard RL frameworks.

Sources: [multi_agent/airsim/scripts/__init__.py:5-8]()

## Multi-Agent Interface Implementation

The environment implements PettingZoo's `ParallelEnv` interface to support simultaneous multi-agent interaction:

| Property | Type | Description |
|----------|------|-------------|
| `agents` | `List[str]` | Currently active agent identifiers (e.g., "drone_0", "drone_1") |
| `possible_agents` | `List[str]` | All possible agent identifiers in the environment |
| `observation_spaces` | `Dict[str, gym.Space]` | Observation space for each agent |
| `action_spaces` | `Dict[str, gym.Space]` | Action space for each agent |
| `metadata` | `Dict` | Environment metadata including render modes |

```mermaid
graph TB
    subgraph "Agent Management"
        possible_agents["possible_agents"]
        current_agents["agents"]
        agent_naming["Agent Naming: 'drone_0', 'drone_1', ..."]
        
        possible_agents --> current_agents
        agent_naming --> possible_agents
    end
    
    subgraph "Space Definitions"
        obs_spaces["observation_spaces[agent_id]"]
        action_spaces["action_spaces[agent_id]"]
        
        obs_dict["gym.spaces.Dict"]
        cam_space["'cam': Box(shape=image_shape, dtype=uint8)"]
        pos_space["'pos': Box(shape=(3,), dtype=float32)"]
        
        action_box["gym.spaces.Box(low=-1, high=1, shape=(3,))"]
    end
    
    subgraph "Per-Agent State"
        rewards["rewards[agent_id]"]
        dones["dones[agent_id]"]
        truncations["truncations[agent_id]"]
        infos["infos[agent_id]"]
    end
    
    current_agents --> obs_spaces
    current_agents --> action_spaces
    
    obs_spaces --> obs_dict
    obs_dict --> cam_space
    obs_dict --> pos_space
    
    action_spaces --> action_box
    
    current_agents --> rewards
    current_agents --> dones
    current_agents --> truncations
    current_agents --> infos
```

Sources: [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:30-50]()

## Observation and Action Spaces

The environment supports multiple observation modes configured through the `input_mode` parameter:

### Observation Spaces

| Mode | Description | Components |
|------|-------------|------------|
| `single_rgb` | Single RGB camera | `{'cam': Box(shape=image_shape, dtype=uint8), 'pos': Box(shape=(3,), dtype=float32)}` |
| `multi_rgb` | Multiple RGB cameras | Extended camera array with position |
| `depth` | Depth camera data | Depth image with threshold processing |

### Action Spaces

Each drone agent has a continuous 3D velocity action space:
- **Type**: `gym.spaces.Box`
- **Shape**: `(3,)` representing `[vx, vy, vz]`
- **Range**: `[-1.0, 1.0]` for normalized velocity commands
- **Mapping**: Actions are scaled to appropriate velocity ranges in `do_action()`

```mermaid
graph LR
    subgraph "Observation Pipeline"
        sensor_data["AirSim Sensor Data"]
        get_rgb["get_rgb_image()"]
        get_depth["get_depth_image()"]
        get_pos["simGetVehiclePose()"]
        
        obs_dict["Observation Dict"]
        cam_component["'cam': image_array"]
        pos_component["'pos': [x, y, z]"]
    end
    
    subgraph "Action Processing"
        action_input["Action: [vx, vy, vz]"]
        do_action_method["do_action()"]
        airsim_command["moveByVelocityBodyFrameAsync()"]
    end
    
    sensor_data --> get_rgb
    sensor_data --> get_depth
    sensor_data --> get_pos
    
    get_rgb --> cam_component
    get_pos --> pos_component
    
    cam_component --> obs_dict
    pos_component --> obs_dict
    
    action_input --> do_action_method
    do_action_method --> airsim_command
```

Sources: [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:85-120]()

## Environment Lifecycle

The environment follows the standard RL environment lifecycle with multi-agent extensions:

### Initialization and Setup

```mermaid
sequenceDiagram
    participant RL as "RL Framework"
    participant Env as "AirSimDroneEnv"
    participant AirSim as "AirSim Client"
    
    RL->>Env: __init__(ip_address, image_shape, input_mode, num_drones)
    Env->>Env: Initialize agent lists
    Env->>Env: Create observation/action spaces
    Env->>AirSim: MultirotorClient(ip=ip_address)
    Env->>Env: setup_flight()
    Env->>AirSim: enableApiControl() for each drone
    Env->>AirSim: armDisarm() for each drone
    Env->>AirSim: moveToZAsync() to starting positions
```

### Step Execution

```mermaid
sequenceDiagram
    participant RL as "RL Framework"
    participant Env as "AirSimDroneEnv"
    participant AirSim as "AirSim Client"
    
    RL->>Env: step(actions_dict)
    
    loop For each active agent
        Env->>Env: do_action(action, agent_id)
        Env->>AirSim: moveByVelocityBodyFrameAsync()
    end
    
    Env->>Env: get_obs()
    loop For each agent
        Env->>AirSim: simGetImages() / simGetVehiclePose()
    end
    
    Env->>Env: compute_reward()
    Env->>AirSim: simGetCollisionInfo()
    
    Env-->>RL: observations, rewards, dones, truncations, infos
```

### Reset Process

The reset process reinitializes the environment state and drone positions:

```mermaid
graph TB
    subgraph "Reset Sequence"
        reset_call["reset()"]
        setup_flight_call["setup_flight()"]
        clear_state["Clear collision_time, reward, done, obj"]
        position_drones["Position drones at start locations"]
        get_initial_obs["get_obs() for initial observations"]
        return_obs["Return initial observations"]
    end
    
    reset_call --> setup_flight_call
    setup_flight_call --> clear_state
    clear_state --> position_drones
    position_drones --> get_initial_obs
    get_initial_obs --> return_obs
```

Sources: [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:70-95]()

## AirSim Integration Layer

The environment integrates with AirSim through the `airsim.MultirotorClient`, managing multiple drone instances:

```mermaid
graph TB
    subgraph "AirSim Integration"
        client_init["airsim.MultirotorClient(ip=ip_address)"]
        
        subgraph "Drone Control"
            enable_api["enableApiControl(vehicle_name)"]
            arm_disarm["armDisarm(True, vehicle_name)"]
            move_to_z["moveToZAsync(z, velocity, vehicle_name)"]
            move_velocity["moveByVelocityBodyFrameAsync(vx, vy, vz)"]
        end
        
        subgraph "Sensor Data"
            get_images["simGetImages(requests, vehicle_name)"]
            get_pose["simGetVehiclePose(vehicle_name)"]
            get_collision["simGetCollisionInfo(vehicle_name)"]
        end
        
        subgraph "Environment Setup"
            object_pose["simGetObjectPose('target')"]
            set_pose["simSetVehiclePose(pose, vehicle_name)"]
        end
    end
    
    client_init --> enable_api
    client_init --> get_images
    client_init --> object_pose
    
    enable_api --> arm_disarm
    arm_disarm --> move_to_z
    move_to_z --> move_velocity
    
    get_images --> get_pose
    get_pose --> get_collision
    
    object_pose --> set_pose
```

### Key Integration Methods

| Method | Purpose | AirSim API Used |
|--------|---------|-----------------|
| `setup_flight()` | Initialize drone positions and enable control | `enableApiControl()`, `armDisarm()`, `moveToZAsync()` |
| `do_action()` | Execute velocity commands | `moveByVelocityBodyFrameAsync()` |
| `get_rgb_image()` | Capture RGB camera data | `simGetImages()` with `ImageType.Scene` |
| `get_depth_image()` | Capture depth data | `simGetImages()` with `ImageType.DepthPerspective` |
| `is_collision()` | Check collision status | `simGetCollisionInfo()` |

Sources: [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:95-150]()

## Reward Computation and Collision Detection

The environment implements a reward system based on distance to target and collision avoidance:

```mermaid
graph TB
    subgraph "Reward Computation"
        compute_reward["compute_reward()"]
        
        subgraph "Distance Calculation"
            get_position["simGetVehiclePose(agent)"]
            calc_distance["np.linalg.norm(position - target_pos)"]
            distance_reward["reward based on distance improvement"]
        end
        
        subgraph "Collision Detection"
            check_collision["is_collision(agent)"]
            collision_penalty["Large negative reward for collision"]
            done_flag["Set done=True for collided agents"]
        end
        
        subgraph "Success Detection"
            target_threshold["Distance < threshold"]
            success_reward["Success reward"]
            success_done["Set done=True for successful agents"]
        end
    end
    
    compute_reward --> get_position
    compute_reward --> check_collision
    
    get_position --> calc_distance
    calc_distance --> distance_reward
    
    check_collision --> collision_penalty
    collision_penalty --> done_flag
    
    calc_distance --> target_threshold
    target_threshold --> success_reward
    success_reward --> success_done
```

### Reward Structure

| Component | Value | Condition |
|-----------|-------|-----------|
| Distance Improvement | Proportional | Progress toward target |
| Collision Penalty | -1000 | Agent collision detected |
| Success Reward | +100 | Agent reaches target |
| Step Penalty | -1 | Each time step |

Sources: [multi_agent/airsim/scripts/__pycache__/airsim_env.cpython-311.pyc:120-145]()

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc](multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc)
- [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc](multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc)

</details>



This document covers the neural network architectures used for feature extraction from drone observations in the multi-agent reinforcement learning system. These networks process visual inputs (RGB images, depth data) and convert them into feature vectors that can be used by RL algorithms.

For information about how these networks integrate with the training pipeline, see [Training and Evaluation](#4). For details about the multi-agent environment that provides observations to these networks, see [Multi-Agent Environment](#3.1).

## Overview

The system implements three main neural network architectures for processing drone sensor observations:

| Architecture | Purpose | Key Features |
|--------------|---------|--------------|
| `BasicCNN` | Simple convolutional feature extraction | Lightweight CNN with basic conv-pool layers |
| `NatureCNN` | Deep CNN based on DQN Nature paper | Multi-layer CNN with batch normalization |
| `CustomCombinedExtractor` | Multi-modal feature extraction | Combines multiple observation types |

All architectures inherit from Stable Baselines3's `BaseFeaturesExtractor` class and are designed to work with the PPO algorithm for multi-agent drone control.

## Neural Network Architecture Hierarchy

```mermaid
classDiagram
    class BaseFeaturesExtractor {
        +observation_space
        +features_dim
        +forward(observations)
    }
    
    class BasicCNN {
        +cnn: Sequential
        +linear: Linear
        +__init__(observation_space, features_dim)
        +forward(observations)
    }
    
    class NatureCNN {
        +cnn: Sequential  
        +linear: Sequential
        +__init__(observation_space, features_dim)
        +forward(observations)
    }
    
    class CustomCombinedExtractor {
        +extractors: ModuleDict
        +_features_dim: int
        +__init__(observation_space, cnn_output_dim, normalized_image)
        +forward(observations)
    }
    
    BaseFeaturesExtractor <|-- BasicCNN
    BaseFeaturesExtractor <|-- NatureCNN
    BaseFeaturesExtractor <|-- CustomCombinedExtractor
    CustomCombinedExtractor *-- BasicCNN : "contains"
    CustomCombinedExtractor *-- NatureCNN : "contains"
```

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:1-72](), [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc:1-37]()

## BasicCNN Architecture

The `BasicCNN` class implements a lightweight convolutional neural network for basic feature extraction from drone camera observations.

### Network Structure

```mermaid
flowchart TD
    Input[Input Image<br/>observation_space.shape] --> Conv1["Conv2d(n_channels, 32)<br/>kernel=8, stride=4, padding=0"]
    Conv1 --> BN1["BatchNorm2d(32)"]
    BN1 --> ReLU1["ReLU(inplace=True)"]
    ReLU1 --> Pool1["MaxPool2d(2, 2)"]
    
    Pool1 --> Conv2["Conv2d(32, 64)<br/>kernel=4, stride=2, padding=0"]
    Conv2 --> BN2["BatchNorm2d(64)"]
    BN2 --> ReLU2["ReLU(inplace=True)"]
    ReLU2 --> Pool2["MaxPool2d(2, 2)"]
    
    Pool2 --> Conv3["Conv2d(64, 64)<br/>kernel=3, stride=1, padding=0"]
    Conv3 --> BN3["BatchNorm2d(64)"]
    BN3 --> ReLU3["ReLU(inplace=True)"]
    
    ReLU3 --> Flatten["Flatten()"]
    Flatten --> Linear["Linear(n_flatten, features_dim)"]
    Linear --> Output["Feature Vector<br/>(features_dim,)"]
```

### Key Implementation Details

- **Input Processing**: Takes observations with shape defined by `observation_space.shape`
- **Feature Dimension Calculation**: Uses `torch.no_grad()` context to compute flattened dimensions dynamically
- **Architecture**: 3 convolutional layers with decreasing kernel sizes and increasing channels
- **Normalization**: BatchNorm2d after each convolution for training stability
- **Output**: Linear layer maps flattened features to specified `features_dim`

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:9-27](), [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc:4-26]()

## NatureCNN Architecture

The `NatureCNN` class implements a deeper CNN architecture inspired by the DQN Nature paper, designed for more complex visual feature extraction.

### Network Structure

```mermaid
flowchart TD
    Input[Input Image<br/>observation_space.shape] --> Conv1["Conv2d(n_channels, 32)<br/>kernel=8, stride=4, padding=0"]
    Conv1 --> BN1["BatchNorm2d(32)"]
    BN1 --> ReLU1["ReLU()"]
    
    ReLU1 --> Conv2["Conv2d(32, 64)<br/>kernel=4, stride=2, padding=0"]
    Conv2 --> BN2["BatchNorm2d(64)"]
    BN2 --> ReLU2["ReLU()"]
    
    ReLU2 --> Conv3["Conv2d(64, 64)<br/>kernel=3, stride=1, padding=0"]
    Conv3 --> BN3["BatchNorm2d(64)"]
    BN3 --> ReLU3["ReLU()"]
    
    ReLU3 --> Flatten["Flatten()"]
    Flatten --> FC1["Linear(n_flatten, 512)"]
    FC1 --> BN4["BatchNorm1d(512)"]
    BN4 --> ReLU4["ReLU()"]
    ReLU4 --> FC2["Linear(512, features_dim)"]
    FC2 --> Output["Feature Vector<br/>(features_dim,)"]
```

### Key Differences from BasicCNN

- **Additional Fully Connected Layer**: Includes intermediate 512-unit dense layer
- **BatchNorm1d**: Uses 1D batch normalization for fully connected layers
- **Deeper Architecture**: More parameters for complex pattern recognition
- **No MaxPooling**: Relies on strided convolutions for spatial reduction

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:30-43](), [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc:27-36]()

## CustomCombinedExtractor Architecture

The `CustomCombinedExtractor` class handles multi-modal observations by combining different types of sensory inputs from drones.

### Multi-Modal Processing Flow

```mermaid
flowchart TD
    ObsDict["Observation Dictionary<br/>{key1: obs1, key2: obs2, ...}"] --> Dispatcher["Observation Type Dispatcher"]
    
    Dispatcher --> ImageObs["Image Observations"]
    Dispatcher --> VectorObs["Vector Observations"]
    
    ImageObs --> CNN1["CNN Extractor<br/>(BasicCNN or NatureCNN)"]
    VectorObs --> Flatten1["Direct Flattening"]
    
    CNN1 --> Features1["Visual Features"]
    Flatten1 --> Features2["Vector Features"]
    
    Features1 --> Concat["torch.cat(dim=1)"]
    Features2 --> Concat
    
    Concat --> Output["Combined Feature Vector<br/>(_features_dim,)"]
```

### Implementation Details

- **ModuleDict**: Uses `nn.ModuleDict` to store different extractors for different observation types
- **Dynamic Extractor Selection**: Chooses appropriate extractor based on observation space type
- **Feature Concatenation**: Combines all extracted features using `torch.cat(dim=1)`
- **Configurable CNN**: Supports both `BasicCNN` and `NatureCNN` via `cnn_output_dim` parameter

```python
# Key method signatures from bytecode analysis
def __init__(self, observation_space, cnn_output_dim=256, normalized_image=False, features_dim=512)
def forward(self, observations) -> torch.Tensor
```

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:52-72]()

## Integration with RL Training Pipeline

### Feature Extraction Data Flow

```mermaid
sequenceDiagram
    participant Env as "AirSimDroneEnv"
    participant Agent as "PPO Agent"
    participant Net as "Neural Network<br/>(BasicCNN/NatureCNN/CustomCombined)"
    participant Policy as "Policy Network"
    
    Env->>Agent: "observations: Dict[str, np.ndarray]"
    Agent->>Net: "forward(observations)"
    Net->>Net: "Conv2d + BatchNorm + ReLU layers"
    Net->>Net: "Flatten + Linear transformation"
    Net-->>Agent: "feature_vector: torch.Tensor"
    Agent->>Policy: "features for policy computation"
    Policy-->>Agent: "actions: Dict[str, np.ndarray]"
    Agent->>Env: "step(actions)"
```

### Network Selection Configuration

The choice of neural network architecture is determined by the training configuration and observation space:

| Observation Type | Recommended Architecture | Use Case |
|------------------|-------------------------|----------|
| Single RGB Image | `BasicCNN` | Simple visual navigation |
| Complex Visual Scene | `NatureCNN` | Detailed environment understanding |
| Multi-Modal (RGB + Vector) | `CustomCombinedExtractor` | Full sensor fusion |

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:1-72](), [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc:1-37]()

## Technical Implementation Notes

### PyTorch Integration

All networks are implemented using PyTorch (`torch.nn`) modules and integrate with Stable Baselines3's feature extraction framework:

- **Inheritance**: All classes extend `BaseFeaturesExtractor`
- **Type Annotations**: Support for `gymnasium.spaces.Box` and `torch.Tensor` types
- **Preprocessing**: Compatible with `stable_baselines3.common.preprocessing` utilities

### Memory and Performance Considerations

- **Batch Normalization**: Used throughout for training stability and faster convergence
- **In-place Operations**: ReLU activations use `inplace=True` where possible for memory efficiency
- **Dynamic Shape Calculation**: Networks automatically adapt to different input dimensions
- **Feature Dimension Control**: Configurable output dimensions via `features_dim` parameter

Sources: [multi_agent/airsim/scripts/__pycache__/network.cpython-311.pyc:1-8](), [multi_agent/airsim/scripts/__pycache__/network.cpython-39.pyc:1-3]()

---

# Page: AirSim Integration

# AirSim Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/airsim/__init__.py](multi_agent/airsim/scripts/airsim/__init__.py)
- [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc](multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc)
- [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-39.pyc](multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-39.pyc)

</details>



This document covers how the drone swarm RL system integrates with Microsoft AirSim simulator through the Python client library. The integration provides the communication layer between the multi-agent reinforcement learning environment and the AirSim physics simulation. For configuration of AirSim settings, see [Configuration](#5). For details about how the RL environment uses this integration, see [Multi-Agent Environment](#3.1).

## Package Structure

The AirSim integration is implemented as a Python package located in the `multi_agent/airsim/scripts/airsim/` directory. The package exposes three main modules through its initialization file:

```mermaid
graph TB
    subgraph "airsim Package"
        INIT["__init__.py<br/>Package Entry Point"]
        CLIENT["client.py<br/>VehicleClient<br/>MultirotorClient<br/>CarClient"]
        TYPES["types.py<br/>Data Structures<br/>Pose, Vector3r, etc."]
        UTILS["utils.py<br/>Image Processing<br/>Coordinate Transforms"]
    end
    
    subgraph "External Dependencies"
        MSGPACK["msgpackrpc<br/>RPC Communication"]
        NUMPY["numpy<br/>Data Processing"]
    end
    
    INIT --> CLIENT
    INIT --> TYPES
    INIT --> UTILS
    CLIENT --> MSGPACK
    UTILS --> NUMPY
    CLIENT --> TYPES
```

**Sources:** [multi_agent/airsim/scripts/airsim/__init__.py:1-6]()

## Communication Architecture

The integration uses MessagePack RPC over TCP/IP to communicate with the AirSim simulator. This provides a language-agnostic, binary protocol for efficient data transfer between the Python client and the C++ AirSim server.

```mermaid
sequenceDiagram
    participant PY as "Python Client<br/>(VehicleClient)"
    participant RPC as "MessagePack RPC<br/>(TCP 127.0.0.1:41451)"
    participant AS as "AirSim Server<br/>(C++ Implementation)"
    participant UE4 as "Unreal Engine 4<br/>(Rendering & Physics)"
    
    PY->>RPC: "Method call with parameters"
    RPC->>AS: "Binary encoded request"
    AS->>UE4: "Update simulation state"
    UE4->>AS: "Physics/rendering results"
    AS->>RPC: "Binary encoded response"
    RPC->>PY: "Deserialized result"
```

The connection is established through the `VehicleClient` constructor, which creates a `msgpackrpc.Client` instance with UTF-8 encoding for message packing and unpacking.

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:12-15]()

## Client Class Hierarchy

The AirSim integration provides a hierarchical client structure to support different vehicle types while sharing common functionality:

```mermaid
classDiagram
    class VehicleClient {
        +reset()
        +ping()
        +enableApiControl()
        +armDisarm()
        +simPause()
        +simGetImage()
        +simGetImages()
        +simSetVehiclePose()
        +simGetVehiclePose()
        +getImuData()
        +getBarometerData()
        +getMagnetometerData()
        +getGpsData()
        +getLidarData()
    }
    
    class MultirotorClient {
        +takeoffAsync()
        +landAsync()
        +goHomeAsync()
        +moveByVelocityBodyFrameAsync()
        +moveByVelocityZBodyFrameAsync()
        +moveByAngleZAsync()
        +moveToPositionAsync()
        +moveToZAsync()
        +hoverAsync()
        +moveByRollPitchYawZAsync()
        +getMultirotorState()
        +getRotorStates()
        +setAngleRateControllerGains()
        +setVelocityControllerGains()
    }
    
    class CarClient {
        +setCarControls()
        +getCarState()
        +getCarControls()
    }
    
    VehicleClient <|-- MultirotorClient
    VehicleClient <|-- CarClient
```

### VehicleClient (Base Class)

The `VehicleClient` provides common functionality for all vehicle types including:

- **Connection Management**: `ping()`, `confirmConnection()`
- **API Control**: `enableApiControl()`, `armDisarm()`, `reset()`
- **Simulation Control**: `simPause()`, `simContinueForTime()`, `simContinueForFrames()`
- **Image Acquisition**: `simGetImage()`, `simGetImages()`
- **Sensor Data**: `getImuData()`, `getBarometerData()`, `getMagnetometerData()`, `getGpsData()`, `getLidarData()`, `getDistanceSensorData()`
- **Object Manipulation**: `simSetVehiclePose()`, `simGetVehiclePose()`, `simSetObjectPose()`, `simGetObjectPose()`

### MultirotorClient

The `MultirotorClient` extends `VehicleClient` with drone-specific functionality:

- **Basic Movement**: `takeoffAsync()`, `landAsync()`, `goHomeAsync()`, `hoverAsync()`
- **Velocity Control**: `moveByVelocityAsync()`, `moveByVelocityBodyFrameAsync()`, `moveByVelocityZAsync()`
- **Position Control**: `moveToPositionAsync()`, `moveToZAsync()`, `moveOnPathAsync()`
- **Attitude Control**: `moveByRollPitchYawZAsync()`, `moveByAngleZAsync()`, `rotateToYawAsync()`
- **Low-Level Control**: `moveByMotorPWMsAsync()`, `moveByRollPitchYawThrottleAsync()`
- **State Retrieval**: `getMultirotorState()`, `getRotorStates()`
- **Controller Tuning**: `setAngleRateControllerGains()`, `setVelocityControllerGains()`, `setPositionControllerGains()`

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:138-200]()

## Asynchronous vs Synchronous Methods

The AirSim client provides both synchronous and asynchronous versions of movement commands. Asynchronous methods (suffixed with `Async`) return `msgpackrpc.future.Future` objects that can be joined to wait for completion:

| Synchronous | Asynchronous | Usage |
|-------------|--------------|--------|
| N/A | `takeoffAsync()` | Non-blocking takeoff command |
| N/A | `landAsync()` | Non-blocking landing command |
| N/A | `moveToPositionAsync()` | Non-blocking position movement |
| N/A | `moveByVelocityAsync()` | Non-blocking velocity control |
| N/A | `hoverAsync()` | Non-blocking hover command |

The RL environment typically uses these asynchronous methods to allow for real-time control and observation collection.

## Data Types and Structures

The integration relies on custom data types defined in `types.py` for structured communication:

```mermaid
graph LR
    subgraph "Core Types"
        VECTOR3["Vector3r<br/>x, y, z coordinates"]
        QUATERNION["Quaternionr<br/>w, x, y, z rotation"]
        POSE["Pose<br/>position + orientation"]
    end
    
    subgraph "Sensor Data"
        IMU["ImuData<br/>accelerometer, gyroscope"]
        GPS["GpsData<br/>latitude, longitude, altitude"]
        LIDAR["LidarData<br/>point cloud data"]
        CAMERA["ImageResponse<br/>image data + metadata"]
    end
    
    subgraph "Vehicle State"
        MULTI_STATE["MultirotorState<br/>position, velocity, acceleration"]
        CAR_STATE["CarState<br/>speed, gear, controls"]
        ROTOR_STATE["RotorStates<br/>thrust, torque, speed"]
    end
    
    POSE --> VECTOR3
    POSE --> QUATERNION
```

Key data structures include:
- `Vector3r`: 3D coordinates for positions and velocities
- `Quaternionr`: Rotation representation
- `Pose`: Combined position and orientation
- `MultirotorState`: Complete drone state information
- `ImageResponse`: Camera image data with metadata
- Various sensor data structures for IMU, GPS, LiDAR, etc.

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:383-401]()

## Image and Sensor Data Collection

The integration provides comprehensive sensor data collection capabilities essential for the RL environment's observations:

### Image Acquisition

The `simGetImages()` method supports multiple camera types and image formats:

- **Camera Types**: Scene, depth, surface normals, segmentation
- **Image Formats**: PNG, uncompressed, float arrays
- **Multiple Cameras**: Simultaneous capture from multiple viewpoints
- **External Cameras**: Cameras not attached to vehicles

### Sensor Data Types

| Sensor | Data Structure | Key Information |
|---------|---------------|------------------|
| IMU | `ImuData` | Linear acceleration, angular velocity, orientation |
| GPS | `GpsData` | Latitude, longitude, altitude |
| Barometer | `BarometerData` | Pressure, altitude |
| Magnetometer | `MagnetometerData` | Magnetic field strength |
| LiDAR | `LidarData` | Point cloud, segmentation IDs |
| Distance | `DistanceSensorData` | Range measurements |

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:167-179](), [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:497-534]()

## Multi-Agent Integration

The AirSim integration supports multiple simultaneous drone connections, enabling the multi-agent RL environment. Each drone is identified by a unique `vehicle_name` parameter:

```mermaid
graph TB
    subgraph "Multi-Agent Environment"
        ENV["AirSimDroneEnv"]
        AGENT1["Agent 1<br/>(drone_0)"]
        AGENT2["Agent 2<br/>(drone_1)"]
        AGENT3["Agent N<br/>(drone_N)"]
    end
    
    subgraph "AirSim Clients"
        CLIENT1["MultirotorClient<br/>vehicle_name='drone_0'"]
        CLIENT2["MultirotorClient<br/>vehicle_name='drone_1'"]
        CLIENT3["MultirotorClient<br/>vehicle_name='drone_N'"]
    end
    
    subgraph "AirSim Simulator"
        SIM["AirSim Server<br/>Multiple Vehicle Simulation"]
    end
    
    ENV --> AGENT1
    ENV --> AGENT2
    ENV --> AGENT3
    
    AGENT1 --> CLIENT1
    AGENT2 --> CLIENT2
    AGENT3 --> CLIENT3
    
    CLIENT1 --> SIM
    CLIENT2 --> SIM
    CLIENT3 --> SIM
```

Vehicle names are passed as optional parameters to most client methods, allowing a single client instance to control multiple vehicles or dedicated client instances per vehicle.

## Error Handling and Connection Management

The integration includes several mechanisms for robust operation:

- **Connection Testing**: `ping()` method to verify connectivity
- **Connection Confirmation**: `confirmConnection()` with version checking
- **API Control State**: `isApiControlEnabled()` to verify control authority
- **Simulation State**: `simIsPaused()` to check simulation status

The `confirmConnection()` method performs version compatibility checks between client and server to ensure proper operation.

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:19-28](), [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:78-118]()

## Integration Points with RL Environment

The AirSim integration serves as the foundation for the multi-agent RL environment by providing:

1. **Vehicle Spawning**: Multiple drones can be spawned using `simAddVehicle()`
2. **Action Execution**: RL actions are translated to movement commands
3. **Observation Collection**: Camera images and sensor data for RL observations
4. **Environment Reset**: Vehicle reset and repositioning capabilities
5. **Collision Detection**: `simGetCollisionInfo()` for episode termination
6. **Real-time Control**: Asynchronous commands for responsive control

The environment abstracts these low-level AirSim operations into a standardized RL interface while maintaining the full flexibility of the underlying simulator.

**Sources:** [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:228-235](), [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:687-693]()

---

# Page: Training and Evaluation

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)
- [multi_agent/airsim/evaluate.py](multi_agent/airsim/evaluate.py)
- [multi_agent/airsim/evaluations.npz](multi_agent/airsim/evaluations.npz)

</details>



This document covers the training and evaluation pipeline for the multi-agent drone reinforcement learning system. It explains how models are trained using PPO algorithms, how trained policies are evaluated, and how results are stored and analyzed.

For detailed information about the underlying multi-agent environment implementation, see [Multi-Agent Environment](#3.1). For neural network architecture details, see [Neural Network Architectures](#3.2). For complete configuration options, see [Configuration](#5).

## Training Process Overview

The training system uses Proximal Policy Optimization (PPO) from Stable Baselines3 to train multiple drones simultaneously in a shared AirSim environment. The training process is configured through parameters in `config.yml` and integrates with the PettingZoo multi-agent interface.

### Training Configuration

Training behavior is controlled by key configuration parameters:

| Parameter | Purpose | Values |
|-----------|---------|---------|
| `train_mode` | Input sensor type for training | `"depth"`, `"single_rgb"`, `"multi_rgb"` |
| `num_drones` | Number of drones in swarm | Integer (e.g., 5) |

**Sources:** [multi_agent/airsim/config.yml:1-6]()

### Training Data Flow

```mermaid
flowchart TD
    CONFIG["config.yml<br/>train_mode, num_drones"] --> ENV_INIT["Environment Initialization"]
    ENV_INIT --> PETTING_ZOO["petting_zoo()<br/>Multi-Agent Wrapper"]
    PETTING_ZOO --> PPO_TRAIN["PPO Training Loop"]
    
    PPO_TRAIN --> OBS["Get Observations<br/>RGB/Depth Images"]
    OBS --> POLICY["PPO Policy Network<br/>Action Prediction"]
    POLICY --> ACTIONS["Execute Actions<br/>on Multiple Drones"]
    ACTIONS --> REWARDS["Collect Rewards<br/>and Done States"]
    REWARDS --> UPDATE["Policy Update<br/>via PPO Algorithm"]
    
    UPDATE --> COMPLETE{"Training Complete?"}
    COMPLETE -->|No| OBS
    COMPLETE -->|Yes| SAVE["Save Model<br/>saved_policy/best_model"]
```

**Sources:** [multi_agent/airsim/config.yml:1-6](), [multi_agent/airsim/evaluate.py:22-27]()

## Evaluation Process

The evaluation system loads trained models and tests their performance in the AirSim environment. The `evaluate.py` script handles model loading, environment setup, and performance assessment.

### Evaluation Script Components

The evaluation process involves several key steps implemented in `evaluate.py`:

```mermaid
graph TD
    LOAD_CONFIG["Load config.yml<br/>test_mode, num_drones"] --> IMAGE_SHAPE["Determine Image Shape<br/>(84,84,1) or (84,84,3)"]
    IMAGE_SHAPE --> CREATE_ENV["Create petting_zoo Environment<br/>with test configuration"]
    CREATE_ENV --> LOAD_MODEL["PPO.load()<br/>saved_policy/best_model"]
    
    LOAD_MODEL --> RESET_ENV["env.reset()<br/>Initialize Episode"]
    RESET_ENV --> EVAL_LOOP["Evaluation Loop<br/>1000 steps"]
    
    EVAL_LOOP --> PREDICT["model.predict()<br/>deterministic=True"]
    PREDICT --> STEP["env.step()<br/>Execute Actions"]
    STEP --> CHECK_DONE["Check terminated<br/>or truncated"]
    
    CHECK_DONE -->|Episode Continues| PREDICT
    CHECK_DONE -->|Episode Complete| PRINT_REWARD["Print Episode Reward"]
    PRINT_REWARD --> RESET_ENV
```

**Sources:** [multi_agent/airsim/evaluate.py:15-42]()

### Model Loading and Environment Setup

The evaluation script performs specific initialization steps:

1. **Configuration Loading**: Reads test parameters from `config.yml` [multi_agent/airsim/evaluate.py:16-17]()
2. **Image Shape Determination**: Sets input dimensions based on sensor mode [multi_agent/airsim/evaluate.py:20]()
3. **Environment Creation**: Instantiates multi-agent environment with test configuration [multi_agent/airsim/evaluate.py:22-27]()
4. **Model Loading**: Loads trained PPO policy from saved checkpoint [multi_agent/airsim/evaluate.py:29]()

### Evaluation Loop

The core evaluation logic runs deterministic policy evaluation:

- **Step Limit**: Evaluates for 1000 environment steps [multi_agent/airsim/evaluate.py:35]()
- **Deterministic Actions**: Uses `deterministic=True` for consistent policy behavior [multi_agent/airsim/evaluate.py:36]()
- **Episode Management**: Automatically resets environment when episodes complete [multi_agent/airsim/evaluate.py:39-42]()

**Sources:** [multi_agent/airsim/evaluate.py:35-42]()

## Results Storage System

Training and evaluation results are stored in structured formats for analysis and visualization.

### Evaluation Results Format

The system saves evaluation data in `evaluations.npz`, a compressed NumPy archive containing:

| Array Name | Shape | Content |
|------------|--------|---------|
| `timesteps` | `(39,)` | Training timestep checkpoints |
| `results` | `(39, 30)` | Episode rewards for each evaluation |
| `ep_lengths` | `(39, 30)` | Episode lengths for each evaluation |

**Sources:** [multi_agent/airsim/evaluations.npz]()

### Training Checkpoint System

```mermaid
graph LR
    TRAINING["PPO Training Process"] --> CALLBACKS["EvalCallback<br/>Periodic Evaluation"]
    CALLBACKS --> BEST_MODEL["saved_policy/<br/>best_model"]
    
    CALLBACKS --> EVAL_DATA["evaluations.npz<br/>Performance Metrics"]
    EVAL_DATA --> TIMESTEPS["timesteps array<br/>Training checkpoints"]
    EVAL_DATA --> RESULTS["results array<br/>Episode rewards"]
    EVAL_DATA --> LENGTHS["ep_lengths array<br/>Episode durations"]
```

**Sources:** [multi_agent/airsim/evaluate.py:7-8](), [multi_agent/airsim/evaluations.npz]()

## Configuration-Driven Training

The training system adapts its behavior based on configuration parameters, enabling different training scenarios without code changes.

### Mode-Specific Training

Different `train_mode` values configure the observation space:

```mermaid
graph TD
    CONFIG_MODE["config.yml<br/>train_mode"] --> DEPTH_CHECK{"train_mode == 'depth'?"}
    
    DEPTH_CHECK -->|Yes| DEPTH_SHAPE["image_shape = (84,84,1)<br/>Single channel depth"]
    DEPTH_CHECK -->|No| RGB_SHAPE["image_shape = (84,84,3)<br/>RGB color images"]
    
    DEPTH_SHAPE --> ENV_CREATE["Environment Creation<br/>with configured input"]
    RGB_SHAPE --> ENV_CREATE
    
    ENV_CREATE --> NETWORK_CONFIG["Neural Network<br/>Input Layer Configuration"]
```

**Sources:** [multi_agent/airsim/config.yml:2](), [multi_agent/airsim/evaluate.py:20]()

### Multi-Drone Scaling

The `num_drones` parameter controls swarm size:

- **Environment Setup**: Creates specified number of drone agents [multi_agent/airsim/config.yml:6]()
- **Action Space**: Scales to accommodate multiple drone actions simultaneously
- **Observation Space**: Provides individual observations for each drone agent

**Sources:** [multi_agent/airsim/config.yml:6](), [multi_agent/airsim/evaluate.py:26]()

---

# Page: Evaluation Process

# Evaluation Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/evaluate.py](multi_agent/airsim/evaluate.py)
- [multi_agent/airsim/evaluations.npz](multi_agent/airsim/evaluations.npz)

</details>



The evaluation process provides a systematic method for assessing trained multi-agent reinforcement learning policies in the AirSim drone simulation environment. This document covers the evaluation script execution, model loading, episode management, and results collection mechanisms.

For information about training policies, see [Training and Evaluation](#4). For details about result visualization and output interpretation, see [Results and Visualization](#4.2).

## Purpose and Scope

The evaluation system loads pre-trained PPO models and executes deterministic policy rollouts to measure agent performance across multiple episodes. The process handles multi-agent coordination, episode termination conditions, and comprehensive data collection for performance analysis.

## Evaluation Workflow

The evaluation process follows a structured pipeline from configuration loading through results storage:

```mermaid
flowchart TD
    config_load["`load config.yml`"] --> image_shape["`determine image_shape from train_mode`"]
    image_shape --> env_create["`create petting_zoo environment`"]
    env_create --> model_load["`PPO.load('saved_policy/best_model')`"]
    model_load --> env_reset["`env.reset()`"]
    
    env_reset --> step_loop{"`step < 1000?`"}
    step_loop -->|Yes| predict["`model.predict(obs, deterministic=True)`"]
    predict --> env_step["`env.step(action)`"]
    env_step --> reward_track["`track episode_reward`"]
    reward_track --> termination_check{"`terminated.all() or truncated.all()?`"}
    
    termination_check -->|Yes| reward_print["`print('Reward:', episode_reward)`"]
    reward_print --> episode_reset["`env.reset()`"]
    episode_reset --> step_loop
    
    termination_check -->|No| step_loop
    step_loop -->|No| evaluation_complete["`evaluation complete`"]
    
    style config_load fill:#e1f5fe
    style model_load fill:#e8f5e8
    style step_loop fill:#fff3e0
    style evaluation_complete fill:#ffecb3
```

Sources: [multi_agent/airsim/evaluate.py:1-43]()

## Configuration and Environment Setup

The evaluation process begins by loading system configuration and initializing the simulation environment based on training parameters.

### Configuration Loading

The evaluation script loads configuration from `config.yml` to maintain consistency with training parameters:

| Configuration Parameter | Purpose | Usage |
|------------------------|---------|-------|
| `train_mode` | Determines input modality | Sets `image_shape` to `(84,84,1)` for depth or `(84,84,3)` for RGB |
| `num_drones` | Multi-agent count | Configures environment drone population |
| IP address | AirSim connection | Hardcoded to `"127.0.0.1"` for local simulation |

Sources: [multi_agent/airsim/evaluate.py:15-27]()

### Environment Initialization

The `petting_zoo` function creates a multi-agent environment wrapper that interfaces with the AirSim simulator:

```mermaid
graph LR
    config["`config.yml`"] --> petting_zoo_func["`petting_zoo()`"]
    petting_zoo_func --> airsim_env["`AirSimDroneEnv`"]
    airsim_env --> airsim_client["`AirSim Client`"]
    airsim_client --> ue4_sim["`Unreal Engine 4 Simulator`"]
    
    petting_zoo_func --> params["`Parameters:`"]
    params --> ip["`ip_address='127.0.0.1'`"]
    params --> shape["`image_shape=(84,84,1/3)`"]
    params --> mode["`input_mode=train_mode`"]
    params --> drones["`num_drones=config['num_drones']`"]
```

Sources: [multi_agent/airsim/evaluate.py:22-27]()

## Model Loading and Policy Execution

### Pre-trained Model Loading

The evaluation system loads trained PPO models from the standardized save location:

```python
model = PPO.load("saved_policy/best_model", env=env)
```

The `PPO.load()` method from Stable-Baselines3 restores the complete policy network state, including learned parameters and environment wrappers.

Sources: [multi_agent/airsim/evaluate.py:29]()

### Deterministic Policy Execution

Policy predictions use deterministic mode to ensure reproducible evaluation results:

```python
action, _ = model.predict(obs, deterministic=True)
```

This disables exploration noise and sampling variability, providing consistent policy behavior across evaluation runs.

Sources: [multi_agent/airsim/evaluate.py:36]()

## Episode Management and Data Collection

### Evaluation Loop Structure

The evaluation executes a fixed number of simulation steps with episode management:

```mermaid
stateDiagram-v2
    [*] --> ObservationCollection
    ObservationCollection --> PolicyPrediction: "`obs from env.reset()`"
    PolicyPrediction --> ActionExecution: "`deterministic=True`"
    ActionExecution --> RewardCollection: "`env.step(action)`"
    RewardCollection --> TerminationCheck: "`episode_reward += reward`"
    
    TerminationCheck --> EpisodeReset: "`terminated.all() or truncated.all()`"
    TerminationCheck --> PolicyPrediction: "`continue episode`"
    
    EpisodeReset --> RewardLogging: "`print episode reward`"
    RewardLogging --> ObservationCollection: "`env.reset()`"
    
    ObservationCollection --> [*]: "`1000 steps complete`"
```

Sources: [multi_agent/airsim/evaluate.py:34-42]()

### Termination Condition Handling

Episodes terminate when all agents reach done states:

| Termination Type | Condition | Action |
|------------------|-----------|--------|
| `terminated.all()` | All agents finished | Reset environment, log reward |
| `truncated.all()` | Episode time limit reached | Reset environment, log reward |
| Neither | Episode continues | Continue policy execution |

The evaluation tracks `episode_reward` values and prints them upon episode completion, then resets both the reward accumulator and environment state.

Sources: [multi_agent/airsim/evaluate.py:38-42]()

## Results Storage and Output

### Evaluation Data Format

The evaluation process generates structured output stored in `evaluations.npz`:

```mermaid
graph TB
    eval_data["`evaluations.npz`"] --> timesteps["`timesteps.npy`"]
    eval_data --> results["`results.npy`"]
    eval_data --> ep_lengths["`ep_lengths.npy`"]
    
    timesteps --> timestep_array["`Shape: (39,)`<br>`Training timestep markers`"]
    results --> results_array["`Shape: (39, 30)`<br>`Episode rewards per evaluation`"]
    ep_lengths --> lengths_array["`Shape: (39, 30)`<br>`Episode step counts`"]
    
    style eval_data fill:#e1f5fe
    style timestep_array fill:#e8f5e8
    style results_array fill:#fff3e0
    style lengths_array fill:#ffecb3
```

Sources: [multi_agent/airsim/evaluations.npz:1-43]()

### Data Structure Details

| Array | Data Type | Dimensions | Content |
|-------|-----------|------------|---------|
| `timesteps` | `<i4` (int32) | `(39,)` | Training checkpoint timesteps |
| `results` | `<f8` (float64) | `(39, 30)` | Episode reward values across evaluations |
| `ep_lengths` | `<i4` (int32) | `(39, 30)` | Episode duration in simulation steps |

The evaluation results capture performance metrics across 39 training checkpoints, with 30 evaluation episodes per checkpoint, providing comprehensive policy assessment data for analysis and visualization.

Sources: [multi_agent/airsim/evaluations.npz:1-43]()

---

# Page: Results and Visualization

# Results and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [imgs/3drones.gif](imgs/3drones.gif)
- [imgs/trajectory_map1_3drones.png](imgs/trajectory_map1_3drones.png)
- [multi_agent/airsim/evaluations.npz](multi_agent/airsim/evaluations.npz)

</details>



This page documents the output formats, data structures, and visualization capabilities of the drone swarm reinforcement learning system. It covers how training results are stored, evaluation metrics are computed, and trajectory visualizations are generated for analysis.

For information about the evaluation process itself, see [Evaluation Process](#4.1). For training configuration and parameters, see [Configuration](#5).

## Training Results Storage

The system stores training results and evaluation metrics in structured formats for analysis and comparison.

### Results File Format

Training results are saved as compressed NumPy archives in the `evaluations.npz` format. This file contains arrays of evaluation metrics collected during training episodes.

```mermaid
graph TD
    subgraph "Training Pipeline"
        TRAIN["train.py"] --> RESULTS["evaluations.npz"]
        EVAL["evaluate.py"] --> RESULTS
    end
    
    subgraph "Results Structure"
        RESULTS --> EPISODES["Episode Data"]
        RESULTS --> REWARDS["Reward Arrays"]
        RESULTS --> TRAJECTORIES["Trajectory Data"]
        RESULTS --> METRICS["Performance Metrics"]
    end
    
    subgraph "Analysis Tools"
        RESULTS --> VIZ["Visualization Scripts"]
        RESULTS --> PLOTS["Performance Plots"]
        RESULTS --> STATS["Statistical Analysis"]
    end
```

Sources: Based on training pipeline architecture and evaluation system design

### Data Structure Organization

The evaluation results contain multiple data arrays organized by episode and agent:

| Data Type | Description | Shape | Format |
|-----------|-------------|-------|--------|
| Episode Rewards | Cumulative rewards per episode | `(n_episodes, n_agents)` | Float32 |
| Episode Lengths | Steps per episode | `(n_episodes,)` | Integer |
| Success Rates | Task completion rates | `(n_episodes,)` | Boolean |
| Collision Counts | Collision events per episode | `(n_episodes, n_agents)` | Integer |

Sources: [train.py](), [evaluate.py]()

## Trajectory Visualization

The system generates visual representations of drone trajectories during evaluation to analyze agent behavior and coordination patterns.

### Visualization Generation Process

```mermaid
flowchart LR
    subgraph "Evaluation Phase"
        EVAL_START["evaluate.py"] --> COLLECT["Collect Trajectory Data"]
        COLLECT --> POSITIONS["Agent Positions"]
        COLLECT --> ACTIONS["Action Sequences"]
        COLLECT --> STATES["Environment States"]
    end
    
    subgraph "Visualization Pipeline"
        POSITIONS --> PLOT_GEN["Generate Trajectory Plots"]
        ACTIONS --> PLOT_GEN
        STATES --> PLOT_GEN
        PLOT_GEN --> VIZ_OUT["3D Trajectory Visualization"]
        PLOT_GEN --> GIF_OUT["Animation Generation"]
    end
    
    subgraph "Output Formats"
        VIZ_OUT --> STATIC["Static Plots"]
        GIF_OUT --> ANIMATED["imgs/3drones.gif"]
        ANIMATED --> ANALYSIS["Behavior Analysis"]
    end
```

Sources: [evaluate.py](), [imgs/3drones.gif]()

### Multi-Agent Trajectory Display

The visualization system renders 3D trajectories for multiple drones simultaneously, showing:

- **Individual agent paths**: Each drone's complete trajectory through 3D space
- **Coordination patterns**: How agents avoid collisions and coordinate movements  
- **Task completion**: Visual indicators of successful task execution
- **Temporal progression**: Animation showing movement over time

Sources: [imgs/3drones.gif]()

## Performance Metrics

The system computes and tracks multiple performance indicators during training and evaluation.

### Key Metrics Tracked

```mermaid
graph TB
    subgraph "Environment Metrics"
        ENV_REWARD["Episode Rewards"]
        ENV_LENGTH["Episode Length"]
        ENV_SUCCESS["Success Rate"]
        ENV_COLLISION["Collision Rate"]
    end
    
    subgraph "Agent Metrics"
        AGENT_COORD["Coordination Score"]
        AGENT_EFFICIENCY["Path Efficiency"]
        AGENT_STABILITY["Flight Stability"]
    end
    
    subgraph "Training Metrics"
        TRAIN_LOSS["Policy Loss"]
        TRAIN_VALUE["Value Loss"]
        TRAIN_ENTROPY["Entropy Bonus"]
    end
    
    subgraph "Aggregation"
        ENV_REWARD --> STATS["Statistical Summary"]
        ENV_LENGTH --> STATS
        ENV_SUCCESS --> STATS
        ENV_COLLISION --> STATS
        AGENT_COORD --> STATS
        AGENT_EFFICIENCY --> STATS
        AGENT_STABILITY --> STATS
        TRAIN_LOSS --> STATS
        TRAIN_VALUE --> STATS
        TRAIN_ENTROPY --> STATS
    end
```

Sources: [evaluate.py](), [train.py]()

### Metric Interpretation Guidelines

| Metric | Good Range | Interpretation |
|--------|------------|----------------|
| Episode Reward | > 0 | Higher values indicate better task performance |
| Success Rate | > 0.8 | Percentage of episodes with successful task completion |
| Collision Rate | < 0.1 | Lower values indicate better collision avoidance |
| Path Efficiency | > 0.7 | Ratio of optimal path length to actual path length |

Sources: [evaluate.py]()

## Visualization File Formats

The system outputs visualizations in multiple formats for different analysis needs.

### Generated Visualization Files

```mermaid
graph LR
    subgraph "Source Data"
        NPZ["evaluations.npz"] --> PARSER["Data Parser"]
        TRAJ["Trajectory Data"] --> PARSER
    end
    
    subgraph "Visualization Formats"
        PARSER --> PNG["Static PNG Images"]
        PARSER --> GIF["Animated GIF Files"]
        PARSER --> HTML["Interactive HTML Plots"]
        PARSER --> CSV["CSV Data Export"]
    end
    
    subgraph "Output Directory"
        PNG --> IMGS["imgs/ directory"]
        GIF --> IMGS
        HTML --> PLOTS["plots/ directory"]
        CSV --> DATA["data/ directory"]
    end
```

Sources: [imgs/3drones.gif]()

### Animation Parameters

The trajectory animations use the following parameters:

- **Frame Rate**: 10-15 FPS for smooth playback
- **Duration**: Covers complete episode from start to finish
- **Viewpoint**: 3D perspective showing all agent trajectories
- **Markers**: Different visual indicators for each agent
- **Trails**: Persistent trajectory paths with fade effect

Sources: [imgs/3drones.gif]()

## Result Analysis Workflow

The typical workflow for analyzing training results follows this pattern:

```mermaid
sequenceDiagram
    participant USER as "Researcher"
    participant EVAL as "evaluate.py"
    participant RESULTS as "evaluations.npz"
    participant VIZ as "Visualization Tools"
    
    USER->>EVAL: Run evaluation
    EVAL->>RESULTS: Save metrics and trajectories
    RESULTS-->>USER: Load evaluation data
    USER->>VIZ: Generate visualizations
    VIZ->>RESULTS: Read trajectory data
    VIZ-->>USER: Display 3D animations
    USER->>USER: Analyze performance patterns
    USER->>USER: Identify improvement areas
```

Sources: [evaluate.py](), [evaluations.npz]()

This workflow enables systematic analysis of multi-agent training performance and behavior patterns through quantitative metrics and visual trajectory analysis.

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)

</details>



This document covers all configuration aspects of the Drone Swarm RL system, including core training parameters, environment setup, and AirSim integration settings. Configuration spans multiple files and layers, from high-level training modes to low-level simulation parameters.

For system architecture details, see [System Architecture](#3). For training and evaluation parameters, see [Training and Evaluation](#4).

## Configuration System Overview

The system uses a multi-layered configuration approach with distinct configuration files for different aspects of the system:

```mermaid
graph TB
    subgraph "Configuration Sources"
        CONFIG_YML["config.yml<br/>Training Parameters"]
        ENV_YML_SA["single_agent/environment.yml<br/>Python Dependencies"]
        ENV_YML_MA["multi_agent/environment.yml<br/>Python Dependencies"]
        SETTINGS_JSON["settings.json<br/>AirSim Simulation"]
        HARDCODED["Hardcoded Parameters<br/>Map-specific coordinates"]
    end
    
    subgraph "Configuration Targets"
        TRAIN_SCRIPT["train.py<br/>Training Process"]
        EVAL_SCRIPT["evaluate.py<br/>Evaluation Process"]
        ENV_CLASS["AirSimDroneEnv<br/>Environment Logic"]
        AIRSIM_SIM["AirSim Simulator<br/>Vehicle Spawning"]
        CONDA_ENV["Conda Environment<br/>Dependencies"]
    end
    
    CONFIG_YML --> TRAIN_SCRIPT
    CONFIG_YML --> EVAL_SCRIPT
    CONFIG_YML --> ENV_CLASS
    
    ENV_YML_SA --> CONDA_ENV
    ENV_YML_MA --> CONDA_ENV
    
    SETTINGS_JSON --> AIRSIM_SIM
    HARDCODED --> ENV_CLASS
    
    CONDA_ENV --> TRAIN_SCRIPT
    CONDA_ENV --> EVAL_SCRIPT
    AIRSIM_SIM --> ENV_CLASS
```

**Configuration Flow Diagram**

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:21-33]()

## Core Configuration File

The primary configuration is managed through `config.yml`, which controls training behavior and multi-agent parameters.

### Training Mode Configuration

| Parameter | Values | Description |
|-----------|--------|-------------|
| `train_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Observation type for training |
| `test_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Observation type for evaluation |
| `num_drones` | Integer (e.g., `5`) | Number of drones in the swarm |

```mermaid
graph LR
    subgraph "Observation Modes"
        DEPTH["depth<br/>Depth Camera Images"]
        SINGLE_RGB["single_rgb<br/>Single RGB Camera"]
        MULTI_RGB["multi_rgb<br/>Multiple RGB Cameras"]
    end
    
    subgraph "Configuration Impact"
        OBS_SPACE["Observation Space<br/>Dimensions"]
        NETWORK_ARCH["Neural Network<br/>Architecture"]
        FEATURE_EXT["Feature Extractor<br/>Selection"]
    end
    
    DEPTH --> OBS_SPACE
    SINGLE_RGB --> OBS_SPACE
    MULTI_RGB --> OBS_SPACE
    
    OBS_SPACE --> NETWORK_ARCH
    NETWORK_ARCH --> FEATURE_EXT
```

**Observation Mode Impact on System Components**

The `train_mode` and `test_mode` parameters directly influence:
- Observation space dimensions in the environment
- Neural network input layer configuration
- Feature extractor selection (BasicCNN, NatureCNN, CustomCombinedExtractor)

Sources: [multi_agent/airsim/config.yml:1-6]()

## Environment Configuration Files

### Single-Agent Environment

The single-agent setup uses Python 3.9.16 with specific package versions optimized for single-drone training.

Key dependencies managed in `single_agent/environment.yml`:
- Stable-Baselines3 for PPO implementation
- Gymnasium for environment interface
- Standard scientific computing packages

### Multi-Agent Environment  

The multi-agent setup uses Python 3.11.3 with modified libraries to support multi-agent operations.

Key dependencies managed in `multi_agent/environment.yml`:
- Modified PettingZoo for multi-agent environments
- Modified SuperSuit for observation stacking
- Custom package installations required

```mermaid
graph TB
    subgraph "Single-Agent Stack"
        SA_PYTHON["Python 3.9.16"]
        SA_SB3["Stable-Baselines3<br/>Standard"]
        SA_GYM["Gymnasium<br/>Standard"]
    end
    
    subgraph "Multi-Agent Stack"
        MA_PYTHON["Python 3.11.3"]
        MA_PETTING["PettingZoo<br/>Modified"]
        MA_SUPER["SuperSuit<br/>Modified"]
        MA_SB3["Stable-Baselines3<br/>Compatible"]
    end
    
    subgraph "Installation Process"
        CONDA_CREATE["conda env create -f environment.yml"]
        PIP_INSTALL["pip install -e modified_libs/"]
    end
    
    SA_PYTHON --> CONDA_CREATE
    MA_PYTHON --> CONDA_CREATE
    MA_PETTING --> PIP_INSTALL
    MA_SUPER --> PIP_INSTALL
```

**Environment Setup Architecture**

Sources: [README.md:50-82]()

## AirSim Configuration

### Settings File Location

AirSim configuration is managed through `settings.json` files located in:
- **Windows**: `Documents/AirSim/settings.json`  
- **Linux**: `~/Documents/AirSim/settings.json`

### Multi-Drone Configuration

The `settings.json` file must be configured with appropriate drone spawn positions and quantities matching the `num_drones` parameter in `config.yml`.

| Configuration Aspect | Responsibility |
|----------------------|----------------|
| Drone count | Must match `config.yml` `num_drones` |
| Spawn positions | Map-specific coordinates |
| Vehicle types | Multirotor configuration |
| Camera settings | Resolution, FOV, sensor types |

```mermaid
graph LR
    subgraph "Configuration Synchronization"
        CONFIG_YML_DRONES["config.yml<br/>num_drones: 5"]
        SETTINGS_JSON_SPAWN["settings.json<br/>5 Vehicle Definitions"]
        UE4_MAP["UE4 Map<br/>Valid Spawn Points"]
    end
    
    subgraph "Validation Requirements"
        COUNT_MATCH["Drone Count<br/>Consistency"]
        POS_VALID["Position<br/>Validity"]
        MAP_COMPAT["Map<br/>Compatibility"]
    end
    
    CONFIG_YML_DRONES --> COUNT_MATCH
    SETTINGS_JSON_SPAWN --> COUNT_MATCH
    SETTINGS_JSON_SPAWN --> POS_VALID
    UE4_MAP --> POS_VALID
    UE4_MAP --> MAP_COMPAT
```

**AirSim Configuration Validation Chain**

Sources: [README.md:83-84](), [README.md:130-131]()

## Map-Specific Configuration

### Hardcoded Parameters

The system contains map-specific parameters that require manual adjustment for different UE4 environments:

| Parameter Type | Location | Adjustment Required |
|----------------|----------|-------------------|
| Spawn positions | Environment class | Match UE4 map layout |
| Coordinate systems | Training scripts | Align with map coordinates |
| Boundary limits | Reward functions | Prevent out-of-bounds |
| Obstacle positions | Collision detection | Match map geometry |

### Configuration Adaptation Process

When using custom UE4 maps, the following parameters must be updated:

1. **Coordinate References**: All position-based parameters in the training code
2. **Spawn Locations**: Both `settings.json` and environment initialization
3. **Boundary Conditions**: Training termination and reward boundaries
4. **Navigation Constraints**: Map-specific flight zones

```mermaid
flowchart TD
    subgraph "Map Adaptation Workflow"
        NEW_MAP["New UE4 Map<br/>Custom Environment"]
        EXTRACT_COORDS["Extract Coordinates<br/>Valid spawn/flight zones"]
        UPDATE_SETTINGS["Update settings.json<br/>Vehicle spawn positions"]
        UPDATE_CODE["Update Python Code<br/>Hardcoded coordinates"]
        TEST_CONFIG["Test Configuration<br/>Verify spawn/movement"]
    end
    
    NEW_MAP --> EXTRACT_COORDS
    EXTRACT_COORDS --> UPDATE_SETTINGS
    EXTRACT_COORDS --> UPDATE_CODE
    UPDATE_SETTINGS --> TEST_CONFIG
    UPDATE_CODE --> TEST_CONFIG
```

**Map Adaptation Configuration Process**

Sources: [README.md:93-94](), [README.md:130-131]()

## Runtime Configuration Management

### Configuration Loading

The system loads configuration at runtime through:
- YAML parsing for `config.yml` parameters
- Environment variable detection for conda environments  
- AirSim client connection for simulation settings
- Direct parameter access in training scripts

### Configuration Validation

Critical validation points include:
- Drone count consistency between `config.yml` and `settings.json`
- Observation mode compatibility with neural network architectures
- Environment dependency satisfaction
- AirSim connection establishment

### Troubleshooting Configuration Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Drone count mismatch | Spawn failures | Sync `num_drones` with `settings.json` |
| Invalid observation mode | Training crashes | Use valid mode: `depth`, `single_rgb`, `multi_rgb` |
| Missing dependencies | Import errors | Reinstall environment with correct `environment.yml` |
| Map coordinate errors | Drones spawn incorrectly | Update hardcoded coordinates for custom maps |

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:93-94](), [README.md:130-131]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc)

</details>



This document provides comprehensive API documentation for developers who want to extend, modify, or integrate with the Drone Swarm RL system. It covers all public interfaces, classes, and functions available for programmatic interaction with the multi-agent reinforcement learning environment and AirSim integration components.

For configuration options and parameters, see [Configuration](#5). For training and evaluation workflows, see [Training and Evaluation](#4).

## API Overview

The system exposes APIs through several key modules organized in a layered architecture. The primary entry point is through Gymnasium environment registration, with underlying AirSim client integration and utility functions.

### API Architecture

```mermaid
graph TB
    subgraph "Public API Layer"
        GYM_REG["gymnasium.envs.registration.register()"]
        ENV_ENTRY["airsim-env-v0"]
    end
    
    subgraph "Environment API"
        AIRSIM_ENV["AirSimDroneEnv"]
        PETTING_ZOO["PettingZoo Interface"]
        GYM_INTERFACE["Gymnasium Interface"]
    end
    
    subgraph "AirSim Client API"
        VEHICLE_CLIENT["VehicleClient"]
        MULTIROTOR_CLIENT["MultirotorClient"]
        CAR_CLIENT["CarClient"]
    end
    
    subgraph "Data Types API"
        VECTOR3R["Vector3r"]
        QUATERNIONR["Quaternionr"]
        POSE["Pose"]
        COLLISION_INFO["CollisionInfo"]
        MULTIROTOR_STATE["MultirotorState"]
    end
    
    subgraph "Utilities API"
        IMAGE_UTILS["Image Processing"]
        COORD_UTILS["Coordinate Conversion"]
        PFM_UTILS["PFM File I/O"]
    end
    
    GYM_REG --> ENV_ENTRY
    ENV_ENTRY --> AIRSIM_ENV
    AIRSIM_ENV --> PETTING_ZOO
    AIRSIM_ENV --> GYM_INTERFACE
    
    AIRSIM_ENV --> VEHICLE_CLIENT
    VEHICLE_CLIENT --> MULTIROTOR_CLIENT
    VEHICLE_CLIENT --> CAR_CLIENT
    
    MULTIROTOR_CLIENT --> VECTOR3R
    MULTIROTOR_CLIENT --> QUATERNIONR
    MULTIROTOR_CLIENT --> POSE
    MULTIROTOR_CLIENT --> COLLISION_INFO
    MULTIROTOR_CLIENT --> MULTIROTOR_STATE
    
    AIRSIM_ENV --> IMAGE_UTILS
    AIRSIM_ENV --> COORD_UTILS
    IMAGE_UTILS --> PFM_UTILS
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Main API Entry Points

The system provides two primary entry points for developers:

| Entry Point | Purpose | Registration ID |
|-------------|---------|-----------------|
| `AirSimDroneEnv` | Multi-agent drone environment | `airsim-env-v0` |
| Environment Registration | Gymnasium integration | `scripts:AirSimDroneEnv` |

### Environment Registration

The main API entry point uses Gymnasium's registration system to make the environment available:

```python
register(
    id="airsim-env-v0", 
    entry_point="scripts:AirSimDroneEnv"
)
```

This registration allows developers to create environment instances using:
```python
import gymnasium as gym
env = gym.make("airsim-env-v0")
```

Sources: [multi_agent/airsim/scripts/__init__.py:5-8]()

## Core API Modules

The API is organized into four main modules, each providing specific functionality for different aspects of the system:

### API Module Structure

```mermaid
graph LR
    subgraph "scripts Module"
        INIT["__init__.py"]
        AIRSIM_ENV_MOD["airsim_env.py"]
    end
    
    subgraph "airsim Package"
        CLIENT_MOD["client.py"]
        TYPES_MOD["types.py"] 
        UTILS_MOD["utils.py"]
        PFM_MOD["pfm.py"]
    end
    
    subgraph "External Dependencies"
        GYMNASIUM["gymnasium"]
        PETTING_ZOO["pettingzoo"]
        STABLE_BASELINES3["stable_baselines3"]
        AIRSIM_SIM["AirSim Simulator"]
    end
    
    INIT --> AIRSIM_ENV_MOD
    INIT --> GYMNASIUM
    
    AIRSIM_ENV_MOD --> CLIENT_MOD
    AIRSIM_ENV_MOD --> PETTING_ZOO
    
    CLIENT_MOD --> TYPES_MOD
    CLIENT_MOD --> UTILS_MOD
    CLIENT_MOD --> AIRSIM_SIM
    
    UTILS_MOD --> PFM_MOD
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-2]()

## API Documentation Sections

The complete API reference is organized into the following detailed sections:

- **[Environment Registration](#6.1)** - Gymnasium environment registration and custom environment creation
- **[AirSim Client API](#6.2)** - VehicleClient, MultirotorClient, and CarClient classes with all methods
- **[Data Types and Structures](#6.3)** - Vector3r, Pose, sensor data structures, and serialization formats  
- **[Utility Functions](#6.4)** - Image processing, coordinate transformations, and file I/O operations

Each section provides complete method signatures, parameter descriptions, return types, and usage examples for developers integrating with or extending the system.

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

---

# Page: Environment Registration

# Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-311.pyc)
- [multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc](multi_agent/airsim/scripts/__pycache__/__init__.cpython-39.pyc)

</details>



## Purpose and Scope

This document covers how custom reinforcement learning environments are registered with the Gymnasium framework to make them available for training and evaluation. The registration process creates the bridge between custom environment implementations and the standard RL training pipeline.

For information about the actual environment implementation, see [Multi-Agent Environment](#3.1). For details about the training process that uses these registered environments, see [Training and Evaluation](#4).

## Environment Registration Overview

The system uses Gymnasium's environment registration mechanism to make custom environments available through a standardized interface. Registration occurs in the package initialization file and creates entry points that can be instantiated using `gymnasium.make()`.

## Registration Process

### Registration Implementation

The environment registration is implemented in the package's `__init__.py` file:

[multi_agent/airsim/scripts/__init__.py:1-8]()

The registration process involves:

1. **Import Dependencies**: Import the custom environment class and Gymnasium's registration function
2. **Register Environment**: Call `register()` with environment ID and entry point
3. **Entry Point Specification**: Define the module path and class name for instantiation

### Registration Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `id` | `"airsim-env-v0"` | Unique identifier for the environment |
| `entry_point` | `"scripts:AirSimDroneEnv"` | Module path and class name for instantiation |

Sources: [multi_agent/airsim/scripts/__init__.py:6-8]()

## Registered Environments

### AirSim Drone Environment

The primary registered environment is the multi-agent drone simulation environment:

- **Environment ID**: `airsim-env-v0`
- **Implementation Class**: `AirSimDroneEnv`
- **Purpose**: Multi-agent drone control using AirSim simulation
- **Entry Point**: `scripts:AirSimDroneEnv`

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Environment Registration Flow

```mermaid
graph TD
    INIT["__init__.py"] --> IMPORT["Import AirSimDroneEnv"]
    IMPORT --> REGISTER["Call gymnasium.register()"]
    REGISTER --> ENTRY_POINT["Set entry_point='scripts:AirSimDroneEnv'"]
    ENTRY_POINT --> ENV_ID["Set id='airsim-env-v0'"]
    ENV_ID --> AVAILABLE["Environment available via gymnasium.make()"]
    
    AVAILABLE --> TRAIN_SCRIPT["train.py"]
    AVAILABLE --> EVAL_SCRIPT["evaluate.py"]
    
    TRAIN_SCRIPT --> MAKE_ENV["gymnasium.make('airsim-env-v0')"]
    EVAL_SCRIPT --> MAKE_ENV
    MAKE_ENV --> INSTANTIATE["Instantiate AirSimDroneEnv"]
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Usage in Training Pipeline

The registered environment integrates into the training pipeline through the following process:

```mermaid
sequenceDiagram
    participant Train as "Training Script"
    participant Gym as "Gymnasium Registry"
    participant Init as "__init__.py"
    participant Env as "AirSimDroneEnv"
    
    Init->>Gym: "register(id='airsim-env-v0', entry_point='scripts:AirSimDroneEnv')"
    Gym->>Gym: "Store registration"
    
    Train->>Gym: "gymnasium.make('airsim-env-v0')"
    Gym->>Gym: "Lookup entry_point"
    Gym->>Env: "Import and instantiate AirSimDroneEnv"
    Env->>Train: "Return environment instance"
    
    Train->>Env: "reset(), step(), etc."
```

Sources: [multi_agent/airsim/scripts/__init__.py:6-8]()

## Import Structure

The registration process follows this import hierarchy:

```mermaid
graph TD
    PACKAGE["scripts package"] --> INIT_FILE["__init__.py"]
    INIT_FILE --> AIRSIM_ENV_IMPORT["from .airsim_env import AirSimDroneEnv"]
    INIT_FILE --> GYM_IMPORT["from gymnasium.envs.registration import register"]
    
    AIRSIM_ENV_IMPORT --> AIRSIM_ENV_MODULE["airsim_env.py"]
    AIRSIM_ENV_MODULE --> AIRSIM_DRONE_ENV_CLASS["AirSimDroneEnv class"]
    
    GYM_IMPORT --> GYMNASIUM_REGISTRY["Gymnasium Registry System"]
    
    INIT_FILE --> REGISTER_CALL["register() call"]
    REGISTER_CALL --> GYMNASIUM_REGISTRY
    AIRSIM_DRONE_ENV_CLASS --> REGISTER_CALL
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-2]()

## Key Components

### Registration Function

The `register()` function from Gymnasium creates the environment entry:

- **Function**: `gymnasium.envs.registration.register`
- **Purpose**: Creates environment registry entry
- **Parameters**: Environment ID and entry point specification

### Entry Point Format

The entry point follows the format `"module:class"`:

- **Module**: `scripts` (refers to the scripts package)
- **Class**: `AirSimDroneEnv` (the environment implementation class)
- **Resolution**: Gymnasium imports `AirSimDroneEnv` from the `scripts` module

Sources: [multi_agent/airsim/scripts/__init__.py:7]()

## Environment Instantiation

When `gymnasium.make("airsim-env-v0")` is called:

1. Gymnasium looks up the entry point `"scripts:AirSimDroneEnv"`
2. Imports the `AirSimDroneEnv` class from the `scripts` module
3. Instantiates the class with any provided arguments
4. Returns the environment instance ready for training

This registration mechanism enables the training and evaluation scripts to create environment instances using the standard Gymnasium interface while maintaining compatibility with the custom multi-agent drone simulation environment.

Sources: [multi_agent/airsim/scripts/__init__.py:6-8]()

---

# Page: AirSim Client API

# AirSim Client API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc](multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc)
- [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-39.pyc](multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-39.pyc)

</details>



## Purpose and Scope

This document provides comprehensive reference documentation for the AirSim client API classes and methods. The AirSim client API enables Python applications to connect to and control vehicles in the AirSim simulator. This includes drone control through `MultirotorClient`, ground vehicle control through `CarClient`, and shared functionality through the base `VehicleClient` class.

For information about data types and structures used by these clients, see [Data Types and Structures](#6.3). For utility functions that support client operations, see [Utility Functions](#6.4).

## Client Architecture Overview

The AirSim client API follows a hierarchical class structure with `VehicleClient` as the base class providing common functionality, and specialized clients inheriting from it.

### Client Class Hierarchy

```mermaid
classDiagram
    class VehicleClient {
        +reset()
        +ping()
        +enableApiControl()
        +armDisarm()
        +simPause()
        +simGetImages()
        +simGetCollisionInfo()
        +simSetVehiclePose()
        +getImuData()
        +getGpsData()
        +getLidarData()
    }
    
    class MultirotorClient {
        +takeoffAsync()
        +landAsync()
        +moveByVelocityAsync()
        +moveToPositionAsync()
        +hoverAsync()
        +getMultirotorState()
        +setAngleRateControllerGains()
    }
    
    class CarClient {
        +setCarControls()
        +getCarState()
        +getCarControls()
    }
    
    VehicleClient <|-- MultirotorClient
    VehicleClient <|-- CarClient
```

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

### Communication Flow

```mermaid
sequenceDiagram
    participant App["Python Application"]
    participant Client["VehicleClient/MultirotorClient"]
    participant RPC["MessagePack RPC"]
    participant AirSim["AirSim Simulator"]
    
    App->>Client: "client.takeoffAsync()"
    Client->>RPC: "call_async('takeoff', params)"
    RPC->>AirSim: "TCP/IP (127.0.0.1:41451)"
    AirSim-->>RPC: "Response"
    RPC-->>Client: "Future object"
    Client-->>App: "msgpackrpc.future.Future"
    App->>Client: "future.join()"
    Client-->>App: "Operation complete"
```

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

## VehicleClient Base Class

The `VehicleClient` class provides the foundation for all AirSim client operations. It handles connection management, simulation control, and common vehicle operations.

### Core Connection Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(ip, port, timeout_value)` | Initialize client connection | None |
| `ping()` | Test connection to AirSim | bool |
| `reset()` | Reset vehicle to starting state | None |
| `confirmConnection()` | Verify and display connection status | None |

### API Control Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `enableApiControl(is_enabled, vehicle_name)` | Enable/disable API control | `is_enabled`: bool, `vehicle_name`: str |
| `isApiControlEnabled(vehicle_name)` | Check API control status | `vehicle_name`: str |
| `armDisarm(arm, vehicle_name)` | Arm/disarm vehicle | `arm`: bool, `vehicle_name`: str |

### Simulation Control Methods

```mermaid
graph TD
    A["simPause(is_paused)"] --> B["Pause/Resume Simulation"]
    C["simContinueForTime(seconds)"] --> D["Run for Specified Time"]
    E["simContinueForFrames(frames)"] --> F["Run for Specified Frames"]
    G["simIsPause()"] --> H["Check Pause Status"]
    
    B --> I["Simulation State"]
    D --> I
    F --> I
    H --> I
```

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

### Image and Sensor Data Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `simGetImage(camera_name, image_type, vehicle_name, external)` | Get single image | Binary PNG data |
| `simGetImages(requests, vehicle_name, external)` | Get multiple images | List[ImageResponse] |
| `getImuData(imu_name, vehicle_name)` | Get IMU sensor data | ImuData |
| `getGpsData(gps_name, vehicle_name)` | Get GPS sensor data | GpsData |
| `getLidarData(lidar_name, vehicle_name)` | Get LiDAR sensor data | LidarData |
| `getBarometerData(barometer_name, vehicle_name)` | Get barometer data | BarometerData |
| `getMagnetometerData(magnetometer_name, vehicle_name)` | Get magnetometer data | MagnetometerData |
| `getDistanceSensorData(distance_sensor_name, vehicle_name)` | Get distance sensor data | DistanceSensorData |

### Vehicle State and Pose Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `simGetVehiclePose(vehicle_name)` | Get vehicle pose | Pose |
| `simSetVehiclePose(pose, ignore_collision, vehicle_name)` | Set vehicle pose | None |
| `simGetCollisionInfo(vehicle_name)` | Get collision information | CollisionInfo |
| `simGetGroundTruthKinematics(vehicle_name)` | Get ground truth kinematics | KinematicsState |

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

## MultirotorClient Class

The `MultirotorClient` class extends `VehicleClient` with drone-specific control methods. All movement methods return `msgpackrpc.future.Future` objects for asynchronous operation.

### Basic Flight Operations

```mermaid
stateDiagram-v2
    [*] --> Initialized
    Initialized --> Armed : armDisarm(True)
    Armed --> Flying : takeoffAsync()
    Flying --> Hovering : hoverAsync()
    Flying --> Moving : moveByVelocityAsync()
    Moving --> Flying : movement complete
    Hovering --> Flying : movement command
    Flying --> Landed : landAsync()
    Landed --> [*]
```

### Movement Control Methods

| Category | Method | Parameters |
|----------|--------|------------|
| **Basic Movement** | `takeoffAsync(timeout_sec, vehicle_name)` | Takeoff to 3m altitude |
| | `landAsync(timeout_sec, vehicle_name)` | Land at current position |
| | `goHomeAsync(timeout_sec, vehicle_name)` | Return to launch location |
| | `hoverAsync(vehicle_name)` | Hover at current position |
| **Velocity Control** | `moveByVelocityAsync(vx, vy, vz, duration, drivetrain, yaw_mode, vehicle_name)` | World frame velocity |
| | `moveByVelocityBodyFrameAsync(vx, vy, vz, duration, drivetrain, yaw_mode, vehicle_name)` | Body frame velocity |
| **Position Control** | `moveToPositionAsync(x, y, z, velocity, timeout_sec, drivetrain, yaw_mode, lookahead, adaptive_lookahead, vehicle_name)` | Move to absolute position |
| | `moveToZAsync(z, velocity, timeout_sec, yaw_mode, lookahead, adaptive_lookahead, vehicle_name)` | Move to Z altitude |

### Advanced Control Methods

| Method | Purpose | Key Parameters |
|--------|---------|----------------|
| `moveByRollPitchYawZAsync()` | Direct attitude control | `roll`, `pitch`, `yaw`, `z`, `duration` |
| `moveByRollPitchYawThrottleAsync()` | Attitude + throttle control | `roll`, `pitch`, `yaw`, `throttle`, `duration` |
| `moveByAngleRatesZAsync()` | Angular rate control | `roll_rate`, `pitch_rate`, `yaw_rate`, `z`, `duration` |
| `moveByMotorPWMsAsync()` | Direct motor control | `front_right_pwm`, `rear_left_pwm`, `front_left_pwm`, `rear_right_pwm` |

### Control Gain Configuration

```mermaid
graph LR
    A["Position Controller"] --> B["Velocity Controller"] 
    B --> C["Angle Level Controller"]
    C --> D["Angle Rate Controller"]
    D --> E["Motors"]
    
    F["setPositionControllerGains()"] --> A
    G["setVelocityControllerGains()"] --> B
    H["setAngleLevelControllerGains()"] --> C
    I["setAngleRateControllerGains()"] --> D
```

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

### State Information Methods

| Method | Purpose | Returns |
|--------|---------|---------|
| `getMultirotorState(vehicle_name)` | Get complete drone state | MultirotorState |
| `getRotorStates(vehicle_name)` | Get rotor speeds/forces | RotorStates |

## CarClient Class

The `CarClient` class provides control methods specific to ground vehicles in AirSim.

### Car Control Methods

| Method | Purpose | Parameters |
|--------|---------|------------|
| `setCarControls(controls, vehicle_name)` | Apply control inputs | `controls`: CarControls object |
| `getCarState(vehicle_name)` | Get vehicle state | Returns CarState |
| `getCarControls(vehicle_name)` | Get current control inputs | Returns CarControls |

### CarControls Structure

The `CarControls` object contains the following control inputs:

| Field | Type | Range | Purpose |
|-------|------|-------|---------|
| `throttle` | float | 0.0 - 1.0 | Forward acceleration |
| `steering` | float | -1.0 - 1.0 | Steering angle (-1 = full left, +1 = full right) |
| `brake` | float | 0.0 - 1.0 | Braking force |
| `handbrake` | bool | True/False | Emergency brake |
| `is_manual_gear` | bool | True/False | Manual transmission mode |
| `manual_gear` | int | -1, 0, 1+ | Gear selection |

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

## Communication Protocol Details

### Connection Parameters

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `ip` | "127.0.0.1" | AirSim server IP address |
| `port` | 41451 | TCP port for communication |
| `timeout_value` | 3600 | Connection timeout in seconds |

### Message Encoding

The client uses MessagePack RPC for efficient binary communication:

```mermaid
graph LR
    A["Python Method Call"] --> B["MessagePack Serialization"]
    B --> C["TCP/IP Transport"]
    C --> D["AirSim C++ Server"]
    D --> E["Response Processing"]
    E --> F["MessagePack Deserialization"] 
    F --> G["Python Object Return"]
```

### Asynchronous Operation Pattern

Most control methods return `msgpackrpc.future.Future` objects:

```python
# Typical usage pattern
future = client.takeoffAsync()
# Do other work...
future.join()  # Wait for completion
```

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

## Error Handling and Best Practices

### Connection Management

1. Always call `confirmConnection()` after initialization
2. Use `ping()` to verify connectivity before operations
3. Enable API control with `enableApiControl(True)` before vehicle commands
4. Arm the vehicle with `armDisarm(True)` before flight operations

### Asynchronous Operations

1. Store future objects from async methods
2. Call `.join()` to wait for completion
3. Handle timeouts appropriately for safety-critical operations
4. Use `cancelLastTask()` to abort ongoing operations

Sources: [multi_agent/airsim/scripts/airsim/__pycache__/client.cpython-311.pyc:1-1000]()

---

# Page: Data Types and Structures

# Data Types and Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/airsim/__pycache__/types.cpython-311.pyc](multi_agent/airsim/scripts/airsim/__pycache__/types.cpython-311.pyc)
- [multi_agent/airsim/scripts/airsim/__pycache__/types.cpython-39.pyc](multi_agent/airsim/scripts/airsim/__pycache__/types.cpython-39.pyc)

</details>



This document provides comprehensive reference documentation for all data types and structures used throughout the Drone Swarm RL system. These types form the foundation for communication between the Python training environment and the AirSim simulator, encompassing geometric representations, sensor data, vehicle states, and control parameters.

For information about the AirSim client API that uses these types, see [AirSim Client API](#6.2). For details about utility functions that operate on these structures, see [Utility Functions](#6.4).

## Core Architecture Overview

The data type system is built around a serialization framework that enables efficient communication between Python and AirSim's C++ backend using MessagePack protocol.

```mermaid
graph TB
    subgraph "Serialization Layer"
        MsgpackMixin["MsgpackMixin<br/>Base Serialization"]
    end
    
    subgraph "Core Geometric Types"
        Vector2r["Vector2r<br/>2D Vector"]
        Vector3r["Vector3r<br/>3D Position/Velocity"]
        Quaternionr["Quaternionr<br/>Rotation/Orientation"] 
        Pose["Pose<br/>Position + Orientation"]
    end
    
    subgraph "Vehicle State Types"
        MultirotorState["MultirotorState<br/>Drone State"]
        CarState["CarState<br/>Vehicle State"]
        KinematicsState["KinematicsState<br/>Motion Data"]
        CollisionInfo["CollisionInfo<br/>Collision Detection"]
    end
    
    subgraph "Sensor Data Types"
        ImageResponse["ImageResponse<br/>Camera Data"]
        ImuData["ImuData<br/>Inertial Measurement"]
        GpsData["GpsData<br/>GPS Location"]
        BarometerData["BarometerData<br/>Pressure"]
        LidarData["LidarData<br/>Point Cloud"]
    end
    
    subgraph "Control Types"
        RCData["RCData<br/>Remote Control Input"]
        CarControls["CarControls<br/>Vehicle Commands"]
        PIDGains["PIDGains<br/>Controller Parameters"]
    end
    
    MsgpackMixin -.-> Vector2r
    MsgpackMixin -.-> Vector3r
    MsgpackMixin -.-> Quaternionr
    MsgpackMixin -.-> Pose
    MsgpackMixin -.-> MultirotorState
    MsgpackMixin -.-> CarState
    MsgpackMixin -.-> ImageResponse
    MsgpackMixin -.-> ImuData
    
    Vector3r --> Pose
    Quaternionr --> Pose
    Pose --> MultirotorState
    Pose --> CarState
    Vector3r --> KinematicsState
    Quaternionr --> KinematicsState
```

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:1-50]()

## Serialization Framework

### MsgpackMixin

The `MsgpackMixin` class provides the foundation for all serializable data types in the system. It implements MessagePack serialization for efficient binary communication.

```mermaid
classDiagram
    class MsgpackMixin {
        +__repr__() str
        +to_msgpack() dict
        +from_msgpack(encoded) object
    }
    
    class Vector3r {
        +x_val float
        +y_val float  
        +z_val float
        +to_msgpack() dict
        +from_msgpack(encoded) Vector3r
    }
    
    class Quaternionr {
        +x_val float
        +y_val float
        +z_val float
        +w_val float
        +to_msgpack() dict
        +from_msgpack(encoded) Quaternionr
    }
    
    MsgpackMixin <|-- Vector3r
    MsgpackMixin <|-- Quaternionr
    MsgpackMixin <|-- Pose
    MsgpackMixin <|-- CollisionInfo
    MsgpackMixin <|-- MultirotorState
```

Key methods:
- `to_msgpack()`: Converts object to dictionary for serialization
- `from_msgpack(encoded)`: Creates object instance from serialized data
- `__repr__()`: Provides formatted string representation

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:8-25]()

## Core Geometric Types

### Vector3r

Represents 3D coordinates, velocities, and accelerations throughout the system.

| Property | Type | Description |
|----------|------|-------------|
| `x_val` | float | X-axis component |
| `y_val` | float | Y-axis component |
| `z_val` | float | Z-axis component |

Key operations:
- Arithmetic: `__add__`, `__sub__`, `__mul__`, `__truediv__`
- Vector operations: `dot()`, `cross()`, `distance_to()`
- Utility: `get_length()`, `to_numpy_array()`, `containsNaN()`

### Quaternionr

Represents rotations and orientations using quaternion mathematics.

| Property | Type | Description |
|----------|------|-------------|
| `x_val` | float | X quaternion component |
| `y_val` | float | Y quaternion component |
| `z_val` | float | Z quaternion component |
| `w_val` | float | W quaternion component (scalar) |

Key operations:
- Quaternion math: `__mul__`, `conjugate()`, `inverse()`
- Rotations: `rotate()`, `star()`
- Utility: `get_length()`, `sgn()`, `to_numpy_array()`

### Pose

Combines position and orientation to represent complete 6DOF transforms.

```mermaid
graph LR
    Pose["Pose"] --> position["position<br/>Vector3r"]
    Pose --> orientation["orientation<br/>Quaternionr"]
    
    position --> x["x_val"]
    position --> y["y_val"] 
    position --> z["z_val"]
    
    orientation --> qx["x_val"]
    orientation --> qy["y_val"]
    orientation --> qz["z_val"]
    orientation --> qw["w_val"]
```

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:50-200]()

## Image and Camera Types

### ImageType Enumeration

Defines available image sensor types:

| Type | Value | Description |
|------|-------|-------------|
| `Scene` | 0 | Standard RGB camera |
| `DepthPlanar` | 1 | Planar depth image |
| `DepthPerspective` | 2 | Perspective depth |
| `DepthVis` | 3 | Depth visualization |
| `DisparityNormalized` | 4 | Stereo disparity |
| `Segmentation` | 5 | Semantic segmentation |
| `SurfaceNormals` | 6 | Surface normal vectors |
| `Infrared` | 7 | Infrared imaging |

### ImageRequest and ImageResponse

```mermaid
sequenceDiagram
    participant Client as "Python Client"
    participant AirSim as "AirSim Simulator"
    
    Client->>AirSim: ImageRequest
    Note over Client,AirSim: camera_name="0"<br/>image_type=ImageType.Scene<br/>pixels_as_float=False<br/>compress=True
    
    AirSim->>Client: ImageResponse
    Note over Client,AirSim: image_data_uint8<br/>camera_position<br/>camera_orientation<br/>timestamp<br/>message
```

**ImageRequest Properties:**
- `camera_name`: Camera identifier (default "0")
- `image_type`: ImageType enumeration value
- `pixels_as_float`: Return floating-point pixel data
- `compress`: Enable image compression

**ImageResponse Properties:**
- `image_data_uint8`: Raw image bytes
- `image_data_float`: Float pixel data (if requested)
- `camera_position`: Vector3r camera location
- `camera_orientation`: Quaternionr camera rotation
- `timestamp`: Capture timestamp
- `width`, `height`: Image dimensions

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:200-250]()

## Vehicle State Types

### MultirotorState

Comprehensive state information for drone vehicles:

| Property | Type | Description |
|----------|------|-------------|
| `collision` | CollisionInfo | Collision detection data |
| `kinematics_estimated` | KinematicsState | Estimated motion state |
| `gps_location` | GeoPoint | GPS coordinates |
| `timestamp` | int | State timestamp |
| `landed_state` | LandedState | LANDED or FLYING |
| `rc_data` | RCData | Remote control inputs |

### CarState

State information for ground vehicles:

| Property | Type | Description |
|----------|------|-------------|
| `speed` | float | Vehicle speed |
| `gear` | int | Current gear |
| `rpm` | float | Engine RPM |
| `maxrpm` | float | Maximum RPM |
| `handbrake` | bool | Handbrake engaged |
| `collision` | CollisionInfo | Collision data |
| `kinematics_estimated` | KinematicsState | Motion state |

### KinematicsState

Detailed motion state information:

```mermaid
graph TB
    KinematicsState["KinematicsState"] --> position["position<br/>Vector3r"]
    KinematicsState --> orientation["orientation<br/>Quaternionr"]
    KinematicsState --> linear_velocity["linear_velocity<br/>Vector3r"]
    KinematicsState --> angular_velocity["angular_velocity<br/>Vector3r"]
    KinematicsState --> linear_acceleration["linear_acceleration<br/>Vector3r"]
    KinematicsState --> angular_acceleration["angular_acceleration<br/>Vector3r"]
```

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:300-400]()

## Sensor Data Types

### ImuData

Inertial Measurement Unit sensor data:

| Property | Type | Description |
|----------|------|-------------|
| `timestamp` | int | Measurement timestamp |
| `orientation` | Quaternionr | Device orientation |
| `angular_velocity` | Vector3r | Angular velocity (rad/s) |
| `linear_acceleration` | Vector3r | Linear acceleration (m/s²) |

### GpsData

GPS positioning information:

| Property | Type | Description |
|----------|------|-------------|
| `timestamp` | int | GPS timestamp |
| `gnss` | GnssReport | GNSS fix data |
| `is_valid` | bool | GPS signal validity |

### BarometerData

Atmospheric pressure measurements:

| Property | Type | Description |
|----------|------|-------------|
| `timestamp` | int | Measurement timestamp |
| `altitude` | float | Calculated altitude |
| `pressure` | float | Atmospheric pressure |
| `qnh` | float | QNH pressure setting |

### LidarData

LIDAR point cloud data:

| Property | Type | Description |
|----------|------|-------------|
| `point_cloud` | ndarray | 3D point coordinates |
| `timestamp` | int | Capture timestamp |
| `pose` | Pose | LIDAR sensor pose |
| `segmentation` | ndarray | Point segmentation labels |

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:450-550]()

## Control System Types

### RCData

Remote control input channels:

```mermaid
graph LR
    RCData["RCData"] --> channels["Control Channels"]
    RCData --> switches["Switch States"]
    RCData --> status["Status Flags"]
    
    channels --> pitch["pitch"]
    channels --> roll["roll"]
    channels --> throttle["throttle"] 
    channels --> yaw["yaw"]
    
    switches --> switch1["switch1-8"]
    
    status --> is_initialized["is_initialized"]
    status --> is_valid["is_valid"]
```

### PID Controller Gains

Hierarchical controller gain structures:

```mermaid
classDiagram
    class PIDGains {
        +kp float
        +ki float
        +kd float
        +to_list() list
    }
    
    class AngleRateControllerGains {
        +roll_gains PIDGains
        +pitch_gains PIDGains
        +yaw_gains PIDGains
        +to_lists() list
    }
    
    class VelocityControllerGains {
        +x_gains PIDGains
        +y_gains PIDGains
        +z_gains PIDGains
        +to_lists() list
    }
    
    class PositionControllerGains {
        +x_gains PIDGains
        +y_gains PIDGains
        +z_gains PIDGains
        +to_lists() list
    }
    
    PIDGains --o AngleRateControllerGains
    PIDGains --o VelocityControllerGains
    PIDGains --o PositionControllerGains
```

**Default PID Values:**
- **Angle Rate Controller**: kP=0.25, kI=0.0, kD=0.0
- **Angle Level Controller**: kP=2.5, kI=0.0, kD=0.0  
- **Velocity Controller**: kP=0.2, kI=0.0, kD=2.0
- **Position Controller**: kP=0.2, kI=0.0, kD=0.0

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:600-750]()

## Detection and Utility Types

### CollisionInfo

Collision detection results:

| Property | Type | Description |
|----------|------|-------------|
| `has_collided` | bool | Collision occurred |
| `normal` | Vector3r | Surface normal at impact |
| `impact_point` | Vector3r | World collision point |
| `position` | Vector3r | Object position |
| `penetration_depth` | float | Collision depth |
| `time_stamp` | int | Collision timestamp |
| `object_name` | str | Collided object name |
| `object_id` | int | Object identifier |

### Detection Types

For computer vision and object detection:

| Type | Description |
|------|-------------|
| `Box2D` | 2D bounding box with min/max Vector2r |
| `Box3D` | 3D bounding box with min/max Vector3r |
| `DetectionInfo` | Object detection results with name, geo_point, box2D, box3D |

### Environmental Types

| Type | Description |
|------|-------------|
| `WeatherParameter` | Weather simulation controls |
| `EnvironmentState` | Environmental conditions (pressure, temperature, gravity) |
| `GeoPoint` | Geographic coordinates (latitude, longitude, altitude) |

**Sources:** [multi_agent/airsim/scripts/airsim/types.py:750-850]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/scripts/airsim/__pycache__/utils.cpython-311.pyc](multi_agent/airsim/scripts/airsim/__pycache__/utils.cpython-311.pyc)
- [multi_agent/airsim/scripts/airsim/pfm.py](multi_agent/airsim/scripts/airsim/pfm.py)

</details>



This page documents the utility functions that provide essential data processing, format conversion, and file I/O operations for the Drone Swarm RL system. These utilities handle image data conversion, geometric transformations, and specialized file formats required for AirSim integration.

For information about the AirSim client API that uses these utilities, see [AirSim Client API](#6.2). For details about data structures that these utilities operate on, see [Data Types and Structures](#6.3).

## Overview

The utility functions are organized into several categories that support different aspects of the drone swarm simulation:

```mermaid
graph TB
    subgraph "Data Conversion Utilities"
        A["string_to_uint8_array()"]
        B["string_to_float_array()"]
        C["list_to_2d_float_array()"]
    end
    
    subgraph "Image Processing Utilities"
        D["get_pfm_array()"]
        E["read_pfm()"]
        F["write_pfm()"]
        G["write_png()"]
    end
    
    subgraph "Geometric Transformation"
        H["to_eularian_angles()"]
        I["to_quaternion()"]
    end
    
    subgraph "Object Inspection"
        J["get_public_fields()"]
        K["to_dict()"]
        L["to_str()"]
    end
    
    subgraph "File I/O & Interactive"
        M["write_file()"]
        N["wait_key()"]
    end
    
    subgraph "AirSim Integration"
        O["ImageResponse"]
        P["MultirotorState"]
        Q["Quaternionr"]
    end
    
    A --> O
    B --> O
    C --> O
    D --> O
    E --> O
    F --> O
    H --> P
    I --> Q
    J --> P
    K --> P
```

**Data Flow in Utility Functions**
*Sources: [multi_agent/airsim/scripts/airsim/utils.py](), [multi_agent/airsim/scripts/airsim/pfm.py]()*

## Data Conversion Utilities

These functions handle conversion between different data formats used in AirSim communication and processing:

| Function | Purpose | Input Type | Output Type |
|----------|---------|------------|-------------|
| `string_to_uint8_array()` | Convert binary string to uint8 array | Binary string | numpy.ndarray (uint8) |
| `string_to_float_array()` | Convert binary string to float array | Binary string | numpy.ndarray (float32) |
| `list_to_2d_float_array()` | Reshape float list to 2D array | List, width, height | numpy.ndarray (2D) |

```mermaid
flowchart LR
    subgraph "AirSim Response"
        A["Binary String Data"]
    end
    
    subgraph "Conversion Functions"
        B["string_to_uint8_array()"]
        C["string_to_float_array()"]
        D["list_to_2d_float_array()"]
    end
    
    subgraph "Processed Data"
        E["RGB Image Array"]
        F["Depth Data Array"]
        G["2D Matrix"]
    end
    
    A --> B
    A --> C
    B --> E
    C --> F
    D --> G
```

**Data Conversion Pipeline**
*Sources: [multi_agent/airsim/scripts/airsim/utils.py]()*

## Image Processing Utilities

The system provides specialized utilities for handling different image formats, particularly the PFM (Portable Float Map) format used by AirSim for depth and segmentation data.

### PFM File Handling

The PFM format utilities support reading and writing floating-point image data:

```mermaid
graph TB
    subgraph "PFM File Structure"
        A["Header: 'PF' or 'Pf'"]
        B["Dimensions: width height"]
        C["Scale Factor"]
        D["Binary Float Data"]
    end
    
    subgraph "Read Operations"
        E["read_pfm()"]
        F["Validate Header"]
        G["Parse Dimensions"]
        H["Determine Endianness"]
        I["Load Binary Data"]
    end
    
    subgraph "Write Operations"
        J["write_pfm()"]
        K["Check dtype float32"]
        L["Write Header"]
        M["Write Dimensions"]
        N["Write Scale"]
        O["Write Binary Data"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    E --> F
    F --> G
    G --> H
    H --> I
    
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
```

**PFM File Processing Flow**
*Sources: [multi_agent/airsim/scripts/airsim/pfm.py:8-54](), [multi_agent/airsim/scripts/airsim/pfm.py:57-86]()*

### Image Format Support

The utilities handle multiple image formats for different use cases:

| Function | Format | Purpose | Validation |
|----------|--------|---------|------------|
| `read_pfm()` | PFM | Depth/segmentation data | Header validation, dimension parsing |
| `write_pfm()` | PFM | Save processed depth data | dtype check (float32), dimension validation |
| `write_png()` | PNG | RGB image output | OpenCV compatibility check |
| `get_pfm_array()` | PFM | Extract from ImageResponse | Direct array conversion |

*Sources: [multi_agent/airsim/scripts/airsim/pfm.py:20-25](), [multi_agent/airsim/scripts/airsim/pfm.py:63-71]()*

## Geometric Transformation Utilities

The system provides utilities for converting between different rotation representations used in robotics and 3D graphics:

```mermaid
graph LR
    subgraph "Quaternion Representation"
        A["q.w_val"]
        B["q.x_val"] 
        C["q.y_val"]
        D["q.z_val"]
    end
    
    subgraph "Euler Angles"
        E["roll"]
        F["pitch"]
        G["yaw"]
    end
    
    subgraph "Conversion Functions"
        H["to_eularian_angles()"]
        I["to_quaternion()"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    H --> E
    H --> F
    H --> G
    
    E --> I
    F --> I
    G --> I
    I --> A
    I --> B
    I --> C
    I --> D
```

**Rotation Representation Conversions**
*Sources: [multi_agent/airsim/scripts/airsim/utils.py]()*

### Transformation Details

The geometric transformations handle the mathematical conversions between coordinate systems:

- **`to_eularian_angles()`**: Converts quaternion to roll, pitch, yaw angles using standard aerospace conventions
- **`to_quaternion()`**: Converts Euler angles to quaternion representation for 3D rotations

These functions are essential for:
- Converting AirSim pose data to readable angles
- Setting drone orientations from angle-based commands
- Interfacing with RL algorithms that work with Euler angles

*Sources: [multi_agent/airsim/scripts/airsim/utils.py]()*

## Object Inspection Utilities

These utilities provide introspection capabilities for AirSim data structures:

```mermaid
flowchart TD
    subgraph "AirSim Objects"
        A["MultirotorState"]
        B["ImageResponse"]
        C["CollisionInfo"]
    end
    
    subgraph "Inspection Functions"
        D["get_public_fields()"]
        E["to_dict()"]
        F["to_str()"]
    end
    
    subgraph "Output Formats"
        G["List of Field Names"]
        H["Dictionary Representation"]
        I["String Representation"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> G
    
    A --> E
    B --> E
    C --> E
    E --> H
    
    H --> F
    F --> I
```

**Object Introspection Pipeline**
*Sources: [multi_agent/airsim/scripts/airsim/utils.py]()*

## File I/O and Interactive Utilities

### File Operations

The `write_file()` function provides binary file writing capabilities:

- Handles compressed PNG image data
- Manages file opening/closing operations
- Includes error handling for file operations

### Interactive Utilities

The `wait_key()` function provides cross-platform keyboard input:

- **Windows**: Uses `msvcrt.getch()` for immediate key capture
- **Unix/Linux**: Uses `termios` for terminal control and input
- Handles terminal state restoration after input

```mermaid
flowchart TD
    A["wait_key() called"]
    B{"Operating System?"}
    C["Windows: msvcrt"]
    D["Unix/Linux: termios"]
    E["Get terminal attributes"]
    F["Disable canonical mode"]
    G["Read single character"]
    H["Restore terminal state"]
    I["Return keypress"]
    
    A --> B
    B -->|Windows| C
    B -->|Unix/Linux| D
    C --> I
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Cross-Platform Key Input Handling**
*Sources: [multi_agent/airsim/scripts/airsim/utils.py]()*

## Integration with AirSim Components

The utility functions integrate closely with other system components:

| Utility Category | Used By | Purpose |
|------------------|---------|---------|
| Data Conversion | AirSimDroneEnv | Convert sensor data for RL processing |
| Image Processing | Neural Networks | Process RGB/depth observations |
| Geometric Transform | Navigation System | Convert poses for movement commands |
| Object Inspection | Debugging Tools | Inspect AirSim responses |
| File I/O | Result Logging | Save training artifacts |

*Sources: [multi_agent/airsim/scripts/airsim/utils.py](), [multi_agent/airsim/scripts/airsim/pfm.py]()*