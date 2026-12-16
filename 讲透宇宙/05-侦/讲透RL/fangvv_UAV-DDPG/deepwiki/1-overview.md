<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This documentation covers UAV-DDPG, a repository that implements a Deep Deterministic Policy Gradient (DDPG) approach to computation offloading optimization in Unmanned Aerial Vehicle (UAV)-assisted Mobile Edge Computing (MEC) systems. The system optimizes user scheduling, task offloading ratio, UAV flight angle, and flight speed to minimize processing delay. 

The repository contains implementations of multiple reinforcement learning algorithms focused on this optimization problem, with DDPG being the primary approach. For specific information on the individual reinforcement learning algorithms, see [Reinforcement Learning Algorithms](#3).

Sources: [README.md:3-5]()

## System Architecture

The UAV-DDPG repository implements a complete reinforcement learning framework for UAV-assisted MEC optimization. Below is the high-level architecture:

```mermaid
graph TD
    subgraph "UAV-DDPG System"
        Environment["UAV Environment"]
        Algorithms["Reinforcement Learning Algorithms"]
        Utils["Utility Components"]
        
        Environment --> |"provides state,\nreward to"| Algorithms
        Algorithms --> |"executes actions in"| Environment
        Utils --> |"supports"| Algorithms
        Utils --> |"supports"| Environment
    end
    
    subgraph "Environment Components"
        Environment --> UavEnv["UAVEnv Class"]
        UavEnv --> StateSpace["State Space"]
        UavEnv --> ActionSpace["Action Space"]
        UavEnv --> RewardFunction["Reward Function"]
        UavEnv --> TransitionDynamics["Transition Dynamics"]
    end
    
    subgraph "Algorithm Components"
        Algorithms --> DDPG["DDPG"]
        Algorithms --> DQN["DQN"]
        Algorithms --> ActorCritic["Actor-Critic"]
    end
    
    subgraph "Utility Components"
        Utils --> StateNorm["State Normalization"]
        Utils --> Baselines["Baseline Approaches"]
        Baselines --> EdgeOnly["Edge-only Computation"]
        Baselines --> LocalOnly["Local-only Computation"]
    end
```

Sources: [README.md:3-7]()

## UAV-Assisted MEC System

The system models a scenario where a UAV serves as a mobile edge computing platform for multiple User Equipment (UE) devices. The UAV can position itself optimally to reduce communication delay and provide computational resources to offload tasks from UEs.

```mermaid
graph TD
    UAV["UAV with Edge Computing"] --- UE1["User Equipment 1"]
    UAV --- UE2["User Equipment 2"]
    UAV --- UE3["User Equipment 3"]
    UAV --- UE4["User Equipment 4"]
    
    UE1 --- Task1["Computational Task"]
    UE2 --- Task2["Computational Task"]
    UE3 --- Task3["Computational Task"]
    UE4 --- Task4["Computational Task"]
    
    Task1 --- Decision1{"Offloading Decision"}
    Task2 --- Decision2{"Offloading Decision"}
    Task3 --- Decision3{"Offloading Decision"}
    Task4 --- Decision4{"Offloading Decision"}
    
    Decision1 --- LocalExec1["Local Execution"]
    Decision1 --- Offload1["Offload to UAV"]
    Decision2 --- LocalExec2["Local Execution"]
    Decision2 --- Offload2["Offload to UAV"]
    Decision3 --- LocalExec3["Local Execution"]
    Decision3 --- Offload3["Offload to UAV"]
    Decision4 --- LocalExec4["Local Execution"]
    Decision4 --- Offload4["Offload to UAV"]
```

### Optimization Objectives

The system aims to minimize the maximum processing delay across all UEs by jointly optimizing:

1. User scheduling (which UE to serve)
2. Task offloading ratio (what portion of tasks to offload)
3. UAV flight angle and flight speed (UAV positioning)

Sources: [README.md:5]()

## Key Components

### UAV Environment (UAVEnv)

The UAV Environment models the state space, action space, and dynamics of the UAV-assisted MEC system. It provides the interface for reinforcement learning algorithms to interact with the simulated environment.

Key aspects include:
- State representation (UAV position, battery, UE locations, task characteristics)
- Action space (UE selection, flight control, offloading ratio)
- Reward calculation based on processing delay
- Transition dynamics

For more details on the environment model, see [UAV Environment](#2).

### Reinforcement Learning Algorithms

The repository implements several reinforcement learning algorithms to solve the optimization problem:

1. **DDPG (Deep Deterministic Policy Gradient)**: The primary algorithm designed to handle continuous action spaces in the UAV-MEC environment. It uses actor-critic architecture with deep neural networks.

2. **DQN (Deep Q-Network)**: Implemented as a comparative baseline, handling discrete action spaces.

3. **Actor-Critic**: Another implemented algorithm that combines policy-based and value-based methods.

For detailed information about each algorithm, see [Reinforcement Learning Algorithms](#3).

```mermaid
graph LR
    subgraph "Algorithm Implementations"
        DDPG["DDPG"] --- DDPG_Default["Default Implementation"]
        DDPG --- DDPG_NoNoise["Without Behavior Noise"]
        DDPG --- DDPG_NoNorm["Without State Normalization"]
        
        DQN["DQN"] --- DQN_Implementation["DQN Implementation"]
        
        AC["Actor-Critic"] --- AC_Implementation["AC Implementation"]
    end
```

Sources: [README.md:5]()

### DDPG Algorithm Data Flow

The following diagram illustrates the data flow in the DDPG algorithm implementation:

```mermaid
flowchart TD
    S["Raw State"] --> SN["StateNormalization.normalize()"]
    SN --> NS["Normalized State"]
    NS --> AN["Actor Network"]
    NS --> CN["Critic Network"]
    
    AN --> A["Action"]
    A --> EN["Exploration Noise"]
    EN --> FA["Final Action"]
    
    FA --> ENV["UAVEnv.step()"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    
    NS2 --> SN2["StateNormalization.normalize()"]
    SN2 --> NNS["Normalized Next State"]
    
    NS & A & R & NNS --> ER["Experience Replay Buffer"]
    ER --> B["Batch Samples"]
    
    B --> TAN["Target Actor Network"]
    B --> TCN["Target Critic Network"]
    TAN & TCN --> TD["Calculate TD Error"]
    TD --> CU["Critic Update"]
    CU --> CN
    
    B & CN --> PG["Policy Gradient"]
    PG --> AU["Actor Update"]
    AU --> AN
    
    CN -- "Soft Update" --> TCN
    AN -- "Soft Update" --> TAN
```

Sources: [README.md:5]()

## Utility Components

### State Normalization

State normalization is a key utility that improves the stability and performance of the reinforcement learning algorithms by normalizing the state space to a standard range. For more details, see [State Normalization](#4).

### Baseline Approaches

The repository implements two baseline approaches for comparison:

1. **Edge-only Computation**: All computation tasks are offloaded to the UAV edge server.
2. **Local-only Computation**: All computation tasks are executed locally on the UEs.

These baselines provide performance benchmarks against which the reinforcement learning algorithms are evaluated. For more information on baseline approaches, see [Baseline Approaches](#5).

## Technology Stack

The implementation uses TensorFlow 1.X for building and training the neural networks used in the reinforcement learning algorithms.

Sources: [README.md:11]()

## Research Paper

This repository is the official implementation of the paper "Computation Offloading Optimization for UAV-assisted Mobile Edge Computing: A Deep Deterministic Policy Gradient Approach" published in Wireless Networks. The paper demonstrates that the DDPG-based algorithm can quickly converge to the optimum and achieve significant improvements in processing delay compared to baseline algorithms.

Sources: [README.md:3-7]()

## Code and Environment Relationship

The following diagram maps the high-level concepts to their code implementations:

```mermaid
graph TD
    subgraph "Core Code Components"
        UAVEnv["UAVEnv Class"] --> StateRep["State Representation"]
        UAVEnv --> ActionSpace["Action Space Definition"]
        UAVEnv --> StepFunction["step() Function"]
        UAVEnv --> RewardCalc["Reward Calculation"]
        
        DDPG["DDPG Algorithm"] --> ActorNetwork["Actor Network"]
        DDPG --> CriticNetwork["Critic Network"] 
        DDPG --> ReplayBuffer["Experience Replay Buffer"]
        DDPG --> NoiseProccess["Exploration Noise Process"]
        
        StateNorm["StateNormalization Class"] --> NormalizeFunc["normalize() Function"]
        StateNorm --> DenormalizeFunc["denormalize() Function"]
    end
    
    subgraph "System Concepts"
        UAVModel["UAV Mobility Model"] --> UAVEnv
        UEModel["UE Communication Model"] --> UAVEnv
        CompModel["Computation Model"] --> UAVEnv
        
        PolicyLearning["Policy Learning"] --> DDPG
        ValueEstimation["Value Estimation"] --> DDPG
        
        TrainingStability["Training Stability"] --> StateNorm
    end
```

Sources: [README.md:3-7]()

## Repository Organization

The repository is organized to support the implementation of the UAV-assisted MEC system and the reinforcement learning algorithms used to optimize it. The main components include:

1. UAV environment implementation
2. Reinforcement learning algorithm implementations (DDPG, DQN, Actor-Critic)
3. Utility components (state normalization, baseline approaches)
4. Experimental evaluation scripts

For detailed information on specific components, refer to the relevant sections in the documentation.

Sources: [README.md]()

---

