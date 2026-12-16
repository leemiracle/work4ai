<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/football · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG](CHANGELOG)
- [README.md](README.md)

</details>



This document provides a comprehensive introduction to the Google Research Football (GRF) environment, a reinforcement learning platform designed for training AI agents to play football (soccer). GRF offers a realistic, customizable simulation environment that balances complexity with research usability.

For specific installation instructions, please see [Installation](#2).

## What is Google Research Football?

Google Research Football is an open-source reinforcement learning environment developed by the Google Brain team. It provides a physics-based 3D football simulation that allows researchers to train AI agents in various football scenarios, from basic skills to complete 11-vs-11 matches.

```mermaid
graph TD
    subgraph "GRF Purpose and Applications"
        A["Research Platform"] --> B["Reinforcement Learning Research"]
        A --> C["Multi-agent Coordination"]
        A --> D["Hierarchical Learning"]
        A --> E["Self-play Training"]
        A --> F["Imitation Learning"]
        A --> G["Kaggle Competitions"]
    end
```

Sources: [README.md:3-4](), [README.md:8-12]()

## System Architecture

The GRF environment follows a layered architecture that separates the Python interface from the underlying game engine.

```mermaid
graph TD
    subgraph "User Interface Layer"
        A["gfootball.env"] --> B["football_env.py"]
        B --> C["football_env_core.py"]
        A --> D["Observation Wrappers"]
        A --> E["Scenario Builder"]
        A --> F["Action Sets"]
    end
    
    subgraph "Core Engine Layer"
        G["gameplayfootball C++ Engine"]
        G --> H["GameEnv"]
        H --> I["Match"]
        I --> J["Players & Humanoids"]
        I --> K["Ball Physics"]
        I --> L["Referee"]
        H --> M["Rendering System"]
    end
    
    C <--"Boost.Python Bridge"--> G
    
    subgraph "Interfaces"
        N["OpenAI Gym API"]
        O["State Management API"]
        P["Rendering API"]
    end
    
    A --- N
    A --- O
    A --- P
```

Sources: [README.md:3-4](), [README.md:108-114]()

### Python Interface Layer

The Python layer provides a user-friendly interface for creating, configuring, and interacting with football environments. This layer is compatible with the OpenAI Gym API, making it easily integrated with existing reinforcement learning frameworks.

Key components:
- **Environment API**: Provides methods for creating environments, stepping through simulations, and retrieving observations
- **Observation Wrappers**: Transforms raw observations into various representations suitable for different learning approaches
- **Scenario Builder**: Allows creation of customized football scenarios with different difficulty levels
- **Action Sets**: Defines the available actions that agents can perform

Sources: [README.md:108-110]()

### C++ Game Engine

The core simulation is implemented in C++ for performance, with a Boost.Python bridge connecting it to the Python interface. This engine handles:
- Physics simulation
- Game rules implementation
- Player movement and animations
- Ball dynamics
- Rendering

Sources: [README.md:87-89]()

## Environment Interaction Flow

Agents interact with the GRF environment following a standard reinforcement learning loop:

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Env as "football_env"
    participant Core as "football_env_core"
    participant Engine as "gameplayfootball Engine"
    
    Agent->>Env: reset()
    Env->>Core: reset()
    Core->>Engine: reset(scenario_config)
    Engine-->>Core: initial_observation
    Core-->>Env: processed_observation
    Env-->>Agent: initial_state
    
    loop Each Step
        Agent->>Env: step(action)
        Env->>Core: step(action)
        Core->>Engine: action(team, player_id)
        Core->>Engine: step()
        Engine-->>Core: raw_observation, reward, done, info
        Core-->>Env: processed_observation, reward, done, info
        Env-->>Agent: observation, reward, done, info
    end
```

Sources: [README.md:146-147]()

## Key Features

### Observation System

GRF provides multiple observation formats to support different learning approaches:

```mermaid
graph TD
    subgraph "Observation Types"
        A["Raw Game State"] --> B["simple115 Representation"]
        A --> C["Pixel-based Representation"]
        A --> D["SMM (Simplified Minimap)"]
    end
    
    subgraph "Information Included"
        E["Player Positions/Velocities"]
        F["Ball Position/Velocity"]
        G["Game Mode States"]
        H["Active Player Information"]
        I["Score/Time"]
    end
    
    B --- E
    B --- F
    B --- G
    B --- H
    B --- I
    C --- E
    C --- F
    C --- G
    D --- E
    D --- F
```

Sources: [README.md:109]()

### Action System

The environment supports multiple action sets with varying complexity:

| Action Set | Description | Number of Actions |
|------------|-------------|-------------------|
| `default` | Basic movement and football actions | 19 |
| `v2` | Extended version of default with built-in AI | 20 |
| `full` | Complete set of football actions | 19 |

Sources: [README.md:95-96](), [README.md:150-163]()

### Scenarios

GRF provides a range of built-in scenarios that focus on different aspects of football:

- Academy scenarios for specific skills (e.g., running, passing, shooting)
- Full 11-vs-11 matches with varying difficulty levels
- Custom scenarios for specialized research

For more information on available scenarios, see [Scenarios](#6).

Sources: [README.md:110]()

### Multi-Agent Support

The environment fully supports controlling multiple players simultaneously, enabling research in multi-agent coordination and team play. This can be configured in various ways:

- Single agent controlling all players
- Multiple agents each controlling individual players
- Mix of agent-controlled and built-in AI players

For details on multi-agent configuration, see [Multi-Agent Support](#3.2).

Sources: [README.md:111]()

## Platform Evolution

Since its initial release, GRF has evolved significantly, with the following major milestones:

```mermaid
graph LR
    subgraph "Evolution Timeline"
        A["v1.0 (July 2019)"] --> B["v2.0 (Symmetric Play)"]
        B --> C["v2.5-v2.8 (Kaggle Competition)"]
        C --> D["v2.9+ (Platform Independence)"]
    end
    
    subgraph "Key Improvements"
        E["Multi-agent Support"]
        F["Symmetric Play"]
        G["State Save/Load"]
        H["Dynamic Rendering"]
        I["Cross-platform Support"]
        J["Hardware Acceleration"]
        K["Windows Support"]
        L["Apple Silicon Support"]
    end
    
    A --- E
    B --- F
    B --- G
    B --- H
    C --- J
    D --- I
    D --- K
    D --- L
```

Sources: [CHANGELOG:87-96](), [CHANGELOG:8-21]()

## Using Google Research Football

GRF can be used in various ways, including:

1. **Training RL agents**: Using frameworks like OpenAI Baselines or RLlib
2. **Human play**: Testing scenarios manually with keyboard controls
3. **Research and competitions**: Participating in GRF-based Kaggle competitions
4. **Custom scenarios**: Creating specialized research environments

For usage examples, see [Usage Examples](#5).

Sources: [README.md:116-144](), [README.md:165-177]()

## Related Documentation

- [Environment API](#3): Detailed API documentation
- [Observations & Actions](#3.1): Information about observation and action spaces
- [Installation](#2): Platform-specific installation instructions
- [Game Engine Architecture](#4): Details of the C++ game engine
- [Advanced Features](#6): Information on state management, dumps, and custom scenarios

Sources: [README.md:100-114]()

---

