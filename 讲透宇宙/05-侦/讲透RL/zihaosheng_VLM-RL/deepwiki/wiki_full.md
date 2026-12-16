# Page: VLM-RL Overview

# VLM-RL Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the VLM-RL (Vision Language Models - Reinforcement Learning) system, a unified framework for safe autonomous driving that combines vision-language models with reinforcement learning algorithms in the CARLA simulator environment. This page introduces the core concepts, system architecture, and key components of the framework.

For detailed setup instructions, see [Quick Start Guide](#1.1). For comprehensive configuration options, see [Configuration System](#2). For CARLA environment details, see [CARLA Environment System](#3). For VLM reward implementation details, see [VLM Reward System](#4).

## What is VLM-RL

VLM-RL is a research framework that addresses autonomous driving by integrating semantic understanding from vision-language models into reinforcement learning training. Rather than relying solely on traditional reward engineering, the system uses CLIP (Contrastive Language-Image Pre-training) models to provide semantic rewards that guide the RL agent toward safe and effective driving behaviors.

The system operates in the CARLA simulator and supports multiple RL algorithms including PPO (Proximal Policy Optimization) and SAC (Soft Actor-Critic), enhanced with CLIP-based reward mechanisms. The framework achieves improved safety and performance metrics compared to traditional RL approaches, with a 10.5% reduction in collision rates and 104.6% increase in route completion rates.

**Core Training Pipeline:**
```mermaid
graph TB
    subgraph "Training Flow"
        A["train.py"] --> B["config.py"]
        B --> C["CONFIG selection"]
        C --> D["CarlaRouteEnv initialization"]
        C --> E["RL Agent creation<br/>(PPO/SAC with CLIP)"]
        D --> F["CARLA simulation"]
        E --> F
        F --> G["Observation collection"]
        G --> H["CLIP reward computation"]
        H --> I["Policy update"]
        I --> E
    end
```

Sources: [README.md:1-213]()

## System Architecture

The VLM-RL framework consists of four primary subsystems that work together to enable VLM-enhanced reinforcement learning for autonomous driving:

```mermaid
graph TB
    subgraph "VLM-RL Framework Architecture"
        subgraph "Configuration Layer"
            A["config.py"] --> B["CONFIGS dictionary"]
            B --> C["Algorithm configs<br/>(vlm_rl, vlm_rl_ppo, tirl_sac)"]
            B --> D["State definitions"]
            B --> E["Reward parameters"]
        end
        
        subgraph "Training Scripts"
            F["train.py"] --> A
            G["run_eval.py"] --> A
        end
        
        subgraph "CARLA Environment"
            H["CarlaRouteEnv<br/>(gym.Env interface)"]
            I["Vehicle control"]
            J["Sensor management"]
            K["Navigation system"]
        end
        
        subgraph "VLM Reward System"
            L["CLIPRewardedPPO"]
            M["CLIPRewardedSAC"]
            N["CLIPReward model"]
            O["OpenCLIP backbone"]
        end
        
        F --> H
        G --> H
        C --> L
        C --> M
        L --> N
        M --> N
        N --> O
        H --> I
        H --> J
        H --> K
    end
```

Sources: [README.md:129](), system architecture diagrams from context

## Key Components

### Configuration Management
The system uses a centralized configuration approach through `config.py`, which contains a `CONFIGS` dictionary defining different experimental setups. Each configuration specifies the RL algorithm, state space, reward function, and network architecture parameters.

**Available Configurations:**
| Configuration | Algorithm | VLM Integration | Purpose |
|---------------|-----------|-----------------|---------|
| `vlm_rl` | SAC | CLIP rewards | Main VLM-RL approach |
| `vlm_rl_ppo` | PPO | CLIP rewards | PPO-based VLM-RL |
| `tirl_sac` | SAC | Traditional rewards | Baseline comparison |

### CARLA Integration
The framework integrates with CARLA 0.9.13 through the `CarlaRouteEnv` class, which provides a gym-compatible interface for RL training. The environment manages vehicle control, sensor data collection, and navigation tasks across predefined routes.

### VLM Reward Computation
The core innovation is the integration of CLIP-based rewards that provide semantic understanding of driving scenarios. The system downloads OpenCLIP pre-trained models automatically and uses them to compute rewards based on visual observations and text prompts describing desired driving behaviors.

**VLM-RL Training Process:**
```mermaid
sequenceDiagram
    participant Script as "train.py"
    participant Config as "config.py"
    participant Agent as "RL Agent"
    participant Env as "CarlaRouteEnv"
    participant CLIP as "CLIPReward"
    participant CARLA as "CARLA Server"
    
    Script->>Config: "Load vlm_rl config"
    Config-->>Script: "Algorithm & parameters"
    Script->>Agent: "Initialize CLIPRewardedSAC"
    Script->>Env: "Create environment"
    Env->>CARLA: "Connect to port 2000"
    
    loop "Training Episodes"
        Agent->>Env: "Execute action"
        Env->>CARLA: "Apply vehicle control"
        CARLA-->>Env: "Observations + base rewards"
        Env->>CLIP: "Process visual frames"
        CLIP-->>Env: "Semantic rewards"
        Env-->>Agent: "Combined observations & rewards"
        Agent->>Agent: "Update policy"
    end
```

Sources: [README.md:90-94](), [README.md:117-120]()

## Training and Evaluation Workflow

The system supports both single-instance and parallel training configurations. Training is initiated through `train.py` with command-line arguments specifying the configuration, CARLA server settings, and hardware allocation.

**Basic Training Command:**
```bash
python train.py --config=vlm_rl --start_carla --no_render --total_timesteps=1_000_000 --port=2000 --device=cuda:0
```

**Parallel Training Setup:**
The framework supports multi-GPU parallel training by running multiple CARLA servers on different ports. Each instance can use a separate GPU for acceleration:

```mermaid
graph LR
    subgraph "Parallel Training Architecture"
        A["Terminal 1<br/>port=2000<br/>cuda:0"] --> D["CARLA Server 1"]
        B["Terminal 2<br/>port=2005<br/>cuda:1"] --> E["CARLA Server 2"]
        C["Terminal 3<br/>port=2010<br/>cuda:2"] --> F["CARLA Server 3"]
        
        D --> G["Shared Model Updates"]
        E --> G
        F --> G
    end
```

**Evaluation Process:**
Model evaluation is performed using `run_eval.py`, which automatically manages CARLA server lifecycle and runs the trained agents through evaluation scenarios. The evaluation script terminates existing CARLA processes and starts fresh instances to ensure consistent testing conditions.

Sources: [README.md:84-144](), [README.md:96-115](), [README.md:133-144]()

## System Requirements and Dependencies

The VLM-RL framework requires:
- CARLA 0.9.13 simulator
- Python 3.8 environment
- PyTorch 1.13.1 with CUDA 11.6 support  
- OpenCLIP pre-trained models (downloaded automatically)
- Hardware support for GPU acceleration

The system automatically handles CARLA server management when `start_carla=True` is specified, requiring the `CARLA_ROOT` path to be configured in the environment setup.

Sources: [README.md:56-81](), [README.md:94]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step instructions for setting up and running the VLM-RL (Vision Language Model - Reinforcement Learning) system for autonomous driving in CARLA. It covers environment setup, training commands, and evaluation procedures to get you started with VLM-enhanced reinforcement learning agents.

For detailed information about the configuration system, see [Algorithm Configurations](#2.1). For comprehensive documentation of the CARLA environment integration, see [CARLA Environment System](#3).

## Prerequisites

Before beginning setup, ensure you have the following system requirements:

| Requirement | Specification |
|-------------|---------------|
| Operating System | Linux (Ubuntu 18.04+ recommended) |
| Python Version | 3.8 |
| CUDA Support | CUDA 11.6+ for GPU acceleration |
| CARLA Version | 0.9.13 (exact version required) |
| Available Storage | ~10GB for CARLA + models |

## Installation Workflow

### Setup Process Overview

```mermaid
graph TD
    A["Download CARLA 0.9.13"] --> B["Clone VLM-RL Repository"]
    B --> C["Create conda Environment"]
    C --> D["Install PyTorch with CUDA"]
    D --> E["Install requirements.txt"]
    E --> F["Configure CARLA_ROOT Path"]
    F --> G["Start CARLA Server"]
    G --> H["Run Training/Evaluation"]
    
    subgraph "Key Files"
        I["requirements.txt"]
        J["carla_env/envs/carla_route_env.py"]
        K["train.py"]
        L["run_eval.py"]
    end
    
    E --> I
    F --> J
    H --> K
    H --> L
```

Sources: [README.md:56-82]()

### Step 1: CARLA Installation

Download and install CARLA 0.9.13 from the official release page. The system requires this exact version for compatibility.

```bash
# Download CARLA 0.9.13 from GitHub releases
# Extract to your preferred location (e.g., ~/CARLA_0.9.13)
```

### Step 2: Repository Setup

Clone the VLM-RL repository and create the conda environment:

```bash
# Clone the repository
git clone https://github.com/zihaosheng/VLM-RL.git
cd VLM-RL

# Create conda environment
conda create -y -n vlm-rl python=3.8
conda activate vlm-rl
```

Sources: [README.md:59-65]()

### Step 3: Dependencies Installation

Install PyTorch with CUDA support and project requirements:

```bash
# Install PyTorch with CUDA 11.6
pip install torch==1.13.1+cu116 torchvision==0.14.1+cu116 torchaudio==0.13.1 --extra-index-url https://download.pytorch.org/whl/cu116

# Install project requirements
pip install -r requirements.txt
```

The first training run will automatically download the OpenCLIP pre-trained model, which may take several minutes.

Sources: [README.md:68-72](), [README.md:94-95]()

### Step 4: CARLA Server Configuration

Configure the `CARLA_ROOT` path in the environment file:

```python
# Update CARLA_ROOT in carla_env/envs/carla_route_env.py
CARLA_ROOT = "/path/to/your/CARLA_0.9.13"
```

Start the CARLA server with the recommended settings:

```bash
./CARLA_0.9.13/CarlaUE4.sh -quality_level=Low -benchmark -fps=15 -RenderOffScreen -prefernvidia -carla-world-port=2000
```

Sources: [README.md:74-81]()

## Training Commands

### Training Command Structure

```mermaid
graph LR
    A["python train.py"] --> B["--config=vlm_rl"]
    B --> C["--start_carla"]
    C --> D["--no_render"]
    D --> E["--total_timesteps=1_000_000"]
    E --> F["--port=2000"]
    F --> G["--device=cuda:0"]
    
    subgraph "Configuration System"
        H["config.py"]
        I["CONFIGS Dictionary"]
        J["vlm_rl Configuration"]
    end
    
    B --> H
    H --> I
    I --> J
```

Sources: [README.md:90-92](), [README.md:129]()

### Basic VLM-RL Training

To train the VLM-RL model with SAC (default):

```bash
python train.py --config=vlm_rl --start_carla --no_render --total_timesteps=1_000_000 --port=2000 --device=cuda:0
```

To train with PPO instead:

```bash
python train.py --config=vlm_rl_ppo --start_carla --no_render --total_timesteps=1_000_000 --port=2000 --device=cuda:0
```

### Training Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--config` | Configuration name from `CONFIGS` dictionary | Required |
| `--start_carla` | Automatically start CARLA server | False |
| `--no_render` | Disable rendering for faster training | False |
| `--total_timesteps` | Total training timesteps | 1,000,000 |
| `--port` | CARLA server port | 2000 |
| `--device` | CUDA device for training | cuda:0 |

Sources: [README.md:86-121]()

### Parallel Training Setup

For accelerated training, run multiple CARLA servers on different GPUs:

```mermaid
graph TD
    subgraph "Terminal 1"
        A["python train.py --port=2000 --device=cuda:0"]
    end
    
    subgraph "Terminal 2"
        B["python train.py --port=2005 --device=cuda:1"]
    end
    
    subgraph "Terminal 3"
        C["python train.py --port=2010 --device=cuda:2"]
    end
    
    subgraph "CARLA Servers"
        D["CarlaUE4.sh -carla-world-port=2000"]
        E["CarlaUE4.sh -carla-world-port=2005"]
        F["CarlaUE4.sh -carla-world-port=2010"]
    end
    
    A --> D
    B --> E
    C --> F
```

Example commands for 3-server parallel training:

```bash
# Terminal 1
python train.py --config=vlm_rl --start_carla --no_render --total_timesteps=1_000_000 --port=2000 --device=cuda:0

# Terminal 2
python train.py --config=vlm_rl --start_carla --no_render --total_timesteps=1_000_000 --port=2005 --device=cuda:1

# Terminal 3
python train.py --config=vlm_rl --start_carla --no_render --total_timesteps=1_000_000 --port=2010 --device=cuda:2
```

Sources: [README.md:96-115]()

### Baseline Model Training

Train baseline models by changing the `--config` parameter:

```bash
# TIRL-SAC baseline
python train.py --config=tirl_sac --start_carla --no_render --total_timesteps=1_000_000 --port=2000 --device=cuda:0
```

All available configurations are defined in the `CONFIGS` dictionary in `config.py`.

Sources: [README.md:124-129]()

## Evaluation

### Evaluation Process

```mermaid
graph TD
    A["python run_eval.py"] --> B["Kill Existing CARLA Servers"]
    B --> C["Start New CARLA Server"]
    C --> D["Load Trained Model Checkpoints"]
    D --> E["Run Evaluation Episodes"]
    E --> F["Generate Performance Metrics"]
    
    subgraph "Warning"
        G["⚠️ Terminates All CARLA Processes"]
    end
    
    A --> G
```

To evaluate trained model checkpoints:

```bash
python run_eval.py
```

**Important:** The evaluation script will terminate all existing CARLA servers before starting evaluation. Avoid running this command while training is in progress.

Sources: [README.md:137-143]()

## Common Issues and Troubleshooting

### CARLA Connection Issues

| Issue | Solution |
|-------|----------|
| Port conflicts | Use different `--port` values for parallel training |
| CARLA server not responding | Check if CARLA process is running and port is available |
| Memory issues | Reduce `--total_timesteps` or use `--no_render` flag |

### Environment Setup Issues

| Issue | Solution |
|-------|----------|
| PyTorch CUDA version mismatch | Install exact version: `torch==1.13.1+cu116` |
| OpenCLIP download timeout | Wait for automatic download or check internet connection |
| CARLA_ROOT path error | Update path in `carla_env/envs/carla_route_env.py` |

### Training Configuration

Available configurations in the `CONFIGS` dictionary include:
- `vlm_rl`: VLM-RL with SAC
- `vlm_rl_ppo`: VLM-RL with PPO  
- `tirl_sac`: TIRL baseline with SAC
- Additional baselines defined in `config.py`

Sources: [README.md:80](), [README.md:129]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [carla_env/rewards.py](carla_env/rewards.py)
- [config.py](config.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the VLM-RL system, focusing on how the configuration management, CARLA environment integration, and vision-language model rewards work together to enable end-to-end autonomous driving policy learning. This covers the core system components that orchestrate training and evaluation workflows.

For detailed information about specific subsystems, see: Configuration System ([#2](#2)), CARLA Environment System ([#3](#3)), and VLM Reward System ([#4](#4)).

## System Overview

The VLM-RL system follows a modular architecture centered around a global configuration system that coordinates between reinforcement learning algorithms, CARLA simulation environment, and vision-language model reward computation.

### Core Architecture Diagram

```mermaid
graph TB
    subgraph "Training Pipeline"
        A[train.py] --> B[set_config]
        C[run_eval.py] --> B
    end
    
    subgraph "Configuration Management"
        B --> D["CONFIG (Box)"]
        D --> E["CONFIGS Dictionary"]
        E --> F["algorithm_params"]
        E --> G["states"]
        E --> H["reward_params"]
    end
    
    subgraph "Algorithm Layer"
        F --> I["PPO"]
        F --> J["SAC"] 
        F --> K["CLIP-SAC"]
        F --> L["CLIP-PPO"]
    end
    
    subgraph "Environment Integration"
        D --> M["CarlaRouteEnv"]
        M --> N["Vehicle Control"]
        M --> O["Sensor Management"]
        M --> P["Navigation System"]
    end
    
    subgraph "Reward System"
        H --> Q["reward_functions"]
        Q --> R["reward_fn5"]
        Q --> S["reward_fn_revolve"]
        Q --> T["create_reward_fn"]
        D --> U["clip_reward_params"]
        U --> V["CLIPReward Model"]
    end
    
    subgraph "Network Architecture"
        D --> W["CustomMultiInputExtractor"]
        D --> X["CustomCNN"]
        W --> Y["policy_kwargs"]
    end
```

**Sources:** [config.py:515-518](), [config.py:492-510](), [carla_env/rewards.py:16-63]()

## Configuration Management System

The configuration system serves as the central coordination point, implemented through a global `CONFIG` object that manages all system parameters.

### Configuration Flow Diagram

```mermaid
graph TB
    subgraph "Global Configuration"
        A["set_config(config_name)"] --> B["CONFIG = Box(CONFIGS[config_name])"]
        B --> C["Global CONFIG Object"]
    end
    
    subgraph "Configuration Categories"
        C --> D["algorithm"]
        C --> E["algorithm_params"] 
        C --> F["state"]
        C --> G["reward_fn"]
        C --> H["reward_params"]
        C --> I["clip_reward_params"]
        C --> J["obs_res"]
        C --> K["policy_kwargs"]
    end
    
    subgraph "Algorithm Selection"
        D --> L["PPO"]
        D --> M["SAC"]
        D --> N["CLIP-SAC"]
        D --> O["CLIP-PPO"]
    end
    
    subgraph "State Space Definition"
        F --> P["states['1']"]
        F --> Q["states['5']"]
        P --> R["steer, throttle, speed, angle_next_waypoint, maneuver"]
        Q --> S["steer, throttle, speed, waypoints, seg_camera"]
    end
```

**Sources:** [config.py:515-518](), [config.py:152-158](), [config.py:492-510]()

The `CONFIGS` dictionary contains preset configurations for different experimental setups:

| Configuration Key | Algorithm | VLM Reward Type | Primary Use Case |
|------------------|-----------|-----------------|------------------|
| `vlm_rl` | CLIP-SAC | VLM-RL | Main VLM-RL approach |
| `vlm_rl_ppo` | CLIP-PPO | VLM-RL | PPO variant of VLM-RL |
| `lord` | CLIP-SAC | LORD | LORD baseline |
| `vlm_rm` | CLIP-SAC | VLM-RM | Reward model approach |
| `tirl_sac` | SAC | None | Traditional RL baseline |

**Sources:** [config.py:265-280](), [config.py:300-315](), [config.py:385-396]()

## Algorithm and State Management

### Algorithm Parameter Structure

The system supports multiple RL algorithms with distinct parameter sets:

```mermaid
graph TB
    subgraph "algorithm_params Dictionary"
        A["algorithm_params"] --> B["PPO"]
        A --> C["SAC"] 
        A --> D["SAC_CLIP"]
        A --> E["DDPG"]
    end
    
    subgraph "PPO Configuration"
        B --> F["learning_rate: lr_schedule(1e-4, 1e-6, 2)"]
        B --> G["gamma: 0.98"]
        B --> H["n_steps: 1024"]
        B --> I["policy_kwargs"]
    end
    
    subgraph "SAC Configuration"
        C --> J["learning_rate: lr_schedule(5e-4, 1e-6, 2)"]
        C --> K["buffer_size: 100000"]
        C --> L["batch_size: 256"]
        C --> M["use_sde: True"]
    end
    
    subgraph "Network Architecture"
        I --> N["CustomMultiInputExtractor"]
        I --> O["features_extractor_kwargs"]
        O --> P["features_dim: 256"]
    end
```

**Sources:** [config.py:92-150](), [config.py:102-106](), [config.py:108-121]()

### State Space Configuration

The `states` dictionary defines different observation combinations:

```mermaid
graph TB
    subgraph "State Space Options"
        A["states"] --> B["states['1']"]
        A --> C["states['2']"]
        A --> D["states['3']"]
        A --> E["states['4']"]
        A --> F["states['5']"]
    end
    
    subgraph "Basic States"
        B --> G["steer, throttle, speed, angle_next_waypoint, maneuver"]
        C --> H["steer, throttle, speed, maneuver"]
    end
    
    subgraph "Advanced States"
        D --> I["steer, throttle, speed, waypoints"]
        E --> J["steer, throttle, speed, waypoints, seg_camera"]
        F --> K["distance_goal"]
    end
    
    subgraph "Network Processing"
        J --> L["CustomMultiInputExtractor"]
        L --> M["CustomCNN for seg_camera"]
        L --> N["nn.Flatten for other inputs"]
    end
```

**Sources:** [config.py:152-158](), [config.py:60-89](), [config.py:14-57]()

## Reward System Architecture

The reward system implements a factory pattern with multiple reward function implementations:

### Reward Function Structure

```mermaid
graph TB
    subgraph "Reward Function Factory"
        A["create_reward_fn(reward_fn)"] --> B["Terminal Condition Checks"]
        B --> C["Reward Computation"]
        C --> D["Early Stopping Logic"]
    end
    
    subgraph "Terminal Conditions"
        B --> E["Speed < 1.0 for 90 seconds"]
        B --> F["distance_from_center > max_distance"]
        B --> G["speed > max_speed"]
    end
    
    subgraph "Reward Functions"
        A --> H["reward_fn5"]
        A --> I["reward_fn_revolve"]
        A --> J["reward_fn_chatscene"]
        A --> K["reward_fn_simple"]
    end
    
    subgraph "Reward Components"
        H --> L["speed_reward * centering_factor * angle_factor * distance_std_factor"]
        I --> M["collision_penalty + speed_reward + position_reward + smoothness_reward"]
    end
```

**Sources:** [carla_env/rewards.py:19-63](), [carla_env/rewards.py:287-320](), [carla_env/rewards.py:65-125]()

### Reward Parameter Configuration

```mermaid
graph TB
    subgraph "reward_params Dictionary"
        A["reward_params"] --> B["reward_fn_5_default"]
        A --> C["reward_clg"]
        A --> D["reward_lord"]
        A --> E["reward_vlm_rm"]
    end
    
    subgraph "Traditional Reward Parameters"
        B --> F["min_speed: 20.0"]
        B --> G["max_speed: 35.0"]
        B --> H["target_speed: 25.0"]
        B --> I["max_distance: 3.0"]
        B --> J["penalty_reward: -10"]
    end
    
    subgraph "VLM Reward Parameters"
        C --> K["pretrained_model: ViT-bigG-14/laion2b_s39b_b160k"]
        C --> L["target_prompts: ['Two cars have collided...', 'The road is clear...']"]
        D --> M["target_prompts: ['Two cars have collided...']"]
        E --> N["alpha: 0.5"]
        E --> O["baseline_prompts: ['A car']"]
    end
```

**Sources:** [config.py:160-237](), [config.py:191-198](), [config.py:199-205](), [config.py:206-216]()

## Neural Network Architecture

The system uses custom feature extractors to handle multi-modal observations:

### Network Processing Pipeline

```mermaid
graph TB
    subgraph "Observation Processing"
        A["Dict Observation Space"] --> B["CustomMultiInputExtractor"]
        B --> C["seg_camera: CustomCNN"]
        B --> D["other keys: nn.Flatten"]
    end
    
    subgraph "CustomCNN Architecture"
        C --> E["Conv2d(3, 16, kernel_size=5, stride=2)"]
        E --> F["Conv2d(16, 32, kernel_size=3, stride=2)"]
        F --> G["Conv2d(32, 64, kernel_size=3, stride=2)"]
        G --> H["Conv2d(64, 128, kernel_size=3, stride=2)"]
        H --> I["Conv2d(128, 256, kernel_size=3, stride=1)"]
        I --> J["nn.Linear(n_flatten, features_dim)"]
    end
    
    subgraph "Feature Concatenation"
        C --> K["torch.cat(encoded_tensor_list, dim=1)"]
        D --> K
        K --> L["Policy Network Input"]
    end
```

**Sources:** [config.py:14-57](), [config.py:60-89](), [config.py:19-32]()

## Integration Points

### System Initialization Flow

```mermaid
sequenceDiagram
    participant U as "User"
    participant T as "train.py"
    participant C as "config.py"
    participant A as "Algorithm"
    participant E as "Environment"
    participant R as "Reward System"
    
    U->>T: "python train.py --config=vlm_rl"
    T->>C: "set_config('vlm_rl')"
    C->>C: "CONFIG = Box(CONFIGS['vlm_rl'])"
    T->>A: "Initialize CLIP-SAC with CONFIG.algorithm_params"
    T->>E: "Create CarlaRouteEnv with CONFIG.state"
    E->>R: "Initialize reward_functions[CONFIG.reward_fn]"
    R->>R: "create_reward_fn(reward_fn5)"
    A->>E: "Training loop begins"
```

**Sources:** [README.md:91](), [config.py:515-518](), [carla_env/rewards.py:320]()

This architecture enables flexible experimentation with different algorithm-reward-state combinations while maintaining a consistent interface across all system components. The configuration-driven approach allows researchers to easily switch between baseline methods and VLM-enhanced approaches without modifying core system code.

**Sources:** [config.py:1-519](), [carla_env/rewards.py:1-404](), [README.md:1-213]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/rewards.py](carla_env/rewards.py)
- [config.py](config.py)

</details>



## Purpose and Scope

The Configuration System serves as the centralized management hub for all experimental parameters, algorithm settings, and environment configurations in the VLM-RL framework. This system enables researchers to easily switch between different experimental setups, algorithm combinations, and reward functions through a unified configuration interface.

For information about specific RL algorithm implementations, see [Algorithm Configurations](#2.1). For details about reward function implementations, see [Reward Functions](#2.2). For observation space and neural network configurations, see [State Space and Observations](#2.3).

## Core Architecture

The configuration system is built around a global configuration object that provides centralized access to all system parameters. The architecture consists of four main components:

```mermaid
graph TB
    subgraph "Configuration Management Core"
        CONFIGS["CONFIGS Dictionary<br/>Global Registry"]
        set_config["set_config()<br/>Configuration Loader"]
        CONFIG["CONFIG<br/>Global Object (Box)"]
    end
    
    subgraph "Parameter Categories"
        algorithm_params["algorithm_params<br/>RL Algorithm Settings"]
        states["states<br/>Observation Space Definitions"] 
        reward_params["reward_params<br/>Reward Function Parameters"]
        network_classes["CustomCNN<br/>CustomMultiInputExtractor<br/>Neural Network Classes"]
    end
    
    subgraph "Predefined Configurations"
        _CONFIG_1["_CONFIG_1<br/>Basic PPO Setup"]
        _CONFIG_vlm_rl["_CONFIG_vlm_rl<br/>VLM-RL SAC Setup"]
        _CONFIG_lord["_CONFIG_lord<br/>LORD Algorithm Setup"]
        other_configs["...<br/>Additional Configurations"]
    end
    
    CONFIGS --> _CONFIG_1
    CONFIGS --> _CONFIG_vlm_rl  
    CONFIGS --> _CONFIG_lord
    CONFIGS --> other_configs
    
    _CONFIG_1 --> algorithm_params
    _CONFIG_1 --> states
    _CONFIG_1 --> reward_params
    
    _CONFIG_vlm_rl --> algorithm_params
    _CONFIG_vlm_rl --> states
    _CONFIG_vlm_rl --> reward_params
    
    algorithm_params --> network_classes
    
    set_config --> CONFIGS
    set_config --> CONFIG
```

**Sources:** [config.py:492-510](), [config.py:515-518]()

### Global Configuration Object

The system centers around a global `CONFIG` object that provides unified access to all configuration parameters. This object is created using the `Box` library, which enables both dictionary-style and attribute-style access to configuration values.

| Component | Type | Purpose |
|-----------|------|---------|
| `CONFIG` | `Box` object | Global configuration instance providing unified parameter access |
| `set_config()` | Function | Loads a named configuration from the `CONFIGS` registry |
| `CONFIGS` | Dictionary | Registry of all predefined configuration objects |

**Sources:** [config.py:512-518]()

### Configuration Lifecycle

The configuration system follows a simple lifecycle pattern where configurations are loaded at runtime and accessed globally throughout the system:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant set_config as "set_config()"
    participant CONFIGS as "CONFIGS Dictionary" 
    participant CONFIG as "Global CONFIG"
    participant Modules as "System Modules"
    
    User->>set_config: "set_config('vlm_rl')"
    set_config->>CONFIGS: "CONFIGS['vlm_rl']"
    CONFIGS-->>set_config: "Configuration Dict"
    set_config->>CONFIG: "Box(config_dict)"
    set_config-->>User: "CONFIG object"
    
    loop "Runtime Access"
        Modules->>CONFIG: "CONFIG.algorithm_params"
        CONFIG-->>Modules: "Algorithm Parameters"
        Modules->>CONFIG: "CONFIG.reward_params"
        CONFIG-->>Modules: "Reward Parameters"
    end
```

**Sources:** [config.py:515-518](), [carla_env/rewards.py:5-15]()

## Parameter Categories

The configuration system organizes parameters into distinct categories, each serving specific aspects of the VLM-RL framework:

### Algorithm Parameters

The `algorithm_params` dictionary defines hyperparameters for different reinforcement learning algorithms:

| Algorithm | Key Parameters | Purpose |
|-----------|---------------|---------|
| `PPO` | `learning_rate`, `gamma`, `clip_range`, `n_epochs` | Proximal Policy Optimization settings |
| `SAC` | `learning_rate`, `buffer_size`, `tau`, `ent_coef` | Soft Actor-Critic configuration |
| `SAC_CLIP` | Extended SAC parameters + custom feature extractors | CLIP-enhanced SAC for VLM rewards |
| `DDPG` | `action_noise`, `gradient_steps`, `buffer_size` | Deep Deterministic Policy Gradient setup |

**Sources:** [config.py:92-150]()

### State Space Definitions

The `states` dictionary defines different observation space configurations for various experimental scenarios:

```mermaid
graph LR
    states["states Dictionary"]
    
    states --> state1["'1': Basic Control States"]
    states --> state2["'2': Simplified States"] 
    states --> state3["'3': Waypoint States"]
    states --> state4["'4': Goal-Oriented States"]
    states --> state5["'5': Vision-Enhanced States"]
    
    state1 --> basic["steer, throttle, speed<br/>angle_next_waypoint, maneuver"]
    state2 --> simple["steer, throttle, speed<br/>maneuver"]
    state3 --> waypoint["steer, throttle, speed<br/>waypoints"]
    state4 --> goal["steer, throttle, speed<br/>angle_next_waypoint, maneuver<br/>distance_goal"]
    state5 --> vision["steer, throttle, speed<br/>waypoints, seg_camera"]
```

**Sources:** [config.py:152-158]()

### Reward Function Parameters

The `reward_params` dictionary contains parameters for both traditional and VLM-based reward functions:

| Reward Type | Key Parameters | Usage |
|-------------|---------------|-------|
| `reward_fn_5_default` | `target_speed`, `max_distance`, `penalty_reward` | Standard driving rewards |
| `reward_clg` | `target_prompts`, `pretrained_model` | CLIP-based VLM-RL rewards |
| `reward_lord` | `target_prompts`, `batch_size` | LORD algorithm rewards |
| `reward_vlm_rm` | `target_prompts`, `baseline_prompts`, `alpha` | VLM reward modeling |

**Sources:** [config.py:160-237]()

### Neural Network Architectures

The system includes custom neural network architectures for processing different types of observations:

| Class | Purpose | Key Features |
|-------|---------|--------------|
| `CustomCNN` | Image processing | Convolutional layers for RGB/segmentation cameras |
| `CustomMultiInputExtractor` | Multi-modal observations | Combines CNN features with scalar observations |

**Sources:** [config.py:14-89]()

## Predefined Configurations

The system provides multiple predefined configurations for different experimental scenarios and research comparisons:

### Standard RL Configurations

| Configuration | Algorithm | State Space | Purpose |
|---------------|-----------|-------------|---------|
| `"1"` | PPO | Vision + control states | Basic PPO baseline |
| `"2"` | SAC | Vision + control states | Basic SAC baseline |

**Sources:** [config.py:239-263]()

### VLM-Enhanced Configurations

| Configuration | Algorithm | VLM Reward Type | Special Features |
|---------------|-----------|-----------------|------------------|
| `"vlm_rl"` | CLIP-SAC | VLM-RL | RGB + segmentation BEV |
| `"vlm_rl_ppo"` | CLIP-PPO | VLM-RL | Discrete action space |
| `"lord"` | CLIP-SAC | LORD | RGB BEV only |
| `"vlm_rm"` | CLIP-SAC | VLM-RM | Reward modeling approach |
| `"vlm_sr"` | CLIP-SAC | VLM-SR | Sparse reward variant |

**Sources:** [config.py:265-366]()

### Research Comparison Configurations

The system includes configurations for comparing against other research approaches:

| Configuration | Purpose | Key Differences |
|---------------|---------|----------------|
| `"tirl_sac"`, `"tirl_ppo"` | TIRL comparison | Simple reward function |
| `"chatscene_sac"`, `"chatscene_ppo"` | ChatScene comparison | ChatScene reward function |
| `"revolve"`, `"revolve_auto"` | Revolve comparison | Revolve-style rewards |

**Sources:** [config.py:385-461]()

## Usage Patterns

The configuration system is designed to be accessed globally throughout the VLM-RL framework. Here's how different modules utilize the configuration:

### Environment Integration

The CARLA environment system accesses configuration parameters to set up reward functions and observation spaces:

```python
# In carla_env/rewards.py
from config import CONFIG

min_speed = CONFIG.reward_params.min_speed
max_speed = CONFIG.reward_params.max_speed
target_speed = CONFIG.reward_params.target_speed
```

**Sources:** [carla_env/rewards.py:5-15]()

### Algorithm Initialization

Training scripts use configuration parameters to initialize RL algorithms with appropriate hyperparameters and network architectures:

```python
# Algorithm parameters are accessed through CONFIG.algorithm_params
# Network architectures use CONFIG.algorithm_params.policy_kwargs
```

**Sources:** [config.py:102-106](), [config.py:144-148]()

### Runtime Configuration Selection

Users can switch between different experimental setups by specifying configuration names:

```python
# Example usage pattern
CONFIG = set_config("vlm_rl")  # Load VLM-RL configuration
CONFIG = set_config("lord")    # Switch to LORD configuration
```

**Sources:** [config.py:515-518]()

---

# Page: Algorithm Configurations

# Algorithm Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/rewards.py](carla_env/rewards.py)
- [config.py](config.py)

</details>



This document covers the algorithm configuration system that defines hyperparameters and neural network architectures for different reinforcement learning algorithms used in the VLM-RL framework. The system supports PPO, SAC, and CLIP-enhanced variants with customizable neural network architectures for processing visual and multimodal observations.

For information about reward function configurations, see [Reward Functions](#2.2). For state space and observation configurations, see [State Space and Observations](#2.3).

## Algorithm Parameter Structure

The VLM-RL system organizes algorithm configurations through the `algorithm_params` dictionary, which defines hyperparameters for each supported RL algorithm. This centralized approach enables consistent parameter management across different training scenarios.

### Algorithm Parameters Overview

```mermaid
graph TD
    A["algorithm_params"] --> B["PPO"]
    A --> C["SAC"] 
    A --> D["DDPG"]
    A --> E["SAC_CLIP"]
    
    B --> B1["learning_rate: lr_schedule"]
    B --> B2["gamma: 0.98"]
    B --> B3["gae_lambda: 0.95"]
    B --> B4["n_steps: 1024"]
    B --> B5["policy_kwargs"]
    
    C --> C1["learning_rate: lr_schedule"]
    C --> C2["buffer_size: 100000"]
    C --> C3["batch_size: 256"]
    C --> C4["ent_coef: 'auto'"]
    C --> C5["use_sde: True"]
    
    E --> E1["learning_rate: lr_schedule"]
    E --> E2["buffer_size: 100000"]
    E --> E3["policy_kwargs"]
    E --> E4["features_extractor_class"]
    
    B5 --> F["CustomMultiInputExtractor"]
    E3 --> F
    E4 --> F
```

Sources: [config.py:92-150]()

## Core Algorithm Configurations

### PPO Configuration

The PPO algorithm configuration emphasizes stable policy gradient updates with clipping and GAE for advantage estimation:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | `lr_schedule(1e-4, 1e-6, 2)` | Learning rate schedule from 1e-4 to 1e-6 |
| `gamma` | `0.98` | Discount factor |
| `gae_lambda` | `0.95` | GAE lambda parameter |
| `clip_range` | `0.2` | PPO clipping parameter |
| `ent_coef` | `0.05` | Entropy coefficient |
| `n_epochs` | `10` | Number of optimization epochs |
| `n_steps` | `1024` | Steps per rollout |

The PPO configuration includes a custom policy network architecture with separate networks for policy (`pi`) and value function (`vf`), each with `[500, 300]` hidden units.

### SAC Configuration

The SAC algorithm configuration focuses on sample efficiency with experience replay and automatic entropy tuning:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | `lr_schedule(5e-4, 1e-6, 2)` | Learning rate schedule |
| `buffer_size` | `100000` | Replay buffer size |
| `batch_size` | `256` | Training batch size |
| `ent_coef` | `'auto'` | Automatic entropy coefficient tuning |
| `gamma` | `0.98` | Discount factor |
| `tau` | `0.02` | Soft update coefficient |
| `train_freq` | `64` | Training frequency |
| `gradient_steps` | `64` | Gradient steps per update |
| `use_sde` | `True` | Use State Dependent Exploration |

### CLIP-SAC Configuration

The CLIP-SAC configuration extends SAC for VLM-enhanced training with visual feature extraction:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | `lr_schedule(1e-4, 5e-7, 2)` | Lower learning rate for stability |
| `buffer_size` | `100000` | Replay buffer size |
| `batch_size` | `256` | Training batch size |
| `features_extractor_class` | `CustomMultiInputExtractor` | Custom feature extractor |
| `features_extractor_kwargs` | `{'features_dim': 256}` | Feature extractor parameters |

Sources: [config.py:92-150]()

## Neural Network Architectures

The system provides custom neural network architectures for processing different types of observations, particularly visual inputs from the CARLA simulator.

### CustomCNN Architecture

The `CustomCNN` class handles visual input processing with different architectures based on input channels:

#### RGB Input Processing (3 channels)
```mermaid
graph LR
    A["Input (3, H, W)"] --> B["Conv2d(3→16, k=5, s=2)"]
    B --> C["ReLU"]
    C --> D["Conv2d(16→32, k=3, s=2)"]
    D --> E["ReLU"]
    E --> F["Conv2d(32→64, k=3, s=2)"]
    F --> G["ReLU"]
    G --> H["Conv2d(64→128, k=3, s=2)"]
    H --> I["ReLU"]
    I --> J["Conv2d(128→256, k=3, s=1)"]
    J --> K["ReLU"]
    K --> L["Flatten"]
    L --> M["Linear(n_flatten→features_dim)"]
    M --> N["ReLU"]
```

#### Segmentation Input Processing (other channels)
The segmentation processing pipeline uses a different architecture optimized for semantic segmentation inputs with varying channel counts.

### CustomMultiInputExtractor

The `CustomMultiInputExtractor` class handles dictionary observations by processing different input types appropriately:

```mermaid
graph TD
    A["Dict Observation Space"] --> B["seg_camera"]
    A --> C["other_keys"]
    
    B --> D["CustomCNN"]
    C --> E["nn.Flatten()"]
    
    D --> F["features_dim output"]
    E --> G["flattened_dim output"]
    
    F --> H["torch.cat()"]
    G --> H
    
    H --> I["final_features"]
```

Sources: [config.py:14-90]()

## Configuration Management System

The configuration system uses a global `CONFIG` object managed through the `set_config()` function, enabling runtime switching between different algorithm configurations.

### Configuration Selection Flow

```mermaid
graph TD
    A["set_config(config_name)"] --> B["CONFIGS[config_name]"]
    B --> C["Box(config_dict)"]
    C --> D["Global CONFIG object"]
    
    D --> E["train.py"]
    D --> F["run_eval.py"]
    
    E --> G["Algorithm initialization"]
    F --> G
    
    G --> H["PPO/SAC/CLIP-SAC"]
    
    style A fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
```

The `Box` class provides convenient dot-notation access to configuration parameters, enabling code like `CONFIG.algorithm_params.learning_rate`.

Sources: [config.py:515-518]()

## Predefined Algorithm Configurations

The system includes several predefined configurations combining algorithm parameters with specific settings:

### Standard Configurations

| Configuration | Algorithm | Purpose |
|---------------|-----------|---------|
| `"1"` | PPO | Basic PPO with visual states |
| `"2"` | SAC | Basic SAC with visual states |
| `"vlm_rl"` | CLIP-SAC | VLM-RL with CLIP rewards |
| `"vlm_rl_ppo"` | CLIP-PPO | VLM-RL with PPO backbone |

### VLM-Enhanced Configurations

| Configuration | VLM Type | Algorithm | Description |
|---------------|----------|-----------|-------------|
| `"vlm_rl"` | VLM-RL | CLIP-SAC | Standard VLM-RL approach |
| `"lord"` | LORD | CLIP-SAC | Learning Off-policy with Rewards from Descriptions |
| `"vlm_rm"` | VLM-RM | CLIP-SAC | VLM Reward Modeling |
| `"vlm_sr"` | VLM-SR | CLIP-SAC | VLM State Representation |
| `"roboclip"` | RoboCLIP | CLIP-SAC | RoboCLIP approach |

### Configuration Structure

Each predefined configuration includes:
- `algorithm`: Algorithm identifier ("PPO", "SAC", "CLIP-SAC", "CLIP-PPO")
- `algorithm_params`: Parameters from `algorithm_params` dictionary
- `state`: State space definition from `states` dictionary
- `reward_fn`: Reward function identifier
- `clip_reward_params`: CLIP-specific reward parameters (for VLM configurations)
- `vlm_reward_type`: VLM reward type specification

Sources: [config.py:239-510](), [config.py:492-510]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/rewards.py](carla_env/rewards.py)
- [config.py](config.py)

</details>



This document covers the reward function system in the VLM-RL framework, including both traditional autonomous driving rewards and vision-language model (VLM) enhanced rewards. The reward system enables training agents with different reward strategies ranging from simple collision detection to complex semantic understanding through CLIP embeddings.

For information about the overall configuration system, see [Configuration System](#2). For details about VLM reward models and CLIP integration, see [VLM Reward System](#4).

## Overview

The VLM-RL system supports two categories of reward functions:

1. **Traditional Rewards**: Hand-crafted reward functions based on vehicle dynamics, lane-keeping, and collision avoidance
2. **VLM Rewards**: Vision-language model rewards that use CLIP embeddings to provide semantic understanding

Both reward types are configured through the centralized configuration system and can be combined to create hybrid reward signals.

## Reward System Architecture

The following diagram shows how reward functions are structured and integrated into the training pipeline:

```mermaid
graph TB
    subgraph "Configuration Layer"
        A["CONFIG.reward_fn"] --> B["reward_functions dict"]
        C["CONFIG.reward_params"] --> D["reward_params dict"]
        E["CONFIG.clip_reward_params"] --> F["CLIP reward parameters"]
        G["CONFIG.vlm_reward_type"] --> H["VLM reward type selection"]
    end
    
    subgraph "Traditional Rewards"
        B --> I["reward_fn5"]
        B --> J["reward_fn_revolve"]
        B --> K["reward_fn_simple"]
        B --> L["reward_fn_chatscene"]
        B --> M["reward_fn_Chen"]
        B --> N["reward_fn_ASAP"]
    end
    
    subgraph "VLM Reward Types"
        H --> O["VLM-RL"]
        H --> P["LORD"]
        H --> Q["VLM-RM"]
        H --> R["VLM-SR"]
        H --> S["RoboCLIP"]
    end
    
    subgraph "Reward Processing"
        T["create_reward_fn wrapper"] --> U["Terminal state checking"]
        T --> V["Reward computation"]
        T --> W["Penalty application"]
    end
    
    subgraph "Training Integration"
        X["CarlaRouteEnv.step()"] --> Y["Base reward computation"]
        Y --> Z["VLM reward enhancement"]
        Z --> AA["Final reward signal"]
    end
    
    I --> T
    J --> T
    K --> T
    L --> T
    M --> T
    N --> T
    
    D --> U
    F --> Z
    O --> Z
    P --> Z
    Q --> Z
    R --> Z
    S --> Z
    
    V --> Y
    W --> Y
    AA --> X
```

Sources: [config.py:160-237](), [carla_env/rewards.py:16-63]()

## Traditional Reward Functions

### reward_fn5 - Primary Multi-Factor Reward

The `reward_fn5` function is the main traditional reward used in most configurations. It combines four key factors:

| Factor | Description | Range |
|--------|-------------|-------|
| Speed Reward | Rewards target speed, penalizes deviations | [0, 1] |
| Centering Factor | Rewards staying close to lane center | [0, 1] |
| Angle Factor | Rewards alignment with road direction | [0, 1] |
| Distance Std Factor | Rewards consistent lane positioning | [0, 1] |

The final reward is computed as:
```
reward = speed_reward × centering_factor × angle_factor × distance_std_factor
```

### Other Traditional Rewards

| Function | Purpose | Key Features |
|----------|---------|--------------|
| `reward_fn_revolve` | Revolve paper implementation | Collision penalty, speed regulation, smoothness |
| `reward_fn_simple` | Collision-only reward | Binary: 0 for safe, -1 for collision |
| `reward_fn_chatscene` | ChatScene paper reward | Lane deviation, speed tracking, steering penalty |
| `reward_fn_Chen` | Chen et al. reward | Complex multi-term formula with lateral acceleration |
| `reward_fn_ASAP` | ASAP policy reward | Progress-based with overtaking bonuses |

Sources: [carla_env/rewards.py:287-319](), [carla_env/rewards.py:65-126](), [carla_env/rewards.py:274-284]()

## VLM Reward Integration

The VLM reward system enhances traditional rewards with semantic understanding through CLIP embeddings. The integration follows this flow:

```mermaid
graph TB
    subgraph "VLM Reward Configuration"
        A["vlm_reward_type"] --> B["VLM-RL"]
        A --> C["LORD"]
        A --> D["VLM-RM"]
        A --> E["VLM-SR"]
        A --> F["RoboCLIP"]
    end
    
    subgraph "CLIP Parameters"
        G["pretrained_model"] --> H["ViT-bigG-14/laion2b_s39b_b160k"]
        I["target_prompts"] --> J["Collision descriptions"]
        K["baseline_prompts"] --> L["Safe driving descriptions"]
        M["batch_size"] --> N["64"]
        O["alpha"] --> P["0.5"]
    end
    
    subgraph "Reward Processing"
        Q["Base reward computation"] --> R["CLIP reward computation"]
        R --> S["Reward combination"]
        S --> T["Final enhanced reward"]
    end
    
    subgraph "Training Algorithms"
        U["CLIP-SAC"] --> V["CLIPRewardedSAC"]
        W["CLIP-PPO"] --> X["CLIPRewardedPPO"]
    end
    
    B --> Q
    C --> Q
    D --> Q
    E --> Q
    F --> Q
    
    H --> R
    J --> R
    L --> R
    N --> R
    P --> R
    
    T --> V
    T --> X
```

Sources: [config.py:265-383](), [config.py:191-216]()

## Reward Function Configuration

### Parameter Structure

The reward system uses a hierarchical configuration structure:

```mermaid
graph TB
    subgraph "CONFIGS Dictionary"
        A["vlm_rl config"] --> B["reward_fn: 'reward_fn5'"]
        A --> C["reward_params: reward_fn_5_default"]
        A --> D["clip_reward_params: reward_clg"]
        A --> E["vlm_reward_type: 'VLM-RL'"]
    end
    
    subgraph "reward_params Examples"
        F["reward_fn_5_default"] --> G["early_stop: True"]
        F --> H["target_speed: 25.0"]
        F --> I["max_distance: 3.0"]
        F --> J["penalty_reward: -10"]
        
        K["reward_fn_5_best"] --> L["max_distance: 2.0"]
        K --> M["max_std_center_lane: 0.35"]
    end
    
    subgraph "clip_reward_params Examples"
        N["reward_clg"] --> O["target_prompts: collision scenes"]
        N --> P["pretrained_model: ViT-bigG-14"]
        
        Q["reward_vlm_rm"] --> R["alpha: 0.5"]
        Q --> S["baseline_prompts: safe driving"]
    end
    
    C --> F
    C --> K
    D --> N
    D --> Q
```

Sources: [config.py:160-237](), [config.py:265-383]()

### Configuration Examples

| Config Name | Algorithm | Base Reward | VLM Type | Key Features |
|-------------|-----------|-------------|----------|--------------|
| `vlm_rl` | CLIP-SAC | reward_fn5 | VLM-RL | Collision detection prompts |
| `lord` | CLIP-SAC | reward_fn5 | LORD | Single collision prompt |
| `vlm_rm` | CLIP-SAC | reward_fn5 | VLM-RM | Baseline comparison with alpha |
| `tirl_sac` | SAC | reward_fn_simple | None | Traditional collision-only |
| `revolve` | SAC | reward_fn_revolve | None | Revolve paper implementation |

## Terminal State Management

The `create_reward_fn` wrapper handles terminal state detection and penalty application:

### Early Stopping Conditions

| Condition | Threshold | Behavior |
|-----------|-----------|----------|
| Low Speed | < 1.0 km/h for 90 seconds | Terminate with "Vehicle stopped" |
| Off-track | distance_from_center > max_distance | Terminate with "Off-track" |
| Excessive Speed | speed > max_speed | Terminate with "Too fast" |

### Penalty Application

When terminal states occur, specific penalties are applied:
- `reward_fn5`: Applies `penalty_reward` (typically -10)
- Other functions: May have different penalty strategies

Sources: [carla_env/rewards.py:19-63]()

## Implementation Details

### Reward Function Registration

All reward functions are registered in the `reward_functions` dictionary using the `create_reward_fn` wrapper:

```python
reward_functions["reward_fn5"] = create_reward_fn(reward_fn5)
reward_functions["reward_fn_revolve"] = create_reward_fn(reward_fn_revolve)
```

### Environment Integration

The reward functions access environment state through the `env` parameter, which provides:
- `env.vehicle`: Vehicle state and control
- `env.collision_state`: Collision detection
- `env.distance_from_center`: Lane positioning
- `env.current_waypoint`: Navigation reference
- `env.terminal_state`: Episode termination flag

Sources: [carla_env/rewards.py:287-319](), [carla_env/rewards.py:65-126]()

---

# Page: State Space and Observations

# State Space and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)
- [config.py](config.py)

</details>



This document covers the observation space definitions, state configurations, and neural network architectures used to process different input types in the VLM-RL system. This includes vehicle measurements, visual sensors, navigation data, and their corresponding feature extraction mechanisms.

For information about reward computation that uses these observations, see [Reward Functions](#2.2). For details about neural network training algorithms that process these features, see [Algorithm Configurations](#2.1).

## State Space Configuration System

The VLM-RL system uses a centralized configuration approach to define different state space compositions. The `states` dictionary in `config.py` provides five predefined state configurations that can be mixed and matched with different algorithms.

```mermaid
graph TB
    A["states Dictionary"] --> B["State 1: Basic Control"]
    A --> C["State 2: Simplified"]
    A --> D["State 3: Waypoint-based"]
    A --> E["State 4: Goal-aware"]
    A --> F["State 5: Vision-enhanced"]
    
    B --> G["steer, throttle, speed, angle_next_waypoint, maneuver"]
    C --> H["steer, throttle, speed, maneuver"]
    D --> I["steer, throttle, speed, waypoints"]
    E --> J["steer, throttle, speed, angle_next_waypoint, maneuver, distance_goal"]
    F --> K["steer, throttle, speed, waypoints, seg_camera"]
```

**Sources:** [config.py:152-158]()

## Observation Types and Data Sources

The system processes multiple types of observations through the `create_encode_state_fn` function, which creates both the observation space definition and the encoding logic.

### Measurement Categories

| Category | Components | Data Source | Observation Space |
|----------|------------|-------------|-------------------|
| **Vehicle Control** | `steer`, `throttle` | Vehicle control state | Box([-1,1], [0,1]) |
| **Motion State** | `speed` | Vehicle velocity | Box([0, 120]) |
| **Navigation** | `angle_next_waypoint` | Waypoint geometry | Box([-π, π]) |
| **Maneuver** | `maneuver` | Road behavior | Discrete(4) |
| **Path Planning** | `waypoints` | Route waypoints | Box([-50,50], shape=(15,2)) |
| **Visual Sensors** | `seg_camera`, `rgb_camera` | Camera observations | Box([0,255], shape=(*obs_res,3)) |
| **Goal Tracking** | `end_wp_vector`, `distance_goal` | Destination data | Box([-50,50], [0,1500]) |

**Sources:** [carla_env/state_commons.py:26-36](), [carla_env/state_commons.py:38-60]()

## Neural Network Feature Extraction

The system uses specialized neural network architectures to process different observation types, particularly for visual inputs.

```mermaid
graph TB
    A["observation_space"] --> B["CustomMultiInputExtractor"]
    B --> C["Dict Space Check"]
    
    C --> D["seg_camera Key"]
    C --> E["Other Keys"]
    
    D --> F["CustomCNN"]
    E --> G["nn.Flatten()"]
    
    F --> H["Conv2D Layers"]
    H --> I["16→32→64→128→256 channels"]
    I --> J["Linear Layer + ReLU"]
    
    G --> K["Flattened Features"]
    
    J --> L["Concatenated Features"]
    K --> L
```

**Sources:** [config.py:60-89](), [config.py:14-57]()

### CustomCNN Architecture

The `CustomCNN` class provides convolutional feature extraction for visual inputs with two different architectures based on input channels:

- **RGB Images (3 channels)**: 5-layer CNN with kernel sizes [5,3,3,3,3] and strides [2,2,2,2,1]
- **Other Images**: 6-layer CNN with kernel sizes [5,5,5,3,3,3] and strides [2,2,2,2,2,1]

Both architectures output 256-dimensional feature vectors through a final linear layer.

**Sources:** [config.py:14-57]()

## State Encoding Implementation

The `encode_state` function dynamically constructs observations based on the active measurement flags, handling the conversion from environment state to structured observation dictionaries.

```mermaid
graph TB
    A["env (CarlaEnv)"] --> B["encode_state Function"]
    B --> C["vehicle_measures List"]
    B --> D["maneuver Value"]
    B --> E["waypoints Array"]
    B --> F["Camera Observations"]
    B --> G["Goal Vectors"]
    
    C --> H["steer: env.vehicle.control.steer"]
    C --> I["throttle: env.vehicle.control.throttle"]
    C --> J["speed: env.vehicle.get_speed()"]
    C --> K["angle: env.vehicle.get_angle(waypoint)"]
    
    E --> L["Relative Waypoint Calculation"]
    L --> M["get_displacement_vector()"]
    M --> N["Vehicle-relative Coordinates"]
    
    F --> O["env.observation (Camera Data)"]
    
    G --> P["end_wp_vector Calculation"]
    G --> Q["distance_goal: Waypoints Remaining"]
```

**Sources:** [carla_env/state_commons.py:62-107]()

### Waypoint Processing

The waypoint encoding transforms global waypoint coordinates into vehicle-relative coordinates using displacement vectors:

1. Extract next 15 waypoints from route
2. Convert to vehicle-relative coordinates using `get_displacement_vector`
3. Pad missing waypoints by extrapolating from the last available direction vector

**Sources:** [carla_env/state_commons.py:72-88]()

## Algorithm-Specific Configurations

Different RL algorithms require specific feature extraction configurations through the `policy_kwargs` parameter:

| Algorithm | Feature Extractor | Features Dim | Net Architecture |
|-----------|------------------|--------------|------------------|
| **PPO** | `CustomMultiInputExtractor` | 256 | pi=[500,300], vf=[500,300] |
| **SAC** | Default | N/A | [400,300] |
| **SAC_CLIP** | `CustomMultiInputExtractor` | 256 | [500,300] |

**Sources:** [config.py:92-149]()

## Visual Observation Processing

For vision-enhanced configurations, the system supports multiple visual input modes:

- **Standard Camera**: RGB or segmentation camera at configurable resolution (`obs_res`)
- **Bird's Eye View**: Segmentation BEV with shape (192,192,6) when `use_seg_bev=True`
- **Combined Visual**: Both RGB and segmentation BEV for VLM-enhanced algorithms

The `seg_camera` observation space is dynamically adjusted based on BEV usage flags in the configuration.

**Sources:** [carla_env/state_commons.py:52-53](), [carla_env/state_commons.py:58-59]()

---

# Page: CARLA Environment System

# CARLA Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)

</details>



This document covers the CARLA environment integration system that provides a gym-compatible interface for reinforcement learning agents to interact with the CARLA autonomous driving simulator. The system handles environment lifecycle, observation processing, vehicle control, navigation, and sensor management.

For information about the navigation agents and planners that work within this environment, see [Navigation System](#3.2). For details about the reward functions that evaluate agent performance, see [Reward Functions](#2.2).

## Core Environment Interface

The `CarlaRouteEnv` class serves as the primary interface between reinforcement learning algorithms and the CARLA simulator. It implements the standard OpenAI Gym environment interface while providing autonomous driving-specific features.

```mermaid
graph TB
    subgraph "Gym Interface"
        A["CarlaRouteEnv"] --> B["reset()"]
        A --> C["step(action)"]
        A --> D["render(mode)"]
        A --> E["close()"]
    end
    
    subgraph "CARLA Integration"
        F["carla.Client"] --> G["carla.World"]
        G --> H["Vehicle Actor"]
        G --> I["Sensor Actors"]
        G --> J["Traffic Actors"]
    end
    
    subgraph "Configuration"
        K["CONFIG"] --> L["observation_space"]
        K --> M["reward_fn"]
        K --> N["encode_state_fn"]
    end
    
    A --> F
    B --> O["new_route()"]
    C --> P["_get_observation()"]
    C --> Q["reward_fn(self)"]
    
    K --> A
    
    style A fill:#e1f5fe
    style F fill:#f3e5f5
```

**Environment Initialization Architecture**

Sources: [carla_env/envs/carla_route_env.py:98-264]()

The environment supports both continuous and discrete action spaces, configurable observation spaces, and various rendering modes including human visualization and programmatic access to render arrays.

| Parameter | Type | Purpose |
|-----------|------|---------|
| `host`, `port` | str, int | CARLA server connection |
| `obs_res`, `viewer_res` | tuple | Observation and display resolutions |
| `action_space_type` | str | "continuous" or "discrete" action control |
| `activate_spectator` | bool | Enable third-person camera view |
| `activate_bev` | bool | Enable bird's eye view sensors |
| `start_carla` | bool | Launch CARLA server automatically |

Sources: [carla_env/envs/carla_route_env.py:103-118]()

## Environment Lifecycle Management

The environment follows a standard RL lifecycle with specialized autonomous driving functionality.

```mermaid
sequenceDiagram
    participant Agent
    participant CarlaRouteEnv as "CarlaRouteEnv"
    participant World as "carla.World" 
    participant Vehicle as "Vehicle Actor"
    participant Sensors as "Camera Sensors"
    
    Agent->>CarlaRouteEnv: reset()
    CarlaRouteEnv->>CarlaRouteEnv: new_route()
    CarlaRouteEnv->>World: spawn vehicle at start_wp
    CarlaRouteEnv->>Sensors: attach cameras to vehicle
    CarlaRouteEnv->>Agent: initial observation
    
    loop Episode Steps
        Agent->>CarlaRouteEnv: step(action)
        CarlaRouteEnv->>Vehicle: apply control (steer, throttle)
        CarlaRouteEnv->>World: tick()
        Sensors-->>CarlaRouteEnv: camera data
        CarlaRouteEnv->>CarlaRouteEnv: compute waypoint progress
        CarlaRouteEnv->>CarlaRouteEnv: reward_fn(self)
        CarlaRouteEnv->>Agent: obs, reward, done, info
    end
    
    Agent->>CarlaRouteEnv: close()
    CarlaRouteEnv->>World: destroy actors
```

**Environment Reset Process**

Sources: [carla_env/envs/carla_route_env.py:265-301]()

### Route Generation

The environment supports different route selection strategies for training and evaluation:

- **Training routes**: Mix of predefined intersection routes and random spawn points
- **Evaluation routes**: Fixed set of evaluation routes for consistent testing
- **Route completion**: Automatic new route generation when current route is completed

```python
# Predefined route sets
intersection_routes = [(57, 81), (70, 11), (70, 12), ...]  # Line 21-23
eval_routes = [(48, 21), (0, 72), (28, 83), ...]          # Line 24-25
```

Sources: [carla_env/envs/carla_route_env.py:21-25](), [carla_env/envs/carla_route_env.py:303-351]()

## Observation System

The environment provides multiple observation modalities that can be configured through the observation space parameter.

```mermaid
graph TB
    subgraph "Observation Processing Pipeline"
        A["Vehicle State"] --> B["encode_state_fn()"]
        C["RGB Camera"] --> D["_set_observation_image()"]
        E["Segmentation Camera"] --> F["_get_observation_seg_bev()"]
        G["BEV Sensors"] --> H["_set_bev_data()"]
    end
    
    subgraph "Observation Types"
        I["rgb_camera"] --> D
        J["seg_camera"] --> F
        K["seg_bev"] --> F
        L["vehicle_measurements"] --> B
    end
    
    subgraph "BEV Processing"
        M["_history_queue"] --> N["vehicle_masks"]
        M --> O["walker_masks"] 
        P["_road"] --> Q["road_mask"]
        R["_lane_marking_all"] --> S["lane_mask"]
    end
    
    F --> M
    F --> P
    F --> R
    
    style B fill:#e8f5e8
    style F fill:#fff3e0
```

**Multi-Modal Observation Architecture**

Sources: [carla_env/envs/carla_route_env.py:620-647](), [carla_env/envs/carla_route_env.py:674-740]()

### Bird's Eye View (BEV) Processing

The segmentation BEV system provides top-down semantic understanding of the driving scene:

| Mask Channel | Content | Color Code |
|--------------|---------|------------|
| `road_mask` | Driveable road surface | `COLOR_ALUMINIUM_5` |
| `lane_mask_all` | Lane markings | `COLOR_MAGENTA` |
| `lane_mask_broken` | Broken lane markings | `COLOR_MAGENTA_2` |
| `vehicle_masks` | Surrounding vehicles with history | `COLOR_BLUE` with tinting |
| `walker_masks` | Pedestrians with history | `COLOR_CYAN` with tinting |
| `ev_mask` | Ego vehicle | `COLOR_WHITE` |

The BEV system maintains a history queue to track temporal information about dynamic objects.

Sources: [carla_env/envs/carla_route_env.py:674-740](), [carla_env/envs/carla_route_env.py:27-39]()

## Action System

The environment supports both continuous and discrete action spaces for vehicle control.

```mermaid
graph LR
    subgraph "Action Processing"
        A["Agent Action"] --> B{"action_space_type"}
        B -->|"continuous"| C["[steer, throttle]"]
        B -->|"discrete"| D["discrete_actions[action]"]
    end
    
    subgraph "Vehicle Control"
        C --> E["smooth_action()"]
        D --> E
        E --> F["vehicle.control.steer"]
        E --> G["vehicle.control.throttle"] 
        E --> H["vehicle.control.brake"]
    end
    
    subgraph "Action Smoothing"
        I["action_smoothing"] --> E
        J["previous_steer"] --> E
    end
    
    style E fill:#e1f5fe
```

**Action Space Configuration**

Sources: [carla_env/envs/carla_route_env.py:148-154](), [carla_env/envs/carla_route_env.py:435-447]()

### Discrete Action Space

The system provides 30 predefined discrete actions covering different combinations of throttle and steering:

- **Braking**: `[-1.0, 0.0]` (action 0)
- **High throttle**: `[0.7, steer]` with steering from -0.5 to 0.5 (actions 1-9)
- **Medium throttle**: `[0.3, steer]` with steering from -0.7 to 0.7 (actions 10-20)
- **Low/no throttle**: `[0.0, steer]` with steering from -1.0 to 1.0 (actions 21-29)

Sources: [carla_env/envs/carla_route_env.py:53-84]()

## Navigation and Route Management

The environment handles waypoint-based navigation and route completion tracking.

```mermaid
graph TB
    subgraph "Route Management"
        A["start_wp"] --> B["route_waypoints"]
        B --> C["current_waypoint_index"]
        D["end_wp"] --> B
    end
    
    subgraph "Waypoint Tracking"
        E["vehicle.get_transform()"] --> F["waypoint progress check"]
        F --> G["current_waypoint"]
        F --> H["next_waypoint"]
        G --> I["current_road_maneuver"]
    end
    
    subgraph "Navigation State"
        J["distance_from_center"] --> K["center_lane_deviation"]
        L["routes_completed"] --> M["progress tracking"]
        N["distance_traveled"] --> M
    end
    
    C --> G
    C --> H
    G --> J
    
    style F fill:#f3e5f5
    style M fill:#e8f5e8
```

**Navigation State Computation**

Sources: [carla_env/envs/carla_route_env.py:465-489]()

### Route Completion Logic

The system tracks progress through waypoints using forward vector dot product calculations to determine when waypoints are passed. Route completion triggers either new route generation (training) or episode termination (evaluation).

Sources: [carla_env/envs/carla_route_env.py:467-485]()

## Sensor and Visualization Systems

The environment manages multiple camera sensors for observation and visualization.

| Sensor Type | Purpose | Transform | Resolution |
|-------------|---------|-----------|------------|
| `dashcam` | Primary observation | `sensor_transforms["dashboard"]` | `obs_res` |
| `camera` | Spectator view | `sensor_transforms["spectator"]` | `viewer_res` |
| `bev_spectator` | BEV visualization | `sensor_transforms["birdview0"]` | `height//2 × height//2` |
| `bev` | BEV processing | `sensor_transforms["birdview1"]` | `517 × 517` |

### Collision and Lane Invasion Detection

The environment monitors vehicle behavior through collision and lane invasion sensors:

- **Collision detection**: Triggers terminal state and collision metrics
- **Lane invasion**: Provides feedback for lane discipline monitoring

Sources: [carla_env/envs/carla_route_env.py:648-661]()

## Integration Architecture

The CARLA environment system integrates with multiple components of the VLM-RL framework.

```mermaid
graph TB
    subgraph "External Systems"
        A["CARLA Server"] --> B["carla.Client"]
        C["CONFIG"] --> D["Environment Parameters"]
    end
    
    subgraph "CarlaRouteEnv Core"
        E["__init__()"] --> F["reset()"]
        F --> G["step()"]
        G --> H["render()"]
        G --> I["close()"]
    end
    
    subgraph "Component Integration"
        J["reward_fn"] --> G
        K["encode_state_fn"] --> G
        L["World"] --> M["Vehicle"]
        L --> N["Camera Sensors"]
        L --> O["Traffic Actors"]
    end
    
    subgraph "Data Flow"
        P["Observations"] --> Q["RL Agent"]
        Q --> R["Actions"]
        R --> G
    end
    
    B --> L
    D --> E
    G --> P
    
    style G fill:#e1f5fe
    style L fill:#f3e5f5
```

**System Integration Points**

Sources: [carla_env/envs/carla_route_env.py:11](), [carla_env/envs/carla_route_env.py:15]()

The environment serves as the central integration point between:
- **Configuration system**: Global `CONFIG` object for parameter management
- **Reward functions**: Pluggable reward computation
- **State encoding**: Configurable observation processing
- **Navigation system**: Route planning and waypoint management
- **VLM reward system**: Visual data provision for CLIP-based rewards

Sources: [carla_env/envs/carla_route_env.py:105-107](), [carla_env/envs/carla_route_env.py:161-162](), [carla_env/envs/carla_route_env.py:503-506]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/wrappers.py](carla_env/wrappers.py)

</details>



This document covers the `CarlaRouteEnv` class, which provides the primary OpenAI Gym interface for the VLM-RL system. This environment wraps the CARLA simulator and provides standardized observation processing, action handling, and reward computation for reinforcement learning agents.

For information about the navigation system and autonomous agents, see [Navigation System](#3.2). For details about vehicle control and sensor management, see [Vehicle Control and Sensors](#3.3).

## Core Environment Class

The `CarlaRouteEnv` class serves as the main interface between RL algorithms and the CARLA simulator, implementing the standard OpenAI Gym interface with `reset()`, `step()`, `render()`, and `close()` methods.

### Class Architecture

```mermaid
classDiagram
    class CarlaRouteEnv {
        +gym.Env
        +observation_space
        +action_space
        +world: World
        +vehicle: Vehicle
        +reward_fn: callable
        +encode_state_fn: callable
        +step(action)
        +reset(is_training)
        +render(mode)
        +close()
        -_get_observation()
        -_get_observation_seg_bev()
    }
    
    class World {
        +client: carla.Client
        +world: carla.World
        +map: carla.Map
        +actor_list: list
        +tick()
        +destroy()
    }
    
    class Vehicle {
        +CarlaActorBase
        +control: VehicleControl
        +collision_sensor: CollisionSensor
        +lane_sensor: LaneInvasionSensor
        +get_speed()
        +get_angle(waypoint)
        +tick()
    }
    
    class Camera {
        +CarlaActorBase
        +on_recv_image: callable
        +color_converter
        +process_camera_input()
    }
    
    CarlaRouteEnv --> World : manages
    CarlaRouteEnv --> Vehicle : controls
    CarlaRouteEnv --> Camera : observes
    World --> Vehicle : spawns
    Vehicle --> CollisionSensor : has
    Vehicle --> LaneInvasionSensor : has
```

**Sources:** [carla_env/envs/carla_route_env.py:98-263](), [carla_env/wrappers.py:417-440](), [carla_env/wrappers.py:362-411]()

### Environment Initialization

The `CarlaRouteEnv` constructor accepts multiple configuration parameters that determine the environment's behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `host`, `port` | str, int | CARLA server connection |
| `viewer_res`, `obs_res` | tuple | Display and observation resolution |
| `reward_fn` | callable | Custom reward function |
| `observation_space` | gym.Space | Defines observation structure |
| `encode_state_fn` | callable | State encoding function |
| `action_space_type` | str | "continuous" or "discrete" |
| `activate_spectator` | bool | Enable spectator camera |
| `activate_bev` | bool | Enable bird's eye view |
| `activate_seg_bev` | bool | Enable segmentation BEV |

**Sources:** [carla_env/envs/carla_route_env.py:103-118]()

## Action Space Interface

The environment supports both continuous and discrete action spaces for vehicle control.

### Action Space Configuration

```mermaid
graph TD
    A["action_space_type"] --> B{"continuous"}
    A --> C{"discrete"}
    
    B --> D["gym.spaces.Box<br/>[-1,-1] to [1,1]<br/>[steer, throttle]"]
    C --> E["gym.spaces.Discrete<br/>30 discrete actions<br/>discrete_actions dict"]
    
    D --> F["smooth_action()<br/>applies smoothing"]
    E --> G["discrete_actions lookup<br/>maps to [throttle, steer]"]
    
    F --> H["VehicleControl<br/>steer, throttle, brake"]
    G --> H
```

**Sources:** [carla_env/envs/carla_route_env.py:148-154](), [carla_env/envs/carla_route_env.py:53-84]()

The discrete action space uses a predefined mapping with 30 actions covering different combinations of throttle and steering:

```python
discrete_actions = {
    0: [-1.0, 0.0],    # Full brake, no steer
    5: [0.7, 0.0],     # High throttle, no steer  
    25: [0.0, 0.0],    # No action
    29: [0.0, 1.0],    # No throttle, full right steer
    # ... 26 other combinations
}
```

**Sources:** [carla_env/envs/carla_route_env.py:53-84]()

## Observation Processing

The environment provides flexible observation processing through configurable state encoding functions and multiple sensor modalities.

### Observation Pipeline

```mermaid
flowchart TD
    A["Raw Sensor Data"] --> B{"use_seg_bev?"}
    
    B -->|true| C["_get_observation_seg_bev()"]
    B -->|false| D["_get_observation()"]
    
    C --> E["Bird's Eye View Processing"]
    D --> F["Camera Image Processing"]
    
    E --> G["Segmentation Masks<br/>road, lane, vehicles, walkers"]
    F --> H["RGB Camera Images<br/>dashboard, spectator"]
    
    G --> I["encode_state_fn()"]
    H --> I
    
    I --> J["Final Observation<br/>Dict or Array"]
    
    K["Vehicle State<br/>speed, position, angle"] --> I
    L["Navigation State<br/>waypoints, maneuvers"] --> I
```

**Sources:** [carla_env/envs/carla_route_env.py:450-456](), [carla_env/envs/carla_route_env.py:674-741]()

### Segmentation Bird's Eye View

The environment supports advanced bird's eye view processing with semantic segmentation:

```mermaid
graph TB
    A["Vehicle Transform"] --> B["_get_warp_transform()"]
    B --> C["Affine Transform Matrix"]
    
    D["Static Map Data<br/>road, lane markings"] --> E["cv2.warpAffine()"]
    F["Dynamic Actors<br/>vehicles, pedestrians"] --> G["_get_history_masks()"]
    
    C --> E
    C --> G
    
    E --> H["Road Masks"]
    G --> I["Actor Masks with History"]
    
    H --> J["Combined BEV Image<br/>192x192 resolution"]
    I --> J
    
    K["History Queue<br/>maxlen=20"] --> G
```

**Sources:** [carla_env/envs/carla_route_env.py:674-741](), [carla_env/envs/carla_route_env.py:758-776]()

The BEV processing uses pre-computed HDF5 map data loaded during initialization:

**Sources:** [carla_env/envs/carla_route_env.py:189-196]()

## Environment Lifecycle

### Step Method Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CarlaRouteEnv"
    participant World as "CARLA World"
    participant Vehicle as "Vehicle"
    participant Sensors as "Camera/Sensors"
    
    Agent->>Env: step(action)
    
    alt action is not None
        Env->>Env: Process action (continuous/discrete)
        Env->>Vehicle: Apply control (steer, throttle, brake)
    end
    
    Env->>World: tick()
    World->>Sensors: Capture sensor data
    Sensors-->>Env: Image buffers
    
    Env->>Env: _get_observation() or _get_observation_seg_bev()
    Env->>Env: Update waypoint progress
    Env->>Env: Calculate distance_from_center
    Env->>Env: reward_fn(self)
    Env->>Env: encode_state_fn(self)
    
    Env-->>Agent: observation, reward, done, info
```

**Sources:** [carla_env/envs/carla_route_env.py:424-566]()

### Route Management

The environment automatically manages routes between spawn points:

```mermaid
graph TD
    A["new_route()"] --> B{"eval mode?"}
    
    B -->|false| C["intersection_routes<br/>or random spawn points"]
    B -->|true| D["eval_routes<br/>fixed evaluation routes"]
    
    C --> E["compute_route_waypoints()"]
    D --> E
    
    E --> F{"route_length > 1?"}
    F -->|false| G["Regenerate route"]
    F -->|true| H["Set vehicle transform<br/>to start waypoint"]
    
    G --> C
    H --> I["Spawn traffic vehicles<br/>if activate_traffic_flow"]
```

**Sources:** [carla_env/envs/carla_route_env.py:303-351](), [carla_env/envs/carla_route_env.py:21-25]()

## Environment State and Rewards

### State Information Available

The environment exposes comprehensive state information through the `info` dictionary returned by `step()`:

| Key | Description |
|-----|-------------|
| `total_reward` | Cumulative episode reward |
| `routes_completed` | Progress through route (fractional) |
| `total_distance` | Distance traveled in meters |
| `avg_center_dev` | Average lane center deviation |
| `avg_speed` | Average speed in km/h |
| `centering_factor` | Lane centering quality (0-1) |
| `angle_factor` | Heading alignment quality (0-1) |
| `collision_state` | Whether collision occurred |
| `render_array` | BEV image for rendering |

**Sources:** [carla_env/envs/carla_route_env.py:540-557]()

### Configurable Reward and State Functions

The environment accepts custom reward and state encoding functions:

```python
# Custom reward function receives the environment instance
self.reward_fn = (lambda x: 0) if not callable(reward_fn) else reward_fn

# Custom state encoding function processes observations
self.encode_state_fn = (lambda x: x) if not callable(encode_state_fn) else encode_state_fn
```

**Sources:** [carla_env/envs/carla_route_env.py:161-162]()

These functions are called during each step to compute rewards and encode observations according to the configured algorithm requirements.

## Integration with CARLA Simulator

### Connection Management

The environment manages the connection to CARLA server and can optionally launch CARLA automatically:

```mermaid
graph TD
    A["CarlaRouteEnv.__init__()"] --> B{"start_carla?"}
    
    B -->|true| C["Launch CARLA subprocess<br/>CarlaUE4.sh with args"]
    B -->|false| D["Connect to existing CARLA"]
    
    C --> E["Wait 5 seconds"]
    E --> F["carla.Client(host, port)"]
    D --> F
    
    F --> G["Load world (town)"]
    G --> H["Configure synchronous mode<br/>fixed_delta_seconds"]
    H --> I["Spawn vehicle and sensors"]
```

**Sources:** [carla_env/envs/carla_route_env.py:120-137](), [carla_env/envs/carla_route_env.py:198-217]()

### Sensor Setup

Multiple camera sensors are configured based on observation space requirements:

```python
# Dashboard camera for observations
if not self.use_seg_bev:
    self.dashcam = Camera(self.world, out_width, out_height,
                          transform=sensor_transforms["dashboard"],
                          attach_to=self.vehicle)

# Spectator camera for visualization  
if self.activate_spectator:
    self.camera = Camera(self.world, width, height,
                         transform=sensor_transforms["spectator"],
                         attach_to=self.vehicle)
```

**Sources:** [carla_env/envs/carla_route_env.py:234-250](), [carla_env/wrappers.py:123-130]()

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/navigation/agent.py](carla_env/navigation/agent.py)
- [carla_env/navigation/basic_agent.py](carla_env/navigation/basic_agent.py)
- [carla_env/navigation/global_route_planner.py](carla_env/navigation/global_route_planner.py)
- [carla_env/navigation/local_planner.py](carla_env/navigation/local_planner.py)

</details>



The navigation system provides autonomous driving capabilities for vehicles in the CARLA simulation environment. It implements a hierarchical planning architecture with global route planning, local trajectory following, and reactive obstacle avoidance. The system consists of agent classes that coordinate between high-level route planning and low-level vehicle control.

For vehicle control mechanisms and PID controllers, see [Vehicle Control and Sensors](#3.3). For the overall CARLA environment interface, see [Environment Interface](#3.1).

## Agent Architecture

The navigation system is built around a hierarchical agent architecture with a base `Agent` class that provides common functionality for traffic light detection and vehicle hazard avoidance, and specialized implementations like `BasicAgent` for goal-directed navigation.

### Agent Class Hierarchy

```mermaid
classDiagram
    class Agent {
        -_vehicle: carla.Vehicle
        -_proximity_threshold: float
        -_local_planner: LocalPlanner
        -_world: carla.World
        -_map: carla.Map
        +run_step(debug) VehicleControl
        +_is_light_red(lights_list) tuple
        +_is_vehicle_hazard(vehicle_list) tuple
        +emergency_stop() VehicleControl
    }
    
    class BasicAgent {
        -_state: AgentState
        -_target_speed: float
        -_grp: GlobalRoutePlanner
        +set_destination(location) void
        +_trace_route(start_wp, end_wp) list
        +run_step(debug) VehicleControl
    }
    
    class AgentState {
        <<enumeration>>
        NAVIGATING
        BLOCKED_BY_VEHICLE
        BLOCKED_RED_LIGHT
    }
    
    Agent <|-- BasicAgent
    BasicAgent --> AgentState
    Agent --> LocalPlanner
    BasicAgent --> GlobalRoutePlanner
```

**Sources:** [carla_env/navigation/agent.py:28-207](), [carla_env/navigation/basic_agent.py:20-125](), [carla_env/navigation/agent.py:19-26]()

### Agent State Management

The agent system uses `AgentState` enumeration to track the current navigation state. The `BasicAgent` transitions between states based on detected hazards:

| State | Description | Trigger |
|-------|-------------|---------|
| `NAVIGATING` | Normal navigation following waypoints | No hazards detected |
| `BLOCKED_BY_VEHICLE` | Stopped due to vehicle ahead | `_is_vehicle_hazard()` returns True |
| `BLOCKED_RED_LIGHT` | Stopped at red traffic light | `_is_light_red()` returns True |

**Sources:** [carla_env/navigation/agent.py:19-26](), [carla_env/navigation/basic_agent.py:100-116]()

## Global Route Planning

The global route planning system uses graph-based pathfinding to compute optimal routes between locations. The `GlobalRoutePlanner` builds a NetworkX graph representation of the road network and uses A* algorithm for path search.

### Graph Construction Process

```mermaid
flowchart TD
    A["GlobalRoutePlanner.setup()"] --> B["_dao.get_topology()"]
    B --> C["_build_graph()"]
    C --> D["Build NetworkX DiGraph"]
    C --> E["Create id_map and road_id_to_edge"]
    C --> F["Add nodes and edges with attributes"]
    F --> G["_find_loose_ends()"]
    G --> H["_lane_change_link()"]
    H --> I["Graph ready for pathfinding"]
    
    D --> J["Graph nodes: (x,y,z) positions"]
    D --> K["Graph edges: entry/exit vectors, path"]
```

**Sources:** [carla_env/navigation/global_route_planner.py:37-46](), [carla_env/navigation/global_route_planner.py:47-103]()

### Route Planning Pipeline

```mermaid
sequenceDiagram
    participant BA as BasicAgent
    participant GRP as GlobalRoutePlanner
    participant NX as NetworkX Graph
    participant DAO as GlobalRoutePlannerDAO
    
    BA->>GRP: trace_route(origin, destination)
    GRP->>GRP: _path_search(origin, destination)
    GRP->>GRP: _localize(origin)
    GRP->>GRP: _localize(destination)
    GRP->>NX: astar_path(start, end, heuristic, weight)
    NX-->>GRP: node_path
    
    loop For each edge in path
        GRP->>GRP: _turn_decision(index, route)
        GRP->>GRP: Calculate RoadOption
    end
    
    GRP-->>BA: List[(Waypoint, RoadOption)]
```

**Sources:** [carla_env/navigation/global_route_planner.py:356-404](), [carla_env/navigation/global_route_planner.py:221-238](), [carla_env/navigation/basic_agent.py:64-82]()

### Road Option Decision Logic

The global planner computes turn decisions using vector analysis between road segments. The `_turn_decision()` method analyzes the angle deviation between current and next segments to determine the appropriate `RoadOption`.

| RoadOption | Value | Description |
|------------|-------|-------------|
| `LANEFOLLOW` | 0 | Continue in current lane |
| `LEFT` | 1 | Turn left at intersection |
| `RIGHT` | 2 | Turn right at intersection |
| `STRAIGHT` | 3 | Go straight through intersection |
| `CHANGELANELEFT` | 5 | Change to left lane |
| `CHANGELANERIGHT` | 6 | Change to right lane |
| `VOID` | -1 | Invalid/undefined option |

**Sources:** [carla_env/navigation/local_planner.py:20-31](), [carla_env/navigation/global_route_planner.py:263-322]()

## Local Planning and Control

The `LocalPlanner` implements low-level waypoint following using PID controllers for both lateral (steering) and longitudinal (speed) control. It maintains a queue of waypoints and executes trajectory following in real-time.

### Local Planner Control Loop

```mermaid
flowchart TD
    A["LocalPlanner.run_step()"] --> B{"Enough waypoints\nin queue?"}
    B -->|No| C["_compute_next_waypoints(k=100)"]
    B -->|Yes| D["Check waypoint buffer"]
    C --> D
    D --> E{"Buffer empty?"}
    E -->|Yes| F["Fill buffer from queue"]
    E -->|No| G["Get target waypoint"]
    F --> G
    G --> H["VehiclePIDController.run_step()"]
    H --> I["Generate VehicleControl"]
    I --> J["Purge obsolete waypoints"]
    J --> K["Return control"]
    
    C --> L["Get next waypoints from current"]
    L --> M{"Multiple options?"}
    M -->|No| N["RoadOption.LANEFOLLOW"]
    M -->|Yes| O["Random choice from options"]
    N --> P["Add to queue"]
    O --> P
```

**Sources:** [carla_env/navigation/local_planner.py:192-246](), [carla_env/navigation/local_planner.py:156-184]()

### PID Controller Configuration

The local planner initializes separate PID controllers for lateral and longitudinal control with configurable parameters:

```python
# Default lateral control parameters
args_lateral_dict = {
    'K_P': 1.95,  # Proportional gain
    'K_D': 0.01,  # Derivative gain  
    'K_I': 1.4,   # Integral gain
    'dt': 1.0/20.0 # Time step
}

# Default longitudinal control parameters  
args_longitudinal_dict = {
    'K_P': 1.0,
    'K_D': 0,
    'K_I': 1,
    'dt': 1.0/20.0
}
```

**Sources:** [carla_env/navigation/local_planner.py:108-117](), [carla_env/navigation/local_planner.py:134-136]()

## Traffic Management and Hazard Detection

The navigation system implements reactive behaviors for traffic lights and vehicle obstacles through specialized detection methods in the base `Agent` class.

### Traffic Light Detection

The system supports both European and US style traffic light detection with different behavioral patterns:

- **European Style**: Simple distance-based detection on same road/lane
- **US Style**: Intersection-aware detection with angle-based selection

```mermaid
flowchart TD
    A["_is_light_red(lights_list)"] --> B{"Map is Town01/Town02?"}
    B -->|Yes| C["_is_light_red_europe_style()"]
    B -->|No| D["_is_light_red_us_style()"]
    
    C --> E["Check same road_id and lane_id"]
    E --> F["is_within_distance_ahead()"]
    F --> G{"Light state == Red?"}
    G -->|Yes| H["Return (True, traffic_light)"]
    G -->|No| I["Return (False, None)"]
    
    D --> J{"At intersection?"}
    J -->|Yes| K["Return (False, None)"]
    J -->|No| L["Check target_waypoint.is_intersection"]
    L --> M["Find best traffic light by angle"]
    M --> N{"Light state == Red?"}
    N -->|Yes| H
    N -->|No| I
```

**Sources:** [carla_env/navigation/agent.py:61-153](), [carla_env/navigation/agent.py:73-76]()

### Vehicle Hazard Detection

The `_is_vehicle_hazard()` method detects blocking vehicles using road topology and distance thresholds:

1. Filter out ego vehicle from detection
2. Check if target vehicle is on same road and lane
3. Use `is_within_distance_ahead()` with `_proximity_threshold` (default 10.0m)
4. Return blocking vehicle if detected within threshold

**Sources:** [carla_env/navigation/agent.py:155-193](), [carla_env/navigation/agent.py:39]()

### Emergency Stop Behavior

When hazards are detected, agents execute emergency stop control:

```python
def emergency_stop(self):
    control = carla.VehicleControl()
    control.steer = 0.0
    control.throttle = 0.0  
    control.brake = 1.0
    control.hand_brake = False
    return control
```

**Sources:** [carla_env/navigation/agent.py:195-206](), [carla_env/navigation/basic_agent.py:117-118]()

---

# Page: Vehicle Control and Sensors

# Vehicle Control and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/navigation/controller.py](carla_env/navigation/controller.py)
- [carla_env/wrappers.py](carla_env/wrappers.py)

</details>



This page documents the low-level vehicle control systems and sensor management components that interface directly with the CARLA simulator. It covers PID-based vehicle controllers for steering and throttle control, as well as the sensor wrapper classes for cameras, collision detection, lane invasion detection, and LiDAR.

For higher-level navigation and path planning, see [Navigation System](#3.2). For the main environment interface and observation processing, see [Environment Interface](#3.1).

## PID Vehicle Control System

The VLM-RL system uses PID (Proportional-Integral-Derivative) controllers for precise vehicle control within the CARLA simulation environment. The control system is implemented as a two-level hierarchy combining lateral (steering) and longitudinal (throttle) control.

### Control Architecture

```mermaid
graph TB
    subgraph "PID Control System"
        A[VehiclePIDController] --> B[PIDLongitudinalController]
        A --> C[PIDLateralController]
        
        B --> D["Target Speed Input"]
        B --> E["Throttle Output [0,1]"]
        
        C --> F["Waypoint Input"]
        C --> G["Steering Output [-1,1]"]
        
        H["Vehicle State"] --> B
        H --> C
        
        I["carla.VehicleControl"] --> J["CARLA Vehicle Actor"]
        
        E --> I
        G --> I
    end
    
    subgraph "PID Parameters"
        K["K_P: Proportional Gain"]
        L["K_D: Derivative Gain"] 
        M["K_I: Integral Gain"]
        N["dt: Time Step (0.03s)"]
    end
    
    K --> B
    L --> B
    M --> B
    N --> B
    
    K --> C
    L --> C
    M --> C
    N --> C
```

Sources: [carla_env/navigation/controller.py:20-68]()

### VehiclePIDController

The `VehiclePIDController` class serves as the main interface for vehicle control, combining both lateral and longitudinal controllers into a single control step.

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(vehicle, args_lateral, args_longitudinal)` | Initialize with PID parameters | None |
| `run_step(target_speed, waypoint)` | Execute one control step | `carla.VehicleControl` |

The controller takes a target speed (km/h) and target waypoint, then returns a complete `carla.VehicleControl` object with appropriate throttle and steering values.

Sources: [carla_env/navigation/controller.py:20-68]()

### Longitudinal Control

The `PIDLongitudinalController` manages vehicle speed through throttle control using a PID algorithm with an error buffer for derivative and integral terms.

```mermaid
graph LR
    A["Target Speed"] --> B["Speed Error Calculation"]
    C["Current Speed"] --> B
    B --> D["PID Algorithm"]
    E["Error Buffer (maxlen=30)"] --> D
    D --> F["Throttle Output [0,1]"]
    D --> E
    
    subgraph "PID Components"
        G["Proportional: K_P * error"]
        H["Derivative: K_D * d_error/dt"]
        I["Integral: K_I * sum(errors) * dt"]
    end
    
    D --> G
    D --> H
    D --> I
```

The PID equation implemented is:
```
throttle = K_P * error + K_D * derivative + K_I * integral
```

Where error is `(target_speed - current_speed)` and the output is clipped to [0.0, 1.0].

Sources: [carla_env/navigation/controller.py:71-123]()

### Lateral Control

The `PIDLateralController` handles steering control by calculating the angular error between the vehicle's heading and the desired waypoint direction.

```mermaid
graph TB
    A["Target Waypoint"] --> B["Vector Calculation"]
    C["Vehicle Transform"] --> B
    B --> D["Angular Error Calculation"]
    D --> E["PID Algorithm"]
    F["Error Buffer (maxlen=10)"] --> E
    E --> G["Steering Output [-1,1]"]
    E --> F
    
    subgraph "Geometric Calculation"
        H["Vehicle Forward Vector"]
        I["Waypoint Direction Vector"]
        J["Dot Product & Cross Product"]
        K["Signed Angular Error"]
    end
    
    B --> H
    B --> I
    H --> J
    I --> J
    J --> K
    K --> D
```

The angular error is calculated using vector geometry, considering both the magnitude (dot product) and direction (cross product) of the angle between vectors.

Sources: [carla_env/navigation/controller.py:126-189]()

## Sensor Management System

The sensor system provides a unified wrapper architecture for managing various CARLA sensors including cameras, collision detectors, lane invasion sensors, and LiDAR.

### Actor Base Architecture

```mermaid
graph TB
    subgraph "Sensor Hierarchy"
        A[CarlaActorBase] --> B[Camera]
        A --> C[CollisionSensor]
        A --> D[LaneInvasionSensor]
        A --> E[Lidar]
        A --> F[Vehicle]
    end
    
    subgraph "World Management"
        G[World] --> H["actor_list[]"]
        H --> A
        G --> I["CARLA World Instance"]
    end
    
    subgraph "Lifecycle Management"
        J["__init__()"] --> K["spawn_actor()"]
        K --> L["register in actor_list"]
        L --> M["setup callbacks"]
        M --> N["destroy()"]
        N --> O["cleanup & remove"]
    end
    
    A --> J
```

All sensor classes inherit from `CarlaActorBase`, which provides common functionality for actor lifecycle management, automatic cleanup, and callback handling.

Sources: [carla_env/wrappers.py:137-162]()

### Camera Sensors

The `Camera` class provides a flexible wrapper for different types of CARLA cameras with configurable image processing.

| Parameter | Purpose | Options |
|-----------|---------|---------|
| `camera_type` | Sensor type | `"sensor.camera.rgb"`, `"sensor.camera.semantic_segmentation"` |
| `color_converter` | Image format | `carla.ColorConverter.Raw`, etc. |
| `custom_palette` | Segmentation coloring | Boolean for custom class colors |
| `transform` | Sensor placement | `carla.Transform` relative to parent |

```mermaid
graph LR
    A["CARLA Camera Actor"] --> B["Raw Image Data"]
    B --> C["Color Conversion"]
    C --> D["NumPy Array Processing"]
    D --> E["Custom Palette (Optional)"]
    E --> F["Callback Function"]
    
    subgraph "Image Processing Pipeline"
        G["image.raw_data"] --> H["np.frombuffer()"]
        H --> I["reshape(height, width, 4)"]
        I --> J["[:, :, :3] (RGB only)"]
        J --> K["[:, :, ::-1] (BGR to RGB)"]
    end
    
    B --> G
```

The camera supports custom segmentation palettes for semantic segmentation, mapping class IDs to specific RGB colors for road, vehicles, sidewalks, etc.

Sources: [carla_env/wrappers.py:290-356]()

### Collision Detection

The `CollisionSensor` class monitors vehicle collisions using CARLA's built-in collision detection.

```mermaid
graph TB
    A["CollisionSensor"] --> B["sensor.other.collision"]
    B --> C["Collision Event"]
    C --> D["on_collision callback"]
    D --> E["Event Processing"]
    
    F["Vehicle Actor"] --> G["Sensor Attachment"]
    G --> A
    
    H["Collision History"] --> I["Event Storage"]
    D --> I
```

The sensor automatically attaches to a vehicle and calls a user-defined callback function when collisions occur, maintaining a history of collision events.

Sources: [carla_env/wrappers.py:229-255]()

### Lane Invasion Detection

The `LaneInvasionSensor` detects when the vehicle crosses lane boundaries.

```mermaid
graph TB
    A["LaneInvasionSensor"] --> B["sensor.other.lane_invasion"]
    B --> C["Lane Invasion Event"]
    C --> D["on_invasion callback"]
    D --> E["Event Processing"]
    
    F["Vehicle Actor"] --> G["Sensor Attachment"]
    G --> A
```

Similar to collision detection, this sensor provides callbacks for lane boundary violations, which can be used for reward computation or safety monitoring.

Sources: [carla_env/wrappers.py:261-283]()

### LiDAR Processing

The `Lidar` class processes 3D point cloud data from CARLA's LiDAR sensor and converts it to 2D visualization.

```mermaid
graph TB
    A["CARLA LiDAR Sensor"] --> B["Raw Point Cloud Data"]
    B --> C["Point Processing"]
    C --> D["2D Projection"]
    D --> E["Image Generation"]
    E --> F["Callback Function"]
    
    subgraph "LiDAR Configuration"
        G["points_per_second: 50000"]
        H["channels: 64"]
        I["range: 20m"]
        J["upper_fov: 10°"]
        K["lower_fov: -20°"]
        L["horizontal_fov: 110°"]
    end
    
    A --> G
    
    subgraph "Point Cloud Processing"
        M["np.frombuffer(raw_data)"] --> N["reshape(points, 4)"]
        N --> O["[:, :2] (x, y coordinates)"]
        O --> P["Scale to image size"]
        P --> Q["Generate 2D image"]
    end
    
    B --> M
```

The LiDAR data is processed from 4D points (x, y, z, intensity) to 2D image coordinates for visualization purposes.

Sources: [carla_env/wrappers.py:168-223]()

## Vehicle Wrapper Integration

The `Vehicle` class combines the base actor functionality with integrated sensor management and vehicle-specific utilities.

### Vehicle Class Architecture

```mermaid
graph TB
    subgraph "Vehicle Components"
        A[Vehicle] --> B[CarlaActorBase]
        A --> C["carla.VehicleControl"]
        A --> D[CollisionSensor]
        A --> E[LaneInvasionSensor]
    end
    
    subgraph "Vehicle Methods"
        F["get_speed()"] --> G["Calculate from velocity"]
        H["get_angle(waypoint)"] --> I["Angular difference"]
        J["get_closest_waypoint()"] --> K["Map projection"]
        L["set_autopilot()"] --> M["CARLA autopilot"]
    end
    
    A --> F
    A --> H
    A --> J
    A --> L
    
    subgraph "Sensor Integration"
        N["on_collision_fn"] --> D
        O["on_invasion_fn"] --> E
    end
```

The vehicle automatically creates collision and lane invasion sensors if callback functions are provided during initialization.

Sources: [carla_env/wrappers.py:362-410]()

## Utility Functions

The wrappers module includes several utility functions for coordinate transformations and geometric calculations used throughout the sensor and control systems.

### Coordinate Transformations

| Function | Purpose | Returns |
|----------|---------|---------|
| `get_displacement_vector(car_pos, waypoint_pos, theta)` | Calculate relative waypoint position | 3D displacement vector |
| `vector(carla_object)` | Convert CARLA objects to NumPy arrays | `np.array` |
| `get_image_point(loc, K, w2c)` | Project 3D point to 2D image | 2D image coordinates |

### Geometric Calculations

| Function | Purpose | Returns |
|----------|---------|---------|
| `angle_diff(v0, v1)` | Signed angle between 2D vectors | Angle in radians |
| `distance_to_line(A, B, p)` | Point-to-line distance | Distance in meters |
| `smooth_action(old_value, new_value, smooth_factor)` | Action smoothing | Smoothed value |

```mermaid
graph LR
    subgraph "Coordinate System Transformations"
        A["CARLA World Coordinates"] --> B["Vehicle Local Coordinates"]
        B --> C["Camera Coordinates"]
        C --> D["Image Pixel Coordinates"]
        
        E["Rotation Matrix R"] --> B
        F["Translation Matrix T"] --> B
        G["Camera Matrix K"] --> D
        H["World-to-Camera Matrix"] --> C
    end
```

These utilities handle the complex coordinate transformations between CARLA's world coordinate system, vehicle-local coordinates, and image pixel coordinates for sensor data processing.

Sources: [carla_env/wrappers.py:11-121]()

---

# Page: Tools and Utilities

# Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/tools/hud.py](carla_env/tools/hud.py)
- [carla_env/tools/misc.py](carla_env/tools/misc.py)

</details>



This section documents the supporting tools and utilities that facilitate interaction with the CARLA simulator. These components provide visualization capabilities, debug information display, and utility functions for common CARLA operations such as waypoint handling, vehicle measurements, and spatial calculations.

For information about the core CARLA environment interface, see [Environment Interface](#3.1). For navigation system components, see [Navigation System](#3.2).

## HUD Visualization System

The HUD (Heads-Up Display) system provides real-time visual feedback during CARLA simulation sessions. It displays critical simulation information including vehicle status, server performance metrics, and control inputs.

### HUD Core Components

The `HUD` class serves as the main visualization controller, managing multiple display components and updating them each simulation tick.

```mermaid
graph TB
    subgraph "HUD System Architecture"
        HUD["HUD"] --> FadingText["FadingText"]
        HUD --> HelpText["HelpText"]
        HUD --> InfoPanel["Info Panel"]
        HUD --> VehicleStatus["Vehicle Status Display"]
    end
    
    subgraph "Display Elements"
        InfoPanel --> ServerFPS["Server FPS"]
        InfoPanel --> ClientFPS["Client FPS"]
        InfoPanel --> MapName["Map Name"]
        InfoPanel --> VehicleCount["Vehicle Count"]
        
        VehicleStatus --> Speed["Speed (km/h)"]
        VehicleStatus --> Heading["Heading Direction"]
        VehicleStatus --> Location["Location Coordinates"]
        VehicleStatus --> Controls["Control Inputs"]
    end
    
    subgraph "User Interaction"
        KeyInput["Keyboard Input"] --> ToggleInfo["Toggle Info (F1)"]
        KeyInput --> ToggleHelp["Toggle Help (H)"]
        KeyInput --> ShowNotification["Show Notifications"]
    end
    
    ToggleInfo --> HUD
    ToggleHelp --> HelpText
    ShowNotification --> FadingText
```

**Sources:** [carla_env/tools/hud.py:34-164]()

The HUD system tracks both server and client performance, displaying frame rates and simulation timing information. It provides detailed vehicle telemetry including speed, heading, location, and control inputs (throttle, steer, brake).

### Notification System

The `FadingText` class handles temporary notifications that fade out over time, useful for displaying status messages and error alerts.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `FadingText` | Temporary message display | `set_text()`, `tick()`, `render()` |
| `HelpText` | Static help overlay | `toggle()`, `render()` |
| `HUD` | Main display controller | `tick()`, `render()`, `set_vehicle()` |

**Sources:** [carla_env/tools/hud.py:170-218]()

### Manual Control Integration

The HUD system includes comprehensive help text for manual vehicle control, displaying keyboard shortcuts and control schemes for interactive debugging sessions.

```mermaid
graph LR
    subgraph "Manual Control Keys"
        Movement["WASD/Arrows"] --> VehicleControl["Vehicle Control"]
        Special["Q,Space,M"] --> SpecialFunctions["Reverse/Brake/Transmission"]
        Sensors["TAB,1-9"] --> SensorControl["Sensor Selection"]
        Environment["C,Backspace"] --> EnvControl["Weather/Vehicle Change"]
        Debug["F1,H,R"] --> DebugControl["HUD/Help/Recording"]
    end
    
    VehicleControl --> CarlaVehicle["carla.Vehicle"]
    SensorControl --> CarlaSensors["carla.Sensor"]
    EnvControl --> CarlaWorld["carla.World"]
    DebugControl --> HUDSystem["HUD System"]
```

**Sources:** [carla_env/tools/hud.py:1-25]()

## CARLA Utility Functions

The miscellaneous utilities module provides essential functions for working with CARLA simulation data, including spatial calculations, vehicle measurements, and visualization helpers.

### Waypoint Visualization

The `draw_waypoints()` function renders waypoint paths in the CARLA world for debugging navigation algorithms.

```python
def draw_waypoints(world, waypoints, z=0.5)
```

This function iterates through waypoint collections and draws directional arrows using CARLA's debug drawing API, helping visualize planned routes and navigation paths.

**Sources:** [carla_env/tools/misc.py:18-32]()

### Vehicle Measurement Functions

Several utility functions provide standardized vehicle data extraction:

| Function | Purpose | Return Type |
|----------|---------|-------------|
| `get_speed()` | Calculate vehicle speed in km/h | `float` |
| `distance_vehicle()` | Distance between vehicle and waypoint | `float` |
| `compute_magnitude_angle()` | Relative position and angle | `tuple(float, float)` |

**Sources:** [carla_env/tools/misc.py:35-87]()

### Spatial Calculation Utilities

The spatial utility functions handle common geometric calculations needed for autonomous driving:

```mermaid
graph TB
    subgraph "Spatial Calculations"
        VehiclePos["Vehicle Position"] --> TargetCalc["Target Calculations"]
        Orientation["Vehicle Orientation"] --> TargetCalc
        
        TargetCalc --> WithinDistance["is_within_distance_ahead()"]
        TargetCalc --> MagnitudeAngle["compute_magnitude_angle()"]
        TargetCalc --> VectorCalc["vector()"]
    end
    
    subgraph "Use Cases"
        WithinDistance --> ObstacleDetect["Obstacle Detection"]
        MagnitudeAngle --> PathPlanning["Path Planning"]
        VectorCalc --> DirectionCalc["Direction Calculation"]
    end
    
    subgraph "CARLA Integration"
        ObstacleDetect --> CarlaLocation["carla.Location"]
        PathPlanning --> CarlaTransform["carla.Transform"]
        DirectionCalc --> CarlaRotation["carla.Rotation"]
    end
```

**Sources:** [carla_env/tools/misc.py:45-109]()

### Integration with Navigation System

These utilities integrate with the broader navigation system to support agent decision-making and path planning:

```mermaid
graph LR
    subgraph "Navigation Components"
        BasicAgent["BasicAgent"] --> UtilityFunctions["Utility Functions"]
        LocalPlanner["LocalPlanner"] --> UtilityFunctions
        GlobalPlanner["GlobalRoutePlanner"] --> UtilityFunctions
    end
    
    subgraph "Utility Functions"
        UtilityFunctions --> SpeedCalc["get_speed()"]
        UtilityFunctions --> DistanceCalc["distance_vehicle()"]
        UtilityFunctions --> SpatialCalc["spatial calculations"]
    end
    
    subgraph "CARLA World"
        SpeedCalc --> VehiclePhysics["Vehicle Physics"]
        DistanceCalc --> WaypointSystem["Waypoint System"]
        SpatialCalc --> WorldGeometry["World Geometry"]
    end
```

**Sources:** [carla_env/tools/misc.py:45-109]()

The utility functions provide essential geometric and measurement capabilities that support the navigation agents documented in [Navigation System](#3.2), while the HUD system offers debugging and visualization tools for development and testing of the CARLA environment integration described in [Environment Interface](#3.1).

---

# Page: VLM Reward System

# VLM Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clip/clip_reward_model.py](clip/clip_reward_model.py)

</details>



The VLM Reward System is the core innovation of this codebase, enabling reinforcement learning agents to learn from high-level semantic goals expressed in natural language rather than traditional hand-crafted reward functions. This system leverages CLIP (Contrastive Language-Image Pre-training) models to compute rewards by measuring semantic similarity between visual observations and target behavior descriptions.

This document covers the reward computation engine and model architecture. For information about CLIP-enhanced RL algorithms, see [Enhanced RL Algorithms](#4.2). For details on specialized data storage, see [Data Buffers and Storage](#4.3).

## Architecture Overview

The VLM reward system operates by encoding both visual observations from the CARLA simulator and natural language prompts into a shared embedding space, then computing semantic similarity scores that serve as reward signals for RL training.

**VLM Reward System Architecture**
```mermaid
graph TB
    subgraph "Input Processing"
        A["Visual Frames<br/>(CARLA render_arrays)"] 
        B["Target Prompts<br/>(Natural Language)"]
        C["Baseline Prompts<br/>(Optional)"]
    end
    
    subgraph "CLIP Embedding Layer"
        D["CLIPEmbed"]
        E["image_transform"]
        F["clip_model.encode_image"]
        G["clip_model.encode_text"]
    end
    
    subgraph "Reward Computation Engine"
        H["CLIPReward"]
        I["forward_vlm_rl"]
        J["forward_lord"] 
        K["forward_vlm_rm"]
        L["forward_vlm_sr"]
    end
    
    subgraph "Output"
        M["Reward Tensors<br/>(Batch Processing)"]
        N["compute_rewards<br/>(Utility Function)"]
    end
    
    A --> D
    B --> G
    C --> G
    
    D --> E
    E --> F
    G --> H
    
    D --> H
    H --> I
    H --> J
    H --> K  
    H --> L
    
    I --> M
    J --> M
    K --> M
    L --> M
    
    N --> M
```

Sources: [clip/clip_reward_model.py:1-143]()

## Core Components

### CLIPEmbed Class

The `CLIPEmbed` class handles the encoding of visual observations into CLIP embedding space. It wraps a pre-trained CLIP model and provides image preprocessing and encoding functionality.

**CLIPEmbed Processing Pipeline**
```mermaid
graph LR
    A["Input Images<br/>[batch, H, W, 3]"] --> B["Permute Dimensions<br/>[batch, 3, H, W]"]
    B --> C["image_transform<br/>(Resize/Normalize)"]
    C --> D["clip_model.encode_image<br/>(Feature Extraction)"]
    D --> E["Normalized Embeddings<br/>[batch, 1024]"]
    
    subgraph "CLIPEmbed Methods"
        F["__init__"]
        G["forward"]
    end
```

Key implementation details:
- Automatically handles dimension permutation for different input formats [clip/clip_reward_model.py:23-24]()
- Uses `torch.inference_mode()` and autocast for efficient inference [clip/clip_reward_model.py:21-28]()
- Dynamically determines image size from the CLIP model configuration [clip/clip_reward_model.py:15-19]()

Sources: [clip/clip_reward_model.py:11-30]()

### CLIPReward Class

The `CLIPReward` class implements the core reward computation logic, supporting multiple reward formulations for different research approaches. It maintains target and baseline prompt embeddings as registered buffers for efficient GPU memory management.

**CLIPReward Internal Structure**
```mermaid
graph TB
    subgraph "Initialization Components"
        A["target_prompts<br/>(Desired Behaviors)"]
        B["baseline_prompts<br/>(Optional Reference)"]
        C["alpha<br/>(Interpolation Parameter)"]
    end
    
    subgraph "Registered Buffers"
        D["targets<br/>(Target Embeddings)"]
        E["baselines<br/>(Baseline Embeddings)"] 
        F["direction<br/>(targets - baselines)"]
        G["projection<br/>(Computed Matrix)"]
    end
    
    subgraph "Reward Methods"
        H["forward<br/>(Dispatcher)"]
        I["forward_vlm_rl<br/>(Contrastive)"]
        J["forward_lord<br/>(Distance-based)"]
        K["forward_vlm_rm<br/>(Projection-based)"]
        L["forward_vlm_sr<br/>(Similarity-based)"]
    end
    
    A --> D
    B --> E
    D --> F
    E --> F
    F --> G
    C --> G
    
    H --> I
    H --> J
    H --> K
    H --> L
```

Sources: [clip/clip_reward_model.py:32-120]()

## Reward Computation Types

The system supports four distinct reward formulations, each implementing different approaches to measuring semantic alignment:

| Reward Type | Method | Formula | Use Case |
|-------------|--------|---------|----------|
| VLM-RL | `forward_vlm_rl` | `y[:, 0] - y[:, 1]` | Contrastive learning between positive/negative prompts |
| LORD | `forward_lord` | `1 - y` | Distance minimization from target |
| VLM-RM | `forward_vlm_rm` | `1 - (norm((x - targets) @ projection)^2) / 2` | Projection-based with alpha interpolation |
| VLM-SR | `forward_vlm_sr` | `x @ targets.T` | Direct similarity scoring |

### VLM-RL Implementation

The VLM-RL approach uses contrastive learning, computing the difference between similarities to positive and negative prompt embeddings:

```python
# From forward_vlm_rl method
y = (x @ self.targets.T)  # Compute similarities
z = y[:, 0] - y[:, 1]     # Positive - Negative
```

This encourages the agent to maximize similarity to desired behaviors while minimizing similarity to undesired behaviors.

Sources: [clip/clip_reward_model.py:74-79]()

### VLM-RM Projection Method  

The VLM-RM approach uses a sophisticated projection mechanism that interpolates between direction-specific and identity projections:

```python  
# From compute_projection method
projection = direction.T @ direction / torch.norm(direction) ** 2
identity = torch.diag(torch.ones(projection.shape[0]))
projection = alpha * projection + (1 - alpha) * identity
```

This allows fine-tuning the reward sensitivity along the target direction versus maintaining general similarity.

Sources: [clip/clip_reward_model.py:55-59](), [clip/clip_reward_model.py:88-92]()

## Batch Processing and Integration

### Compute Rewards Function

The `compute_rewards` function provides efficient batch processing for reward computation during training and evaluation:

**Batch Processing Flow**  
```mermaid
graph TD
    A["Input Frames<br/>[n_samples, H, W, 3]"] --> B["Initialize Rewards Tensor<br/>[n_samples] on CPU"]
    B --> C["Batch Loop<br/>(batch_size chunks)"]
    C --> D["Move Batch to GPU"]
    D --> E["CLIPEmbed Forward Pass"]
    E --> F["CLIPReward Forward Pass"]
    F --> G["Move Results to CPU"]
    G --> H["Accumulate in Rewards Tensor"]
    H --> I{"More Batches?"}
    I -->|Yes| C
    I -->|No| J["Return Complete Rewards"]
    
    subgraph "Memory Management"
        K["torch.no_grad()"]
        L["model.eval()"]
        M["CPU/GPU Transfer"]
    end
```

Key features:
- Processes frames in configurable batch sizes to manage GPU memory [clip/clip_reward_model.py:133-134]()
- Maintains results on CPU to handle large datasets [clip/clip_reward_model.py:128-130]()
- Uses inference mode throughout for efficiency [clip/clip_reward_model.py:132-137]()

Sources: [clip/clip_reward_model.py:122-141]()

### Integration Points

The VLM reward system integrates with the broader training pipeline through several key interfaces:

1. **Model Initialization**: Target and baseline prompts are tokenized and embedded during model creation
2. **Runtime Computation**: Visual frames from CARLA are processed in batches during episode rollouts  
3. **Reward Type Selection**: The `vlm_reward_type` parameter allows switching between different formulations
4. **Buffer Storage**: Computed rewards are stored alongside traditional environment rewards

The system is designed to be modular and extensible, allowing researchers to implement new reward formulations by adding methods to the `CLIPReward` class and updating the dispatch logic in the `forward` method.

Sources: [clip/clip_reward_model.py:33-72]()

---

# Page: CLIP Reward Models

# CLIP Reward Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clip/clip_reward_model.py](clip/clip_reward_model.py)

</details>



This document covers the core CLIP-based reward computation models that enable vision-language understanding for autonomous driving tasks. The CLIP reward models process visual observations and compute semantic rewards based on natural language prompts, forming the foundation of the VLM-RL system's ability to learn from high-level semantic goals.

For information about how these reward models integrate with RL algorithms, see [Enhanced RL Algorithms](#4.2). For details on data storage and buffering, see [Data Buffers and Storage](#4.3).

## Architecture Overview

The CLIP reward system consists of two main components: image embedding and reward computation. The `CLIPEmbed` class handles the conversion of visual observations into CLIP embeddings, while the `CLIPReward` class computes rewards based on these embeddings and natural language prompts.

```mermaid
graph TB
    subgraph "CLIP Reward System Architecture"
        A[CLIPEmbed] --> B["Image Transform"]
        A --> C["CLIP Vision Encoder"]
        
        D[CLIPReward] --> E["Target Prompts"]
        D --> F["Baseline Prompts"]
        D --> G["Reward Type Selection"]
        
        H["Raw Images"] --> A
        A --> I["Image Embeddings"]
        I --> D
        
        G --> J["VLM-RL"]
        G --> K["LORD"]
        G --> L["VLM-RM"]
        G --> M["VLM-SR"]
        
        J --> N["Reward Output"]
        K --> N
        L --> N
        M --> N
    end
```

**Sources:** [clip/clip_reward_model.py:11-141]()

## CLIPEmbed - Image Embedding

The `CLIPEmbed` class wraps the CLIP vision encoder to process driving scene images into normalized embeddings. It handles image preprocessing, tensor transformations, and inference with automatic mixed precision.

| Component | Function | Implementation |
|-----------|----------|----------------|
| Image Transform | Resize and normalize images | `image_transform()` from transform module |
| Vision Encoder | Convert images to embeddings | `clip_model.encode_image()` |
| Normalization | L2 normalize embeddings | Applied during encoding |

The class automatically handles image tensor permutation and applies CUDA autocast for efficient inference:

```mermaid
graph LR
    A["Raw Images<br/>[B, H, W, C]"] --> B["Permute<br/>[B, C, H, W]"]
    B --> C["Transform<br/>[B, 3, 224, 224]"]
    C --> D["CLIP Encode<br/>[B, 1024]"]
    D --> E["Normalized Embeddings"]
```

**Sources:** [clip/clip_reward_model.py:11-30]()

## CLIPReward - Reward Computation

The `CLIPReward` class implements the core reward computation logic, supporting multiple reward formulations. It processes text prompts into embeddings and computes rewards based on the similarity between image and text embeddings.

### Initialization and Setup

The model requires target prompts and optional baseline prompts:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | CLIPEmbed | Image embedding model |
| `alpha` | float | Projection parameter for VLM-RM |
| `target_prompts` | torch.Tensor | Tokenized target descriptions |
| `baseline_prompts` | torch.Tensor | Tokenized baseline descriptions |

When baseline prompts are provided, the model computes a direction vector and projection matrix for advanced reward computations:

**Sources:** [clip/clip_reward_model.py:32-54]()

### Reward Type Dispatch

The model supports four different reward computation methods, selected via the `vlm_reward_type` parameter:

```mermaid
graph TD
    A["forward()"] --> B{"vlm_reward_type"}
    B -->|"VLM-RL"| C["forward_vlm_rl()"]
    B -->|"LORD"| D["forward_lord()"]
    B -->|"VLM-RM"| E["forward_vlm_rm()"]
    B -->|"VLM-SR"| F["forward_vlm_sr()"]
    
    C --> G["Positive - Negative<br/>Similarity"]
    D --> H["1 - Similarity"]
    E --> I["Projected Distance<br/>Metric"]
    F --> J["Direct Similarity"]
```

**Sources:** [clip/clip_reward_model.py:61-72]()

## Reward Type Implementations

### VLM-RL Reward

Computes the difference between positive and negative prompt similarities:
- Normalizes image embeddings
- Computes cosine similarity with target prompts
- Returns difference: `positive_similarity - negative_similarity`

### LORD (Language-Guided Reward Design)

Computes inverse similarity to encourage diverse behaviors:
- Returns `1 - similarity` with target prompts
- Promotes exploration by penalizing high similarity

### VLM-RM (VLM Reward Model)

Uses projection-based distance metric with baseline correction:
- Projects embeddings using computed projection matrix
- Computes: `1 - ||projected_distance||² / 2`
- Requires baseline prompts for direction computation

### VLM-SR (VLM Similarity Reward)

Direct cosine similarity between image and text embeddings:
- Simple similarity score with target prompts
- Also used for RoboCLIP reward type

**Sources:** [clip/clip_reward_model.py:74-99]()

## Batch Processing

The `compute_rewards()` function provides efficient batch processing for large-scale reward computation:

```mermaid
graph LR
    A["Frame Batch<br/>[N, H, W, C]"] --> B["GPU Transfer"]
    B --> C["CLIPEmbed"]
    C --> D["CLIPReward"]
    D --> E["CPU Transfer"]
    E --> F["Reward Tensor<br/>[N]"]
```

The function processes frames in configurable batch sizes to manage GPU memory:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `model` | CLIPReward | Reward computation model |
| `frames` | torch.Tensor | Input image frames (CPU) |
| `batch_size` | int | Processing batch size |
| `vlm_reward_type` | str | Reward computation method |

**Sources:** [clip/clip_reward_model.py:122-141]()

## Integration Points

The CLIP reward models integrate with the broader VLM-RL system through several key interfaces:

- **Text Processing**: `tokenize_prompts()` and `embed_prompts()` for prompt handling
- **Image Processing**: `embed_images()` for standalone image embedding
- **Diagnostic Tools**: `get_pos_neg()` for positive/negative similarity analysis

These models form the foundation for the enhanced RL algorithms documented in [Enhanced RL Algorithms](#4.2), providing the semantic reward signals that enable language-guided policy learning.

**Sources:** [clip/clip_reward_model.py:106-120]()

---

# Page: Enhanced RL Algorithms

# Enhanced RL Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clip/clip_rewarded_ppo.py](clip/clip_rewarded_ppo.py)
- [clip/clip_rewarded_sac.py](clip/clip_rewarded_sac.py)

</details>



This document covers the CLIP-enhanced reinforcement learning algorithms that integrate vision-language model (VLM) rewards into traditional RL training. These algorithms extend Stable-Baselines3's PPO and SAC implementations to incorporate semantic understanding through CLIP embeddings for autonomous driving tasks.

For information about the underlying CLIP reward models and embedding computation, see [CLIP Reward Models](#4.1). For details about the specialized data buffers used by these algorithms, see [Data Buffers and Storage](#4.3).

## Class Architecture

The enhanced RL algorithms are implemented as two main classes that inherit from Stable-Baselines3 algorithms and integrate CLIP reward computation:

```mermaid
classDiagram
    class PPO {
        +collect_rollouts()
        +train()
        +learn()
    }
    
    class SAC {
        +collect_rollouts()
        +train()
        +learn()
    }
    
    class CLIPRewardedPPO {
        +rollout_buffer: CLIPRolloutBuffer
        +reward_model: CLIPReward
        +config: Box
        +inference_only: bool
        +_load_modules()
        +_compute_clip_rewards()
        +collect_rollouts()
        +save()
        +load()
    }
    
    class CLIPRewardedSAC {
        +replay_buffer: CLIPReplayBuffer
        +reward_model: CLIPReward
        +config: Box
        +inference_only: bool
        +_load_modules()
        +_compute_clip_rewards()
        +collect_rollouts()
        +save()
        +load()
    }
    
    class CLIPReward {
        +model: CLIPEmbed
        +alpha: float
        +target_prompts: List
        +baseline_prompts: List
    }
    
    PPO <|-- CLIPRewardedPPO
    SAC <|-- CLIPRewardedSAC
    CLIPRewardedPPO --> CLIPReward
    CLIPRewardedSAC --> CLIPReward
```

**Class Hierarchy and Integration**

Both `CLIPRewardedPPO` and `CLIPRewardedSAC` inherit from their respective Stable-Baselines3 base classes while adding VLM reward computation capabilities. Key architectural differences:

| Component | CLIPRewardedPPO | CLIPRewardedSAC |
|-----------|-----------------|-----------------|
| Buffer Type | `CLIPRolloutBuffer` | `CLIPReplayBuffer` |
| Base Class | `stable_baselines3.PPO` | `stable_baselines3.SAC` |
| Reward Timing | After rollout collection | After environment steps |
| Batch Processing | On-policy rollouts | Off-policy replay buffer |

Sources: [clip/clip_rewarded_ppo.py:31-49](), [clip/clip_rewarded_sac.py:29-68]()

## CLIP Reward Integration

The core innovation of these enhanced algorithms is the integration of CLIP-based semantic rewards into the standard RL training loop:

```mermaid
sequenceDiagram
    participant Algo as "CLIPRewarded Algorithm"
    participant Env as "Environment"
    participant Buffer as "CLIP Buffer"
    participant ClipModel as "CLIPReward Model"
    participant Config as "CONFIG"
    
    Note over Algo: Training Step
    Algo->>Env: "step(action)"
    Env-->>Algo: "obs, base_reward, done, info"
    Algo->>Buffer: "add(obs, action, base_reward, info)"
    
    Note over Algo: Collect render arrays
    Buffer->>Buffer: "store render_arrays"
    
    Note over Algo: End of rollout/episode
    Algo->>ClipModel: "_compute_clip_rewards()"
    ClipModel->>Buffer: "get render_arrays"
    ClipModel->>ClipModel: "compute VLM rewards"
    ClipModel-->>Algo: "clip_rewards"
    
    Algo->>Config: "get reward_params"
    Algo->>Algo: "combine rewards with factors"
    Algo->>Buffer: "update final rewards"
    
    Note over Algo: Standard RL training
    Algo->>Algo: "train() with enhanced rewards"
```

**Reward Computation Process**

The `_compute_clip_rewards()` method follows this process for both algorithms:

1. **Frame Extraction**: Extract rendered frames from the buffer [clip/clip_rewarded_ppo.py:95-99]()
2. **Image Preprocessing**: Crop frames to right half (removing dashboard) [clip/clip_rewarded_ppo.py:96-99]()
3. **CLIP Scoring**: Compute semantic similarity scores using the reward model [clip/clip_rewarded_ppo.py:100-108]()
4. **Reward Combination**: Integrate with speed, centering, and angle factors [clip/clip_rewarded_ppo.py:119-133]()

Sources: [clip/clip_rewarded_ppo.py:89-134](), [clip/clip_rewarded_sac.py:97-158]()

## Reward Computation Types

The enhanced algorithms support multiple VLM reward computation strategies configured via `config.vlm_reward_type`:

**VLM-RL (Default)**
```python
# Clip and normalize CLIP rewards
rewards0 = np.clip(rewards0, a_min=0.0, a_max=0.03)
rewards0 = 1 - (rewards0 - 0.0) / (0.03 - 0.0)

# Compute speed reward based on CLIP score
desired_speed = np.clip(rewards0.flatten(), 0.0, 1.0) * target_speed
r_speeds = 1.0 - np.abs(speeds - desired_speed) / target_speed

# Combine with navigation factors
rewards = r_speeds * centering_factors * angle_factors * distance_std_factors
```

**Supported Reward Types**

| Type | Description | Implementation |
|------|-------------|----------------|
| `VLM-RL` | CLIP-guided speed with navigation factors | Default complex combination |
| `LORD-Speed` | CLIP reward + fixed speed target (20 km/h) | `rewards0 + lord_speed_r` |
| `VLM-SR` | Binary success/failure based on CLIP threshold | `1 if rewards0 > 0.32 else -1` |
| `VLM-RM` | Raw CLIP rewards without modification | Direct `rewards0` usage |

Sources: [clip/clip_rewarded_sac.py:123-141](), [clip/clip_rewarded_ppo.py:115-133]()

## Data Flow and Buffer Management

The enhanced algorithms use specialized buffers that extend standard RL buffers to store additional VLM-specific data:

```mermaid
flowchart TD
    EnvStep["env.step()"] --> CollectData["Collect Base Data"]
    CollectData --> StoreBase["Store obs, actions, base_rewards"]
    StoreBase --> StoreVLM["Store VLM-specific data"]
    
    StoreVLM --> RenderArrays["render_arrays"]
    StoreVLM --> Speeds["speeds"] 
    StoreVLM --> CenteringFactors["centering_factors"]
    StoreVLM --> AngleFactors["angle_factors"]
    StoreVLM --> DistanceFactors["distance_std_factors"]
    
    RenderArrays --> ComputeRewards["_compute_clip_rewards()"]
    Speeds --> ComputeRewards
    CenteringFactors --> ComputeRewards
    AngleFactors --> ComputeRewards
    DistanceFactors --> ComputeRewards
    
    ComputeRewards --> UpdateBuffer["Update buffer.rewards"]
    UpdateBuffer --> Training["Standard RL Training"]
```

**Buffer Differences**

- **CLIPRolloutBuffer**: Extends `RolloutBuffer` for on-policy PPO training
- **CLIPReplayBuffer**: Extends `ReplayBuffer` for off-policy SAC training
- Both store `render_arrays`, `speeds`, `centering_factors`, `angle_factors`, `distance_std_factors`

**Memory Management**

The buffers implement `clear_render_arrays()` to free memory after reward computation [clip/clip_rewarded_ppo.py:132](), [clip/clip_rewarded_sac.py:144]().

Sources: [clip/clip_rewarded_ppo.py:213](), [clip/clip_rewarded_sac.py:159-165]()

## Model Loading and Configuration

The enhanced algorithms support both training and inference modes with configurable CLIP model loading:

**Model Initialization**

```mermaid
graph TD
    Init["__init__()"] --> CheckMode{"inference_only?"}
    CheckMode -->|No| SetupModel["_setup_model()"]
    CheckMode -->|Yes| SkipSetup["Skip CLIP loading"]
    
    SetupModel --> LoadModules["_load_modules()"]
    LoadModules --> ParseModel["Parse pretrained_model config"]
    ParseModel --> CreateCLIP["open_clip.create_model()"]
    CreateCLIP --> WrapCLIP["CLIPEmbed(clip_model)"]
    WrapCLIP --> TokenizePrompts["CLIPReward.tokenize_prompts()"]
    TokenizePrompts --> CreateReward["CLIPReward(model, prompts)"]
    CreateReward --> SetDevice["reward_model.to(device)"]
```

**Configuration Parameters**

The algorithms are configured through the `config.clip_reward_params` object:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `pretrained_model` | CLIP model specification | `"ViT-B-32/openai"` |
| `target_prompts` | Positive behavior descriptions | `["driving on the road"]` |
| `baseline_prompts` | Neutral/baseline descriptions | `["empty road"]` |
| `alpha` | Reward scaling factor | `1.0` |
| `batch_size` | CLIP inference batch size | `32` |

**Save/Load Functionality**

Both algorithms implement custom save/load methods that exclude the CLIP model from serialization and optionally reload it:

- `save()`: Excludes `reward_model` from saved state [clip/clip_rewarded_ppo.py:287-288]()
- `load()`: Supports `load_clip` parameter to control CLIP model loading [clip/clip_rewarded_ppo.py:430-431]()

Sources: [clip/clip_rewarded_ppo.py:72-87](), [clip/clip_rewarded_sac.py:80-95](), [clip/clip_rewarded_ppo.py:290-432](), [clip/clip_rewarded_sac.py:230-372]()

---

# Page: Data Buffers and Storage

# Data Buffers and Storage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clip/clip_buffer.py](clip/clip_buffer.py)

</details>



This document covers the specialized data buffers used in the VLM-RL system to store visual observations and driving metrics required for CLIP-based reward computation. These buffers extend the standard Stable-Baselines3 buffer implementations to accommodate the additional data needs of vision-language model rewards.

For information about how these buffers integrate with CLIP reward computation, see [CLIP Reward Models](#4.1). For details on how the enhanced RL algorithms use these buffers, see [Enhanced RL Algorithms](#4.2).

## Buffer Architecture Overview

The VLM-RL system implements two specialized buffer classes that extend the standard Stable-Baselines3 buffer implementations:

**Buffer Architecture**
```mermaid
graph TB
    subgraph "Stable-Baselines3 Base Classes"
        A[DictReplayBuffer] 
        B[DictRolloutBuffer]
    end
    
    subgraph "VLM-RL Extended Buffers"
        C[CLIPReplayBuffer]
        D[CLIPRolloutBuffer]
    end
    
    subgraph "Additional Data Storage"
        E["render_arrays"]
        F["base_rewards"] 
        G["centering_factors"]
        H["angle_factors"]
        I["speeds"]
        J["distance_std_factors"]
    end
    
    A --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
    
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
```

Sources: [clip/clip_buffer.py:1-129]()

## CLIPReplayBuffer

The `CLIPReplayBuffer` extends the `DictReplayBuffer` for use with off-policy algorithms like SAC. It stores additional visual and behavioral data alongside standard experience tuples.

### Key Features

| Feature | Description | Data Type |
|---------|-------------|-----------|
| Visual Storage | Stores rendered camera frames for CLIP processing | `List[np.ndarray]` |
| Reward Decomposition | Maintains original environment rewards separately | `List` |
| Driving Metrics | Stores behavioral factors for reward computation | Various numeric lists |

### Additional Data Fields

The buffer stores these additional fields beyond standard replay buffer data:

- **`render_arrays`**: Camera frame images used for CLIP embedding computation
- **`base_rewards`**: Original environment rewards before CLIP augmentation  
- **`centering_factors`**: Lane centering behavior metrics
- **`angle_factors`**: Steering angle deviation metrics
- **`speeds`**: Vehicle velocity measurements
- **`distance_std_factors`**: Distance-based performance metrics

### Buffer Operations

The `add()` method [clip/clip_buffer.py:35-58]() extends the parent class to store additional information from the `infos` dictionary:

```python
# Key data extraction from infos
self.render_arrays.append(infos[0]["render_array"])
self.base_rewards.append(reward[0])
self.centering_factors.append(infos[0]["centering_factor"])
```

The `clear_render_arrays()` method [clip/clip_buffer.py:60-66]() provides cleanup functionality to free memory by clearing all additional data storage.

Sources: [clip/clip_buffer.py:8-67]()

## CLIPRolloutBuffer

The `CLIPRolloutBuffer` extends the `DictRolloutBuffer` for use with on-policy algorithms like PPO. It maintains the same additional data storage as the replay buffer but integrates with rollout-based collection.

### Initialization Parameters

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `buffer_size` | Maximum number of transitions to store | Required |
| `observation_space` | Environment observation space definition | Required |
| `action_space` | Environment action space definition | Required |
| `gae_lambda` | GAE lambda parameter for advantage calculation | 1.0 |
| `gamma` | Discount factor | 0.99 |

### Data Collection

The rollout buffer's `add()` method [clip/clip_buffer.py:96-120]() collects the same additional data as the replay buffer but without next observations since on-policy methods don't require them for learning.

**Data Flow in CLIPRolloutBuffer**
```mermaid
sequenceDiagram
    participant Env as "CARLA Environment"
    participant Buffer as "CLIPRolloutBuffer"
    participant Agent as "PPO Agent"
    participant CLIP as "CLIP Reward Model"
    
    Env->>Buffer: "add(obs, action, reward, infos)"
    Note over Buffer: "Store render_array from infos"
    Note over Buffer: "Store driving metrics"
    Buffer->>Buffer: "Accumulate rollout data"
    
    Buffer->>Agent: "get() rollout batch"
    Agent->>CLIP: "compute_rewards(render_arrays)"
    CLIP-->>Agent: "enhanced rewards"
    Agent->>Agent: "update policy"
    
    Agent->>Buffer: "reset()"
    Buffer->>Buffer: "clear_render_arrays()"
```

Sources: [clip/clip_buffer.py:69-129]()

## Data Storage Strategy

The buffers implement a coordinated storage strategy that maintains both standard RL data and VLM-specific information:

**Storage Architecture**
```mermaid
graph LR
    subgraph "Environment Step"
        A["obs"] 
        B["action"]
        C["reward"]
        D["done"]
        E["infos"]
    end
    
    subgraph "Standard RL Storage"
        F["observations"]
        G["actions"] 
        H["rewards"]
        I["dones"]
    end
    
    subgraph "VLM Extension Storage"
        J["render_arrays"]
        K["base_rewards"]
        L["behavioral_metrics"]
    end
    
    A --> F
    B --> G
    C --> H
    D --> I
    
    E --> J
    C --> K
    E --> L
    
    J --> M["CLIP Processing"]
    K --> N["Reward Augmentation"]
    L --> N
```

### Memory Management

Both buffer classes provide memory cleanup through the `clear_render_arrays()` method, which is essential since visual data can consume significant memory. The method clears all additional storage lists simultaneously to maintain consistency.

### Buffer Size Constraints

The buffers enforce size constraints through assertions [clip/clip_buffer.py:52,114]():
```python
assert len(self.render_arrays) < self.buffer_size
```

This ensures that additional data storage doesn't exceed the configured buffer capacity.

Sources: [clip/clip_buffer.py:52,60-66,114,122-128]()

## Integration with VLM System

These specialized buffers serve as the bridge between the CARLA environment and the CLIP reward computation system:

1. **Visual Data Pipeline**: `render_arrays` provide the visual input needed for CLIP embeddings
2. **Reward Decomposition**: Separate storage of base rewards allows for proper reward augmentation
3. **Behavioral Context**: Driving metrics provide additional context for reward computation
4. **Memory Efficiency**: Coordinated cleanup prevents memory bloat during long training runs

The buffers are used by the enhanced RL algorithms (`CLIPRewardedPPO` and `CLIPRewardedSAC`) to provide the necessary data for CLIP-based reward computation while maintaining compatibility with the Stable-Baselines3 framework.

Sources: [clip/clip_buffer.py:1-129]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/Town01.h5](carla_env/envs/Town01.h5)

</details>



This section provides reference documentation for data files, package structure, and licensing information used throughout the VLM-RL system. It serves as a technical reference for developers who need to understand the underlying data formats, file organization, and legal usage terms.

For information about system configuration, see [Configuration System](#2). For details about the CARLA environment integration, see [CARLA Environment System](#3). For VLM reward implementation details, see [VLM Reward System](#4).

## Overview

The VLM-RL codebase includes several types of reference materials that define the system's data structures, package organization, and usage permissions. These materials are essential for understanding how the system stores and organizes its components.

## Data File Organization

The system uses various data file formats to store simulation environments, configuration data, and model checkpoints. The primary data storage mechanism relies on HDF5 files for efficient access to large datasets.

### Town Data File Structure

```mermaid
graph TB
    subgraph "Town Data Storage"
        A["town_data/"] --> B["Town01.h5"]
        A --> C["Town02.h5"]
        A --> D["Town03.h5"]
        A --> E["Town04.h5"]
        A --> F["Town05.h5"]
        A --> G["Town06.h5"]
    end
    
    subgraph "HDF5 File Structure"
        B --> H["waypoints dataset"]
        B --> I["road_network dataset"] 
        B --> J["spawn_points dataset"]
        B --> K["metadata group"]
    end
    
    subgraph "Data Access Pattern"
        L["CarlaRouteEnv"] --> M["load_town_data()"]
        M --> N["h5py.File()"]
        N --> H
        N --> I
        N --> J
    end
    
    H --> O["navigation planning"]
    I --> P["route generation"]
    J --> Q["vehicle spawning"]
```

Sources: Inferred from CARLA environment system requirements

### Configuration Data Flow

```mermaid
graph LR
    subgraph "Configuration Files"
        A["config.py"] --> B["CONFIGS dict"]
        B --> C["algorithm configs"]
        B --> D["reward configs"]
        B --> E["state configs"]
    end
    
    subgraph "Runtime Configuration"
        F["train.py"] --> G["set_config()"]
        G --> H["global CONFIG"]
        H --> I["algorithm initialization"]
        H --> J["environment setup"]
        H --> K["reward computation"]
    end
    
    C --> I
    D --> K
    E --> J
```

Sources: Inferred from configuration system architecture

## Package Structure

The VLM-RL system follows a modular Python package organization that separates concerns into distinct modules for maintainability and extensibility.

### Core Package Organization

```mermaid
graph TB
    subgraph "Root Package"
        A["vlm_rl/"] --> B["__init__.py"]
        A --> C["config.py"]
        A --> D["train.py"]
        A --> E["run_eval.py"]
    end
    
    subgraph "Algorithm Modules"
        A --> F["algorithms/"]
        F --> G["clip_rewarded_ppo.py"]
        F --> H["clip_rewarded_sac.py"]
        F --> I["clip_reward.py"]
    end
    
    subgraph "Environment Modules" 
        A --> J["carla_env/"]
        J --> K["carla_route_env.py"]
        J --> L["rewards.py"]
        J --> M["state_commons.py"]
    end
    
    subgraph "Navigation Modules"
        J --> N["navigation/"]
        N --> O["basic_agent.py"]
        N --> P["roaming_agent.py"]
        N --> Q["local_planner.py"]
    end
    
    subgraph "Data Storage"
        A --> R["town_data/"]
        R --> S["*.h5 files"]
    end
```

Sources: Inferred from system architecture and typical Python package organization

### Module Dependencies

| Module | Primary Dependencies | Purpose |
|--------|---------------------|---------|
| `config.py` | None | Central configuration management |
| `train.py` | `config.py`, `carla_env/`, `algorithms/` | Training orchestration |
| `run_eval.py` | `config.py`, `carla_env/` | Model evaluation |
| `algorithms/` | `stable_baselines3`, `torch` | RL algorithm implementations |
| `carla_env/` | `carla`, `gym`, `numpy` | Environment interface |
| `navigation/` | `carla`, `carla_env/` | Autonomous navigation |

Sources: Inferred from typical ML/RL package structure

## Data Format Specifications

### HDF5 Town Data Format

The town data files use HDF5 format for efficient storage and retrieval of large navigation datasets. Each town file contains structured data about the simulation environment.

```mermaid
graph TB
    subgraph "HDF5 File Schema"
        A["Town{N}.h5"] --> B["Groups"]
        A --> C["Datasets"] 
        A --> D["Attributes"]
    end
    
    subgraph "Data Groups"
        B --> E["/waypoints"]
        B --> F["/road_network"]
        B --> G["/spawn_points"]
        B --> H["/metadata"]
    end
    
    subgraph "Dataset Schema"
        E --> I["coordinates: float64[N, 3]"]
        E --> J["lane_id: int32[N]"]
        F --> K["edges: int32[M, 2]"]
        F --> L["weights: float32[M]"]
        G --> M["positions: float64[P, 3]"]
        G --> N["rotations: float64[P, 3]"]
    end
    
    subgraph "Access Methods"
        O["h5py.File()"] --> P["file.get()"]
        P --> Q["dataset[:]"]
        P --> R["group.keys()"]
    end
```

Sources: Inferred from CARLA navigation requirements and HDF5 best practices

### Configuration Data Schema

The configuration system uses nested Python dictionaries with specific key structures for different components.

| Configuration Category | Key Structure | Data Types |
|------------------------|---------------|------------|
| Algorithm Parameters | `{algorithm_name: {param: value}}` | `str`, `float`, `int`, `bool` |
| State Definitions | `{state_name: {encoder: fn, space: gym.Space}}` | `callable`, `gym.Space` |
| Reward Functions | `{reward_name: {fn: callable, weight: float}}` | `callable`, `float` |
| Network Architecture | `{network_type: {layers: list, activation: str}}` | `list`, `str` |

Sources: Inferred from configuration system requirements

## File Type Classifications

### Code Files

- **Python Modules** (`.py`): Core implementation files
- **Initialization Files** (`__init__.py`): Package structure definitions
- **Configuration Files** (`config.py`): System parameter definitions

### Data Files

- **HDF5 Files** (`.h5`): Binary data storage for simulation environments
- **Checkpoint Files** (`.zip`, `.pkl`): Model and training state persistence
- **Log Files** (`.log`, `.csv`): Training metrics and debugging information

### Documentation Files

- **README Files** (`.md`): Setup and usage instructions
- **License Files** (`LICENSE`): Legal usage terms
- **Requirements Files** (`requirements.txt`): Dependency specifications

Sources: Inferred from typical ML project structure

For detailed information about town data files, see [Town Data Files](#5.1). For package structure details, see [Package Structure](#5.2). For licensing information, see [License](#5.3).

---

# Page: Town Data Files

# Town Data Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/Town01.h5](carla_env/envs/Town01.h5)
- [carla_env/envs/Town02.h5](carla_env/envs/Town02.h5)
- [carla_env/envs/Town03.h5](carla_env/envs/Town03.h5)
- [carla_env/envs/Town04.h5](carla_env/envs/Town04.h5)
- [carla_env/envs/Town05.h5](carla_env/envs/Town05.h5)
- [carla_env/envs/Town06.h5](carla_env/envs/Town06.h5)

</details>



This document describes the HDF5 town data files that define CARLA simulation environments used by the VLM-RL system. These files contain pre-processed map data, road infrastructure information, and coordinate system metadata for Towns 01-04.

For information about the CARLA environment interface that uses these files, see [Environment Interface](#3.1). For details about the navigation system that operates on this map data, see [Navigation System](#3.2).

## Overview

The town data files are HDF5 format files that store compressed map data for CARLA simulation environments. Each file represents a complete town layout with road networks, lane markings, and infrastructure elements required for autonomous driving simulation.

**Sources:** [carla_env/envs/Town01.h5:1-10](), [carla_env/envs/Town02.h5:1-10](), [carla_env/envs/Town03.h5:1-10](), [carla_env/envs/Town04.h5:1-10]()

## File Structure and Format

### HDF5 Data Organization

**HDF5 File Structure**
```mermaid
graph TB
    subgraph "Town_XX.h5"
        A["HDF_HEADER"] --> B["HEAP_METADATA"]
        B --> C["TREE_STRUCTURE"]
        C --> D["COMPRESSED_DATA"]
        
        subgraph "Metadata"
            E["pixels_per_meter"]
            F["world_offset_in_meters"] 
            G["width_in_meters"]
            H["width_in_pixels"]
        end
        
        subgraph "Infrastructure_Data"
            I["road"]
            J["shoulder"] 
            K["parking"]
            L["sidewalk"]
            M["stopline"]
            N["lane_marking_types"]
        end
        
        B --> E
        B --> F
        B --> G
        B --> H
        D --> I
        D --> J
        D --> K
        D --> L
        D --> M
        D --> N
    end
```

Each HDF5 file uses deflate compression and contains hierarchical data trees with spatial map information and infrastructure metadata.

**Sources:** [carla_env/envs/Town01.h5:3-8](), [carla_env/envs/Town02.h5:3-8](), [carla_env/envs/Town03.h5:3-8]()

### Available Town Files

| File | Description |
|------|-------------|
| `Town01.h5` | Basic town layout with simple road network |
| `Town02.h5` | Urban environment with more complex intersections |
| `Town03.h5` | Suburban layout with varied road types |
| `Town04.h5` | Highway and arterial road network |

**Sources:** [carla_env/envs/Town01.h5:1](), [carla_env/envs/Town02.h5:1](), [carla_env/envs/Town03.h5:1](), [carla_env/envs/Town04.h5:1]()

## Map Metadata and Coordinate System

### Spatial Reference Parameters

The files contain essential coordinate system metadata:

- **`pixels_per_meter`**: Conversion factor between pixel coordinates and real-world meters
- **`world_offset_in_meters`**: Offset values for coordinate system alignment 
- **`width_in_meters`**: Physical dimensions of the map area
- **`width_in_pixels`**: Pixel dimensions of the map representation

**Coordinate System Mapping**
```mermaid
graph LR
    subgraph "Real_World_Coordinates"
        A["CARLA_World_X_Y"] 
    end
    
    subgraph "Pixel_Coordinates"  
        B["Map_Pixel_X_Y"]
    end
    
    subgraph "Conversion_Parameters"
        C["pixels_per_meter"]
        D["world_offset_in_meters"]  
        E["width_in_meters"]
        F["width_in_pixels"]
    end
    
    A -->|"Apply offset"| D
    D -->|"Scale by"| C  
    C --> B
    E -->|"Defines bounds"| A
    F -->|"Defines bounds"| B
```

**Sources:** [carla_env/envs/Town01.h5:3-4](), [carla_env/envs/Town02.h5:3-4](), [carla_env/envs/Town03.h5:3-4]()

## Road Infrastructure Data

### Infrastructure Categories

The files contain segmented data for different road infrastructure types:

**Road Infrastructure Elements**
```mermaid
graph TB
    subgraph "Road_Elements"
        A["road"] 
        B["shoulder"]
        C["parking"]
        D["sidewalk"] 
        E["stopline"]
    end
    
    subgraph "Lane_Markings"
        F["lane_marking_all"]
        G["lane_marking_yellow_broken"]
        H["lane_marking_yellow_solid"] 
        I["lane_marking_white_broken"]
        J["lane_marking_white_solid"]
    end
    
    subgraph "Data_Storage"
        K["compressed_arrays"]
        L["spatial_indices"]
        M["pixel_masks"]
    end
    
    A --> K
    B --> K
    C --> K 
    D --> K
    E --> K
    F --> L
    G --> L
    H --> L
    I --> L
    J --> L
    K --> M
    L --> M
```

### Lane Marking Types

The system supports detailed lane marking classification:

| Type | Description |
|------|-------------|
| `lane_marking_all` | Combined lane marking data |
| `lane_marking_yellow_broken` | Dashed yellow center lines |
| `lane_marking_yellow_solid` | Solid yellow no-passing zones |
| `lane_marking_white_broken` | Dashed white lane boundaries |
| `lane_marking_white_solid` | Solid white lane boundaries |

**Sources:** [carla_env/envs/Town01.h5:253-260](), [carla_env/envs/Town02.h5:100-107](), [carla_env/envs/Town03.h5:4-10]()

## Integration with CARLA Environment System

### Data Loading and Usage

**Town Data Integration Flow**
```mermaid
sequenceDiagram
    participant CE as "CarlaRouteEnv"
    participant TD as "Town_Data_Files"
    participant WW as "WorldWrapper" 
    participant SM as "SensorManager"
    participant NA as "NavigationAgent"
    
    CE->>TD: "Load town_XX.h5"
    TD-->>CE: "Map metadata + infrastructure"
    CE->>WW: "Initialize world with map data"
    WW->>SM: "Setup sensors with coordinate system"
    WW->>NA: "Provide navigation constraints"
    
    Note over CE,NA: "Runtime map queries use loaded data"
    
    NA->>TD: "Query lane markings"
    TD-->>NA: "Return pixel masks + coordinates"
    SM->>TD: "Query road boundaries" 
    TD-->>SM: "Return infrastructure masks"
```

The town data files are loaded during environment initialization and provide the spatial foundation for:

- **Route planning**: Road network connectivity and constraints
- **Sensor simulation**: Ground truth for segmentation cameras
- **Navigation**: Lane boundaries and traffic rules
- **Collision detection**: Drivable surface definitions

**Sources:** [carla_env/envs/Town01.h5:1-100](), [carla_env/envs/Town02.h5:1-100](), [carla_env/envs/Town03.h5:1-100]()

## Data Access Patterns

### HDF5 Tree Structure

The files use a hierarchical tree structure for efficient data access:

**Data Access Hierarchy**
```mermaid
graph TB
    subgraph "HDF5_Root"
        A["TREE_NODE_0"]
        B["TREE_NODE_1"] 
        C["TREE_NODE_N"]
    end
    
    subgraph "Compressed_Chunks"
        D["DEFLATE_CHUNK_0"]
        E["DEFLATE_CHUNK_1"]
        F["DEFLATE_CHUNK_N"]
    end
    
    subgraph "Spatial_Data"
        G["road_mask_array"]
        H["lane_marking_array"]
        I["infrastructure_array"]
    end
    
    A --> D
    B --> E
    C --> F
    D --> G
    E --> H
    F --> I
```

The deflate compression reduces file size while maintaining fast random access to spatial regions needed during simulation.

**Sources:** [carla_env/envs/Town01.h5:3-20](), [carla_env/envs/Town02.h5:3-20](), [carla_env/envs/Town03.h5:3-20](), [carla_env/envs/Town04.h5:3-20]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/__init__.py](carla_env/__init__.py)
- [carla_env/navigation/__init__.py](carla_env/navigation/__init__.py)
- [carla_env/tools/__init__.py](carla_env/tools/__init__.py)
- [clip/__init__.py](clip/__init__.py)

</details>



This document explains the Python package organization and initialization files within the VLM-RL codebase. It covers how the packages are structured, their initialization patterns, and the import dependencies between modules.

For information about the configuration system that drives package behavior, see [Configuration System](#2). For details about specific functionality within packages, see [CARLA Environment System](#3) and [VLM Reward System](#4).

## Package Hierarchy

The VLM-RL codebase is organized into several main packages, each serving distinct functional areas within the system:

```mermaid
graph TD
    Root["Root Directory"] --> TrainScripts["Training Scripts<br/>(train.py, run_eval.py, config.py)"]
    Root --> CarlaEnv["carla_env/<br/>CARLA Integration Package"]
    Root --> ClipPkg["clip/<br/>CLIP Reward Package"]
    
    CarlaEnv --> Navigation["carla_env/navigation/<br/>Navigation Subsystem"]
    CarlaEnv --> Tools["carla_env/tools/<br/>Utility Tools"]
    CarlaEnv --> EnvFiles["carla_env/*.py<br/>(Environment Classes)"]
    
    ClipPkg --> ClipFiles["clip/*.py<br/>(CLIP Models & Algorithms)"]
    
    Navigation --> NavFiles["Navigation Agents<br/>& Controllers"]
    Tools --> ToolFiles["Visualization &<br/>Helper Functions"]
```

Sources: [carla_env/__init__.py:1-3](), [carla_env/navigation/__init__.py:1](), [carla_env/tools/__init__.py:1](), [clip/__init__.py:1-2]()

## Package Initialization Patterns

The codebase uses two distinct initialization patterns across its packages:

### Path Management Pattern

The main packages use a path management pattern to ensure proper module discovery:

| Package | Initialization Behavior |
|---------|------------------------|
| `carla_env` | Adds package directory to `sys.path` and imports all from `carla` module |
| `clip` | Adds package directory to `sys.path` for module resolution |

The `carla_env` package follows a more complex initialization pattern:

```mermaid
graph LR
    Init["carla_env/__init__.py"] --> PathAdd["sys.path.append(dirname)"]
    Init --> ImportCarla["from carla import *"]
    PathAdd --> ModuleAccess["Enable relative imports"]
    ImportCarla --> CarlaAPI["Expose CARLA API at package level"]
```

Sources: [carla_env/__init__.py:1-3]()

The `clip` package uses a simpler path management approach:

```mermaid
graph LR
    ClipInit["clip/__init__.py"] --> ClipPath["sys.path.append(dirname)"]
    ClipPath --> ClipModules["Enable clip module imports"]
```

Sources: [clip/__init__.py:1-2]()

### Empty Initialization Pattern

Subpackages use minimal initialization to maintain clean namespace separation:

```mermaid
graph TD
    Subpackages["Subpackages"] --> Navigation["carla_env/navigation/<br/>Empty __init__.py"]
    Subpackages --> Tools["carla_env/tools/<br/>Empty __init__.py"]
    
    Navigation --> NavBenefit["Clean namespace<br/>Explicit imports required"]
    Tools --> ToolBenefit["No automatic imports<br/>Reduces namespace pollution"]
```

Sources: [carla_env/navigation/__init__.py:1](), [carla_env/tools/__init__.py:1]()

## Import Structure and Dependencies

The package structure establishes clear import hierarchies and dependencies:

```mermaid
graph TB
    subgraph "Root Level Scripts"
        TrainPy["train.py"]
        EvalPy["run_eval.py"]
        ConfigPy["config.py"]
    end
    
    subgraph "Core Packages"
        CarlaEnvPkg["carla_env package"]
        ClipPkg["clip package"]
    end
    
    subgraph "External Dependencies"
        CarlaAPI["CARLA Simulator API"]
        OpenCLIP["OpenCLIP Models"]
        StableBaselines["Stable-Baselines3"]
    end
    
    TrainPy --> CarlaEnvPkg
    TrainPy --> ClipPkg
    EvalPy --> CarlaEnvPkg
    EvalPy --> ClipPkg
    
    CarlaEnvPkg --> CarlaAPI
    ClipPkg --> OpenCLIP
    
    CarlaEnvPkg -.-> StableBaselines
    ClipPkg -.-> StableBaselines
```

Sources: [carla_env/__init__.py:1-3](), [clip/__init__.py:1-2]()

## Package Initialization Functions

Each package serves specific initialization purposes within the system:

### carla_env Package Initialization

The `carla_env` package initialization performs two critical functions:

1. **Path Management**: Adds the package directory to `sys.path` to enable relative imports
2. **CARLA API Exposure**: Imports all CARLA classes and functions to the package namespace

```python
# carla_env/__init__.py behavior:
# 1. sys.path.append(os.path.dirname(os.path.abspath(__file__)))
# 2. from carla import *
```

This pattern allows modules within `carla_env` to access CARLA classes directly while maintaining proper import paths.

Sources: [carla_env/__init__.py:1-3]()

### clip Package Initialization

The `clip` package uses minimal initialization focused on path management:

```python
# clip/__init__.py behavior:
# 1. sys.path.append(os.path.dirname(os.path.abspath(__file__)))
```

This ensures that CLIP-related modules can be imported correctly without namespace pollution.

Sources: [clip/__init__.py:1-2]()

### Subpackage Initialization

The navigation and tools subpackages use empty initialization files, requiring explicit imports:

```python
# Both carla_env/navigation/__init__.py and carla_env/tools/__init__.py:
# (empty file)
```

This design choice enforces explicit import statements and prevents accidental namespace conflicts.

Sources: [carla_env/navigation/__init__.py:1](), [carla_env/tools/__init__.py:1]()

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document covers the software licensing terms and usage permissions for the VLM-RL framework. It provides technical documentation about the legal requirements and restrictions for using, modifying, and distributing the codebase.

For information about the package structure and organization, see [Package Structure](#5.2).

## License Overview

The VLM-RL framework is released under the MIT License, which is a permissive open-source license that allows broad usage rights with minimal restrictions. The license is defined in [LICENSE:1-22]().

### License Type and Terms

The MIT License grants the following core permissions:

| Permission | Description | Requirements |
|------------|-------------|--------------|
| **Use** | Run the software for any purpose | Include copyright notice |
| **Copy** | Make copies of the software | Include license text |
| **Modify** | Change or adapt the source code | Include copyright notice |
| **Merge** | Combine with other software | Include license text |
| **Publish** | Make publicly available | Include copyright notice |
| **Distribute** | Share copies with others | Include license text |
| **Sublicense** | License under different terms | Include copyright notice |
| **Sell** | Commercial use and sale | Include license text |

Sources: [LICENSE:5-10]()

## Copyright Information

The software is copyrighted by "szh" for the year 2024, as specified in [LICENSE:3](). This copyright notice must be preserved in all copies or substantial portions of the software.

### Required Attribution

When using, copying, or distributing the VLM-RL framework, the following elements must be included:

```
MIT License

Copyright (c) 2024 szh

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software")...
```

The complete license text from [LICENSE:1-22]() must be included in all distributions.

Sources: [LICENSE:1-4](), [LICENSE:12-13]()

## Usage Rights and Restrictions

### Permitted Uses

The MIT License permits unrestricted usage of the VLM-RL framework, including:

- **Research Applications**: Academic research in autonomous driving and reinforcement learning
- **Commercial Development**: Integration into commercial autonomous vehicle systems
- **Educational Use**: Teaching and learning about VLM-RL techniques
- **Derivative Works**: Creating modified versions or extensions of the framework
- **Proprietary Integration**: Incorporating into closed-source software

### License Requirements

The only requirement is attribution - the copyright notice and license terms must be included in all copies of the software or substantial portions thereof, as specified in [LICENSE:12-13]().

### Warranty Disclaimer

The software is provided "AS IS" without warranty of any kind, as stated in [LICENSE:15-17](). The license explicitly disclaims:

- **Express warranties**: No guarantees about functionality or performance
- **Implied warranties**: No implied warranties of merchantability or fitness for purpose
- **Non-infringement**: No guarantee that the software doesn't infringe other rights

Sources: [LICENSE:15-21]()

## Liability and Risk

### Author Liability

The license includes a comprehensive liability disclaimer in [LICENSE:17-21](). The authors are not liable for:

- **Claims**: Legal claims arising from software use
- **Damages**: Any damages including direct, indirect, or consequential
- **Other liability**: Any liability arising from contract, tort, or other legal theory

### Risk Management

```mermaid
graph TD
    A["VLM-RL Framework Usage"] --> B["User Responsibilities"]
    A --> C["Author Protections"]
    
    B --> D["Include Copyright Notice"]
    B --> E["Include License Text"]
    B --> F["Assume All Risks"]
    
    C --> G["No Warranty Provided"]
    C --> H["No Liability Accepted"]
    C --> I["AS IS Distribution"]
    
    D --> J["LICENSE File Required"]
    E --> J
    F --> K["User Bears Full Risk"]
    
    G --> L["Users Must Validate"]
    H --> L
    I --> L
```

**License Risk Distribution Framework**

Sources: [LICENSE:15-21]()

## Integration Guidelines

### Compliance Checklist

When integrating the VLM-RL framework into other projects:

1. **Include License File**: Copy [LICENSE:1-22]() into your distribution
2. **Preserve Copyright**: Maintain the copyright notice from [LICENSE:3]()
3. **Document Attribution**: Clearly identify VLM-RL components in your documentation
4. **Risk Assessment**: Understand that no warranties are provided per [LICENSE:15-17]()

### Distribution Requirements

```mermaid
graph TB
    subgraph "Original_VLM_RL"
        A["VLM-RL Source Code"]
        B["LICENSE File"]
        C["Copyright Notice"]
    end
    
    subgraph "Your_Project"
        D["Your Application"]
        E["Modified VLM-RL Code"]
        F["Combined Distribution"]
    end
    
    subgraph "Requirements"
        G["Include LICENSE"]
        H["Preserve Copyright"]
        I["No Additional Restrictions"]
    end
    
    A --> E
    B --> G
    C --> H
    
    E --> F
    D --> F
    G --> F
    H --> F
    I --> F
    
    F --> J["Compliant Distribution"]
```

**MIT License Compliance Flow**

Sources: [LICENSE:1-22]()

## Conclusion

The MIT License provides maximum flexibility for using the VLM-RL framework while requiring minimal compliance effort. Users need only include the license text and copyright notice, making it suitable for both open-source and proprietary applications in autonomous driving research and development.

Sources: [LICENSE:1-22]()