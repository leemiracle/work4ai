<!-- source: DeepWiki mcp.deepwiki.com · repo carpedm20/deep-rl-tensorflow · page 3 Core Architecture · fetched 2026-12-07 -->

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

