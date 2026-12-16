<!-- source: DeepWiki mcp.deepwiki.com · repo Naton1/osrs-pvp-reinforcement-learning · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document provides a comprehensive overview of the system architecture for the OSRS PvP Reinforcement Learning project. It details how the primary components interact to enable training and deployment of AI agents for OSRS PvP combat. For more specific information about individual components, refer to [PvP ML System](#2.1) and [Simulation RSPS](#2.2).

## High-Level Architecture Overview

High-Level System Architecture
```mermaid
graph TD
    A["PvP ML System"] -- "Manages during training" --> B["Simulation RSPS"]
    C["Environment Contracts"] -- "Define interactions" --> A
    C -- "Implement interactions" --> B
    A -- "Serves predictions" --> D["Socket-based API"]
    E["Pre-trained Models"] -- "Used by" --> A
```

The system consists of two primary components:

1. **PvP ML System**: A Python-based component that implements reinforcement learning algorithms (specifically PPO), manages the training workflow, and serves model predictions via API.

2. **Simulation RSPS**: A Java-based RuneScape private server that provides the environment for conducting simulated PvP fights, built on a modified version of Elvarg RSPS.

These components are connected through standardized environment contracts that define available actions, observations, and rewards. The system follows a client-server architecture where the ML system orchestrates training while the simulation provides the interactive environment.

Sources: README.md

## Core Component Architecture

Detailed Component Interactions
```mermaid
graph TD
    subgraph "PvP ML System"
        A["TrainingManager"] -- "Uses" --> B["PPO Algorithm"]
        A -- "Communicates with" --> C["EnvironmentClient"]
        D["ModelServer"] -- "Loads" --> E["Pre-trained Models"]
        D -- "Hosts" --> F["SocketAPI"]
    end
    
    subgraph "Simulation RSPS"
        G["EnvironmentServer"] -- "Implements" --> H["Game Mechanics"]
        H -- "Uses" --> I["RegionManager"]
        H -- "Uses" --> J["ObjectManager"]
        H -- "Uses" --> K["CombatManager"]
    end
    
    C -- "Connects to" --> G
    L["Environment Contracts"] -- "Define" --> C
    L -- "Define" --> G
```

### PvP ML System Components

The Python-based ML system contains the following key components:

- **TrainingManager**: Orchestrates the entire training process, including launching and managing the Simulation RSPS instances.
- **PPO Algorithm**: Implements the Proximal Policy Optimization algorithm for training reinforcement learning agents.
- **EnvironmentClient**: Communicates with the Simulation RSPS through a custom protocol defined by environment contracts.
- **ModelServer**: Loads pre-trained models and serves predictions through a socket-based API for real-time use.

### Simulation RSPS Components

The Java-based simulation includes these key components:

- **EnvironmentServer**: Implements the environment interface defined by environment contracts.
- **RegionManager**: Manages collision data and map regions in the game world.
- **ObjectManager**: Handles game objects and their placement in the world.
- **CombatManager**: Implements combat mechanics, including damage calculation, special attacks, and combat styles.

Both components reference the same environment contracts to ensure consistent action and observation spaces across the system.

Sources: README.md, System Architecture Overview Diagram

## Environment Contracts System

Environment Contract Structure
```mermaid
graph TD
    A["Environment Contracts"] --> B["NH Environment (NhEnv.json)"]
    A --> C["Dharok Edge-Style Environment (DharokEnv.json)"]
    A --> D["Custom Environments"]
    
    B -- "Used by" --> E["PvP ML System"]
    B -- "Implemented by" --> F["Simulation RSPS"]
    
    C -- "Used by" --> E
    C -- "Implemented by" --> F
    
    D -- "Used by" --> E
    D -- "Implemented by" --> F
```

Environment contracts are defined in JSON files located in the `contracts/environments` directory. These contracts define the interface between the ML system and the simulation. 

| Contract Component | Description |
|-----------|-------------|
| Actions | Defines all possible actions an agent can take (movement, combat, prayers, gear switches) |
| Observations | Specifies all data the agent can observe (player state, opponent state, world state) |
| Parameters | Environment-specific configuration and constraints |

The system currently supports two primary environments:

1. **NH Environment** (`NhEnv.json`): The primary environment implementing the "No Honor" PvP fighting style
2. **Dharok Edge-Style Environment** (`DharokEnv.json`): A partially implemented test environment

Custom environments can be added by creating new JSON contract files and implementing their functionality in the Simulation RSPS, as described in the README.

Sources: README.md, Line 78-81

## Simulation Component Relationships

Simulation Components Architecture
```mermaid
graph TD
    A["RegionManager"] -- "manages" --> B["Region"]
    C["ObjectManager"] -- "uses" --> D["ObjectDefinition"]
    C -- "places objects in" --> A
    E["SpawnObjectCommand"] -- "utilizes" --> C
    A -- "manages collision" --> F["Game World"]
```

Within the Simulation RSPS, several key components work together to create a realistic environment:

- **RegionManager**: Central component that manages collision data for different regions of the game world
- **Region**: Represents individual map regions with their own collision data
- **ObjectManager**: Handles game objects within the world, including their placement and properties
- **ObjectDefinition**: Defines properties for in-game objects including size, interactions, and appearance
- **SpawnObjectCommand**: Command interface for spawning objects in the game world during runtime

These components work together to create a realistic simulation environment for training the reinforcement learning agents.

Sources: Simulation Components Diagram

## Training Workflow

Training Process Workflow
```mermaid
flowchart LR
    A["Training Configuration (YAML)"] --> B["PvP ML System"]
    B -- "Launches & manages" --> C["Simulation RSPS"]
    C -- "Provides environment" --> B
    D["Environment Contract"] --> B
    D --> C
    B -- "Trains" --> E["ML Model"]
```

The training process follows these steps:

1. **Configuration**: Training parameters are defined in YAML files in the `pvp-ml/config` directory
2. **Environment Setup**: 
   - The PvP ML System launches and initializes the Simulation RSPS
   - Both components load the appropriate environment contract
   - The environment is initialized according to contract specifications
3. **Training Loop**:
   - The agent receives observations from the environment
   - Based on its current policy, the agent selects actions
   - The environment executes actions and returns new observations, rewards, and done signals
   - The PPO algorithm collects experiences and periodically updates the model
4. **Model Output**: Trained models are saved and can be used for evaluation or deployment

This workflow enables efficient training in a controlled environment that accurately simulates OSRS PvP combat.

Sources: README.md, Line 82-89

## Model Serving Architecture

Model Serving Architecture
```mermaid
graph TD
    A["PvP ML System"] -- "Hosts" --> B["Socket-based API"]
    C["Trained Models"] -- "Loaded by" --> A
    B -- "Serves real-time predictions" --> D["API Clients"]
```

Once models are trained, they can be served through a socket-based API for real-time predictions:

1. The PvP ML System loads pre-trained models from the `pvp-ml/models` directory
2. It initializes and starts a socket-based API server
3. Clients connect to the API and send observation data
4. The system processes observations through the neural network model
5. The API returns action predictions to the client

This architecture enables low-latency predictions, which is crucial for real-time applications like OSRS PvP combat. The API can be used for model evaluation or integration with other systems.

Sources: README.md, Line 103-108

## Integration Points

The system provides several integration points for extending functionality:

1. **New Environment Contracts**: Create new JSON contracts in `contracts/environments` to define new training scenarios
2. **Custom Training Configurations**: Define custom training parameters in YAML files in the `pvp-ml/config` directory
3. **Model Evaluation**: Evaluate models using the agent evaluation session functionality described in the README
4. **API Clients**: Develop custom clients that connect to the socket-based API for real-time predictions

These integration points make the system highly extensible and adaptable to different training scenarios and use cases.

Sources: README.md, Line 95-101

---

