<!-- source: DeepWiki mcp.deepwiki.com · repo carla-rl-gym/carla-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the CARLA RL repository, a reinforcement learning framework designed for training autonomous driving agents in the CARLA simulator environment. The framework implements multiple RL algorithms including A2C, PPO, and baseline agents, with comprehensive benchmarking and evaluation capabilities.

This overview covers the high-level architecture, main components, and development workflow. For specific implementation details of individual agents, see [Reinforcement Learning Agents](#4). For CARLA communication protocols, see [CARLA Integration](#5). For benchmarking specifics, see [Benchmarking System](#6).

## System Architecture Overview

The CARLA RL framework follows a client-server architecture where RL agents communicate with the CARLA simulator through a structured protocol-based interface.

### High-Level Component Relationships

```mermaid
graph TB
    subgraph "Training Environment"
        train["train.py<br/>Main Training Script"]
        args["arguments.py<br/>CLI Configuration"]
        configs["YAML Configs<br/>Algorithm Parameters"]
    end
    
    subgraph "Agent Framework"
        agent_init["agents/__init__.py<br/>Agent Registry"]
        a2c["A2CCarla<br/>+ KFAC Optimizer"]
        ppo["PPOCarla<br/>PPO Implementation"]
        forward["ForwardCarla<br/>Baseline Agent"]
    end
    
    subgraph "CARLA Integration Layer"
        client["CarlaClient<br/>TCP Communication"]
        protobuf["carla_server_pb2<br/>Protocol Buffers"]
        action_utils["action_utils<br/>Action Conversion"]
    end
    
    subgraph "Benchmarking System"
        benchmark["DrivingBenchmark<br/>Experiment Runner"]
        suite["ExperimentSuite<br/>Test Definitions"]
        metrics["Metrics<br/>Performance Analysis"]
    end
    
    subgraph "External Services"
        carla_server["CARLA Server<br/>Simulation Environment"]
    end
    
    train --> args
    train --> configs
    train --> agent_init
    
    agent_init --> a2c
    agent_init --> ppo
    agent_init --> forward
    
    a2c --> action_utils
    ppo --> action_utils
    forward --> action_utils
    
    action_utils --> client
    client --> protobuf
    protobuf --> carla_server
    
    benchmark --> client
    benchmark --> suite
    benchmark --> metrics
    benchmark --> agent_init
```

Sources: [README.md:1-61](), System diagrams provided in context

## Core Components

### Training Pipeline

The training system is orchestrated by `train.py`, which coordinates agent initialization, environment setup, and training loops. The system supports multiple RL algorithms through a unified interface.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Main Script | `client/train.py` | Training orchestration and experiment management |
| Configuration | `client/arguments.py` | Command-line argument parsing |
| Algorithm Configs | `client/config/*.yaml` | Algorithm-specific hyperparameters |

### Agent Implementation Architecture

```mermaid
classDiagram
    class Agent {
        <<CARLA Base Class>>
        +run_step()
    }
    
    class ForwardCarla {
        +act()
        +get_value()
        +update()
    }
    
    class A2CCarla {
        +model: Policy
        +optimizer: RMSprop_KFAC
        +update()
        +act()
        +get_value()
    }
    
    class PPOCarla {
        +model: Policy
        +optimizer: Adam
        +update()
        +act()
        +get_value()
    }
    
    class KFACOptimizer {
        +step()
        +acc_stats
        +Ts: int
        +Tf: int
    }
    
    class Policy {
        <<Neural Network>>
        +act()
        +evaluate_actions()
        +get_value()
    }
    
    class CarlaActionsConverter {
        +action_to_control()
        +get_action_space()
    }
    
    Agent <|-- ForwardCarla
    Agent <|-- A2CCarla
    Agent <|-- PPOCarla
    
    A2CCarla --> Policy
    PPOCarla --> Policy
    A2CCarla --> KFACOptimizer
    
    A2CCarla --> CarlaActionsConverter
    PPOCarla --> CarlaActionsConverter
    ForwardCarla --> CarlaActionsConverter
```

Sources: System architecture diagrams provided in context

### CARLA Communication Protocol

The framework communicates with CARLA through a TCP-based protocol using Protocol Buffers for message serialization.

```mermaid
graph LR
    subgraph "Client Components"
        carla_client["CarlaClient<br/>TCP Manager"]
        world_client["World Client<br/>Settings & Episodes"]
        stream_client["Stream Client<br/>Sensor Data"]
        control_client["Control Client<br/>Vehicle Commands"]
    end
    
    subgraph "Protocol Messages"
        request["RequestNewEpisode"]
        start["EpisodeStart"]
        measurements["Measurements"]
        control["Control"]
        scene["SceneDescription"]
    end
    
    subgraph "CARLA Server"
        simulation["Simulation Engine"]
    end
    
    carla_client --> world_client
    carla_client --> stream_client
    carla_client --> control_client
    
    world_client --> request
    world_client --> start
    stream_client --> measurements
    control_client --> control
    
    request -.->|"TCP"| simulation
    start -.->|"TCP"| simulation
    measurements -.->|"TCP"| simulation
    control -.->|"TCP"| simulation
    scene -.->|"TCP"| simulation
```

Sources: System diagrams provided in context, [README.md:13-17]()

## Development Environment

### Docker-Based Deployment

The framework uses Docker containers for both the CARLA server and client environments, ensuring consistent development and deployment.

| Container | Purpose | Key Components |
|-----------|---------|----------------|
| `carla-server` | CARLA simulation environment | CARLA 0.8.2, custom timeout settings |
| `carla-client` | Training and development environment | Python 3, PyTorch, OpenAI Gym/Baselines |

### Configuration Management

The system uses a two-tier configuration approach:

- **YAML Configuration Files**: Algorithm-specific hyperparameters and model configurations stored in `client/config/`
- **Command-Line Arguments**: Runtime parameters independent of the model, handled by `arguments.py`

Available algorithm configurations:
- `a2c.yaml` - Advantage Actor-Critic with KFAC optimizer
- `ppo.yaml` - Proximal Policy Optimization
- `acktr.yaml` - Actor-Critic using Kronecker-Factored Trust Region
- `her.yaml` - On-Policy Hindsight Experience Replay
- `base.yaml` - Base configuration template

Sources: [README.md:6-10](), [README.md:23-38](), [README.md:45-61]()

## Key Directories Structure

```mermaid
graph TB
    subgraph "Project Root"
        client["client/<br/>Training Code"]
        server["server/<br/>CARLA Server Scripts"]
        scripts["scripts/<br/>Utility Scripts"]
    end
    
    subgraph "Client Structure"
        train_py["train.py"]
        agents_dir["agents/<br/>RL Implementations"]
        config_dir["config/<br/>YAML Configurations"]
        carla_dir["carla/<br/>CARLA Integration"]
    end
    
    subgraph "Output Directories"
        logging["logging/<br/>Execution Logs"]
        outputs["outputs/<br/>Model Checkpoints"]
        benchmarks["_benchmarks_results/<br/>Performance Data"]
        video["video/<br/>Episode Recordings"]
    end
    
    client --> train_py
    client --> agents_dir
    client --> config_dir
    client --> carla_dir
    
    train_py --> logging
    train_py --> outputs
    train_py --> benchmarks
    train_py --> video
```

Sources: [.gitignore:1-21](), [README.md:19-20](), [README.md:35]()

## Getting Started Workflow

1. **Environment Setup**: Build and run Docker containers for CARLA server and client
2. **Server Launch**: Use `server/run_servers.py` to start CARLA simulation instances
3. **Training Execution**: Run `python client/train.py --config client/config/{algorithm}.yaml`
4. **Results Analysis**: Review outputs in `logging/`, `outputs/`, and `_benchmarks_results/` directories

For detailed setup instructions, see [Quick Start](#2). For specific agent configurations and training procedures, see [Reinforcement Learning Agents](#4).

Sources: [README.md:12-20](), [README.md:33-35](), [README.md:47-56]()

---

