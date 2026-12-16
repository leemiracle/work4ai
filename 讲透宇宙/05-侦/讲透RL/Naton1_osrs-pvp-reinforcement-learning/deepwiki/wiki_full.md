# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Purpose and Scope

The OSRS PvP Reinforcement Learning project develops AI agents capable of playing Old School RuneScape (OSRS) PvP fights using deep reinforcement learning techniques, specifically Proximal Policy Optimization (PPO). The system focuses on training agents for 'no honor' style PvP combat, commonly found in minigames like Last Man Standing.

For detailed information about the underlying architecture, see [System Architecture](#2). For specifics on the training process, see [Training Workflow](#4).

## System Components

### System Architecture Overview

```mermaid
graph TD
    A["PvP ML System"] -- "Manages during training" --> B["Simulation RSPS"]
    C["Environment Contracts"] -- "Define interactions" --> A
    C -- "Implement interactions" --> B
    A -- "Serves predictions via" --> D["Socket API"]
    E["Trained Models"] -- "Loaded by" --> A
```

Sources: [README.md:7-13]()

The project consists of two primary components that work together through environment contracts:

### 1. PvP ML System

The Python-based machine learning component that:
- Orchestrates the training process
- Launches and manages the simulation environment
- Serves trained models via a socket-based API

Sources: [README.md:60-64]()

### 2. Simulation RSPS

A RuneScape private server that:
- Provides the environment for simulated PvP fights
- Implements the environment contracts
- Manages game world mechanics including collision and object handling

Sources: [README.md:66-69]()

### 3. Environment Contracts

JSON-defined contracts that:
- Specify the action space for agents
- Define observation spaces
- Create a consistent interface between the ML system and simulation

The primary environment is the NH (No Honor) environment, with a partially implemented Dharok Edge-Style environment also available.

Sources: [README.md:72-80]()

## Repository Structure

### Code Organization Diagram

```mermaid
graph TD
    subgraph "Repository Structure"
        A["repository-root/"] --> B["pvp-ml/"]
        A --> C["simulation-rsps/"]
        A --> D["contracts/"]
        
        B --> B1["config/"]
        B --> B2["models/"]
        B --> B3["src/"]
        
        C --> C1["src/"]
        
        D --> D1["environments/"]
        D1 --> D2["NhEnv.json"]
        D1 --> D3["DharokEnv.json"]
    end
```

Sources: [README.md:7-13](), [README.md:72-80]()

## Training Workflow

### Training Process Diagram

```mermaid
flowchart LR
    A["Training Config YAML"] --> B["PvP ML System"]
    B -- "Launches & manages" --> C["Simulation RSPS"]
    C -- "Provides environment state" --> B
    D["Environment Contract"] -- "Defines interface" --> B
    D -- "Implemented by" --> C
    B -- "Produces" --> E["Trained Model"]
    E -- "Evaluated via" --> F["Agent Evaluation Session"]
```

The training process begins with configuration parameters defined in YAML files located in the `pvp-ml/config` directory. These configurations specify hyperparameters, environment settings, and training duration.

Sources: [README.md:83-91]()

## Model Serving Architecture

### API System Diagram

```mermaid
graph TD
    A["PvP ML System"] -- "Hosts" --> B["Socket API"]
    C["Trained Models"] -- "Loaded by" --> A
    B -- "Serves real-time predictions" --> D["Clients"]
```

Trained models can be served through a socket-based API, allowing real-time predictions for clients that need AI decision-making capabilities.

Sources: [README.md:102-108]()

## Simulation Components

### Game World System Diagram

```mermaid
graph TD
    A["RegionManager"] -- "Manages" --> B["Region"]
    C["ObjectManager"] -- "Uses" --> D["ObjectDefinition"]
    C -- "Places objects in" --> A
    E["SpawnObjectCommand"] -- "Utilizes" --> C
    A -- "Manages collision in" --> F["Game World"]
```

The simulation's core components handle critical game mechanics:
- `RegionManager`: Manages collision data for game world regions
- `Region`: Represents individual map sections with collision information
- `ObjectManager`: Handles game objects placement and properties
- `ObjectDefinition`: Defines characteristics of in-game objects

Sources: [README.md:66-69]()

## Environment Contract System

### Environment Types and Interactions

```mermaid
graph TD
    A["Environment Contracts"] --> B["NH Environment"]
    A --> C["Dharok Edge-Style Environment"]
    A --> D["Custom Environments"]
    
    B -- "Used by" --> E["PvP ML"]
    B -- "Implemented by" --> F["Simulation RSPS"]
    
    C -- "Used by" --> E
    C -- "Implemented by" --> F
    
    D -- "Used by" --> E
    D -- "Implemented by" --> F
```

Sources: [README.md:72-80]()

## Key Technical Features

| Feature | Description |
|---------|-------------|
| PPO Algorithm | Proximal Policy Optimization algorithm for reinforcement learning |
| Self-play | Agents improve through playing against previous versions of themselves |
| Environment Contracts | JSON-defined interfaces between ML system and simulation |
| Socket API | Real-time prediction serving for external clients |
| Agent Evaluation | Tools for evaluating trained models in both simulation and live game |

Sources: [README.md:3-5](), [README.md:102-115]()

## Project Results

The most recent model version (FineTunedNh) has demonstrated near-perfect win rates in Last Man Standing in the live game, showing the system's effectiveness in training competitive PvP agents.

Sources: [README.md:18-22]()

---

# Page: System Architecture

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

# Page: PvP ML System

# PvP ML System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document details the PvP ML System, the core reinforcement learning training component of the OSRS PvP Reinforcement Learning project. The PvP ML System manages the training process, interacts with the Simulation RSPS, and serves trained models via a socket-based API. For information about the simulation environment, see [Simulation RSPS](#2.2). For details on how the two systems communicate, see [Environment Contracts](#2.3).

## Overview

The PvP ML System is a Python-based component that serves as the brain of the reinforcement learning project. It implements the Proximal Policy Optimization (PPO) algorithm with self-play techniques to train agents for OSRS PvP combat.

```mermaid
graph TD
    A["PvP ML System"] --> B["Training Module"]
    A --> C["API Server"]
    A --> D["Model Management"]
    A --> E["Environment Interface"]
    
    E -- "Communicates via" --> F["Environment Contracts"]
    B -- "Creates/Updates" --> G["Trained Models"]
    C -- "Loads" --> G
    D -- "Manages" --> G
    
    style A stroke-width:2px
```

**Diagram: PvP ML System High-Level Components**

Sources: README.md:59-64

## System Architecture

The PvP ML System orchestrates the entire training process, from configuration to model evaluation. It interacts with the Simulation RSPS to create a controlled environment for reinforcement learning.

```mermaid
graph TD
    A["PvpMlApi"] -- "Serves model predictions" --> B["Socket API"]
    C["ModelManager"] -- "Loads/manages" --> D["Trained Models"]
    E["TrainingManager"] -- "Orchestrates" --> F["Training Sessions"]
    G["EnvManager"] -- "Communicates with" --> H["Simulation RSPS"]
    I["ConfigurationManager"] -- "Loads" --> J["YAML Configs"]
    
    A -- "Uses" --> C
    E -- "Uses" --> C
    E -- "Uses" --> G
    E -- "Configures via" --> I
    
    subgraph "PvP ML System"
        A
        C
        E
        G
        I
    end
    
    style A stroke-width:2px
    style C stroke-width:2px
    style E stroke-width:2px
    style G stroke-width:2px
```

**Diagram: PvP ML System Internal Architecture**

Sources: README.md:59-64

## Training Workflow

The training process begins with configuration parameters defined in YAML files. The system then launches and manages training sessions that interact with the Simulation RSPS.

```mermaid
flowchart LR
    A["YAML Config"] --> B["ConfigurationManager"]
    B --> C["TrainingManager"]
    C -- "Spawns" --> D["Simulation RSPS Process"]
    C -- "Creates" --> E["Training Environment"]
    E -- "Interacts with" --> D
    C -- "Initializes" --> F["PPO Algorithm"]
    F -- "Updates" --> G["Neural Network Model"]
    C -- "Periodically runs" --> H["Evaluation Sessions"]
    H -- "Measures" --> I["Model Performance"]
    
    style C stroke-width:2px
    style F stroke-width:2px
    style G stroke-width:2px
```

**Diagram: Training Workflow Process**

Sources: README.md:82-91

### Configuration

The system uses YAML configuration files to define training parameters. These configurations specify environment settings, model architecture, PPO algorithm parameters, and evaluation criteria.

Example configuration parameters include:
- Environment name (e.g., "NhEnv")
- Training iterations
- Learning rate
- Network architecture
- Self-play settings
- Evaluation frequency

Sources: README.md:83-89

### Environment Interface

The PvP ML System communicates with the Simulation RSPS through a standardized environment interface. This interface:

1. Sends actions to the simulation
2. Receives observations from the simulation
3. Processes rewards based on the game state
4. Handles episode resets and terminations

The interface is defined by environment contracts that specify the action and observation spaces.

Sources: README.md:71-81

## Model Serving

Once trained, models can be served through a socket-based API for real-time predictions.

```mermaid
graph TD
    A["Client"] -- "Sends observation" --> B["Socket API"]
    B -- "Routes request" --> C["PvpMlApi"]
    C -- "Loads model" --> D["ModelManager"]
    D -- "Retrieves" --> E["Trained Model"]
    E -- "Performs inference" --> F["Action Prediction"]
    F -- "Returns to" --> C
    C -- "Responds with action" --> B
    B -- "Delivers action" --> A
    
    style B stroke-width:2px
    style C stroke-width:2px
    style D stroke-width:2px
```

**Diagram: Model Serving Architecture**

Sources: README.md:102-108

### API Usage

The API allows external systems to obtain predictions from trained models without needing to understand the underlying machine learning implementation. Clients send the current game state observation and receive recommended actions in return.

Sources: README.md:102-108

## Model Evaluation

The system includes functionality for evaluating trained models. Evaluation can be performed against:

1. Baseline agents with scripted behavior
2. Previous versions of the model (to measure improvement)
3. Human players in the simulation environment

Evaluation metrics include win rate, damage dealt/received, and other performance indicators.

Sources: README.md:109-116

## Agent Capabilities

The most successful model trained with this system (FineTunedNh) has demonstrated remarkable performance in the real game, maintaining a near-perfect win rate in Last Man Standing (LMS), primarily losing only due to the inherent randomness of the game.

Sources: README.md:19-33

## Adding New Environments

The PvP ML System supports training on custom-defined environments. To add a new environment:

1. Define the environment contract in JSON format
2. Update the simulation to implement the environment
3. Create or modify a training configuration to use the new environment

Sources: README.md:93-100

## Technical Implementation

The PvP ML System is implemented in Python, leveraging popular machine learning libraries. The system launches and manages the Java-based Simulation RSPS during training through subprocess management.

Sources: README.md:59-64

---

# Page: Simulation RSPS

# Simulation RSPS

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Overview

The Simulation RSPS is a critical component of the OSRS PvP Reinforcement Learning project that provides a simulated game environment for training AI agents. Built on top of the Elvarg RSPS, this platform enables the execution of simulated PvP fights under controlled conditions, providing a consistent training environment for the reinforcement learning algorithms. For information about the training system that uses this simulation, see [PvP ML System](#2.1).

This document covers the architecture of the Simulation RSPS, its key components, and how it interacts with the broader system to facilitate AI training for Old School RuneScape PvP combat.

Sources: [README.md:67-70]()

## Architecture

The Simulation RSPS is structured to provide a realistic simulation of OSRS gameplay with a focus on PvP combat. The system architecture includes several key components that manage different aspects of the game world.

```mermaid
graph TD
    subgraph "Simulation RSPS"
        A["SimulationServer"] --> B["ObjectManager"]
        A --> C["RegionManager"]
        A --> D["EntityManager"]
        A --> E["EnvironmentManager"]
        
        C --> F["Region"]
        B --> G["ObjectDefinition"]
        D --> H["Player"]
        D --> I["NPC"]
        E --> J["EnvironmentHandler"]
    end
```

The Simulation RSPS architecture consists of several managers that handle different aspects of the game environment:

1. **SimulationServer**: The core class that initializes and coordinates all components
2. **ObjectManager**: Handles in-game objects and their interactions
3. **RegionManager**: Manages map regions and collision data
4. **EntityManager**: Controls player and NPC entities
5. **EnvironmentManager**: Implements the environment contracts and interfaces with the PvP ML system

Sources: [README.md:67-70]()

## Integration with PvP ML System

The Simulation RSPS is launched and managed by the PvP ML system during training. The integration between these components is critical for effective agent training.

```mermaid
sequenceDiagram
    participant PML as "PvP ML System"
    participant ENV as "Environment Contract"
    participant SIM as "Simulation RSPS"
    
    Note over PML,SIM: Training Initialization
    
    PML->>SIM: Launch simulation
    PML->>SIM: Configure environment (based on contract)
    
    loop Training Episode
        PML->>SIM: Request observation
        SIM->>PML: Return observation
        PML->>PML: Process observation
        PML->>SIM: Send action
        SIM->>SIM: Execute action
        SIM->>PML: Return reward
    end
    
    Note over PML,SIM: Episode Complete
    
    PML->>SIM: Reset environment
```

During training:

1. The PvP ML system launches the Simulation RSPS
2. The systems communicate through environment contracts that define actions and observations
3. The ML system requests observations, sends actions, and receives rewards from the simulation
4. The simulation executes the requested actions and calculates rewards based on in-game outcomes

Sources: [README.md:12-14]()

## Environment Implementation

The Simulation RSPS implements the environment contracts defined in the project. These contracts specify the available actions, observations, and reward structures for different PvP scenarios.

```mermaid
graph TD
    subgraph "Environment Contract System"
        A["Environment Contract"] --> B["NH Environment"]
        A --> C["Dharok Edge-Style Environment"]
        A --> D["Custom Environments"]
    end
    
    subgraph "Simulation Implementation"
        E["EnvironmentManager"] --> F["NH Environment Handler"]
        E --> G["Dharok Environment Handler"]
        E --> H["Custom Environment Handlers"]
        
        F --> I["NhEnvironmentHandler"]
        G --> J["DharokEnvironmentHandler"]
    end
    
    B -.implements.-> F
    C -.implements.-> G
    D -.implements.-> H
```

Each environment contract specifies:

- Available actions (e.g., equipment switching, prayer activation, special attacks)
- Observation space (e.g., player states, opponent states, game state)
- Reward structure (e.g., damage dealt, damage taken, successful prayers)

The Simulation RSPS implements handlers for each environment type, translating the abstract actions and observations into concrete game mechanics.

Sources: [README.md:72-81]()

## Game World Components

The Simulation RSPS includes several key components that manage the game world and enable realistic PvP scenarios.

### Region and Collision Management

```mermaid
graph TD
    A["RegionManager"] --> B["Region"]
    B --> C["Collision Map"]
    B --> D["Object Map"]
    A --> E["Global Collision Data"]
    
    F["Movement Handler"] --> A
    G["Pathfinding System"] --> A
```

The region system manages the game world's physical space:

- **RegionManager**: Handles loading and managing different regions of the game world
- **Region**: Represents a specific area of the map with its collision data
- **Collision Map**: Stores information about where entities can and cannot move
- **Pathfinding**: Uses collision data to determine valid paths for entity movement

Sources: [README.md:67-70]()

### Object Management

```mermaid
graph TD
    A["ObjectManager"] --> B["ObjectDefinition"]
    A --> C["Object Spawn Registry"]
    A --> D["Object State Tracker"]
    
    E["SpawnObjectCommand"] --> A
    F["RemoveObjectCommand"] --> A
    
    A --> G["RegionManager"]
    G --> H["Update Collision Data"]
```

The object system handles game objects within the world:

- **ObjectManager**: Central system for managing all in-game objects
- **ObjectDefinition**: Contains properties and behaviors of different object types
- **Object Commands**: Allow the spawning and removal of objects in the game world
- **Region Integration**: Updates collision data when objects are added or removed

Sources: [README.md:67-70]()

## PvP Fight Simulation

The core purpose of the Simulation RSPS is to provide realistic PvP fights for agent training. The system simulates various aspects of OSRS combat:

### Combat Mechanics

| Mechanic | Description | Implementation |
|----------|-------------|----------------|
| Combat Styles | Different attack styles affect accuracy and damage | Combat style selection affects hit calculations |
| Prayer | Protection prayers reduce damage | Prayer state checked during damage calculation |
| Special Attacks | Unique weapon special attacks | Special attack mechanics implemented for weapons |
| Equipment Switching | Changing gear during combat | Real-time equipment changes with appropriate delays |
| Movement | Positioning during combat | Pathfinding with collision detection |
| Tick System | OSRS 0.6-second tick system | Synchronized game loop simulating the tick system |

### Training Scenarios

The simulation supports various training scenarios through its environment contracts:

1. **NH (No Honor) Environment**: The primary environment focused on bridging/tribrid combat
2. **Dharok Edge-Style Environment**: A test environment for Dharok-based PvP
3. **Custom Environments**: Support for additional combat styles through new environment definitions

Sources: [README.md:78-80]()

## Adding New Environments

The Simulation RSPS supports extending its capabilities through new environment definitions:

1. Implement the environment contract in JSON format
2. Create an environment handler in the Simulation RSPS
3. Update or create training configurations to use the new environment

This extensibility allows for training AI agents on a wide variety of OSRS PvP styles beyond the pre-configured environments.

```mermaid
flowchart TD
    A["Define Environment Contract"] --> B["Create JSON Contract File"]
    B --> C["Implement Environment Handler"]
    C --> D["Register Handler in EnvironmentManager"]
    D --> E["Create Training Configuration"]
    E --> F["Train Model Using New Environment"]
```

Sources: [README.md:94-100]()

## Testing and Evaluation

The Simulation RSPS not only serves as a training platform but also provides a means to evaluate trained models:

1. Set up the PvP ML project
2. Start the Simulation RSPS server
3. Connect to the server via an RSPS client
4. Start an agent evaluation session for the model

This allows for testing model performance in a controlled environment before deploying to the live game.

Sources: [README.md:110-116]()

---

# Page: Environment Contracts

# Environment Contracts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



Environment Contracts define the interface between the PvP ML System and the Simulation RSPS in the OSRS PvP Reinforcement Learning project. These contracts specify how the two core components interact during the training and evaluation of AI agents for Old School RuneScape PvP combat.

For details about the PvP ML System itself, see [PvP ML System](#2.1). For information about the Simulation RSPS, see [Simulation RSPS](#2.2).

## Purpose and Function

Environment Contracts serve as a formal specification that bridges the reinforcement learning system and the game simulation. They define:

1. **Action Space**: The set of actions an agent can take in the game environment
2. **Observation Space**: The information the agent can perceive from the game state
3. **Environment Parameters**: Configuration settings for the environment

These contracts ensure that both the ML system and the simulation have a consistent understanding of the reinforcement learning environment, enabling effective training and evaluation.

```mermaid
graph TD
    EnvContracts["Environment Contracts (JSON)"] -- "Define interactions" --> PVPML["PvP ML System"]
    EnvContracts -- "Implement interactions" --> SimRSPS["Simulation RSPS"]
    
    PVPML -- "Uses contract to understand" --> ActionSpace["Action Space"]
    PVPML -- "Uses contract to interpret" --> ObsSpace["Observation Space"]
    
    SimRSPS -- "Implements contract by providing" --> ObsSpace
    SimRSPS -- "Implements contract by accepting" --> ActionSpace
```

Sources: [README.md:72-76]()

## Contract Implementation

Environment Contracts are defined in JSON files located in the `contracts/environments` directory. These JSON files specify the structure of the action and observation spaces, along with any environment-specific parameters.

```mermaid
graph LR
    ContractsDir["contracts/environments/"] --> NhEnvJson["NhEnv.json"]
    ContractsDir --> DharokEnvJson["DharokEnv.json"]
    
    NhEnvJson -- "used by" --> PVPML["PvP ML System"]
    NhEnvJson -- "implemented by" --> NhEnv["NH Environment in Simulation"]
    
    DharokEnvJson -- "used by" --> PVPML
    DharokEnvJson -- "implemented by" --> DharokEnv["Dharok Environment in Simulation"]
```

Sources: [README.md:77-80]()

## Existing Environment Contracts

The project currently includes two environment contracts:

1. **NH Environment (`NhEnv.json`)**: The primary environment for No Honor PvP fights, which is the main focus of the project.

2. **Dharok Edge-Style Environment (`DharokEnv.json`)**: A partially implemented test environment focusing on a different PvP style.

Each contract defines the specific actions and observations relevant to that style of PvP combat.

| Environment | Description | Status |
|-------------|-------------|--------|
| NH Environment | Primary fighting style with gear switching, prayer flicking, and complex mechanics | Fully implemented |
| Dharok Edge-Style | Simplified PvP style focused on Dharok equipment and edge-style fighting | Partially implemented |

Sources: [README.md:78-80]()

## Contract Structure

While the exact structure varies by environment type, environment contracts typically contain:

1. **Action definitions**: Specify what actions the agent can take (e.g., attack with a specific weapon, eat food, switch prayers)
2. **Observation definitions**: Specify what game state information is available to the agent (e.g., health, opponent position, equipped items)
3. **Environment parameters**: Configuration details such as combat area dimensions, available items, etc.

These contracts are loaded by both the PvP ML System and the Simulation RSPS to ensure they have the same understanding of the training environment.

Sources: [README.md:72-75]()

## Training Workflow with Environment Contracts

During the training process, Environment Contracts play a crucial role in facilitating the interaction between the PvP ML System and the Simulation RSPS:

```mermaid
sequenceDiagram
    participant ML as "PvP ML System"
    participant RSPS as "Simulation RSPS"
    
    Note over ML,RSPS: "Both components reference the same Environment Contract"
    
    ML->>RSPS: "Initialize environment according to contract"
    
    loop "Training"
        ML->>RSPS: "Take action (defined in contract)"
        RSPS->>ML: "Return observation (defined in contract)"
        ML->>ML: "Update agent"
    end
```

1. The PvP ML System reads the environment contract to understand what actions it can take and what observations it will receive.
2. The Simulation RSPS implements the contract, ensuring it responds to the specified actions and provides the defined observations.
3. The contract serves as the "agreement" between these two components, enabling them to work together effectively.

Sources: [README.md:12-13]()

## Creating New Environments

Developers can extend the system by creating new environments:

```mermaid
flowchart TD
    CreateContract["Create Environment Contract JSON"] --> ImplementRSPS["Implement in Simulation RSPS"]
    CreateContract --> ConfigML["Configure PvP ML to Use Contract"]
    ImplementRSPS --> StartTraining["Start Training"]
    ConfigML --> StartTraining
```

To create a new environment:

1. Define a new JSON contract in the `contracts/environments` directory
2. Implement the environment in the Simulation RSPS
3. Update the training configuration to use the new environment by setting the `env-name` parameter

This extensibility allows for training agents in various PvP scenarios beyond the default NH environment.

Sources: [README.md:95-100]()

## Benefits of the Contract System

The Environment Contracts system provides several key benefits:

1. **Decoupling**: The ML system and simulation can be developed independently as long as they adhere to the contract.
2. **Extensibility**: New environments can be added without modifying the core training system.
3. **Consistency**: Ensures that both components have the same understanding of the environment.
4. **Documentation**: The contracts serve as self-documenting specifications of what each environment provides.

With this design, the Environment Contracts system enables the modular development of new training scenarios while maintaining a consistent interface between the ML system and the simulation.

Sources: [README.md:72-100]()

---

# Page: Game World Systems

# Game World Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Purpose and Scope

This document provides an overview of the game world systems within the Simulation RSPS component of the OSRS PvP Reinforcement Learning project. These systems create the fundamental environmental structure where AI agents train and interact. For information about the broader system architecture, see [System Architecture](#2), or for detailed explanations of specific subsystems, see [Region and Collision System](#3.1) and [Object Management System](#3.2).

## Core Game World Components

The game world systems in the Simulation RSPS create a realistic simulation environment that accurately represents Old School RuneScape's spatial dynamics and interaction rules. These systems are essential for AI agent training as they provide the physical constraints and environmental context within which combat occurs.

```mermaid
graph TD
    A["Game World"] --> B["RegionManager"]
    A --> C["ObjectManager"]
    B -- "manages collection of" --> D["Region"]
    D -- "contains" --> E["Collision Data"]
    C -- "references" --> F["ObjectDefinition"]
    C -- "places objects in" --> B
    G["SpawnObjectCommand"] -- "utilizes" --> C
    B -- "provides collision data for" --> H["Movement Systems"]
```

**Diagram: Core Game World Component Relationships**

Sources: README.md

## Region Management System

The Region Management System divides the game world into discrete regions, each containing collision data that determines where entities can move. This system is crucial for spatial organization and performance optimization within the simulation.

```mermaid
flowchart TD
    A["RegionManager"] -- "loads and indexes" --> B["Regions"]
    B -- "contains" --> C["Collision Matrix"]
    C -- "defines" --> D["Walkable Tiles"]
    C -- "defines" --> E["Blocked Tiles"]
    A -- "provides methods" --> F["isRegionOccupied()"]
    A -- "provides methods" --> G["getClipping()"]
    A -- "provides methods" --> H["addObjectClipping()"]
    A -- "provides methods" --> I["removeObjectClipping()"]
```

**Diagram: Region Management System Structure**

The RegionManager acts as the central authority for collision data across the game world, providing methods to query and modify the walkability of specific coordinates. Each Region contains a collision matrix that defines where players and NPCs can move within that section of the game world.

Sources: README.md

## Collision System

The collision system determines whether movement to specific tiles is possible, preventing entities from walking through obstacles. This system is essential for realistic movement constraints during combat training.

```mermaid
graph TD
    A["RegionManager"] -- "houses" --> B["Collision Data Structure"]
    B -- "contains flags for" --> C["Wall Obstacles"]
    B -- "contains flags for" --> D["Full Blocking Obstacles"]
    B -- "contains flags for" --> E["Walkable Tiles"]
    F["Movement Processing"] -- "checks against" --> B
    G["Object Placement"] -- "updates" --> B
    H["Character Movement"] -- "validates against" --> B
```

**Diagram: Collision System Components**

The collision data is typically represented as a matrix of flags that indicate the passability of each tile. Different bit flags in these values represent different types of blocking, such as:

- Directional walls (north, south, east, west)
- Complete obstacles
- Special interaction zones

Sources: README.md

## Object Management System

The Object Management System handles game objects within the world, including their creation, placement, and properties. These objects can affect gameplay by blocking movement, providing interaction points, or creating strategic terrain features.

```mermaid
flowchart TD
    A["ObjectManager"] -- "manages" --> B["Game Objects"]
    A -- "uses" --> C["ObjectDefinition"]
    C -- "defines properties" --> D["Size"]
    C -- "defines properties" --> E["Interaction Options"]
    C -- "defines properties" --> F["Collision Properties"]
    G["SpawnObjectCommand"] -- "creates objects via" --> A
    A -- "updates collision via" --> H["RegionManager"]
    A -- "provides methods" --> I["register()"]
    A -- "provides methods" --> J["deregister()"]
    A -- "provides methods" --> K["getObjectWithId()"]
```

**Diagram: Object Management System Architecture**

The ObjectManager maintains a registry of all objects in the game world, handling object spawning and despawning. Each object has an associated ObjectDefinition that specifies its attributes and behavior. The SpawnObjectCommand interface allows for programmatic creation of objects, which is particularly useful for setting up specific training scenarios.

Sources: README.md

## System Interaction Example: PvP Training Arena

The following diagram illustrates how these game world systems interact to create a functioning PvP training arena:

```mermaid
sequenceDiagram
    participant TS as Training System
    participant RM as RegionManager
    participant OM as ObjectManager
    participant CS as Collision System
    participant Agent as AI Agent

    TS->>RM: Initialize regions for arena
    TS->>OM: Spawn obstacles and barriers
    OM->>RM: Update collision data for objects
    RM->>CS: Provide updated walkability matrix
    
    Agent->>CS: Check if move to (x,y) is possible
    CS->>Agent: Return movement validity
    Agent->>OM: Interact with object (if applicable)
    OM->>RM: Update collision if object state changes
```

**Diagram: System Interaction in PvP Training**

When setting up a training scenario, the system:
1. Initializes the appropriate regions for the combat arena
2. Spawns necessary objects (obstacles, barriers, etc.)
3. Updates collision data to reflect the current environment
4. Allows AI agents to navigate and interact within these constraints

This integration ensures the simulation closely mirrors the actual game's mechanics, enabling effective training that transfers to the real OSRS environment.

Sources: README.md

## Role in Training Process

The game world systems are critical to the reinforcement learning process because they:

1. Provide realistic spatial constraints that agents must learn to navigate
2. Create tactical opportunities through environment interaction
3. Ensure that trained behaviors will transfer effectively to the real game
4. Allow for consistent, repeatable training scenarios

The fidelity of these systems to the actual OSRS game mechanics is what enables agents trained in the simulation to perform effectively in the real game, as demonstrated by the high win rates achieved in actual gameplay.

Sources: README.md

---

# Page: Region and Collision System

# Region and Collision System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Purpose and Scope

The Region and Collision System is a critical component of the Simulation RSPS that manages the game world's spatial organization and movement restrictions. This system defines how entities interact with the game environment, including where players can move and how objects affect navigation. It serves as the foundation for realistic movement simulation within the training environment for AI agents.

For information about how objects are added to and managed within regions, see [Object Management System](#3.2).

## System Overview

The Region and Collision System divides the game world into discrete regions, each containing its own collision data. This design allows for efficient spatial queries and collision detection, essential for accurate pathfinding and movement simulation.

```mermaid
graph TD
    subgraph "Region and Collision System"
        A["RegionManager"] -- "manages" --> B["Region"]
        B -- "contains" --> C["CollisionMap"]
        A -- "provides collision data to" --> D["Game World"]
        E["Player"] -- "movement validated by" --> A
        F["ObjectManager"] -- "updates collision via" --> A
    end
```

**Diagram: High-level Region and Collision System Architecture**

Sources: System architecture diagrams

## Core Components

### RegionManager

The RegionManager is the central coordinator of the region system. It maintains a collection of all regions in the game world, handles region loading and unloading, and provides methods for collision queries.

Key responsibilities:
- Managing the loading and unloading of regions
- Providing collision data for movement validation
- Coordinating updates to region collision data when objects are added or removed
- Translating between world coordinates and region-local coordinates

### Region

A Region represents a fixed-size portion of the game world, typically 64×64 tiles. Each region contains its own collision data and is responsible for:
- Storing collision flags for each tile within its boundaries
- Providing collision query methods for specific coordinates
- Managing height-specific collision data (for multi-level areas)

```mermaid
classDiagram
    class RegionManager {
        -Map~Integer, Region~ regions
        +getRegion(int regionId)
        +getCollisionMap(int x, int y, int z)
        +addObjectToRegion(GameObject object)
        +removeObjectFromRegion(GameObject object)
    }
    
    class Region {
        -int regionId
        -int regionX
        -int regionY
        -CollisionMap[] collisionMaps
        +getCollisionMap(int z)
        +markObject(GameObject object)
        +unmarkObject(GameObject object)
    }
    
    class CollisionMap {
        -int[][] flags
        +isFlagged(int x, int y, int flag)
        +flag(int x, int y, int flag)
        +unflag(int x, int y, int flag)
    }
    
    RegionManager -- Region : manages
    Region -- CollisionMap : contains
```

**Diagram: Region System Class Structure**

Sources: System architecture diagrams

## Collision Data Representation

Collision data is stored as a grid of flags for each tile in a region. These flags represent different types of movement restrictions.

### Collision Flags

The system uses bitwise flags to represent different types of collisions, allowing multiple collision types to be combined efficiently.

| Flag Name | Description |
|-----------|-------------|
| BLOCK_NORTH | Blocks movement to the north |
| BLOCK_EAST | Blocks movement to the east |
| BLOCK_SOUTH | Blocks movement to the south |
| BLOCK_WEST | Blocks movement to the west |
| BLOCKED | Completely blocks the tile |
| DECORATION | Represents a decorative object (may not block movement) |
| OBJECT | Represents a solid object |
| WALL | Represents a wall |

### Coordinate System

The system uses multiple coordinate representations to manage regions efficiently:

| Coordinate Type | Description | Range |
|-----------------|-------------|-------|
| Absolute coordinates | Position in the entire game world | X, Y: 0-16383 |
| Region coordinates | ID of a specific region | X, Y: 0-255 |
| Local coordinates | Position within a specific region | X, Y: 0-63 |

The conversion between these coordinate systems is handled by utility methods in the RegionManager.

```mermaid
graph TD
    A["World Coordinates<br>(X,Y,Z)"] -- "convert to region id" --> B["Region ID<br>(regionX, regionY)"]
    A -- "convert to local coords" --> C["Local Coordinates<br>(localX, localY, z)"]
    B -- "lookup in region map" --> D["Region Instance"]
    C -- "access collision at" --> E["Collision Flag"]
    D -- "contains" --> E
```

**Diagram: Coordinate System and Region Lookup Process**

Sources: System architecture diagrams

## Integration with Game World Systems

The Region and Collision System integrates with several other components of the simulation to provide a comprehensive movement and navigation system.

```mermaid
graph TD
    A["RegionManager"] -- "collision queries" --> B["Player Movement Handler"]
    A -- "collision updates" --> C["PathFinding"]
    D["ObjectManager"] -- "registers objects" --> A
    E["SpawnObjectCommand"] -- "uses" --> D
    F["NPC Movement"] -- "uses" --> A
    G["Combat System"] -- "uses for line of sight" --> A
```

**Diagram: Region System Integration with Other Components**

Sources: System architecture diagrams

### Object Registration Process

When objects are added to the game world, they must update the collision data in the appropriate region:

```mermaid
sequenceDiagram
    participant Command as SpawnObjectCommand
    participant ObjMgr as ObjectManager
    participant RegMgr as RegionManager
    participant Region as Region
    participant CollMap as CollisionMap
    
    Command->>ObjMgr: spawnObject(object)
    ObjMgr->>RegMgr: addObjectToRegion(object)
    RegMgr->>RegMgr: getRegion(regionId)
    RegMgr->>Region: markObject(object)
    Region->>Region: getCollisionMap(z)
    Region->>CollMap: flag(x, y, objectFlags)
```

**Diagram: Object Registration Sequence**

Sources: System architecture diagrams

## Role in AI Training

The Region and Collision System plays a crucial role in the AI training process by:

1. **Enforcing Movement Realism**: Ensures that AI agents operate under the same movement constraints as human players
2. **Simulating Obstacles**: Teaches agents to navigate around obstacles and use terrain strategically
3. **Combat Positioning**: Enables realistic positioning tactics during combat situations
4. **Environment Variety**: Allows for training in different environment layouts with varying collision patterns

This realism is essential for developing AI agents that can transfer their learned skills to the actual game environment.

## Implementation Considerations

### Performance Optimization

The Region and Collision System implements several optimizations to ensure efficient processing:

1. **Region Caching**: Frequently accessed regions are cached to reduce loading time
2. **Lazy Loading**: Regions are loaded only when needed, reducing memory usage
3. **Flag Compression**: Collision flags use bitwise operations for efficient storage
4. **Spatial Partitioning**: The region-based approach allows for quick spatial lookups

### Collision Detection Process

When checking if a movement is valid, the system follows this general process:

```mermaid
flowchart TD
    A["Start Movement Check"] --> B{"Is destination in bounds?"}
    B -- "Yes" --> C["Get source and destination regions"]
    B -- "No" --> D["Movement Invalid"]
    C --> E{"Check tile collision flags"}
    E -- "No collision" --> F["Movement Valid"]
    E -- "Collision detected" --> D
    F --> G["Update entity position"]
```

**Diagram: Collision Detection Process Flow**

Sources: System architecture diagrams

## Conclusion

The Region and Collision System provides a foundation for realistic movement and spatial interactions within the simulation environment. Its efficient implementation of collision detection and region management enables the AI agents to learn in an environment that accurately reflects the constraints and opportunities present in the actual game.

By dividing the game world into manageable regions and implementing a flag-based collision system, the simulation achieves both performance and realism—crucial factors for effective reinforcement learning in a complex game environment like OSRS PvP combat.

---

# Page: Object Management System

# Object Management System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Purpose and Scope

This document describes the Object Management System within the Simulation RSPS component of the OSRS PvP Reinforcement Learning project. The system is responsible for handling game objects in the simulated OSRS world, including their creation, modification, and removal. It also manages object definitions and properties that determine how objects behave and interact with players and the environment.

For information about region management and collision detection, see [Region and Collision System](#3.1).

## Overview

The Object Management System plays a crucial role in creating a realistic training environment for reinforcement learning agents. It manages all in-game objects such as barriers, walls, obstacles, and interactive elements that agents must navigate around or interact with during PvP combat scenarios.

```mermaid
graph TD
    subgraph "Object Management System"
        A["ObjectManager"] -- "manages" --> B["Game Objects"]
        A -- "uses" --> C["ObjectDefinition"]
        D["SpawnObjectCommand"] -- "utilizes" --> A
        E["Object Spawning Events"] -- "trigger" --> A
    end
    
    subgraph "External Systems"
        F["RegionManager"] -- "receives object data" --> A
        A -- "places objects in" --> F
        G["Game World"] -- "contains" --> B
    end
```

Title: Object Management System Overview

Sources: README.md

## Core Components

The Object Management System consists of several interconnected components that work together to manage game objects within the simulation environment.

### ObjectManager

The ObjectManager serves as the central controller for all object-related operations in the simulation. It handles:
- Object registration and deregistration
- Object state management
- Coordination with the RegionManager for object placement
- Processing of object-related commands

### ObjectDefinition

ObjectDefinition provides the blueprint for each type of object in the game world, containing:
- Object identifiers
- Physical properties (size, solid status)
- Interaction options
- Appearance information
- Behavior specifications

### Game Objects

Game objects are the actual instances placed in the world that players can see and interact with. Each object:
- References an ObjectDefinition
- Has a specific location (x, y, z coordinates)
- Maintains a rotation/facing direction
- May have custom properties specific to that instance

```mermaid
classDiagram
    class ObjectManager {
        -Map~Integer, GameObject~ objects
        +spawnObject(GameObject object)
        +despawnObject(GameObject object)
        +getObject(Position position)
        +getObjectsInRegion(int regionId)
    }

    class ObjectDefinition {
        -int id
        -String name
        -int[] modelIds
        -boolean solid
        -boolean impenetrable
        -boolean interactive
        -boolean obstructsGround
        +getName()
        +isSolid()
        +isImpenetrable()
    }

    class GameObject {
        -int id
        -Position position
        -int type
        -int face
        -ObjectDefinition definition
        +getId()
        +getPosition()
        +getDefinition()
    }

    class SpawnObjectCommand {
        +execute(Player player, String[] args)
    }

    ObjectManager --> "0..*" GameObject : manages
    GameObject --> "1" ObjectDefinition : references
    SpawnObjectCommand --> ObjectManager : uses
```

Title: Core Components of the Object Management System

Sources: README.md

## Object Lifecycle Management

Objects in the game world follow a specific lifecycle that is managed by the ObjectManager.

### Spawning Objects

Objects can be spawned through several mechanisms:
1. Pre-defined map data loaded during region initialization
2. Dynamic spawning via commands or game events
3. Temporary objects created during gameplay

The spawning process typically involves:
1. Creating a GameObject instance with appropriate properties
2. Registering the object with the ObjectManager
3. Updating the collision map in the RegionManager
4. Notifying clients about the new object

### Despawning Objects

When objects need to be removed:
1. The ObjectManager deregisters the object
2. Collision data is updated in the RegionManager
3. Clients are notified to remove the object from their view

```mermaid
sequenceDiagram
    participant Command as SpawnObjectCommand
    participant Manager as ObjectManager
    participant Object as GameObject
    participant Definition as ObjectDefinition
    participant Region as RegionManager
    
    Command->>Manager: spawnObject(id, position, type, face)
    Manager->>Definition: getDefinition(id)
    Definition-->>Manager: objectDefinition
    Manager->>Object: create(id, position, type, face, definition)
    Manager->>Manager: register(object)
    Manager->>Region: markObject(object)
    Note over Region: Updates collision map
    Manager-->>Command: objectSpawned confirmation
```

Title: Object Spawning Sequence

Sources: README.md

## Integration with Other Systems

The Object Management System integrates closely with several other components of the simulation environment.

### Integration with Region System

Objects exist within regions of the game world and affect collision:
- When an object is spawned, the ObjectManager notifies the RegionManager
- RegionManager updates the collision map based on the object's properties
- Objects with the "solid" or "impenetrable" properties block movement

### Integration with Player Interactions

Objects can be interacted with by players and AI agents:
- Interactive objects provide options when clicked
- Objects may have specific behavior when interacted with
- Some objects can be manipulated, moved, or destroyed

```mermaid
graph TD
    subgraph "Game Systems Integration"
        A["ObjectManager"] -- "updates collision data" --> B["RegionManager"]
        A -- "provides interaction options" --> C["Player Interaction System"]
        A -- "processes" --> D["Object Commands"]
        E["Environment Contract"] -- "defines available objects" --> A
    end
    
    subgraph "Data Flow"
        F["Object Data"] -- "loaded into" --> A
        A -- "updates" --> G["Game State"]
        H["Object Events"] -- "trigger changes in" --> A
    end
```

Title: Object Management System Integration

Sources: README.md

## Object Configuration and Placement

Objects in the simulated world are configured and placed strategically to create realistic combat arenas for the reinforcement learning agents.

### Object Configuration

The simulation supports different object configurations based on the environment contract being used:
- NH Environment: Objects placed to simulate Last Man Standing arena
- Dharok Edge-Style Environment: Objects configured for edge-style PvP
- Custom Environments: Flexible object placement based on training requirements

### Strategic Object Placement

Objects are placed to:
- Create obstacles that require navigation and positioning
- Provide line-of-sight blockers for ranged/magic attacks
- Create specific combat scenarios for training
- Simulate realistic PvP environments from the actual game

```mermaid
graph TD
    subgraph "Object Placement System"
        A["Environment Contract"] -- "defines" --> B["Arena Layout"]
        B -- "specifies" --> C["Object Placement"]
        D["Object Configuration"] -- "determines" --> C
        C -- "implemented by" --> E["ObjectManager"]
    end
    
    subgraph "Environmental Types"
        F["NH Environment"] --> A
        G["Dharok Environment"] --> A
        H["Custom Environments"] --> A
    end
    
    subgraph "Object Types"
        I["Barriers"] --> D
        J["Obstacles"] --> D
        K["Interactive Elements"] --> D
    end
```

Title: Object Configuration and Placement Process

Sources: README.md

## Technical Implementation Considerations

The Object Management System in the OSRS PvP Reinforcement Learning project has been implemented with several technical considerations to ensure efficient simulation and training.

### Performance Optimization

- Objects are indexed spatially for quick lookup
- Collision updates are optimized to minimize recalculation
- Object visibility is managed based on player position

### Memory Management

- Object instances are pooled and reused when possible
- Object definitions are cached to reduce memory footprint
- Region-based loading ensures only necessary objects are in memory

### Thread Safety

Since the simulation may be accessed by multiple components simultaneously:
- Object operations are thread-safe
- Synchronized access to shared object data
- Atomic operations for critical object updates

## Summary

The Object Management System is a critical component of the Simulation RSPS that enables realistic environment simulation for training reinforcement learning agents. It handles the full lifecycle of game objects, from definition to spawning and interaction, while integrating with other systems like the Region Manager to create a coherent game world.

By providing a realistic and configurable object environment, the system contributes significantly to the quality of the training data generated for the PvP ML system, ultimately improving the performance of the trained AI agents in real OSRS PvP scenarios.

Sources: README.md

---

# Page: Training Workflow

# Training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document explains the step-by-step process of training reinforcement learning models for Old School RuneScape PvP combat, from initial configuration to model evaluation. For information about using trained models in applications, see [Model Serving](#5), and for evaluating trained models, see [Model Evaluation](#6).

## Overview

The training workflow in this system involves coordinating the PvP ML component and the Simulation RSPS to create a reinforcement learning environment where agents can be trained to master PvP combat techniques. This process is primarily orchestrated by the PvP ML system, which launches and manages the simulation during training.

### Training Workflow Overview

```mermaid
flowchart LR
    A["Training Configuration (YAML)"] --> B["PvP ML System"]
    B -- "Launches & Manages" --> C["Simulation RSPS"]
    C -- "Provides Environment" --> B
    D["Environment Contract (JSON)"] --> B
    D --> C
    B -- "Trains" --> E["ML Model (PPO)"]
```

Sources: [README.md:7-13](), [README.md:82-91]()

## Training Configuration

The training process begins with configuration parameters defined in YAML files. These files specify crucial details for the training process, including environment selection, model architecture, and training hyperparameters.

### Configuration Structure

```mermaid
graph TD
    A["YAML Configuration File"] --> B["Training Parameters"]
    B --> C["env-name (Environment Selection)"]
    B --> D["Model Architecture Parameters"]
    B --> E["Learning Rate & Hyperparameters"]
    B --> F["Evaluation Settings"]
```

The system comes with several pre-defined configuration files in the `pvp-ml/config` directory, which can be customized to create new models with different characteristics. The `env-name` parameter is particularly important as it determines which environment contract will be used for training.

Sources: [README.md:84-88](), [README.md:100]()

## Training Job Initialization

Starting a training job involves setting up the PvP ML project according to its installation instructions and then launching the training process with the selected configuration.

### Training Initialization Sequence

```mermaid
sequenceDiagram
    participant "User" as U
    participant "PvpMLTraining" as PML
    participant "YAML Config" as YC
    participant "EnvironmentContract" as EC
    participant "SimulationRSPS" as RSPS
    
    U->>PML: Start training job
    PML->>YC: Load configuration
    PML->>EC: Load environment contract
    Note over EC: JSON file from contracts/environments
    PML->>PML: Initialize PPO algorithm
    PML->>RSPS: Launch simulation server
    RSPS->>EC: Implement environment contract
    RSPS->>RSPS: Initialize game environment
    RSPS->>PML: Ready signal
    PML->>PML: Begin training loop
```

The PvP ML system is responsible for launching and managing the Simulation RSPS during training, establishing a controlled environment where agents can learn PvP tactics through reinforcement learning.

Sources: [README.md:62-64](), [README.md:89-91]()

## Training Execution

During the training process, the system uses Proximal Policy Optimization (PPO) and self-play techniques to develop effective PvP agents.

### Training Process Flow

```mermaid
graph TD
    A["PvP ML System"] -->|"Manages"| B["Simulation RSPS"]
    B -->|"Provides Environment State"| A
    A -->|"Takes Actions"| B
    
    A -->|"Collects"| C["Experience Data"]
    C -->|"Used for"| D["PPO Training"]
    
    D -->|"Updates"| E["Agent Policy"]
    E -->|"Used in"| F["Self-Play Training"]
    
    G["Environment Contract"] --> A
    G --> B
    
    F -->|"Evaluates against"| H["Baseline Agent"]
    H -->|"Calculates"| I["Win Rate Metrics"]
    
    I -->|"Feedback Loop"| D
```

The environment contract defines the action and observation spaces, ensuring consistent interaction between the PvP ML system and the Simulation RSPS. During training, the agent's performance is periodically evaluated against a baseline to track progress.

Sources: [README.md:3-5](), [README.md:38-40]()

## Training Output and Model Evaluation

After sufficient training iterations, the process produces a trained model that can be evaluated and deployed.

### Model Output and Evaluation Paths

```mermaid
graph TD
    A["Training Process"] --> B["Trained Model"]
    
    B --> C["Evaluation Methods"]
    C --> D["Agent Evaluation Session on Simulation"]
    C --> E["Win Rate Metrics Against Baseline"]
    C --> F["LMS Performance in Real Game"]
    
    B --> G["Deployment Options"]
    G --> H["Serve via Socket-based API"]
    G --> I["Use in OSRS Client Plugin"]
```

The training process outputs models like `FineTunedNh` (located in the `pvp-ml/models` directory), which have demonstrated exceptional performance in both the simulation environment and the actual game.

Sources: [README.md:20-22](), [README.md:109-114]()

## Complete End-to-End Workflow

The following diagram illustrates the complete training workflow from configuration to deployment:

### End-to-End Training Workflow

```mermaid
graph TD
    A["Define Training Configuration in YAML"] --> B["Start Training Job"]
    B --> C["Load Environment Contract"]
    C --> D["Launch Simulation RSPS"]
    
    D --> E["Training Loop"]
    E --> F["Collect Experience Data"]
    F --> G["Train Model using PPO"]
    G --> H["Self-Play Training"]
    H --> I["Evaluate Against Baseline"]
    
    I -->|"Continue Training"| E
    I -->|"Training Complete"| J["Trained Model"]
    
    J --> K["Serve Model via Socket API"]
    J --> L["Evaluate on Simulation"]
    J --> M["Optional: Evaluate in Real Game"]
```

The successful execution of this workflow has resulted in models that maintain near-perfect win rates in competitive scenarios like Last Man Standing (LMS) in the actual game.

Sources: [README.md:82-91](), [README.md:20-22]()

## Adding a New Environment

The system supports training on custom environments beyond the pre-existing ones (NH Environment and Dharok Edge-Style Environment). Adding a new environment involves:

1. Creating a new environment contract in `contracts/environments`
2. Implementing the environment in the Simulation RSPS
3. Creating or updating a training configuration to use the new environment

This modular design allows for training agents in various PvP scenarios with different equipment, abilities, and objectives.

Sources: [README.md:94-100]()

---

# Page: Model Serving

# Model Serving

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



## Purpose and Scope

This document details the Model Serving component of the OSRS PvP Reinforcement Learning project. It focuses on how trained reinforcement learning models are served through a socket-based API to provide real-time predictions to clients. For information about training these models, see [Training Workflow](#4), and for evaluating them, see [Model Evaluation](#6).

## Overview

The Model Serving system allows trained reinforcement learning models to be deployed and utilized by clients in real-time. It provides a bridge between the trained models and applications that need AI decision-making capabilities for OSRS PvP combat.

```mermaid
graph TD
    A["PvpMlApi"] -- "Hosts" --> B["Socket-based API"]
    C["Trained Models (.zip)"] -- "Loaded by" --> A
    B -- "Serves real-time predictions" --> D["Clients"]
    A -- "Uses" --> E["Environment Contracts"]
    E -- "Defines" --> F["Action/Observation Space"]
```

Sources: README.md

## Architecture Components

The Model Serving architecture consists of three primary components that work together to deliver predictions:

1. **API Server**: Hosts the socket-based API endpoints that clients connect to
2. **Model Manager**: Loads and manages trained reinforcement learning models
3. **Prediction Engine**: Processes incoming observations and generates action predictions

```mermaid
flowchart LR
    A["Client"] -- "1. Send observation" --> B["API Server"]
    B -- "2. Forward observation" --> C["Model Manager"]
    C -- "3. Request prediction" --> D["Prediction Engine"]
    D -- "4. Return action" --> C
    C -- "5. Format response" --> B
    B -- "6. Send action" --> A
    
    E["Trained Model"] -- "Loaded at startup" --> D
    F["Environment Contract"] -- "Defines format" --> B
```

Sources: README.md

## Using the Model Serving API

The Model Serving API is exposed as a socket-based interface that clients can connect to for real-time predictions. When connected, clients can send observations of the game state and receive recommended actions from the trained model.

### API Setup Process

To serve a trained model via the API:

1. Set up the pvp-ml project according to its README
2. Run the pvp-ml API server
3. Connect a client to the API socket

The API server will load the specified model(s) and begin serving predictions upon request.

Sources: README.md

## Technical Implementation

The Model Serving system uses a socket-based approach to enable real-time, low-latency communication between the model and clients. This design choice allows for:

1. **Low latency**: Critical for real-time gaming applications
2. **Persistent connections**: Maintaining state between requests
3. **Flexible integration**: Clients can be written in any language supporting socket connections

### Data Exchange Format

The Model Serving API uses a standardized format for data exchange that is based on the environment contracts. This ensures that observations and actions are consistently formatted across the entire system.

```mermaid
graph TD
    subgraph "API Server"
        A["Socket Listener"] --> B["Request Parser"]
        B --> C["Model Interface"]
        C --> D["Response Formatter"]
        D --> A
    end
    
    subgraph "Client"
        E["Game State Observer"] --> F["Socket Client"]
        F --> G["Action Executor"]
    end
    
    F -- "Observation JSON" --> A
    D -- "Action JSON" --> F
    
    H["Environment Contract"] -- "Defines schema" --> B
    H -- "Defines schema" --> D
    H -- "Defines schema" --> E
    H -- "Defines schema" --> G
```

Sources: README.md

## Integration with Training System

The Model Serving component is designed to work seamlessly with models produced by the training system. Models trained using the PvP ML system can be directly loaded into the serving API without conversion or modification.

```mermaid
flowchart LR
    subgraph "Training System"
        A["Training Process"] --> B["Trained Model (.zip)"]
    end
    
    subgraph "Model Serving"
        C["Model Loader"] --> D["API Server"]
    end
    
    B -- "Direct loading" --> C
    
    E["Environment Contract"] -- "Used by" --> A
    E -- "Used by" --> D
```

Sources: README.md

## Example Client Workflow

A typical client workflow for interacting with the Model Serving API follows these steps:

1. Connect to the socket API
2. Gather observations from the game environment
3. Format observations according to the environment contract
4. Send observations to the API
5. Receive predicted actions
6. Execute actions in the game environment
7. Repeat steps 2-6 for continuous operation

### Sample Data Flow

Below is a conceptual view of the data exchange between client and server:

| Step | Client | Server |
|------|--------|--------|
| 1 | Connect to socket | Accept connection |
| 2 | Gather game observations | - |
| 3 | Format observations to JSON | - |
| 4 | Send observations | Receive observations |
| 5 | - | Process through model |
| 6 | - | Generate action predictions |
| 7 | Receive action predictions | Send action predictions |
| 8 | Execute actions | - |
| 9 | Return to step 2 | Return to step 4 |

Sources: README.md

## Deployment Considerations

When deploying the Model Serving system, consider the following:

1. **Hardware requirements**: Ensure sufficient computational resources for model inference
2. **Latency concerns**: Position the API server close to clients for minimal latency
3. **Scaling**: For multiple clients, consider load balancing across multiple API instances
4. **Security**: Implement appropriate authentication if exposed beyond local environment

## Conclusion

The Model Serving component provides a critical bridge between trained reinforcement learning models and client applications. By using a socket-based API approach, it enables real-time predictions for OSRS PvP combat decisions, allowing the AI agent to be used effectively in various scenarios.

For information on how to evaluate the performance of served models, refer to the [Model Evaluation](#6) documentation.

Sources: README.md

---

# Page: Model Evaluation

# Model Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/youtube-thumbnail.png](assets/youtube-thumbnail.png)

</details>



This document explains how to evaluate trained reinforcement learning models within the OSRS PvP simulation environment. Model evaluation allows you to test the performance of trained agents before deploying them in real-world scenarios. For information about serving models via API, see [Model Serving](#5).

## Overview of Model Evaluation

Model evaluation in this system allows you to assess how well a trained reinforcement learning agent performs in PvP combat scenarios. The evaluation process involves running the agent against predefined opponents in the simulation environment and collecting performance metrics.

```mermaid
flowchart LR
    A["Trained Model"] --> B["Agent Evaluation Session"]
    C["Simulation RSPS"] <--> B
    D["RSPS Client"] <--> C
    B --> E["Performance Metrics"]
```
**Diagram: Model Evaluation Workflow**

Sources: [README.md:111-116]()

## Agent Evaluation Session

An agent evaluation session is a controlled environment where a trained reinforcement learning model is connected to the simulation RSPS to engage in PvP combat against either scripted baseline opponents or human players. This provides a way to measure the model's performance in a realistic setting without affecting the real game.

```mermaid
graph TD
    A["AgentEvaluationSession"] -- "loads" --> B["Trained Model"]
    A -- "connects to" --> C["Simulation RSPS"]
    A -- "instantiates" --> D["Agent"]
    D -- "makes decisions using" --> B
    D -- "takes actions in" --> C
    E["RSPS Client"] -- "provides human opponent via" --> C
    A -- "collects" --> F["Evaluation Metrics"]
```
**Diagram: Agent Evaluation Session Components**

Sources: [README.md:111-116]()

## Evaluation Setup Process

Setting up a model evaluation session requires several steps, including configuring both the ML component and the simulation environment.

### Prerequisites

1. Set up the pvp-ml project
2. Set up and start the simulation-rsps server
3. Connect to the server via a RSPS client

### Starting an Evaluation Session

Once the prerequisites are met, you can start an agent evaluation session for your trained model. This involves running the evaluation script from the pvp-ml project, which will:

1. Load the specified trained model
2. Connect to the running simulation server
3. Create an agent that uses the model for decision-making
4. Enable the agent to participate in PvP combat within the simulation

```mermaid
sequenceDiagram
    participant User
    participant PvpML as "PvP ML System"
    participant Model as "Trained Model"
    participant Server as "Simulation RSPS"
    participant Client as "RSPS Client"
    
    User->>PvpML: Start evaluation session
    PvpML->>Model: Load model
    PvpML->>Server: Connect to server
    PvpML->>PvpML: Initialize agent with model
    
    loop Evaluation Matches
        Server->>Client: Player connects
        Client->>Server: Player actions
        Server->>PvpML: Game state observations
        PvpML->>Model: Process observations
        Model->>PvpML: Action predictions
        PvpML->>Server: Agent actions
        Server->>Server: Process combat
        Server->>PvpML: Match results
    end
    
    PvpML->>User: Evaluation metrics
```
**Diagram: Evaluation Session Sequence**

Sources: [README.md:111-116]()

## Evaluation Metrics

During evaluation, the system collects several performance metrics to assess the model's effectiveness:

| Metric | Description |
|--------|-------------|
| Win Rate | Percentage of matches won by the agent |
| Fight Duration | Average time taken to complete a fight |
| Damage Dealt | Total and average damage inflicted on opponents |
| Damage Taken | Total and average damage received from opponents |
| Action Distribution | Frequency of different actions taken by the agent |
| Resource Efficiency | How efficiently the agent uses resources (food, potions) |

These metrics provide insights into the agent's combat effectiveness, strategic decision-making, and overall performance.

Sources: [README.md:29-30]()

## Real-World Performance Correlation

The evaluation metrics from the simulation environment have been shown to correlate well with performance in the real game. As noted in the README, the FineTunedNh model maintained a near-perfect win rate in LMS (Last Man Standing) in the real game, primarily losing only due to the inherent randomness of the game.

### Example Evaluation Results

The README shows an example of evaluation session stats displayed in a plugin interface, demonstrating the model's performance metrics collected during live gameplay:

- High win rate against real players
- Performance in competitive environments like LMS and PvP Arena
- Reaching top rankings in PvP Arena (#1 on highscores)

Sources: [README.md:29-34](), [README.md:41-48]()

## Using Evaluation Results

The results of model evaluation can be used for:

1. **Model Selection**: Comparing different models to select the best performing one
2. **Hyperparameter Tuning**: Identifying which training configurations produce the most effective agents
3. **Model Improvement**: Pinpointing weaknesses in model behavior that require additional training
4. **Deployment Readiness**: Determining whether a model is ready for use in real gameplay scenarios

## Evaluating Against Different Opponents

The system supports evaluation against various opponent types:

### Scripted Baseline Opponents

These opponents follow predefined strategies and serve as a consistent benchmark for measuring agent performance improvements over time.

```mermaid
graph LR
    A["Agent Evaluation"] -- "evaluates" --> B["Trained Model"]
    B -- "plays against" --> C["Scripted Baseline"]
    C -- "implements" --> D["Fixed Strategy"]
    A -- "measures" --> E["Win Rate"]
```
**Diagram: Evaluation Against Baseline**

Sources: [README.md:38-39]()

### Human Players

The system also allows for evaluation against human players connecting to the simulation server via a RSPS client. This provides a more dynamic and unpredictable evaluation scenario.

### Self-Play Evaluation

Models can be evaluated against instances of themselves or against previous versions, enabling measurement of improvement over training iterations.

## Conclusion

Model evaluation is a critical component of the OSRS PvP Reinforcement Learning system, providing quantitative measurements of model performance in realistic combat scenarios. The evaluation process bridges the gap between training and deployment, ensuring that only well-performing models are used in real gameplay situations.

For more information on the training process that generates these models, see the [Training Workflow](#4) documentation. To learn how to serve trained models via API for use in applications, refer to the [Model Serving](#5) documentation.