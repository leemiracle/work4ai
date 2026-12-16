<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)

</details>



This document provides an introduction to ns3-gym, a framework that integrates OpenAI Gym with the ns-3 network simulator to facilitate reinforcement learning research in networking. For detailed information about specific components and examples, please refer to the [System Architecture](#2) and [Examples](#5) sections.

## Purpose and Scope

ns3-gym bridges the gap between the popular reinforcement learning (RL) toolkit OpenAI Gym and the de-facto standard network simulator ns-3. This integration enables researchers and developers to apply reinforcement learning techniques to networking problems in a simulated environment before deploying solutions in real-world systems.

The framework allows:
- Creating custom ns-3 networking scenarios that can be controlled by RL agents
- Defining observation spaces, action spaces, and reward functions for networking problems
- Seamless communication between the ns-3 simulation and Python-based RL algorithms

Sources: [README.md:1-4]()

## Framework Architecture

The ns3-gym framework consists of three main components that work together to enable reinforcement learning in network simulations:

```mermaid
graph TD
    subgraph "Python Environment"
        RLAgent["RL Agent"]
        ns3gym["ns3gym Python Package"]
    end
    
    subgraph "ns3-gym Framework"
        OpenGymInterface["OpenGym Interface"]
        OpenGymEnv["OpenGym Environment Base Class"]
        Spaces["OpenGym Spaces"]
        ZMQ["ZeroMQ Communication"]
        Protobuf["Protocol Buffer Messages"]
    end
    
    subgraph "ns-3 Network Simulator"
        ns3Core["ns-3 Core"]
        TCPImpl["TCP Implementation"]
        WifiImpl["WiFi Implementation"]
    end
    
    RLAgent --> ns3gym
    ns3gym <--> ZMQ
    ZMQ <--> OpenGymInterface
    OpenGymInterface <--> OpenGymEnv
    OpenGymEnv --> Spaces
    Spaces <--> Protobuf
    OpenGymEnv <--> ns3Core
    ns3Core --- TCPImpl
    ns3Core --- WifiImpl
```

Sources: [README.md:4-114]()

### Core Components

1. **Python Environment**: Contains the reinforcement learning agent and the ns3gym Python package that interfaces with ns-3.

2. **ns3-gym Framework**: The middleware that connects the Python environment with the ns-3 simulator, consisting of:
   - OpenGym Interface: Handles communication between ns-3 and OpenAI Gym
   - OpenGym Environment Base Class: Provides the structure for creating custom environments
   - OpenGym Spaces: Defines observation and action spaces
   - ZeroMQ Communication: Manages message passing between processes
   - Protocol Buffer Messages: Serializes data for inter-process communication

3. **ns-3 Network Simulator**: The underlying network simulator that models various networking scenarios and protocols.

Sources: [README.md:114-124]()

## Implementation Details

### Communication Flow

The following diagram illustrates how data flows between the RL agent and the ns-3 simulation:

```mermaid
sequenceDiagram
    participant Agent as "RL Agent (Python)"
    participant ns3gym as "ns3gym Package"
    participant OpenGym as "OpenGym Interface"
    participant Simulation as "ns-3 Simulation"
    
    Agent->>ns3gym: Initialize environment
    ns3gym->>OpenGym: Connect via ZMQ
    OpenGym->>Simulation: Register callbacks
    
    loop Simulation Steps
        Simulation->>OpenGym: Get observation
        OpenGym->>ns3gym: Send observation
        ns3gym->>Agent: Provide observation
        Agent->>Agent: Compute action
        Agent->>ns3gym: Send action
        ns3gym->>OpenGym: Forward action
        OpenGym->>Simulation: Execute action
        Simulation->>OpenGym: Calculate reward
        OpenGym->>ns3gym: Send reward
        ns3gym->>Agent: Provide reward
    end
```

Sources: [README.md:95-113]()

### Interface Implementation

The ns3-gym framework implements a standard interface that consists of the following key methods, which need to be implemented for any custom environment:

| Method | Purpose |
|--------|---------|
| `GetObservationSpace()` | Defines the structure and bounds of the observation space |
| `GetActionSpace()` | Defines the structure and bounds of the action space |
| `GetObservation()` | Returns the current state of the environment |
| `GetReward()` | Calculates and returns the reward |
| `GetGameOver()` | Determines if the episode has ended |
| `GetExtraInfo()` | Provides additional information about the environment |
| `ExecuteActions()` | Applies the agent's actions to the environment |

Sources: [README.md:114-124](), [examples/rl-tcp/tcp-rl-env.h:50-55]()

## RL-TCP Example

One of the key examples provided with ns3-gym is the RL-TCP agent, which enables reinforcement learning-based TCP congestion control. The framework offers two interfaces for TCP:

1. **Event-based interface**: Provides detailed control over TCP events like packet acknowledgments and congestion events.
2. **Time-based interface**: Aggregates TCP statistics over time intervals for more stable observation spaces.

The following diagram shows the interaction between the RL agent and TCP within the ns-3 simulation:

```mermaid
graph TD
    subgraph "Python Environment"
        TcpRL["TcpRL Agent"]
        ns3gym["ns3gym Package"]
    end
    
    subgraph "ns-3 Simulation"
        TcpEventGymEnv["TcpEventGymEnv"]
        TcpTimeStepGymEnv["TcpTimeStepGymEnv"]
        TcpSocketBase["TcpSocketBase"]
    end
    
    TcpRL --> ns3gym
    ns3gym <--> TcpEventGymEnv
    ns3gym <--> TcpTimeStepGymEnv
    TcpEventGymEnv --> TcpSocketBase
    TcpTimeStepGymEnv --> TcpSocketBase
    
    classDef important stroke-width:2px;
    class TcpEventGymEnv,TcpTimeStepGymEnv important
```

The RL-TCP implementation allows controlling TCP congestion parameters:

| Parameter | Description |
|-----------|-------------|
| Congestion Window (`cWnd`) | Controls the number of unacknowledged packets in flight |
| Slow Start Threshold (`ssThresh`) | Determines when TCP switches from slow start to congestion avoidance |

Sources: [README.md:157-181](), [examples/rl-tcp/tcp_base.py:7-138](), [examples/rl-tcp/tcp-rl-env.h:36-192]()

## Getting Started

To start using ns3-gym, you need to:

1. Install the necessary dependencies (ZMQ, Protocol Buffers)
2. Install ns-3 and the ns3-gym module
3. Install the ns3gym Python package
4. Create or modify an ns-3 simulation script to implement the OpenGym interface
5. Create a Python script that uses the ns3gym package to interact with the simulation

For detailed installation instructions, refer to the [Installation and Setup](#3) page.

Sources: [README.md:6-85]()

## Conclusion

ns3-gym provides a powerful framework for applying reinforcement learning techniques to networking problems by bridging the gap between OpenAI Gym and ns-3. The framework is flexible and can be extended to various networking scenarios, from cognitive radio to TCP congestion control.

For more detailed information about the system architecture, refer to the [System Architecture](#2) page. To learn about the various examples included with ns3-gym, see the [Examples](#5) page.

---

