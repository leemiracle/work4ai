<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 1 Ravens Overview · fetched 2026-11-24 -->

# Ravens Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oss_scripts/install_cuda.sh](oss_scripts/install_cuda.sh)
- [oss_scripts/run.sh](oss_scripts/run.sh)
- [ravens/__init__.py](ravens/__init__.py)

</details>



## Purpose and Scope

Ravens is a comprehensive robotic manipulation research platform that provides simulated tabletop rearrangement tasks for learning vision-based robot control. This document introduces the fundamental architecture and components of the Ravens framework. For detailed information about specific subsystems, see [Core Architecture](#2), [Learning Agents](#4), and [Manipulation Tasks](#5). For installation and setup procedures, see [Installation and Setup](#7).

The Ravens framework serves as the reference implementation for Transporter Networks research, providing a complete pipeline from expert demonstration collection through neural network training to robotic task evaluation.

*Sources: [README.md:1-28](), [ravens/__init__.py:16-23]()*

## Framework Architecture

Ravens implements a modular architecture centered around three core pillars: simulation infrastructure, learning algorithms, and data pipelines. The framework integrates PyBullet physics simulation with neural network training to enable research in vision-based robotic manipulation.

### High-Level System Organization

```mermaid
graph TB
    subgraph "ravens Package Structure"
        ENV["Environment Classes<br/>ravens.environments"]
        TASKS["Task Definitions<br/>ravens.tasks"] 
        AGENTS["Learning Agents<br/>ravens.agents"]
        MODELS["Neural Networks<br/>ravens.models"]
        DATASET["Dataset Management<br/>ravens.dataset"]
    end
    
    subgraph "Core Scripts"
        DEMOS["Demo Collection<br/>ravens/demos.py"]
        TRAIN["Model Training<br/>ravens/train.py"] 
        TEST["Agent Evaluation<br/>ravens/test.py"]
        PLOT["Result Analysis<br/>ravens/plot.py"]
    end
    
    subgraph "PyBullet Integration"
        PYBULLET["Physics Simulation<br/>pybullet"]
        ASSETS["3D Assets<br/>ravens/environments/assets/"]
    end
    
    ENV --> PYBULLET
    ENV --> ASSETS
    TASKS --> ENV
    AGENTS --> MODELS
    DEMOS --> TASKS
    DEMOS --> DATASET
    TRAIN --> AGENTS
    TRAIN --> DATASET
    TEST --> AGENTS
    PLOT --> TEST
    
    style ENV fill:#f9f9f9
    style AGENTS fill:#f9f9f9
    style TASKS fill:#f9f9f9
```

*Sources: [ravens/__init__.py:18-22](), [oss_scripts/run.sh:3-44]()*

### Task Execution and Learning Pipeline

The Ravens framework implements a complete research pipeline that flows from expert demonstrations through neural network training to autonomous robot evaluation:

```mermaid
sequenceDiagram
    participant User as "Research User"
    participant Demos as "ravens/demos.py"
    participant Dataset as "Dataset"
    participant Train as "ravens/train.py"
    participant Agent as "Agent Classes"
    participant Test as "ravens/test.py"
    participant Plot as "ravens/plot.py"
    
    User->>Demos: "Generate demonstrations"
    Demos->>Dataset: "Store expert trajectories"
    User->>Train: "Train neural networks"
    Train->>Dataset: "Load training data"
    Train->>Agent: "Update model parameters"
    User->>Test: "Evaluate performance"
    Test->>Agent: "Load trained models"
    Test->>User: "Generate results.pkl"
    User->>Plot: "Analyze results"
    Plot->>User: "Performance visualizations"
```

*Sources: [oss_scripts/run.sh:5-44](), [README.md:78-109]()*

## Core Components

### Simulation Infrastructure

Ravens builds on PyBullet to provide realistic physics simulation for robotic manipulation research. The `Environment` class serves as the primary interface, managing robot control, object dynamics, and visual observations.

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Environment` | `ravens.environments.environment` | Core simulation interface |
| `Task` | `ravens.tasks` | Task definitions and goal specifications |
| Robot Primitives | `ravens.primitives` | Low-level robot actions |
| 3D Assets | `ravens/environments/assets/` | Object meshes and textures |

*Sources: [ravens/__init__.py:22](), [README.md:131-137]()*

### Learning System Architecture

```mermaid
classDiagram
    class Environment {
        +step(action)
        +reset()
        +render()
    }
    
    class Task {
        +reset(env)
        +reward()
        +oracle(env)
    }
    
    class Agent {
        +act(obs, info)
        +train(dataset)
        +load(checkpoint)
    }
    
    class Dataset {
        +add(obs, act, reward, info)
        +sample(batch_size)
        +load(path)
    }
    
    Environment --> Task : "manages"
    Task --> Agent : "provides demos"  
    Agent --> Dataset : "learns from"
    Dataset --> Environment : "replays in"
```

*Sources: [ravens/__init__.py:18-23](), [README.md:129-137]()*

## Research Platform Features

### Manipulation Task Suite

Ravens provides 10 distinct tabletop manipulation tasks that test different aspects of robotic intelligence:

| Task Category | Examples | Key Challenges |
|---------------|----------|----------------|
| **Basic Placement** | `place-red-in-green` | Color recognition, spatial reasoning |
| **Shape Matching** | `block-insertion`, `align-box-corner` | Geometric understanding |
| **Sequential Assembly** | `towers-of-hanoi`, `stack-block-pyramid` | Multi-step planning |
| **Kit Assembly** | `assembling-kits` | Object recognition, pose estimation |
| **Logistics** | `palletizing-boxes`, `packing-boxes` | Space optimization |
| **Deformable Objects** | `manipulating-rope` | Non-rigid body manipulation |
| **Pushing Tasks** | `sweeping-piles` | Contact-rich manipulation |

*Sources: [README.md:8-19]()*

### Expert Demonstration System

Each task includes a scripted oracle that generates expert demonstrations for imitation learning. The oracle agents provide optimal solutions that serve as training targets for neural network policies.

```mermaid
graph LR
    subgraph "Oracle System"
        TASK_ORACLE["Task.oracle(env)"]
        EXPERT_POLICY["Expert Demonstrations"]
        DATASET_GEN["Dataset Generation"]
    end
    
    subgraph "Learning Pipeline"
        NEURAL_AGENT["Neural Network Agent"]
        IMITATION["Imitation Learning"]
        EVALUATION["Performance Testing"]
    end
    
    TASK_ORACLE --> EXPERT_POLICY
    EXPERT_POLICY --> DATASET_GEN
    DATASET_GEN --> IMITATION
    IMITATION --> NEURAL_AGENT
    NEURAL_AGENT --> EVALUATION
```

*Sources: [README.md:4](), [oss_scripts/run.sh:5-6]()*

### Multi-Modal Learning Support

Ravens supports various learning paradigms and agent architectures:

- **Vision-based agents**: Learn directly from RGB-D camera observations
- **State-based agents**: Use ground-truth object poses for comparison baselines  
- **Imitation learning**: Train from expert demonstrations
- **Reinforcement learning**: Learn from reward functions with partial credit

The modular design allows researchers to experiment with different combinations of observation spaces, action representations, and learning algorithms within a consistent evaluation framework.

*Sources: [README.md:3-4](), [ravens/__init__.py:18-21]()*

---

