<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · extra page Crawler Environment · fetched 2026-11-13 -->

# Crawler Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2_continuous-control/Crawler.ipynb](p2_continuous-control/Crawler.ipynb)
- [p2_continuous-control/README.md](p2_continuous-control/README.md)

</details>



## Purpose and Scope

This document describes the Crawler environment, a Unity ML-Agents environment used for training reinforcement learning agents to perform continuous control tasks. The Crawler environment features a four-legged creature that must learn to walk forward without falling. It serves as an optional, more challenging extension to the Reacher environment covered in [Reacher Environment](#3.1.1).

Sources: [p2_continuous-control/README.md:70-75]()

## Overview

The Crawler environment presents a complex locomotion task where a creature with four legs must coordinate multiple joints to achieve forward movement. This environment is particularly useful for testing and developing algorithms that can handle high-dimensional continuous action spaces and complex coordination tasks.

![Crawler](https://user-images.githubusercontent.com/10624937/43851646-d899bf20-9b00-11e8-858c-29b5c2c94ccc.png)

Sources: [p2_continuous-control/README.md:72-75]()

## Environment Characteristics

### State and Action Spaces

The Crawler environment has the following characteristics:

| Feature | Description |
|---------|-------------|
| Agents | Multiple agents available (12 by default) |
| State Space | Vector observation space, high-dimensional |
| Action Space | Continuous, vector action space |
| Reward Function | Rewards for forward movement, penalties for inefficient movement |

Each agent observes its own state vector, which includes information about joint rotations, velocities, and positions. The action space consists of continuous torque values applied to the various joints of the creature.

Sources: [p2_continuous-control/Crawler.ipynb:90-105]()

### Environment-Agent Interaction

```mermaid
sequenceDiagram
    title "Crawler Environment Interaction Loop"
    participant "Agent" as agent
    participant "Crawler Environment" as env
    
    agent->>env: Initialize Environment
    env->>agent: Reset Environment (Initial State)
    loop Until Episode Ends
        agent->>env: Select Action (Torque Values)
        Note over agent,env: Actions clipped between -1 and 1
        env->>agent: Return Next State
        env->>agent: Return Reward
        env->>agent: Return Done Flag
        Note over agent: Update Policy Based on Experience
    end
```

Sources: [p2_continuous-control/Crawler.ipynb:126-142]()

## System Architecture

The Crawler environment integrates with the Unity ML-Agents framework, which facilitates communication between the Python reinforcement learning algorithms and the Unity simulation environment.

```mermaid
graph TD
    title "Crawler Environment System Architecture"
    
    subgraph "Python Layer"
        RL["Reinforcement Learning Algorithm"]
        API["Unity ML-Agents Python API"]
    end
    
    subgraph "Unity Environment"
        Brain["Crawler Brain"]
        Agents["Crawler Agents"]
        Physics["Physics Simulation"]
        Reward["Reward Calculation"]
    end
    
    RL <--> API
    API <--> Brain
    Brain <--> Agents
    Agents <--> Physics
    Agents <--> Reward
    
    class RL,API,Brain,Agents,Physics,Reward "";
```

Sources: [p2_continuous-control/Crawler.ipynb:24-25](), [p2_continuous-control/Crawler.ipynb:70-72]()

## Environment Setup

To use the Crawler environment, you must first download the appropriate version for your operating system and set up the environment.

### Download Links

The environment can be downloaded from the following links based on your operating system:

- Linux: [Crawler_Linux.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Linux.zip)
- Mac OSX: [Crawler.app.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler.app.zip)
- Windows (32-bit): [Crawler_Windows_x86.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Windows_x86.zip)
- Windows (64-bit): [Crawler_Windows_x86_64.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Windows_x86_64.zip)

For AWS users, a headless version is available: [Crawler_Linux_NoVis.zip](https://s3-us-west-1.amazonaws.com/udacity-drlnd/P2/Crawler/Crawler_Linux_NoVis.zip)

Sources: [p2_continuous-control/README.md:79-87]()

### Initialization and Basic Usage

The following diagram illustrates the process of initializing and using the Crawler environment:

```mermaid
graph TD
    title "Crawler Environment Initialization and Usage"
    
    ImportPackages["Import Packages"]
    InitEnv["Initialize Environment"]
    GetBrain["Get Default Brain"]
    ResetEnv["Reset Environment"]
    GetStateSpace["Get State Space Information"]
    GetActionSpace["Get Action Space Information"]
    SelectActions["Select Actions"]
    StepEnv["Step Environment"]
    ProcessFeedback["Process Environment Feedback"]
    CloseEnv["Close Environment"]
    
    ImportPackages --> InitEnv
    InitEnv --> GetBrain
    GetBrain --> ResetEnv
    ResetEnv --> GetStateSpace
    GetStateSpace --> GetActionSpace
    GetActionSpace --> SelectActions
    SelectActions --> StepEnv
    StepEnv --> ProcessFeedback
    ProcessFeedback --"Loop until episode ends"--> SelectActions
    ProcessFeedback --"Episode ended"--> CloseEnv
    
    class ImportPackages,InitEnv,GetBrain,ResetEnv,GetStateSpace,GetActionSpace,SelectActions,StepEnv,ProcessFeedback,CloseEnv "";
```

Sources: [p2_continuous-control/Crawler.ipynb:23-158]()

### Code Example for Basic Interaction

To interact with the Crawler environment, you need to:

1. Import the necessary packages
2. Initialize the environment
3. Get the default brain
4. Reset the environment to get the initial state
5. Take actions and process feedback in a loop

The code for this is demonstrated in [p2_continuous-control/Crawler.ipynb:23-142]().

## Agent Structure and Control

The Crawler agent consists of a creature with four legs and multiple joints. Each joint can be controlled independently through the application of torques within the range of [-1, 1].

```mermaid
graph TD
    title "Crawler Agent Structure"
    
    Body["Body"]
    
    LegFL["Front Left Leg"]
    LegFR["Front Right Leg"]
    LegBL["Back Left Leg"]
    LegBR["Back Right Leg"]
    
    JointFL1["Front Left Hip Joint"]
    JointFL2["Front Left Knee Joint"]
    JointFR1["Front Right Hip Joint"]
    JointFR2["Front Right Knee Joint"]
    JointBL1["Back Left Hip Joint"]
    JointBL2["Back Left Knee Joint"]
    JointBR1["Back Right Hip Joint"]
    JointBR2["Back Right Knee Joint"]
    
    Body --- LegFL
    Body --- LegFR
    Body --- LegBL
    Body --- LegBR
    
    LegFL --- JointFL1
    LegFL --- JointFL2
    LegFR --- JointFR1
    LegFR --- JointFR2
    LegBL --- JointBL1
    LegBL --- JointBL2
    LegBR --- JointBR1
    LegBR --- JointBR2
    
    class Body,LegFL,LegFR,LegBL,LegBR,JointFL1,JointFL2,JointFR1,JointFR2,JointBL1,JointBL2,JointBR1,JointBR2 "";
```

Sources: [p2_continuous-control/README.md:72-75]()

## Training Process

Training an agent in the Crawler environment involves implementing a reinforcement learning algorithm that can handle continuous action spaces. Common algorithms suitable for this environment include:

- Deep Deterministic Policy Gradient (DDPG)
- Proximal Policy Optimization (PPO)
- Twin Delayed DDPG (TD3)
- Soft Actor-Critic (SAC)

```mermaid
graph LR
    title "Crawler Training Process"
    
    Initialize["Initialize Agent and Environment"]
    Collect["Collect Experience"]
    Update["Update Policy"]
    Evaluate["Evaluate Performance"]
    
    Initialize --> Collect
    Collect --> Update
    Update --> Collect
    Collect --"Periodically"--> Evaluate
    Evaluate --"Continue Training"--> Collect
    Evaluate --"Target Performance Reached"--> Finish["Finish Training"]
    
    class Initialize,Collect,Update,Evaluate,Finish "";
```

Sources: [p2_continuous-control/Crawler.ipynb:164-170]()

## Related Information

For more detailed information about reinforcement learning algorithms suitable for continuous control tasks, see [DDPG (Deep Deterministic Policy Gradients)](#2.1) and [Actor-Critic Models](#2.2).

For comparison with other continuous control environments, see [Reacher Environment](#3.1.1) and [BipedalWalker Environment](#3.1.3).

## Conclusion

The Crawler environment presents a challenging continuous control task that requires the coordination of multiple joints to achieve effective locomotion. It serves as an excellent testbed for advanced reinforcement learning algorithms that can handle high-dimensional continuous action spaces. By successfully training an agent in this environment, you demonstrate the ability to solve complex coordination problems using reinforcement learning techniques.

---

