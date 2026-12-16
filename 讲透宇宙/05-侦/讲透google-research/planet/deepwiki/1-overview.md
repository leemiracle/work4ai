<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/planet · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



This document introduces PlaNet (Deep Planning Network), a model-based reinforcement learning system for learning control policies from pixel observations. This overview covers the system's purpose, high-level architecture, and key components to provide context for the detailed documentation in subsequent sections.

For specific installation instructions, see [Installation and Setup](#1.1). For getting started with training, see [Quick Start Guide](#1.2). For detailed configuration options, see [Configuration System](#2).

## What is PlaNet

PlaNet is a purely model-based reinforcement learning algorithm that learns to solve control tasks directly from pixel observations. Unlike model-free approaches, PlaNet first learns a latent dynamics model of the environment, then uses this model for planning to select actions.

The system works by:
1. Learning a compact latent representation of environment dynamics
2. Encoding observation history into current latent states  
3. Planning future action sequences by predicting rewards in latent space
4. Executing the first action of the best sequence found
5. Replanning after each new observation

**Key Architecture Components:**

| Component | Purpose | Code Location |
|-----------|---------|---------------|
| State-Space Models | Learn latent dynamics | `planet/models/` |
| Environment Wrappers | Standardize diverse environments | `planet/control/wrappers.py` |
| Planning Algorithm | Cross-entropy method for action optimization | `planet/control/planning.py` |
| Training System | Model learning and data collection | `planet/training/` |
| Configuration System | Orchestrate all components | `planet/scripts/configs.py` |

Sources: [README.md:1-111](), [setup.py:24-50]()

## High-Level System Architecture

The following diagram shows the major subsystems and their relationships:

**PlaNet System Architecture**
```mermaid
graph TB
    subgraph "Entry & Config"
        A["planet.scripts.train.main()"] --> B["planet.scripts.configs"]
        B --> C["Configuration Assembly"]
    end
    
    subgraph "Model Learning"
        D["State-Space Models"] --> E["DRNN/RSSM/SSM Models"]
        F["Encoder/Decoder Networks"] --> G["conv_ha networks"]
        H["Training Loop"] --> I["Objective Computation"]
    end
    
    subgraph "Planning & Control"
        J["MPC Agent"] --> K["Cross-Entropy Planning"]
        K --> L["Model Rollouts"]
        L --> M["Action Selection"]
    end
    
    subgraph "Environment Interface"
        N["Environment Wrappers"] --> O["BatchEnv Processing"]
        O --> P["Episode Collection"]
        P --> Q["Data Storage"]
    end
    
    A --> H
    C --> D
    C --> F
    C --> J
    C --> N
    
    E --> L
    G --> L
    I --> E
    I --> G
    
    M --> O
    Q --> H
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
    style J fill:#f9f9f9
    style N fill:#f9f9f9
```

Sources: [README.md:26-34](), [README.md:76-82]()

## Core Components

### Model-Based Learning System

PlaNet uses latent state-space models to learn environment dynamics. The system supports three model architectures accessible via the `model` configuration parameter:

- **DRNN**: Doubly Recurrent Neural Network in `planet.models.drnn`
- **RSSM**: Recurrent State-Space Model in `planet.models.rssm` 
- **SSM**: State-Space Model in `planet.models.ssm`

These models encode observations using convolutional networks (`conv_ha` encoder/decoder) and maintain latent state representations for planning.

### Planning and Control

The planning system uses Model Predictive Control (MPC) with cross-entropy method optimization:

- `MPCAgent` class orchestrates planning and action selection
- `cross_entropy_method()` function optimizes action sequences
- Planning occurs in learned latent space for computational efficiency

### Configuration Management  

The `planet.scripts.configs` module provides the central configuration system that orchestrates all components:

- `default()` function returns standard configuration
- `debug()` function provides faster configuration for development
- Task definitions in `planet.scripts.tasks` specify environment setups

Sources: [README.md:46-68](), [README.md:76-83]()

## System Data Flow

**PlaNet Training and Control Flow**
```mermaid
graph LR
    subgraph "Environment"
        A["dm_control/gym envs"] --> B["planet.control.wrappers"]
        B --> C["BatchEnv"]
    end
    
    subgraph "Model Training"  
        D["Episode Data"] --> E["planet.training.trainer"]
        E --> F["Model Forward Pass"]
        F --> G["Objective Loss"]
        G --> H["Parameter Updates"]
    end
    
    subgraph "Control Loop"
        I["Current State"] --> J["planet.control.planning.cross_entropy_method()"]
        J --> K["Action Sequences"]
        K --> L["Model Rollouts"] 
        L --> M["Best Action"]
    end
    
    C --> D
    H --> L
    M --> A
    
    style B fill:#f9f9f9
    style E fill:#f9f9f9  
    style J fill:#f9f9f9
```

The system alternates between:
1. **Model Learning**: Using collected episodes to train latent dynamics models
2. **Planning**: Using learned models to plan optimal action sequences  
3. **Execution**: Taking actions in environment and collecting new data

Sources: [README.md:30-34]()

## Entry Points and Usage

The primary entry point is `planet.scripts.train.main()`, which can be invoked via:

```bash
python3 -m planet.scripts.train --logdir /path/to/logdir --params '{tasks: [cheetah_run]}'
```

Key command-line options:
- `--logdir`: Directory for saving models and summaries
- `--params`: YAML dictionary overriding default configuration
- `--config`: Choose configuration preset (`default` or `debug`)

The `--params` argument allows modifying any configuration value defined in `planet.scripts.configs.default()`.

Sources: [README.md:46-71]()

## Package Structure

PlaNet is organized into focused modules:

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `scripts/` | Entry points and configuration | `train.py`, `configs.py`, `tasks.py` |
| `models/` | State-space model architectures | `drnn.py`, `rssm.py`, `ssm.py` |
| `networks/` | Neural network components | `feed_forward.py`, `conv_ha.py` |
| `control/` | Environment and planning systems | `wrappers.py`, `planning.py` |
| `training/` | Training infrastructure | `trainer.py`, `objectives.py` |
| `tools/` | Utilities and data structures | `attr_dict.py`, `summary.py` |

Sources: [README.md:77-82](), [setup.py:42]()

---

