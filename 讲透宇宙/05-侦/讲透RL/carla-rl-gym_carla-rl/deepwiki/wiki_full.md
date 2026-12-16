# Page: Overview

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

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/Dockerfile](client/Dockerfile)
- [client/arguments.py](client/arguments.py)

</details>



This guide provides step-by-step instructions for setting up the CARLA RL environment and running your first reinforcement learning experiment. It covers Docker container setup, server configuration, and executing the training pipeline.

For detailed information about the system architecture, see [System Architecture](#3). For in-depth agent configuration and hyperparameter tuning, see [Configuration Management](#7).

## Prerequisites

The CARLA RL framework requires the following components:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| GPU | NVIDIA GPU with Docker support | CARLA simulation and neural network training |
| nvidia-docker | Container runtime | GPU access within Docker containers |
| Docker | Container platform | Isolated environments for server and client |
| Python 3 | Programming environment | Client-side training code execution |

## Docker Environment Setup

The framework uses a dual-container architecture with separate server and client Docker images. The server runs the CARLA simulator, while the client executes the reinforcement learning training code.

### Server Container Setup

```mermaid
flowchart TD
    pullBase["docker pull carlasim/carla:0.8.2"]
    buildCustom["docker build server -t carla-server"]
    runContainer["nvidia-docker run --rm -it -p 2000-2002:2000-2002"]
    startServer["./CarlaUE4.sh /Game/Maps/Town01 -carla-server -benchmark -fps=15"]
    
    pullBase --> buildCustom
    buildCustom --> runContainer
    runContainer --> startServer
    
    pullBase -.- baseImage["carlasim/carla:0.8.2<br/>Base CARLA Image"]
    buildCustom -.- customImage["carla-server<br/>Custom Server Image"]
    runContainer -.- container["Server Container<br/>Ports 2000-2002"]
    startServer -.- simulation["CARLA Simulation<br/>Town01 Map"]
```

**CARLA Server Docker Setup Flow**

Sources: [README.md:6-21]()

#### Single Server Setup

1. Pull the base CARLA Docker image:
   ```bash
   docker pull carlasim/carla:0.8.2
   ```

2. Build the custom server image with modified timeout settings:
   ```bash
   docker build server -t carla-server
   ```

3. Run the server container:
   ```bash
   nvidia-docker run --rm -it -p 2000-2002:2000-2002 carlasim/carla:0.8.2 /bin/bash
   ```

4. Start the CARLA server inside the container:
   ```bash
   ./CarlaUE4.sh /Game/Maps/Town01 -carla-server -benchmark -fps=15 -windowed -ResX=800 -ResY=600
   ```

#### Multi-Server Setup

For parallel training or experiments, use the automated server management script:

```bash
python server/run_servers.py --num-servers N
```

This script manages multiple server instances with output logging to the `server_output` folder.

Sources: [README.md:19-21]()

### Client Container Setup

The client container includes all dependencies for training: PyTorch, OpenAI Gym, and OpenAI Baselines.

1. Build the client Docker image:
   ```bash
   docker build client -t carla-client
   ```

2. Run the client container with host networking:
   ```bash
   nvidia-docker run -it --network=host -v $PWD:/app carla-client /bin/bash
   ```

The `--network=host` flag enables communication with the CARLA server containers.

Sources: [README.md:23-35](), [client/Dockerfile:1-16]()

## Running Your First Experiment

### Training Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Terminal"
    participant TrainScript as "train.py"
    participant ArgsParser as "arguments.py"
    participant ConfigFile as "YAML Config"
    participant CarlaServer as "CARLA Server"
    
    User->>TrainScript: "python client/train.py --config client/config/base.yaml"
    TrainScript->>ArgsParser: "get_args()"
    ArgsParser-->>TrainScript: "parsed arguments"
    TrainScript->>ConfigFile: "load configuration"
    ConfigFile-->>TrainScript: "model parameters"
    TrainScript->>CarlaServer: "connect to port 2000"
    CarlaServer-->>TrainScript: "episode data"
    
    loop "Training Episodes"
        TrainScript->>CarlaServer: "request new episode"
        CarlaServer-->>TrainScript: "sensor data + measurements"
        TrainScript->>TrainScript: "agent.act() + agent.update()"
        TrainScript->>CarlaServer: "vehicle control commands"
    end
```

**Training Script Execution Sequence**

Sources: [README.md:35-36](), [client/arguments.py:5-26]()

### Basic Training Command

Execute a training run using the base configuration:

```bash
python client/train.py --config client/config/base.yaml
```

### Algorithm-Specific Training

| Algorithm | Command | Configuration |
|-----------|---------|---------------|
| A2C | `python client/train.py --config client/config/a2c.yaml` | Advantage Actor-Critic |
| PPO | `python client/train.py --config client/config/ppo.yaml` | Proximal Policy Optimization |
| ACKTR | `python client/train.py --config client/config/acktr.yaml` | Actor-Critic using Kronecker-Factored Trust Region |

Sources: [README.md:47-56]()

## Command-Line Interface

The training script accepts configuration through both YAML files and command-line arguments. The argument system separates model-specific parameters (in YAML) from execution parameters (in CLI arguments).

### Key Arguments

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | string | None | Path to YAML configuration file |
| `--experiment-name` | string | 'debug' | Experiment identifier for logging |
| `--starting-port` | int | 2000 | CARLA server port |
| `--save-dir` | string | './outputs' | Directory for models, logs, videos |
| `--log-interval` | int | 10 | Logging frequency (updates) |
| `--video-interval` | int | 100 | Video creation frequency (episodes) |
| `--save-interval` | int | 1000 | Model checkpoint frequency (updates) |

### Example with Custom Parameters

```bash
python client/train.py \
    --config client/config/a2c.yaml \
    --experiment-name my_experiment \
    --starting-port 2000 \
    --save-dir ./my_outputs \
    --log-interval 20
```

Sources: [client/arguments.py:6-26](), [README.md:37-38]()

## Configuration Architecture

The framework uses a two-tier configuration system that separates concerns between reproducible model parameters and execution environment settings.

### Configuration Flow

```mermaid
graph LR
    YAMLConfig["YAML Config Files<br/>client/config/*.yaml"]
    CLIArgs["Command Line Arguments<br/>arguments.py"]
    TrainScript["train.py<br/>Main Training Script"]
    
    YAMLConfig --> TrainScript
    CLIArgs --> TrainScript
    
    YAMLConfig -.- ModelParams["Model Parameters<br/>• Agent type<br/>• Network architecture<br/>• Hyperparameters<br/>• Learning rates"]
    CLIArgs -.- ExecParams["Execution Parameters<br/>• Logging intervals<br/>• Save directories<br/>• Video recording<br/>• Port numbers"]
```

**Configuration System Architecture**

Sources: [README.md:37-38](), [client/arguments.py:5-26]()

## Next Steps

After successfully running your first experiment:

1. **Monitor Training Progress**: Check the `./outputs` directory for model checkpoints, logs, and training videos
2. **Experiment with Algorithms**: Try different RL algorithms using their respective configuration files
3. **Customize Parameters**: Modify YAML configurations or use the hyperparameter tuning script
4. **Run Benchmarks**: Use the benchmarking system to evaluate trained agents

For advanced configuration options, see [Configuration Management](#7). For understanding the agent implementations, see [Reinforcement Learning Agents](#4). For benchmarking trained models, see [Benchmarking System](#6).

Sources: [README.md:41-42]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/__init__.py](client/__init__.py)
- [client/action_utils.py](client/action_utils.py)
- [client/agents/__init__.py](client/agents/__init__.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the CARLA RL framework, explaining how the client-server model operates and how different system components interact to enable reinforcement learning experiments in the CARLA autonomous driving simulator. The architecture follows a layered design with clear separation between the RL agent logic, CARLA communication layer, and experiment management systems.

For detailed information about specific RL agents, see [Reinforcement Learning Agents](#4). For CARLA communication details, see [CARLA Integration](#5). For experiment configuration, see [Configuration Management](#7).

## Overall System Architecture

The CARLA RL framework implements a client-server architecture where the RL training process runs as a client that communicates with the CARLA simulation server via TCP connections. The system is designed with modular components that can be independently configured and extended.

### High-Level Component Overview

```mermaid
graph TB
    subgraph "Training Process"
        TrainScript["train.py<br/>Main Training Loop"]
        ArgsParser["arguments.py<br/>CLI Configuration"]
        YamlConfig["YAML Configs<br/>Algorithm Parameters"]
    end
    
    subgraph "Agent Layer"
        AgentRegistry["agents.__init__<br/>Agent Imports"]
        A2CAgent["A2CCarla<br/>Actor-Critic Agent"]
        PPOAgent["PPOCarla<br/>Policy Optimization"]
        ForwardAgent["ForwardCarla<br/>Baseline Agent"]
    end
    
    subgraph "Action Processing Layer"
        ActionConverter["CarlaActionsConverter<br/>action_utils.py"]
        VehicleControl["VehicleControl<br/>CARLA Control Commands"]
    end
    
    subgraph "Communication Layer"
        CarlaClient["CarlaClient<br/>TCP Communication"]
        ProtocolBuffers["carla_server_pb2<br/>Message Definitions"]
    end
    
    subgraph "CARLA Simulator"
        SimulationEngine["CARLA Server<br/>Physics & Rendering"]
    end
    
    TrainScript --> ArgsParser
    TrainScript --> YamlConfig
    TrainScript --> AgentRegistry
    
    AgentRegistry --> A2CAgent
    AgentRegistry --> PPOAgent
    AgentRegistry --> ForwardAgent
    
    A2CAgent --> ActionConverter
    PPOAgent --> ActionConverter
    ForwardAgent --> ActionConverter
    
    ActionConverter --> VehicleControl
    VehicleControl --> CarlaClient
    CarlaClient --> ProtocolBuffers
    ProtocolBuffers --> SimulationEngine
```

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:7-51]()

## Component Relationships and Interfaces

### Agent Framework Integration

The agent framework provides a unified interface for different RL algorithms while maintaining algorithm-specific implementations. All agents interact with CARLA through the same action conversion pipeline.

```mermaid
classDiagram
    class AgentModule {
        <<client.agents.__init__>>
        +ForwardCarla
        +A2CCarla  
        +PPOCarla
    }
    
    class CarlaActionsConverter {
        <<action_utils.py>>
        +action_type: str
        +discrete_actions: list
        +get_action_space()
        +action_to_control()
    }
    
    class VehicleControl {
        <<carla.client>>
        +throttle: float
        +brake: float
        +steer: float
    }
    
    class ActionSpace {
        <<gym.spaces>>
        +Discrete
        +Box
    }
    
    AgentModule --> CarlaActionsConverter
    CarlaActionsConverter --> VehicleControl
    CarlaActionsConverter --> ActionSpace
```

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:7-51]()

### Action Processing Pipeline

The action processing system converts between RL agent outputs and CARLA vehicle control commands. The `CarlaActionsConverter` class supports two action types: discrete (`carla-original`) and continuous action spaces.

| Action Type | Space Type | Description | Control Mapping |
|-------------|------------|-------------|-----------------|
| `carla-original` | Discrete(13) | Predefined action set | Fixed throttle/steer combinations |
| `continuous` | Box(3) | Continuous control | Direct throttle/brake/steer mapping |

#### Action Space Configuration

The `CarlaActionsConverter` class in [client/action_utils.py:7-51]() defines two distinct action spaces:

**Discrete Actions (`carla-original`)**:
- 13 predefined actions covering throttle and steering combinations
- Actions include: no-op, left/right steering, various throttle levels
- Speed-limited throttle application (max 30 km/h for acceleration)

**Continuous Actions**:
- 3-dimensional action space: `[throttle, brake, steer]`
- Throttle and brake: `[0.0, 1.0]`
- Steering: `[-1.0, 1.0]`
- Direct mapping with clamping for safety

Sources: [client/action_utils.py:18-27](), [client/action_utils.py:29-51]()

## Data Flow Architecture

### Training Loop Data Flow

The system follows a structured data flow pattern during training episodes, with clear interfaces between each layer.

```mermaid
sequenceDiagram
    participant TrainingScript as "train.py"
    participant Agent as "RL Agent"
    participant ActionConverter as "CarlaActionsConverter"
    participant CarlaClient as "CarlaClient"
    participant CarlaServer as "CARLA Server"
    
    TrainingScript->>CarlaClient: "Connect to simulator"
    CarlaClient->>CarlaServer: "TCP Connection"
    
    loop "Training Episode"
        CarlaServer->>CarlaClient: "Sensor Data + Measurements"
        CarlaClient->>Agent: "Observations"
        Agent->>Agent: "Policy Forward Pass"
        Agent->>ActionConverter: "Raw Action Output"
        
        alt "Discrete Actions"
            ActionConverter->>ActionConverter: "discrete_actions[action]"
        else "Continuous Actions"
            ActionConverter->>ActionConverter: "Clamp values"
        end
        
        ActionConverter->>CarlaClient: "VehicleControl"
        CarlaClient->>CarlaServer: "Control Commands"
        
        opt "Learning Step"
            Agent->>Agent: "Update Policy"
        end
    end
```

Sources: [client/action_utils.py:29-51]()

### Action Conversion Details

The action conversion process implements safety constraints and speed-dependent control logic:

**Speed-Limited Throttle** ([client/action_utils.py:38-42]()):
- Monitors vehicle forward speed via `last_measurements.player_measurements.forward_speed`
- Applies throttle only when speed < 30 km/h for discrete actions
- Prevents excessive acceleration in discrete action mode

**Continuous Action Clamping** ([client/action_utils.py:44-47]()):
- Enforces action bounds: throttle/brake ∈ [0,1], steer ∈ [-1,1]
- Uses `min(max())` pattern for robust boundary enforcement

Sources: [client/action_utils.py:38-47]()

## Extensibility and Modularity

### Agent Registration System

The agent system uses a centralized import mechanism in [client/agents/__init__.py:1-4]() that enables easy addition of new RL algorithms:

```python
from .forward_agent import ForwardCarla
from .a2c import *
from .ppo import *
```

This design allows new agents to be added by:
1. Implementing the agent in a new module
2. Adding the import to `__init__.py`
3. Configuring the agent in YAML files

### Action Space Extensibility

The `CarlaActionsConverter` class supports extension through the `action_type` parameter, allowing new action spaces to be added without modifying existing agent code. The converter acts as an abstraction layer between RL algorithms and CARLA's control interface.

Sources: [client/agents/__init__.py:1-4](), [client/action_utils.py:9-11]()

## Key Architectural Principles

1. **Separation of Concerns**: RL logic, action processing, and CARLA communication are cleanly separated
2. **Algorithm Agnostic**: The action conversion layer works with any RL algorithm that produces compatible outputs
3. **Configuration Driven**: Action spaces and agent selection are configurable without code changes
4. **Type Safety**: Action conversion includes validation and clamping for robust operation
5. **Performance Oriented**: Direct action mapping minimizes computational overhead in the control loop

The architecture enables researchers to focus on RL algorithm development while providing a stable, well-tested interface to the CARLA simulator.

Sources: [client/action_utils.py:7-51](), [client/agents/__init__.py:1-4]()

---

# Page: Reinforcement Learning Agents

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/agents/__init__.py](client/agents/__init__.py)
- [client/agents/forward_agent.py](client/agents/forward_agent.py)

</details>



This document provides an overview of the reinforcement learning agent framework in the CARLA RL repository. It covers the common agent interface, the available agent implementations, and how agents integrate with the broader system architecture.

For detailed implementation specifics of individual agents, see [A2C Agent](#4.1), [PPO Agent](#4.2), and [Forward Agent](#4.3). For information about how agent actions are converted to CARLA controls, see [Action Processing](#4.4).

## Agent Framework Overview

The agent framework provides a unified interface for different reinforcement learning algorithms to interact with the CARLA simulator. All agents implement a common interface that enables the training system to work with any agent type through polymorphism.

## Agent Architecture

The following diagram shows the relationship between the agent classes and their core components:

```mermaid
classDiagram
    class Agent {
        <<CARLA Base>>
        "Base interface from CARLA"
        +run_step()
    }
    
    class ForwardCarla {
        "Simple baseline agent"
        +act()
        +get_value()
        +update()
        +action_type: str
    }
    
    class A2CCarla {
        "Advantage Actor-Critic"
        +model: Policy
        +optimizer: RMSprop|KFAC
        +update()
        +act()
        +get_value()
    }
    
    class PPOCarla {
        "Proximal Policy Optimization"
        +model: Policy
        +optimizer: Adam
        +update()
        +act()
        +get_value()
    }
    
    class Policy {
        "Neural Network Policy"
        +act()
        +evaluate_actions()
        +get_value()
    }
    
    Agent <|-- ForwardCarla
    Agent <|-- A2CCarla
    Agent <|-- PPOCarla
    
    A2CCarla --> Policy
    PPOCarla --> Policy
```

**Sources:** [client/agents/__init__.py:1-4](), [client/agents/forward_agent.py:7-31]()

## Common Agent Interface

All reinforcement learning agents in the framework implement three core methods that enable interaction with the training loop:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `act()` | Generate actions from observations | `value, action, log_prob, hidden_states` |
| `get_value()` | Estimate state value for critic | `torch.Tensor` |
| `update()` | Update agent parameters from rollouts | `value_loss, action_loss, dist_entropy` |

### Method Signatures

The agents implement these methods with the following signatures:

- **`act(obs, hidden_states, masks)`** - Takes current observations, hidden states, and attention masks, returns action selection results
- **`get_value(obs, hidden_state, mask)`** - Evaluates the current state value for the critic component
- **`update(rollouts)`** - Performs parameter updates using collected experience rollouts

**Sources:** [client/agents/forward_agent.py:17-30]()

## Agent Integration Flow

The following diagram illustrates how agents integrate with the training system and CARLA communication:

```mermaid
sequenceDiagram
    participant TrainingLoop as "train.py"
    participant Agent as "RL Agent"
    participant ActionConverter as "action_utils"
    participant CarlaClient as "CarlaClient"
    participant CarlaServer as "CARLA Server"
    
    TrainingLoop->>Agent: "act(observations)"
    Agent->>Agent: "Neural network forward pass"
    Agent->>TrainingLoop: "value, action, log_prob"
    TrainingLoop->>ActionConverter: "action_to_control(action)"
    ActionConverter->>CarlaClient: "VehicleControl object"
    CarlaClient->>CarlaServer: "Send control commands"
    
    CarlaServer->>CarlaClient: "New measurements & sensors"
    CarlaClient->>TrainingLoop: "Next observations"
    
    opt Learning Phase
        TrainingLoop->>Agent: "update(rollouts)"
        Agent->>Agent: "Backpropagation & optimization"
        Agent->>TrainingLoop: "loss values"
    end
```

**Sources:** [client/agents/forward_agent.py:20-26](), [client/agents/__init__.py:1-3]()

## Available Agent Types

The framework currently provides three agent implementations:

### ForwardCarla
A simple baseline agent that drives straight forward without learning. This agent serves as a reference implementation and testing baseline.

- **Purpose**: Simple baseline for comparison
- **Action Strategy**: Fixed throttle (0.9), no steering or braking
- **Learning**: No parameter updates (`update()` returns zeros)

### A2CCarla  
Implementation of the Advantage Actor-Critic algorithm with optional KFAC optimization.

- **Algorithm**: Advantage Actor-Critic (A2C)
- **Optimizer Options**: RMSprop or KFAC (Kronecker-Factored Approximate Curvature)
- **Features**: Actor-critic architecture with value function estimation

### PPOCarla
Implementation of Proximal Policy Optimization, a policy gradient method.

- **Algorithm**: Proximal Policy Optimization (PPO)
- **Optimizer**: Adam
- **Features**: Clipped surrogate objective for stable policy updates

**Sources:** [client/agents/__init__.py:1-3](), [client/agents/forward_agent.py:7-11]()

## Agent Configuration

Agents are configured through YAML configuration files and command-line arguments. The agent type is specified during training initialization, and each agent type has its own set of hyperparameters.

The agent registry in [`client/agents/__init__.py`]() imports all available agents, making them accessible to the training system through a unified interface.

**Sources:** [client/agents/__init__.py:1-4]()

---

# Page: A2C Agent

# A2C Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/agents/a2c/__init__.py](client/agents/a2c/__init__.py)
- [client/agents/a2c/a2c_carla.py](client/agents/a2c/a2c_carla.py)
- [client/agents/a2c/kfac.py](client/agents/a2c/kfac.py)

</details>



This document covers the Advantage Actor-Critic (A2C) reinforcement learning agent implementation in the CARLA RL framework. The A2C agent provides a policy gradient method that learns both a policy (actor) and value function (critic) simultaneously, with an optional advanced KFAC optimizer for improved convergence.

For information about other reinforcement learning agents, see [PPO Agent](#4.2) and [Forward Agent](#4.3). For details on action processing between agents and CARLA, see [Action Processing](#4.4).

## Overview

The A2C agent implements the Advantage Actor-Critic algorithm, which combines value-based and policy-based reinforcement learning approaches. The agent learns to estimate both the value of states (critic) and the optimal policy (actor), using the advantage function to reduce variance in policy gradient updates.

## Class Architecture

The A2C implementation consists of two main components: the `A2CCarla` agent class and an optional `KFACOptimizer` for advanced second-order optimization.

### A2CCarla Agent Structure

```mermaid
classDiagram
    class Agent {
        <<CARLA Base>>
        +run_step()
    }
    
    class A2CCarla {
        +obs_converter
        +action_converter  
        +model: Policy
        +optimizer: RMSprop|KFACOptimizer
        +value_loss_coef: float
        +entropy_coef: float
        +eps_curr: float
        +acktr: bool
        +__init__()
        +update(rollouts)
        +act(inputs, rnn_hxs, masks, deterministic)
        +get_value(inputs, rnn_hxs, masks)
    }
    
    class Policy {
        <<Neural Network>>
        +act()
        +evaluate_actions()
        +get_value()
        +recurrent_hidden_state_size
    }
    
    class KFACOptimizer {
        +model
        +lr: float
        +momentum: float
        +stat_decay: float
        +Ts: int
        +Tf: int
        +steps: int
        +m_aa: dict
        +m_gg: dict
        +step()
        +_save_input()
        +_save_grad_output()
    }
    
    Agent <|-- A2CCarla
    A2CCarla --> Policy
    A2CCarla --> KFACOptimizer
    
    note for A2CCarla "Uses either RMSprop or KFAC optimizer based on acktr flag"
    note for KFACOptimizer "Second-order optimization using Fisher Information Matrix"
```

Sources: [client/agents/a2c/a2c_carla.py:11-45](), [client/agents/a2c/kfac.py:87-143]()

### Agent Initialization Parameters

The `A2CCarla` agent accepts multiple configuration parameters during initialization:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `obs_converter` | Object | Required | Converts CARLA observations to agent input format |
| `action_converter` | Object | Required | Converts agent actions to CARLA control commands |
| `value_loss_coef` | float | 0.5 | Coefficient for value function loss in total loss |
| `entropy_coef` | float | 0.01 | Coefficient for entropy regularization |
| `eps_greedy_start` | float | 0.0 | Initial epsilon for epsilon-greedy exploration |
| `eps_greedy_decay` | float | 0.0001 | Decay rate for epsilon per update |
| `lr` | float | None | Learning rate for RMSprop optimizer |
| `eps` | float | None | Epsilon parameter for RMSprop |
| `alpha` | float | None | Alpha parameter for RMSprop |
| `max_grad_norm` | float | None | Maximum gradient norm for clipping |
| `acktr` | bool | False | Whether to use KFAC optimizer instead of RMSprop |

Sources: [client/agents/a2c/a2c_carla.py:12-44]()

## KFAC Optimizer

When `acktr=True`, the agent uses the Kronecker-Factored Approximate Curvature (KFAC) optimizer, which provides second-order optimization using approximations of the Fisher Information Matrix.

### KFAC Components and Data Flow

```mermaid
graph TD
    subgraph "KFAC Optimizer Internal State"
        m_aa["m_aa: dict<br/>Running averages of input covariances"]
        m_gg["m_gg: dict<br/>Running averages of gradient covariances"]
        Q_a["Q_a: dict<br/>Eigenvectors of input covariances"]
        Q_g["Q_g: dict<br/>Eigenvectors of gradient covariances"]
        d_a["d_a: dict<br/>Eigenvalues of input covariances"]
        d_g["d_g: dict<br/>Eigenvalues of gradient covariances"]
    end
    
    subgraph "Forward Pass Hooks"
        save_input["_save_input()<br/>Computes input covariances"]
        compute_cov_a["compute_cov_a()<br/>Extract patches for Conv2d"]
    end
    
    subgraph "Backward Pass Hooks"
        save_grad_output["_save_grad_output()<br/>Computes gradient covariances"]
        compute_cov_g["compute_cov_g()<br/>Process gradient outputs"]
    end
    
    subgraph "Optimization Step"
        symeig["torch.symeig()<br/>Eigendecomposition every Tf steps"]
        fisher_loss["Fisher Information<br/>Sampling every Ts steps"]
        natural_grad["Natural Gradient<br/>Computation"]
    end
    
    save_input --> compute_cov_a
    compute_cov_a --> m_aa
    save_grad_output --> compute_cov_g
    compute_cov_g --> m_gg
    
    m_aa --> symeig
    m_gg --> symeig
    symeig --> Q_a
    symeig --> Q_g
    symeig --> d_a
    symeig --> d_g
    
    fisher_loss --> save_grad_output
    Q_a --> natural_grad
    Q_g --> natural_grad
    d_a --> natural_grad
    d_g --> natural_grad
```

Sources: [client/agents/a2c/kfac.py:144-189](), [client/agents/a2c/kfac.py:190-242]()

### KFAC Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lr` | float | 0.25 | Base learning rate |
| `momentum` | float | 0.9 | Momentum for SGD optimizer |
| `stat_decay` | float | 0.99 | Exponential decay for running statistics |
| `kl_clip` | float | 0.001 | KL divergence clipping threshold |
| `damping` | float | 1e-2 | Damping factor for numerical stability |
| `Ts` | int | 1 | Frequency for computing Fisher information |
| `Tf` | int | 10 | Frequency for eigendecomposition updates |
| `fast_cnn` | bool | False | Use faster CNN covariance computation |

Sources: [client/agents/a2c/kfac.py:88-98]()

## Training Process

The A2C agent training involves several key steps during each update cycle:

### Update Method Flow

```mermaid
sequenceDiagram
    participant Trainer as "Training Loop"
    participant A2C as "A2CCarla.update()"
    participant Model as "Policy Model"
    participant Optimizer as "RMSprop/KFAC"
    
    Trainer->>A2C: "update(rollouts)"
    
    Note over A2C: "Decay epsilon-greedy parameter"
    A2C->>A2C: "eps_curr -= eps_greedy_decay"
    
    Note over A2C: "Reshape rollouts for batch processing"
    A2C->>A2C: "Flatten observations and actions"
    
    A2C->>Model: "evaluate_actions(obs, actions)"
    Model->>A2C: "values, action_log_probs, dist_entropy"
    
    Note over A2C: "Compute losses"
    A2C->>A2C: "advantages = returns - values"
    A2C->>A2C: "value_loss = advantages.pow(2).mean()"
    A2C->>A2C: "action_loss = -(advantages * log_probs).mean()"
    
    alt "KFAC Optimizer (acktr=True)"
        Note over A2C,Optimizer: "Fisher Information Matrix computation"
        A2C->>A2C: "pg_fisher_loss = -action_log_probs.mean()"
        A2C->>A2C: "vf_fisher_loss = value function Fisher loss"
        A2C->>Optimizer: "fisher_loss.backward(retain_graph=True)"
    end
    
    Note over A2C: "Main loss computation"
    A2C->>A2C: "total_loss = value_loss * coef + action_loss - entropy * coef"
    A2C->>Model: "total_loss.backward()"
    
    alt "RMSprop Optimizer (acktr=False)"
        A2C->>A2C: "nn.utils.clip_grad_norm_(model.parameters())"
    end
    
    A2C->>Optimizer: "step()"
    A2C->>Trainer: "return losses"
```

Sources: [client/agents/a2c/a2c_carla.py:47-97]()

### Loss Function Components

The A2C agent optimizes a combined loss function with three components:

1. **Value Loss**: Mean squared error between predicted values and actual returns
   - `value_loss = (returns - values)^2`
   - Weighted by `value_loss_coef` (default 0.5)

2. **Policy Loss**: Negative advantage-weighted log probabilities  
   - `action_loss = -(advantages.detach() * action_log_probs)`
   - Uses detached advantages to prevent value function gradients affecting policy

3. **Entropy Regularization**: Encourages exploration by penalizing low entropy
   - `entropy_loss = -dist_entropy`
   - Weighted by `entropy_coef` (default 0.01)

Sources: [client/agents/a2c/a2c_carla.py:65-89]()

## Action and Value Interfaces

The A2C agent provides two main interfaces for interaction with the CARLA environment:

### Action Selection

The `act()` method generates actions for the current state:

```python
def act(self, inputs, rnn_hxs, masks, deterministic=False):
    return self.model.act(inputs['img'], inputs['v'], rnn_hxs, masks, self.eps_curr, deterministic)
```

- Takes observation dictionary with `'img'` and `'v'` keys
- Uses current epsilon value for epsilon-greedy exploration
- Returns action, value, action log probability, and RNN hidden states

### Value Estimation

The `get_value()` method estimates state values for bootstrapping:

```python
def get_value(self, inputs, rnn_hxs, masks):
    return self.model.get_value(inputs['img'], inputs['v'], rnn_hxs, masks)
```

- Used for computing returns and advantages during training
- Provides critic's assessment of current state value

Sources: [client/agents/a2c/a2c_carla.py:100-104]()

## Integration with CARLA Framework

The A2C agent integrates with the broader CARLA RL framework through several key interfaces:

- **Observation Converter**: Transforms CARLA sensor data into agent-compatible format
- **Action Converter**: Translates agent outputs into CARLA vehicle control commands  
- **Policy Model**: Neural network implementing actor-critic architecture
- **Base Agent Interface**: Inherits from CARLA's `Agent` class for consistent API

The agent operates within the training loop managed by the main training script, receiving rollout data and updating its policy based on collected experience from the CARLA simulator environment.

Sources: [client/agents/a2c/a2c_carla.py:11](), [client/agents/a2c/a2c_carla.py:25-28]()

---

# Page: PPO Agent

# PPO Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/agents/ppo/__init__.py](client/agents/ppo/__init__.py)
- [client/agents/ppo/ppo_carla.py](client/agents/ppo/ppo_carla.py)

</details>



This document covers the Proximal Policy Optimization (PPO) agent implementation in the CARLA RL framework. The PPO agent is one of the reinforcement learning algorithms available for training autonomous driving policies in the CARLA simulator.

For information about other RL agents, see [A2C Agent](#4.1) and [Forward Agent](#4.3). For details about action processing that applies to all agents, see [Action Processing](#4.4).

## Overview

The PPO agent implements the Proximal Policy Optimization algorithm, a policy gradient method that aims to improve training stability by limiting policy updates through a clipped surrogate objective. The implementation is located in the `PPOCarla` class, which inherits from the base CARLA `Agent` class and integrates with the broader training framework.

Sources: [client/agents/ppo/ppo_carla.py:10-23]()

## Class Architecture

The PPO agent follows the standard agent interface while implementing PPO-specific functionality:

```mermaid
classDiagram
    class Agent {
        <<CARLA Base>>
        +run_step()
    }
    
    class PPOCarla {
        -obs_converter
        -action_converter
        -model: Policy
        -optimizer: Adam
        -clip_param: float
        -ppo_epoch: int
        -num_mini_batch: int
        -value_loss_coef: float
        -entropy_coef: float
        -max_grad_norm: float
        -use_clipped_value_loss: bool
        +__init__()
        +update(rollouts)
        +act(inputs, rnn_hxs, masks)
        +get_value(inputs, rnn_hxs, masks)
    }
    
    class Policy {
        <<Neural Network>>
        +act()
        +evaluate_actions()
        +get_value()
        +is_recurrent: bool
    }
    
    class Adam {
        <<PyTorch Optimizer>>
        +step()
        +zero_grad()
    }
    
    Agent <|-- PPOCarla
    PPOCarla --> Policy
    PPOCarla --> Adam
```

Sources: [client/agents/ppo/ppo_carla.py:10-41]()

## Hyperparameters and Configuration

The `PPOCarla` class accepts several hyperparameters that control the PPO algorithm behavior:

| Parameter | Type | Purpose | Line Reference |
|-----------|------|---------|----------------|
| `clip_param` | float | PPO clipping parameter (typically 0.2) | [client/agents/ppo/ppo_carla.py:15]() |
| `ppo_epoch` | int | Number of optimization epochs per update | [client/agents/ppo/ppo_carla.py:16]() |
| `num_mini_batch` | int | Number of mini-batches for training | [client/agents/ppo/ppo_carla.py:17]() |
| `value_loss_coef` | float | Coefficient for value function loss | [client/agents/ppo/ppo_carla.py:18]() |
| `entropy_coef` | float | Coefficient for entropy bonus | [client/agents/ppo/ppo_carla.py:19]() |
| `lr` | float | Learning rate for Adam optimizer | [client/agents/ppo/ppo_carla.py:20]() |
| `eps` | float | Epsilon parameter for Adam optimizer | [client/agents/ppo/ppo_carla.py:21]() |
| `max_grad_norm` | float | Maximum gradient norm for clipping | [client/agents/ppo/ppo_carla.py:22]() |
| `use_clipped_value_loss` | bool | Whether to use clipped value loss | [client/agents/ppo/ppo_carla.py:23]() |

The agent also requires `obs_converter` and `action_converter` objects to handle observation and action space transformations between the RL framework and CARLA.

Sources: [client/agents/ppo/ppo_carla.py:12-23](), [client/agents/ppo/ppo_carla.py:25-41]()

## Training Update Process

The core PPO algorithm is implemented in the `update()` method, which processes a batch of rollout data:

```mermaid
flowchart TD
    A["update(rollouts)"] --> B["Calculate advantages"]
    B --> C["Normalize advantages"]
    C --> D["Start PPO epochs loop"]
    D --> E["Generate mini-batches"]
    E --> F["Process sample batch"]
    F --> G["model.evaluate_actions()"]
    G --> H["Calculate ratio = exp(log_probs - old_log_probs)"]
    H --> I["Compute clipped surrogate loss"]
    I --> J["Compute value loss"]
    J --> K["Compute total loss"]
    K --> L["optimizer.zero_grad()"]
    L --> M["loss.backward()"]
    M --> N["clip_grad_norm_()"]
    N --> O["optimizer.step()"]
    O --> P{"More mini-batches?"}
    P -->|Yes| E
    P -->|No| Q{"More epochs?"}
    Q -->|Yes| D
    Q -->|No| R["Return loss statistics"]
    
    style A fill:#e1f5fe
    style G fill:#e8f5e8
    style I fill:#fff3e0
    style R fill:#f3e5f5
```

### Advantage Calculation

The method starts by computing advantages and normalizing them:

```
advantages = rollouts.returns[:-1] - rollouts.value_preds[:-1]
advantages = (advantages - advantages.mean()) / (advantages.std() + 1e-5)
```

### PPO Clipped Objective

The core PPO loss computation implements the clipped surrogate objective:

```
ratio = torch.exp(action_log_probs - old_action_log_probs_batch)
surr1 = ratio * adv_targ
surr2 = torch.clamp(ratio, 1.0 - self.clip_param, 1.0 + self.clip_param) * adv_targ
action_loss = -torch.min(surr1, surr2).mean()
```

### Value Function Loss

The implementation supports both standard and clipped value loss:

- **Standard**: `0.5 * F.mse_loss(return_batch, values)`
- **Clipped**: Uses clipped value predictions to limit value function updates

Sources: [client/agents/ppo/ppo_carla.py:43-102]()

## Action Selection and Value Estimation

The agent provides two key interfaces for interaction with the environment:

### Action Selection (`act` method)

The `act()` method generates actions for the current observation:

```python
def act(self, inputs, rnn_hxs, masks, deterministic=False):
    eps_curr = 0.  # TODO: Change if you want to implement epsilon-greedy
    return self.model.act(inputs['img'], inputs['v'], rnn_hxs, masks, eps_curr, deterministic=False)
```

The method accepts:
- `inputs`: Dictionary containing image (`'img'`) and velocity (`'v'`) observations
- `rnn_hxs`: Recurrent hidden states (for RNN-based policies)
- `masks`: Episode termination masks
- `deterministic`: Whether to use deterministic action selection

### Value Estimation (`get_value` method)

The `get_value()` method estimates the state value for the current observation:

```python
def get_value(self, inputs, rnn_hxs, masks):
    return self.model.get_value(inputs['img'], inputs['v'], rnn_hxs, masks)
```

Both methods delegate to the underlying `Policy` neural network model and handle the multi-modal input format (image and velocity) used in CARLA.

Sources: [client/agents/ppo/ppo_carla.py:104-109]()

## Implementation Details

### GPU Usage

The PPO agent automatically moves the policy model to GPU (`"cuda:0"`) for accelerated training:

```python
self.model = Policy(self.obs_converter.get_observation_space(), 
                    self.action_converter.get_action_space()).to("cuda:0")
```

### Gradient Clipping

The implementation includes gradient norm clipping to improve training stability:

```python
nn.utils.clip_grad_norm_(self.model.parameters(), self.max_grad_norm)
```

### Multi-Modal Observations

The agent handles CARLA's multi-modal observation space by passing both image and velocity data to the policy model. The observation format includes:
- `'img'`: Camera/sensor image data
- `'v'`: Vehicle velocity information

### Recurrent Policy Support

The update method supports both feed-forward and recurrent policies through conditional data generation:

```python
if self.model.is_recurrent:
    data_generator = rollouts.recurrent_generator(advantages, self.num_mini_batch)
else:
    data_generator = rollouts.feed_forward_generator(advantages, self.num_mini_batch)
```

Sources: [client/agents/ppo/ppo_carla.py:27-28](), [client/agents/ppo/ppo_carla.py:53-58](), [client/agents/ppo/ppo_carla.py:88-89](), [client/agents/ppo/ppo_carla.py:67-68]()

---

# Page: Forward Agent

# Forward Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/agents/forward_agent.py](client/agents/forward_agent.py)

</details>



The Forward Agent is a simple baseline agent implementation that provides a basic driving behavior for testing and comparison purposes. This agent drives straight forward at a constant throttle without any learning capabilities, serving as a minimal reference implementation for the agent interface.

For information about learning-based agents, see [A2C Agent](#4.1) and [PPO Agent](#4.2). For details about action processing and conversion, see [Action Processing](#4.4).

## Overview

The `ForwardCarla` class implements a trivial driving strategy that maintains constant forward motion. Unlike learning agents, it does not observe the environment state or adapt its behavior based on experience. This makes it useful for:

- Baseline performance comparisons
- System integration testing
- Debugging the CARLA communication pipeline
- Validating the agent interface implementation

Sources: [client/agents/forward_agent.py:1-31]()

## Class Structure

The `ForwardCarla` agent follows the standard agent interface while providing minimal implementations for all required methods:

```mermaid
classDiagram
    class Agent {
        <<CARLA Base>>
        +run_step()
    }
    
    class ForwardCarla {
        +action_type: str
        +__init__(action_type)
        +act(obs, hidden_states, masks)
        +get_value(obs, hidden_state, mask)
        +update(rollouts)
    }
    
    class VehicleControl {
        <<CARLA>>
        +throttle: float
        +steer: float
        +brake: float
    }
    
    Agent <|-- ForwardCarla
    ForwardCarla ..> VehicleControl : "produces actions for"
    
    note for ForwardCarla : "Always returns fixed\nthrottle=0.9 action"
    note for Agent : "Base interface from\ncarla.agent.agent"
```

Sources: [client/agents/forward_agent.py:7-15]()

## Action Generation

The core behavior is implemented in the `act` method, which returns fixed action values regardless of the input observations:

| Action Type | Return Values | Description |
|-------------|---------------|-------------|
| `carla-original` | `[6]` | Discrete action index for forward motion |
| Other | `[0.9, 0, 0]` | Continuous `[throttle, steer, brake]` values |

The method signature follows the standard RL agent interface:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant FA as "ForwardCarla"
    participant ActionUtils as "action_utils"
    participant CARLA as "CARLA Server"
    
    Env->>FA: "act(obs, hidden_states, masks)"
    FA->>FA: "Check action_type"
    alt carla-original
        FA->>Env: "value=[0], action=[6], log_prob=[1]"
    else continuous
        FA->>Env: "value=[0], action=[0.9,0,0], log_prob=[1]"
    end
    Env->>ActionUtils: "Convert action format"
    ActionUtils->>CARLA: "VehicleControl(throttle=0.9)"
```

Sources: [client/agents/forward_agent.py:20-27]()

## Interface Compliance

The `ForwardCarla` class implements all required methods from the base `Agent` class to maintain compatibility with the training and benchmarking systems:

### Value Function
```python
def get_value(self, obs, hidden_state, mask):
    return torch.Tensor([0])
```
Returns a dummy value since the forward agent has no value function estimation.

### Learning Update
```python
def update(self, rollouts):
    return 0, 0, 0
```
Returns dummy loss values since no learning occurs.

Sources: [client/agents/forward_agent.py:17-19](), [client/agents/forward_agent.py:29-31]()

## Action Type Configuration

The agent supports two action types configured during initialization:

```mermaid
graph TB
    Init["ForwardCarla.__init__(action_type)"]
    Original["action_type=='carla-original'"]
    Continuous["action_type!='carla-original'"]
    
    Act["act() method called"]
    DiscreteAction["return action=[6]"]
    ContinuousAction["return action=[0.9, 0, 0]"]
    
    Init --> Original
    Init --> Continuous
    Act --> Original
    Act --> Continuous
    Original --> DiscreteAction
    Continuous --> ContinuousAction
    
    note for DiscreteAction : "Index 6 maps to\nforward throttle"
    note for ContinuousAction : "Direct throttle/steer/brake\nvalues"
```

This dual action type support allows the forward agent to work with different action conversion schemes in the system.

Sources: [client/agents/forward_agent.py:13-15](), [client/agents/forward_agent.py:22-26]()

## Integration with Training System

Despite being a non-learning agent, `ForwardCarla` integrates seamlessly with the training pipeline:

```mermaid
graph LR
    TrainScript["train.py"]
    AgentRegistry["agents/__init__.py"]
    ForwardAgent["ForwardCarla"]
    ActionUtils["action_utils"]
    CarlaClient["CarlaClient"]
    
    TrainScript --> AgentRegistry
    AgentRegistry --> ForwardAgent
    ForwardAgent --> ActionUtils
    ActionUtils --> CarlaClient
    
    note for ForwardAgent : "Same interface as\nA2C/PPO agents"
    note for ActionUtils : "Handles action\nconversion"
```

This compatibility makes it valuable for system validation and as a baseline for measuring the performance improvements of learning algorithms.

Sources: [client/agents/forward_agent.py:1-31]()

## Usage Scenarios

The Forward Agent serves several important roles in the CARLA RL framework:

1. **Baseline Comparison**: Provides a simple reference point for evaluating learning agent performance
2. **System Testing**: Validates the complete pipeline without the complexity of learning algorithms  
3. **Debugging**: Isolates issues in the CARLA communication layer from learning-related problems
4. **Benchmarking**: Can be used in benchmark suites to establish minimum performance thresholds

The agent's deterministic behavior and minimal resource requirements make it ideal for these testing and validation scenarios.

Sources: [client/agents/forward_agent.py:8-11]()

---

# Page: Action Processing

# Action Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/action_utils.py](client/action_utils.py)

</details>



## Purpose and Scope

This document covers the action processing system that converts reinforcement learning agent outputs into CARLA vehicle control commands. The action processing layer serves as the interface between the abstract action spaces used by RL agents and the concrete vehicle control parameters required by the CARLA simulator.

For information about the specific RL agents that generate these actions, see [Reinforcement Learning Agents](#4). For details about how these converted controls are communicated to CARLA, see [Client Communication](#5.1).

## Action Processing Overview

The action processing system transforms agent decisions into vehicle control commands through the `CarlaActionsConverter` class. This converter supports two distinct action paradigms: discrete action selection from predefined maneuvers and continuous control over individual vehicle parameters.

```mermaid
flowchart LR
    Agent["RL Agent"] --> ActionOutput["Action Output"]
    ActionOutput --> Converter["CarlaActionsConverter"]
    Converter --> VehicleControl["VehicleControl"]
    VehicleControl --> CarlaServer["CARLA Server"]
    
    subgraph "Action Types"
        Discrete["Discrete Actions\n(carla-original)"]
        Continuous["Continuous Actions\n(Box space)"]
    end
    
    ActionOutput --> Discrete
    ActionOutput --> Continuous
    
    subgraph "Control Parameters"
        Throttle["throttle: 0.0-1.0"]
        Brake["brake: 0.0-1.0"] 
        Steer["steer: -1.0-1.0"]
    end
    
    VehicleControl --> Throttle
    VehicleControl --> Brake
    VehicleControl --> Steer
```

Sources: [client/action_utils.py:1-51]()

## CarlaActionsConverter Architecture

The `CarlaActionsConverter` class provides the core functionality for action processing, implementing different conversion strategies based on the configured action type.

```mermaid
classDiagram
    class CarlaActionsConverter {
        -action_type: str
        -discrete_actions: List[List[float]]
        +__init__(action_type)
        +get_action_space(): gym.Space
        +action_to_control(action, last_measurements): VehicleControl
    }
    
    class VehicleControl {
        +throttle: float
        +brake: float
        +steer: float
    }
    
    class gym_spaces_Discrete {
        +n: int
    }
    
    class gym_spaces_Box {
        +low: np.array
        +high: np.array
        +dtype: type
    }
    
    CarlaActionsConverter --> VehicleControl : "creates"
    CarlaActionsConverter --> gym_spaces_Discrete : "carla-original mode"
    CarlaActionsConverter --> gym_spaces_Box : "continuous mode"
```

Sources: [client/action_utils.py:7-51]()

## Action Space Types

### Discrete Action Space (carla-original)

The discrete action space provides 13 predefined maneuvers that combine throttle and steering inputs. Each action corresponds to a specific driving behavior.

| Action Index | Throttle | Steer | Description |
|--------------|----------|-------|-------------|
| 0 | 0.0 | 0.0 | Coast straight |
| 1 | -1.0 | 0.0 | Full brake |
| 2 | -0.5 | 0.0 | Moderate brake |
| 3 | -0.25 | 0.0 | Light brake |
| 4 | 0.25 | 0.0 | Light throttle |
| 5 | 0.5 | 0.0 | Moderate throttle |
| 6 | 1.0 | 0.0 | Full throttle |
| 7 | 0.0 | -1.0 | Steer full left |
| 8 | 0.0 | -0.5 | Steer moderate left |
| 9 | 0.0 | -0.25 | Steer light left |
| 10 | 0.0 | 0.25 | Steer light right |
| 11 | 0.0 | 0.5 | Steer moderate right |
| 12 | 0.0 | 1.0 | Steer full right |

Sources: [client/action_utils.py:13-15]()

### Continuous Action Space

The continuous action space uses a 3-dimensional `gym.spaces.Box` with the following parameter ranges:

| Parameter | Range | Index | Description |
|-----------|-------|-------|-------------|
| Throttle | 0.0 - 1.0 | 0 | Forward acceleration |
| Brake | 0.0 - 1.0 | 1 | Braking force |
| Steer | -1.0 - 1.0 | 2 | Steering angle (left negative, right positive) |

Sources: [client/action_utils.py:23-26]()

## Action Conversion Process

### Discrete Action Conversion

For discrete actions, the converter implements speed-aware throttle control to prevent excessive acceleration at high speeds.

```mermaid
flowchart TD
    DiscreteAction["Discrete Action Index"] --> ActionLookup["discrete_actions[action]"]
    ActionLookup --> SpeedCheck{"Speed < 30 km/h?"}
    
    SpeedCheck -->|Yes| ApplyThrottle["control.throttle = action[0]"]
    SpeedCheck -->|No| CheckPositiveThrottle{"action[0] > 0?"}
    
    CheckPositiveThrottle -->|Yes| ZeroThrottle["control.throttle = 0.0"]
    CheckPositiveThrottle -->|No| ApplyThrottle
    
    ApplyThrottle --> ApplySteer["control.steer = action[1]"]
    ZeroThrottle --> ApplySteer
    ApplySteer --> ReturnControl["Return VehicleControl"]
```

Sources: [client/action_utils.py:31-43]()

### Continuous Action Conversion

Continuous actions are directly mapped to control parameters with boundary clamping to ensure valid control values.

```mermaid
flowchart TD
    ContinuousAction["Continuous Action Vector"] --> ClampThrottle["throttle = clamp(action[0], 0.0, 1.0)"]
    ClampThrottle --> ClampBrake["brake = clamp(action[1], 0.0, 1.0)"]
    ClampBrake --> ClampSteer["steer = clamp(action[2], -1.0, 1.0)"]
    ClampSteer --> CreateControl["Create VehicleControl"]
    CreateControl --> ReturnControl["Return VehicleControl"]
```

Sources: [client/action_utils.py:44-47]()

## Integration with RL Agents

The action converter integrates with all RL agents through a consistent interface. Each agent type uses the same conversion process regardless of their internal action generation mechanisms.

```mermaid
sequenceDiagram
    participant A2C as "A2CCarla Agent"
    participant PPO as "PPOCarla Agent" 
    participant Forward as "ForwardAgent"
    participant Converter as "CarlaActionsConverter"
    participant CARLA as "CARLA Server"
    
    Note over A2C, Forward: All agents use same conversion interface
    
    A2C->>Converter: action_to_control(neural_network_output)
    PPO->>Converter: action_to_control(policy_action)
    Forward->>Converter: action_to_control(fixed_action)
    
    Converter->>Converter: Process action based on action_type
    Converter->>CARLA: VehicleControl(throttle, brake, steer)
```

Sources: [client/action_utils.py:29-50]()

## Configuration and Usage

The action converter is initialized with a specific action type that determines the conversion behavior throughout the agent's lifecycle. This configuration is typically set during agent initialization and remains constant for the duration of training or evaluation.

```python
# Example initialization patterns used by agents
converter = CarlaActionsConverter(action_type='continuous')  # For continuous control
converter = CarlaActionsConverter(action_type='carla-original')  # For discrete actions
```

The `get_action_space()` method returns the appropriate `gym.Space` object that defines the valid action space for the configured action type, enabling proper integration with reinforcement learning frameworks.

Sources: [client/action_utils.py:9-26]()

---

# Page: CARLA Integration

# CARLA Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/__init__.py](client/build/lib/carla/__init__.py)
- [client/build/lib/carla/agent/__init__.py](client/build/lib/carla/agent/__init__.py)

</details>



## Purpose and Scope

This document provides an overview of how the CARLA RL framework integrates with the CARLA autonomous driving simulator. It covers the communication protocols, client architecture, and data exchange patterns that enable reinforcement learning agents to interact with the CARLA simulation environment.

For detailed information about specific client implementations, see [Client Communication](#5.1). For protocol message definitions, see [Protocol Definitions](#5.2). For agent interface requirements, see [Base Agent Classes](#5.3).

## Integration Architecture

The CARLA integration layer serves as the bridge between reinforcement learning agents and the CARLA simulator. This integration follows a client-server architecture where the RL framework acts as a client connecting to the CARLA server process via TCP communication.

### CARLA Integration Components

```mermaid
graph TB
    subgraph "RL Framework"
        Agent["Agent<br/>(A2C/PPO/Forward)"]
        ActionUtils["action_utils<br/>CarlaActionsConverter"]
    end
    
    subgraph "CARLA Integration Layer"
        CarlaClient["CarlaClient<br/>TCP Manager"]
        WorldClient["World Client<br/>Episode Management"]
        StreamClient["Stream Client<br/>Sensor Data"]
        ControlClient["Control Client<br/>Vehicle Commands"]
        ProtocolBuffers["carla_server_pb2<br/>Message Definitions"]
    end
    
    subgraph "CARLA Server"
        SimEngine["Simulation Engine"]
        WorldState["World State"]
        SensorSystems["Sensor Systems"]
        PhysicsEngine["Physics Engine"]
    end
    
    Agent --> ActionUtils
    ActionUtils --> CarlaClient
    
    CarlaClient --> WorldClient
    CarlaClient --> StreamClient  
    CarlaClient --> ControlClient
    
    WorldClient --> ProtocolBuffers
    StreamClient --> ProtocolBuffers
    ControlClient --> ProtocolBuffers
    
    ProtocolBuffers -.->|"TCP"| WorldState
    ProtocolBuffers -.->|"TCP"| SensorSystems
    ProtocolBuffers -.->|"TCP"| PhysicsEngine
```

Sources: Based on system diagrams and architecture analysis

## Core Integration Components

The CARLA integration consists of several key components that handle different aspects of communication with the simulator:

| Component | Purpose | Primary Responsibility |
|-----------|---------|----------------------|
| `CarlaClient` | TCP Communication Manager | Establishes and manages connections to CARLA server |
| `World Client` | Episode Management | Handles episode start/stop, scene loading, and world settings |
| `Stream Client` | Sensor Data Reception | Receives measurements and sensor data from simulation |
| `Control Client` | Vehicle Command Transmission | Sends vehicle control commands to physics engine |
| `carla_server_pb2` | Protocol Definitions | Defines message structures for client-server communication |
| `action_utils` | Action Conversion | Converts RL agent actions to CARLA vehicle controls |

Sources: [client/build/lib/carla/__init__.py:1](), [client/build/lib/carla/agent/__init__.py:1-2]()

## Communication Protocol Flow

The integration follows a structured communication protocol that manages the complete lifecycle of training episodes:

### Episode Management Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant ActionUtils as "CarlaActionsConverter"
    participant CarlaClient as "CarlaClient"
    participant WorldClient as "World Client" 
    participant StreamClient as "Stream Client"
    participant ControlClient as "Control Client"
    participant CarlaServer as "CARLA Server"
    
    Note over Agent,CarlaServer: Episode Initialization
    Agent->>CarlaClient: Request new episode
    CarlaClient->>WorldClient: Load episode settings
    WorldClient->>CarlaServer: RequestNewEpisode message
    CarlaServer->>WorldClient: SceneDescription response
    WorldClient->>CarlaServer: EpisodeStart message
    CarlaServer->>WorldClient: EpisodeReady confirmation
    
    Note over Agent,CarlaServer: Episode Execution Loop
    loop Each Simulation Step
        CarlaServer->>StreamClient: Measurements + sensor data
        StreamClient->>Agent: Observation data
        Agent->>ActionUtils: Raw action output
        ActionUtils->>ControlClient: VehicleControl message
        ControlClient->>CarlaServer: Control commands
    end
    
    Note over Agent,CarlaServer: Episode Completion
    Agent->>CarlaClient: Episode end signal
    CarlaClient->>WorldClient: Clean up episode
```

Sources: Based on system communication patterns and protocol analysis

## Message Types and Data Exchange

The CARLA integration uses Protocol Buffers to define structured messages for different types of data exchange:

### Core Message Categories

| Message Type | Direction | Purpose | Key Data |
|-------------|-----------|---------|----------|
| `RequestNewEpisode` | Client → Server | Initialize new episode | Weather, vehicle spawns, pedestrians |
| `EpisodeStart` | Client → Server | Begin episode execution | Player start position |
| `EpisodeReady` | Server → Client | Confirm episode ready | Scene initialization status |
| `SceneDescription` | Server → Client | Provide world information | Available spawn points, map data |
| `Measurements` | Server → Client | Sensor and state data | Camera images, lidar, vehicle telemetry |
| `Control` | Client → Server | Vehicle commands | Steering, throttle, brake, gear |

### Action Conversion Pipeline

The `action_utils` module provides critical functionality for converting between RL agent action spaces and CARLA vehicle control parameters:

```mermaid
graph LR
    subgraph "RL Agent Output"
        RawActions["Raw Action Vector<br/>[steering, throttle, brake]"]
    end
    
    subgraph "action_utils Processing"
        ActionConverter["CarlaActionsConverter"]
        ActionSpace["get_action_space()"]
        ControlConversion["action_to_control()"]
    end
    
    subgraph "CARLA Control Format"
        VehicleControl["VehicleControl Message<br/>steer, throttle, brake, hand_brake, reverse"]
    end
    
    RawActions --> ActionConverter
    ActionConverter --> ActionSpace
    ActionConverter --> ControlConversion
    ControlConversion --> VehicleControl
    
    VehicleControl -.->|"TCP Protocol"| CarlaServer["CARLA Physics Engine"]
```

Sources: Based on action conversion system analysis

## Integration Patterns

The CARLA integration implements several important patterns that ensure reliable communication and proper resource management:

### Connection Management
- **TCP Connection Pooling**: Maintains persistent connections to avoid reconnection overhead
- **Client Multiplexing**: Separates world management, streaming, and control into distinct client channels
- **Error Handling**: Implements reconnection logic and graceful degradation for network issues

### Data Synchronization  
- **Synchronous Episode Control**: World state changes are coordinated through request-response patterns
- **Asynchronous Sensor Streaming**: Continuous sensor data flow without blocking episode execution
- **Command Buffering**: Vehicle controls are queued to ensure smooth physics simulation

### Resource Lifecycle
- **Episode Boundaries**: Clear initialization and cleanup phases for each training episode
- **Memory Management**: Efficient handling of large sensor data streams (camera images, lidar point clouds)
- **Server State Isolation**: Each episode starts with a clean simulation state

Sources: Based on client architecture patterns and communication flow analysis

The CARLA integration layer provides a robust foundation for reinforcement learning experiments by abstracting the complexities of simulator communication while maintaining high performance and reliability. The modular design allows for easy extension and customization of the integration components as needed for specific research requirements.

---

# Page: Client Communication

# Client Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/client.py](client/build/lib/carla/client.py)

</details>



This document covers the CARLA client communication system, which manages TCP connections, message serialization, and data exchange with the CARLA simulator server. The client handles three primary communication channels: world management, sensor data streaming, and vehicle control commands.

For information about the Protocol Buffer message definitions used in this communication, see [Protocol Definitions](#5.2). For details about the agent interfaces that utilize this client, see [Base Agent Classes](#5.3).

## CarlaClient Architecture

The `CarlaClient` class serves as the central communication hub between the RL agents and the CARLA simulation server. It implements a multi-channel TCP communication pattern using three separate client connections, each handling a specific type of data exchange.

```mermaid
graph TB
    subgraph "CarlaClient"
        CC["CarlaClient"]
        WC["_world_client<br/>(TCPClient)"]
        SC["_stream_client<br/>(TCPClient)"] 
        COC["_control_client<br/>(TCPClient)"]
        SETTINGS["_current_settings"]
        SENSORS["_sensors"]
    end
    
    subgraph "CARLA Server"
        WP["World Port<br/>(world_port)"]
        SP["Stream Port<br/>(world_port + 1)"]
        CP["Control Port<br/>(world_port + 2)"]
    end
    
    CC --> WC
    CC --> SC
    CC --> COC
    CC --> SETTINGS
    CC --> SENSORS
    
    WC -.->|"Episode Management"| WP
    SC -.->|"Sensor Data"| SP
    COC -.->|"Vehicle Control"| CP
```

Sources: [client/build/lib/carla/client.py:39-48]()

## TCP Connection Management

The client establishes connections to three consecutive TCP ports on the CARLA server. Each connection serves a distinct purpose in the communication protocol:

| Connection | Port | Purpose |
|------------|------|---------|
| `_world_client` | `world_port` | Episode management, settings, scene descriptions |
| `_stream_client` | `world_port + 1` | Sensor data and measurements streaming |
| `_control_client` | `world_port + 2` | Vehicle control commands |

The connection lifecycle is managed through several key methods:

- `connect()` - Establishes the world client connection with retry logic
- `disconnect()` - Closes all three TCP connections in sequence
- `connected()` - Returns connection status of the world client

Sources: [client/build/lib/carla/client.py:42-64]()

## Episode Lifecycle Management

Episodes in CARLA represent individual simulation runs with specific settings and configurations. The client manages the complete episode lifecycle through a sequence of protocol buffer messages.

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Client as "CarlaClient"
    participant World as "World TCP"
    participant Stream as "Stream TCP"
    participant Control as "Control TCP"
    
    Agent->>Client: "load_settings(carla_settings)"
    Client->>World: "RequestNewEpisode"
    World->>Client: "SceneDescription"
    Client->>Agent: "scene_description"
    
    Agent->>Client: "start_episode(player_start_index)"
    Client->>World: "EpisodeStart"
    World->>Client: "EpisodeReady"
    Client->>Stream: "connect()"
    Client->>Control: "connect()"
    
    loop "Episode Running"
        Stream->>Client: "Measurements + Sensor Data"
        Client->>Agent: "read_data()"
        Agent->>Client: "send_control()"
        Client->>Control: "Control Message"
    end
```

The episode management involves two primary phases:

1. **Settings Phase**: Using `load_settings()` to configure the simulation environment
2. **Execution Phase**: Using `start_episode()` to begin the simulation and establish data channels

Sources: [client/build/lib/carla/client.py:66-112]()

## Data Flow Operations

### Reading Sensor Data

The `read_data()` method implements the core data retrieval mechanism, returning both measurements and sensor data as a tuple. The process involves:

1. Reading serialized measurements from the stream client
2. Parsing the protocol buffer message  
3. Reading and parsing individual sensor data payloads
4. Returning structured data to the calling agent

```mermaid
graph LR
    subgraph "Data Reading Process"
        RD["read_data()"]
        RM["Read Measurements"]
        PB["Parse Protobuf"]
        RS["Read Sensors"]
        PS["Parse Sensor Data"]
    end
    
    RD --> RM
    RM --> PB
    PB --> RS  
    RS --> PS
    PS --> RD
    
    subgraph "Data Types"
        MEAS["Measurements"]
        IMG["Camera Images"]
        LIDAR["LiDAR Points"]
    end
    
    PS --> MEAS
    PS --> IMG
    PS --> LIDAR
```

Sources: [client/build/lib/carla/client.py:114-127](), [client/build/lib/carla/client.py:170-180]()

### Sending Vehicle Control

The `send_control()` method supports two input formats for maximum flexibility:

- **Protocol Buffer Object**: Direct `carla_protocol.Control` message
- **Keyword Arguments**: Individual control parameters (steer, throttle, brake, hand_brake, reverse)

The method automatically handles message serialization and transmission to the control client.

Sources: [client/build/lib/carla/client.py:129-145]()

## Message Serialization

All communication uses Protocol Buffers for structured, efficient message serialization. The client handles several message types:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `RequestNewEpisode` | Client → Server | Request new simulation episode |
| `SceneDescription` | Server → Client | Provide world configuration |
| `EpisodeStart` | Client → Server | Begin episode execution |
| `EpisodeReady` | Server → Client | Confirm episode initialization |
| `Measurements` | Server → Client | Sensor measurements and game state |
| `Control` | Client → Server | Vehicle control commands |

The serialization process uses the protobuf `SerializeToString()` and `ParseFromString()` methods for binary message encoding.

Sources: [client/build/lib/carla/client.py:18-21](), [client/build/lib/carla/client.py:96-104]()

## Sensor Data Processing

The client implements specialized parsers for different sensor types, automatically handling the binary data formats used by CARLA sensors:

- **Camera Images**: Frame number, dimensions, image type, FOV, and raw pixel data
- **LiDAR**: Frame number, horizontal angle, channel count, and 3D point cloud data

The sensor parsing system uses struct unpacking to extract metadata headers and numpy arrays for efficient point cloud processing.

Sources: [client/build/lib/carla/client.py:183-232]()

## Context Manager Integration

The module provides a `make_carla_client()` context manager for simplified client lifecycle management, automatically handling connection establishment and cleanup:

```python
with make_carla_client(host, world_port, timeout) as client:
    # Client operations
```

This pattern ensures proper resource cleanup even if exceptions occur during client operations.

Sources: [client/build/lib/carla/client.py:32-36]()

---

# Page: Protocol Definitions

# Protocol Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/carla_server_pb2.py](client/build/lib/carla/carla_server_pb2.py)

</details>



This document covers the Protocol Buffer message definitions used for communication between CARLA RL clients and the CARLA simulator server. These protocol definitions establish the structured data format for all client-server interactions including episode management, sensor data, vehicle control, and world state information.

For information about how these protocols are used in practice, see [Client Communication](#5.1). For details about the agent interfaces that consume this protocol data, see [Base Agent Classes](#5.3).

## Protocol Overview

The CARLA RL system uses Protocol Buffers (protobuf) version 3 to define a structured communication protocol between the client and server. All messages are defined in the `carla_server` package and provide type-safe serialization for TCP communication.

```mermaid
graph TB
    subgraph "Protocol Buffer Definitions"
        PROTO["carla_server.proto<br/>(Source Definition)"]
        PB2["carla_server_pb2.py<br/>(Generated Python)"]
    end
    
    subgraph "Core Data Types"
        VEC3D["Vector3D"]
        ROT3D["Rotation3D"] 
        TRANS["Transform"]
        BBOX["BoundingBox"]
    end
    
    subgraph "Entity Types"
        VEHICLE["Vehicle"]
        PED["Pedestrian"]
        TLIGHT["TrafficLight"]
        SENSOR["Sensor"]
        AGENT["Agent"]
    end
    
    subgraph "Communication Messages"
        REQ["RequestNewEpisode"]
        SCENE["SceneDescription"]
        START["EpisodeStart"]
        READY["EpisodeReady"]
        CTRL["Control"]
        MEAS["Measurements"]
    end
    
    PROTO --> PB2
    PB2 --> VEC3D
    PB2 --> ROT3D
    PB2 --> TRANS
    PB2 --> BBOX
    PB2 --> VEHICLE
    PB2 --> PED
    PB2 --> TLIGHT
    PB2 --> SENSOR
    PB2 --> AGENT
    PB2 --> REQ
    PB2 --> SCENE
    PB2 --> START
    PB2 --> READY
    PB2 --> CTRL
    PB2 --> MEAS
    
    VEC3D --> TRANS
    ROT3D --> TRANS
    TRANS --> VEHICLE
    TRANS --> PED
    TRANS --> TLIGHT
    BBOX --> VEHICLE
    BBOX --> PED
```

**Sources:** [client/build/lib/carla/carla_server_pb2.py:1-1053]()

## Core Data Types

The protocol defines fundamental geometric and spatial data types that form the building blocks for more complex messages.

### Vector3D

Represents a 3D coordinate or vector with floating-point precision.

| Field | Type | Description |
|-------|------|-------------|
| `x` | float | X-axis coordinate |
| `y` | float | Y-axis coordinate |
| `z` | float | Z-axis coordinate |

### Rotation3D

Defines 3D rotation using Euler angles in degrees.

| Field | Type | Description |
|-------|------|-------------|
| `pitch` | float | Rotation around Y-axis |
| `yaw` | float | Rotation around Z-axis |
| `roll` | float | Rotation around X-axis |

### Transform

Combines position and orientation to define an object's pose in 3D space.

| Field | Type | Description |
|-------|------|-------------|
| `location` | Vector3D | Position coordinates |
| `orientation` | Vector3D | Deprecated rotation field |
| `rotation` | Rotation3D | Current rotation representation |

### BoundingBox

Defines the spatial bounds of an object using a transform and extent.

| Field | Type | Description |
|-------|------|-------------|
| `transform` | Transform | Center point and orientation |
| `extent` | Vector3D | Half-dimensions (length, width, height) |

**Sources:** [client/build/lib/carla/carla_server_pb2.py:80-250]()

## Entity Definitions

The protocol defines various entity types that represent objects in the CARLA simulation world.

```mermaid
graph TB
    subgraph "Entity Hierarchy"
        AGENT_MSG["Agent Message"]
        
        subgraph "Entity Types (oneof)"
            VEH["Vehicle"]
            PED["Pedestrian"] 
            TRAFFIC["TrafficLight"]
            SPEED["SpeedLimitSign"]
        end
        
        subgraph "Sensor Definition"
            SENSOR["Sensor"]
            SENSOR_TYPES["Sensor.Type enum:<br/>UNKNOWN=0<br/>CAMERA=1<br/>LIDAR_RAY_CAST=2"]
        end
        
        subgraph "Traffic Light States"
            TL_STATES["TrafficLight.State enum:<br/>GREEN=0<br/>YELLOW=1<br/>RED=2"]
        end
    end
    
    AGENT_MSG --> VEH
    AGENT_MSG --> PED
    AGENT_MSG --> TRAFFIC
    AGENT_MSG --> SPEED
    
    SENSOR --> SENSOR_TYPES
    TRAFFIC --> TL_STATES
```

### Vehicle

Represents a vehicle entity in the simulation.

| Field | Type | Description |
|-------|------|-------------|
| `transform` | Transform | Vehicle position and orientation |
| `bounding_box` | BoundingBox | Vehicle collision boundaries |
| `forward_speed` | float | Current forward velocity (m/s) |

### Pedestrian

Represents a pedestrian entity with the same structure as Vehicle.

| Field | Type | Description |
|-------|------|-------------|
| `transform` | Transform | Pedestrian position and orientation |
| `bounding_box` | BoundingBox | Pedestrian collision boundaries |
| `forward_speed` | float | Current forward velocity (m/s) |

### TrafficLight

Represents a traffic light with state information.

| Field | Type | Description |
|-------|------|-------------|
| `transform` | Transform | Traffic light position and orientation |
| `state` | TrafficLight.State | Current light state (GREEN=0, YELLOW=1, RED=2) |

### Sensor

Defines sensor configuration for the simulation.

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Unique sensor identifier |
| `type` | Sensor.Type | Sensor type (UNKNOWN=0, CAMERA=1, LIDAR_RAY_CAST=2) |
| `name` | string | Human-readable sensor name |

### Agent

A polymorphic message that can represent any entity type using a oneof field.

| Field | Type | Description |
|-------|------|-------------|
| `id` | int64 | Unique agent identifier |
| `vehicle` | Vehicle | Vehicle entity (oneof) |
| `pedestrian` | Pedestrian | Pedestrian entity (oneof) |
| `traffic_light` | TrafficLight | Traffic light entity (oneof) |
| `speed_limit_sign` | SpeedLimitSign | Speed limit sign entity (oneof) |

**Sources:** [client/build/lib/carla/carla_server_pb2.py:253-525]()

## Communication Messages

The protocol defines specific message types for different phases of client-server communication.

### Episode Management Messages

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Note over Client,Server: Episode Setup Phase
    Client->>Server: RequestNewEpisode
    Server->>Client: SceneDescription
    Client->>Server: EpisodeStart
    Server->>Client: EpisodeReady
    
    Note over Client,Server: Simulation Loop
    loop Every Frame
        Server->>Client: Measurements
        Client->>Server: Control
    end
```

| Message | Purpose | Key Fields |
|---------|---------|------------|
| `RequestNewEpisode` | Initialize new simulation episode | `ini_file` (string) |
| `SceneDescription` | Describe available scene elements | `player_start_spots` (Transform[]), `sensors` (Sensor[]) |
| `EpisodeStart` | Select starting position | `player_start_spot_index` (uint32) |
| `EpisodeReady` | Confirm episode initialization | `ready` (bool) |

### Control Message

Defines vehicle control inputs sent from client to server.

| Field | Type | Range | Description |
|-------|------|-------|-------------|
| `steer` | float | [-1.0, 1.0] | Steering angle (negative = left) |
| `throttle` | float | [0.0, 1.0] | Acceleration pedal |
| `brake` | float | [0.0, 1.0] | Brake pedal pressure |
| `hand_brake` | bool | - | Emergency brake state |
| `reverse` | bool | - | Reverse gear engagement |

### Measurements Message

The most complex message type, containing comprehensive simulation state data.

```mermaid
graph TB
    subgraph "Measurements Message Structure"
        MEAS["Measurements"]
        
        subgraph "Timing Information"
            FRAME["frame_number (uint64)"]
            PLATFORM["platform_timestamp (uint32)"]
            GAME["game_timestamp (uint32)"]
        end
        
        subgraph "Player Data"
            PLAYER["PlayerMeasurements"]
            
            subgraph "Player Details"
                P_TRANS["transform"]
                P_BBOX["bounding_box"]
                P_ACCEL["acceleration"]
                P_SPEED["forward_speed"]
                P_COL_VEH["collision_vehicles"]
                P_COL_PED["collision_pedestrians"] 
                P_COL_OTHER["collision_other"]
                P_INTER_LANE["intersection_otherlane"]
                P_INTER_ROAD["intersection_offroad"]
                P_AUTO["autopilot_control"]
            end
        end
        
        subgraph "World State"
            AGENTS["non_player_agents[]<br/>(Agent list)"]
        end
    end
    
    MEAS --> FRAME
    MEAS --> PLATFORM
    MEAS --> GAME
    MEAS --> PLAYER
    MEAS --> AGENTS
    
    PLAYER --> P_TRANS
    PLAYER --> P_BBOX
    PLAYER --> P_ACCEL
    PLAYER --> P_SPEED
    PLAYER --> P_COL_VEH
    PLAYER --> P_COL_PED
    PLAYER --> P_COL_OTHER
    PLAYER --> P_INTER_LANE
    PLAYER --> P_INTER_ROAD
    PLAYER --> P_AUTO
```

#### PlayerMeasurements Fields

| Field | Type | Description |
|-------|------|-------------|
| `transform` | Transform | Player vehicle pose |
| `bounding_box` | BoundingBox | Player vehicle bounds |
| `acceleration` | Vector3D | Current acceleration vector |
| `forward_speed` | float | Forward velocity (m/s) |
| `collision_vehicles` | float | Collision intensity with vehicles |
| `collision_pedestrians` | float | Collision intensity with pedestrians |
| `collision_other` | float | Collision intensity with static objects |
| `intersection_otherlane` | float | Wrong-lane driving percentage |
| `intersection_offroad` | float | Off-road driving percentage |
| `autopilot_control` | Control | Suggested autopilot actions |

**Sources:** [client/build/lib/carla/carla_server_pb2.py:528-867]()

## Message Registration and Usage

The generated Protocol Buffer code automatically registers all message types with the protobuf symbol database and creates Python classes for each message type.

```mermaid
graph LR
    subgraph "Generated Python Classes"
        MSG_CLASSES["Message Classes:<br/>Vector3D<br/>Rotation3D<br/>Transform<br/>BoundingBox<br/>Sensor<br/>Vehicle<br/>Pedestrian<br/>TrafficLight<br/>SpeedLimitSign<br/>Agent<br/>RequestNewEpisode<br/>SceneDescription<br/>EpisodeStart<br/>EpisodeReady<br/>Control<br/>Measurements"]
        
        ENUM_CLASSES["Enum Classes:<br/>Sensor.Type<br/>TrafficLight.State"]
        
        DESCRIPTOR["DESCRIPTOR<br/>(FileDescriptor)"]
    end
    
    subgraph "Symbol Database"
        SYMDB["_sym_db<br/>(Protocol Buffer Registry)"]
    end
    
    MSG_CLASSES --> SYMDB
    ENUM_CLASSES --> SYMDB
    DESCRIPTOR --> SYMDB
```

All message types inherit from `google.protobuf.message.Message` and provide standard protobuf functionality including:
- Serialization to/from binary format
- JSON representation
- Field validation
- Nested message access

**Sources:** [client/build/lib/carla/carla_server_pb2.py:909-1053]()

---

# Page: Base Agent Classes

# Base Agent Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/agent/agent.py](client/build/lib/carla/agent/agent.py)
- [client/build/lib/carla/agent/forward_agent.py](client/build/lib/carla/agent/forward_agent.py)

</details>



This document explains the base agent classes and interfaces that all agents must implement when interacting with the CARLA simulator. These classes define the core contract between agents and the CARLA environment, establishing the fundamental methods and data flow patterns that enable autonomous driving agents to operate within the simulation.

For information about specific reinforcement learning agent implementations, see [A2C Agent](#4.1), [PPO Agent](#4.2), and [Forward Agent](#4.3). For details about how agent actions are processed and converted to vehicle controls, see [Action Processing](#4.4).

## Agent Interface Overview

The CARLA integration defines a standardized interface that all agents must implement to participate in driving simulations. This interface abstracts the complexity of sensor data processing and vehicle control, allowing different agent implementations to focus on their specific decision-making logic rather than low-level CARLA communication details.

The base agent system establishes a clear separation between:
- **Agent Logic**: Decision-making algorithms (reinforcement learning, rule-based, etc.)
- **Environment Interface**: Standardized data formats and control mechanisms
- **CARLA Communication**: Low-level simulator interaction handled by the client layer

## Base Agent Class

The foundation of the agent system is the abstract `Agent` class, which defines the core interface that all agents must implement.

```mermaid
classDiagram
    class Agent {
        <<abstract>>
        +run_step(measurements, sensor_data, directions, target)
        +__metaclass__ : ABCMeta
    }
    
    class ForwardAgent {
        +run_step(measurements, sensor_data, directions, target)
    }
    
    class A2CCarla {
        +run_step(measurements, sensor_data, directions, target)
        +act()
        +get_value()
        +update()
    }
    
    class PPOCarla {
        +run_step(measurements, sensor_data, directions, target)
        +act()
        +get_value()
        +update()
    }
    
    Agent <|-- ForwardAgent
    Agent <|-- A2CCarla
    Agent <|-- PPOCarla
```

**Base Agent Class Structure**

The `Agent` class [client/build/lib/carla/agent/agent.py:14-24]() serves as an abstract base class with the following characteristics:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `__metaclass__` | Enforces abstract class behavior | Set to `abc.ABCMeta` |
| `run_step` | Core agent decision method | Abstract method requiring implementation |

**Sources:** [client/build/lib/carla/agent/agent.py:14-24]()

## Agent Execution Flow

The agent execution model follows a consistent pattern where the environment provides sensor data and context, and the agent responds with control commands.

```mermaid
sequenceDiagram
    participant ENV as "CARLA Environment"
    participant AGENT as "Agent Instance"
    participant CONTROL as "VehicleControl"
    
    ENV->>AGENT: "run_step(measurements, sensor_data, directions, target)"
    AGENT->>AGENT: "Process sensor data"
    AGENT->>AGENT: "Apply decision logic"
    AGENT->>CONTROL: "Create VehicleControl()"
    CONTROL->>AGENT: "Set throttle, steering, brake"
    AGENT->>ENV: "Return control object"
    ENV->>ENV: "Apply control to vehicle"
```

**Step-by-Step Execution Process**

1. **Input Reception**: Agent receives current state through `run_step` parameters
2. **Data Processing**: Agent interprets sensor data and measurements
3. **Decision Making**: Agent applies its specific logic (RL policy, rules, etc.)
4. **Control Generation**: Agent creates and configures `VehicleControl` object
5. **Command Return**: Agent returns control commands to environment

**Sources:** [client/build/lib/carla/agent/agent.py:18-24](), [client/build/lib/carla/agent/forward_agent.py:11-15]()

## Run Step Method Interface

The `run_step` method defines the core agent interface with specific parameter types and return expectations.

**Method Signature**
```python
def run_step(self, measurements, sensor_data, directions, target):
```

**Parameter Specifications**

| Parameter | Type | Description |
|-----------|------|-------------|
| `measurements` | Measurements object | Speed, location, collision status, and other vehicle telemetry |
| `sensor_data` | Sensor data dict | Camera images, LiDAR point clouds, and other sensor readings |
| `directions` | Navigation data | High-level navigation commands and waypoint information |
| `target` | Target specification | Destination coordinates and navigation objectives |

**Return Value**
- **Type**: `VehicleControl` object
- **Purpose**: Specifies throttle, steering, brake, and other vehicle control parameters
- **Usage**: Directly applied to the CARLA vehicle by the simulation environment

**Sources:** [client/build/lib/carla/agent/agent.py:18-24]()

## Simple Implementation Example

The `ForwardAgent` demonstrates the minimal implementation required to create a functional agent.

```mermaid
flowchart TD
    START["run_step() called"] --> CREATE["Create VehicleControl()"]
    CREATE --> SET["Set control.throttle = 0.9"]
    SET --> RETURN["Return control object"]
```

**ForwardAgent Implementation Analysis**

The `ForwardAgent` class [client/build/lib/carla/agent/forward_agent.py:6-15]() provides a reference implementation:

- **Inheritance**: Extends the base `Agent` class
- **Behavior**: Applies constant forward throttle without steering adjustments
- **Control Logic**: Sets `throttle = 0.9` and leaves other controls at default values
- **Use Case**: Serves as baseline for testing and comparison purposes

This simple implementation demonstrates that agents need only implement the `run_step` method to integrate with the CARLA environment, making the framework accessible for both simple rule-based agents and complex reinforcement learning systems.

**Sources:** [client/build/lib/carla/agent/forward_agent.py:6-15]()

## Integration with RL Framework

While the base agent classes are defined within the CARLA client library, the reinforcement learning agents extend this foundation with additional capabilities for training and policy evaluation.

**Extension Pattern for RL Agents**

The RL agents follow a consistent pattern when extending the base `Agent` class:
- Implement `run_step` to integrate with CARLA environment
- Add `act`, `get_value`, and `update` methods for RL-specific functionality
- Include policy networks and optimization components
- Handle action space conversion through the action processing system

This design allows the same agent implementations to work seamlessly in both training environments and benchmark evaluation scenarios.

**Sources:** [client/build/lib/carla/agent/agent.py:14-24](), [client/build/lib/carla/agent/forward_agent.py:6-15]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/driving_benchmark/__init__.py](client/build/lib/carla/driving_benchmark/__init__.py)

</details>



## Purpose and Scope

The Benchmarking System provides a standardized framework for evaluating reinforcement learning agent performance in autonomous driving scenarios within the CARLA simulator. This system defines experimental protocols, executes systematic testing across multiple scenarios, and collects comprehensive performance metrics.

The benchmarking system serves as the evaluation layer between trained agents and the CARLA simulation environment. For detailed information about specific agents being benchmarked, see [Reinforcement Learning Agents](#4). For CARLA integration details, see [CARLA Integration](#5). For configuration of benchmark experiments, see [Configuration Management](#7).

This document covers the high-level architecture and data flow of the benchmarking system. For implementation details of the benchmark execution engine, see [Benchmark Runner](#6.1). For specific experiment configurations, see [Experiment Suites](#6.2). For performance analysis methods, see [Performance Metrics](#6.3).

## System Architecture

The benchmarking system follows a modular architecture that separates experiment definition, execution, and analysis into distinct components.

### Core Components Overview

```mermaid
graph TB
    subgraph "Experiment Definition Layer"
        ES["ExperimentSuite<br/>(Abstract Base)"]
        BES["BasicExperimentSuite"]
        CORL["CoRL2017"]
        EXP["Experiment<br/>(Individual Task)"]
        CS["CarlaSettings<br/>(Environment Config)"]
    end
    
    subgraph "Execution Layer"
        DB["DrivingBenchmark<br/>(Main Runner)"]
        RDB["run_driving_benchmark<br/>(Entry Point)"]
        REC["Recording<br/>(Data Logger)"]
        PLAN["Planner<br/>(Navigation)"]
    end
    
    subgraph "Agent Integration"
        AGENT["Agent Interface<br/>(Under Test)"]
        CC["CarlaClient<br/>(Communication)"]
    end
    
    subgraph "Output Layer"
        METRICS["Performance Metrics"]
        CSV["CSV Reports<br/>(summary.csv, measurements.csv)"]
        LOGS["Execution Logs"]
    end
    
    ES --> BES
    ES --> CORL
    BES --> EXP
    CORL --> EXP
    EXP --> CS
    
    RDB --> DB
    DB --> ES
    DB --> REC
    DB --> PLAN
    DB --> AGENT
    DB --> CC
    
    REC --> CSV
    REC --> LOGS
    CSV --> METRICS
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1-2]()

### Benchmarking Data Flow

The benchmarking system orchestrates the execution of multiple driving scenarios and collects comprehensive performance data through a structured pipeline.

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant RDB as "run_driving_benchmark"
    participant DB as "DrivingBenchmark"
    participant ES as "ExperimentSuite"
    participant Agent as "Agent Under Test"
    participant Client as "CarlaClient"
    participant Server as "CARLA Server"
    participant Rec as "Recording"
    
    User->>RDB: "Execute benchmark"
    RDB->>DB: "Initialize with agent and suite"
    DB->>ES: "Get experiment list"
    ES->>DB: "Return experiments with settings"
    
    loop "For Each Experiment"
        DB->>Client: "Load experiment settings"
        Client->>Server: "Configure environment"
        Server->>Client: "Environment ready"
        
        loop "For Each Episode in Experiment"
            DB->>Server: "Start new episode"
            Server->>DB: "Episode initialized"
            
            loop "Episode Steps"
                Server->>Client: "Send sensor data + measurements"
                Client->>Agent: "Forward observations"
                Agent->>Client: "Return action"
                Client->>Server: "Send vehicle control"
                
                DB->>Rec: "Log step data"
            end
            
            DB->>Rec: "Log episode results"
        end
        
        DB->>Rec: "Log experiment summary"
    end
    
    DB->>Rec: "Generate final reports"
    Rec->>User: "CSV files and metrics"
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1]()

## Experiment Definition Framework

The benchmarking system uses a hierarchical structure to define test scenarios, allowing for systematic evaluation across different driving conditions and tasks.

### Experiment Hierarchy

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `ExperimentSuite` | Defines collection of related experiments | Abstract base class |
| `Experiment` | Individual driving task/scenario | Start/end positions, weather, traffic |
| `CarlaSettings` | Environment parameters | Weather, traffic density, sensor setup |

The system supports multiple experiment suite types:

- **BasicExperimentSuite**: Fundamental driving scenarios for initial agent evaluation
- **CoRL2017**: Standard benchmark suite from the Conference on Robot Learning 2017
- **Custom Suites**: User-defined experiment collections for specific research needs

## Data Collection and Recording

The `Recording` component captures comprehensive data during benchmark execution, enabling detailed performance analysis and reproducibility.

### Data Collection Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        SENS["Sensor Data<br/>(Cameras, LIDAR)"]
        MEAS["Measurements<br/>(Speed, Location, etc.)"]
        CTRL["Control Commands<br/>(Steering, Throttle, Brake)"]
        META["Episode Metadata<br/>(Weather, Traffic, Task)"]
    end
    
    subgraph "Recording System"
        REC["Recording<br/>(Data Logger)"]
        STEP["Step Recorder"]
        EP["Episode Recorder"]
        EXP["Experiment Recorder"]
    end
    
    subgraph "Output Files"
        SUMM["summary.csv<br/>(High-level Results)"]
        DETAIL["measurements.csv<br/>(Detailed Timesteps)"]
        LOG["benchmark.log<br/>(Execution Log)"]
    end
    
    SENS --> REC
    MEAS --> REC
    CTRL --> REC
    META --> REC
    
    REC --> STEP
    REC --> EP
    REC --> EXP
    
    STEP --> DETAIL
    EP --> SUMM
    EXP --> LOG
```

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:2]()

## Integration with Agent Framework

The benchmarking system provides a standardized interface for evaluating any agent that implements the base agent protocol, ensuring consistent evaluation methodology across different RL algorithms.

### Agent Integration Flow

```mermaid
graph LR
    subgraph "Agent Types"
        A2C["A2CCarla"]
        PPO["PPOCarla"]
        FWD["ForwardCarla"]
        CUSTOM["Custom Agent"]
    end
    
    subgraph "Benchmark Interface"
        AI["Agent Interface<br/>(run_step)"]
        DB["DrivingBenchmark"]
    end
    
    subgraph "Evaluation Pipeline"
        INIT["Initialize Agent"]
        EXEC["Execute Scenarios"]
        EVAL["Evaluate Performance"]
    end
    
    A2C --> AI
    PPO --> AI
    FWD --> AI
    CUSTOM --> AI
    
    AI --> DB
    
    DB --> INIT
    INIT --> EXEC
    EXEC --> EVAL
```

The benchmarking system abstracts away the differences between agent implementations, allowing fair comparison across:
- Different RL algorithms (A2C, PPO)
- Baseline approaches (Forward Agent)
- Custom research implementations

Sources: [client/build/lib/carla/driving_benchmark/__init__.py:1-2]()

## System Integration Points

The benchmarking system serves as a central coordination point between multiple subsystems:

- **Agent Framework**: Receives agents for evaluation through standardized interface
- **CARLA Client**: Manages simulation environment and episode execution
- **Configuration System**: Loads experiment definitions and environment settings
- **Logging Infrastructure**: Outputs structured performance data for analysis

This modular design enables researchers to evaluate new agents against established benchmarks while maintaining experimental rigor and reproducibility.

---

# Page: Benchmark Runner

# Benchmark Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/driving_benchmark/driving_benchmark.py](client/build/lib/carla/driving_benchmark/driving_benchmark.py)
- [client/build/lib/carla/driving_benchmark/experiment.py](client/build/lib/carla/driving_benchmark/experiment.py)

</details>



## Purpose and Scope

The Benchmark Runner is the core execution engine of the benchmarking system that orchestrates the evaluation of reinforcement learning agents in CARLA scenarios. It manages the complete lifecycle of benchmark experiments, from loading experiment configurations to collecting performance data and computing final metrics.

This document covers the `DrivingBenchmark` class and related infrastructure that controls experiment execution. For information about defining experiment configurations, see [Experiment Suites](#6.2). For details on how performance metrics are calculated from collected data, see [Performance Metrics](#6.3).

## Architecture Overview

The Benchmark Runner operates as a coordination layer between experiment definitions, agent implementations, and the CARLA simulator, managing the complete benchmark execution pipeline.

**Benchmark Runner System Architecture**

```mermaid
graph TB
    subgraph "Benchmark Control Layer"
        DB["DrivingBenchmark"]
        RDF["run_driving_benchmark()"]
    end
    
    subgraph "Data Management"
        REC["Recording"]
        MET["Metrics"]
        RP["results_printer"]
    end
    
    subgraph "Navigation & Planning"
        PL["Planner"]
        DIR["_get_directions()"]
        SP["_get_shortest_path()"]
    end
    
    subgraph "External Interfaces"
        AG["Agent"]
        ES["ExperimentSuite"]
        CC["CarlaClient"]
    end
    
    subgraph "Episode Management"
        RNE["_run_navigation_episode()"]
        BA["benchmark_agent()"]
    end
    
    RDF --> DB
    DB --> BA
    BA --> RNE
    BA --> REC
    BA --> MET
    BA --> ES
    
    RNE --> AG
    RNE --> CC
    RNE --> DIR
    RNE --> PL
    
    DB --> SP
    DB --> PL
    
    MET --> RP
    REC --> MET
```

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:1-318]()

## Core Components

### DrivingBenchmark Class

The `DrivingBenchmark` class serves as the primary controller for benchmark execution, managing experiment coordination and data collection.

**Key Attributes:**

| Attribute | Type | Purpose |
|-----------|------|---------|
| `_city_name` | str | CARLA town/city for experiments |
| `_base_name` | str | Base name for result files |
| `_distance_for_success` | float | Distance threshold for successful completion |
| `_recording` | Recording | Handles data logging and persistence |
| `_planner` | Planner | Provides navigation commands |

**Constructor Parameters:**

```python
DrivingBenchmark(
    city_name='Town01',
    name_to_save='Test',
    continue_experiment=False,
    save_images=False,
    distance_for_success=2.0
)
```

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:38-61]()

### Recording System

The `Recording` class manages experiment data persistence, checkpoint recovery, and optional image saving for episode analysis.

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:55-58]()

### Navigation Integration

The benchmark runner integrates with CARLA's planning system to provide navigation commands to agents during episode execution.

**Navigation Methods:**

- `_get_directions()` - Computes next navigation command for current position
- `_get_shortest_path()` - Calculates optimal path distance between waypoints

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:157-182]()

## Execution Flow

The benchmark execution follows a hierarchical structure: experiments contain poses, poses contain repetitions, resulting in individual episodes.

**Benchmark Execution Sequence**

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant RDB as "run_driving_benchmark()"
    participant DB as "DrivingBenchmark"
    participant REC as "Recording"
    participant Client as "CarlaClient"
    participant Agent as "Agent"
    participant Metrics as "Metrics"
    
    User->>RDB: "Call with agent, suite, config"
    RDB->>Client: "make_carla_client(host, port)"
    RDB->>DB: "DrivingBenchmark(city_name, log_name)"
    DB->>REC: "Recording(name_to_save)"
    
    RDB->>DB: "benchmark_agent(suite, agent, client)"
    DB->>Metrics: "Metrics(suite.metrics_parameters)"
    DB->>REC: "get_pose_and_experiment()"
    
    loop "For each experiment"
        DB->>Client: "load_settings(experiment.conditions)"
        DB->>REC: "log_start(experiment.task)"
        
        loop "For each pose"
            loop "For each repetition"
                DB->>Client: "start_episode(start_index)"
                DB->>DB: "_run_navigation_episode()"
                
                loop "Episode steps until timeout/success"
                    Client->>DB: "measurements, sensor_data"
                    DB->>Agent: "run_step(measurements, sensor_data, directions, target)"
                    Agent->>DB: "control"
                    DB->>Client: "send_control(control)"
                    DB->>REC: "save_images() [optional]"
                end
                
                DB->>REC: "write_summary_results()"
                DB->>REC: "write_measurements_results()"
            end
        end
    end
    
    DB->>REC: "log_end()"
    DB->>Metrics: "compute(recording.path)"
    Metrics->>DB: "benchmark_summary"
    RDB->>User: "Print results for train/test weathers"
```

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:63-149](), [client/build/lib/carla/driving_benchmark/driving_benchmark.py:266-318]()

## Episode Execution

### Navigation Episode Lifecycle

Individual episodes are executed through the `_run_navigation_episode()` method, which manages the agent-environment interaction loop.

**Episode Components:**

| Component | Purpose |
|-----------|---------|
| Initial timestamp | Episode start time for timeout calculation |
| Measurement vector | All sensor readings during episode |
| Control vector | All agent actions during episode |
| Success detection | Distance-based goal achievement |
| Timeout handling | Maximum episode duration enforcement |

**Episode Success Criteria:**

- **Success**: Distance to target < `_distance_for_success` (default 2.0 meters)
- **Failure**: Episode timeout reached before reaching target

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:184-263]()

### Agent Integration

During episode execution, agents receive:
- `measurements` - Current vehicle state and sensor data
- `sensor_data` - Camera and other sensor observations  
- `directions` - Navigation command from planner
- `target` - Goal position coordinates

Agents must return a `VehicleControl` object containing steering, throttle, and brake commands.

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:222-229]()

## Data Collection and Recording

### Summary Results

For each completed episode, the benchmark records high-level outcome data:

- Experiment metadata (task, pose, repetition)
- Initial and final distances
- Episode duration and timeout
- Success/failure result

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:132-134]()

### Detailed Measurements

Complete timestep-level data is captured including:
- Player measurements at each frame
- Control commands issued by agent
- Episode identifier for data correlation

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:137-138]()

## Integration Points

### CARLA Client Communication

The benchmark runner requires an active CARLA client connection and coordinates with the simulator through:

- **Episode Management**: Starting episodes at specified spawn points
- **Settings Loading**: Applying experiment conditions (weather, NPCs)
- **Data Exchange**: Reading measurements and sending control commands

For details on CARLA client implementation, see [Client Communication](#5.1).

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:94-105]()

### Experiment Suite Interface

The benchmark runner expects experiment suites to provide:
- `get_experiments()` - List of experiment configurations
- `get_number_of_poses_task()` - Pose count for checkpoint recovery
- `calculate_time_out()` - Episode timeout calculation
- `metrics_parameters` - Configuration for metric computation

For experiment suite specifications, see [Experiment Suites](#6.2).

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:83-84](), [client/build/lib/carla/driving_benchmark/driving_benchmark.py:92]()

### Error Handling and Recovery

The benchmark runner includes robust error handling for network connectivity issues:

**Connection Recovery Pattern:**

```mermaid
graph LR
    Start["run_driving_benchmark()"] --> Try["Try CARLA connection"]
    Try --> Success["Execute benchmark"]
    Try --> Error["TCPConnectionError"]
    Error --> Wait["time.sleep(1)"]
    Wait --> Try
    Success --> Results["Print results"]
    Results --> End["Complete"]
```

This retry mechanism ensures benchmark execution can recover from temporary CARLA server disconnections.

Sources: [client/build/lib/carla/driving_benchmark/driving_benchmark.py:274-318]()

---

# Page: Experiment Suites

# Experiment Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/driving_benchmark/experiment_suites/__init__.py](client/build/lib/carla/driving_benchmark/experiment_suites/__init__.py)
- [client/build/lib/carla/driving_benchmark/experiment_suites/basic_experiment_suite.py](client/build/lib/carla/driving_benchmark/experiment_suites/basic_experiment_suite.py)
- [client/build/lib/carla/driving_benchmark/experiment_suites/corl_2017.py](client/build/lib/carla/driving_benchmark/experiment_suites/corl_2017.py)
- [client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py](client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py)

</details>



This document covers the experiment suite system that defines standardized benchmarks for evaluating autonomous driving agents in CARLA. Experiment suites provide predefined test scenarios with specific environmental conditions, vehicle/pedestrian configurations, and evaluation tasks. For information about running these experiments, see [Benchmark Runner](#6.1). For details on performance evaluation, see [Performance Metrics](#6.3).

## Overview

The experiment suite system provides a framework for creating reproducible autonomous driving benchmarks. Each experiment suite defines a collection of driving tasks with varying difficulty levels, weather conditions, and environmental complexity. The system supports both simple baseline tests and complex research benchmarks like those used in academic publications.

**Architecture Overview**

```mermaid
classDiagram
    class ExperimentSuite {
        <<abstract>>
        +_city_name: str
        +_experiments: list
        +build_experiments() Experiment[]
        +get_experiments() Experiment[]
        +calculate_time_out(path_distance) float
        +get_number_of_poses_task() int
        +train_weathers* int[]
        +test_weathers* int[]
        +weathers int[]
        +dynamic_tasks int[]
        +metrics_parameters dict
    }

    class BasicExperimentSuite {
        +train_weathers: [1]
        +test_weathers: [1]
        +build_experiments() Experiment[]
    }

    class CoRL2017 {
        +train_weathers: [1,3,6,8]
        +test_weathers: [4,14]
        +build_experiments() Experiment[]
        +_poses_town01() list[][]
        +_poses_town02() list[][]
    }

    class Experiment {
        +conditions: CarlaSettings
        +poses: list[]
        +task: int
        +repetitions: int
        +set()
    }

    class CarlaSettings {
        +SendNonPlayerAgentsInfo: bool
        +NumberOfVehicles: int
        +NumberOfPedestrians: int
        +WeatherId: int
        +add_sensor(sensor)
    }

    ExperimentSuite <|-- BasicExperimentSuite
    ExperimentSuite <|-- CoRL2017
    ExperimentSuite --> Experiment
    Experiment --> CarlaSettings
```

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py:1-103](), [client/build/lib/carla/driving_benchmark/experiment_suites/basic_experiment_suite.py:17-84](), [client/build/lib/carla/driving_benchmark/experiment_suites/corl_2017.py:17-145]()

## Base ExperimentSuite Class

The `ExperimentSuite` abstract base class defines the common interface and functionality for all experiment suites. It provides methods for timeout calculation, experiment access, and metrics configuration.

### Core Properties

| Property | Description | Return Type |
|----------|-------------|-------------|
| `train_weathers` | Weather IDs used for training scenarios | `int[]` |
| `test_weathers` | Weather IDs used for testing scenarios | `int[]` |
| `weathers` | Combined set of all weather conditions | `set` |
| `dynamic_tasks` | Task IDs containing vehicles or pedestrians | `int[]` |
| `metrics_parameters` | Configuration for performance metrics | `dict` |

### Key Methods

- `build_experiments()` - Abstract method that concrete classes must implement to generate experiment objects
- `calculate_time_out(path_distance)` - Calculates episode timeout based on path distance using the formula from CoRL research
- `get_experiments()` - Returns the complete list of generated experiments
- `get_number_of_poses_task()` - Returns the number of start/end pose pairs per task

**Experiment Generation Process**

```mermaid
flowchart TD
    constructor["ExperimentSuite.__init__(city_name)"] --> store_city["Store city_name"]
    store_city --> call_build["Call build_experiments()"]
    call_build --> concrete_impl["Concrete Implementation"]
    
    concrete_impl --> weather_loop["For each weather condition"]
    weather_loop --> task_loop["For each task (0-3)"]
    task_loop --> create_settings["Create CarlaSettings"]
    create_settings --> add_camera["Add Camera sensor"]
    add_camera --> set_conditions["Set vehicles/pedestrians/weather"]
    set_conditions --> create_experiment["Create Experiment object"]
    create_experiment --> add_to_list["Add to experiments list"]
    add_to_list --> task_loop
    
    task_loop --> weather_loop
    weather_loop --> return_experiments["Return experiments list"]
```

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py:5-11](), [client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py:84-91]()

## BasicExperimentSuite

The `BasicExperimentSuite` provides a minimal benchmark configuration suitable for basic testing and development. It uses only clear weather conditions and includes four progressive difficulty tasks.

### Configuration

- **Training Weather**: Clear noon (`WeatherId=1`)
- **Testing Weather**: Clear noon (`WeatherId=1`)
- **Tasks**: 4 difficulty levels (straight driving, empty navigation, crowded navigation with vehicles, crowded navigation with pedestrians)

### Task Structure

| Task | Description | Vehicles | Pedestrians | Town01 Poses | Town02 Poses |
|------|-------------|----------|-------------|--------------|--------------|
| 0 | Straight driving | 0 | 0 | `[[7, 3]]` | `[[4, 2]]` |
| 1 | Empty navigation | 0 | 0 | `[[138, 17]]` | `[[37, 76]]` |
| 2 | Navigation with traffic | 0 | 0 | `[[140, 134]]` | `[[19, 66]]` |
| 3 | Complex navigation | 20/15 | 50 | `[[140, 134]]` | `[[19, 66]]` |

### Camera Configuration

All experiments use a single RGB camera with the following specifications:
- **FOV**: 100 degrees
- **Resolution**: 800x600 pixels  
- **Position**: (2.0, 0.0, 1.4) meters relative to vehicle
- **Rotation**: (-15.0, 0, 0) degrees (pitched down)

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/basic_experiment_suite.py:17-84]()

## CoRL2017 ExperimentSuite

The `CoRL2017` suite implements the benchmark used in the "End-to-end Driving via Conditional Imitation Learning" research paper. It provides a comprehensive evaluation across multiple weather conditions and complex driving scenarios.

### Weather Conditions

- **Training Weathers**: `[1, 3, 6, 8]` (Clear noon, After rain, Heavy rain, Clear sunset)
- **Testing Weathers**: `[4, 14]` (Cloudy noon, Soft rain sunset)

### Task Categories

The suite defines four task types with 25 episodes each:

1. **Straight Driving** (Task 0): Simple forward navigation
2. **One Turn** (Task 1): Navigation requiring a single turn
3. **Navigation** (Task 2): Complex multi-turn navigation  
4. **Dynamic Navigation** (Task 3): Navigation with 20/15 vehicles and 50 pedestrians

### Town-Specific Pose Sets

The suite includes pre-defined start/end position pairs for both Town01 and Town02:

**Pose Generation Example for Town01**

```mermaid
graph TD
    poses_town01["_poses_town01()"] --> straight["_poses_straight()"]
    poses_town01 --> one_curve["_poses_one_curve()"]
    poses_town01 --> navigation["_poses_navigation()"]
    
    straight --> straight_poses["25 pose pairs<br/>e.g. [36,40], [39,35], [110,114]"]
    one_curve --> curve_poses["25 pose pairs<br/>e.g. [138,17], [47,16], [26,9]"]  
    navigation --> nav_poses["25 pose pairs<br/>e.g. [105,29], [27,130], [102,87]"]
    
    straight_poses --> task0["Task 0: 0 vehicles, 0 pedestrians"]
    curve_poses --> task1["Task 1: 0 vehicles, 0 pedestrians"]
    nav_poses --> task2["Task 2: 0 vehicles, 0 pedestrians"]
    nav_poses --> task3["Task 3: 20 vehicles, 50 pedestrians"]
```

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/corl_2017.py:17-145](), [client/build/lib/carla/driving_benchmark/experiment_suites/corl_2017.py:27-87]()

## Metrics Configuration

Both experiment suites inherit default metrics parameters from the base class that define thresholds and detection parameters for various driving infractions:

### Infraction Detection Parameters

| Metric | Frames Skip | Frames Recount | Threshold |
|--------|-------------|----------------|-----------|
| `intersection_offroad` | 10 | 20 | 0.3 |
| `intersection_otherlane` | 10 | 20 | 0.4 |
| `collision_other` | 10 | 20 | 400 |
| `collision_vehicles` | 10 | 30 | 400 |
| `collision_pedestrians` | 5 | 100 | 300 |

These parameters control how infractions are detected and counted during benchmark evaluation, including grace periods and sensitivity thresholds.

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/experiment_suite.py:47-76]()

## Integration with Benchmarking System

Experiment suites are instantiated by the benchmarking system and provide the complete set of test scenarios for agent evaluation. The benchmark runner iterates through each experiment, configures the CARLA environment according to the experiment's `CarlaSettings`, and evaluates the agent's performance.

**Suite Registration and Usage**

```mermaid
graph LR
    init["__init__.py"] --> import_basic["from .basic_experiment_suite import BasicExperimentSuite"]
    init --> import_corl["from .corl_2017 import CoRL2017"]
    
    benchmark_runner["DrivingBenchmark"] --> instantiate["suite = CoRL2017('Town01')"]
    instantiate --> get_experiments["experiments = suite.get_experiments()"]
    get_experiments --> iterate["for exp in experiments:"]
    iterate --> configure["Configure CARLA with exp.conditions"]
    configure --> run_episode["Run agent on exp.poses"]
```

Sources: [client/build/lib/carla/driving_benchmark/experiment_suites/__init__.py:1-3]()

---

# Page: Performance Metrics

# Performance Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/build/lib/carla/driving_benchmark/metrics.py](client/build/lib/carla/driving_benchmark/metrics.py)

</details>



This document explains how performance metrics are calculated from benchmark results in the CARLA RL framework. The metrics system processes raw measurement data collected during driving episodes and computes standardized performance indicators for evaluating agent behavior.

For information about running benchmarks and collecting the raw data, see [Benchmark Runner](#6.1). For details on experiment configuration, see [Experiment Suites](#6.2).

## Overview

The performance metrics system transforms raw driving measurements into meaningful performance indicators. The `Metrics` class processes CSV files containing episode data and computes standardized metrics across different weather conditions and experiment tasks.

### Metrics Calculation Flow

```mermaid
graph TD
    subgraph "Input Data"
        SC["summary.csv"]
        MC["measurements.csv"]
        PARAMS["Parameters Dict"]
        DT["Dynamic Tasks List"]
    end
    
    subgraph "Metrics Class"
        METRICS["Metrics"]
        INIT["__init__(parameters, dynamic_tasks)"]
        COMPUTE["compute(path)"]
    end
    
    subgraph "Processing Methods"
        DIVIDE["_divide_by_episodes()"]
        COLLISIONS["_get_collisions()"]
        DISTANCE["_get_distance_traveled()"]
        OFFROAD["_get_out_of_road_lane()"]
    end
    
    subgraph "Output"
        DICT["Metrics Dictionary"]
        COMPLETION["episodes_completion"]
        SAFETY["collision_*"]
        EFFICIENCY["average_speed, driven_kilometers"]
        COMPLIANCE["intersection_*"]
    end
    
    SC --> COMPUTE
    MC --> COMPUTE
    PARAMS --> INIT
    DT --> INIT
    
    INIT --> METRICS
    COMPUTE --> DIVIDE
    COMPUTE --> COLLISIONS
    COMPUTE --> DISTANCE
    COMPUTE --> OFFROAD
    
    DIVIDE --> DICT
    COLLISIONS --> SAFETY
    DISTANCE --> EFFICIENCY
    OFFROAD --> COMPLIANCE
    COMPLETION --> DICT
    
    METRICS --> COMPUTE
```

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:16-335]()

## Performance Metric Categories

The metrics system calculates four main categories of performance indicators:

### Safety Metrics

| Metric | Description | Dynamic Tasks Only |
|--------|-------------|-------------------|
| `collision_vehicles` | Vehicle collision count above threshold | Yes |
| `collision_pedestrians` | Pedestrian collision count above threshold | Yes |
| `collision_other` | General object collision count above threshold | Yes |

### Compliance Metrics

| Metric | Description | All Tasks |
|--------|-------------|-----------|
| `intersection_offroad` | Times agent goes off-road above threshold | Yes |
| `intersection_otherlane` | Times agent enters wrong lane above threshold | Yes |

### Efficiency Metrics

| Metric | Description | All Tasks |
|--------|-------------|-----------|
| `average_speed` | Average speed in km/h | Yes |
| `driven_kilometers` | Total distance traveled in km | Yes |

### Task Completion Metrics

| Metric | Description | All Tasks |
|--------|-------------|-----------|
| `episodes_completion` | Completion percentage per episode | Yes |
| `episodes_fully_completed` | Binary completion status per episode | Yes |

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:245-260]()

## Data Processing Architecture

### Episode Segmentation Process

```mermaid
graph TD
    subgraph "Raw Measurements Matrix"
        MM["measurements_matrix"]
        HEADER["header_metrics"]
    end
    
    subgraph "_divide_by_episodes() Method"
        PREV["prev_start, prev_end, prev_exp_id"]
        CURRENT["current_start, current_end, current_exp_id"]
        COMPARE["Compare positions and exp_id"]
        SEGMENT["Create episode segments"]
    end
    
    subgraph "Episode-wise Processing"
        EP1["Episode 1 Matrix"]
        EP2["Episode 2 Matrix"]
        EPN["Episode N Matrix"]
    end
    
    subgraph "Metric Calculation"
        DIST["_get_distance_traveled()"]
        COLL["_get_collisions()"]
        ROAD["_get_out_of_road_lane()"]
    end
    
    MM --> PREV
    MM --> CURRENT
    PREV --> COMPARE
    CURRENT --> COMPARE
    COMPARE --> SEGMENT
    
    SEGMENT --> EP1
    SEGMENT --> EP2
    SEGMENT --> EPN
    
    EP1 --> DIST
    EP1 --> COLL
    EP1 --> ROAD
    
    EP2 --> DIST
    EP2 --> COLL
    EP2 --> ROAD
```

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:33-74]()

## Metric Calculation Algorithms

### Collision Detection

The collision detection algorithm uses a threshold-based approach with frame skipping to avoid double-counting:

```mermaid
graph TD
    subgraph "Collision Detection Logic"
        START["Start at frame i=1"]
        CHECK["Check collision difference over frames_skip"]
        THRESHOLD["Difference > threshold?"]
        COUNT["Increment collision count"]
        SKIP["Skip frames_recount frames"]
        NEXT["Move to next frame"]
    end
    
    START --> CHECK
    CHECK --> THRESHOLD
    THRESHOLD -->|Yes| COUNT
    THRESHOLD -->|No| NEXT
    COUNT --> SKIP
    SKIP --> CHECK
    NEXT --> CHECK
```

The algorithm processes three collision types:
- **collision_other**: General object collisions [client/build/lib/carla/driving_benchmark/metrics.py:89-98]()
- **collision_vehicles**: Vehicle-specific collisions [client/build/lib/carla/driving_benchmark/metrics.py:100-110]()
- **collision_pedestrians**: Pedestrian-specific collisions [client/build/lib/carla/driving_benchmark/metrics.py:114-122]()

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:76-124]()

### Distance Calculation

Distance traveled is computed using the straight-line distance formula between consecutive position measurements:

```python
sldist = lambda c1, c2: math.sqrt((c2[0] - c1[0]) ** 2 + (c2[1] - c1[1]) ** 2)
```

The `_get_distance_traveled()` method accumulates distances between consecutive `(pos_x, pos_y)` coordinates and converts from meters to kilometers by dividing by 1000.

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:12](), [client/build/lib/carla/driving_benchmark/metrics.py:126-153]()

### Lane/Road Violation Detection

Similar to collision detection, lane and road violations use threshold-based detection:

- **intersection_offroad**: Detects when vehicle area outside road exceeds threshold
- **intersection_otherlane**: Detects when vehicle area in wrong lane exceeds threshold

Both metrics use the same frame skipping logic as collision detection to prevent duplicate counting.

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:155-191]()

## Metrics Dictionary Structure

The `compute()` method returns a nested dictionary organized by metric type, weather condition, and task:

```python
metrics_dictionary = {
    'metric_name': {
        weather_id: [
            task_0_values,
            task_1_values,
            ...
        ]
    }
}
```

### Metric Value Types

| Metric Category | Value Type | Example |
|----------------|------------|---------|
| Completion metrics | List of floats (0.0-1.0) | `[0.85, 0.92, 0.78]` |
| Collision metrics | List of integers | `[0, 1, 0, 2]` |
| Efficiency metrics | Single float per episode | `45.2` (km/h) |
| Compliance metrics | List of integers | `[1, 0, 3]` |

### Dynamic vs Static Tasks

The metrics system distinguishes between dynamic and static tasks:

- **Dynamic tasks**: Include collision metrics for pedestrians and vehicles
- **Static tasks**: Set collision metrics to 0 since no dynamic objects are present

This distinction is controlled by the `dynamic_tasks` parameter passed to the `Metrics` constructor.

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:314-333]()

## Configuration Parameters

The metrics calculation behavior is controlled by parameters defining thresholds and frame handling:

```python
# Example parameter structure
parameters = {
    'collision_vehicles': {
        'threshold': 400,
        'frames_skip': 10,
        'frames_recount': 20
    },
    'intersection_offroad': {
        'threshold': 0.3,
        'frames_skip': 10, 
        'frames_recount': 20
    }
    # ... other metric parameters
}
```

These parameters control:
- **threshold**: Minimum impact/area for counting violations
- **frames_skip**: Lookback window for detecting changes
- **frames_recount**: Forward skip to avoid double-counting

Sources: [client/build/lib/carla/driving_benchmark/metrics.py:23-31](), [client/build/lib/carla/driving_benchmark/metrics.py:91-97]()

---

# Page: Configuration Management

# Configuration Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/arguments.py](client/arguments.py)

</details>



## Purpose and Scope

This document covers the configuration management system in the CARLA RL framework, which provides a two-tier approach for configuring experiments, training parameters, and algorithm settings. The system separates model-specific configuration (handled through YAML files) from execution-specific parameters (handled through command-line arguments).

For information about setting up the development environment and Docker configuration, see [Development Environment](#8). For details about specific agent configurations, see [Reinforcement Learning Agents](#4).

## Configuration System Overview

The CARLA RL framework uses a dual configuration approach that separates concerns between reproducible model parameters and runtime execution settings.

### Configuration Architecture

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI["Command Line Arguments<br/>arguments.py"]
        YAML["YAML Config Files<br/>client/config/*.yaml"]
    end
    
    subgraph "Configuration Processing"
        PARSER["argparse.ArgumentParser<br/>get_args()"]
        LOADER["YAML Loader<br/>train.py"]
    end
    
    subgraph "Application Components"
        TRAIN["train.py<br/>Main Training Script"]
        AGENT["RL Agents<br/>A2C, PPO, etc."]
        BENCH["Benchmarking<br/>DrivingBenchmark"]
    end
    
    CLI --> PARSER
    YAML --> LOADER
    PARSER --> TRAIN
    LOADER --> TRAIN
    TRAIN --> AGENT
    TRAIN --> BENCH
    
    PARSER -.->|"Execution Parameters<br/>Intervals, Ports, Paths"| TRAIN
    LOADER -.->|"Model Parameters<br/>Hyperparameters, Architecture"| AGENT
```

**Configuration Separation Principle**

The system follows a clear separation of concerns:

| Configuration Type | Source | Purpose | Examples |
|-------------------|--------|---------|----------|
| **Model Configuration** | YAML files | Reproducible algorithm parameters | Learning rate, network architecture, optimizer settings |
| **Execution Configuration** | Command-line arguments | Runtime and infrastructure settings | Log intervals, save paths, port numbers |

Sources: [README.md:37-38](), [client/arguments.py:1-27]()

## Command-Line Arguments

The `arguments.py` module defines all command-line parameters that control training execution and infrastructure settings.

### Argument Categories

```mermaid
graph LR
    subgraph "Command Line Arguments"
        EXP["--experiment-name<br/>Experiment Identifier"]
        CONFIG["--config<br/>YAML File Path"]
        
        subgraph "Infrastructure"
            PORT["--starting-port<br/>CARLA Server Port"]
            CUDA["--no-cuda<br/>GPU Disable Flag"]
        end
        
        subgraph "Intervals"
            LOG["--log-interval<br/>Logging Frequency"]
            VIDEO["--video-interval<br/>Video Creation"]
            SAVE["--save-interval<br/>Checkpoint Saving"]
            EVAL["--eval-interval<br/>Evaluation Runs"]
        end
        
        subgraph "Persistence"
            SAVEDIR["--save-dir<br/>Output Directory"]
            RESUME["--resume-training<br/>Checkpoint Resume"]
        end
    end
    
    CONFIG -.->|"Points to"| YAML["YAML Config Files"]
```

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--experiment-name` | string | `'debug'` | Unique identifier for the experiment |
| `--config` | string | `None` | Path to YAML configuration file |
| `--starting-port` | int | `2000` | Starting port for CARLA server connection |
| `--save-dir` | string | `'./outputs'` | Directory for models, logs, and videos |

### Interval Controls

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--log-interval` | int | `10` | Updates between log entries |
| `--video-interval` | int | `100` | Episodes between video recordings |
| `--save-interval` | int | `1000` | Updates between model checkpoints |
| `--eval-interval` | int | `None` | Updates between evaluation runs |

### Hardware and Persistence

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--no-cuda` | flag | `False` | Disable CUDA training |
| `--resume-training` | string | `None` | Path to checkpoint for resuming |

Sources: [client/arguments.py:5-26]()

## YAML Configuration Files

YAML configuration files contain all model-specific and algorithm-specific parameters required to reproduce experimental results.

### Configuration File Structure

The framework includes several predefined configuration files in the `client/config/` directory:

```mermaid
graph TB
    subgraph "Configuration Hierarchy"
        BASE["base.yaml<br/>Common Parameters"]
        
        subgraph "Algorithm Configs"
            A2C["a2c.yaml<br/>Advantage Actor-Critic"]
            ACKTR["acktr.yaml<br/>Actor-Critic with Kronecker-Factored Trust Region"]
            PPO["ppo.yaml<br/>Proximal Policy Optimization"]
            HER["her.yaml<br/>Hindsight Experience Replay"]
        end
    end
    
    BASE -.->|"Extends/Inherits"| A2C
    BASE -.->|"Extends/Inherits"| ACKTR
    BASE -.->|"Extends/Inherits"| PPO
    BASE -.->|"Extends/Inherits"| HER
```

### Configuration Categories

YAML files typically contain the following parameter categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| **Agent Configuration** | RL algorithm settings | Learning rate, discount factor, entropy coefficient |
| **Network Architecture** | Neural network structure | Hidden layers, activation functions, layer sizes |
| **Training Parameters** | Training procedure settings | Batch size, number of steps, rollout length |
| **Environment Settings** | CARLA-specific parameters | Action space, observation preprocessing, reward shaping |

### Example Usage Patterns

```bash
# Train with A2C configuration
python client/train.py --config client/config/a2c.yaml

# Train with PPO configuration and custom experiment name
python client/train.py --config client/config/ppo.yaml --experiment-name ppo_town01_experiment

# Resume training from checkpoint
python client/train.py --config client/config/a2c.yaml --resume-training ./outputs/model_checkpoint.pt
```

Sources: [README.md:35](), [README.md:46-60]()

## Hyperparameter Tuning

The framework provides tools for systematic hyperparameter exploration through parallel testing.

### Hyperparameter Testing Pipeline

```mermaid
sequenceDiagram
    participant User as "User"
    participant Script as "test_hyperparameters_parallel.py"
    participant Config as "Base Config YAML"
    participant Train as "train.py Instances"
    participant Results as "Results Collection"
    
    User->>Script: "Execute with parameter ranges"
    Script->>Config: "Load base configuration"
    Script->>Script: "Generate parameter combinations"
    
    loop "For each parameter combination"
        Script->>Train: "Launch training with modified config"
        Train->>Results: "Write metrics and logs"
    end
    
    Script->>Results: "Aggregate and compare results"
    Script->>User: "Report best configurations"
```

### Hyperparameter Override System

The hyperparameter tuning script allows overriding specific parameters from the base configuration:

| Override Type | Mechanism | Use Case |
|---------------|-----------|----------|
| **Learning Rate** | Command-line parameter | Test different optimization speeds |
| **Network Architecture** | Config modification | Experiment with model complexity |
| **Training Length** | Parameter substitution | Compare convergence rates |
| **Environment Settings** | Config override | Test robustness across scenarios |

Sources: [README.md:41-42]()

## Configuration Integration

### Training Script Integration

```mermaid
graph TB
    subgraph "train.py Initialization"
        START["Script Start"]
        ARGS["Parse Arguments<br/>get_args()"]
        YAML_LOAD["Load YAML Config<br/>config file"]
        MERGE["Merge Configurations"]
        
        subgraph "Component Initialization"
            AGENT_INIT["Initialize Agent<br/>with config parameters"]
            ENV_INIT["Setup CARLA Environment<br/>with execution parameters"]
            LOG_INIT["Setup Logging<br/>with interval settings"]
        end
    end
    
    START --> ARGS
    ARGS --> YAML_LOAD
    YAML_LOAD --> MERGE
    MERGE --> AGENT_INIT
    MERGE --> ENV_INIT
    MERGE --> LOG_INIT
    
    ARGS -.->|"--config path"| YAML_LOAD
    ARGS -.->|"Execution settings"| ENV_INIT
    ARGS -.->|"Logging intervals"| LOG_INIT
    YAML_LOAD -.->|"Model parameters"| AGENT_INIT
```

### Configuration Validation

The system performs automatic validation and setup:

| Validation | Location | Purpose |
|------------|----------|---------|
| **CUDA Availability** | `arguments.py:25` | Automatically detect and configure GPU usage |
| **Config File Existence** | `train.py` loading | Verify YAML file accessibility |
| **Port Availability** | CARLA client connection | Ensure server communication |
| **Directory Creation** | Output path setup | Create necessary directories for results |

Sources: [client/arguments.py:25]()

## Best Practices

### Configuration Management Guidelines

| Practice | Rationale | Implementation |
|----------|-----------|----------------|
| **Separate Model from Execution** | Ensure reproducibility | Use YAML for model params, CLI args for execution |
| **Version Control Configs** | Track experimental changes | Commit YAML files with descriptive names |
| **Document Parameter Changes** | Maintain experiment history | Use meaningful experiment names and comments |
| **Validate Configurations** | Prevent runtime errors | Test configs with short runs before full training |

### Recommended Workflow

1. **Start with Base Configuration**: Copy `base.yaml` for new experiments
2. **Modify Algorithm Parameters**: Adjust learning rates, network architecture in YAML
3. **Set Execution Parameters**: Use command-line args for logging, saving intervals
4. **Test Configuration**: Run short experiments to validate setup
5. **Run Full Training**: Execute with validated configuration
6. **Document Results**: Save configurations with experimental results

Sources: [README.md:37-42]()

---

# Page: Development Environment

# Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/.pep8](client/.pep8)
- [client/.pylintrc](client/.pylintrc)
- [client/Dockerfile](client/Dockerfile)

</details>



This document covers the development environment setup for the CARLA RL repository, including Docker configuration, code quality tools, and development workflow. This page focuses on the infrastructure and tooling needed to develop and maintain the codebase. For information about configuring experiments and training parameters, see [Configuration Management](#7).

## Docker Development Environment

The repository uses Docker containers to provide a consistent development environment across different systems. The main development container is defined for the client-side components.

### Client Container Configuration

The client development environment is containerized using a PyTorch-based image with additional development tools:

```mermaid
graph TB
    subgraph "Base Image"
        PYTORCH["anibali/pytorch<br/>Base Container"]
    end
    
    subgraph "Development Tools"
        VIM["vim<br/>Text Editor"]
        FFMPEG["ffmpeg<br/>Video Processing"]
    end
    
    subgraph "Python Environment"
        REQ["requirements.txt<br/>Dependencies"]
        PIP["pip install<br/>Package Manager"]
    end
    
    subgraph "Runtime"
        BASH["/bin/bash<br/>Interactive Terminal"]
        APP["/app<br/>Working Directory"]
    end
    
    PYTORCH --> VIM
    PYTORCH --> FFMPEG
    PYTORCH --> REQ
    REQ --> PIP
    PIP --> BASH
    BASH --> APP
```

The Dockerfile configuration includes:
- Base PyTorch environment with CUDA support
- Development tools (`vim` for editing, `ffmpeg` for video processing)
- Python dependencies installed from `requirements.txt`
- Interactive bash terminal for development

Sources: [client/Dockerfile:1-16]()

### Container Build Process

The container build follows a layered approach optimized for caching:

| Layer | Purpose | Files |
|-------|---------|-------|
| Base | PyTorch environment | `anibali/pytorch` |
| System | Development tools | `vim`, `ffmpeg` |
| Python | Dependencies | `requirements.txt` |
| Runtime | Interactive shell | `/bin/bash` |

The build process separates dependency installation from application code to leverage Docker layer caching effectively.

Sources: [client/Dockerfile:10-12]()

## Code Quality Configuration

The repository implements code quality standards using industry-standard Python tools with custom configurations tailored for the CARLA RL codebase.

### PEP8 Style Configuration

The PEP8 configuration defines coding style standards:

```mermaid
graph LR
    subgraph "Style Rules"
        PEP8[".pep8<br/>Configuration"]
        MAXLINE["max-line-length: 120<br/>Line Length Limit"]
    end
    
    subgraph "Enforcement"
        TOOLS["Code Quality Tools<br/>Automated Checking"]
        REVIEW["Code Review<br/>Manual Validation"]
    end
    
    PEP8 --> MAXLINE
    MAXLINE --> TOOLS
    MAXLINE --> REVIEW
```

Key configuration:
- Maximum line length set to 120 characters (extended from standard 79)
- This accommodates longer expressions common in machine learning code

Sources: [client/.pep8:1-3]()

### Pylint Configuration

The pylint configuration manages static analysis rules and exceptions:

```mermaid
graph TB
    subgraph "Pylint Configuration"
        PYLINTRC[".pylintrc<br/>Main Config"]
        TYPECHECK["[TYPECHECK]<br/>Section"]
    end
    
    subgraph "Ignored Components"
        PROTOBUF["carla_server_pb2.py<br/>Generated Protocol Buffers"]
        MODULES["ignored-modules<br/>External Dependencies"]
        CLASSES["ignored-classes<br/>External Classes"]
    end
    
    subgraph "External Dependencies"
        CONFIGPARSER["ConfigParser<br/>Python Standard Library"]
        NUMPY["numpy, numpy.random<br/>Scientific Computing"]
        PYGAME["pygame<br/>Game Development"]
        SHUTIL["shutil<br/>File Operations"]
    end
    
    subgraph "CARLA Classes"
        SOCKET["_socketobject<br/>Network Communication"]
        EPISODE["EpisodeReady<br/>Protocol Message"]
        SCENE["SceneDescription<br/>Protocol Message"]
        SENSOR["Sensor<br/>CARLA Component"]
    end
    
    PYLINTRC --> TYPECHECK
    TYPECHECK --> PROTOBUF
    TYPECHECK --> MODULES
    TYPECHECK --> CLASSES
    
    MODULES --> CONFIGPARSER
    MODULES --> NUMPY
    MODULES --> PYGAME
    MODULES --> SHUTIL
    
    CLASSES --> SOCKET
    CLASSES --> EPISODE
    CLASSES --> SCENE
    CLASSES --> SENSOR
```

Configuration details:
- **Ignored Files**: `carla_server_pb2.py` (auto-generated Protocol Buffer code)
- **Ignored Modules**: External dependencies that may not follow Python conventions
- **Ignored Classes**: CARLA-specific and external classes that trigger false positives

Sources: [client/.pylintrc:1-5]()

## Development Workflow Integration

The development environment integrates multiple tools to support the CARLA RL development workflow:

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Docker as "Docker Container"
    participant PyLint as "PyLint Checker"
    participant PEP8 as "PEP8 Checker"
    participant Code as "Source Code"
    
    Dev->>Docker: docker build
    Docker->>Docker: Install dependencies
    Docker->>Dev: Ready for development
    
    Dev->>Code: Write/modify code
    Dev->>PEP8: Check style compliance
    PEP8->>Dev: Style feedback
    
    Dev->>PyLint: Run static analysis
    PyLint->>Dev: Quality feedback
    
    Dev->>Docker: Test in container
    Docker->>Dev: Execution results
    
    Note over Dev,Code: Iterative development cycle
```

### Quality Assurance Pipeline

The code quality pipeline ensures consistent standards:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| PEP8 | Style checking | Line length: 120 chars |
| PyLint | Static analysis | Ignores external deps |
| Docker | Environment consistency | PyTorch + dev tools |

Sources: [client/.pep8:1-3](), [client/.pylintrc:1-5](), [client/Dockerfile:1-16]()

## File Organization

The development environment files are organized in the client directory structure:

```mermaid
graph TD
    subgraph "client/"
        DOCKERFILE["Dockerfile<br/>Container Definition"]
        PYLINTRC[".pylintrc<br/>Static Analysis Config"]
        PEP8[".pep8<br/>Style Config"]
        REQUIREMENTS["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Development Process"
        BUILD["docker build<br/>Container Creation"]
        LINT["pylint check<br/>Code Analysis"]
        STYLE["pep8 check<br/>Style Validation"]
    end
    
    DOCKERFILE --> BUILD
    PYLINTRC --> LINT
    PEP8 --> STYLE
    REQUIREMENTS --> BUILD
```

This organization keeps all development configuration files co-located with the client code, making environment setup straightforward and maintainable.

Sources: [client/.pep8:1-3](), [client/.pylintrc:1-5](), [client/Dockerfile:1-16]()