<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/recsim · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to RecSim, a configurable simulation platform for recommender systems research. It covers the platform's core purpose, architectural design, and key components. For detailed installation and setup instructions, see [Getting Started](#2). For in-depth exploration of specific components, see [Agents](#4), [Environments](#5), and [Choice Models](#6).

## What is RecSim?

RecSim is a configurable platform for authoring simulation environments for recommender systems that naturally supports sequential interaction with users. The platform enables researchers and practitioners to create new environments that reflect particular aspects of user behavior and item structure at a level of abstraction well-suited to pushing the limits of current reinforcement learning and recommender system techniques.

RecSim allows the creation of environments with configurable assumptions about:
- User preferences and item familiarity
- User latent state and its dynamics  
- Choice models and other user response behavior

The platform serves as a bridge between reinforcement learning research and recommender systems, providing a standardized framework for experimentation and comparison of different approaches.

**Sources:** [README.md:1-15]()

## Core Architecture

RecSim follows a modular architecture that separates concerns across four main layers: agents, environments, choice models, and infrastructure. This design enables flexible composition of different components to create diverse simulation scenarios.

### RecSim Platform Architecture

```mermaid
graph TB
    subgraph "RecSim Core Platform"
        MainEntry["main.py"]
        RunnerLib["runner_lib"]
        GinConfig["gin configuration"]
    end
    
    subgraph "Agent Layer"
        AbstractAgent["AbstractEpisodicRecommenderAgent"]
        DQNAgentRecSim["DQNAgentRecSim"]
        ClusterBanditAgent["ClusterBanditAgent"] 
        GreedyPCTRAgent["GreedyPCTRAgent"]
        RandomAgent["RandomAgent"]
    end
    
    subgraph "Environment Layer"
        SingleUserEnvironment["SingleUserEnvironment"]
        InterestExploration["Interest Exploration Environment"]
        InterestEvolution["Interest Evolution Environment"]
    end
    
    subgraph "Choice Models"
        AbstractChoiceModel["AbstractChoiceModel"]
        MultinomialLogitChoiceModel["MultinomialLogitChoiceModel"]
        ExponentialCascadeChoiceModel["ExponentialCascadeChoiceModel"]
    end
    
    subgraph "External Dependencies"
        Dopamine["dopamine-rl"]
        TensorFlow["tensorflow"]
        Gym["gym"]
    end
    
    MainEntry --> RunnerLib
    MainEntry --> GinConfig
    RunnerLib --> AbstractAgent
    RunnerLib --> SingleUserEnvironment
    
    AbstractAgent --> DQNAgentRecSim
    AbstractAgent --> ClusterBanditAgent
    AbstractAgent --> GreedyPCTRAgent
    AbstractAgent --> RandomAgent
    
    SingleUserEnvironment --> InterestExploration
    SingleUserEnvironment --> InterestEvolution
    
    InterestExploration --> AbstractChoiceModel
    InterestEvolution --> AbstractChoiceModel
    
    AbstractChoiceModel --> MultinomialLogitChoiceModel
    AbstractChoiceModel --> ExponentialCascadeChoiceModel
    
    DQNAgentRecSim --> Dopamine
    Dopamine --> TensorFlow
    SingleUserEnvironment --> Gym
```

**Sources:** [README.md:1-97](), [setup.py:29-37]()

## Key Components

### Agents

Agents represent recommendation algorithms that learn to make decisions based on user interactions. RecSim provides several categories of agents:

| Agent Type | Base Class | Key Implementations | Purpose |
|------------|------------|-------------------|---------|
| Deep RL | `DQNAgentRecSim` | `FullSlateQAgent`, `SlateDecompQAgent` | Complex sequential decision making |
| Bandit | `ClusterBanditAgent` | UCB1, Thompson Sampling, GLM-UCB | Multi-armed bandit approaches |
| Baseline | `AbstractEpisodicRecommenderAgent` | `GreedyPCTRAgent`, `RandomAgent` | Simple comparison baselines |

For detailed information about agent implementations, see [Agents](#4).

### Environments  

Environments simulate the user-item interaction ecosystem, including user behavior, document availability, and response dynamics. RecSim includes two primary simulation environments:

- **Interest Exploration Environment**: Models users discovering new content areas
- **Interest Evolution Environment**: Simulates how user preferences change over time

For comprehensive environment documentation, see [Environments](#5).

### Choice Models

Choice models determine how users select items from presented recommendations. These models capture different assumptions about user decision-making processes:

- `MultinomialLogitChoiceModel`: Standard logistic choice behavior
- `ExponentialCascadeChoiceModel`: Sequential consideration with position effects
- `ProportionalCascadeChoiceModel`: Proportional cascade selection

For complete choice model specifications, see [Choice Models](#6).

**Sources:** [README.md:88-90]()

## Component Interaction Flow

The following diagram illustrates how RecSim components interact during a simulation episode:

### Simulation Execution Flow

```mermaid
graph TD
    subgraph "Experiment Setup"
        GinConfigFiles["gin configuration files"]
        TrainRunner["TrainRunner"]
        EvalRunner["EvalRunner"]
    end
    
    subgraph "Core Simulation Loop"
        Environment["Environment.step()"]
        Agent["Agent.step()"]
        UserModel["User.generate_response()"]
        ChoiceModel["ChoiceModel.score_documents()"]
        DocumentSampler["DocumentSampler.sample_document()"]
    end
    
    subgraph "Data Recording"
        TFRecordLogger["episode logging to tfrecord"]
        TensorBoardMetrics["tensorboard metrics"]
        CheckpointManager["checkpoint management"]
    end
    
    GinConfigFiles --> TrainRunner
    GinConfigFiles --> EvalRunner
    TrainRunner --> Environment
    EvalRunner --> Environment
    
    Environment --> UserModel
    Environment --> DocumentSampler
    Environment --> Agent
    
    Agent --> Environment
    UserModel --> ChoiceModel
    ChoiceModel --> Environment
    
    Environment --> TFRecordLogger
    Environment --> TensorBoardMetrics
    Agent --> CheckpointManager
```

The simulation follows this execution pattern:

1. **Configuration**: Gin files specify agent, environment, and experimental parameters
2. **Initialization**: `TrainRunner` or `EvalRunner` instantiate configured components  
3. **Episode Loop**: Environment and agent exchange observations, actions, and rewards
4. **User Response**: User models generate responses using choice models and document samplers
5. **Data Recording**: Metrics and episode data are logged for analysis

**Sources:** [README.md:60-78]()

## Platform Dependencies

RecSim builds upon several key external libraries:

| Dependency | Version Requirement | Purpose |
|------------|-------------------|---------|
| `dopamine-rl` | >= 2.0.5 | Deep reinforcement learning framework |
| `tensorflow` | 1.15.0 | Machine learning backend |
| `gym` | Latest | Standard RL environment interface |
| `gin-config` | Latest | Configuration management |
| `numpy`, `scipy` | Latest | Numerical computing |

The platform requires TensorFlow 1.15.0, which is the final 1.x release including GPU support for Ubuntu and Windows.

**Sources:** [setup.py:29-37](), [README.md:49-56]()

## Configuration and Extensibility

RecSim uses the Gin configuration framework to enable flexible experimentation without code changes. Key configuration points include:

- Agent selection and hyperparameters
- Environment and user model parameters  
- Choice model specifications
- Training and evaluation settings

The modular architecture supports easy extension through:
- Custom agent implementations inheriting from base classes
- New environment definitions with configurable user and document models
- Pluggable choice models for different user behavior assumptions

For detailed configuration management, see [Configuration Management](#7.2). For extension patterns, see [Custom Environment Development](#5.3).

**Sources:** [README.md:63-71]()

---

