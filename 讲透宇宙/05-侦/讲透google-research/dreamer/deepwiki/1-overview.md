<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/dreamer · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides an introduction to the Dreamer reinforcement learning system, a model-based agent that learns behaviors through latent imagination rather than direct environment interaction. Dreamer achieves substantial sample efficiency improvements over model-free approaches by learning and planning in the compact latent space of a learned world model.

For detailed implementation of specific components, see [Core Architecture](#3) for the three-component model design, [Control System](#4) for agent execution and planning, and [Getting Started](#2) for training instructions.

## Purpose and Core Innovation

Dreamer implements a fundamentally different approach to reinforcement learning by separating learning from environment interaction. Instead of learning directly from real environment steps, Dreamer learns a world model that can simulate future states, then trains action and value models entirely within imagined trajectories in latent space.

The system consists of three main components that operate in a learned latent representation:

| Component | Purpose | Training Method |
|-----------|---------|----------------|
| World Model | Predicts future latent states | Reconstruction loss on real experience |
| Value Model | Estimates state values | Bellman consistency on imagined trajectories |
| Action Model | Selects optimal actions | Gradient ascent through imagined value estimates |

This architecture enables the agent to learn long-horizon behaviors while requiring significantly fewer environment interactions than traditional model-free approaches.

**Sources:** [README.md:12-39]()

## System Architecture

The following diagram shows the high-level architecture mapping natural language concepts to specific code entities:

```mermaid
graph TB
    subgraph "Environment Interface"
        ENV["Environment<br/>(dm_control, gym)"]
        BATCHENV["TFBatchEnv<br/>PyBatchEnv"]
    end
    
    subgraph "Agent Control - dreamer.control"
        MPCAGENT["MPCAgent"]
        PLANNER["CEM/Policy Planner"]
        SIMULATION["simulation.run()"]
    end
    
    subgraph "Core Models - dreamer.models"
        RSSM["RSSM<br/>(Recurrent State-Space Model)"]
        BASECELL["Base RNN Cell"]
    end
    
    subgraph "Neural Networks - dreamer.networks"
        CONV["Convolutional<br/>(encoder/decoder)"]
        FEEDFORWARD["Feed-Forward<br/>(action/value heads)"]
    end
    
    subgraph "Training Infrastructure"
        TRAINSCRIPT["dreamer.scripts.train"]
        CONFIGS["dreamer.scripts.configs"]
        OBJECTIVES["dreamer.scripts.objectives"]
    end
    
    ENV --> BATCHENV
    BATCHENV --> SIMULATION
    SIMULATION --> MPCAGENT
    MPCAGENT --> PLANNER
    MPCAGENT --> RSSM
    
    RSSM --> BASECELL
    RSSM --> CONV
    RSSM --> FEEDFORWARD
    
    TRAINSCRIPT --> CONFIGS
    TRAINSCRIPT --> OBJECTIVES
    CONFIGS --> MPCAGENT
    CONFIGS --> RSSM
```

**Sources:** [README.md:30-39]()

## Latent Imagination Process

Dreamer's key innovation is learning through "latent imagination" - a process where the agent trains its action and value models by simulating trajectories in the learned latent space rather than requiring real environment steps.

```mermaid
flowchart LR
    subgraph "Real Experience Collection"
        REALENV["Real Environment"]
        ENCODER["World Model Encoder"]
        EXPERIENCE["Experience Buffer"]
    end
    
    subgraph "World Model Training"
        WORLDMODEL["RSSM World Model"]
        DECODER["Reconstruction Decoder"]
        LATENTSPACE["Compact Latent Space"]
    end
    
    subgraph "Imagination Training"
        IMAGINATION["Imagined Trajectories"]
        VALUEMODEL["Value Model Training"]
        ACTIONMODEL["Action Model Training"]
    end
    
    subgraph "Execution"
        POLICY["Trained Policy"]
        ACTIONS["Selected Actions"]
    end
    
    REALENV --> ENCODER
    ENCODER --> EXPERIENCE
    EXPERIENCE --> WORLDMODEL
    WORLDMODEL --> DECODER
    WORLDMODEL --> LATENTSPACE
    
    LATENTSPACE --> IMAGINATION
    IMAGINATION --> VALUEMODEL
    IMAGINATION --> ACTIONMODEL
    
    VALUEMODEL --> POLICY
    ACTIONMODEL --> POLICY
    POLICY --> ACTIONS
    ACTIONS --> REALENV
```

This process allows Dreamer to learn complex behaviors with substantially fewer environment interactions, as most learning happens through simulated experience in the efficient latent representation.

**Sources:** [README.md:34-39]()

## Package Structure

Dreamer is organized into six core submodules, each handling a specific aspect of the system:

```mermaid
graph TD
    DREAMER["dreamer/__init__.py"]
    
    subgraph "Core Components"
        CONTROL["dreamer.control<br/>MPCAgent, Planning, Simulation"]
        MODELS["dreamer.models<br/>Base, RSSM"]
        NETWORKS["dreamer.networks<br/>Convolutional, Feed-Forward"]
    end
    
    subgraph "Utilities"
        DISTRIBUTIONS["dreamer.distributions<br/>OneHot, TanhNormal"]
        TRAINING["dreamer.training<br/>Training Logic"]
        TOOLS["dreamer.tools<br/>Development Utilities"]
    end
    
    subgraph "Scripts"
        SCRIPTS["dreamer.scripts<br/>train, configs, tasks, objectives"]
    end
    
    DREAMER --> CONTROL
    DREAMER --> MODELS
    DREAMER --> NETWORKS
    DREAMER --> DISTRIBUTIONS
    DREAMER --> TRAINING
    DREAMER --> TOOLS
    DREAMER --> SCRIPTS
    
    CONTROL -.-> MODELS
    CONTROL -.-> NETWORKS
    MODELS -.-> NETWORKS
    SCRIPTS -.-> CONTROL
    SCRIPTS -.-> MODELS
```

For detailed information about package organization and module relationships, see [Package Structure](#1.1).

**Sources:** Based on system analysis and README.md structure

## Key Characteristics

Dreamer provides several important capabilities that distinguish it from other reinforcement learning approaches:

- **Sample Efficiency**: Learns behaviors using substantially fewer environment episodes than model-free agents
- **Long-Horizon Planning**: Can learn complex, multi-step behaviors through latent imagination
- **Modular Architecture**: Clean separation between world modeling, value estimation, and action selection
- **Multi-Domain Support**: Works across visual control tasks, Atari games, and 3D environments
- **Planning Integration**: Supports both learned policies and explicit planning algorithms like Cross-Entropy Method (CEM)

The system can be configured for different domains through the parameter system in `dreamer.scripts.configs` and supports various planning strategies through the `dreamer.control` module.

**Sources:** [README.md:12-17](), [README.md:77-87]()

## Training Entry Points

Dreamer provides a unified training interface through the `dreamer.scripts.train` module, which accepts JSON parameters to configure different experimental setups:

```bash
python3 -m dreamer.scripts.train --logdir ./logdir/control \
  --params '{defaults: [dreamer], tasks: [walker_run]}'
```

The training system supports multiple domains including continuous control, discrete action spaces (Atari), and 3D environments, with hyperparameters defined in `dreamer.scripts.configs` and task definitions in `dreamer.scripts.tasks`.

For complete training instructions and configuration options, see [Getting Started](#2).

**Sources:** [README.md:51-75]()

---

