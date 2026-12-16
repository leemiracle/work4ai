<!-- source: DeepWiki mcp.deepwiki.com · repo Naton1/osrs-pvp-reinforcement-learning · page 1 Overview · fetched 2026-12-07 -->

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

