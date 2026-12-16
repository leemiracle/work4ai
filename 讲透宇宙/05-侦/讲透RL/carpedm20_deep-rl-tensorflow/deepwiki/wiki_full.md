# Page: Deep Reinforcement Learning Framework Overview

# Deep Reinforcement Learning Framework Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



## Purpose and Scope

This document provides an overview of the `deep-rl-tensorflow` repository, a TensorFlow-based framework for deep reinforcement learning research and experimentation. The framework implements several foundational deep Q-learning algorithms including DQN, Double DQN, and Dueling networks, with support for both Atari game environments and simpler discrete environments.

The framework is designed as a modular system where agents, environments, and neural networks can be configured through command-line flags to create different algorithm variants. For detailed information about specific components, see [Core Architecture](#3), [Deep Q-Network Implementation](#4), and [Network Architectures](#5).

Sources: [README.md:1-13](), [main.py:1-11]()

## System Architecture Overview

The framework follows a configuration-driven architecture where the main entry point orchestrates the creation and coordination of core components based on user-specified flags.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Configuration Layer"
        MainPy["main.py"]
        Flags["tf.app.flags"]
    end
    
    subgraph "Core Components"
        Agent["DeepQ Agent"]
        Environment["Environment"]
        PredNetwork["Prediction Network"]
        TargetNetwork["Target Network"]
        Statistics["Statistic"]
    end
    
    subgraph "Network Implementations"
        CNN["CNN"]
        MLPSmall["MLPSmall"]
    end
    
    subgraph "Environment Types"
        ToyEnvironment["ToyEnvironment"]
        AtariEnvironment["AtariEnvironment"]
    end
    
    MainPy --> Agent
    MainPy --> Environment
    MainPy --> PredNetwork
    MainPy --> TargetNetwork
    MainPy --> Statistics
    Flags --> MainPy
    
    PredNetwork --> CNN
    PredNetwork --> MLPSmall
    TargetNetwork --> CNN
    TargetNetwork --> MLPSmall
    
    Environment --> ToyEnvironment
    Environment --> AtariEnvironment
    
    Agent --> PredNetwork
    Agent --> TargetNetwork
    Agent --> Environment
    Agent --> Statistics
```

Sources: [main.py:86-176]()

### Training Pipeline Flow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Session as "tf.Session"
    participant Env as "Environment"
    participant DeepQ as "DeepQ"
    participant PredNet as "pred_network"
    participant TargetNet as "target_network"
    participant Stat as "Statistic"
    
    Main->>Session: "Create TensorFlow session"
    Main->>Env: "Create environment (Toy/Atari)"
    Main->>PredNet: "Create trainable network"
    Main->>TargetNet: "Create target network"
    Main->>Stat: "Create statistics tracker"
    Main->>DeepQ: "Create agent with components"
    
    alt "Training Mode (is_train=True)"
        Main->>DeepQ: "train(t_train_max)"
        DeepQ->>Env: "Interact and collect experiences"
        DeepQ->>PredNet: "Update via gradient descent"
        DeepQ->>TargetNet: "Periodic weight copying"
        DeepQ->>Stat: "Log metrics and save checkpoints"
    else "Evaluation Mode"
        Main->>DeepQ: "play(ep_end)"
        DeepQ->>PredNet: "Greedy action selection"
        DeepQ->>Env: "Execute actions"
        DeepQ->>Stat: "Track performance"
    end
```

Sources: [main.py:173-176](), [main.py:125-171]()

## Supported Algorithm Variants

The framework supports multiple deep Q-learning algorithm variants through configuration flags:

| Algorithm | Configuration | Description |
|-----------|---------------|-------------|
| **DQN (NIPS)** | `--network_header_type=nips` | Original DQN architecture from [1] |
| **DQN (Nature)** | `--network_header_type=nature` | Nature DQN architecture from [2] |
| **Double DQN** | `--double_q=True` | Double Q-learning variant from [3] |
| **Dueling DQN** | `--network_output_type=dueling` | Dueling network architecture from [4] |
| **MLP Debugging** | `--network_header_type=mlp` | Simple MLP for toy environments |

### Algorithm Configuration Matrix

```mermaid
graph TD
    subgraph "Configuration Flags"
        NetType["network_header_type"]
        OutType["network_output_type"] 
        DoubleQ["double_q"]
        EnvName["env_name"]
    end
    
    subgraph "Network Headers"
        NIPS["nips: Lighter CNN"]
        Nature["nature: Deeper CNN"]
        MLP["mlp: Multi-Layer Perceptron"]
    end
    
    subgraph "Output Types"
        Normal["normal: Standard Q-values"]
        Dueling["dueling: Value + Advantage"]
    end
    
    subgraph "Algorithm Variants"
        StandardDQN["Standard DQN"]
        DoubleDQN["Double DQN"] 
    end
    
    subgraph "Target Environments"
        Atari["Atari Games (CNN required)"]
        Toy["Toy Environments (MLP suitable)"]
    end
    
    NetType --> NIPS
    NetType --> Nature
    NetType --> MLP
    
    OutType --> Normal
    OutType --> Dueling
    
    DoubleQ --> StandardDQN
    DoubleQ --> DoubleDQN
    
    EnvName --> Atari
    EnvName --> Toy
```

Sources: [main.py:14-19](), [README.md:35-56]()

## Core Component Responsibilities

### Agent System
The `DeepQ` class serves as the central coordinator, implementing the Q-learning algorithm with experience replay and target network updates. It manages the interaction between the neural networks and environment during both training and evaluation phases.

### Environment Abstraction  
The framework supports two environment types through a common interface:
- `ToyEnvironment`: Discrete state spaces for debugging and simple tasks
- `AtariEnvironment`: Visual environments with preprocessing for Atari games

### Neural Network Architecture
Networks are implemented with a dual-network pattern:
- **Prediction Network**: Trainable network updated via gradient descent
- **Target Network**: Frozen copy updated periodically for stable training

Network implementations include `CNN` for visual inputs and `MLPSmall` for discrete inputs, both supporting normal and dueling output architectures.

### Statistics and Monitoring
The `Statistic` class handles performance tracking, model checkpointing, and integration with TensorFlow's monitoring systems.

Sources: [main.py:86-90](), [main.py:126-149](), [main.py:150-168](), [main.py:170-171]()

## Configuration System

The framework uses TensorFlow's `tf.app.flags` system for configuration management. Key configuration categories include:

| Category | Key Flags | Purpose |
|----------|-----------|---------|
| **Algorithm** | `agent_type`, `double_q`, `network_header_type`, `network_output_type` | Algorithm variant selection |
| **Environment** | `env_name`, `observation_dims`, `history_length`, `n_action_repeat` | Environment configuration |
| **Training** | `batch_size`, `learning_rate`, `discount_r`, `ep_start`, `ep_end` | Training hyperparameters |
| **System** | `use_gpu`, `data_format`, `random_seed`, `display` | System and debugging options |

The configuration system includes automatic scaling for large numbers through the `scale` parameter and environment-specific parameter adjustment.

Sources: [main.py:12-75](), [main.py:104-116]()

## Framework Extensions

The repository indicates ongoing development of additional algorithms:
- Prioritized Experience Replay [5]
- Bootstrapped DQN [6] 
- Asynchronous Methods (A3C) [7]
- Continuous Control methods [8]

These extensions follow the same modular architecture pattern, allowing for easy integration of new agent types while reusing the existing environment and network infrastructure.

Sources: [README.md:9-12]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [test.sh](test.sh)

</details>



This document provides a comprehensive guide to setting up and running the deep-rl-tensorflow framework. It covers installation requirements, command-line usage, configuration options, and basic execution examples to get you started with training and evaluating deep reinforcement learning agents.

For detailed information about the underlying architecture and components, see [Core Architecture](#3). For configuration reference documentation, see [Configuration Reference](#9).

## Prerequisites and Installation

The framework requires Python 2.7 and several key dependencies. The core requirements include TensorFlow 0.12.0, OpenAI Gym for environments, and supporting libraries for numerical computation and visualization.

### Required Dependencies

| Package | Purpose | Installation |
|---------|---------|-------------|
| TensorFlow 0.12.0 | Deep learning framework | Follow official TensorFlow installation guide |
| OpenAI Gym | Reinforcement learning environments | `pip install -U 'gym[all]'` |
| tqdm | Progress bars | `pip install tqdm` |
| OpenCV2/Scipy | Image processing | `pip install scipy` |

Install all prerequisites with the following command:

```bash
pip install -U 'gym[all]' tqdm scipy
```

**Note**: The `gym[all]` installation includes dependencies for `doom-py` which may require additional system-level packages on some platforms.

Sources: [README.md:15-33]()

## Command-Line Interface

The framework uses TensorFlow's flag system for configuration management. All execution happens through `main.py` with extensive command-line arguments that control every aspect of training and evaluation.

### Main Execution Flow

```mermaid
graph TD
    CLI["Command Line Arguments"] --> TFFlags["tf.app.flags system"]
    TFFlags --> MainFunc["main() function"]
    MainFunc --> EnvCreation["Environment Creation"]
    MainFunc --> NetworkCreation["Network Creation"] 
    MainFunc --> AgentCreation["Agent Creation"]
    AgentCreation --> TrainMode{"is_train flag"}
    TrainMode -->|True| Training["agent.train()"]
    TrainMode -->|False| Evaluation["agent.play()"]
    
    EnvCreation --> ToyEnv["ToyEnvironment"]
    EnvCreation --> AtariEnv["AtariEnvironment"]
    
    NetworkCreation --> CNN["CNN networks"]
    NetworkCreation --> MLPSmall["MLPSmall networks"]
    
    AgentCreation --> DeepQ["DeepQ agent"]
```

Sources: [main.py:100-179]()

### Core Configuration Categories

The configuration system divides parameters into logical groups:

| Category | Key Flags | Purpose |
|----------|-----------|---------|
| **Agent** | `agent_type`, `double_q` | Algorithm selection and variants |
| **Network** | `network_header_type`, `network_output_type` | Neural network architecture |  
| **Environment** | `env_name`, `observation_dims` | Environment configuration |
| **Training** | `is_train`, `batch_size`, `learning_rate` | Training hyperparameters |
| **Debug** | `display`, `log_level`, `random_seed` | Development and debugging |

Sources: [main.py:12-75]()

## Configuration System Architecture

The framework uses a sophisticated configuration system that dynamically selects components based on flag values. Understanding this system is crucial for effective usage.

### Component Selection Logic

```mermaid
graph TD
    Flags["tf.app.flags.FLAGS"] --> AgentSelect{"agent_type"}
    Flags --> EnvSelect{"env_name contains"}
    Flags --> NetworkSelect{"network_header_type"}
    
    AgentSelect -->|"DQN"| DeepQAgent["DeepQ agent class"]
    
    EnvSelect -->|"Corridor, FrozenLake"| ToyEnv["ToyEnvironment"]
    EnvSelect -->|"other names"| AtariEnv["AtariEnvironment"]
    
    NetworkSelect -->|"nature, nips"| CNNNet["CNN network"]
    NetworkSelect -->|"mlp"| MLPNet["MLPSmall network"]
    
    DeepQAgent --> TrainAgent["TrainAgent variable"]
    ToyEnv --> EnvInstance["env instance"]
    AtariEnv --> EnvInstance
    CNNNet --> PredNetwork["pred_network"]
    CNNNet --> TargetNetwork["target_network"] 
    MLPNet --> PredNetwork
    MLPNet --> TargetNetwork
```

Sources: [main.py:86-90](), [main.py:126-168]()

## Basic Usage Examples

### Standard DQN Training

Train a basic DQN agent on Breakout using the NIPS architecture without GPU:

```bash
python main.py --network_header_type=nips --env_name=Breakout-v0 --use_gpu=False
```

This command configures:
- `network_header_type=nips`: Uses the lighter CNN architecture from the original NIPS paper
- `env_name=Breakout-v0`: Selects Atari Breakout environment
- `use_gpu=False`: Forces CPU-only execution

### Nature DQN Training

Train with the deeper Nature DQN architecture:

```bash
python main.py --network_header_type=nature --env_name=Breakout-v0
```

The Nature architecture provides better performance but requires more computational resources.

### Double DQN Training

Enable Double Q-learning to reduce overestimation bias:

```bash
python main.py --double_q=True --env_name=Breakout-v0
```

### Dueling Architecture with Double Q-learning

Combine multiple improvements for state-of-the-art performance:

```bash
python main.py --double_q=True --network_output_type=dueling --env_name=Breakout-v0
```

Sources: [README.md:35-49]()

## Debugging with Simple Environments

For development and debugging, use the MLP network with corridor environments. These simpler setups train faster and are easier to analyze.

### Basic MLP Training

```bash
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[16]' --env_name=CorridorSmall-v5 \
  --t_learn_start=0.1 --learning_rate_decay_step=0.1 \
  --history_length=1 --n_action_repeat=1 --t_ep_end=10 \
  --display=True --learning_rate=0.025 --learning_rate_minimum=0.0025
```

### All Variants Testing

The test script demonstrates all major algorithm combinations:

```bash
# Standard DQN
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Dueling DQN  
python main.py --network_header_type=mlp --network_output_type=dueling \
  --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Double DQN
python main.py --network_header_type=mlp --network_output_type=normal \
  --double_q=True --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False

# Dueling Double DQN
python main.py --network_header_type=mlp --network_output_type=dueling \
  --double_q=True --observation_dims='[64]' --env_name=FrozenLake8x8-v0 --use_gpu=False
```

Sources: [README.md:51-56](), [test.sh:1-13]()

## Understanding Training vs Evaluation

The framework supports both training and evaluation modes controlled by the `is_train` flag.

### Training Mode (Default)

When `is_train=True` (default), the agent executes the full training loop:
- Epsilon-greedy exploration with decaying epsilon
- Experience replay buffer collection  
- Neural network parameter updates
- Periodic target network synchronization
- Model checkpointing and statistics logging

### Evaluation Mode

When `is_train=False`, the agent runs in evaluation mode:
- Uses learned policy without exploration (epsilon = `ep_end`)
- No parameter updates or learning
- Focuses on performance measurement

```bash
# Training (default)
python main.py --env_name=Breakout-v0

# Evaluation only
python main.py --env_name=Breakout-v0 --is_train=False
```

Sources: [main.py:173-176]()

## Scaling and Performance Configuration

The framework includes a scaling system for large numbers and GPU configuration options.

### Scale Factor System

Many timing-related parameters are multiplied by the `scale` factor (default: 10000) to allow convenient specification of large numbers:

- `memory_size=100` becomes `1,000,000` after scaling
- `t_train_max=5000` becomes `50,000,000` training steps
- `t_target_q_update_freq=1` becomes `10,000` steps between target updates

### GPU Configuration

```bash
# Force GPU usage with NCHW data format
python main.py --use_gpu=True --env_name=Breakout-v0

# Force CPU usage with NHWC data format  
python main.py --use_gpu=False --env_name=Breakout-v0
```

The `use_gpu` flag automatically configures:
- Data format: `NCHW` for GPU, `NHWC` for CPU
- TensorFlow session configuration
- Memory growth settings

Sources: [main.py:46-53](), [main.py:104-111](), [main.py:121-123]()

## Next Steps

Once you have the framework running successfully:

1. **Understand the Architecture**: Review [Core Architecture](#3) for detailed component explanations
2. **Explore Environments**: See [Environment Types](#6) for supported environment configurations  
3. **Customize Networks**: Learn about [Network Architectures](#5) for different neural network options
4. **Monitor Training**: Check [Monitoring and Statistics](#7) for tracking training progress
5. **Advanced Configuration**: Reference [Configuration Reference](#9) for all available options

The framework provides extensive logging and visualization capabilities to help you understand training dynamics and performance characteristics.

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agent.py](agents/agent.py)
- [environments/environment.py](environments/environment.py)
- [main.py](main.py)
- [networks/network.py](networks/network.py)

</details>



This document explains the high-level architecture of the deep-rl-tensorflow framework and how the main components work together during the training loop. It covers the orchestration layer, component initialization, and the core interaction patterns between agents, environments, and neural networks.

For detailed implementation of specific components, see [Agent System](#3.1), [Environment Abstraction](#3.2), [Neural Network Architecture](#3.3), and [Training Infrastructure](#3.4).

## System Overview

The framework follows a modular architecture with clear separation between the orchestration layer, RL components, and supporting systems. The main entry point coordinates all components through a configuration-driven approach.

### High-Level Component Structure

```mermaid
graph TB
    subgraph "Orchestration Layer"
        MainPy["main.py"]
        Config["tf.app.flags configuration"]
    end
    
    subgraph "Core RL Components"
        Agent["Agent (base class)"]
        DeepQAgent["DeepQ (concrete agent)"]
        Environment["Environment (base class)"]
        Network["Network (base class)"]
    end
    
    subgraph "Concrete Implementations"
        ToyEnv["ToyEnvironment"]
        AtariEnv["AtariEnvironment"]
        CNN["CNN"]
        MLPSmall["MLPSmall"]
    end
    
    subgraph "Supporting Systems"
        Statistic["Statistic"]
        History["History"]
        Experience["Experience"]
    end
    
    MainPy --> Config
    MainPy --> Agent
    MainPy --> Environment
    MainPy --> Network
    MainPy --> Statistic
    
    Agent <|-- DeepQAgent
    Environment <|-- ToyEnv
    Environment <|-- AtariEnv
    Network <|-- CNN
    Network <|-- MLPSmall
    
    DeepQAgent --> History
    DeepQAgent --> Experience
    DeepQAgent --> Network
```

Sources: [main.py:1-179](), [agents/agent.py:17-60](), [environments/environment.py:19-48](), [networks/network.py:5-11]()

### Key Architectural Principles

| Principle | Implementation | Purpose |
|-----------|----------------|---------|
| **Dual Network Architecture** | `pred_network` and `target_network` instances | Stabilizes Q-learning by using separate target network |
| **Environment Abstraction** | `Environment` base class with `ToyEnvironment` and `AtariEnvironment` | Supports different observation spaces and preprocessing |
| **Configuration-Driven** | `tf.app.flags` with 50+ parameters | Enables experimentation without code changes |
| **Modular Components** | Separate classes for agents, networks, environments | Allows independent testing and extension |

Sources: [main.py:135-171](), [main.py:12-74]()

## Core Training Loop

The training process follows a structured initialization phase followed by an iterative training loop that coordinates all components.

### System Initialization Flow

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant TFSession as "tf.Session"
    participant EnvFactory as "Environment Factory"
    participant NetFactory as "Network Factory"
    participant AgentFactory as "Agent Factory"
    
    Main->>TFSession: "Create session with config"
    Main->>EnvFactory: "Create environment based on env_name"
    EnvFactory-->>Main: "ToyEnvironment or AtariEnvironment"
    
    Main->>NetFactory: "Create pred_network (trainable=True)"
    NetFactory-->>Main: "CNN or MLPSmall instance"
    
    Main->>NetFactory: "Create target_network (trainable=False)"
    NetFactory-->>Main: "CNN or MLPSmall instance"
    
    Main->>Main: "Create Statistic instance"
    Main->>AgentFactory: "Create DeepQ agent with all components"
    AgentFactory-->>Main: "Configured DeepQ agent"
    
    alt "conf.is_train == True"
        Main->>AgentFactory: "agent.train(conf.t_train_max)"
    else "conf.is_train == False"
        Main->>AgentFactory: "agent.play(conf.ep_end)"
    end
```

Sources: [main.py:125-177]()

### Training Loop Execution

```mermaid
graph TD
    Start["Agent.train() called"] --> Init["Initialize variables and load model"]
    Init --> NewGame["Start new game episode"]
    NewGame --> HistoryFill["Fill history buffer"]
    HistoryFill --> TrainStep["Training step (t)"]
    
    TrainStep --> Predict["agent.predict(history, epsilon)"]
    Predict --> EnvStep["env.step(action)"]
    EnvStep --> Observe["agent.observe(obs, reward, action, terminal)"]
    
    Observe --> UpdateCheck{{"t % t_train_freq == 0"}}
    UpdateCheck -->|Yes| MinibatchTrain["Train on minibatch"]
    UpdateCheck -->|No| TargetCheck
    MinibatchTrain --> TargetCheck{{"t % t_target_q_update_freq == 0"}}
    
    TargetCheck -->|Yes| UpdateTarget["Copy pred_network → target_network"]
    TargetCheck -->|No| TerminalCheck
    UpdateTarget --> TerminalCheck{"terminal == True"}
    
    TerminalCheck -->|Yes| NewGame
    TerminalCheck -->|No| MaxCheck{{"t < t_train_max"}}
    MaxCheck -->|Yes| TrainStep
    MaxCheck -->|No| End["Training complete"]
```

Sources: [agents/agent.py:61-93]()

## Component Interactions

The framework uses a hub-and-spoke architecture where the `Agent` class coordinates interactions between all other components.

### Agent-Centric Interaction Pattern

```mermaid
graph TB
    subgraph "Agent Hub"
        DeepQAgent["DeepQ Agent"]
    end
    
    subgraph "Neural Networks"
        PredNet["pred_network (trainable)"]
        TargetNet["target_network (frozen)"]
    end
    
    subgraph "Environment Interface"
        Env["Environment instance"]
        EnvActions["action_size, step(), new_game()"]
    end
    
    subgraph "Memory Systems"
        HistoryBuffer["History (observation stacking)"]
        ExperienceReplay["Experience (replay buffer)"]
    end
    
    subgraph "Monitoring"
        Stats["Statistic (logging, checkpoints)"]
    end
    
    DeepQAgent --> PredNet
    DeepQAgent --> TargetNet
    DeepQAgent --> Env
    DeepQAgent --> HistoryBuffer
    DeepQAgent --> ExperienceReplay
    DeepQAgent --> Stats
    
    PredNet -.->|"Periodic copy"| TargetNet
    Env --> EnvActions
    
    DeepQAgent -.->|"predict()"| PredNet
    DeepQAgent -.->|"calc_max_outputs()"| TargetNet
    DeepQAgent -.->|"step(action)"| Env
    DeepQAgent -.->|"add(), get()"| HistoryBuffer
    DeepQAgent -.->|"add(), sample()"| ExperienceReplay
    DeepQAgent -.->|"on_step()"| Stats
```

Sources: [agents/agent.py:44-54](), [agents/agent.py:145-150]()

## Configuration-Driven Architecture

The system supports multiple algorithmic variants through configuration flags, enabling experimentation without code modification.

### Configuration Decision Tree

```mermaid
graph TD
    ConfigStart["main.py flag parsing"] --> EnvChoice{"env_name contains 'Corridor' or 'FrozenLake'"}
    
    EnvChoice -->|Yes| ToyEnvPath["ToyEnvironment"]
    EnvChoice -->|No| AtariEnvPath["AtariEnvironment"]
    
    ToyEnvPath --> NetChoice{"network_header_type"}
    AtariEnvPath --> NetChoice
    
    NetChoice -->|"'mlp'"| MLPPath["MLPSmall network"]
    NetChoice -->|"'nature' or 'nips'"| CNNPath["CNN network"]
    
    MLPPath --> OutputChoice{"network_output_type"}
    CNNPath --> OutputChoice
    
    OutputChoice -->|"'normal'"| NormalOutput["Standard Q-values"]
    OutputChoice -->|"'dueling'"| DuelingOutput["Dueling architecture"]
    
    NormalOutput --> AgentCreation["Create DeepQ agent"]
    DuelingOutput --> AgentCreation
    
    AgentCreation --> TrainingMode{"is_train flag"}
    TrainingMode -->|True| TrainPath["agent.train()"]
    TrainingMode -->|False| PlayPath["agent.play()"]
```

Sources: [main.py:126-176](), [main.py:86-90]()

### Key Configuration Categories

| Category | Flags | Purpose |
|----------|-------|---------|
| **Algorithm Variants** | `double_q`, `network_output_type` | Controls DQN extensions (Double DQN, Dueling) |
| **Network Architecture** | `network_header_type` | Selects between CNN variants or MLP |
| **Environment Setup** | `env_name`, `observation_dims`, `history_length` | Configures environment and preprocessing |
| **Training Parameters** | `batch_size`, `learning_rate`, `discount_r` | Controls learning hyperparameters |
| **Timing Configuration** | `t_train_freq`, `t_target_q_update_freq`, `t_train_max` | Schedules training operations |

Sources: [main.py:14-63](), [main.py:104-106]()

The architecture's flexibility allows researchers to experiment with different combinations of these components while maintaining a consistent interface and training loop structure.

---

# Page: Agent System

# Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agent.py](agents/agent.py)
- [agents/deep_q.py](agents/deep_q.py)

</details>



## Purpose and Scope

The Agent System forms the core orchestration layer of the deep reinforcement learning framework, managing the interaction between neural networks and environments during training and evaluation. This document covers the base `Agent` class and its primary implementation `DeepQ`, explaining how agents coordinate the predict-act-observe cycle that drives reinforcement learning.

For details about specific network architectures used by agents, see [Neural Network Architecture](#3.3). For environment implementations that agents interact with, see [Environment Abstraction](#3.2). For the complete DQN implementation details, see [Deep Q-Network Implementation](#4).

## Agent Architecture Overview

The agent system uses a class hierarchy where the base `Agent` class provides common functionality and specific algorithms like `DeepQ` extend it with their own learning mechanisms.

**Agent Class Hierarchy**
```mermaid
graph TD
    Agent["Agent<br/>(agents/agent.py)"] --> DeepQ["DeepQ<br/>(agents/deep_q.py)"]
    Agent --> Other["Other Agents<br/>(SARSA, Async, N-Step)"]
    
    subgraph "Core Components"
        PredNet["pred_network<br/>(Trainable Network)"]
        TargetNet["target_network<br/>(Copy of Prediction Network)"]
        Env["env<br/>(Environment Instance)"]
        History["history<br/>(State History Buffer)"]
        Experience["experience<br/>(Experience Replay Buffer)"]
        Stats["stat<br/>(Statistics Tracker)"]
    end
    
    Agent --> PredNet
    Agent --> TargetNet
    Agent --> Env
    Agent --> History
    Agent --> Experience
    Agent --> Stats
```

Sources: [agents/agent.py:17-60](), [agents/deep_q.py:11-13]()

## Base Agent Class

The `Agent` class in [agents/agent.py]() provides the foundational structure for all reinforcement learning agents. It handles configuration, component initialization, and defines the core training and evaluation interfaces.

### Initialization and Configuration

The `Agent` constructor accepts six key parameters that define the agent's operational context:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sess` | TensorFlow Session | Executes computational graph operations |
| `pred_network` | Network | Trainable network for action prediction |
| `env` | Environment | Interaction environment (Atari, Toy, etc.) |
| `stat` | Statistics | Tracks metrics and handles model persistence |
| `conf` | Configuration | Contains all hyperparameters and settings |
| `target_network` | Network | Fixed network for stable Q-learning targets |

**Agent Configuration Parameters**
```mermaid
graph LR
    subgraph "Exploration Parameters"
        ep_start["ep_start<br/>(Initial ε)"]
        ep_end["ep_end<br/>(Final ε)"]
        t_ep_end["t_ep_end<br/>(ε Decay Steps)"]
    end
    
    subgraph "Training Schedule"
        t_learn_start["t_learn_start<br/>(Start Learning Step)"]
        t_train_freq["t_train_freq<br/>(Training Frequency)"]
        t_target_q_update_freq["t_target_q_update_freq<br/>(Target Network Update)"]
    end
    
    subgraph "Learning Parameters"
        discount_r["discount_r<br/>(Discount Factor γ)"]
        learning_rate["learning_rate<br/>(Initial LR)"]
        max_grad_norm["max_grad_norm<br/>(Gradient Clipping)"]
    end
    
    Agent --> ep_start
    Agent --> ep_end
    Agent --> t_ep_end
    Agent --> t_learn_start
    Agent --> t_train_freq
    Agent --> t_target_q_update_freq
    Agent --> discount_r
    Agent --> learning_rate
    Agent --> max_grad_norm
```

Sources: [agents/agent.py:22-43]()

### Core Agent Methods

The base `Agent` class defines three primary methods that form the agent's operational interface:

**Training Method (`train`)**
The `train` method implements the main training loop, executing for a specified number of timesteps:

1. Initializes TensorFlow variables and loads existing models
2. Copies prediction network weights to target network
3. Starts new game episode and fills history buffer
4. Executes predict-act-observe cycle with epsilon-greedy exploration
5. Logs performance metrics and handles episode termination

**Evaluation Method (`play`)**
The `play` method runs the agent in evaluation mode without learning:

1. Loads trained model weights
2. Executes episodes with minimal exploration (test epsilon)
3. Tracks best performance across episodes
4. Optionally records gameplay for analysis

**Action Prediction (`predict`)**
The epsilon-greedy action selection balances exploration and exploitation:

```python
if random.random() < ep:
    action = random.randrange(self.env.action_size)  # Explore
else:
    action = self.pred_network.calc_actions([s_t])[0]  # Exploit
```

Sources: [agents/agent.py:61-93](), [agents/agent.py:94-144](), [agents/agent.py:145-150]()

## DeepQ Agent Implementation

The `DeepQ` class extends `Agent` to implement Deep Q-Network learning with support for Double DQN and experience replay. It adds the TensorFlow computation graph for Q-learning updates.

### TensorFlow Computation Graph

The `DeepQ` constructor builds the optimization graph:

**Loss Computation Flow**
```mermaid
graph TD
    targets["targets<br/>(Target Q-values)"] --> delta["delta<br/>(TD Error)"]
    actions["actions<br/>(Action Indices)"] --> one_hot["actions_one_hot<br/>(One-hot Encoding)"]
    
    pred_outputs["pred_network.outputs<br/>(Q-values for all actions)"] --> pred_q["pred_q<br/>(Q-value for taken action)"]
    one_hot --> pred_q
    
    pred_q --> delta
    delta --> clipped_error["clipped_error<br/>(Huber Loss)"]
    clipped_error --> loss["loss<br/>(Mean Loss)"]
    
    loss --> optimizer["RMSPropOptimizer<br/>(Learning Rate Schedule)"]
    optimizer --> optim["optim<br/>(Gradient Update Op)"]
```

Sources: [agents/deep_q.py:16-49]()

### Experience Replay and Q-Learning Updates

The `observe` method handles experience storage and triggers learning updates:

1. **Experience Storage**: Adds `(state, action, reward, next_state, terminal)` tuples to replay buffer
2. **Training Frequency**: Performs Q-learning updates every `t_train_freq` steps after `t_learn_start`
3. **Target Network Updates**: Copies prediction network weights to target network periodically

The `q_learning_minibatch` method implements the core Q-learning algorithm with support for Double DQN:

**Standard DQN Update**:
```
target_q_t = reward + γ * max(target_network(s_t+1)) * (1 - terminal)
```

**Double DQN Update**:
```
pred_action = argmax(pred_network(s_t+1))
target_q_t = reward + γ * target_network(s_t+1)[pred_action] * (1 - terminal)
```

Sources: [agents/deep_q.py:50-93]()

## Training and Evaluation Flow

The agent system orchestrates the complete reinforcement learning process through well-defined interaction patterns.

**Agent Training Loop**
```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Agent as "DeepQ Agent"
    participant PredNet as "pred_network"
    participant TargetNet as "target_network"
    participant Env as "Environment"
    participant History as "History Buffer"
    participant Experience as "Experience Replay"
    participant Stats as "Statistics"
    
    Main->>Agent: "train(t_max)"
    Agent->>Agent: "Initialize variables"
    Agent->>Stats: "load_model()"
    Agent->>TargetNet: "run_copy()"
    Agent->>Env: "new_game()"
    
    loop "Training Steps (t < t_max)"
        Agent->>History: "get()"
        Agent->>Agent: "predict(state, epsilon)"
        
        alt "Exploration (random < ε)"
            Agent->>Agent: "random_action()"
        else "Exploitation"
            Agent->>PredNet: "calc_actions([state])"
        end
        
        Agent->>Env: "step(action)"
        Env-->>Agent: "observation, reward, terminal"
        
        Agent->>History: "add(observation)"
        Agent->>Experience: "add(observation, reward, action, terminal)"
        
        alt "t > t_learn_start AND t % t_train_freq == 0"
            Agent->>Experience: "sample()"
            Agent->>TargetNet: "calc_max_outputs(s_t+1)"
            Agent->>Agent: "compute target_q_t"
            Agent->>PredNet: "train(targets, actions, states)"
        end
        
        alt "t % t_target_q_update_freq == freq-1"
            Agent->>TargetNet: "run_copy()"
        end
        
        Agent->>Stats: "on_step(metrics)"
        
        alt "terminal"
            Agent->>Env: "new_game()"
        end
    end
```

Sources: [agents/agent.py:61-93](), [agents/deep_q.py:50-93]()

## Agent-Environment-Network Interactions

The agent serves as the central coordinator between the neural network components and the environment, managing data flow and learning updates.

**Component Integration Architecture**
```mermaid
graph TB
    subgraph "Agent Core"
        Agent["DeepQ Agent<br/>(agents/deep_q.py)"]
        predict["predict()<br/>(ε-greedy selection)"]
        observe["observe()<br/>(experience storage)"]
        q_learning["q_learning_minibatch()<br/>(network updates)"]
    end
    
    subgraph "Neural Networks"
        PredNet["pred_network<br/>(trainable=True)"]
        TargetNet["target_network<br/>(trainable=False)"]
    end
    
    subgraph "Environment Interface"
        Env["env<br/>(AtariEnvironment/ToyEnvironment)"]
        new_game["new_game()<br/>(episode initialization)"]
        step["step(action)<br/>(environment transition)"]
    end
    
    subgraph "Data Management"
        History["History<br/>(state stacking)"]
        Experience["Experience<br/>(replay buffer)"]
    end
    
    subgraph "External Systems"
        Stats["Statistics<br/>(metrics & persistence)"]
        Config["Configuration<br/>(hyperparameters)"]
    end
    
    Agent --> predict
    Agent --> observe
    Agent --> q_learning
    
    predict --> PredNet
    q_learning --> PredNet
    q_learning --> TargetNet
    
    predict --> Env
    observe --> Env
    Agent --> new_game
    Agent --> step
    
    observe --> History
    observe --> Experience
    q_learning --> Experience
    
    Agent --> Stats
    Config --> Agent
```

Sources: [agents/agent.py:17-60](), [agents/deep_q.py:11-49]()

---

# Page: Environment Abstraction

# Environment Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/corridor.py](environments/corridor.py)
- [environments/environment.py](environments/environment.py)

</details>



This document covers the environment abstraction layer that provides a standardized interface between reinforcement learning agents and simulation environments. The system wraps OpenAI Gym environments with preprocessing capabilities and supports both visual (Atari) and discrete (toy) environments.

For neural network architectures that process environment observations, see [Neural Network Architecture](#3.3). For agent implementations that interact with these environments, see [Agent System](#3.1).

## Base Environment Architecture

The environment system is built around a base `Environment` class that provides a common interface for all environment types. This abstraction handles OpenAI Gym integration, action repetition, observation preprocessing, and display functionality.

### Environment Class Interface

```mermaid
classDiagram
    class Environment {
        +gym.Env env
        +int n_action_repeat
        +int max_random_start
        +int action_size
        +bool display
        +str data_format
        +tuple observation_dims
        +bool use_cumulated_reward
        +__init__(env_name, n_action_repeat, max_random_start, observation_dims, data_format, display, use_cumulated_reward)
        +new_game() tuple
        +new_random_game() tuple
        +step(action, is_training) tuple
        +preprocess()* abstract
    }
    
    class ToyEnvironment {
        +preprocess(obs) ndarray
    }
    
    class AtariEnvironment {
        +int lives
        +new_game(from_random_game) tuple
        +new_random_game() tuple
        +step(action, is_training) tuple
        +preprocess(raw_screen, terminal) ndarray
    }
    
    class CorridorEnv {
        +ndarray desc
        +int nrow
        +int ncol
        +spaces.Discrete action_space
        +spaces.Discrete observation_space
        +get_action_meanings() list
    }
    
    Environment <|-- ToyEnvironment
    Environment <|-- AtariEnvironment
    discrete.DiscreteEnv <|-- CorridorEnv
```

The base `Environment` class [environments/environment.py:19-48]() initializes with a Gym environment and configuration parameters. It provides standard methods for episode management and action execution, while delegating observation preprocessing to concrete implementations.

**Sources:** [environments/environment.py:19-48]()

### Environment Lifecycle

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Gym as "gym.Env"
    participant Preprocess as "preprocess()"
    
    Agent->>Env: "new_game() or new_random_game()"
    Env->>Gym: "reset()"
    Gym-->>Env: "raw_observation"
    Env->>Preprocess: "preprocess(raw_observation)"
    Preprocess-->>Env: "processed_observation"
    Env-->>Agent: "(observation, reward, terminal)"
    
    loop Training/Evaluation Loop
        Agent->>Env: "step(action, is_training)"
        loop Action Repeat (n_action_repeat times)
            Env->>Gym: "step(action)"
            Gym-->>Env: "(observation, reward, terminal, info)"
            Note over Env: "Accumulate rewards if configured"
            break when terminal
        end
        Env->>Preprocess: "preprocess(final_observation)"
        Preprocess-->>Env: "processed_observation"
        Env-->>Agent: "(observation, total_reward, terminal, info)"
    end
```

**Sources:** [environments/environment.py:36-45]()

## Environment Implementations

### ToyEnvironment

The `ToyEnvironment` [environments/environment.py:50-54]() handles discrete state spaces by converting integer observations to one-hot encoded vectors. This is designed for simple environments like grid worlds and debugging scenarios.

| Method | Implementation | Purpose |
|--------|---------------|---------|
| `preprocess(obs)` | One-hot encoding | Converts integer state to binary vector |
| Input Type | `int` (discrete state) | Single integer representing state |
| Output Type | `np.ndarray` | Binary vector of size `observation_space.n` |

```python
# Example preprocessing for state 3 in 10-state environment
# Input: 3
# Output: [0, 0, 0, 1, 0, 0, 0, 0, 0, 0]
```

**Sources:** [environments/environment.py:50-54]()

### AtariEnvironment

The `AtariEnvironment` [environments/environment.py:56-124]() handles visual environments with complex preprocessing requirements including grayscale conversion, resizing, and life management for Atari games.

#### Atari-Specific Features

```mermaid
flowchart TD
    RawScreen["raw_screen (RGB image)"] --> GrayConvert["Grayscale Conversion"]
    GrayConvert --> Resize["Image Resizing"]
    Resize --> ProcessedObs["processed_observation"]
    
    LivesCheck["Lives Tracking"] --> TerminalCheck["Terminal Detection"]
    TerminalCheck --> |"lives decreased"| ForceTerminal["Force Terminal=True"]
    
    ActionRepeat["Action Repetition"] --> RewardAccum["Reward Accumulation"]
    RewardAccum --> |"use_cumulated_reward=True"| CumReward["Return Cumulative Reward"]
    RewardAccum --> |"use_cumulated_reward=False"| LastReward["Return Last Reward"]
```

#### Image Preprocessing Pipeline

The `preprocess` method [environments/environment.py:120-124]() converts RGB images to grayscale using the standard luminance formula and resizes to target dimensions:

```python
# Grayscale conversion formula (line 121)
y = 0.2126 * raw_screen[:, :, 0] + 0.7152 * raw_screen[:, :, 1] + 0.0722 * raw_screen[:, :, 2]
```

| Parameter | Description | Purpose |
|-----------|-------------|---------|
| `n_action_repeat` | Number of times to repeat each action | Frame skipping for efficiency |
| `max_random_start` | Maximum random no-op actions at start | Introduce randomness in initial states |
| `observation_dims` | Target image dimensions (height, width) | Standardize input size for networks |

**Sources:** [environments/environment.py:56-124]()

## Custom Environment Extensions

### CorridorEnv Implementation

The `CorridorEnv` [environments/corridor.py:32-122]() provides a custom grid-world environment for testing and research purposes. It extends OpenAI Gym's `DiscreteEnv` base class rather than the framework's `Environment` wrapper.

#### Environment Layout

```mermaid
graph TD
    subgraph "Grid Layout (4x4 example)"
        Start["S (Start)"] --> Path1["F (Safe)"]
        Path1 --> Path2["F (Safe)"]  
        Path2 --> Path3["F (Safe)"]
        Path3 --> AdjacentGoal["A (Adjacent Goal, +1)"]
        Start --> Hole1["H (Hole, -1)"]
        Path1 --> DistantGoal["D (Distant Goal, +10)"]
    end
    
    subgraph "Registered Variants"
        Small4x4["CorridorSmall-v5<br/>4x4 grid, 5 actions"]
        Small4x4v10["CorridorSmall-v10<br/>4x4 grid, 10 actions"]
        Big9x9["CorridorBig-v5<br/>9x9 grid, 5 actions"]
        Big9x9v10["CorridorBig-v10<br/>9x9 grid, 10 actions"]
    end
```

#### Reward Structure

| Cell Type | Symbol | Reward | Terminal |
|-----------|--------|---------|----------|
| Start | S | 0.0 | No |
| Safe Path | F | 1.0 (on movement) | No |
| Hole | H | -1.0 | Yes |
| Adjacent Goal | A | 1.0 | Yes |
| Distant Goal | D | 10.0 | Yes |

**Sources:** [environments/corridor.py:32-101](), [environments/corridor.py:124-162]()

## Integration with Agent System

### Environment Factory Pattern

The environment abstraction supports different instantiation patterns based on environment type:

```mermaid
flowchart LR
    EnvName["env_name parameter"] --> Decision{"Environment Type"}
    
    Decision --> |"Contains 'Corridor'"| ToyEnv["ToyEnvironment()"]
    Decision --> |"Atari game name"| AtariEnv["AtariEnvironment()"]
    
    ToyEnv --> OneHot["One-hot preprocessing"]
    AtariEnv --> ImageProc["Image preprocessing"]
    
    OneHot --> Agent["Agent.step()"]
    ImageProc --> Agent
```

### Configuration Parameters

The environment system accepts configuration through constructor parameters that determine behavior across different environment types:

| Parameter | ToyEnvironment | AtariEnvironment | Purpose |
|-----------|----------------|------------------|---------|
| `env_name` | String (e.g., "CorridorSmall-v5") | String (e.g., "Breakout-v0") | Gym environment identifier |
| `n_action_repeat` | Ignored | 1-4 typical | Frame skipping for Atari |
| `max_random_start` | Ignored | 0-30 typical | Random initialization |
| `observation_dims` | Auto from space | (84, 84) typical | Target image size |
| `data_format` | "NHWC" | "NHWC" or "NCHW" | Tensor layout |
| `display` | Boolean | Boolean | Render environment |
| `use_cumulated_reward` | Boolean | Boolean | Reward accumulation strategy |

**Sources:** [environments/environment.py:20-31](), [environments/environment.py:57-60]()

---

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/cnn.py](networks/cnn.py)
- [networks/layers.py](networks/layers.py)
- [networks/mlp.py](networks/mlp.py)
- [networks/network.py](networks/network.py)

</details>



This document covers the neural network system in the deep-rl-tensorflow framework, focusing on the base `Network` class and its concrete implementations. The network architecture supports both convolutional neural networks (CNNs) for visual environments and multi-layer perceptrons (MLPs) for simpler state spaces, with configurable output types including standard Q-values and dueling architectures. For detailed implementation specifics of individual network types, see [Convolutional Neural Networks](#5.1) and [Multi-Layer Perceptrons](#5.2).

## Network Class Hierarchy

The neural network system is built around a base `Network` class that provides common functionality, with specialized implementations for different input types and use cases.

### Class Structure and Inheritance

```mermaid
classDiagram
    class Network {
        +sess: tf.Session
        +name: str
        +var: dict
        +copy_op: tf.Operation
        +inputs: tf.Placeholder
        +outputs: tf.Tensor
        +actions: tf.Tensor
        +build_output_ops()
        +create_copy_op()
        +run_copy()
        +calc_actions()
        +calc_outputs()
    }
    
    class CNN {
        +network_header_type: str
        +l0: tf.Tensor
        +l1: tf.Tensor
        +l2: tf.Tensor
        +l3: tf.Tensor
        +l4: tf.Tensor
        +__init__()
    }
    
    class MLPSmall {
        +hidden_sizes: list
        +__init__()
    }
    
    Network <|-- CNN
    Network <|-- MLPSmall
```

Sources: [networks/network.py:5-92](), [networks/cnn.py:7-70](), [networks/mlp.py:6-50]()

## Base Network Architecture

The `Network` class provides the foundation for all neural network implementations in the framework. It manages TensorFlow sessions, variable tracking, and provides common operations for DQN-style reinforcement learning.

### Core Components

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Variable Management | Tracks all network parameters | `self.var` dictionary |
| Weight Copying | Synchronizes target networks | `create_copy_op()`, `run_copy()` |
| Output Calculation | Computes Q-values and actions | `calc_actions()`, `calc_outputs()` |
| Output Architecture | Supports normal and dueling modes | `build_output_ops()` |

### Output Architecture Types

```mermaid
graph TD
    InputLayer["input_layer"] --> OutputType{"network_output_type"}
    
    OutputType --> |"normal"| NormalPath["Linear Layer"]
    NormalPath --> NormalOutput["Q-values: [batch_size, output_size]"]
    
    OutputType --> |"dueling"| DuelingPath["Dueling Architecture"]
    DuelingPath --> ValueStream["Value Stream"]
    DuelingPath --> AdvantageStream["Advantage Stream"]
    
    ValueStream --> ValueHidden["value_hidden_sizes layers"]
    ValueHidden --> ValueOutput["Value: [batch_size, 1]"]
    
    AdvantageStream --> AdvantageHidden["advantage_hidden_sizes layers"]
    AdvantageHidden --> AdvantageOutput["Advantage: [batch_size, output_size]"]
    
    ValueOutput --> Combine["self.value + (self.advantage - mean(self.advantage))"]
    AdvantageOutput --> Combine
    Combine --> FinalOutput["Final Q-values: [batch_size, output_size]"]
```

Sources: [networks/network.py:12-62]()

The dueling architecture implementation uses average dueling as shown in [networks/network.py:55-57](), where the final Q-values are computed as:

```
Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))
```

## Network Implementations

### CNN Architecture

The `CNN` class implements convolutional neural networks for processing visual observations, typically from Atari games. It supports two different header architectures:

```mermaid
graph TD
    Input["inputs: [None, height, width, history_length]"] --> Normalize["l0 = inputs / 255.0"]
    
    Normalize --> HeaderType{"network_header_type"}
    
    HeaderType --> |"nature"| Nature["Nature DQN Architecture"]
    HeaderType --> |"nips"| NIPS["NIPS DQN Architecture"]
    
    Nature --> N1["l1_conv: 32 filters, 8x8, stride 4"]
    N1 --> N2["l2_conv: 64 filters, 4x4, stride 2"]
    N2 --> N3["l3_conv: 64 filters, 3x3, stride 1"]
    N3 --> N4["l4_conv: 512 fully connected"]
    N4 --> NatureOutput["Feature Layer"]
    
    NIPS --> P1["l1_conv: 16 filters, 8x8, stride 4"]
    P1 --> P2["l2_conv: 32 filters, 4x4, stride 2"]
    P2 --> P3["l3_conv: 256 fully connected"]
    P3 --> NIPSOutput["Feature Layer"]
    
    NatureOutput --> BuildOutput["build_output_ops()"]
    NIPSOutput --> BuildOutput
    BuildOutput --> FinalQ["Q-values or Dueling Output"]
```

Sources: [networks/cnn.py:25-69]()

### MLP Architecture

The `MLPSmall` class provides a simple multi-layer perceptron for environments with low-dimensional state spaces:

```mermaid
graph TD
    Input["inputs: [batch_size, observation_dims, history_length]"] --> Reshape["Reshape if needed"]
    Reshape --> HiddenLayers["Hidden Layers Loop"]
    
    HiddenLayers --> H1["lin_0: linear(input, hidden_sizes[0])"]
    H1 --> H2["lin_1: linear(h1, hidden_sizes[1])"]
    H2 --> H3["lin_2: linear(h2, hidden_sizes[2])"]
    H3 --> Output["build_output_ops()"]
    
    Output --> QValues["Q-values or Dueling Output"]
    
    DefaultSizes["Default: [50, 50, 50]"] -.-> HiddenLayers
```

Sources: [networks/mlp.py:35-49]()

## Weight Management System

The framework implements a target network mechanism where weights are periodically copied from the main network to a target network. This is essential for stable DQN training.

### Weight Copying Mechanism

```mermaid
sequenceDiagram
    participant Main as "Main Network"
    participant Target as "Target Network"
    participant Agent as "DeepQ Agent"
    
    Agent->>Main: create_copy_op(target_network)
    Main->>Main: Build copy operations for all variables
    Main->>Main: self.copy_op = tf.group(*copy_ops)
    
    loop Training Steps
        Agent->>Main: Train on minibatch
        
        alt Every target_q_update_step
            Agent->>Target: run_copy()
            Target->>Target: Execute self.copy_op
            Note over Target: Weights synchronized
        end
    end
```

Sources: [networks/network.py:70-78](), [networks/network.py:64-68]()

The variable tracking system maintains all network parameters in `self.var` dictionary, enabling systematic weight copying between networks.

## Layer Building Blocks

The neural network implementations use standardized layer functions that provide consistent parameter management and activation handling.

### Layer Functions

| Function | Purpose | Returns | Key Parameters |
|----------|---------|---------|----------------|
| `conv2d` | 2D convolution | `(output, weights, biases)` | `output_dim`, `kernel_size`, `stride` |
| `linear` | Fully connected | `(output, weights, biases)` | `output_size`, `activation_fn` |

Both layer functions support:
- Configurable weight and bias initializers
- Optional activation functions
- Trainable/non-trainable parameter control
- Automatic variable scope management

### Data Format Support

The network implementations support both `NHWC` (batch, height, width, channels) and `NCHW` (batch, channels, height, width) data formats, with automatic stride and kernel shape adjustments in the layer functions.

Sources: [networks/layers.py:5-61]()

---

# Page: Training Infrastructure

# Training Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/experience.py](agents/experience.py)
- [agents/history.py](agents/history.py)
- [agents/statistic.py](agents/statistic.py)

</details>



This document covers the supporting systems that enable training in the deep reinforcement learning framework. The training infrastructure provides three core components: statistics tracking and model persistence, experience replay for sample efficiency, and history management for temporal state representation.

For information about the main training loop and agent implementations, see [Deep Q-Network Implementation](#4). For details about the neural network architectures these systems support, see [Neural Network Architecture](#3.3).

## Overview

The training infrastructure consists of three primary classes that work together to support the Deep Q-Learning training process:

| Component | Class | Primary Purpose |
|-----------|-------|-----------------|
| Statistics & Checkpointing | `Statistic` | Performance monitoring, model saving, TensorBoard integration |
| Experience Replay | `Experience` | Sample storage, efficient minibatch sampling, memory management |
| State History | `History` | Temporal state stacking, observation buffering |

```mermaid
graph TB
    subgraph TrainingInfra["Training Infrastructure"]
        Statistic["Statistic<br/>agents/statistic.py"]
        Experience["Experience<br/>agents/experience.py"] 
        History["History<br/>agents/history.py"]
    end
    
    subgraph CoreTraining["Core Training Loop"]
        DeepQAgent["DeepQ Agent"]
        TensorFlowSession["TensorFlow Session"]
        Environment["Environment"]
    end
    
    subgraph Persistence["Persistence Layer"]
        ModelCheckpoints["Model Checkpoints<br/>.ckpt files"]
        TensorBoardLogs["TensorBoard Logs<br/>./logs/ directory"]
        ReplayBuffer["Replay Buffer<br/>In-memory arrays"]
    end
    
    DeepQAgent --> Statistic
    DeepQAgent --> Experience
    DeepQAgent --> History
    
    Statistic --> ModelCheckpoints
    Statistic --> TensorBoardLogs
    Experience --> ReplayBuffer
    
    Statistic --> TensorFlowSession
    Environment --> History
```

Sources: [agents/statistic.py:1-141](), [agents/experience.py:1-65](), [agents/history.py:1-20]()

## Statistics and Model Management

The `Statistic` class provides comprehensive training monitoring and model persistence capabilities. It tracks performance metrics, manages TensorBoard logging, and handles model checkpointing based on performance improvements.

### Core Functionality

The statistics system maintains several categories of metrics:

**Training Metrics**:
- Average Q-values (`average/q`)
- Training loss (`average/loss`) 
- Reward signals (`average/reward`)
- Learning rate and epsilon values

**Episode Metrics**:
- Reward statistics per episode (min, max, average)
- Action distributions
- Game completion counts

```mermaid
graph LR
    subgraph StatisticComponents["Statistic Class Components"]
        StepTracking["on_step()<br/>Metric Collection"]
        SummaryManagement["inject_summary()<br/>TensorBoard Writing"]
        ModelPersistence["save_model()<br/>load_model()<br/>Checkpoint Management"]
    end
    
    subgraph ExternalSystems["External Systems"]
        TensorFlowSaver["tf.train.Saver"]
        TensorBoardWriter["tf.summary.FileWriter"]
        ModelDirectory["Model Directory<br/>Filesystem"]
    end
    
    StepTracking --> SummaryManagement
    SummaryManagement --> TensorBoardWriter
    ModelPersistence --> TensorFlowSaver
    ModelPersistence --> ModelDirectory
    
    TensorBoardWriter --> LogsDirectory["./logs/ Directory"]
    TensorFlowSaver --> CheckpointFiles[".ckpt Files"]
```

Sources: [agents/statistic.py:22-41](), [agents/statistic.py:53-111](), [agents/statistic.py:122-141]()

### Performance-Based Model Saving

The statistics system implements intelligent model saving that preserves checkpoints only when performance improves significantly:

```mermaid
graph TD
    StepComplete["on_step() Called"]
    TestInterval{"t % t_test == t_test - 1"}
    CalculateMetrics["Calculate avg_reward,<br/>avg_loss, avg_q"]
    PerformanceCheck{"avg_ep_reward >=<br/>max_avg_ep_reward * 0.9"}
    SaveModel["save_model(t)<br/>Update max_avg_ep_reward"]
    ResetStats["reset()<br/>Clear accumulators"]
    
    StepComplete --> TestInterval
    TestInterval -->|Yes| CalculateMetrics
    TestInterval -->|No| End["Continue Training"]
    CalculateMetrics --> PerformanceCheck
    PerformanceCheck -->|Yes| SaveModel
    PerformanceCheck -->|No| ResetStats
    SaveModel --> ResetStats
    ResetStats --> End
```

Sources: [agents/statistic.py:72-108](), [agents/statistic.py:87-92]()

## Experience Replay System

The `Experience` class implements the experience replay mechanism crucial for stable deep Q-learning. It maintains a circular buffer of state transitions and provides efficient minibatch sampling for training.

### Memory Layout and Storage

The experience replay buffer uses pre-allocated NumPy arrays for efficient memory usage:

| Array | Type | Shape | Purpose |
|-------|------|-------|---------|
| `observations` | `uint8` | `[memory_size] + observation_dims` | Raw observations |
| `actions` | `uint8` | `[memory_size]` | Selected actions |
| `rewards` | `int8` | `[memory_size]` | Received rewards |
| `terminals` | `bool` | `[memory_size]` | Episode termination flags |

```mermaid
graph TB
    subgraph ExperienceBuffer["Experience Replay Buffer"]
        CircularBuffer["Circular Buffer<br/>current index, count"]
        
        subgraph Arrays["Pre-allocated Arrays"]
            ObsArray["observations[]<br/>uint8"]
            ActionArray["actions[]<br/>uint8"] 
            RewardArray["rewards[]<br/>int8"]
            TerminalArray["terminals[]<br/>bool"]
        end
        
        subgraph MinibatchArrays["Minibatch Storage"]
            PrestateArray["prestates[]<br/>float16"]
            PoststateArray["poststates[]<br/>float16"]
        end
    end
    
    AddExperience["add()<br/>Store transition"]
    SampleMinibatch["sample()<br/>Generate training batch"]
    
    AddExperience --> CircularBuffer
    CircularBuffer --> Arrays
    SampleMinibatch --> MinibatchArrays
    Arrays --> MinibatchArrays
```

Sources: [agents/experience.py:12-23](), [agents/experience.py:25-32]()

### Sampling Strategy

The sampling mechanism ensures valid state transitions while avoiding problematic edge cases:

```mermaid
graph TD
    StartSampling["sample() Called"]
    SelectIndex["Select random index<br/>range: [history_length, count-1]"]
    CheckBoundary{"Index conflicts with<br/>current buffer position?"}
    CheckTerminals{"Any terminal states in<br/>history window?"}
    RetrieveStates["retreive(index-1) -> prestate<br/>retreive(index) -> poststate"]
    AddToBatch["Add to minibatch arrays"]
    BatchComplete{"Batch size reached?"}
    FormatOutput["Format for data_format<br/>(NHWC transpose if needed)"]
    
    StartSampling --> SelectIndex
    SelectIndex --> CheckBoundary
    CheckBoundary -->|Conflict| SelectIndex
    CheckBoundary -->|Valid| CheckTerminals
    CheckTerminals -->|Has terminals| SelectIndex
    CheckTerminals -->|Valid| RetrieveStates
    RetrieveStates --> AddToBatch
    AddToBatch --> BatchComplete
    BatchComplete -->|No| SelectIndex
    BatchComplete -->|Yes| FormatOutput
```

Sources: [agents/experience.py:33-56](), [agents/experience.py:58-64]()

## History Management

The `History` class manages temporal state representation by maintaining a sliding window of recent observations. This enables the agent to understand temporal dynamics and motion in the environment.

### State Stacking Implementation

```mermaid
graph LR
    subgraph HistoryBuffer["History Buffer"]
        TimeStep0["t-3<br/>Oldest Frame"]
        TimeStep1["t-2"]
        TimeStep2["t-1"] 
        TimeStep3["t<br/>Current Frame"]
    end
    
    NewObservation["New Observation<br/>add(screen)"]
    ShiftOperation["Shift Left<br/>history[:-1] = history[1:]"]
    AddCurrent["Add Current<br/>history[-1] = screen"]
    GetStacked["get()<br/>Return stacked state"]
    
    NewObservation --> ShiftOperation
    ShiftOperation --> AddCurrent
    AddCurrent --> TimeStep3
    TimeStep0 --> TimeStep1
    TimeStep1 --> TimeStep2
    TimeStep2 --> TimeStep3
    HistoryBuffer --> GetStacked
```

Sources: [agents/history.py:8-11](), [agents/history.py:15-19]()

### Data Format Handling

The `History` class supports different data format conventions used by TensorFlow:

| Format | Input Shape | Output Shape | Usage |
|--------|-------------|--------------|-------|
| `NCHW` | `[history_length, height, width]` | `[history_length, height, width]` | Default format |
| `NHWC` | `[history_length, height, width]` | `[height, width, history_length]` | TensorFlow Conv2D |

Sources: [agents/history.py:16-19]()

## Integration with Training Loop

These infrastructure components work together in the main training loop to support efficient and monitored deep Q-learning:

```mermaid
sequenceDiagram
    participant Agent as "DeepQ Agent"
    participant History as "History Buffer"
    participant Experience as "Experience Replay"
    participant Statistics as "Statistic Tracker"
    participant Environment as "Environment"
    
    Agent->>Environment: "step(action)"
    Environment-->>Agent: "observation, reward, terminal"
    Agent->>History: "add(observation)"
    Agent->>Experience: "add(observation, reward, action, terminal)"
    
    alt Training Step
        Agent->>Experience: "sample()"
        Experience-->>Agent: "minibatch (prestates, actions, rewards, poststates, terminals)"
        Agent->>Agent: "Compute loss, update networks"
    end
    
    Agent->>Statistics: "on_step(t, action, reward, terminal, ep, q, loss, is_update, lr_op)"
    Statistics->>Statistics: "Update metrics, check for model saving"
    
    alt Test Interval
        Statistics-->>Agent: "Performance report printed"
        Statistics->>Statistics: "inject_summary() -> TensorBoard"
        alt Performance Improved
            Statistics->>Statistics: "save_model()"
        end
    end
```

Sources: [agents/statistic.py:53-111](), [agents/experience.py:33-56](), [agents/history.py:8-11]()

---

# Page: Deep Q-Network Implementation

# Deep Q-Network Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/agent.py](agents/agent.py)
- [agents/deep_q.py](agents/deep_q.py)

</details>



This document covers the core Deep Q-Network (DQN) implementation in the `DeepQ` agent class. The `DeepQ` class extends the base `Agent` class to provide a complete DQN algorithm with TensorFlow computation graphs, experience replay, and support for both standard DQN and Double DQN variants.

For information about the base agent architecture and training infrastructure, see [Agent System](#3.1). For details about DQN variants and extensions, see [DQN Variants and Extensions](#4.1).

## DeepQ Agent Architecture

The `DeepQ` class serves as the main implementation of the Deep Q-Network algorithm, building upon the base `Agent` class with TensorFlow-specific computation graphs and optimization routines.

```mermaid
graph TD
    subgraph "DeepQ Agent Structure"
        DeepQ["DeepQ Class<br/>(agents/deep_q.py)"]
        Agent["Agent Base Class<br/>(agents/agent.py)"]
        
        subgraph "TensorFlow Components"
            Placeholders["TF Placeholders<br/>targets, actions"]
            LossCalc["Loss Calculation<br/>Huber Loss"]
            Optimizer["RMSProp Optimizer<br/>with Gradient Clipping"]
        end
        
        subgraph "Training Methods"
            Observe["observe()<br/>Experience Collection"]
            QMinibatch["q_learning_minibatch()<br/>Batch Training"]
        end
        
        subgraph "Q-Learning Variants"
            StandardDQN["Standard DQN<br/>Target Network Max Q"]
            DoubleDQN["Double DQN<br/>Action Selection Decoupling"]
        end
    end
    
    DeepQ --> Agent
    DeepQ --> Placeholders
    DeepQ --> LossCalc
    DeepQ --> Optimizer
    DeepQ --> Observe
    DeepQ --> QMinibatch
    
    QMinibatch --> StandardDQN
    QMinibatch --> DoubleDQN
```

Sources: [agents/deep_q.py:11-13](), [agents/agent.py:17-18]()

## TensorFlow Computation Graph Setup

The `DeepQ` class initializes a TensorFlow computation graph in its constructor to handle Q-value prediction, loss calculation, and optimization. The graph is built using several key components:

### Placeholders and Input Processing

The computation graph begins with TensorFlow placeholders that accept training data:

| Placeholder | Type | Shape | Purpose |
|-------------|------|-------|---------|
| `targets` | float32 | [None] | Target Q-values for training |
| `actions` | int64 | [None] | Actions taken in experiences |

The actions are converted to one-hot encoding to extract the Q-values for the specific actions taken:

```mermaid
graph LR
    Actions["actions<br/>[batch_size]"] --> OneHot["tf.one_hot()<br/>[batch_size, action_size]"]
    PredQ["pred_network.outputs<br/>[batch_size, action_size]"] --> Multiply["Element-wise Multiply"]
    OneHot --> Multiply
    Multiply --> ReduceSum["tf.reduce_sum()<br/>[batch_size]"]
    ReduceSum --> PredQActed["pred_q<br/>Q-values for taken actions"]
```

Sources: [agents/deep_q.py:17-21]()

### Loss Function Implementation

The DeepQ implementation uses a Huber loss (clipped error) function that provides more stable training than mean squared error:

```mermaid
graph TD
    Targets["targets<br/>Target Q-values"] --> Delta["delta = targets - pred_q"]
    PredQ["pred_q<br/>Predicted Q-values"] --> Delta
    
    Delta --> AbsCheck["tf.where(|delta| < 1.0)"]
    AbsCheck --> SquaredLoss["0.5 * delta²<br/>for small errors"]
    AbsCheck --> LinearLoss["abs(delta) - 0.5<br/>for large errors"]
    
    SquaredLoss --> ClippedError["clipped_error"]
    LinearLoss --> ClippedError
    ClippedError --> Loss["tf.reduce_mean()<br/>Final Loss"]
```

Sources: [agents/deep_q.py:23-28]()

## Training Process and Minibatch Learning

The training process in `DeepQ` follows the standard DQN algorithm with experience replay and periodic target network updates:

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant DeepQ as "DeepQ Agent"
    participant Experience as "Experience Replay"
    participant PredNet as "Prediction Network" 
    participant TargetNet as "Target Network"
    participant TFSess as "TensorFlow Session"
    
    Env->>DeepQ: "observation, reward, terminal"
    DeepQ->>DeepQ: "observe()"
    DeepQ->>Experience: "add(observation, reward, action, terminal)"
    
    alt "Training Frequency Reached"
        DeepQ->>Experience: "sample() minibatch"
        Experience-->>DeepQ: "s_t, action, reward, s_t_plus_1, terminal"
        
        alt "Double Q-Learning"
            DeepQ->>PredNet: "calc_actions(s_t_plus_1)"
            DeepQ->>TargetNet: "calc_outputs_with_idx()"
        else "Standard DQN"
            DeepQ->>TargetNet: "calc_max_outputs(s_t_plus_1)"
        end
        
        DeepQ->>DeepQ: "Calculate target_q_t"
        DeepQ->>TFSess: "Run optimization step"
        TFSess-->>DeepQ: "q_t, loss"
    end
    
    alt "Target Update Frequency"
        DeepQ->>TargetNet: "Copy weights from PredNet"
    end
```

Sources: [agents/deep_q.py:50-66](), [agents/deep_q.py:68-93]()

## Optimization Configuration

The `DeepQ` agent uses RMSProp optimization with several important configuration options:

### Learning Rate Scheduling

The learning rate decays exponentially over training steps:

| Parameter | Default Configuration |
|-----------|----------------------|
| Base Learning Rate | `learning_rate` from config |
| Minimum Learning Rate | `learning_rate_minimum` |
| Decay Rate | `learning_rate_decay` |
| Decay Steps | `learning_rate_decay_step` |

### Gradient Clipping

When `max_grad_norm` is specified, gradients are clipped to prevent exploding gradients:

```mermaid
graph TD
    Optimizer["RMSProp Optimizer<br/>momentum=0.95, epsilon=0.01"]
    
    GradCheck{"max_grad_norm<br/>specified?"}
    Optimizer --> GradCheck
    
    GradCheck -->|Yes| ComputeGrads["compute_gradients()"]
    GradCheck -->|No| DirectMin["minimize(loss)"]
    
    ComputeGrads --> ClipGrads["tf.clip_by_norm()<br/>for each gradient"]
    ClipGrads --> ApplyGrads["apply_gradients()"]
    
    ApplyGrads --> OptimOp["self.optim"]
    DirectMin --> OptimOp
```

Sources: [agents/deep_q.py:38-48]()

## Double Q-Learning Implementation

The `DeepQ` class supports both standard DQN and Double DQN algorithms, controlled by the `double_q` configuration flag:

### Standard DQN
```
target_q_t = (1 - terminal) * discount_r * max_q_t_plus_1 + reward
```

### Double DQN  
```
pred_action = pred_network.calc_actions(s_t_plus_1)
q_t_plus_1_with_pred_action = target_network.calc_outputs_with_idx(s_t_plus_1, pred_action)
target_q_t = (1 - terminal) * discount_r * q_t_plus_1_with_pred_action + reward
```

The Double DQN approach decouples action selection (using the prediction network) from Q-value estimation (using the target network), reducing overestimation bias.

Sources: [agents/deep_q.py:76-85]()

## Integration with Agent Base Class

The `DeepQ` class inherits core functionality from the `Agent` base class and overrides specific methods:

| Method | Source | Purpose |
|--------|--------|---------|
| `__init__()` | DeepQ | Extends Agent initialization with TF graph setup |
| `observe()` | DeepQ | Adds experience replay and triggers training |
| `train()` | Agent | Inherited training loop orchestration |
| `predict()` | Agent | Inherited ε-greedy action selection |

The `observe()` method is the key integration point, handling:
1. Reward clipping: `reward = max(self.min_r, min(self.max_r, reward))`
2. History and experience updates
3. Conditional training based on `t_learn_start` and `t_train_freq`
4. Target network updates based on `t_target_q_update_freq`

Sources: [agents/deep_q.py:50-66](), [agents/agent.py:61-94]()

---

# Page: DQN Variants and Extensions

# DQN Variants and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [agents/deep_q.py](agents/deep_q.py)
- [networks/network.py](networks/network.py)

</details>



## Purpose and Scope

This document covers the different Deep Q-Network (DQN) variants and extensions implemented in the framework. The system supports multiple algorithmic improvements over the original DQN algorithm, including Double Q-learning for reducing overestimation bias and Dueling network architectures for better value function approximation. These variants can be configured through command-line flags and combined together.

For information about the core DQN implementation and training process, see [Deep Q-Network Implementation](#4). For details about the specific network architectures (CNN/MLP), see [Network Architectures](#5).

## Available DQN Variants

The framework implements four main algorithmic approaches that can be combined:

| Variant | Configuration Flag | Purpose | Reference Paper |
|---------|-------------------|---------|-----------------|
| Standard DQN | Default behavior | Basic deep Q-learning | Playing Atari with Deep Reinforcement Learning |
| Double DQN | `--double_q=True` | Reduces Q-value overestimation | Deep Reinforcement Learning with Double Q-learning |
| Dueling Networks | `--network_output_type=dueling` | Separates state value and action advantage | Dueling Network Architectures for Deep Reinforcement Learning |
| Nature DQN | `--network_header_type=nature` | Deeper CNN architecture | Human-Level Control through Deep Reinforcement Learning |

Sources: [README.md:3-8](), [README.md:37-56]()

## Double Q-Learning Implementation

The Double DQN variant addresses the overestimation bias inherent in standard Q-learning by decoupling action selection from action evaluation using two separate networks.

### Standard vs Double Q-Learning Logic

```mermaid
graph TD
    subgraph "Standard DQN"
        StandardInput["s_t_plus_1"]
        StandardTarget["target_network"]
        StandardMax["calc_max_outputs()"]
        StandardResult["max_q_t_plus_1"]
        
        StandardInput --> StandardTarget
        StandardTarget --> StandardMax
        StandardMax --> StandardResult
    end
    
    subgraph "Double DQN"
        DoubleInput["s_t_plus_1"]
        PredNet["pred_network"]
        TargetNet["target_network"]
        ActionSelect["calc_actions()"]
        ValueEval["calc_outputs_with_idx()"]
        DoubleResult["q_t_plus_1_with_pred_action"]
        
        DoubleInput --> PredNet
        DoubleInput --> TargetNet
        PredNet --> ActionSelect
        ActionSelect --> ValueEval
        TargetNet --> ValueEval
        ValueEval --> DoubleResult
    end
    
    subgraph "Target Calculation"
        Reward["reward"]
        Terminal["terminal"]
        Discount["discount_r"]
        TargetQ["target_q_t"]
        
        StandardResult --> TargetQ
        DoubleResult --> TargetQ
        Reward --> TargetQ
        Terminal --> TargetQ
        Discount --> TargetQ
    end
```

The implementation in `DeepQ.q_learning_minibatch()` uses a conditional branch based on the `double_q` flag:

- **Standard DQN**: Uses target network to both select and evaluate the best action [agents/deep_q.py:83-85]()
- **Double DQN**: Uses prediction network to select actions, target network to evaluate them [agents/deep_q.py:77-81]()

Sources: [agents/deep_q.py:76-85]()

## Dueling Network Architecture

The Dueling network architecture splits the final network layer into separate value and advantage streams, which are then combined to produce Q-values.

### Network Output Types

```mermaid
graph TD
    subgraph "Normal Output Type"
        NormalInput["input_layer"]
        NormalLinear["linear()"]
        NormalOutput["outputs"]
        
        NormalInput --> NormalLinear
        NormalLinear --> NormalOutput
    end
    
    subgraph "Dueling Output Type"
        DuelingInput["input_layer"]
        
        subgraph "Value Stream"
            ValueLayers["value_hidden_sizes layers"]
            ValueOut["value (1 output)"]
            ValueLinear["linear() val_w_out/val_w_b"]
            
            DuelingInput --> ValueLayers
            ValueLayers --> ValueLinear
            ValueLinear --> ValueOut
        end
        
        subgraph "Advantage Stream"
            AdvLayers["advantage_hidden_sizes layers"]
            AdvOut["advantage (output_size)"]
            AdvLinear["linear() adv_w_out/adv_w_b"]
            
            DuelingInput --> AdvLayers
            AdvLayers --> AdvLinear
            AdvLinear --> AdvOut
        end
        
        subgraph "Combination"
            Combine["Average Dueling"]
            FinalOutput["outputs"]
            
            ValueOut --> Combine
            AdvOut --> Combine
            Combine --> FinalOutput
        end
    end
```

The dueling architecture implements the average dueling formula:
```
Q(s,a) = V(s) + (A(s,a) - mean(A(s,·)))
```

This is implemented in the `build_output_ops()` method using TensorFlow operations [networks/network.py:56-57]().

Sources: [networks/network.py:16-57]()

## Configuration Matrix

The variants can be combined in different ways through configuration flags:

| Network Header | Output Type | Double Q | Use Case | Example Command |
|---------------|-------------|----------|----------|-----------------|
| `nips` | `normal` | `False` | Original DQN | `--network_header_type=nips` |
| `nature` | `normal` | `False` | Nature DQN | `--network_header_type=nature` |
| `nature` | `normal` | `True` | Double DQN | `--double_q=True` |
| `nature` | `dueling` | `False` | Dueling DQN | `--network_output_type=dueling` |
| `nature` | `dueling` | `True` | Dueling Double DQN | `--double_q=True --network_output_type=dueling` |
| `mlp` | `normal`/`dueling` | `True`/`False` | Debugging | `--network_header_type=mlp` |

### Implementation Flow

```mermaid
flowchart TD
    Start["main.py startup"]
    ConfigParse["Parse tf.app.flags"]
    NetworkCreate["Create pred_network/target_network"]
    AgentCreate["Create DeepQ agent"]
    
    subgraph "Network Configuration"
        HeaderType["network_header_type"]
        OutputType["network_output_type"] 
        NetworkClass["CNN/MLP class"]
        OutputMethod["build_output_ops()"]
        
        HeaderType --> NetworkClass
        OutputType --> OutputMethod
        NetworkClass --> OutputMethod
    end
    
    subgraph "Agent Configuration"
        DoubleQFlag["double_q flag"]
        QMethod["q_learning_minibatch()"]
        TargetCalc["Target calculation logic"]
        
        DoubleQFlag --> QMethod
        QMethod --> TargetCalc
    end
    
    Start --> ConfigParse
    ConfigParse --> NetworkCreate
    NetworkCreate --> AgentCreate
    NetworkCreate --> HeaderType
    NetworkCreate --> OutputType
    AgentCreate --> DoubleQFlag
```

Sources: [README.md:37-56](), [main.py]() (referenced in README examples)

## Technical Implementation Details

### Double Q-Learning Target Calculation

The core difference between standard and double Q-learning lies in the target value computation:

**Standard DQN** [agents/deep_q.py:84-85]():
```python
max_q_t_plus_1 = self.target_network.calc_max_outputs(s_t_plus_1)
target_q_t = (1. - terminal) * self.discount_r * max_q_t_plus_1 + reward
```

**Double DQN** [agents/deep_q.py:78-81]():
```python
pred_action = self.pred_network.calc_actions(s_t_plus_1)
q_t_plus_1_with_pred_action = self.target_network.calc_outputs_with_idx(
    s_t_plus_1, [[idx, pred_a] for idx, pred_a in enumerate(pred_action)])
target_q_t = (1. - terminal) * self.discount_r * q_t_plus_1_with_pred_action + reward
```

### Dueling Network Output Combination

The dueling architecture uses three different combination methods, with average dueling as the default [networks/network.py:55-57]():

- **Simple Dueling** (commented): `Q = V + A`
- **Max Dueling** (commented): `Q = V + (A - max(A))`  
- **Average Dueling** (active): `Q = V + (A - mean(A))`

The average dueling approach provides more stable learning by ensuring the advantage function has zero mean.

### Variable Management

The `Network` class maintains separate variable dictionaries for different components [networks/network.py:10]():
- Normal output: `w_out`, `b_out`
- Dueling value stream: `val_w_*`, `val_b_*`, `val_w_out`, `val_w_b`
- Dueling advantage stream: `adv_w_*`, `adv_b_*`, `adv_w_out`, `adv_w_b`

These variables are used for the target network copying operation [networks/network.py:70-78]().

Sources: [agents/deep_q.py:76-85](), [networks/network.py:16-57](), [networks/network.py:70-78]()

---

# Page: Other Agent Implementations

# Other Agent Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/_async.py](agents/_async.py)
- [agents/_n_step_q.py](agents/_n_step_q.py)
- [agents/_sarsa.py](agents/_sarsa.py)

</details>



This document covers the additional agent implementations beyond the primary DeepQ agent. These include experimental and incomplete implementations of SARSA, Asynchronous, and N-Step Q-learning agents that extend the base Agent architecture. For the main DQN implementation details, see [Deep Q-Network Implementation](#4). For DQN variants like Double DQN and Dueling networks, see [DQN Variants and Extensions](#4.1).

## Overview

The framework includes three additional agent implementations that are currently in development or experimental stages. All three agents follow the same inheritance pattern from the base `Agent` class but implement different reinforcement learning algorithms:

| Agent Class | File Path | Algorithm Type | Implementation Status |
|-------------|-----------|----------------|----------------------|
| `SARSA` | `agents/_sarsa.py` | On-policy TD learning | Incomplete - policy not implemented |
| `Async` | `agents/_async.py` | Asynchronous methods | Incomplete - partial implementation |
| `NStepQ` | `agents/_n_step_q.py` | N-step Q-learning | Incomplete - partial implementation |

## Agent Inheritance Architecture

```mermaid
classDiagram
    class Agent {
        +__init__(sess, pred_network, env, stat, conf)
        +observe(observation, reward, action, terminal)
        +predict(state)
        +update_target_q_network()
    }
    
    class DeepQ {
        +__init__(sess, pred_network, env, stat, conf, target_network)
        +q_learning_minibatch()
        +train(t_train_max)
        +play(ep_end)
    }
    
    class SARSA {
        +__init__(sess, pred_network, env, stat, conf, target_network, policy_network)
        +observe(observation, reward, action, terminal)
        +q_learning_minibatch()
        -Exception: "policy is not implemented yet"
    }
    
    class Async {
        +__init__(sess, pred_network, env, stat, conf, target_network)
        +train(max_t, global_t)
        +train_with_log(max_t, global_t)
        +observe(s_t, r_t, terminal)
        -Exception: "Not fully implemented yet"
    }
    
    class NStepQ {
        +__init__(sess, pred_network, env, stat, conf, target_network)
        +make_accumulated_gradients()
        +observe(observation, reward, action, terminal)
        +q_learning_minibatch()
        -Exception: "Not fully implemented yet"
    }
    
    Agent <|-- DeepQ
    Agent <|-- SARSA
    Agent <|-- Async
    Agent <|-- NStepQ
```

**Sources:** [agents/_sarsa.py:13-18](), [agents/_async.py:14-18](), [agents/_n_step_q.py:13-17]()

## Common Implementation Patterns

All three experimental agents share several common patterns and issues:

### TensorFlow Optimizer Setup

Each agent implements a similar TensorFlow computation graph structure with placeholders, loss calculation, and RMSProp optimizer:

```mermaid
graph TD
    subgraph "Common TF Graph Pattern"
        targets["targets (tf.placeholder)"]
        actions["actions (tf.placeholder)"]
        actions_one_hot["actions_one_hot (tf.one_hot)"]
        pred_q["pred_q (tf.reduce_sum)"]
        delta["delta (targets - pred_q)"]
        loss["loss (tf.reduce_mean)"]
        learning_rate_op["learning_rate_op (exponential_decay)"]
        optimizer["RMSPropOptimizer"]
        optim["optim (apply_gradients)"]
    end
    
    targets --> delta
    actions --> actions_one_hot
    actions_one_hot --> pred_q
    pred_q --> delta
    delta --> loss
    learning_rate_op --> optimizer
    loss --> optimizer
    optimizer --> optim
```

**Sources:** [agents/_sarsa.py:21-49](), [agents/_async.py:21-49](), [agents/_n_step_q.py:19-48]()

### Inheritance Bug

All three agent implementations contain the same inheritance bug in their `__init__` methods:

- **SARSA**: [agents/_sarsa.py:16]() - `super(DeepQ, self).__init__` should be `super(SARSA, self).__init__`
- **Async**: [agents/_async.py:16]() - `super(DeepQ, self).__init__` should be `super(Async, self).__init__`  
- **NStepQ**: [agents/_n_step_q.py:15]() - `super(DeepQ, self).__init__` should be `super(NStepQ, self).__init__`

This bug prevents proper initialization of these agent classes.

## SARSA Agent Implementation

The `SARSA` class in [agents/_sarsa.py]() attempts to implement the SARSA (State-Action-Reward-State-Action) on-policy temporal difference learning algorithm.

### Current State

The implementation includes:
- Basic TensorFlow optimizer setup [agents/_sarsa.py:21-49]()
- `observe()` method for experience collection [agents/_sarsa.py:51-67]()
- `q_learning_minibatch()` method for batch learning [agents/_sarsa.py:69-87]()

### Missing Components

The agent raises an exception stating "policy is not implemented yet" [agents/_sarsa.py:18](). The key missing component is the policy network parameter handling, as SARSA requires on-policy action selection rather than the off-policy ε-greedy strategy used in DQN.

**Sources:** [agents/_sarsa.py:13-87]()

## Asynchronous Agent Implementation  

The `Async` class in [agents/_async.py]() appears to be an attempt at implementing asynchronous reinforcement learning methods, possibly based on the A3C (Asynchronous Advantage Actor-Critic) algorithm.

### Threading Architecture

```mermaid
graph LR
    subgraph "Async Training Structure"
        global_t["global_t (shared counter)"]
        train["train(max_t, global_t)"]
        train_with_log["train_with_log(max_t, global_t)"]
        observe["observe(s_t, r_t, terminal)"]
        
        subgraph "Gradient Management"
            accum_grads["accumulated gradients"]
            add_accum_grads["add_accum_grads"]
            apply_gradient["apply_gradient"]
            reset_accum_grad["reset_accum_grad"]
        end
    end
    
    global_t --> train
    global_t --> train_with_log
    train --> observe
    observe --> accum_grads
    accum_grads --> add_accum_grads
    add_accum_grads --> apply_gradient
    apply_gradient --> reset_accum_grad
```

### Key Features

- Global timestep counter for coordination [agents/_async.py:52-74]()
- Accumulated gradient management [agents/_async.py:118-149]()
- Complex observation processing with reward accumulation [agents/_async.py:98-155]()

### Implementation Issues

The implementation raises "[!] Not fully implemented yet" [agents/_async.py:18]() and contains several incomplete or potentially buggy sections, including undefined variables in the training loops.

**Sources:** [agents/_async.py:14-155]()

## N-Step Q-Learning Agent Implementation

The `NStepQ` class in [agents/_n_step_q.py]() implements n-step Q-learning, which bridges the gap between temporal difference learning and Monte Carlo methods.

### Accumulated Gradients System

The agent includes a sophisticated gradient accumulation system:

```mermaid
graph TD
    subgraph "N-Step Gradient Accumulation"
        networks["networks (multiple steps)"]
        accum_grads["accum_grads (tf.Variable)"]
        add_accum_grads["add_accum_grads (tf.assign_add)"]
        reset_accum_grads["reset_accum_grads (tf.assign)"]
        global_optim["global_optim (optimizer)"]
    end
    
    networks --> accum_grads
    accum_grads --> add_accum_grads
    accum_grads --> reset_accum_grads
    global_optim --> add_accum_grads
```

### Method Structure

- `make_accumulated_gradients()` - Sets up gradient accumulation variables [agents/_n_step_q.py:51-80]()
- Standard `observe()` and `q_learning_minibatch()` methods similar to other agents [agents/_n_step_q.py:82-118]()

### Current Limitations

The implementation raises "[!] Not fully implemented yet" [agents/_n_step_q.py:17]() and appears to have incomplete gradient accumulation logic with potential variable scope issues.

**Sources:** [agents/_n_step_q.py:13-119]()

## Development Status and Next Steps

All three agent implementations are incomplete and would require significant development work to become functional:

1. **Fix inheritance bugs** in all three `__init__` methods
2. **Complete policy implementation** for SARSA agent
3. **Resolve variable scope issues** in Async and NStepQ agents  
4. **Add proper testing** and integration with the main training loop
5. **Implement missing algorithm-specific logic** for each agent type

These agents serve as experimental starting points for extending the framework beyond the core DeepQ implementation.

**Sources:** [agents/_sarsa.py:16-18](), [agents/_async.py:16-18](), [agents/_n_step_q.py:15-17]()

---

# Page: Network Architectures

# Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/cnn.py](networks/cnn.py)
- [networks/mlp.py](networks/mlp.py)
- [networks/network.py](networks/network.py)

</details>



This document covers the neural network implementations in the deep-rl-tensorflow framework, including the base Network class, CNN and MLP architectures, and the different output types (normal and dueling networks). For information about how networks integrate with agents during training, see [Deep Q-Network Implementation](#4). For environment-specific network selection, see [Environment Types](#6).

## Overview

The framework implements a modular network architecture system that supports different neural network types and output configurations. All networks inherit from a base `Network` class and implement specific architectures optimized for different environment types.

```mermaid
graph TD
    NetworkBase["Network (Base Class)"] --> MLPSmall["MLPSmall"]
    NetworkBase --> CNN["CNN"]
    
    NetworkBase --> OutputOps["build_output_ops()"]
    OutputOps --> NormalOutput["Normal Output"]
    OutputOps --> DuelingOutput["Dueling Output"]
    
    CNN --> NatureHeader["Nature Header"]
    CNN --> NIPSHeader["NIPS Header"]
    
    MLPSmall --> LinearLayers["Linear Layers"]
    NatureHeader --> Conv2DLayers["Conv2D + Linear"]
    NIPSHeader --> Conv2DLayers
    
    NormalOutput --> QValues["Q-Values"]
    DuelingOutput --> ValueStream["Value Stream"]
    DuelingOutput --> AdvantageStream["Advantage Stream"]
```

Sources: [networks/network.py:5-92](), [networks/cnn.py:7-70](), [networks/mlp.py:6-50]()

## Base Network Class

The `Network` base class provides common functionality for all network implementations, including output layer construction, variable management, and network copying operations.

### Core Components

The base class manages several key components:

- **Variable Storage**: The `var` dictionary stores all trainable parameters for weight copying between networks
- **Output Operations**: Handles both normal and dueling network output types
- **Copy Operations**: Enables parameter copying between prediction and target networks
- **Action Calculation**: Provides methods for computing actions and Q-values

```mermaid
graph LR
    Network["Network"] --> VarDict["var{}"]
    Network --> CopyOp["copy_op"]
    Network --> Inputs["inputs"]
    Network --> Outputs["outputs"]
    
    VarDict --> Weights["Weights & Biases"]
    CopyOp --> TargetUpdate["Target Network Update"]
    Inputs --> Observations["State Observations"]
    Outputs --> Actions["Action Selection"]
    Outputs --> QValues["Q-Value Estimation"]
```

Sources: [networks/network.py:5-11](), [networks/network.py:64-78]()

## Output Types

The framework supports two main output architectures controlled by the `network_output_type` parameter:

### Normal Output

Normal output implements standard Q-learning where the network directly outputs Q-values for each action.

```mermaid
graph LR
    InputLayer["Input Layer"] --> LinearOut["Linear Layer"]
    LinearOut --> QValues["Q-Values [batch_size, num_actions]"]
    QValues --> ActionSelection["argmax() → Selected Action"]
```

The implementation creates a single linear output layer:

Sources: [networks/network.py:16-19]()

### Dueling Network Architecture

Dueling networks decompose Q-values into state value and action advantage streams, following the approach from "Dueling Network Architectures for Deep Reinforcement Learning".

```mermaid
graph TD
    InputLayer["Input Layer"] --> ValueStream["Value Stream"]
    InputLayer --> AdvantageStream["Advantage Stream"]
    
    ValueStream --> ValueHidden["Value Hidden Layers"]
    ValueStream --> StateValue["State Value V(s)"]
    
    AdvantageStream --> AdvantageHidden["Advantage Hidden Layers"]
    AdvantageStream --> ActionAdvantages["Action Advantages A(s,a)"]
    
    StateValue --> Combination["V(s) + A(s,a) - mean(A(s,a))"]
    ActionAdvantages --> Combination
    Combination --> QValues["Final Q-Values"]
```

The dueling implementation uses average dueling combination:
- Q(s,a) = V(s) + A(s,a) - mean(A(s,a))

Sources: [networks/network.py:20-57]()

## CNN Implementation

The `CNN` class implements convolutional neural networks for visual environments like Atari games. It supports two header architectures: Nature and NIPS.

### Network Headers

#### Nature Architecture
The Nature header follows the DQN architecture from "Human-level control through deep reinforcement learning":

| Layer | Type | Filters | Kernel Size | Stride | Output |
|-------|------|---------|-------------|--------|--------|
| l1 | Conv2D | 32 | 8×8 | 4×4 | Feature maps |
| l2 | Conv2D | 64 | 4×4 | 2×2 | Feature maps |
| l3 | Conv2D | 64 | 3×3 | 1×1 | Feature maps |
| l4 | Linear | - | - | - | 512 units |

#### NIPS Architecture
The NIPS header uses a lighter architecture from earlier DQN papers:

| Layer | Type | Filters | Kernel Size | Stride | Output |
|-------|------|---------|-------------|--------|--------|
| l1 | Conv2D | 16 | 8×8 | 4×4 | Feature maps |
| l2 | Conv2D | 32 | 4×4 | 2×2 | Feature maps |
| l3 | Linear | - | - | - | 256 units |

```mermaid
graph TD
    RawInputs["Raw Pixel Inputs [None, H, W, history_length]"] --> Normalize["Divide by 255"]
    Normalize --> HeaderChoice{"network_header_type"}
    
    HeaderChoice -->|"nature"| NaturePath["Nature Architecture"]
    HeaderChoice -->|"nips"| NIPSPath["NIPS Architecture"]
    
    NaturePath --> NatureConv1["Conv2D: 32@8x8/4"]
    NatureConv1 --> NatureConv2["Conv2D: 64@4x4/2"]
    NatureConv2 --> NatureConv3["Conv2D: 64@3x3/1"]
    NatureConv3 --> NatureLinear["Linear: 512 units"]
    
    NIPSPath --> NIPSConv1["Conv2D: 16@8x8/4"]
    NIPSConv1 --> NIPSConv2["Conv2D: 32@4x4/2"] 
    NIPSConv2 --> NIPSLinear["Linear: 256 units"]
    
    NatureLinear --> OutputLayer["Output Layer (Normal/Dueling)"]
    NIPSLinear --> OutputLayer
```

Sources: [networks/cnn.py:38-64]()

### Data Format Support

The CNN supports both NHWC (TensorFlow default) and NCHW (cuDNN optimized) data formats for flexibility across different hardware configurations.

Sources: [networks/cnn.py:25-32]()

## MLP Implementation

The `MLPSmall` class implements multi-layer perceptrons for environments with discrete or low-dimensional state spaces.

### Architecture

The MLP consists of:
- **Input Processing**: Handles both 2D and 3D input tensors with automatic reshaping
- **Hidden Layers**: Configurable number of linear layers with ReLU activation
- **Output Layer**: Supports both normal and dueling output types

```mermaid
graph TD
    InputPlaceholder["Input Placeholder"] --> Reshape["Reshape if needed"]
    Reshape --> HiddenLoop["Hidden Layers Loop"]
    
    HiddenLoop --> Hidden1["Linear Layer 1 (default: 50 units)"]
    Hidden1 --> Hidden2["Linear Layer 2 (default: 50 units)"]
    Hidden2 --> Hidden3["Linear Layer 3 (default: 50 units)"]
    
    Hidden3 --> OutputChoice{"network_output_type"}
    OutputChoice -->|"normal"| NormalOut["Linear Output Layer"]
    OutputChoice -->|"dueling"| DuelingOut["Value + Advantage Streams"]
    
    DuelingOut --> ValueHidden["Value Hidden (25 units)"]
    DuelingOut --> AdvantageHidden["Advantage Hidden (25 units)"]
```

### Default Configuration

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `hidden_sizes` | [50, 50, 50] | Three hidden layers with 50 units each |
| `value_hidden_sizes` | [25] | Dueling value stream hidden size |
| `advantage_hidden_sizes` | [25] | Dueling advantage stream hidden size |
| `network_output_type` | 'dueling' | Uses dueling architecture by default |

Sources: [networks/mlp.py:18-21](), [networks/mlp.py:39-49]()

## Network Integration

Networks integrate with the agent system through a consistent interface:

```mermaid
graph LR
    Agent["DeepQ Agent"] --> PredNet["Prediction Network"]
    Agent --> TargetNet["Target Network"]
    
    PredNet --> NetworkType{"Network Type"}
    TargetNet --> NetworkType
    
    NetworkType -->|"Visual Envs"| CNN["CNN (Nature/NIPS)"]
    NetworkType -->|"Simple Envs"| MLP["MLPSmall"]
    
    CNN --> OutputType{"Output Type"}
    MLP --> OutputType
    
    OutputType -->|"normal"| StandardQ["Standard Q-values"]
    OutputType -->|"dueling"| DuelingQ["Dueling Q-values"]
    
    PredNet --> CopyOp["copy_op"]
    CopyOp --> TargetNet
```

### Key Methods

All networks provide these essential methods:
- `calc_actions()`: Compute greedy actions from observations
- `calc_outputs()`: Get Q-values for all actions  
- `calc_max_outputs()`: Get maximum Q-value for each state
- `calc_outputs_with_idx()`: Get Q-values for specific action indices
- `run_copy()`: Copy weights from another network

Sources: [networks/network.py:80-91](), [networks/network.py:64-78]()

---

# Page: Convolutional Neural Networks

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/cnn.py](networks/cnn.py)
- [networks/layers.py](networks/layers.py)

</details>



This page documents the CNN implementation in the deep-rl-tensorflow framework, specifically designed for processing visual observations from Atari game environments. The CNN class provides two distinct architectures (Nature and NIPS) optimized for different computational requirements.

For information about the Multi-Layer Perceptron implementation used for simpler environments, see [Multi-Layer Perceptrons](#5.2). For details about the overall network architecture system, see [Neural Network Architecture](#3.3).

## CNN Class Overview

The `CNN` class inherits from the base `Network` class and implements convolutional neural networks specifically designed for processing image-based observations from reinforcement learning environments.

```mermaid
graph TD
    subgraph "CNN Class Structure"
        Network["Network<br/>(Base Class)"]
        CNN["CNN<br/>networks/cnn.py"]
        
        subgraph "Input Processing"
            InputPlaceholder["tf.placeholder<br/>Raw pixel input"]
            Normalization["tf.div(inputs, 255.)<br/>Pixel normalization"]
        end
        
        subgraph "Architecture Types"
            Nature["Nature Architecture<br/>3 Conv + 1 Linear"]
            NIPS["NIPS Architecture<br/>2 Conv + 1 Linear"]
        end
        
        subgraph "Layer Components"
            Conv2dLayer["conv2d()<br/>networks/layers.py"]
            LinearLayer["linear()<br/>networks/layers.py"]
        end
        
        subgraph "Output Integration"
            OutputOps["build_output_ops()<br/>From Network base"]
        end
    end
    
    Network --> CNN
    CNN --> InputPlaceholder
    InputPlaceholder --> Normalization
    CNN --> Nature
    CNN --> NIPS
    Nature --> Conv2dLayer
    NIPS --> Conv2dLayer
    Conv2dLayer --> LinearLayer
    LinearLayer --> OutputOps
```

Sources: [networks/cnn.py:7-23](), [networks/network.py]()

## Architecture Specifications

The CNN implementation supports two distinct architectures, each optimized for different computational and performance requirements.

### Nature Architecture

The Nature architecture implements the deeper CNN described in the Nature DQN paper, providing better feature extraction at the cost of increased computational complexity.

| Layer | Type | Filters/Units | Kernel Size | Stride | Activation |
|-------|------|---------------|-------------|--------|------------|
| l1_conv | Conv2D | 32 | 8×8 | 4×4 | ReLU |
| l2_conv | Conv2D | 64 | 4×4 | 2×2 | ReLU |
| l3_conv | Conv2D | 64 | 3×3 | 1×1 | ReLU |
| l4_conv | Linear | 512 | - | - | ReLU |

### NIPS Architecture

The NIPS architecture provides a lighter-weight alternative with fewer parameters and faster computation.

| Layer | Type | Filters/Units | Kernel Size | Stride | Activation |
|-------|------|---------------|-------------|--------|------------|
| l1_conv | Conv2D | 16 | 8×8 | 4×4 | ReLU |
| l2_conv | Conv2D | 32 | 4×4 | 2×2 | ReLU |
| l3_conv | Linear | 256 | - | - | ReLU |

```mermaid
graph LR
    subgraph "Nature Architecture Flow"
        NatureInput["Input<br/>[None, H, W, history_length]"]
        NatureL0["l0: Normalize<br/>÷ 255"]
        NatureL1["l1_conv<br/>32@8×8s4"]
        NatureL2["l2_conv<br/>64@4×4s2"]
        NatureL3["l3_conv<br/>64@3×3s1"]
        NatureL4["l4_conv<br/>Linear 512"]
        
        NatureInput --> NatureL0
        NatureL0 --> NatureL1
        NatureL1 --> NatureL2
        NatureL2 --> NatureL3
        NatureL3 --> NatureL4
    end
    
    subgraph "NIPS Architecture Flow"
        NIPSInput["Input<br/>[None, H, W, history_length]"]
        NIPSL0["l0: Normalize<br/>÷ 255"]
        NIPSL1["l1_conv<br/>16@8×8s4"]
        NIPSL2["l2_conv<br/>32@4×4s2"]
        NIPSL3["l3_conv<br/>Linear 256"]
        
        NIPSInput --> NIPSL0
        NIPSL0 --> NIPSL1
        NIPSL1 --> NIPSL2
        NIPSL2 --> NIPSL3
    end
```

Sources: [networks/cnn.py:38-64]()

## Input Processing and Data Formats

The CNN class supports flexible input processing with configurable data formats to optimize for different hardware configurations.

### Data Format Support

The implementation supports both `NHWC` and `NCHW` data formats through conditional placeholder creation:

- **NHWC Format**: `[None] + observation_dims + [history_length]` - Standard TensorFlow format
- **NCHW Format**: `[None, history_length] + observation_dims` - CUDA-optimized format

### Pixel Normalization

All input images undergo normalization by dividing pixel values by 255.0, converting from integer pixel values (0-255) to floating-point values (0.0-1.0).

```mermaid
graph TD
    subgraph "Input Processing Pipeline"
        RawPixels["Raw Pixel Input<br/>uint8 [0-255]"]
        PlaceholderCreation["tf.placeholder Creation<br/>Based on data_format"]
        
        subgraph "Format Selection"
            NHWC["NHWC: [batch, height, width, channels]<br/>Standard TensorFlow"]
            NCHW["NCHW: [batch, channels, height, width]<br/>CUDA Optimized"]
        end
        
        Normalization["Pixel Normalization<br/>tf.div(inputs, 255.)"]
        NormalizedOutput["Normalized Output<br/>float32 [0.0-1.0]"]
    end
    
    RawPixels --> PlaceholderCreation
    PlaceholderCreation --> NHWC
    PlaceholderCreation --> NCHW
    NHWC --> Normalization
    NCHW --> Normalization
    Normalization --> NormalizedOutput
```

Sources: [networks/cnn.py:25-35]()

## Layer Implementation Details

### Convolutional Layers

The CNN uses the `conv2d` function from the layers module, which provides:

- Configurable kernel sizes and strides
- Weight and bias initialization
- Data format awareness
- Activation function application

### Linear Layer Transition

The transition from convolutional to linear layers automatically handles tensor reshaping through the `linear` function, which flattens multi-dimensional inputs before applying the fully connected transformation.

```mermaid
graph TB
    subgraph "Layer Construction Process"
        LayerInput["Layer Input Tensor"]
        
        subgraph "conv2d Function"
            WeightInit["Weight Initialization<br/>Xavier/Custom"]
            BiasInit["Bias Initialization<br/>Constant 0.1"]
            Conv2dOp["tf.nn.conv2d<br/>Convolution Operation"]
            BiasAdd["tf.nn.bias_add<br/>Bias Addition"]
            Activation["Activation Function<br/>ReLU (default)"]
        end
        
        subgraph "linear Function"
            Reshape["tf.reshape<br/>Flatten if needed"]
            MatMul["tf.matmul<br/>Matrix Multiplication"]
            LinearBias["tf.nn.bias_add<br/>Bias Addition"]
            LinearActivation["Optional Activation"]
        end
        
        VariableStorage["Variable Storage<br/>self.var dictionary"]
    end
    
    LayerInput --> WeightInit
    WeightInit --> Conv2dOp
    Conv2dOp --> BiasAdd
    BiasAdd --> Activation
    
    Activation --> Reshape
    Reshape --> MatMul
    MatMul --> LinearBias
    LinearBias --> LinearActivation
    
    WeightInit --> VariableStorage
    BiasInit --> VariableStorage
```

Sources: [networks/cnn.py:39-62](), [networks/layers.py:5-60]()

## Configuration Parameters

The CNN class accepts extensive configuration parameters to customize network behavior:

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `network_header_type` | str | 'nips' | Architecture selection ('nature' or 'nips') |
| `network_output_type` | str | 'dueling' | Output type ('normal' or 'dueling') |
| `hidden_activation_fn` | function | `tf.nn.relu` | Activation for hidden layers |
| `output_activation_fn` | function | `None` | Activation for output layer |
| `weights_initializer` | initializer | `xavier_initializer()` | Weight initialization strategy |
| `biases_initializer` | initializer | `constant_initializer(0.1)` | Bias initialization strategy |
| `value_hidden_sizes` | list | `[512]` | Hidden layer sizes for value stream (dueling) |
| `advantage_hidden_sizes` | list | `[512]` | Hidden layer sizes for advantage stream (dueling) |

Sources: [networks/cnn.py:8-22]()

## Integration with Output Systems

The CNN implementation delegates output layer construction to the base `Network` class through the `build_output_ops` method, enabling seamless integration with both normal Q-value outputs and dueling network architectures.

The final convolutional/linear layer output serves as the feature representation that feeds into the configured output type, whether standard Q-values or the dueling architecture's value and advantage streams.

Sources: [networks/cnn.py:66-69]()

---

# Page: Multi-Layer Perceptrons

# Multi-Layer Perceptrons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [networks/layers.py](networks/layers.py)
- [networks/mlp.py](networks/mlp.py)

</details>



This document covers the Multi-Layer Perceptron (MLP) neural network implementation in the deep-rl-tensorflow framework. The MLP serves as a simpler alternative to convolutional networks, primarily used for debugging purposes and environments with low-dimensional state spaces. For information about convolutional neural networks, see [Convolutional Neural Networks](#5.1). For the broader neural network architecture system, see [Neural Network Architecture](#3.3).

## Architecture Overview

The MLP implementation provides a fully-connected neural network that can be configured for different Deep Q-Network variants. The `MLPSmall` class supports both standard Q-value output and dueling network architectures, making it suitable for experimentation and environments where complex feature extraction is not required.

### MLP Network Structure

```mermaid
graph TD
    Input["inputs<br/>tf.placeholder"] --> Reshape["tf.reshape<br/>(if 3D input)"]
    Reshape --> Layer1["lin_0<br/>linear layer"]
    Layer1 --> Layer2["lin_1<br/>linear layer"] 
    Layer2 --> Layer3["lin_2<br/>linear layer"]
    Layer3 --> OutputType{"network_output_type"}
    
    OutputType -->|"normal"| NormalOut["Standard Q-values<br/>single output layer"]
    OutputType -->|"dueling"| DuelingOut["Dueling Architecture<br/>value + advantage streams"]
    
    subgraph "Default Configuration"
        Config["hidden_sizes: [50, 50, 50]<br/>activation: ReLU<br/>initializer: Xavier"]
    end
```

Sources: [networks/mlp.py:6-49]()

### Integration with Network Base Class

```mermaid
graph TD
    NetworkBase["Network<br/>(base class)"] --> MLPSmall["MLPSmall<br/>networks/mlp.py"]
    
    MLPSmall --> InputLayer["Input Processing<br/>data format handling"]
    MLPSmall --> HiddenLayers["Hidden Layers<br/>configurable linear layers"]
    MLPSmall --> OutputOps["Output Operations<br/>build_output_ops()"]
    
    LinearFunction["linear()<br/>networks/layers.py"] --> HiddenLayers
    
    subgraph "Initialization Parameters"
        Params["observation_dims<br/>history_length<br/>output_size<br/>hidden_sizes<br/>network_output_type"]
    end
    
    Params --> MLPSmall
```

Sources: [networks/mlp.py:6-23](), [networks/network.py]()

## Implementation Details

### MLPSmall Class Structure

The `MLPSmall` class inherits from the `Network` base class and implements a configurable multi-layer perceptron. The network handles different data formats and supports both dueling and standard output architectures.

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `hidden_sizes` | List[int] | `[50, 50, 50]` | Defines the size of each hidden layer |
| `value_hidden_sizes` | List[int] | `[25]` | Hidden layers for value stream (dueling) |
| `advantage_hidden_sizes` | List[int] | `[25]` | Hidden layers for advantage stream (dueling) |
| `network_output_type` | str | `'dueling'` | Output architecture type |
| `hidden_activation_fn` | function | `tf.nn.relu` | Activation function for hidden layers |
| `weights_initializer` | initializer | `xavier_initializer()` | Weight initialization strategy |

Sources: [networks/mlp.py:14-22]()

### Input Processing

The MLP handles different input data formats through conditional tensor reshaping:

```mermaid
graph LR
    DataFormat{"data_format"}
    DataFormat -->|"NHWC"| NHWC["[batch_size] + observation_dims + [history_length]"]
    DataFormat -->|"NCHW"| NCHW["[batch_size, history_length] + observation_dims"]
    
    NHWC --> Check3D{"3D tensor?"}
    NCHW --> Check3D
    Check3D -->|Yes| Reshape["tf.reshape<br/>flatten to 2D"]
    Check3D -->|No| LinearLayers["Linear Layer Processing"]
    Reshape --> LinearLayers
```

Sources: [networks/mlp.py:26-37]()

### Layer Construction

The hidden layers are constructed iteratively using the `linear` function from the layers module:

```mermaid
graph TD
    InputTensor["input tensor"] --> LoopStart["enumerate(hidden_sizes)"]
    LoopStart --> LinearCall["linear(layer, hidden_size, ...)<br/>networks/layers.py:37-60"]
    LinearCall --> WeightVar["self.var[w_name]<br/>weight storage"]
    LinearCall --> BiasVar["self.var[b_name]<br/>bias storage"]
    LinearCall --> ActivatedOutput["activated output<br/>(ReLU by default)"]
    
    ActivatedOutput --> MoreLayers{"More layers?"}
    MoreLayers -->|Yes| LinearCall
    MoreLayers -->|No| OutputOps["build_output_ops()"]
    
    subgraph "Linear Function Details"
        LinearDetails["tf.matmul(input, weights)<br/>+ bias<br/>+ activation"]
    end
```

Sources: [networks/mlp.py:39-44](), [networks/layers.py:37-60]()

## Layer Implementation

### Linear Layer Function

The `linear` function in `networks/layers.py` provides the core fully-connected layer implementation:

```mermaid
graph TD
    LinearInput["input tensor"] --> ShapeCheck{"input shape > 2D?"}
    ShapeCheck -->|Yes| Flatten["tf.reshape<br/>flatten to 2D"]
    ShapeCheck -->|No| Variables["Create Variables"]
    Flatten --> Variables
    
    Variables --> Weights["tf.get_variable('w')<br/>[input_size, output_size]"]
    Variables --> Biases["tf.get_variable('b')<br/>[output_size]"]
    
    Weights --> MatMul["tf.matmul(input, weights)"]
    Biases --> BiasAdd["tf.nn.bias_add(matmul, bias)"]
    MatMul --> BiasAdd
    
    BiasAdd --> ActivationCheck{"activation_fn?"}
    ActivationCheck -->|Yes| Activation["Apply activation"]
    ActivationCheck -->|No| Output["Return (out, w, b)"]
    Activation --> Output
```

Sources: [networks/layers.py:37-60]()

### Variable Management

The MLP stores all trainable variables in the `self.var` dictionary for easy access during training and target network updates:

| Variable Pattern | Purpose | Example |
|------------------|---------|---------|
| `w_0`, `w_1`, `w_2` | Weight matrices for hidden layers | Layer 0 weights |
| `b_0`, `b_1`, `b_2` | Bias vectors for hidden layers | Layer 0 biases |
| Output variables | Stored by `build_output_ops()` | Q-value layer weights |

Sources: [networks/mlp.py:42-43]()

## Configuration and Usage

### Network Output Types

The MLP supports two output architectures through the `network_output_type` parameter:

```mermaid
graph TD
    MLPLayers["MLP Hidden Layers<br/>[50, 50, 50]"] --> OutputType{"network_output_type"}
    
    OutputType -->|"normal"| StandardQ["Single Output Layer<br/>Direct Q-values"]
    OutputType -->|"dueling"| DuelingArch["Dueling Architecture"]
    
    DuelingArch --> ValueStream["Value Stream<br/>hidden_sizes: [25]"]
    DuelingArch --> AdvantageStream["Advantage Stream<br/>hidden_sizes: [25]"]
    
    ValueStream --> ValueOutput["V(s)"]
    AdvantageStream --> AdvantageOutput["A(s,a)"]
    
    ValueOutput --> Combine["Q(s,a) = V(s) + A(s,a) - mean(A)"]
    AdvantageOutput --> Combine
```

Sources: [networks/mlp.py:19-21](), [networks/mlp.py:46-49]()

### Typical Use Cases

The MLP network is primarily used in the following scenarios:

1. **Simple Environments**: Toy environments with discrete, low-dimensional state spaces
2. **Debugging**: Testing agent behavior without the complexity of convolutional layers  
3. **Rapid Prototyping**: Quick experimentation with different DQN variants
4. **Computational Efficiency**: When minimal computational overhead is required

Sources: Based on framework architecture and MLP characteristics

## Training Integration

The MLP integrates with the broader training system through the standard `Network` interface, allowing it to be used interchangeably with CNN implementations:

```mermaid
graph TD
    Agent["DeepQ Agent"] --> PredictionNet["Prediction Network<br/>MLPSmall instance"]
    Agent --> TargetNet["Target Network<br/>MLPSmall instance"]
    
    PredictionNet --> Forward["Forward Pass<br/>Action Selection"]
    PredictionNet --> Backward["Backward Pass<br/>Weight Updates"]
    
    TargetNet --> TargetQ["Target Q-value<br/>Calculation"]
    
    PredictionNet -->|"Periodic Copy"| TargetNet
    
    subgraph "Shared MLP Configuration"
        Config["Same architecture<br/>Different trainable flags"]
    end
```

Sources: [networks/mlp.py:12-13](), Deep Q-Network training patterns

---

# Page: Environment Types

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/corridor.py](environments/corridor.py)
- [environments/environment.py](environments/environment.py)

</details>



This document covers the different types of environments supported by the deep reinforcement learning framework. The environment system provides abstractions for various types of reinforcement learning tasks, from simple discrete state spaces to complex visual environments like Atari games.

For information about how agents interact with environments during training, see [Core Architecture](#3). For details about the neural network architectures used with different environment types, see [Network Architectures](#5).

## Environment System Architecture

The framework implements a hierarchical environment system with a base `Environment` class and specialized implementations for different types of tasks.

### Environment Class Hierarchy

```mermaid
classDiagram
    class Environment {
        +gym.Env env
        +int n_action_repeat
        +int max_random_start
        +int action_size
        +bool display
        +str data_format
        +tuple observation_dims
        +bool use_cumulated_reward
        +new_game()
        +new_random_game()
        +step(action, is_training)
        +preprocess()*
    }
    
    class ToyEnvironment {
        +preprocess(obs)
    }
    
    class AtariEnvironment {
        +int lives
        +new_game(from_random_game)
        +new_random_game()
        +step(action, is_training)
        +preprocess(raw_screen, terminal)
    }
    
    class CorridorEnv {
        +numpy.ndarray desc
        +int nrow
        +int ncol
        +dict P
        +get_action_meanings()
        +_render(mode, close)
    }
    
    Environment <|-- ToyEnvironment
    Environment <|-- AtariEnvironment
    discrete.DiscreteEnv <|-- CorridorEnv
```

Sources: [environments/environment.py:19-48](), [environments/environment.py:50-54](), [environments/environment.py:56-124](), [environments/corridor.py:32-101]()

## Base Environment Class

The `Environment` class provides a common interface that wraps OpenAI Gym environments with additional functionality needed for deep reinforcement learning.

### Core Functionality

| Method | Purpose | Returns |
|--------|---------|---------|
| `new_game()` | Start a new episode | `(observation, reward, terminal)` |
| `new_random_game()` | Start with random initialization | `(observation, reward, terminal)` |
| `step(action, is_training)` | Execute an action | `(observation, reward, terminal, info)` |
| `preprocess()` | Transform raw observations | Processed observation |

### Configuration Parameters

The base environment accepts several configuration parameters that control its behavior:

- `n_action_repeat`: Number of times to repeat each action
- `max_random_start`: Maximum random steps at episode start
- `observation_dims`: Target dimensions for observations
- `data_format`: Data format for observations ('NHWC' or 'NCHW')
- `display`: Whether to render the environment
- `use_cumulated_reward`: Whether to accumulate rewards over action repeats

Sources: [environments/environment.py:20-35]()

## ToyEnvironment Implementation

The `ToyEnvironment` class handles discrete state spaces by converting integer observations to one-hot encoded vectors.

### Data Flow

```mermaid
flowchart LR
    GymEnv["gym.make(env_name)"] --> IntObs["Integer Observation"]
    IntObs --> Preprocess["ToyEnvironment.preprocess()"]
    Preprocess --> OneHot["One-Hot Vector"]
    OneHot --> Agent["RL Agent"]
    
    subgraph "Preprocessing Details"
        IntObs2["obs = 2"] --> Array["zeros([n_states])"]
        Array --> SetBit["new_obs[2] = 1"]
        SetBit --> OneHot2["[0,0,1,0,0,...]"]
    end
```

### Implementation Details

The preprocessing converts discrete observations to binary vectors:

```python
def preprocess(self, obs):
    new_obs = np.zeros([self.env.observation_space.n])
    new_obs[obs] = 1
    return new_obs
```

This encoding ensures that discrete state information is properly formatted for neural network input layers.

Sources: [environments/environment.py:50-54]()

## AtariEnvironment Implementation

The `AtariEnvironment` class handles visual environments with image preprocessing and game-specific mechanics like life tracking.

### Image Preprocessing Pipeline

```mermaid
flowchart TD
    RawScreen["Raw RGB Screen\n(210×160×3)"] --> Grayscale["RGB to Grayscale\nY = 0.2126*R + 0.7152*G + 0.0722*B"]
    Grayscale --> Resize["Resize to Target Dims\n(84×84 default)"]
    Resize --> Output["Preprocessed Screen\n(84×84×1)"]
    
    subgraph "Action Handling"
        Action["Agent Action"] --> Repeat["Repeat n_action_repeat times"]
        Repeat --> GymStep["gym.step(action)"]
        GymStep --> Accumulate["Accumulate Rewards"]
    end
    
    subgraph "Life Tracking"
        Lives["Track Lives"] --> LifeLoss{"Life Lost?"}
        LifeLoss -->|Yes| Terminal["Set Terminal=True"]
        LifeLoss -->|No| Continue["Continue Episode"]
    end
```

### Atari-Specific Features

The `AtariEnvironment` implements several features specific to Atari games:

1. **Action Repetition**: Each action is repeated `n_action_repeat` times to reduce computational overhead
2. **Life Tracking**: Episodes terminate when the agent loses a life (during training)
3. **Random Starts**: Episodes begin with up to `max_random_start` random actions
4. **Reward Handling**: Option to use cumulated rewards over action repeats

### Key Methods

| Method | Purpose | Special Behavior |
|--------|---------|------------------|
| `new_random_game()` | Random episode start | Executes 0-30 random actions |
| `step(action, is_training)` | Execute action | Handles life loss as terminal state |
| `preprocess(raw_screen, terminal)` | Image preprocessing | RGB→Grayscale→Resize |

Sources: [environments/environment.py:56-124]()

## CorridorEnv Custom Environment

The framework includes a custom grid-world environment called `CorridorEnv` that implements a navigation task with multiple goal types.

### Grid Layout

The corridor environment uses character-based grid maps:

```
HHHD
FFFF
FHHH
SHHH
```

Where:
- `S`: Starting position (safe)
- `F`: Frozen surface (safe)
- `H`: Hole (terminal, negative reward)
- `A`: Adjacent goal (reward = 1.0)
- `D`: Distant goal (reward = 10.0)

### Registered Variants

The framework registers multiple corridor environment variants:

| Environment ID | Map Size | Actions | Time Limit |
|----------------|----------|---------|------------|
| `CorridorSmall-v5` | 4×4 | 5 | 100 steps |
| `CorridorSmall-v10` | 4×4 | 10 | 100 steps |
| `CorridorBig-v5` | 9×9 | 5 | 100 steps |
| `CorridorBig-v10` | 9×9 | 10 | 100 steps |

### Action Space

The corridor environment supports configurable action spaces:
- Actions 0-3: Left, Down, Right, Up
- Additional actions (5-9): NoOp actions for exploration

Sources: [environments/corridor.py:32-162]()

## Environment Integration

### Environment Factory Pattern

The framework determines environment type based on the environment name and creates appropriate wrappers:

```mermaid
flowchart TD
    EnvName["env_name parameter"] --> Check{"Environment Type?"}
    Check -->|"Atari games"| AtariEnv["AtariEnvironment"]
    Check -->|"Discrete spaces"| ToyEnv["ToyEnvironment"]
    Check -->|"Custom corridors"| CorridorEnv["CorridorEnv"]
    
    AtariEnv --> GymMake["gym.make(env_name)"]
    ToyEnv --> GymMake
    CorridorEnv --> GymRegister["gym.register()"]
    
    GymMake --> Wrapper["Environment Wrapper"]
    GymRegister --> Wrapper
    Wrapper --> Agent["RL Agent"]
```

### Environment Selection Logic

Environment types are automatically determined by analyzing the environment name:

- Names containing common Atari game identifiers → `AtariEnvironment`
- Names for discrete/simple environments → `ToyEnvironment`
- Registered custom environments → Direct instantiation

### Preprocessing Compatibility

Different environment types produce observations compatible with specific network architectures:

| Environment Type | Output Format | Compatible Networks |
|------------------|---------------|---------------------|
| `ToyEnvironment` | One-hot vectors | MLP networks |
| `AtariEnvironment` | Grayscale images | CNN networks |
| `CorridorEnv` | Discrete integers | MLP networks (via ToyEnvironment) |

Sources: [environments/environment.py:19-48](), [environments/corridor.py:124-162]()

---

# Page: Atari Environments

# Atari Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/environment.py](environments/environment.py)

</details>



This document covers the `AtariEnvironment` class implementation for OpenAI Gym Atari game environments. The `AtariEnvironment` provides specialized handling for visual Atari games including image preprocessing, action repetition, life management, and random game initialization. 

For information about other environment types like discrete state spaces, see [Toy Environments](#6.2). For the general environment abstraction system, see [Environment Abstraction](#3.2).

## Architecture Overview

The `AtariEnvironment` extends the base `Environment` class to provide Atari-specific functionality. It wraps OpenAI Gym Atari environments and adds preprocessing, action repetition, and training-specific features.

### Class Hierarchy

```mermaid
classDiagram
    class Environment {
        +env: gym.Env
        +action_size: int
        +n_action_repeat: int
        +max_random_start: int
        +observation_dims: tuple
        +display: bool
        +new_game()
        +step(action, is_training)
        +preprocess()* abstract
    }
    
    class AtariEnvironment {
        +lives: int
        +new_game(from_random_game)
        +new_random_game()
        +step(action, is_training)
        +preprocess(raw_screen, terminal)
    }
    
    class ToyEnvironment {
        +preprocess(obs)
    }
    
    Environment <|-- AtariEnvironment
    Environment <|-- ToyEnvironment
```

Sources: [environments/environment.py:19-125]()

### Core Components Integration

```mermaid
graph TD
    subgraph "AtariEnvironment System"
        AtariEnv["AtariEnvironment"]
        GymEnv["gym.Env (Atari)"]
        ALE["Arcade Learning Environment"]
        
        subgraph "Processing Pipeline"
            RawScreen["Raw RGB Screen (210x160x3)"]
            Grayscale["Grayscale Conversion"]
            Resize["Image Resize"]
            ProcessedScreen["Processed Screen (84x84)"]
        end
        
        subgraph "Action System"
            ActionRepeat["Action Repetition"]
            RandomAction["Random Action Support"]
            LivesCheck["Lives Management"]
        end
        
        subgraph "Game Management"
            NewGame["new_game()"]
            RandomStart["new_random_game()"]
            StepExecution["step()"]
        end
    end
    
    AtariEnv --> GymEnv
    GymEnv --> ALE
    
    StepExecution --> ActionRepeat
    ActionRepeat --> GymEnv
    GymEnv --> RawScreen
    RawScreen --> Grayscale
    Grayscale --> Resize
    Resize --> ProcessedScreen
    
    ActionRepeat --> LivesCheck
    ActionRepeat --> RandomAction
    
    NewGame --> GymEnv
    RandomStart --> NewGame
```

Sources: [environments/environment.py:56-125]()

## Image Preprocessing Pipeline

The `AtariEnvironment` converts raw Atari game screens into grayscale images suitable for neural network training.

### Preprocessing Implementation

The `preprocess` method implements the standard Atari preprocessing pipeline:

| Step | Operation | Input | Output |
|------|-----------|-------|--------|
| 1 | RGB to Grayscale | (210, 160, 3) | (210, 160) |
| 2 | Resize | (210, 160) | (84, 84) |
| 3 | Type Conversion | float | uint8 |

The grayscale conversion uses the standard luminance formula:
```
Y = 0.2126 * R + 0.7152 * G + 0.0722 * B
```

```mermaid
flowchart LR
    subgraph "Image Preprocessing Flow"
        RawRGB["Raw RGB Screen<br/>(210x160x3)<br/>uint8"]
        Luminance["Apply Luminance Formula<br/>Y = 0.2126*R + 0.7152*G + 0.0722*B"]
        GrayArray["Grayscale Array<br/>(210x160)<br/>float"]
        TypeCast["Convert to uint8"]
        GrayUint8["Grayscale Image<br/>(210x160)<br/>uint8"]
        ResizeOp["Resize Operation<br/>imresize()"]
        FinalScreen["Processed Screen<br/>(84x84)<br/>uint8"]
        
        RawRGB --> Luminance
        Luminance --> GrayArray
        GrayArray --> TypeCast
        TypeCast --> GrayUint8
        GrayUint8 --> ResizeOp
        ResizeOp --> FinalScreen
    end
```

Sources: [environments/environment.py:120-124]()

### Image Utility Dependencies

The implementation supports multiple image processing backends:

```mermaid
graph TD
    subgraph "Image Processing Backend Selection"
        ImportCheck{"scipy.misc available?"}
        ScipyBackend["scipy.misc.imresize<br/>scipy.misc.imsave"]
        CV2Backend["cv2.resize<br/>cv2.imwrite"]
        
        ImportCheck -->|Yes| ScipyBackend
        ImportCheck -->|No| CV2Backend
    end
    
    subgraph "Functions Used"
        ImResize["imresize()"]
        ImWrite["imwrite()"]
    end
    
    ScipyBackend --> ImResize
    ScipyBackend --> ImWrite
    CV2Backend --> ImResize
    CV2Backend --> ImWrite
```

Sources: [environments/environment.py:8-15]()

## Action Execution and Repetition

The `AtariEnvironment` implements action repetition to reduce computational overhead and improve learning stability.

### Action Repetition Mechanism

The `step` method executes the same action multiple times before returning control to the agent:

```mermaid
sequenceDiagram
    participant Agent
    participant AtariEnv as "AtariEnvironment"
    participant GymEnv as "gym.Env"
    participant ALE as "Arcade Learning Environment"
    
    Agent->>AtariEnv: step(action, is_training)
    
    Note over AtariEnv: Handle random action (-1)
    alt action == -1
        AtariEnv->>GymEnv: action_space.sample()
        GymEnv-->>AtariEnv: random_action
    end
    
    Note over AtariEnv: Action repetition loop
    loop n_action_repeat times
        AtariEnv->>GymEnv: step(action)
        GymEnv->>ALE: execute action
        ALE-->>GymEnv: screen, reward, terminal
        GymEnv-->>AtariEnv: screen, reward, terminal, info
        
        AtariEnv->>ALE: lives()
        ALE-->>AtariEnv: current_lives
        
        Note over AtariEnv: Check life loss during training
        alt is_training and lives decreased
            AtariEnv->>AtariEnv: terminal = True
        end
        
        alt terminal
            break
        end
    end
    
    AtariEnv->>AtariEnv: preprocess(screen, terminal)
    AtariEnv-->>Agent: processed_screen, reward, terminal
```

Sources: [environments/environment.py:92-118]()

### Special Action Handling

| Action Value | Behavior |
|--------------|----------|
| `-1` | Execute random action via `env.action_space.sample()` |
| `0` to `action_size-1` | Execute specified action |

Sources: [environments/environment.py:93-95]()

## Game State Management

The `AtariEnvironment` provides specialized game initialization and life management for training.

### Game Initialization Methods

```mermaid
graph TD
    subgraph "Game Initialization Options"
        NewGame["new_game(from_random_game=False)"]
        NewRandomGame["new_random_game()"]
        
        subgraph "Standard Initialization"
            Reset1["env.reset()"]
            FirstStep["env.step(0)"]
            LivesInit1["self.lives = env.unwrapped.ale.lives()"]
            Preprocess1["preprocess(screen, terminal)"]
        end
        
        subgraph "Random Start Initialization"
            Reset2["env.reset()"]
            RandomSteps["random steps (0 to max_random_start)"]
            LivesInit2["self.lives = env.unwrapped.ale.lives()"]
            Preprocess2["preprocess(screen, terminal)"]
        end
    end
    
    NewGame --> Reset1
    Reset1 --> FirstStep
    FirstStep --> LivesInit1
    LivesInit1 --> Preprocess1
    
    NewRandomGame --> Reset2
    Reset2 --> RandomSteps
    RandomSteps --> LivesInit2
    LivesInit2 --> Preprocess2
```

Sources: [environments/environment.py:62-90]()

### Life Management for Training

During training, the environment treats loss of life as a terminal condition to improve learning:

| Condition | Training Mode | Test Mode |
|-----------|---------------|-----------|
| Game Over | `terminal = True` | `terminal = True` |
| Life Lost | `terminal = True` | `terminal = False` |
| Time Limit | `terminal = True` | `terminal = True` |

The life tracking mechanism:
1. Initialize lives count at game start: `self.lives = self.env.unwrapped.ale.lives()`
2. Check lives after each step: `current_lives = self.env.unwrapped.ale.lives()`
3. Set terminal if life lost during training: `if is_training and self.lives > current_lives: terminal = True`

Sources: [environments/environment.py:72-106]()

## Configuration and Features

### Constructor Parameters

The `AtariEnvironment` constructor accepts the following parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `env_name` | str | OpenAI Gym environment name (e.g., "Breakout-v0") |
| `n_action_repeat` | int | Number of times to repeat each action |
| `max_random_start` | int | Maximum random no-op actions at game start |
| `observation_dims` | tuple | Target image dimensions (typically (84, 84)) |
| `data_format` | str | Data format specification |
| `display` | bool | Whether to render the game visually |
| `use_cumulated_reward` | bool | Whether to return cumulated rewards |

Sources: [environments/environment.py:57-60]()

### Reward Handling Options

The environment supports two reward modes:

```mermaid
graph LR
    subgraph "Reward Processing Options"
        StepReward["Step Execution"]
        
        RewardCheck{"use_cumulated_reward?"}
        
        CumulatedPath["Return sum of rewards<br/>from all repeated actions"]
        SinglePath["Return reward from<br/>final action only"]
        
        StepReward --> RewardCheck
        RewardCheck -->|True| CumulatedPath
        RewardCheck -->|False| SinglePath
    end
```

Sources: [environments/environment.py:115-118]()

### Display and Rendering

When `display=True`, the environment calls `self.env.render()` after each step to visualize the game. This is useful for debugging and demonstration but should be disabled during training for performance.

Sources: [environments/environment.py:44-45](), [environments/environment.py:109-110]()

---

# Page: Toy Environments

# Toy Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/corridor.py](environments/corridor.py)
- [environments/environment.py](environments/environment.py)

</details>



This document covers the toy environment implementations designed for discrete state spaces and debugging purposes. Toy environments provide simple, controllable testing grounds for reinforcement learning algorithms with clearly defined state representations and reward structures.

For information about Atari game environments with visual observations, see [Atari Environments](#6.1). For the overall environment system architecture, see [Environment Abstraction](#3.2).

## Overview

The toy environment system consists of two main components: the `ToyEnvironment` wrapper class that handles discrete state preprocessing, and the `CorridorEnv` implementation that provides grid-based navigation tasks. These environments are designed to work with discrete observation spaces and provide one-hot encoded state representations suitable for tabular or simple neural network approaches.

```mermaid
graph TD
    subgraph "Toy Environment System"
        BaseEnv["Environment (Base Class)"]
        ToyEnv["ToyEnvironment"]
        CorridorEnv["CorridorEnv"]
        
        subgraph "OpenAI Gym Integration"
            GymMake["gym.make()"]
            DiscreteEnv["discrete.DiscreteEnv"]
            Registration["Environment Registration"]
        end
        
        subgraph "Preprocessing Pipeline"
            DiscreteObs["Discrete Observation (integer)"]
            OneHot["One-Hot Encoding"]
            NumpyArray["NumPy Array Output"]
        end
    end
    
    BaseEnv --> ToyEnv
    DiscreteEnv --> CorridorEnv
    GymMake --> ToyEnv
    Registration --> CorridorEnv
    
    ToyEnv --> DiscreteObs
    DiscreteObs --> OneHot
    OneHot --> NumpyArray
    
    CorridorEnv --> ToyEnv
```

Sources: [environments/environment.py:19-54](), [environments/corridor.py:32-163]()

## ToyEnvironment Class

The `ToyEnvironment` class serves as a wrapper around OpenAI Gym environments with discrete observation spaces. Its primary responsibility is preprocessing discrete observations into one-hot encoded vectors suitable for neural network input.

### Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Discrete State Handling | One-hot encoding | Convert integer observations to binary vectors |
| Gym Integration | Inherits from `Environment` | Standard interface compatibility |
| State Preprocessing | `preprocess()` method | Transform observations for neural networks |

### Preprocessing Implementation

The `ToyEnvironment.preprocess()` method transforms discrete observations using one-hot encoding:

```mermaid
graph LR
    subgraph "Observation Preprocessing"
        IntObs["Integer Observation (obs)"]
        ZeroArray["np.zeros([observation_space.n])"]
        OneHotSet["new_obs[obs] = 1"]
        Output["One-Hot Vector"]
    end
    
    IntObs --> ZeroArray
    ZeroArray --> OneHotSet
    OneHotSet --> Output
```

The implementation creates a zero vector of size `observation_space.n` and sets the element at index `obs` to 1, creating a sparse binary representation of the discrete state.

Sources: [environments/environment.py:50-54]()

## CorridorEnv Implementation

The `CorridorEnv` class implements a custom grid-based navigation environment with discrete states and actions. It extends OpenAI Gym's `discrete.DiscreteEnv` to provide a corridor navigation task with multiple goals and obstacles.

### Environment Structure

```mermaid
graph TD
    subgraph "Grid Elements"
        S["S: Starting Point"]
        F["F: Frozen Surface (Safe)"]
        H["H: Hole (Terminal, Negative)"]
        A["A: Adjacent Goal (Reward: 1.0)"]
        D["D: Distant Goal (Reward: 10.0)"]
    end
    
    subgraph "Map Layouts"
        Small["4x4 Grid"]
        Large["9x9 Grid"]
    end
    
    subgraph "Action Spaces"
        Actions5["5 Actions (4 directions + NoOp)"]
        Actions10["10 Actions (Extended)"]
    end
    
    Small --> Actions5
    Small --> Actions10
    Large --> Actions5
    Large --> Actions10
```

### Reward Structure

| Element | Reward | Terminal | Description |
|---------|--------|----------|-------------|
| `S` | 0.0 | No | Starting position |
| `F` | 1.0 | No | Safe movement on frozen surface |
| `H` | -1.0 | Yes | Fall into hole |
| `A` | 1.0 | Yes | Reach adjacent goal |
| `D` | 10.0 | Yes | Reach distant goal |

### State Transition Mechanics

The environment implements probabilistic state transitions with a deterministic policy that has noise:

```mermaid
stateDiagram-v2
    [*] --> Current_State
    Current_State --> Action_Selection
    Action_Selection --> Movement_Calculation
    Movement_Calculation --> Boundary_Check
    Boundary_Check --> New_State
    New_State --> Reward_Calculation
    Reward_Calculation --> Terminal_Check
    Terminal_Check --> [*]: if terminal
    Terminal_Check --> Current_State: if not terminal
    
    note right of Movement_Calculation
        4 cardinal directions:
        0: left, 1: down
        2: right, 3: up
    end note
```

Sources: [environments/corridor.py:32-101](), [environments/corridor.py:69-99]()

## Environment Variants

The corridor environment provides multiple registered variants through OpenAI Gym's registration system:

### Registered Environments

| Environment ID | Map Size | Actions | Time Limit | Use Case |
|---------------|----------|---------|------------|----------|
| `CorridorSmall-v5` | 4x4 | 5 | 100 | Quick debugging |
| `CorridorSmall-v10` | 4x4 | 10 | 100 | Extended action space testing |
| `CorridorBig-v5` | 9x9 | 5 | 100 | Complex navigation |
| `CorridorBig-v10` | 9x9 | 10 | 100 | Large state space with extended actions |

### Configuration Flow

```mermaid
graph TD
    subgraph "Environment Configuration"
        Register["register() calls"]
        EntryPoint["entry_point: 'environments.corridor:CorridorEnv'"]
        Kwargs["kwargs: map_name, n_actions"]
        TimeLimit["timestep_limit: 100"]
    end
    
    subgraph "Runtime Creation"
        GymMake["gym.make(env_name)"]
        CorridorInit["CorridorEnv.__init__()"]
        MapSelection["MAPS[map_name]"]
        ActionSpace["spaces.Discrete(n_actions)"]
    end
    
    Register --> EntryPoint
    Register --> Kwargs
    Register --> TimeLimit
    GymMake --> CorridorInit
    CorridorInit --> MapSelection
    CorridorInit --> ActionSpace
```

Sources: [environments/corridor.py:124-162]()

## Integration with Agent System

Toy environments integrate with the broader framework through the standard environment interface:

### Data Flow Pipeline

```mermaid
sequenceDiagram
    participant Agent as "DeepQ Agent"
    participant ToyEnv as "ToyEnvironment"
    participant CorridorEnv as "CorridorEnv"
    participant Gym as "OpenAI Gym"
    
    Agent->>ToyEnv: new_game()
    ToyEnv->>CorridorEnv: env.reset()
    CorridorEnv->>Gym: reset()
    Gym-->>CorridorEnv: discrete_observation
    CorridorEnv-->>ToyEnv: discrete_observation
    ToyEnv->>ToyEnv: preprocess(obs)
    ToyEnv-->>Agent: one_hot_vector
    
    loop Training Step
        Agent->>ToyEnv: step(action)
        ToyEnv->>CorridorEnv: env.step(action)
        CorridorEnv-->>ToyEnv: obs, reward, terminal, info
        ToyEnv->>ToyEnv: preprocess(obs)
        ToyEnv-->>Agent: one_hot_obs, reward, terminal, info
    end
```

### State Space Properties

| Property | Value | Impact |
|----------|-------|--------|
| Observation Space | `spaces.Discrete(grid_size)` | Finite state space |
| Action Space | `spaces.Discrete(n_actions)` | Discrete action selection |
| State Representation | One-hot encoded vectors | Sparse feature representation |
| Episode Length | Limited by `timestep_limit` | Bounded episodes |

Sources: [environments/environment.py:36-45](), [environments/corridor.py:61-68]()

---

# Page: Monitoring and Statistics

# Monitoring and Statistics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [agents/statistic.py](agents/statistic.py)

</details>



The monitoring and statistics system provides comprehensive tracking of training progress, performance metrics, and model management for the deep reinforcement learning framework. This system handles real-time performance monitoring, TensorBoard integration for visualization, automatic model checkpointing based on performance improvements, and detailed logging of training metrics.

For information about the training infrastructure that uses these statistics, see [Training Infrastructure](#3.4). For details about the overall agent system that generates the metrics being tracked, see [Agent System](#3.1).

## System Architecture

The statistics system is implemented through the `Statistic` class in [agents/statistic.py](), which serves as the central hub for all monitoring activities during training.

### Statistic Class Architecture

```mermaid
graph TD
    StatisticClass["Statistic"]
    StatisticClass --> Initialization["__init__()"]
    StatisticClass --> StepTracking["on_step()"]
    StatisticClass --> ModelMgmt["save_model() / load_model()"]
    StatisticClass --> TensorBoard["inject_summary()"]
    StatisticClass --> StateReset["reset()"]
    
    Initialization --> TFVariables["t_op, t_add_op"]
    Initialization --> Saver["tf.train.Saver"]
    Initialization --> Writer["tf.summary.FileWriter"]
    Initialization --> Placeholders["summary_placeholders"]
    Initialization --> SummaryOps["summary_ops"]
    
    StepTracking --> MetricAccumulation["Accumulate metrics"]
    StepTracking --> PeriodicReporting["Periodic reporting"]
    StepTracking --> ModelSaving["Conditional model saving"]
    
    ModelMgmt --> Checkpoints["Model checkpoints"]
    TensorBoard --> LogsDirectory["./logs/model_dir"]
    
    StateReset --> CounterReset["Reset counters"]
    StateReset --> ListClear["Clear metric lists"]
```

Sources: [agents/statistic.py:5-141]()

### Metrics Tracking System

The statistics system tracks both scalar metrics and histogram data across multiple categories:

```mermaid
graph LR
    MetricsSystem["Metrics Tracking System"]
    
    MetricsSystem --> ScalarMetrics["Scalar Metrics"]
    MetricsSystem --> HistogramMetrics["Histogram Metrics"]
    
    ScalarMetrics --> AverageMetrics["average/reward<br/>average/loss<br/>average/q"]
    ScalarMetrics --> EpisodeMetrics["episode/max_reward<br/>episode/min_reward<br/>episode/avg_reward<br/>episode/num_of_game"]
    ScalarMetrics --> TrainingMetrics["training/learning_rate<br/>training/epsilon"]
    
    HistogramMetrics --> ActionDistribution["episode/actions"]
    HistogramMetrics --> RewardDistribution["episode/rewards"]
    
    AverageMetrics --> TensorBoardScalar["tf.summary.scalar"]
    EpisodeMetrics --> TensorBoardScalar
    TrainingMetrics --> TensorBoardScalar
    
    ActionDistribution --> TensorBoardHist["tf.summary.histogram"]
    RewardDistribution --> TensorBoardHist
```

Sources: [agents/statistic.py:23-40]()

## Initialization and Configuration

The `Statistic` class initializes with several key parameters that control its behavior:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `sess` | TensorFlow Session | TensorFlow session for operations |
| `t_test` | int | Interval for periodic testing and reporting |
| `t_learn_start` | int | Time step when learning begins |
| `model_dir` | string | Directory for saving model checkpoints |
| `variables` | list | TensorFlow variables to include in checkpoints |
| `max_to_keep` | int | Maximum number of checkpoints to retain |

The initialization process [agents/statistic.py:6-41]() sets up:

- **Time tracking**: Creates TensorFlow variables `t_op` and `t_add_op` for step counting
- **Model persistence**: Initializes `tf.train.Saver` with all specified variables plus the time counter
- **TensorBoard integration**: Creates `tf.summary.FileWriter` pointing to `./logs/{model_dir}`
- **Summary operations**: Sets up placeholders and summary operations for all tracked metrics

## Real-time Metrics Collection

The core monitoring functionality is implemented in the `on_step()` method [agents/statistic.py:53-111](), which is called for each training step:

### Step-by-step Processing

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Statistic as "Statistic.on_step()"
    participant Accumulator as "Metric Accumulator"
    participant Reporter as "Periodic Reporter"
    participant TensorBoard as "TensorBoard Writer"
    participant ModelSaver as "Model Saver"
    
    Agent->>Statistic: "on_step(t, action, reward, terminal, ep, q, loss, is_update, learning_rate_op)"
    
    alt "t >= t_learn_start"
        Statistic->>Accumulator: "Accumulate Q-values and actions"
        Statistic->>Accumulator: "Add to total_loss and total_reward"
        
        alt "terminal == True"
            Statistic->>Accumulator: "Increment num_game"
            Statistic->>Accumulator: "Store ep_reward"
            Statistic->>Accumulator: "Reset ep_reward = 0"
        else
            Statistic->>Accumulator: "Add reward to ep_reward"
        end
        
        alt "is_update == True"
            Statistic->>Accumulator: "Increment update_count"
        end
        
        alt "t % t_test == t_test - 1 and update_count != 0"
            Statistic->>Reporter: "Calculate averages"
            Statistic->>Reporter: "Print progress report"
            
            alt "avg_ep_reward >= max_avg_ep_reward * 0.9"
                Statistic->>ModelSaver: "save_model(t)"
                Statistic->>Accumulator: "Update max_avg_ep_reward"
            end
            
            Statistic->>TensorBoard: "inject_summary(metrics, t)"
            Statistic->>Accumulator: "reset()"
        end
    end
    
    Statistic->>Statistic: "t_add_op.eval()"
```

Sources: [agents/statistic.py:53-111]()

### Metric Calculations

The system calculates several derived metrics during periodic reporting:

| Metric | Calculation | Purpose |
|--------|-------------|---------|
| `avg_q` | `np.mean(total_q)` | Average Q-value predictions |
| `avg_loss` | `total_loss / update_count` | Average training loss |
| `avg_reward` | `total_reward / t_test` | Average reward per step |
| `avg_ep_reward` | `np.mean(ep_rewards)` | Average episode reward |
| `max_ep_reward` | `np.max(ep_rewards)` | Best episode performance |
| `min_ep_reward` | `np.min(ep_rewards)` | Worst episode performance |

## TensorBoard Integration

The statistics system provides comprehensive TensorBoard integration through the `inject_summary()` method [agents/statistic.py:112-118]():

### Summary Generation Process

```mermaid
graph TD
    MetricDict["tag_dict<br/>{metric_name: value}"]
    MetricDict --> SummaryPlaceholders["summary_placeholders[tag]"]
    MetricDict --> SummaryOps["summary_ops[tag]"]
    
    SummaryPlaceholders --> SessionRun["sess.run()"]
    SummaryOps --> SessionRun
    
    SessionRun --> SummaryStrings["summary_str_lists"]
    SummaryStrings --> Writer["writer.add_summary()"]
    
    Writer --> LogsDirectory["./logs/{model_dir}"]
    LogsDirectory --> TensorBoardUI["TensorBoard Visualization"]
```

Sources: [agents/statistic.py:112-118](), [agents/statistic.py:20-40]()

The TensorBoard logs are written to `./logs/{model_dir}` and include:

- **Scalar summaries**: All average metrics, episode statistics, and training parameters
- **Histogram summaries**: Action distributions and reward histories
- **Graph visualization**: Complete TensorFlow computation graph

## Model Checkpointing System

The statistics system implements intelligent model checkpointing based on performance improvements:

### Checkpoint Trigger Logic

The system saves checkpoints when the average episode reward meets the improvement threshold [agents/statistic.py:87-92]():

```python
if self.max_avg_ep_reward * 0.9 <= avg_ep_reward:
    self.save_model(t)
    self.max_avg_ep_reward = max(self.max_avg_ep_reward, avg_ep_reward)
```

This ensures that only models showing significant improvement (within 90% of the best performance) are saved, preventing excessive disk usage while preserving high-performing models.

### Model Persistence Operations

```mermaid
graph LR
    SaveModel["save_model(t)"]
    LoadModel["load_model()"]
    
    SaveModel --> CheckDirectory["Check/create model_dir"]
    SaveModel --> SaveOperation["saver.save(sess, model_dir, global_step=t)"]
    
    LoadModel --> CheckpointState["tf.train.get_checkpoint_state()"]
    CheckpointState --> RestoreOperation["saver.restore(sess, fname)"]
    
    SaveOperation --> CheckpointFiles["Model checkpoint files"]
    RestoreOperation --> LoadedModel["Restored model state"]
    
    CheckpointFiles --> ModelDirectory["model_dir/"]
    LoadedModel --> ContinuedTraining["Resume training"]
```

Sources: [agents/statistic.py:122-141]()

### Checkpoint Management

The system maintains up to `max_to_keep` checkpoint files (default 20) through the TensorFlow Saver configuration [agents/statistic.py:19](). This automatic cleanup prevents unlimited disk usage while preserving recent high-performing models.

## State Management and Reset

The statistics system maintains internal state that gets reset periodically to ensure accurate metric calculation:

### Tracked State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `num_game` | int | Count of completed episodes |
| `update_count` | int | Number of parameter updates |
| `ep_reward` | float | Current episode reward accumulator |
| `total_loss` | float | Accumulated training loss |
| `total_reward` | float | Accumulated step rewards |
| `actions` | list | Action history for histogram |
| `total_q` | list | Q-value history for averaging |
| `ep_rewards` | list | Completed episode rewards |

The `reset()` method [agents/statistic.py:43-52]() clears these accumulators after each reporting period, ensuring that statistics reflect performance over discrete time windows rather than cumulative values.

## Integration with Training Loop

The statistics system integrates seamlessly with the training process through the agent's training loop. The `on_step()` method receives comprehensive information about each training step, including actions taken, rewards received, Q-values predicted, losses computed, and learning parameters.

This design allows the statistics system to provide real-time monitoring without requiring modifications to the core training logic, making it a non-intrusive but comprehensive monitoring solution.

Sources: [agents/statistic.py:1-141]()

---

# Page: Development and Utilities

# Development and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [agents/__init__.py](agents/__init__.py)
- [assets/corridor_result.png](assets/corridor_result.png)
- [environments/__init__.py](environments/__init__.py)
- [utils.py](utils.py)

</details>



This document covers the development tools, utility functions, and project organization aspects of the deep-rl-tensorflow framework. It focuses on the supporting infrastructure that enables development, debugging, and maintenance of the reinforcement learning system.

For information about the core training infrastructure and statistics tracking, see [Training Infrastructure](#3.4). For details about configuration management and command-line options, see [Configuration Reference](#9).

## Project Structure

The framework follows a standard Python package structure with clear separation between core components and supporting utilities.

```mermaid
graph TD
    Root["deep-rl-tensorflow/"]
    
    Root --> Agents["agents/"]
    Root --> Envs["environments/"]
    Root --> Assets["assets/"]
    Root --> Utils["utils.py"]
    Root --> Main["main.py"]
    Root --> Git[".gitignore"]
    
    Agents --> AgentInit["__init__.py"]
    Envs --> EnvInit["__init__.py"]
    
    Assets --> Results["corridor_result.png"]
    Assets --> Samples["samples/"]
    Assets --> Logs["logs/"]
    
    Root --> Checkpoints["checkpoints/"]
    
    classDef package fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    classDef utility fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef data fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    
    class Agents,Envs package
    class Utils,Main,Git utility
    class Assets,Results,Samples,Logs,Checkpoints data
```

**Project Directory Layout**

| Directory/File | Purpose | Version Controlled |
|---|---|---|
| `agents/` | Agent implementations and base classes | Yes |
| `environments/` | Environment wrappers and implementations | Yes |
| `assets/` | Result images and visualization outputs | Partial |
| `checkpoints/` | Model checkpoints and saved states | No |
| `logs/` | Training logs and debug output | No |
| `samples/` | Sample data and temporary files | No |
| `utils.py` | Core utility functions | Yes |
| `main.py` | Main entry point and orchestration | Yes |

Sources: [.gitignore:1-89](), [environments/__init__.py:1](), [agents/__init__.py:1]()

## Utility Functions

The framework provides essential utility functions in the `utils.py` module for common development and runtime tasks.

```mermaid
graph LR
    Config["config object"]
    
    subgraph "get_model_dir Function"
        GetDir["get_model_dir()"]
        ProcessKeys["Process config keys"]
        BuildPath["Build directory path"]
        CheckpointDir["checkpoints/env_name/..."]
    end
    
    subgraph "timeit Decorator"
        TimeitDec["@timeit"]
        StartTime["Record start time"]
        ExecuteFunc["Execute function"]
        EndTime["Record end time"]
        LogTime["Log execution time"]
    end
    
    Config --> GetDir
    GetDir --> ProcessKeys
    ProcessKeys --> BuildPath
    BuildPath --> CheckpointDir
    
    TimeitDec --> StartTime
    StartTime --> ExecuteFunc
    ExecuteFunc --> EndTime
    EndTime --> LogTime
    
    classDef function fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef data fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    
    class GetDir,TimeitDec,ProcessKeys,BuildPath,StartTime,ExecuteFunc,EndTime,LogTime function
    class Config,CheckpointDir,LogTime data
```

### Model Directory Management

The `get_model_dir()` function creates organized directory structures for saving model checkpoints based on configuration parameters.

**Function Signature:**
```python
def get_model_dir(config, exceptions=None)
```

**Key Features:**
- Sorts configuration keys alphabetically for consistent naming
- Places `env_name` first in the directory hierarchy
- Handles list-type configuration values by joining with commas
- Excludes specified exception keys from the path
- Returns path relative to `checkpoints/` directory

**Example Directory Structure:**
```
checkpoints/
├── Breakout-v0/
│   ├── double_q=True/
│   ├── network_header_type=nature/
│   └── network_output_type=dueling/
└── CorridorSmall-v5/
    ├── network_header_type=mlp/
    └── network_output_type=normal/
```

Sources: [utils.py:9-24]()

### Performance Timing

The `timeit` decorator provides function execution timing for performance monitoring and debugging.

**Decorator Usage:**
```python
@timeit
def training_function():
    # Training logic here
    pass
```

**Features:**
- Measures execution time with microsecond precision
- Logs results using the standard logging framework
- Returns original function result unchanged
- Provides function name in log output

Sources: [utils.py:26-34]()

## File Organization and Version Control

The project uses comprehensive version control exclusions to maintain a clean repository while supporting development workflows.

### Ignored File Categories

```mermaid
graph TD
    GitIgnore[".gitignore"]
    
    subgraph "Development Files"
        Logs["logs/"]
        Samples["samples/"]
        Checkpoints["*checkpoints/"]
    end
    
    subgraph "Data Files"
        Numpy["*.npy"]
        Pickle["*.pkl"]
        Archives["*.tgz, *.zip, *.tar.gz"]
    end
    
    subgraph "Python Runtime"
        Pycache["__pycache__/"]
        Pyc["*.py[cod]"]
        Extensions["*.so"]
    end
    
    subgraph "Distribution"
        Build["build/, dist/"]
        Eggs["*.egg-info/"]
        Wheels["*.whl"]
    end
    
    subgraph "Testing"
        Coverage[".coverage, htmlcov/"]
        Pytest[".pytest_cache/"]
        Tox[".tox/"]
    end
    
    subgraph "IDE/Editor"
        Vim["*.swp, Session.vim"]
        Jupyter[".ipynb_checkpoints/"]
    end
    
    GitIgnore --> Logs
    GitIgnore --> Samples
    GitIgnore --> Checkpoints
    GitIgnore --> Numpy
    GitIgnore --> Pickle
    GitIgnore --> Archives
    GitIgnore --> Pycache
    GitIgnore --> Pyc
    GitIgnore --> Extensions
    GitIgnore --> Build
    GitIgnore --> Eggs
    GitIgnore --> Wheels
    GitIgnore --> Coverage
    GitIgnore --> Pytest
    GitIgnore --> Tox
    GitIgnore --> Vim
    GitIgnore --> Jupyter
    
    classDef misc fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    classDef data fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    classDef runtime fill:#e8f5e8,stroke:#2e7d32,stroke-width:2px
    classDef build fill:#e1f5fe,stroke:#0277bd,stroke-width:2px
    classDef test fill:#fff8e1,stroke:#f9a825,stroke-width:2px
    classDef ide fill:#f1f8e9,stroke:#558b2f,stroke-width:2px
    
    class Logs,Samples,Checkpoints misc
    class Numpy,Pickle,Archives data
    class Pycache,Pyc,Extensions runtime
    class Build,Eggs,Wheels build
    class Coverage,Pytest,Tox test
    class Vim,Jupyter ide
```

### Key Exclusion Patterns

| Pattern | Purpose | Impact |
|---|---|---|
| `*checkpoints/` | Model save directories | Prevents large binary files in repo |
| `logs/` | Runtime logging output | Keeps repo clean of debug files |
| `samples/` | Generated samples and temp data | Excludes experiment artifacts |
| `*.npy`, `*.pkl` | NumPy arrays and Python pickles | Avoids binary data files |
| `__pycache__/` | Python bytecode cache | Standard Python exclusion |
| `.coverage`, `htmlcov/` | Test coverage reports | Keeps testing artifacts local |

Sources: [.gitignore:1-89]()

## Development Workflow

The utility infrastructure supports several key development workflows within the framework.

### Model Checkpoint Management

The checkpoint system provides organized storage and retrieval of trained models:

1. **Automatic Directory Creation**: `get_model_dir()` generates consistent paths based on hyperparameters
2. **Hierarchical Organization**: Models are grouped by environment and configuration
3. **Version Control Exclusion**: Checkpoints are excluded from git to prevent repository bloat
4. **Reproducible Paths**: Same configuration always generates same directory path

### Performance Monitoring

The timing infrastructure enables performance analysis:

1. **Function-Level Timing**: `@timeit` decorator measures individual function execution
2. **Logging Integration**: Times are logged using standard Python logging
3. **Non-Intrusive**: Decorator preserves original function behavior
4. **Development Aid**: Helps identify performance bottlenecks during development

### Asset Management

The framework handles various types of development assets:

- **Result Visualizations**: PNG files showing training progress (e.g., `corridor_result.png`)
- **Sample Data**: Temporary files generated during experiments
- **Log Files**: Debug and training output for analysis
- **Archive Files**: Compressed experiment data and backups

Sources: [utils.py:1-35](), [.gitignore:1-89](), [assets/corridor_result.png:1]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)

</details>



This document provides a complete reference for all configuration options and command-line arguments available in the deep-rl-tensorflow framework. These configuration parameters control every aspect of the system including network architecture, training parameters, environment settings, and debugging options.

For information about how these configurations are used during training, see [Core Architecture](#3). For details about specific agent implementations, see [Deep Q-Network Implementation](#4).

## Configuration System Overview

The framework uses TensorFlow's `tf.app.flags` system to manage all configuration parameters. All flags are defined in [main.py:12-74]() and accessed through the global `conf` object created at [main.py:84]().

```mermaid
graph TD
    subgraph "Configuration Flow"
        CLI["Command Line Arguments"]
        TFFlags["tf.app.flags System"]
        ConfObj["conf = flags.FLAGS"]
        
        subgraph "Configuration Categories"
            DQN["DQN Settings<br/>agent_type, double_q<br/>network types"]
            Env["Environment<br/>env_name, observation_dims<br/>action repeat, history"]
            Train["Training<br/>batch_size, learning_rate<br/>epsilon values"]
            Timer["Timing<br/>scale factor<br/>training frequencies"]
            Debug["Debug<br/>display, log_level<br/>random_seed"]
        end
        
        subgraph "System Components"
            Agent["Agent Creation<br/>DeepQ"]
            Network["Network Creation<br/>CNN/MLP"]
            Environment["Environment Setup<br/>Atari/Toy"]
            Session["TensorFlow Session<br/>GPU configuration"]
        end
    end
    
    CLI --> TFFlags
    TFFlags --> ConfObj
    ConfObj --> DQN
    ConfObj --> Env
    ConfObj --> Train
    ConfObj --> Timer
    ConfObj --> Debug
    
    DQN --> Agent
    DQN --> Network
    Env --> Environment
    Debug --> Session
    Train --> Agent
    Timer --> Agent
```

Sources: [main.py:12-84](), [main.py:100-179]()

## Core Algorithm Configuration

These flags control the fundamental Deep Q-Network algorithm behavior and architecture selection.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `agent_type` | string | `'DQN'` | Agent implementation to use. Currently only supports DQN |
| `double_q` | boolean | `False` | Enable Double Q-learning to reduce overestimation bias |
| `network_header_type` | string | `'nips'` | Network architecture: `'mlp'`, `'nature'`, or `'nips'` |
| `network_output_type` | string | `'normal'` | Output layer type: `'normal'` or `'dueling'` |
| `use_gpu` | boolean | `True` | Whether to use GPU acceleration (affects data format) |

The `agent_type` flag determines which agent class is imported and instantiated at [main.py:86-90](). The `double_q` flag is passed to the agent constructor and affects the Q-value calculation method. Network configuration flags control which network classes are instantiated at [main.py:135-168]().

Sources: [main.py:15-19](), [main.py:86-90](), [main.py:135-168]()

## Environment Configuration

These parameters control the reinforcement learning environment setup and observation preprocessing.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `env_name` | string | `'Breakout-v0'` | OpenAI Gym environment name |
| `observation_dims` | string | `'[80, 80]'` | Dimensions for observation preprocessing |
| `history_length` | integer | `4` | Number of stacked frames for temporal information |
| `n_action_repeat` | integer | `1` | Number of times to repeat each action |
| `max_random_start` | integer | `30` | Maximum NOOP actions at episode start |
| `random_start` | boolean | `True` | Whether to use random episode initialization |
| `max_r` | integer | `+1` | Maximum value for reward clipping |
| `min_r` | integer | `-1` | Minimum value for reward clipping |
| `use_cumulated_reward` | boolean | `False` | Whether to use cumulative reward calculation |

Environment selection logic at [main.py:126-133]() uses the `env_name` to determine whether to create a `ToyEnvironment` or `AtariEnvironment`. The `observation_dims` parameter is evaluated as Python code at [main.py:102]().

Sources: [main.py:21-30](), [main.py:102](), [main.py:126-133]()

## Training Parameters

These flags control the training process, including batch sizes, learning rates, and exploration parameters.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `is_train` | boolean | `True` | Training mode (True) vs evaluation mode (False) |
| `batch_size` | integer | `32` | Minibatch size for neural network updates |
| `ep_start` | float | `1.0` | Initial epsilon value for ε-greedy exploration |
| `ep_end` | float | `0.01` | Final epsilon value for ε-greedy exploration |
| `discount_r` | float | `0.99` | Discount factor for future rewards |
| `max_delta` | integer | `None` | Maximum gradient clipping value |
| `min_delta` | integer | `None` | Minimum gradient clipping value |
| `max_grad_norm` | integer | `None` | Maximum gradient norm for clipping |

The training/evaluation mode is determined at [main.py:173-176]() where `agent.train()` or `agent.play()` is called based on the `is_train` flag.

Sources: [main.py:32-41](), [main.py:173-176]()

## Timing and Scale Configuration

The framework uses a scale multiplier system to make large timing values more manageable. Several timing parameters are automatically scaled at [main.py:104-106]().

```mermaid
graph LR
    subgraph "Scale System"
        Scale["scale = 10000"]
        
        subgraph "Base Values"
            MemSize["memory_size = 100"]
            TrainMax["t_train_max = 5000"]
            TargetUpdate["t_target_q_update_freq = 1"]
            LearnStart["t_learn_start = 5"]
        end
        
        subgraph "Scaled Values"
            ScaledMem["memory_size = 1,000,000"]
            ScaledTrain["t_train_max = 50,000,000"]
            ScaledTarget["t_target_q_update_freq = 10,000"]
            ScaledLearn["t_learn_start = 50,000"]
        end
    end
    
    Scale --> MemSize
    Scale --> TrainMax
    Scale --> TargetUpdate
    Scale --> LearnStart
    
    MemSize --> ScaledMem
    TrainMax --> ScaledTrain
    TargetUpdate --> ScaledTarget
    LearnStart --> ScaledLearn
```

| Flag | Type | Default | Scaled | Description |
|------|------|---------|---------|-------------|
| `scale` | integer | `10000` | N/A | Multiplier for timing parameters |
| `t_train_freq` | integer | `4` | No | Frequency of training updates |
| `memory_size` | integer | `100` | Yes | Experience replay buffer size |
| `t_target_q_update_freq` | integer | `1` | Yes | Target network update frequency |
| `t_test` | integer | `1` | Yes | Testing interval |
| `t_ep_end` | integer | `100` | Yes | Steps when epsilon reaches final value |
| `t_train_max` | integer | `5000` | Yes | Maximum training steps |
| `t_learn_start` | float | `5` | Yes | Steps before training begins |
| `learning_rate_decay_step` | float | `5` | Yes | Learning rate decay schedule |

Sources: [main.py:42-53](), [main.py:104-106]()

## Optimizer Configuration

These parameters control the RMSProp optimizer and learning rate scheduling.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `learning_rate` | float | `0.00025` | Initial learning rate |
| `learning_rate_minimum` | float | `0.00025` | Minimum learning rate floor |
| `learning_rate_decay` | float | `0.96` | Learning rate decay factor |
| `decay` | float | `0.99` | RMSProp decay parameter |
| `momentum` | float | `0.0` | RMSProp momentum parameter |
| `gamma` | float | `0.99` | Discount factor (duplicate of discount_r) |
| `beta` | float | `0.01` | RMSProp beta parameter |

Sources: [main.py:55-62]()

## Debug and Development Configuration

These flags control debugging output, reproducibility, and development features.

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `display` | boolean | `False` | Show game screen during training |
| `log_level` | string | `'INFO'` | Logging verbosity level |
| `random_seed` | integer | `123` | Random seed for reproducibility |
| `tag` | string | `''` | Custom tag for model identification |
| `allow_soft_placement` | boolean | `True` | TensorFlow device placement flexibility |

The `random_seed` is applied to both TensorFlow and Python's random module at [main.py:97-98](). The `log_level` is used to configure the Python logger at [main.py:92-94]().

Sources: [main.py:64-71](), [main.py:92-98]()

## Configuration Validation and Processing

The framework performs several preprocessing steps on configuration values:

```mermaid
graph TB
    subgraph "Configuration Processing Pipeline"
        RawFlags["Raw Flag Values"]
        
        subgraph "Preprocessing Steps"
            EvalDims["eval(observation_dims)<br/>String to list conversion"]
            ScaleParams["Scale multiplication<br/>Timing parameters × scale"]
            DataFormat["Data format selection<br/>GPU: NCHW, CPU: NHWC"]
            ModelDir["Model directory creation<br/>Based on configuration hash"]
        end
        
        subgraph "Validation"
            AgentCheck["Agent type validation<br/>Only 'DQN' supported"]
            NetworkCheck["Network type validation<br/>mlp, nature, nips"]
            EnvCheck["Environment detection<br/>Toy vs Atari"]
        end
        
        ProcessedConf["Final Configuration Object"]
    end
    
    RawFlags --> EvalDims
    RawFlags --> ScaleParams
    RawFlags --> DataFormat
    RawFlags --> ModelDir
    
    EvalDims --> AgentCheck
    ScaleParams --> NetworkCheck
    DataFormat --> EnvCheck
    ModelDir --> ProcessedConf
    
    AgentCheck --> ProcessedConf
    NetworkCheck --> ProcessedConf
    EnvCheck --> ProcessedConf
```

Key processing steps include:

1. **Observation dimensions parsing**: [main.py:102]() converts the string representation to a Python list
2. **Scale multiplication**: [main.py:104-106]() applies the scale factor to timing parameters
3. **Data format selection**: [main.py:108-111]() sets NCHW for GPU and NHWC for CPU
4. **Agent validation**: [main.py:86-90]() ensures only supported agent types are used
5. **Network validation**: [main.py:135-168]() validates network header and output types

Sources: [main.py:100-111](), [main.py:86-90](), [main.py:135-168]()

## Common Configuration Patterns

Based on the usage examples in the repository, here are common configuration combinations:

### Basic Atari Training
```bash
python main.py --network_header_type=nature --env_name=Breakout-v0
```

### Double DQN with Dueling Networks
```bash
python main.py --double_q=True --network_output_type=dueling --env_name=Breakout-v0
```

### MLP Debugging Configuration
```bash
python main.py --network_header_type=mlp --network_output_type=normal \
  --observation_dims='[16]' --env_name=CorridorSmall-v5 \
  --t_learn_start=0.1 --learning_rate_decay_step=0.1 \
  --history_length=1 --n_action_repeat=1 --t_ep_end=10 \
  --display=True --learning_rate=0.025
```

Sources: [README.md:37-56]()

## Internal Configuration

The framework also maintains internal configuration that should not be modified directly:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `data_format` | string | `'NCHW'` | TensorFlow tensor data layout format |

This flag is automatically set based on the `use_gpu` setting and controls whether tensors use channels-first (NCHW) or channels-last (NHWC) formatting.

Sources: [main.py:72-74](), [main.py:108-111]()