<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)

</details>



This document provides a comprehensive overview of OfflineRL-Kit, a PyTorch-based offline reinforcement learning library designed for researchers and practitioners. The library implements state-of-the-art offline RL algorithms across both model-free and model-based paradigms, providing an elegant framework for training and evaluating policies on pre-collected datasets.

For specific algorithm implementations, see [Policy Implementations](#4). For training procedures and infrastructure, see [Training Infrastructure](#5). For practical usage examples, see [Examples and Tutorials](#6).

## Purpose and Scope

OfflineRL-Kit serves as a unified framework for offline reinforcement learning research, enabling users to:

- Train offline RL policies using pre-collected datasets from D4RL benchmarks
- Compare model-free and model-based approaches within a consistent codebase
- Extend existing algorithms or implement new ones using modular components
- Perform hyperparameter tuning and distributed training using Ray integration
- Visualize training progress and experimental results

The library focuses specifically on offline RL scenarios where policies must be learned from fixed datasets without environment interaction during training.

**Sources:** [README.md:7-18]()

## High-Level System Architecture

The following diagram illustrates the overall architecture of OfflineRL-Kit, showing how core components interact:

### System Architecture Overview

```mermaid
graph TB
    subgraph "External Dependencies"
        D4RL["D4RL Datasets"]
        GYM["OpenAI Gym Environments"]
        TORCH["PyTorch Backend"]
        RAY["Ray Tune"]
    end
    
    subgraph "OfflineRL-Kit Core (offlinerlkit/)"
        subgraph "Policy Layer"
            BASE_POL["BasePolicy"]
            MF_POLICIES["Model-Free Policies<br/>CQLPolicy, IQLPolicy, EDACPolicy<br/>TD3BCPolicy, BCPolicy, SACPolicy<br/>TD3Policy, MCQPolicy"]
            MB_POLICIES["Model-Based Policies<br/>MOPOPolicy, COMBOPolicy<br/>RAMBOPolicy, MOBILEPolicy"]
        end
        
        subgraph "Neural Network Modules"
            ACTOR["ActorProb"]
            CRITIC["Critic, EnsembleCritic"]
            DYNAMICS["EnsembleDynamics"]
            DISTRIBUTIONS["TanhDiagGaussian, DiagGaussian"]
        end
        
        subgraph "Training Infrastructure"
            MF_TRAINER["MFPolicyTrainer"]
            MB_TRAINER["MBPolicyTrainer"]
            BUFFER["ReplayBuffer"]
        end
        
        subgraph "Utilities"
            LOGGER["Logger"]
            SCALER["Scaler"]
            TERMINATION["TerminationFn"]
        end
    end
    
    subgraph "Examples and Scripts (run_example/)"
        RUN_CQL["run_cql.py"]
        RUN_RAMBO["run_rambo.py"]
        RUN_MOPO["run_mopo.py"]
        RUN_COMBO["run_combo.py"]
        OTHER_RUNS["run_*.py scripts"]
    end
    
    subgraph "Experiment Tools"
        TUNE_SCRIPTS["tune_example/"]
        PLOTTER["plotter.py"]
    end
    
    BASE_POL --> MF_POLICIES
    BASE_POL --> MB_POLICIES
    
    ACTOR --> MF_POLICIES
    CRITIC --> MF_POLICIES
    ACTOR --> MB_POLICIES
    CRITIC --> MB_POLICIES
    DYNAMICS --> MB_POLICIES
    DISTRIBUTIONS --> ACTOR
    
    MF_POLICIES --> MF_TRAINER
    MB_POLICIES --> MB_TRAINER
    BUFFER --> MF_TRAINER
    BUFFER --> MB_TRAINER
    
    LOGGER --> MF_TRAINER
    LOGGER --> MB_TRAINER
    SCALER --> MF_TRAINER
    SCALER --> MB_TRAINER
    
    D4RL --> BUFFER
    GYM --> MF_TRAINER
    GYM --> MB_TRAINER
    TORCH --> ACTOR
    TORCH --> CRITIC
    TORCH --> DYNAMICS
    
    RUN_CQL --> MF_POLICIES
    RUN_RAMBO --> MB_POLICIES
    RUN_MOPO --> MB_POLICIES
    RUN_COMBO --> MB_POLICIES
    OTHER_RUNS --> MF_POLICIES
    OTHER_RUNS --> MB_POLICIES
    
    RUN_CQL --> MF_TRAINER
    RUN_RAMBO --> MB_TRAINER
    RUN_MOPO --> MB_TRAINER
    RUN_COMBO --> MB_TRAINER
    OTHER_RUNS --> MF_TRAINER
    OTHER_RUNS --> MB_TRAINER
    
    RAY --> TUNE_SCRIPTS
    TUNE_SCRIPTS --> RUN_CQL
    TUNE_SCRIPTS --> RUN_RAMBO
    TUNE_SCRIPTS --> RUN_MOPO
    TUNE_SCRIPTS --> RUN_COMBO
    
    LOGGER --> PLOTTER
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [README.md:19-31]()

## Core Components

### Policy Implementations

The library implements a hierarchical policy structure with `BasePolicy` as the abstract base class. All policies inherit from this base and implement the core methods for action selection and learning.

| Category | Algorithms | Key Classes |
|----------|------------|-------------|
| Model-Free | CQL, IQL, EDAC, TD3+BC, MCQ, BC, SAC, TD3 | `CQLPolicy`, `IQLPolicy`, `EDACPolicy`, `TD3BCPolicy`, `MCQPolicy`, `BCPolicy`, `SACPolicy`, `TD3Policy` |
| Model-Based | MOPO, COMBO, RAMBO, MOBILE | `MOPOPolicy`, `COMBOPolicy`, `RAMBOPolicy`, `MOBILEPolicy` |

**Sources:** [offlinerlkit/policy/__init__.py:3-17](), [README.md:20-30]()

### Neural Network Modules

The library provides modular neural network components that can be composed to build different policy architectures:

- **Actor Networks**: `ActorProb` for probabilistic action selection
- **Critic Networks**: `Critic` for value estimation, `EnsembleCritic` for ensemble methods
- **Dynamics Models**: `EnsembleDynamics` for model-based approaches
- **Probability Distributions**: `TanhDiagGaussian`, `DiagGaussian` for action distributions

### Training Infrastructure

Two main trainer classes orchestrate the training process:

- **`MFPolicyTrainer`**: Handles model-free policy training with real data only
- **`MBPolicyTrainer`**: Manages model-based training including dynamics learning and synthetic data generation

**Sources:** [README.md:142-156]()

## Policy Architecture Hierarchy

The following diagram shows the inheritance hierarchy and composition relationships between policy classes:

### Policy Class Hierarchy

```mermaid
graph TB
    subgraph "Abstract Base"
        BASE["BasePolicy<br/>(Abstract)"]
    end
    
    subgraph "Model-Free Implementations"
        BC["BCPolicy"]
        SAC["SACPolicy"] 
        TD3["TD3Policy"]
        CQL["CQLPolicy"]
        IQL["IQLPolicy"]
        MCQ["MCQPolicy"]
        TD3BC["TD3BCPolicy"]
        EDAC["EDACPolicy"]
    end
    
    subgraph "Model-Based Implementations"
        MOPO["MOPOPolicy"]
        MOBILE["MOBILEPolicy"]
        RAMBO["RAMBOPolicy"]
        COMBO["COMBOPolicy"]
    end
    
    subgraph "Neural Network Components"
        ACTOR_COMP["ActorProb"]
        CRITIC_COMP["Critic"]
        ENS_CRITIC["EnsembleCritic"]
        DYNAMICS_COMP["EnsembleDynamics"]
    end
    
    BASE --> BC
    BASE --> SAC
    BASE --> TD3
    BASE --> CQL
    BASE --> IQL
    BASE --> MCQ
    BASE --> TD3BC
    BASE --> EDAC
    BASE --> MOPO
    BASE --> MOBILE
    BASE --> RAMBO
    BASE --> COMBO
    
    CQL --> COMBO
    
    ACTOR_COMP --> BC
    ACTOR_COMP --> SAC
    ACTOR_COMP --> TD3
    ACTOR_COMP --> CQL
    ACTOR_COMP --> IQL
    ACTOR_COMP --> MCQ
    ACTOR_COMP --> TD3BC
    ACTOR_COMP --> EDAC
    
    CRITIC_COMP --> SAC
    CRITIC_COMP --> TD3
    CRITIC_COMP --> CQL
    CRITIC_COMP --> IQL
    CRITIC_COMP --> MCQ
    CRITIC_COMP --> TD3BC
    
    ENS_CRITIC --> EDAC
    
    DYNAMICS_COMP --> MOPO
    DYNAMICS_COMP --> MOBILE
    DYNAMICS_COMP --> RAMBO
    DYNAMICS_COMP --> COMBO
    
    ACTOR_COMP --> MOPO
    ACTOR_COMP --> MOBILE
    ACTOR_COMP --> RAMBO
    ACTOR_COMP --> COMBO
    
    CRITIC_COMP --> MOPO
    CRITIC_COMP --> MOBILE
    CRITIC_COMP --> RAMBO
    CRITIC_COMP --> COMBO
```

**Sources:** [offlinerlkit/policy/__init__.py:1-34](), [offlinerlkit/policy/model_based/combo.py:9-13]()

## Training Workflow

The training process differs between model-free and model-based approaches. The following diagram illustrates the data flow and training steps:

### Training Pipeline Flow

```mermaid
graph LR
    subgraph "Data Sources"
        D4RL_DATA["D4RL Offline Dataset<br/>qlearning_dataset()"]
        EVAL_ENV["Evaluation Environment<br/>gym.make()"]
    end
    
    subgraph "Data Management"
        REAL_BUFFER["ReplayBuffer<br/>(Real Data)"]
        FAKE_BUFFER["ReplayBuffer<br/>(Synthetic Data)<br/>Model-based only"]
    end
    
    subgraph "Model Components"
        ACTOR_NET["ActorProb<br/>+ MLP backbone"]
        CRITIC_NET["Critic<br/>+ MLP backbone"]
        DYNAMICS_NET["EnsembleDynamics<br/>Model-based only"]
    end
    
    subgraph "Training Loop"
        POLICY_UPDATE["Policy Learning<br/>policy.learn()"]
        DYNAMICS_UPDATE["Dynamics Learning<br/>dynamics.learn()<br/>Model-based only"]
        ROLLOUT["Synthetic Rollouts<br/>policy.rollout()<br/>Model-based only"]
        EVALUATION["Policy Evaluation<br/>eval_env.step()"]
    end
    
    subgraph "Experiment Management"
        LOGGER_SYS["Logger<br/>CSV, TensorBoard, Console"]
        CHECKPOINT["Model Checkpoints"]
    end
    
    D4RL_DATA --> REAL_BUFFER
    DYNAMICS_NET --> FAKE_BUFFER
    
    REAL_BUFFER --> POLICY_UPDATE
    FAKE_BUFFER --> POLICY_UPDATE
    REAL_BUFFER --> DYNAMICS_UPDATE
    
    ACTOR_NET --> POLICY_UPDATE
    CRITIC_NET --> POLICY_UPDATE
    DYNAMICS_NET --> DYNAMICS_UPDATE
    DYNAMICS_NET --> ROLLOUT
    
    POLICY_UPDATE --> ROLLOUT
    ROLLOUT --> FAKE_BUFFER
    
    ACTOR_NET --> EVALUATION
    EVAL_ENV --> EVALUATION
    
    POLICY_UPDATE --> LOGGER_SYS
    DYNAMICS_UPDATE --> LOGGER_SYS
    EVALUATION --> LOGGER_SYS
    LOGGER_SYS --> CHECKPOINT
```

**Sources:** [README.md:69-83](), [README.md:142-156](), [offlinerlkit/policy/model_based/combo.py:67-109]()

## Key Features and Capabilities

### Algorithm Support

OfflineRL-Kit provides comprehensive coverage of offline RL algorithms:

| Algorithm | Type | Key Innovation | Performance Highlights |
|-----------|------|----------------|----------------------|
| CQL | Model-Free | Conservative Q-learning with regularization | Strong baseline across tasks |
| IQL | Model-Free | Implicit Q-learning without explicit policy extraction | Robust to hyperparameters |
| EDAC | Model-Free | Ensemble diversification for uncertainty | High performance on complex tasks |
| RAMBO | Model-Based | Adversarial dynamics training | Robust to model errors |
| MOBILE | Model-Based | Bellman inconsistency penalties | State-of-the-art on locomotion |

### Experimental Infrastructure

The library includes comprehensive tools for research workflows:

- **Hyperparameter Tuning**: Integration with Ray Tune for distributed search
- **Logging System**: Multi-format logging (CSV, TensorBoard, JSON) with structured output
- **Visualization**: Built-in plotting utilities for comparing algorithm performance
- **Reproducibility**: Seed management and deterministic training procedures

### Extensibility Features

The modular design enables easy customization and extension:

- **Component Composition**: Mix and match actors, critics, and dynamics models
- **Policy Inheritance**: Extend `BasePolicy` to implement new algorithms
- **Custom Modules**: Replace neural network components while maintaining interfaces
- **Flexible Training**: Override trainer methods for custom training procedures

**Sources:** [README.md:11-18](), [README.md:32-46](), [README.md:158-180]()

---

