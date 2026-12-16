<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/pymarl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive introduction to PyMARL (Python Multi-Agent Reinforcement Learning), a framework developed by WhiRL (WhiteSon Research in Learning) for implementing and experimenting with deep multi-agent reinforcement learning algorithms. It covers the framework's purpose, architecture, key components, and their interactions at a high level. For installation instructions, see [Installation](#1.1), and for a quick start guide, see [Quick Start Guide](#1.2).

## What is PyMARL?

PyMARL is a PyTorch-based framework designed specifically for deep multi-agent reinforcement learning research. It provides implementations of several state-of-the-art algorithms and a standardized infrastructure for training, testing, and comparing these algorithms in multi-agent environments, primarily using the StarCraft Multi-Agent Challenge (SMAC).

```mermaid
graph TD
    subgraph "PyMARL Framework"
        A["WhiRL's Multi-Agent RL Framework"]
        B["MARL Algorithms"]
        C["StarCraft II Environment"]
        D["Configuration System"]
        E["Runner System"]
        
        A --> B
        A --> C
        A --> D
        A --> E
    end
    
    subgraph "Implemented Algorithms"
        B --> QMIX["QMIX: Monotonic Value Function Factorisation"]
        B --> COMA["COMA: Counterfactual Multi-Agent Policy Gradients"]
        B --> VDN["VDN: Value-Decomposition Networks"]
        B --> IQL["IQL: Independent Q-Learning"]
        B --> QTRAN["QTRAN: Learning to Factorize with Transformation"]
    end
```

Sources: [README.md:7-16]()

## System Architecture

PyMARL is designed with a modular architecture that separates algorithms, environments, configuration, and execution logic. This design allows for easy experimentation with different algorithm components and environments.

```mermaid
graph TD
    subgraph "Core Components"
        main["main.py: Entry Point"]
        config["Configuration System"]
        runners["Runner System"]
        controllers["Multi-Agent Controller (MAC)"]
        agents["Agents"]
        env["Environment Interface"]
        learners["Learners"]
        mixers["Mixers"]
    end
    
    main --> config
    config --> runners
    config --> env
    config --> controllers
    
    runners --> controllers
    runners --> env
    
    controllers --> agents
    
    learners --> agents
    learners --> mixers
    
    subgraph "Execution Flow"
        runners --> |"Reset/Step"| env
        env --> |"States/Rewards"| runners
        runners --> |"Get Actions"| controllers
        controllers --> |"Process State"| agents
        agents --> |"Return Actions"| controllers
        controllers --> |"Return Actions"| runners
        runners --> |"Store Experience"| replaybuffer["Replay Buffer"]
        runners --> |"Sample Batch"| learners
    end
```

Sources: [README.md:16-50]()

## Key Components

### Algorithms

PyMARL implements several multi-agent reinforcement learning algorithms, each with different approaches to coordination and value factorization:

| Algorithm | Description | Key Features |
|-----------|-------------|--------------|
| QMIX | Monotonic Value Function Factorisation | Uses a mixing network with monotonicity constraints |
| COMA | Counterfactual Multi-Agent Policy Gradients | Uses a counterfactual baseline for credit assignment |
| VDN | Value-Decomposition Networks | Simple summation of individual agent values |
| IQL | Independent Q-Learning | Agents learn independently without explicit coordination |
| QTRAN | Learning to Factorize with Transformation | Transforms joint action-value function for complex factorization |

Sources: [README.md:9-14]()

### Algorithm Components and Relationships

The algorithms share common components but differ in their approach to learning and coordination:

```mermaid
graph TD
    subgraph "Algorithm Components"
        Agents["Agent Networks"]
        Learners["Learning Modules"]
        Mixers["Mixing Networks"]
    end
    
    subgraph "Value-Based Methods"
        QMIX["qmix.py: QMIX"]
        VDN["vdn.py: VDN"]
        IQL["iql.py: IQL"]
        QTRAN["qtran.py: QTRAN"]
        
        QLearner["q_learner.py: Q-Learner"]
        QMIXMixer["mixers/qmix.py: QMIX Mixer"]
        VDNMixer["mixers/vdn.py: VDN Mixer"]
        QTRANMixer["mixers/qtran.py: QTRAN Transformer"]
    end
    
    subgraph "Policy Gradient Methods"
        COMA["coma.py: COMA"]
        COMALearner["coma_learner.py: COMA Learner"]
    end
    
    Learners --> QLearner
    Learners --> COMALearner
    Mixers --> QMIXMixer
    Mixers --> VDNMixer
    Mixers --> QTRANMixer
    
    QMIX --> QLearner
    QMIX --> QMIXMixer
    VDN --> QLearner
    VDN --> VDNMixer
    IQL --> QLearner
    QTRAN --> QLearner
    QTRAN --> QTRANMixer
    COMA --> COMALearner
```

Sources: [README.md:9-14]()

### Environment Integration

PyMARL primarily uses the StarCraft II environment through SMAC (StarCraft Multi-Agent Challenge), but its design allows for integration with other multi-agent environments.

### Configuration System

PyMARL uses a flexible YAML-based configuration system with separate files for algorithms and environments:

```mermaid
flowchart TD
    CMD["Command Line Arguments"]
    main["main.py"]
    configs["Configuration Files"]
    
    CMD --> main
    main --> configs
    
    subgraph "Configuration Structure"
        algConfigs["Algorithm Configs (src/config/algs/)"]
        envConfigs["Environment Configs (src/config/envs/)"]
        defaultConfig["default.yaml: Base Configuration"]
        
        configs --> algConfigs
        configs --> envConfigs
        configs --> defaultConfig
        
        algConfigs --> qmixConfig["qmix.yaml"]
        algConfigs --> vdnConfig["vdn.yaml"]
        algConfigs --> comaConfig["coma.yaml"]
        algConfigs --> iqlConfig["iql.yaml"]
        algConfigs --> qtranConfig["qtran.yaml"]
        
        envConfigs --> sc2Config["sc2.yaml"]
    end
```

Sources: [README.md:40-46]()

### Runner System and Execution Flow

The Runner system manages the training loop, including interactions between agents and the environment, data collection, and training:

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant runner as "Runner"
    participant mac as "Multi-Agent Controller"
    participant agents as "Agents"
    participant env as "Environment"
    participant buffer as "Replay Buffer"
    participant learner as "Learner"
    
    main ->> runner: Initialize
    
    loop For each episode
        runner ->> env: Reset environment
        env ->> runner: Initial state
        
        loop Until episode ends
            runner ->> mac: get_actions(state)
            mac ->> agents: Process state
            agents ->> mac: Return actions/values
            mac ->> runner: Return actions
            runner ->> env: Step(actions)
            env ->> runner: next_state, rewards, done
            runner ->> buffer: Store experience
            
            alt Training step
                runner ->> buffer: Sample batch
                runner ->> learner: Train on batch
                learner ->> agents: Update parameters
            end
        end
    end
```

Sources: [README.md:35-39]()

## Features and Capabilities

### Model Management

PyMARL provides functionality for:
- Saving trained models at configurable intervals
- Loading models for continued training or evaluation
- Generating StarCraft II replays for visualization

Sources: [README.md:57-75]()

### Integration and Deployment

PyMARL supports:
- Docker containerization for reproducible environments
- Experiment management with Sacred
- Comprehensive logging and visualization options

Sources: [README.md:20-24](), [README.md:47-50]()

## Extending PyMARL

The modular design of PyMARL makes it straightforward to extend with new:
- Algorithms and algorithmic components
- Environment integrations
- Runners and execution modes

For detailed guidelines on extending PyMARL, see [Extending PyMARL](#7).

Sources: [README.md:79-80]()

## License

PyMARL is licensed under the Apache License v2.0.

Sources: [README.md:100-102](), [LICENSE:1-202]()

---

