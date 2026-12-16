<!-- source: DeepWiki mcp.deepwiki.com · repo zihaosheng/VLM-RL · page 1 VLM-RL Overview · fetched 2026-12-07 -->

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

