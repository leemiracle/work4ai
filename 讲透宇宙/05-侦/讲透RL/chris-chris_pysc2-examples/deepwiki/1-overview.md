<!-- source: DeepWiki mcp.deepwiki.com · repo chris-chris/pysc2-examples · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the `pysc2-examples` repository, a StarCraft II reinforcement learning framework that demonstrates practical implementations of RL algorithms for RTS game environments. This page introduces the system's architecture, core components, and capabilities. For detailed installation and setup instructions, see [Getting Started](#2). For in-depth algorithm documentation, see [RL Algorithms](#4). For environment integration details, see [Environment Integration](#5).

## What is pysc2-examples

The `pysc2-examples` repository is a collection of reinforcement learning implementations designed to train agents in StarCraft II mini-game scenarios. Built as a layer above PySC2 (DeepMind's StarCraft II Learning Environment), it provides complete training pipelines for multiple RL algorithms including A2C (Advantage Actor-Critic) and Deep Q-Networks (DQN).

The framework demonstrates how to apply modern RL techniques to complex, real-time strategy game environments, with particular focus on the `CollectMineralShards` and `DefeatZerglingsAndBanelings` scenarios.

**Sources:** [README.md:1-8](), [setup.py:1-23]()

## Core System Architecture

The system is organized into several key subsystems that work together to provide a complete RL training and evaluation pipeline:

### High-Level Component Overview

```mermaid
graph TB
    subgraph TrainingLayer["Training Orchestration Layer"]
        TrainMineral["train_mineral_shards.py<br/>Primary Training Script"]
        TrainMain["main.py<br/>Alternative Entry Point"]
        TrainZergling["train_defeat_zerglings.py<br/>Specialized Training"]
    end
    
    subgraph AlgorithmLayer["RL Algorithm Layer"]
        A2CAlgo["a2c/a2c.py<br/>A2C Implementation"]
        DQNAlgo["deepq_mineral_shards.py<br/>DQN Implementation"]
        DQN4Way["deepq_mineral_4way.py<br/>Directional DQN"]
    end
    
    subgraph EnvironmentLayer["Environment Management Layer"]
        SC2Env["sc2_env.SC2Env<br/>Single Environment"]
        VecEnv["SubprocVecEnv<br/>Parallel Environment Manager"]
        CommonUtils["common/common.py<br/>Environment Utilities"]
    end
    
    subgraph NetworkLayer["Neural Network Layer"]
        CnnPolicy["a2c/policies.py<br/>CnnPolicy"]
        QNetworks["deepq/models.py<br/>cnn_to_mlp Networks"]
        ACKTRPol["acktr/policies.py<br/>ACKTR Policies"]
    end
    
    subgraph EvaluationLayer["Evaluation Layer"]
        EnjoyScript["enjoy_mineral_shards.py<br/>Agent Evaluation"]
        DemoAgents["demo/random_agent.py<br/>Demo Implementations"]
        TestFramework["tests/scripted_test.py<br/>Testing Suite"]
    end
    
    TrainMineral --> A2CAlgo
    TrainMineral --> DQNAlgo
    TrainMain --> A2CAlgo
    TrainZergling --> DQN4Way
    
    A2CAlgo --> CnnPolicy
    A2CAlgo --> VecEnv
    DQNAlgo --> QNetworks
    DQNAlgo --> SC2Env
    DQN4Way --> QNetworks
    
    VecEnv --> SC2Env
    SC2Env --> CommonUtils
    
    EnjoyScript --> DQNAlgo
    EnjoyScript --> SC2Env
    
    CnnPolicy --> NetworkLayer
    QNetworks --> NetworkLayer
```

**Sources:** [README.md:11-15](), [README.md:58-79]()

## Training Pipeline Flow

The system supports multiple training pathways depending on the chosen algorithm and scenario. The primary entry point handles algorithm selection and orchestrates the appropriate training pipeline:

### Algorithm Selection and Execution Flow

```mermaid
flowchart TD
    CLI["Command Line Interface<br/>--algorithm flag"] --> AlgoSelect{"Algorithm Selection"}
    
    AlgoSelect -->|"--algorithm=deepq"| DQNPath["DQN Training Path"]
    AlgoSelect -->|"--algorithm=deepq-4way"| DQN4WayPath["DQN 4-Way Path"]
    AlgoSelect -->|"--algorithm=a2c"| A2CPath["A2C Training Path"]
    
    DQNPath --> DQNEnv["SC2Env<br/>16x16 resolution<br/>Single agent"]
    DQN4WayPath --> DQN4Env["SC2Env<br/>32x32 resolution<br/>4 discrete actions"]
    A2CPath --> A2CEnv["SubprocVecEnv<br/>Parallel environments<br/>Multiple agents"]
    
    DQNEnv --> DQNModel["cnn_to_mlp<br/>Dual X/Y Q-networks"]
    DQN4Env --> DQN4Model["cnn_to_mlp<br/>4-action Q-network"]
    A2CEnv --> A2CModel["CnnPolicy<br/>Actor-Critic network"]
    
    DQNModel --> DQNLearn["deepq_mineral_shards.learn<br/>Experience replay training"]
    DQN4Model --> DQN4Learn["deepq_mineral_4way.learn<br/>Directional action training"]
    A2CModel --> A2CLearn["a2c.learn<br/>Policy gradient training"]
    
    DQNLearn --> ModelSave["Model Checkpointing<br/>.pkl persistence"]
    DQN4Learn --> ModelSave
    A2CLearn --> ModelSave
    
    ModelSave --> EvaluationPhase["enjoy_mineral_shards.py<br/>Agent evaluation"]
```

**Sources:** [README.md:58-61](), [README.md:68-79](), [README.md:82-95]()

## Supported Algorithms and Scenarios

The framework implements two primary RL algorithms with different variants and configurations:

| Algorithm | Implementation File | Key Features | Default Configuration |
|-----------|-------------------|--------------|---------------------|
| **A2C** | `a2c/a2c.py` | Parallel environments, Actor-Critic architecture | 4 agents, 2 scripted agents |
| **DQN** | `deepq_mineral_shards.py` | Experience replay, target networks | Single agent, coordinate output |
| **DQN-4Way** | `deepq_mineral_4way.py` | Directional actions, screen shifting | 4 discrete actions, 32x32 resolution |

### Supported Training Scenarios

| Scenario | Map | Primary Script | Algorithm Support |
|----------|-----|----------------|------------------|
| **Mineral Collection** | `CollectMineralShards` | `train_mineral_shards.py` | A2C, DQN |
| **Combat Training** | `DefeatZerglingsAndBanelings` | `train_defeat_zerglings.py` | DQN-4Way |

**Sources:** [README.md:82-95](), [README.md:11-15]()

## Key Dependencies and Integration

The framework is built on top of several key external libraries that form the foundation of its functionality:

- **PySC2**: DeepMind's StarCraft II Learning Environment for agent-environment interaction
- **OpenAI Baselines**: Core RL algorithm implementations and utilities  
- **s2client-proto**: Blizzard's StarCraft II client protocol for game communication
- **TensorFlow 1.3**: Neural network backend for model training and inference

The integration layer manages the communication between these components through environment wrappers, model serialization, and training orchestration scripts.

**Sources:** [README.md:3-7](), [setup.py:16-22]()

## Repository Structure and Navigation

The codebase is organized into focused modules that separate concerns between training orchestration, algorithm implementation, environment management, and evaluation:

- **Training Scripts**: Entry points for different training scenarios and algorithms
- **Algorithm Implementations**: Core RL algorithm logic with neural network architectures  
- **Environment Management**: PySC2 integration and parallel environment utilities
- **Evaluation Tools**: Agent testing, demonstration, and performance analysis
- **Supporting Infrastructure**: NSML integration, data analysis, and development tools

For detailed exploration of specific components, refer to the dedicated sections: [Core Training Pipeline](#3) covers the main training orchestration, [RL Algorithms](#4) provides algorithm-specific documentation, and [Environment Integration](#5) explains the StarCraft II interface layer.

**Sources:** [README.md:1-96](), [setup.py:1-23]()

---

