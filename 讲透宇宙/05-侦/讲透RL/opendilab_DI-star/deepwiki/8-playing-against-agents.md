<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 8 Playing Against Agents · fetched 2026-12-07 -->

# Playing Against Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page guides you through the process of running trained DI-star agents and playing against them. It covers how to set up the environment, download necessary models, and run different game modes including human versus agent, agent versus agent, and agent versus bot matchups. For information about training your own agents, see [Training Pipeline](#3) or [Small-Scale Training Guide](#6).

## System Overview

The DI-star platform provides a straightforward interface for playing against or testing pre-trained StarCraft II agents. This system allows for real-time interaction with trained models in various configurations.

```mermaid
graph TD
    subgraph "Play System Components"
        A["play.py Module"] --> B["Game Controller"]
        B --> C["SC2 Instance Manager"]
        
        D["Model Loader"] --> E["Agent Instance"]
        
        F["Game Config"] --> B
        
        C --> G["SC2 Instance 1"]
        C --> H["SC2 Instance 2"]
        
        E --> G
        
        I["Human Input"] --> H
    end
    
    subgraph "Models"
        J["RL Models"] --> D
        K["SL Models"] --> D
    end
```

Sources: [README.md:93-109]()

## Prerequisites

Before playing against agents, ensure you have completed the following setup steps:

1. **Hardware Requirements**: 
   - GPU with CUDA support is recommended for optimal real-time performance
   - CPU-only mode is available but may experience latency

2. **StarCraft II Installation**:
   - Install StarCraft II version 4.10.0 (compatible with the trained models)
   - Set the game to lowest picture quality for better performance

3. **DI-star Installation**:
   - Clone and install the DI-star repository following the instructions in the [Installation and Setup](#2) page

4. **Model Download**:
   - Download one or more pre-trained models using the download script

```bash
python -m distar.bin.download_model --name rl_model
```

Sources: [README.md:70-89]()

## Available Models

DI-star provides multiple pre-trained models with different characteristics and playstyles:

| Model Name | Type | Skill Level | Playstyle Characteristics |
|------------|------|------------|---------------------------|
| `sl_model` | Supervised Learning | Diamond | Trained on human replays |
| `rl_model` | Reinforcement Learning | Master/Grandmaster | Default RL model, balanced style |
| `Abathur` | Reinforcement Learning | Master/Grandmaster | Prefers mutalisk-based strategies |
| `Brakk` | Reinforcement Learning | Master/Grandmaster | Specializes in lingbane rush tactics |
| `Dehaka` | Reinforcement Learning | Master/Grandmaster | Focuses on roach/ravager compositions |
| `Zagara` | Reinforcement Learning | Master/Grandmaster | Prefers roach rush strategies |

Sources: [README.md:83-89]()

## System Architecture for Playing Against Agents

The diagram below illustrates the architecture of the play system, showing how different components interact when a human plays against an agent:

```mermaid
flowchart TD
    subgraph "Human Player"
        A["Human Input"] --> B["SC2 Client"]
    end
    
    subgraph "DI-star Play System"
        C["distar.bin.play Module"] --> D["Game Controller"]
        D --> E["SC2 Instance Manager"]
        
        F["Model Loader"] --> G["Agent Instance"]
        H["Game Config"] --> D
        
        E --> I["SC2 Instance 1\n(Agent)"]
        E --> J["SC2 Instance 2\n(Human)"]
        
        G --> I
        J <--> B
    end
    
    subgraph "Models"
        K["Pre-trained Models"] --> F
    end
```

Sources: [README.md:94-109]()

## Game Modes

DI-star provides three main game modes for interacting with trained agents.

### Human vs Agent

This mode allows you to play directly against a trained DI-star agent:

```bash
python -m distar.bin.play
```

When running this command:
1. Two StarCraft II instances will launch
2. The first instance will be controlled by the agent (default: RL model)
3. You will control the second instance as a normal StarCraft II game

Additional options:
- `--cpu`: Run on CPU instead of GPU (not recommended due to latency)
- `--model1 <model_name>`: Specify a different model for the agent

```mermaid
sequenceDiagram
    participant Human as "Human Player"
    participant SC2_Human as "SC2 Instance (Human)"
    participant Controller as "Game Controller"
    participant Agent as "DI-star Agent"
    participant SC2_Agent as "SC2 Instance (Agent)"
    
    Human->>SC2_Human: Input commands
    SC2_Human->>Controller: Update game state
    Controller->>SC2_Agent: Sync game state
    SC2_Agent->>Agent: Provide observations
    Agent->>Agent: Process with neural network
    Agent->>SC2_Agent: Execute actions
    SC2_Agent->>Controller: Update game state
    Controller->>SC2_Human: Sync game state
    SC2_Human->>Human: Display results
```

Sources: [README.md:94-104]()

### Agent vs Agent

This mode lets you watch two DI-star agents play against each other:

```bash
python -m distar.bin.play --game_type agent_vs_agent
```

Configuration options:
- `--model1 <model_name>`: Specify the model for the first agent
- `--model2 <model_name>`: Specify the model for the second agent

This mode is useful for:
- Comparing different agent models and strategies
- Observing high-level play without human input
- Studying agent decision-making processes

Sources: [README.md:106-109]()

### Agent vs Bot

This mode pits a DI-star agent against the built-in StarCraft II elite bot:

```bash
python -m distar.bin.play --game_type agent_vs_bot
```

This mode is useful for:
- Benchmarking agent performance against standard AI
- Testing agent adaptability to predetermined strategies
- Observing how the agent handles non-learning opponents

Sources: [README.md:111-115]()

## Model Selection and Behavior

Each pre-trained model in DI-star exhibits different strategic preferences and behaviors. The selection of models allows for varying gameplay experiences.

```mermaid
graph TD
    subgraph "Model Selection System"
        A["distar.bin.play"] --> B["Model Loader"]
        B --> C["Model Selection"]
        C --> D["RL Models"]
        C --> E["SL Models"]
        
        D --> F["Default RL"]
        D --> G["Abathur"]
        D --> H["Brakk"]
        D --> I["Dehaka"]
        D --> J["Zagara"]
        
        F --> K["Master/GM Level\nBalanced Style"]
        G --> L["Mutalisk\nSpecialist"]
        H --> M["Lingbane Rush\nSpecialist"]
        I --> N["Roach/Ravager\nSpecialist"]
        J --> O["Roach Rush\nSpecialist"]
        
        E --> P["SL Model"]
        P --> Q["Diamond Level\nHuman-like Style"]
    end
```

Sources: [README.md:83-89]()

## Technical Implementation Details

The play functionality is implemented through several key components:

1. **Game Controller**: Manages the StarCraft II instances and synchronizes game states between them
2. **Model Loader**: Loads the specified pre-trained models and prepares them for inference
3. **Agent Instance**: Processes game observations and produces actions using the loaded model
4. **SC2 Instance Manager**: Handles communication with the StarCraft II API and game instances

The system uses TCP/IP communication to connect with StarCraft II instances, requiring proper network configuration to function correctly.

Sources: [README.md:66-115]()

## Common Issues and Troubleshooting

When playing against agents, you may encounter some common issues:

1. **Connection Loss**: In rare cases, the two StarCraft II instances may lose connection, causing the agent to stop issuing actions. If this occurs, restart the game.

2. **Performance Issues**: 
   - Ensure StarCraft II is set to the lowest graphic settings
   - Using a GPU with CUDA is highly recommended for real-time performance
   - CPU-only mode may experience significant latency

3. **Version Compatibility**: The models are optimized for StarCraft II version 4.10.0. Using other versions may lead to unexpected behavior or errors.

Sources: [README.md:100-104]()

## Playing with Custom Agents

If you've trained your own agent or want to use a custom agent implementation, you can use it in the play system by:

1. Ensuring your agent follows the agent structure outlined in the [Agent Architecture](#4.4) page
2. Specifying the path to your custom model with the `--model1` or `--model2` parameters

For creating custom agents, refer to the [Agent Architecture](#4.4) page for more detailed information.

Sources: [README.md:118-124]()