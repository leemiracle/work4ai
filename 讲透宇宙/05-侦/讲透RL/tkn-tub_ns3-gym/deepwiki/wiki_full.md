# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/opengym-2/mygym.cc](examples/opengym-2/mygym.cc)
- [examples/opengym-2/simple_test.py](examples/opengym-2/simple_test.py)
- [examples/opengym-2/test.py](examples/opengym-2/test.py)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [model/container.cc](model/container.cc)
- [model/container.h](model/container.h)
- [model/opengym_env.cc](model/opengym_env.cc)
- [model/opengym_env.h](model/opengym_env.h)
- [model/opengym_interface.cc](model/opengym_interface.cc)
- [model/opengym_interface.h](model/opengym_interface.h)
- [model/spaces.cc](model/spaces.cc)
- [model/spaces.h](model/spaces.h)
- [test/opengym-test-suite.cc](test/opengym-test-suite.cc)

</details>



This document provides a detailed overview of the ns3-gym system architecture, explaining how the framework integrates OpenAI Gym with the ns-3 network simulator, the interaction patterns between components, and the communication flow. For installation instructions, see [Installation and Setup](#3), and for specific environment examples, see [TCP RL Environment](#4) and [Additional Examples](#5).

## High-Level Architecture

### Overall System Architecture
```mermaid
graph TB
    subgraph "Python Environment"
        RLAgent["RL Agent"]
        GymEnv["OpenAI Gym Environment"]
        ns3gym["ns3gym Python Package"]
    end
    
    subgraph "ns3-gym Framework"
        OpenGymInterface["OpenGymInterface"]
        OpenGymEnv["OpenGymEnv Base Class"]
        Spaces["OpenGym Spaces"]
        Containers["OpenGym Containers"]
        ZMQ["ZeroMQ Communication"]
        Protobuf["Protocol Buffer Messages"]
    end
    
    subgraph "ns-3 Network Simulator"
        ns3Core["ns-3 Core"]
        TCPImplementation["TCP Implementation"]
        WifiImplementation["WiFi Implementation"]
        OtherModules["Other ns-3 Modules"]
    end
    
    RLAgent --> GymEnv
    GymEnv --> ns3gym
    ns3gym <--> ZMQ
    ZMQ <--> OpenGymInterface
    OpenGymInterface <--> OpenGymEnv
    OpenGymEnv --> Spaces
    OpenGymEnv --> Containers
    Spaces <--> Protobuf
    Containers <--> Protobuf
    OpenGymEnv <--> ns3Core
    ns3Core --- TCPImplementation
    ns3Core --- WifiImplementation
    ns3Core --- OtherModules
```

Sources: [model/opengym_interface.h](), [model/opengym_env.h](), [model/spaces.h](), [model/container.h](), [README.md]()

The ns3-gym architecture consists of three main components:

1. **Python Environment**: Contains the reinforcement learning agent and the OpenAI Gym interface that the agent interacts with. The `ns3gym` Python package serves as a bridge to the ns-3 simulation.

2. **ns3-gym Framework**: The core of the system that enables communication between Python and ns-3. It includes the interface for message passing (`OpenGymInterface`), base environment class (`OpenGymEnv`), and data structures for representing action and observation spaces (`Spaces` and `Containers`).

3. **ns-3 Network Simulator**: The simulator where network scenarios are defined and executed.

## Core Components and Their Relationships

### Code Entity Mapping
```mermaid
graph LR
    subgraph "Class Hierarchy"
        OpenGymInterface["OpenGymInterface<br>model/opengym_interface.h"]
        OpenGymEnv["OpenGymEnv<br>model/opengym_env.h"]
        CustomEnv["Custom Environment<br>(e.g., TcpGymEnv)"]
        
        OpenGymSpace["OpenGymSpace<br>model/spaces.h"]
        DiscreteSpace["OpenGymDiscreteSpace"]
        BoxSpace["OpenGymBoxSpace"]
        TupleSpace["OpenGymTupleSpace"]
        DictSpace["OpenGymDictSpace"]
        
        OpenGymContainer["OpenGymDataContainer<br>model/container.h"]
        DiscreteContainer["OpenGymDiscreteContainer"]
        BoxContainer["OpenGymBoxContainer"]
        TupleContainer["OpenGymTupleContainer"]
        DictContainer["OpenGymDictContainer"]
    end
    
    OpenGymEnv --> CustomEnv
    OpenGymSpace --> DiscreteSpace
    OpenGymSpace --> BoxSpace
    OpenGymSpace --> TupleSpace
    OpenGymSpace --> DictSpace
    OpenGymContainer --> DiscreteContainer
    OpenGymContainer --> BoxContainer
    OpenGymContainer --> TupleContainer
    OpenGymContainer --> DictContainer
    
    OpenGymInterface -- "Notify()" --> OpenGymEnv
    OpenGymEnv -- "GetObservation()" --> OpenGymContainer
    OpenGymEnv -- "GetActionSpace()" --> OpenGymSpace
    OpenGymEnv -- "GetObservationSpace()" --> OpenGymSpace
```

Sources: [model/opengym_interface.h:34-92](), [model/opengym_env.h:33-64](), [model/spaces.h:30-174](), [model/container.h:31-334]()

## Communication Mechanism

### Inter-Process Communication
The communication between ns-3 and the Python environment is facilitated by ZeroMQ (ZMQ) and Protocol Buffers:

1. **ZeroMQ**: Provides the socket-based communication channel between the ns-3 process and the Python process.

2. **Protocol Buffers**: Used to serialize and deserialize data structures for transmission. The message definitions are automatically generated during the build process.

### Communication Sequence
```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Gym as "OpenAI Gym"
    participant ns3gym as "ns3gym Python Package"
    participant Interface as "OpenGymInterface"
    participant Env as "OpenGymEnv"
    participant ns3 as "ns-3 Simulation"
    
    Note over ns3: Simulation starts
    ns3->>Interface: Create OpenGymInterface
    Interface->>Interface: Init()
    
    Note over Agent: Agent starts
    Agent->>Gym: gym.make('ns3-v0')
    Gym->>ns3gym: Ns3Env()
    ns3gym->>Interface: Connect to socket
    
    Interface->>ns3gym: Send space descriptions
    ns3gym->>Gym: Return observation/action spaces
    Gym->>Agent: Return environment
    
    loop Environment interaction
        Agent->>Gym: agent.get_action(obs)
        Gym->>ns3gym: env.step(action)
        ns3gym->>Interface: Send action
        Interface->>Env: ExecuteActions(action)
        Env->>ns3: Apply action to simulation
        ns3->>Env: Simulation advances
        Env->>Interface: Notify()
        Interface->>Env: GetObservation(), GetReward(), IsGameOver()
        Env->>Interface: Return observation, reward, done, info
        Interface->>ns3gym: Send state information
        ns3gym->>Gym: Return obs, reward, done, info
        Gym->>Agent: Return obs, reward, done, info
        
        alt if done
            break out of loop
        end
    end
    
    Note over ns3: Simulation ends
    ns3->>Interface: NotifySimulationEnd()
    Interface->>ns3gym: Send end notification
    ns3gym->>Gym: Close connection
    Gym->>Agent: End episode
```

Sources: [model/opengym_interface.cc:153-215](), [model/opengym_interface.cc:213-284](), [examples/opengym-2/simple_test.py:24-44]()

## Key Components in Detail

### OpenGymInterface

The `OpenGymInterface` class is the main communication interface between ns-3 and Python. It is implemented as a singleton pattern to ensure only one instance is created.

Key functions:
- `Init()`: Initializes the ZMQ socket and sends simulation initialization message.
- `NotifyCurrentState()`: Sends the current state to the Python agent and receives actions.
- `NotifySimulationEnd()`: Notifies the Python agent about simulation termination.

```
// Callback functions to retrieve environment state
SetGetActionSpaceCb()
SetGetObservationSpaceCb()
SetGetGameOverCb()
SetGetObservationCb()
SetGetRewardCb()
SetGetExtraInfoCb()
SetExecuteActionsCb()
```

Sources: [model/opengym_interface.cc:79-92](), [model/opengym_interface.cc:153-215](), [model/opengym_interface.cc:213-284]()

### OpenGymEnv

`OpenGymEnv` is the abstract base class for all RL environments in ns3-gym. Custom environments must inherit from this class and implement the required virtual methods.

Key virtual methods to implement:
- `GetActionSpace()`: Returns the action space definition.
- `GetObservationSpace()`: Returns the observation space definition.
- `GetGameOver()`: Determines when an episode ends.
- `GetObservation()`: Returns the current observation.
- `GetReward()`: Calculates and returns the reward.
- `GetExtraInfo()`: Provides additional information (optional).
- `ExecuteActions()`: Executes the actions received from the agent.

Sources: [model/opengym_env.h:41-49](), [model/opengym_env.cc:45-99]()

### Spaces and Containers

ns3-gym provides several classes to define action and observation spaces and to store the actual data:

| Space Type | Description | Container Type |
|------------|-------------|----------------|
| `OpenGymDiscreteSpace` | For discrete spaces with n possible values | `OpenGymDiscreteContainer` |
| `OpenGymBoxSpace` | For continuous spaces with ranges | `OpenGymBoxContainer<T>` |
| `OpenGymTupleSpace` | For tuple spaces (composite of other spaces) | `OpenGymTupleContainer` |
| `OpenGymDictSpace` | For dictionary spaces with named spaces | `OpenGymDictContainer` |

Sources: [model/spaces.h:47-174](), [model/container.h:56-334]()

## Creating Custom Environments

To create a custom environment in ns3-gym, you need to:

1. Inherit from `OpenGymEnv` and implement all required virtual methods.
2. Define the observation and action spaces.
3. Implement the logic to generate observations, calculate rewards, and process actions.

Example structure:

```mermaid
graph TD
    OpenGymEnv["OpenGymEnv<br>Abstract Base Class"]
    TcpGymEnv["TcpGymEnv<br>TCP Base Environment"]
    TcpEventGymEnv["TcpEventGymEnv<br>Event-Based TCP Environment"]
    TcpTimeStepGymEnv["TcpTimeStepGymEnv<br>Time-Based TCP Environment"]
    
    OpenGymEnv --> TcpGymEnv
    TcpGymEnv --> TcpEventGymEnv
    TcpGymEnv --> TcpTimeStepGymEnv
```

Sources: [examples/rl-tcp/tcp-rl-env.h:36-190](), [examples/rl-tcp/tcp-rl-env.cc:34-662](), [examples/opengym-2/mygym.cc:31-221]()

## Integration with ns-3

The ns3-gym framework integrates with ns-3 by:

1. Creating a custom environment that inherits from `OpenGymEnv`
2. Interfacing with existing ns-3 modules through callbacks
3. Using the `OpenGymInterface` for communication with the Python agent

Example from TCP RL Environment showing integration with TCP congestion control:

```
// TCP congestion control interface
virtual uint32_t GetSsThresh (Ptr<const TcpSocketState> tcb, uint32_t bytesInFlight);
virtual void IncreaseWindow (Ptr<TcpSocketState> tcb, uint32_t segmentsAcked);
virtual void PktsAcked (Ptr<TcpSocketState> tcb, uint32_t segmentsAcked, const Time& rtt);
virtual void CongestionStateSet (Ptr<TcpSocketState> tcb, const TcpSocketState::TcpCongState_t newState);
virtual void CwndEvent (Ptr<TcpSocketState> tcb, const TcpSocketState::TcpCAEvent_t event);
```

Sources: [examples/rl-tcp/tcp-rl-env.h:65-70](), [examples/rl-tcp/tcp-rl-env.cc:336-404]()

## Python Interface

On the Python side, the `ns3gym` package provides the necessary interface to connect to the ns-3 simulation:

1. `Ns3Env` class: Main interface that connects to ns-3 simulation.
2. Observation and action space conversion between Python and C++.
3. ZMQ socket management for communication.

Example Python agent:

```python
import gym
import ns3gym
env = ns3env.Ns3Env()  # Create environment
obs = env.reset()      # Reset environment

while True:
  action = agent.get_action(obs)  # Agent decides action
  obs, reward, done, info = env.step(action)  # Send action and get new state
  
  if done:
    break
env.close()
```

Sources: [examples/opengym-2/simple_test.py:14-49](), [examples/opengym-2/test.py:24-68]()

## Conclusion

The ns3-gym architecture provides a flexible framework for applying reinforcement learning to networking problems. By bridging OpenAI Gym and ns-3 through a well-defined interface, it enables researchers to leverage the power of modern RL algorithms while using a sophisticated network simulator. The modular design with clear separation between the Python environment, communication layer, and ns-3 simulation allows for extensibility and customization for various networking scenarios.

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/opengym-2/mygym.cc](examples/opengym-2/mygym.cc)
- [examples/opengym-2/simple_test.py](examples/opengym-2/simple_test.py)
- [examples/opengym-2/test.py](examples/opengym-2/test.py)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [model/container.cc](model/container.cc)
- [model/container.h](model/container.h)
- [model/opengym_env.cc](model/opengym_env.cc)
- [model/opengym_env.h](model/opengym_env.h)
- [model/opengym_interface.cc](model/opengym_interface.cc)
- [model/opengym_interface.h](model/opengym_interface.h)
- [model/spaces.cc](model/spaces.cc)
- [model/spaces.h](model/spaces.h)
- [test/opengym-test-suite.cc](test/opengym-test-suite.cc)

</details>



This page documents the core components of the ns3-gym framework. It focuses on the foundational classes that enable integration between the ns-3 network simulator and OpenAI Gym for reinforcement learning applications in networking research. For information about the Python interface that connects to these components, see [Python Interface](#2.2).

## Overview

The ns3-gym framework consists of four core components that work together to create a bridge between the ns-3 network simulator and the OpenAI Gym reinforcement learning framework:

1. **OpenGymInterface**: Manages communication between ns-3 and Python using ZeroMQ
2. **OpenGymEnv**: Base class for creating custom RL environments in ns-3
3. **OpenGymSpace**: Classes that define observation and action spaces
4. **OpenGymDataContainer**: Classes for transferring data between ns-3 and OpenAI Gym

The following diagram illustrates how these components interact:

```mermaid
graph TD
    subgraph "ns-3 Simulator"
        NS3["ns-3 Simulation"]
        OGE["OpenGymEnv"]
        OGI["OpenGymInterface"]
        OGSPACE["OpenGymSpace"]
        OGDATA["OpenGymDataContainer"]
    end
    
    subgraph "Python Environment"
        PY["ns3gym Python Module"]
        GYM["OpenAI Gym"]
        AGENT["RL Agent"]
    end
    
    NS3 --> OGE
    OGE --> OGI
    OGE --> OGSPACE
    OGE --> OGDATA
    OGI <--> PY
    PY --> GYM
    GYM --> AGENT
    
    classDef core fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class OGE,OGI,OGSPACE,OGDATA core
```

Sources: [model/opengym_interface.h:33-95](), [model/opengym_env.h:33-66](), [model/spaces.h:30-175](), [model/container.h:31-336]()

## OpenGymInterface

The `OpenGymInterface` class serves as the communication bridge between ns-3 and the Python environment. It manages the ZeroMQ socket connection and handles Protocol Buffer message serialization.

### Singleton Design Pattern

`OpenGymInterface` implements a singleton design pattern, ensuring only one instance exists per port:

```mermaid
sequenceDiagram
    participant Client as "ns-3 Component"
    participant OGI as "OpenGymInterface::Get(port)"
    participant Singleton as "OpenGymInterface Instance"
    
    Client->>OGI: Call Get(port)
    OGI->>OGI: Check if instance exists
    alt Instance does not exist
        OGI->>Singleton: Create new instance
        Singleton-->>OGI: Return new instance
    else Instance exists
        OGI->>Singleton: Return existing instance
    end
    OGI-->>Client: Return singleton instance
```

Sources: [model/opengym_interface.cc:51-70]()

### Communication Flow

The communication between ns-3 and Python follows this sequence:

```mermaid
sequenceDiagram
    participant NS3 as "ns-3 Simulation"
    participant OGEnv as "OpenGymEnv"
    participant OGI as "OpenGymInterface"
    participant ZMQ as "ZeroMQ Channel"
    participant Py as "Python Gym Agent"
    
    NS3->>OGEnv: Simulation event occurs
    OGEnv->>OGI: Notify()
    OGI->>OGI: NotifyCurrentState()
    
    alt First notification
        OGI->>OGI: Init()
        OGI->>ZMQ: Send SimInitMsg (spaces)
        ZMQ->>Py: SimInitMsg
        Py->>ZMQ: SimInitAck
        ZMQ->>OGI: Receive SimInitAck
    end
    
    OGI->>OGEnv: GetObservation(), GetReward(), IsGameOver()
    OGEnv-->>OGI: Return observation, reward, done
    OGI->>ZMQ: Send EnvStateMsg
    ZMQ->>Py: EnvStateMsg
    Py->>ZMQ: EnvActMsg
    ZMQ->>OGI: Receive EnvActMsg
    OGI->>OGEnv: ExecuteActions(action)
    OGEnv->>NS3: Apply actions to simulation
```

Sources: [model/opengym_interface.cc:153-286]()

### Key Methods

| Method | Description | Source |
|--------|-------------|--------|
| `Get(uint32_t port)` | Get singleton instance | [model/opengym_interface.cc:51-56]() |
| `Init()` | Initialize ZMQ connection and send spaces | [model/opengym_interface.cc:153-211]() |
| `NotifyCurrentState()` | Send current state and receive actions | [model/opengym_interface.cc:213-286]() |
| `NotifySimulationEnd()` | Signal end of simulation | [model/opengym_interface.cc:297-304]() |
| `SetGetActionSpaceCb()` | Register callback for getting action space | [model/opengym_interface.cc:105-109]() |
| `SetGetObservationSpaceCb()` | Register callback for getting observation space | [model/opengym_interface.cc:111-116]() |

Sources: [model/opengym_interface.h:33-95](), [model/opengym_interface.cc:33-404]()

## OpenGymEnv

The `OpenGymEnv` class defines the base interface for all RL environments in ns3-gym. To create a custom environment, developers must inherit from this class and implement its pure virtual methods.

### Class Interface

```mermaid
classDiagram
    class OpenGymEnv {
        <<abstract>>
        +SetOpenGymInterface(openGymInterface)
        +Notify()
        +NotifySimulationEnd()
        +GetActionSpace()* abstract
        +GetObservationSpace()* abstract
        +GetGameOver()* abstract
        +GetObservation()* abstract
        +GetReward()* abstract
        +GetExtraInfo()* abstract
        +ExecuteActions(action)* abstract
        #m_openGymInterface: Ptr~OpenGymInterface~
    }
    
    class MyGymEnv {
        +GetActionSpace()
        +GetObservationSpace()
        +GetGameOver()
        +GetObservation()
        +GetReward()
        +GetExtraInfo()
        +ExecuteActions(action)
    }
    
    OpenGymEnv <|-- MyGymEnv
```

Sources: [model/opengym_env.h:33-66](), [model/opengym_env.cc:31-100]()

### Required Methods for Subclasses

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `GetActionSpace()` | Define the structure of valid actions | `Ptr<OpenGymSpace>` |
| `GetObservationSpace()` | Define the structure of observations | `Ptr<OpenGymSpace>` |
| `GetGameOver()` | Determine if the episode is done | `bool` |
| `GetObservation()` | Get current environment state | `Ptr<OpenGymDataContainer>` |
| `GetReward()` | Calculate current reward | `float` |
| `GetExtraInfo()` | Provide additional debug info | `std::string` |
| `ExecuteActions()` | Apply actions to the environment | `bool` |

Example implementation from the `mygym.cc` example:

```cpp
Ptr<OpenGymSpace>
MyGymEnv::GetActionSpace()
{
  uint32_t nodeNum = 5;
  float low = 0.0;
  float high = 10.0;
  std::vector<uint32_t> shape = {nodeNum,};
  std::string dtype = TypeNameGet<uint32_t> ();

  Ptr<OpenGymDiscreteSpace> discrete = CreateObject<OpenGymDiscreteSpace> (nodeNum);
  Ptr<OpenGymBoxSpace> box = CreateObject<OpenGymBoxSpace> (low, high, shape, dtype);

  Ptr<OpenGymDictSpace> space = CreateObject<OpenGymDictSpace> ();
  space->Add("myActionVector", box);
  space->Add("myActionValue", discrete);

  return space;
}
```

Sources: [examples/opengym-2/mygym.cc:85-126](), [model/opengym_env.h:41-49]()

## OpenGymSpace

The `OpenGymSpace` classes define the structure of observation and action spaces. These classes correspond to the spaces in OpenAI Gym and allow ns-3 to describe the format of data exchanged with the Python agent.

### Class Hierarchy

```mermaid
classDiagram
    class OpenGymSpace {
        <<abstract>>
        +GetSpaceDescription()* abstract
        +Print(where)* abstract
    }
    
    class OpenGymDiscreteSpace {
        -m_n: int
        +OpenGymDiscreteSpace(n)
        +GetN()
        +GetSpaceDescription()
        +Print(where)
    }
    
    class OpenGymBoxSpace {
        -m_low: float
        -m_high: float
        -m_shape: vector~uint32_t~
        -m_dtypeName: string
        +OpenGymBoxSpace(low, high, shape, dtype)
        +GetLow()
        +GetHigh()
        +GetShape()
        +GetSpaceDescription()
        +Print(where)
    }
    
    class OpenGymTupleSpace {
        -m_tuple: vector~Ptr~OpenGymSpace~~
        +Add(space)
        +Get(idx)
        +GetSpaceDescription()
        +Print(where)
    }
    
    class OpenGymDictSpace {
        -m_dict: map~string, Ptr~OpenGymSpace~~
        +Add(key, space)
        +Get(key)
        +GetSpaceDescription()
        +Print(where)
    }
    
    OpenGymSpace <|-- OpenGymDiscreteSpace
    OpenGymSpace <|-- OpenGymBoxSpace
    OpenGymSpace <|-- OpenGymTupleSpace
    OpenGymSpace <|-- OpenGymDictSpace
```

Sources: [model/spaces.h:30-175](), [model/spaces.cc:30-433]()

### Space Types

| Space Type | Description | Example Use Case |
|------------|-------------|------------------|
| `OpenGymDiscreteSpace` | Space with n discrete options | Selecting from a finite set of actions |
| `OpenGymBoxSpace` | Continuous n-dimensional space | Continuous observations or actions with bounds |
| `OpenGymTupleSpace` | Tuple of multiple spaces | Combining different space types |
| `OpenGymDictSpace` | Dictionary mapping names to spaces | Organizing related spaces with named access |

Usage example:

```cpp
// Create a discrete space with 10 options
Ptr<OpenGymDiscreteSpace> discreteSpace = CreateObject<OpenGymDiscreteSpace>(10);

// Create a 2D continuous space with bounds
float low = 0.0;
float high = 1.0;
std::vector<uint32_t> shape = {2};
std::string dtype = TypeNameGet<float>();
Ptr<OpenGymBoxSpace> boxSpace = CreateObject<OpenGymBoxSpace>(low, high, shape, dtype);

// Create a dictionary space with both spaces
Ptr<OpenGymDictSpace> dictSpace = CreateObject<OpenGymDictSpace>();
dictSpace->Add("discrete", discreteSpace);
dictSpace->Add("continuous", boxSpace);
```

Sources: [model/spaces.h:47-174]()

## OpenGymDataContainer

The `OpenGymDataContainer` classes are used to transfer actual data values between ns-3 and the Python agent. Each container type corresponds to a specific space type and handles data serialization.

### Class Hierarchy

```mermaid
classDiagram
    class OpenGymDataContainer {
        <<abstract>>
        +GetDataContainerPbMsg()* abstract
        +Print(where)* abstract
        +CreateFromDataContainerPbMsg(dataContainer)$ static
    }
    
    class OpenGymDiscreteContainer {
        -m_n: uint32_t
        -m_value: uint32_t
        +OpenGymDiscreteContainer(n)
        +SetValue(value)
        +GetValue()
        +GetDataContainerPbMsg()
        +Print(where)
    }
    
    class OpenGymBoxContainer~T~ {
        -m_shape: vector~uint32_t~
        -m_dtype: Dtype
        -m_data: vector~T~
        +OpenGymBoxContainer(shape)
        +AddValue(value)
        +GetValue(idx)
        +SetData(data)
        +GetData()
        +GetShape()
        +GetDataContainerPbMsg()
        +Print(where)
    }
    
    class OpenGymTupleContainer {
        -m_tuple: vector~Ptr~OpenGymDataContainer~~
        +Add(container)
        +Get(idx)
        +GetDataContainerPbMsg()
        +Print(where)
    }
    
    class OpenGymDictContainer {
        -m_dict: map~string, Ptr~OpenGymDataContainer~~
        +Add(key, container)
        +Get(key)
        +GetDataContainerPbMsg()
        +Print(where)
    }
    
    OpenGymDataContainer <|-- OpenGymDiscreteContainer
    OpenGymDataContainer <|-- OpenGymBoxContainer
    OpenGymDataContainer <|-- OpenGymTupleContainer
    OpenGymDataContainer <|-- OpenGymDictContainer
```

Sources: [model/container.h:31-336](), [model/container.cc:26-426]()

### Container Types

| Container Type | Description | Corresponding Space |
|----------------|-------------|---------------------|
| `OpenGymDiscreteContainer` | Holds a single discrete value | `OpenGymDiscreteSpace` |
| `OpenGymBoxContainer<T>` | Holds an array of values with specific type | `OpenGymBoxSpace` |
| `OpenGymTupleContainer` | Holds a tuple of multiple containers | `OpenGymTupleSpace` |
| `OpenGymDictContainer` | Maps names to containers | `OpenGymDictSpace` |

Usage example:

```cpp
// Create observation containers
Ptr<OpenGymBoxContainer<uint32_t>> boxContainer = 
    CreateObject<OpenGymBoxContainer<uint32_t>>(shape);
    
// Add values to the container
for (uint32_t i = 0; i < nodeNum; i++){
  uint32_t value = rngInt->GetInteger(low, high);
  boxContainer->AddValue(value);
}

// Create a discrete container
Ptr<OpenGymDiscreteContainer> discreteContainer = 
    CreateObject<OpenGymDiscreteContainer>(nodeNum);
discreteContainer->SetValue(value);

// Add both to a dictionary container
Ptr<OpenGymDictContainer> dictContainer = CreateObject<OpenGymDictContainer>();
dictContainer->Add("myVector", boxContainer);
dictContainer->Add("myValue", discreteContainer);
```

Sources: [examples/opengym-2/mygym.cc:148-181](), [model/container.h:56-334]()

## Protocol Buffer Messages

Behind the scenes, ns3-gym uses Protocol Buffers to serialize data between the ns-3 process and the Python agent. The key message types are:

1. **SimInitMsg**: Sent when initializing the connection, contains space descriptions
2. **SimInitAck**: Acknowledgment of the initialization
3. **EnvStateMsg**: Contains the current environment state (observation, reward, etc.)
4. **EnvActMsg**: Contains actions from the agent

These messages are defined in `messages.pb.h` and automatically generated from the Protocol Buffer definitions.

Sources: [model/opengym_interface.cc:173-285]()

## Integration with ZeroMQ

The communication between ns-3 and Python uses ZeroMQ (ZMQ) as the transport mechanism:

```mermaid
graph LR
    subgraph "ns-3 Process"
        OGI["OpenGymInterface"]
    end
    
    subgraph "Python Process"
        Ns3Gym["ns3gym.Ns3Env"]
    end
    
    OGI -- "ZMQ REQ Socket" --> Ns3Gym
    Ns3Gym -- "ZMQ REP Socket" --> OGI
```

The ns-3 simulator acts as the ZMQ client (REQ socket), while the Python agent acts as the server (REP socket). This design ensures synchronization between the two processes, as the ns-3 simulation waits for a response from Python before continuing.

Sources: [model/opengym_interface.cc:81-82](), [model/opengym_interface.cc:163-164]()

## Creating a Custom Environment

To create a custom environment, you need to:

1. Create a class that inherits from `OpenGymEnv`
2. Implement all required virtual methods
3. Connect your environment to the `OpenGymInterface`

Basic steps:

```cpp
// 1. Create environment class inheriting from OpenGymEnv
class MyGymEnv : public OpenGymEnv {
  // Implement required methods
};

// 2. In your simulation script
Ptr<OpenGymInterface> openGymInterface = OpenGymInterface::Get();
Ptr<MyGymEnv> myGymEnv = CreateObject<MyGymEnv>();
myGymEnv->SetOpenGymInterface(openGymInterface);

// 3. Call Notify() when you want to interact with the agent
myGymEnv->Notify();
```

For more detailed instructions on creating custom environments, see [Creating Custom Environments](#6.2).

Sources: [examples/opengym-2/mygym.cc:33-220]()

---

# Page: Python Interface

# Python Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model/ns3gym/ns3gym/ns3env.py](model/ns3gym/ns3gym/ns3env.py)
- [model/ns3gym/ns3gym/start_sim.py](model/ns3gym/ns3gym/start_sim.py)
- [model/ns3gym/requirements.txt](model/ns3gym/requirements.txt)
- [model/ns3gym/setup.py](model/ns3gym/setup.py)

</details>



The Python Interface in the ns3-gym framework enables communication and data exchange between reinforcement learning (RL) agents written in Python and network simulations running in the ns-3 simulator. This page documents the components, architecture, and functionality of the Python-side interface, focusing on the `ns3gym` Python package and the ZeroMQ (ZMQ) communication layer that connects to the ns-3 OpenGym Interface described in [Core Components](#2.1).

## Architecture Overview

The Python Interface serves as the bridge between RL agents and the ns-3 simulator. It translates actions from the agent into a format that ns-3 can understand and similarly converts observations from ns-3 into a format suitable for the agent.

```mermaid
graph TB
    subgraph "Python Environment"
        RLAgent["RL Agent"]
        Ns3Env["Ns3Env Class"]
        Ns3ZmqBridge["Ns3ZmqBridge Class"]
        ProtobufMessages["messages_pb2"]
    end
    
    subgraph "Communication Layer"
        ZMQ["ZeroMQ Socket<br>TCP Connection"]
    end
    
    subgraph "ns-3 Simulator"
        OpenGymInterface["OpenGym Interface"]
        ns3Simulation["ns-3 Simulation"]
    end
    
    RLAgent -- "actions, reset()" --> Ns3Env
    Ns3Env -- "obs, reward, done, info" --> RLAgent
    Ns3Env -- "send_actions(), rx_env_state()" --> Ns3ZmqBridge
    Ns3ZmqBridge -- "serialize/deserialize" --> ProtobufMessages
    Ns3ZmqBridge <--> ZMQ
    ZMQ <--> OpenGymInterface
    OpenGymInterface <--> ns3Simulation
```

Sources: [model/ns3gym/ns3gym/ns3env.py:24-84](), [model/ns3gym/ns3gym/ns3env.py:377-399]()

## ns3gym Package

The `ns3gym` Python package provides a standardized interface compatible with OpenAI Gym, allowing RL algorithms to interact with ns-3 simulations as if they were standard Gym environments.

### Package Structure and Dependencies

The package has the following key dependencies:

| Dependency | Purpose |
|------------|---------|
| pyzmq      | ZeroMQ Python bindings for communication |
| numpy      | Numerical operations and data handling |
| protobuf   | Protocol Buffer message serialization |
| gym        | OpenAI Gym interface compliance |

```mermaid
graph TD
    ns3gym["ns3gym Package"] --> ns3env["ns3env.py<br>(Main Environment Class)"]
    ns3gym --> start_sim["start_sim.py<br>(Simulation Control)"]
    ns3gym --> messages_pb2["messages_pb2.py<br>(Generated Protocol Buffers)"]
    ns3env --> Ns3Env["Ns3Env Class"]
    ns3env --> Ns3ZmqBridge["Ns3ZmqBridge Class"]
    start_sim --> find_ns3_path["find_ns3_path()"]
    start_sim --> build_ns3_project["build_ns3_project()"]
    start_sim --> start_sim_script["start_sim_script()"]
```

Sources: [model/ns3gym/setup.py:17-32](), [model/ns3gym/requirements.txt:1-4]()

## Core Classes

### Ns3ZmqBridge

The `Ns3ZmqBridge` class manages the low-level communication between Python and ns-3 using ZeroMQ sockets. It handles the serialization/deserialization of messages using Protocol Buffers.

Key responsibilities:
- Establishing and managing the ZMQ socket connection
- Starting the ns-3 simulation process (when configured)
- Converting between OpenAI Gym spaces and Protocol Buffer representations
- Sending actions to and receiving observations from ns-3

```mermaid
classDiagram
    class Ns3ZmqBridge {
        +__init__(port, startSim, simSeed, simArgs, debug)
        +initialize_env(stepInterval)
        +get_action_space()
        +get_observation_space()
        +rx_env_state()
        +send_actions(actions)
        +step(actions)
        +is_game_over()
        +get_obs()
        +get_reward()
        +get_extra_info()
        +close()
        -_create_space(spaceDesc)
        -_create_data(dataContainerPb)
        -_pack_data(actions, spaceDesc, context)
    }
```

Sources: [model/ns3gym/ns3gym/ns3env.py:25-374]()

### Ns3Env

The `Ns3Env` class provides the OpenAI Gym-compatible interface that RL agents interact with directly. It implements the standard Gym methods and delegates communication to the `Ns3ZmqBridge`.

```mermaid
classDiagram
    class gym.Env {
        +reset()
        +step(action)
        +render(mode)
        +close()
    }
    
    class Ns3Env {
        +__init__(stepTime, port, startSim, simSeed, simArgs, debug)
        +seed(seed)
        +step(action)
        +reset()
        +render(mode)
        +close()
        +get_state()
        +get_random_action()
        -action_space
        -observation_space
        -ns3ZmqBridge
    }
    
    gym.Env <|-- Ns3Env
```

Sources: [model/ns3gym/ns3gym/ns3env.py:377-449]()

## Communication Protocol

The communication between Python and ns-3 follows a request-response pattern over ZeroMQ sockets using serialized Protocol Buffer messages.

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Env as Ns3Env
    participant Bridge as Ns3ZmqBridge
    participant ns3 as ns-3 Simulator
    
    Agent->>Env: reset()
    Env->>Bridge: initialize_env()
    Bridge->>ns3: SimInitMsg
    ns3-->>Bridge: SimInitAck
    Bridge->>ns3: EnvActMsg (empty actions)
    ns3-->>Bridge: EnvStateMsg (initial state)
    Bridge-->>Env: observation
    Env-->>Agent: initial observation
    
    loop Environment Step
        Agent->>Env: step(action)
        Env->>Bridge: step(action)
        Bridge->>ns3: EnvActMsg (with action)
        ns3-->>Bridge: EnvStateMsg (next state)
        Bridge-->>Env: (obs, reward, done, info)
        Env-->>Agent: (obs, reward, done, info)
    end
    
    Agent->>Env: close()
    Env->>Bridge: close()
    Bridge->>ns3: EnvActMsg (stop request)
```

Sources: [model/ns3gym/ns3gym/ns3env.py:150-225](), [model/ns3gym/ns3gym/ns3env.py:404-437]()

## Simulation Control

The Python Interface can optionally start and manage the ns-3 simulation process directly. This functionality is implemented in the `start_sim.py` module.

Key functions:

| Function | Purpose |
|----------|---------|
| `find_ns3_path()` | Locates the ns-3 executable in the filesystem |
| `build_ns3_project()` | Builds the ns-3 project if necessary |
| `start_sim_script()` | Launches the ns-3 simulation with appropriate parameters |

The simulation is started when creating an `Ns3Env` instance with `startSim=True` (the default behavior).

Sources: [model/ns3gym/ns3gym/start_sim.py:7-137](), [model/ns3gym/ns3gym/ns3env.py:62-69]()

## Space Conversion

A critical aspect of the Python Interface is the conversion between OpenAI Gym spaces and the Protocol Buffer representations used for communication. The interface supports various space types:

| Space Type | Description | Protocol Buffer Equivalent |
|------------|-------------|----------------------------|
| Discrete   | Integer actions within a range | DiscreteSpace/DiscreteDataContainer |
| Box        | N-dimensional arrays (observations) | BoxSpace/BoxDataContainer |
| Tuple      | Tuple of simpler spaces | TupleSpace/TupleDataContainer |
| Dict       | Dictionary of named spaces | DictSpace/DictDataContainer |

The conversion is handled by the `_create_space()`, `_create_data()`, and `_pack_data()` methods in the `Ns3ZmqBridge` class.

Sources: [model/ns3gym/ns3gym/ns3env.py:99-148](), [model/ns3gym/ns3gym/ns3env.py:236-373]()

## Usage Flow

```mermaid
flowchart TB
    A["Import ns3gym"] --> B["Create Ns3Env instance"]
    B --> C["Get initial observation (reset)"]
    C --> D["Loop until done"]
    D --> E["Select action"]
    E --> F["Step environment"]
    F --> G["Process observation, reward"]
    G --> H{"Is done?"}
    H -- "No" --> E
    H -- "Yes" --> I["Close environment"]
    
    subgraph "Environment Creation"
        B
    end
    
    subgraph "Main Loop"
        D
        E
        F
        G
        H
    end
```

Sources: [model/ns3gym/ns3gym/ns3env.py:377-449]()

## Common Issues and Troubleshooting

- **Port Conflicts**: If the specified port is already in use, the interface will fail to initialize. Use port=0 to automatically select an available port.
- **Protocol Buffer Generation**: The Protocol Buffer messages must be generated before using the package. This is typically done during the ns-3 configuration process.
- **Simulation Termination**: Always call `env.close()` to properly terminate the ns-3 simulation process and release resources.
- **Space Type Compatibility**: Ensure that the action space defined in your ns-3 simulation matches what your RL agent expects.

Sources: [model/ns3gym/setup.py:6-10](), [model/ns3gym/ns3gym/ns3env.py:41-56]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [NS3-VERSION](NS3-VERSION)
- [README.md](README.md)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [model/ns3gym/requirements.txt](model/ns3gym/requirements.txt)
- [model/ns3gym/setup.py](model/ns3gym/setup.py)
- [protobuf-generate.cmake](protobuf-generate.cmake)

</details>



This page provides step-by-step instructions for installing and configuring the ns3-gym framework on your system. ns3-gym integrates OpenAI Gym with the ns-3 network simulator to enable reinforcement learning research in networking. For information about the overall architecture of ns3-gym, see [System Architecture](#2).

## Prerequisites and System Requirements

ns3-gym is designed to run on Linux systems with specific dependencies. While it may work on other platforms, the following setup has been thoroughly tested.

### System Recommendations

- **Operating System**: Ubuntu 22.04 or higher (recommended)
- **Python**: Python 3.6 or newer
- **Build Tools**: CMake, gcc, g++
- **Network Connectivity**: Required for downloading packages

The installation instructions assume you have administrative privileges or can use `sudo` on your system.

## Installation Process Overview

The installation process involves several key steps: setting up dependencies, installing ns-3, integrating ns3-gym, building the system, and installing the Python interface.

**Diagram: ns3-gym Installation Workflow**

```mermaid
flowchart TD
    A["Install Dependencies"] --> B["Download ns-3"]
    B --> C["Clone ns3-gym into contrib/opengym"]
    C --> D["Configure and Build ns-3"]
    D --> E["Install ns3gym Python Package"]
    E --> F["Run Example to Verify Installation"]
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:6-84]()

## Detailed Installation Steps

### 1. Install ns-3 Dependencies

First, install the basic requirements for C++ development:

```bash
sudo apt-get update
sudo apt-get install gcc g++ python3 python3-pip cmake
```

For more detailed ns-3 prerequisites, refer to the [ns-3 documentation](https://www.nsnam.org/docs/tutorial/html/getting-started.html#prerequisites/).

Sources: [README.md:11-16]()

### 2. Install ZMQ and Protocol Buffers

ZeroMQ (ZMQ) is used for communication between ns-3 and Python processes, while Protocol Buffers handle message serialization:

```bash
sudo apt-get update
sudo apt-get install libzmq5 libzmq3-dev
sudo apt-get install libprotobuf-dev
sudo apt-get install protobuf-compiler
sudo apt-get install pkg-config
```

Sources: [README.md:18-25](), [CMakeLists.txt:1-17]()

### 3. Download and Install ns-3

Download and extract the ns-3 package:

```bash
wget https://www.nsnam.org/releases/ns-allinone-3.40.tar.bz2
tar xf ns-allinone-3.40.tar.bz2
cd ns-allinone-3.40
```

Sources: [README.md:27-33]()

**Diagram: ns-3 and ns3-gym Integration**

```mermaid
flowchart TD
    subgraph "ns-3 Framework"
        ns3Core["ns-3 Core"]
        ns3Modules["Other ns-3 Modules"]
        contrib["contrib/ Directory"]
    end
    
    subgraph "ns3-gym Components"
        OpenGymDir["opengym/ Directory"]
        OpenGymInterface["OpenGym Interface"]
        OpenGymModels["Model Files"]
        OpenGymExamples["Example Programs"]
    end
    
    contrib --> OpenGymDir
    OpenGymDir --> OpenGymInterface
    OpenGymDir --> OpenGymModels
    OpenGymDir --> OpenGymExamples
    ns3Core <--> OpenGymInterface
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:34-41]()

### 4. Clone ns3-gym Repository

Clone the ns3-gym repository into the `contrib` directory as `opengym`:

```bash
cd ./ns-3.40/contrib
git clone https://github.com/tkn-tub/ns3-gym.git ./opengym
cd opengym/
git checkout app-ns-3.36+
```

> **Important**: The directory must be named `opengym` for the installation to work correctly.

Sources: [README.md:34-41]()

### 5. Configure and Build ns-3

Navigate back to the ns-3 directory and configure the build with examples enabled:

```bash
cd ../../
./ns3 configure --enable-examples
./ns3 build
```

During the configuration process, OpenGym Protocol Buffer messages are automatically generated for both C++ and Python.

Sources: [README.md:46-52](), [CMakeLists.txt:52-74]()

### 6. Install ns3gym Python Package

You have two options for installing the Python package:

#### Option 1: Install directly

```bash
cd ./contrib/opengym/
pip3 install --user ./model/ns3gym
```

#### Option 2: Install in a virtual environment (recommended)

```bash
cd ./contrib/opengym/
python3 -m venv ns3gym-venv
source ./ns3gym-venv/bin/activate
pip3 install ./model/ns3gym
```

The Python package requires several dependencies that will be automatically installed:
- pyzmq
- numpy
- protobuf==3.20.3
- gym

Sources: [README.md:54-66](), [model/ns3gym/setup.py:18-32](), [model/ns3gym/requirements.txt:1-4]()

## Verifying the Installation

### 1. Run a Basic Example

To verify that everything is working correctly, run the simple test example:

```bash
cd ./contrib/opengym/examples/opengym/ 
./simple_test.py
```

Sources: [README.md:70-74]()

### 2. Advanced Testing (Optional)

You can also start the ns-3 simulation script and Gym agent separately for debugging purposes:

```bash
# Terminal 1
./ns3 run "opengym"

# Terminal 2
cd ./contrib/opengym/examples/opengym/ 
./test.py --start=0
```

Sources: [README.md:76-84]()

## Potential Installation Issues

### Protocol Buffer Generation

If you encounter issues with Protocol Buffer generation, check if the message files have been properly generated:

- C++ files should be in `model/messages.pb.cc` and `model/messages.pb.h`
- Python files should be in `model/ns3gym/ns3gym/messages_pb2.py`

If these files are missing, you may need to run the configuration step again or check for errors during the build process.

Sources: [CMakeLists.txt:52-74](), [.gitignore:37-40]()

### ZMQ or Protobuf Not Found

If CMake reports that ZMQ or Protobuf is not found, ensure that:
1. You've installed all required packages
2. Your package manager has up-to-date package information
3. pkg-config is correctly installed

Sources: [CMakeLists.txt:1-17]()

## System Structure After Installation

Once installed, the system structure will look like this:

```mermaid
graph TD
    subgraph "ns-3.40/"
        ns3Core["ns-3 Core Files"]
        subgraph "contrib/opengym/"
            models["model/ - Core C++ files"]
            helper["helper/ - Helper classes"]
            examples["examples/ - Example scenarios"]
            subgraph "model/ns3gym/"
                pythonPkg["Python package files"]
                protoMsg["messages_pb2.py - Protocol messages"]
            end
        end
    end
    
    ns3Core --- models
    models --- helper
    models --- pythonPkg
    models --- protoMsg
    
    classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [README.md:34-66](), [CMakeLists.txt:19-49]()

## Next Steps

After successfully installing ns3-gym, you might want to:

1. Explore the provided examples to understand how the framework works
2. Learn how to create your own RL environments with ns3-gym
3. Understand the TCP RL environment, which is a primary example in ns3-gym

For more information about the examples included with ns3-gym, see [Additional Examples](#5). To learn about creating custom environments, see [Creating Custom Environments](#6.2).

Sources: [README.md:87-182]()

---

# Page: TCP RL Environment

# TCP RL Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/opengym-2/mygym.h](examples/opengym-2/mygym.h)
- [examples/rl-tcp/sim.cc](examples/rl-tcp/sim.cc)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp-rl.cc](examples/rl-tcp/tcp-rl.cc)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)

</details>



The TCP RL Environment is a specialized implementation within the ns3-gym framework that enables reinforcement learning (RL) for TCP congestion control. This environment allows researchers and developers to design and test RL-based TCP congestion control algorithms by providing an interface between the ns-3 network simulator and OpenAI Gym.

For general information about the ns3-gym framework, see [Overview](#1).

## Architecture

The TCP RL Environment provides both event-based and time-based mechanisms for controlling TCP congestion parameters through reinforcement learning.

```mermaid
graph TB
    subgraph "Python Environment"
        RLAgent["RL Agent"]
        subgraph "ns3gym Python Package"
            PythonInterface["TCP Interface Classes"]
            TcpEventBased["TcpEventBased"]
            TcpTimeBased["TcpTimeBased"]
        end
    end
    
    subgraph "ns-3 Simulator"
        subgraph "TCP RL Environment"
            TcpGymEnv["TcpGymEnv (Base Class)"]
            TcpEventGymEnv["TcpEventGymEnv"]
            TcpTimeStepGymEnv["TcpTimeStepGymEnv"]
        end
        
        subgraph "TCP Implementation"
            TcpRlBase["TcpRlBase"]
            TcpRl["TcpRl"]
            TcpRlTimeBased["TcpRlTimeBased"]
            TcpSocketBase["TcpSocketBase"]
        end
        
        ZMQ["ZMQ Communication"]
    end
    
    RLAgent -->|"Uses"| PythonInterface
    PythonInterface -->|"Implements"| TcpEventBased
    PythonInterface -->|"Implements"| TcpTimeBased
    TcpEventBased -->|"Communicates with"| ZMQ
    TcpTimeBased -->|"Communicates with"| ZMQ
    ZMQ -->|"Exchanges data with"| TcpGymEnv
    TcpGymEnv -->|"Extended by"| TcpEventGymEnv
    TcpGymEnv -->|"Extended by"| TcpTimeStepGymEnv
    TcpEventGymEnv -->|"Used by"| TcpRl
    TcpTimeStepGymEnv -->|"Used by"| TcpRlTimeBased
    TcpRlBase -->|"Extended by"| TcpRl
    TcpRlBase -->|"Extended by"| TcpRlTimeBased
    TcpRlBase -->|"Extends"| TcpSocketBase
```

Sources: [examples/rl-tcp/tcp-rl.cc:257-362](), [examples/rl-tcp/tcp-rl-env.h:20-196](), [examples/rl-tcp/tcp_base.py:1-138]()

## TCP RL Environment Components

The TCP RL Environment consists of several key components:

### 1. Environment Classes

```mermaid
classDiagram
    class OpenGymEnv {
        <<Interface>>
        +GetActionSpace()
        +GetObservationSpace()
        +GetGameOver()
        +GetObservation()
        +GetReward()
        +GetExtraInfo()
        +ExecuteActions()
    }
    
    class TcpGymEnv {
        <<Abstract Base Class>>
        #uint32_t m_nodeId
        #uint32_t m_socketUuid
        #bool m_isGameOver
        #float m_envReward
        #string m_info
        #uint32_t m_new_ssThresh
        #uint32_t m_new_cWnd
        +SetNodeId(id)
        +SetSocketUuid(id)
        +TxPktTrace() [Pure Virtual]
        +RxPktTrace() [Pure Virtual]
        +GetSsThresh() [Pure Virtual]
        +IncreaseWindow() [Pure Virtual]
        +PktsAcked() [Pure Virtual]
        +CongestionStateSet() [Pure Virtual]
        +CwndEvent() [Pure Virtual]
    }
    
    class TcpEventGymEnv {
        -CalledFunc_t m_calledFunc
        -Ptr<const TcpSocketState> m_tcb
        -uint32_t m_bytesInFlight
        -uint32_t m_segmentsAcked
        -Time m_rtt
        -TcpSocketState::TcpCongState_t m_newState
        -TcpSocketState::TcpCAEvent_t m_event
        -float m_reward
        -float m_penalty
        +SetReward(value)
        +SetPenalty(value)
    }
    
    class TcpTimeStepGymEnv {
        -bool m_started
        -Time m_timeStep
        -Ptr<const TcpSocketState> m_tcb
        -vector<uint32_t> m_bytesInFlight
        -vector<uint32_t> m_segmentsAcked
        -uint64_t m_rttSampleNum
        -Time m_rttSum
        -Time m_lastPktTxTime
        -Time m_lastPktRxTime
        -uint64_t m_interTxTimeNum
        -Time m_interTxTimeSum
        -uint64_t m_interRxTimeNum
        -Time m_interRxTimeSum
        -ScheduleNextStateRead()
    }
    
    OpenGymEnv <|-- TcpGymEnv
    TcpGymEnv <|-- TcpEventGymEnv
    TcpGymEnv <|-- TcpTimeStepGymEnv
```

Sources: [examples/rl-tcp/tcp-rl-env.h:36-190](), [examples/rl-tcp/tcp-rl-env.cc:33-661]()

#### TcpGymEnv

This is the base abstract class that implements the OpenGym interface for TCP congestion control. It defines common functionality and abstract methods that must be implemented by derived classes.

Key responsibilities:
- Defining the action space
- Providing reward mechanisms
- Executing actions that modify TCP parameters

#### TcpEventGymEnv

This environment is event-based, responding to specific TCP events such as:
- Packet loss (GetSsThresh)
- Acknowledgment receipt (IncreaseWindow)
- RTT updates (PktsAcked)
- Congestion state changes (CongestionStateSet)
- Congestion window events (CwndEvent)

#### TcpTimeStepGymEnv

This environment operates on fixed time intervals rather than events. It:
- Collects statistics over a time window
- Provides aggregated observations at regular intervals
- Applies control actions periodically

### 2. TCP Congestion Control Classes

```mermaid
classDiagram
    class TcpCongestionOps {
        <<Interface>>
        +GetSsThresh()
        +IncreaseWindow()
        +PktsAcked()
        +CongestionStateSet()
        +CwndEvent()
    }
    
    class TcpRlBase {
        #Ptr<TcpSocketState> m_tcpSocket
        #Ptr<TcpGymEnv> m_tcpGymEnv
        +GenerateUuid()
        +CreateGymEnv() [Virtual]
        +ConnectSocketCallbacks()
    }
    
    class TcpRl {
        -float m_reward
        -float m_penalty
        +CreateGymEnv()
    }
    
    class TcpRlTimeBased {
        -Time m_timeStep
        +CreateGymEnv()
    }
    
    TcpCongestionOps <|-- TcpRlBase
    TcpRlBase <|-- TcpRl
    TcpRlBase <|-- TcpRlTimeBased
```

Sources: [examples/rl-tcp/tcp-rl.cc:33-254](), [examples/rl-tcp/tcp-rl.cc:257-362]()

#### TcpRlBase

Base class that implements the TCP congestion control interface and connects to the RL environment:
- Extends the standard TCP congestion control interface
- Creates and manages the RL environment
- Connects socket callbacks to monitor TCP events

#### TcpRl

Event-based TCP congestion control algorithm:
- Uses TcpEventGymEnv
- Responds to individual TCP events
- Configurable reward/penalty system

#### TcpRlTimeBased

Time-based TCP congestion control algorithm:
- Uses TcpTimeStepGymEnv
- Operates on fixed time intervals
- Provides more stable control with aggregated statistics

### 3. Python Interface Classes

On the Python side, the TCP RL Environment provides base classes for developing RL agents:

#### TcpEventBased

Provides an interface for event-based TCP control:
- Receives detailed event-specific observations
- Returns actions for specific TCP events

#### TcpTimeBased

Provides an interface for time-based TCP control:
- Receives aggregated statistics over time intervals
- Returns periodic control actions

Sources: [examples/rl-tcp/tcp_base.py:1-138]()

## Observation Space

The TCP RL Environment provides observations about the TCP state to the RL agent. The observation space differs between the event-based and time-based environments.

### Event-Based Observations

The event-based environment provides observations related to specific TCP events:

| Observation | Description |
|-------------|-------------|
| socketUuid | Unique socket identifier |
| envType | TCP environment type (0 for event-based) |
| simTime_us | Simulation time in microseconds |
| nodeId | Unique node identifier |
| ssThresh | Current slow start threshold |
| cWnd | Current congestion window size |
| segmentSize | TCP segment size |
| segmentsAcked | Number of acknowledged segments |
| bytesInFlight | Estimated bytes in flight |
| lastRtt_us | Last RTT measurement in microseconds |
| minRtt_us | Minimum RTT in microseconds |
| calledFunc | Function from the congestion algorithm interface |
| caState | Congestion algorithm state |
| caEvent | Congestion algorithm event |
| ecnState | ECN state |

Sources: [examples/rl-tcp/tcp-rl-env.cc:263-318](), [examples/rl-tcp/tcp_base.py:25-89]()

### Time-Based Observations

The time-based environment provides aggregated observations over fixed time intervals:

| Observation | Description |
|-------------|-------------|
| socketUuid | Unique socket identifier |
| envType | TCP environment type (1 for time-based) |
| simTime_us | Simulation time in microseconds |
| nodeId | Unique node identifier |
| ssThresh | Current slow start threshold |
| cWnd | Current congestion window size |
| segmentSize | TCP segment size |
| bytesInFlightSum | Sum of bytes in flight over interval |
| bytesInFlightAvg | Average bytes in flight over interval |
| segmentsAckedSum | Sum of acknowledged segments over interval |
| segmentsAckedAvg | Average acknowledged segments over interval |
| avgRtt | Average RTT over interval |
| minRtt | Minimum RTT |
| avgInterTx | Average time between transmissions |
| avgInterRx | Average time between receptions |
| throughput | Calculated throughput in bytes/s |

Sources: [examples/rl-tcp/tcp-rl-env.cc:456-570](), [examples/rl-tcp/tcp_base.py:92-137]()

## Action Space

The action space for both event-based and time-based environments is the same:

| Action | Description |
|--------|-------------|
| new_ssThresh | New slow start threshold value |
| new_cWnd | New congestion window size |

These actions allow the RL agent to directly control the TCP congestion parameters.

Sources: [examples/rl-tcp/tcp-rl-env.cc:148-162](), [examples/rl-tcp/tcp-rl-env.cc:205-213]()

## Implementation Flow

This diagram illustrates the control flow between the ns-3 TCP implementation and the RL agent:

```mermaid
sequenceDiagram
    participant TcpSim as "TCP Socket in ns-3"
    participant TcpRL as "TcpRl/TcpRlTimeBased"
    participant TcpEnv as "TcpEventGymEnv/TcpTimeStepGymEnv"
    participant ZMQ as "ZMQ Communication"
    participant PyAgent as "Python RL Agent"
    
    Note over TcpSim,PyAgent: Event-Based Flow
    TcpSim->>TcpRL: TCP Event (e.g., packet loss)
    TcpRL->>TcpEnv: GetSsThresh()/IncreaseWindow()
    TcpEnv->>TcpEnv: Prepare observation
    TcpEnv->>ZMQ: Send observation
    ZMQ->>PyAgent: Forward observation
    PyAgent->>PyAgent: Compute action
    PyAgent->>ZMQ: Send action
    ZMQ->>TcpEnv: Forward action
    TcpEnv->>TcpEnv: Process action
    TcpEnv->>TcpRL: Return new parameters
    TcpRL->>TcpSim: Apply parameters
    
    Note over TcpSim,PyAgent: Time-Based Flow
    
    TcpEnv->>TcpEnv: Time interval elapses
    TcpEnv->>TcpEnv: Collect statistics
    TcpEnv->>ZMQ: Send aggregated observation
    ZMQ->>PyAgent: Forward observation
    PyAgent->>PyAgent: Compute action
    PyAgent->>ZMQ: Send action
    ZMQ->>TcpEnv: Forward action
    TcpEnv->>TcpEnv: Store action
    TcpSim->>TcpRL: TCP Event
    TcpRL->>TcpEnv: GetSsThresh()/IncreaseWindow()
    TcpEnv->>TcpRL: Return stored parameters
    TcpRL->>TcpSim: Apply parameters
```

Sources: [examples/rl-tcp/tcp-rl.cc:175-254](), [examples/rl-tcp/tcp-rl-env.cc:337-366](), [examples/rl-tcp/tcp-rl-env.cc:600-633]()

## Simulation Setup

The ns-3 simulation for testing the TCP RL Environment uses a dumbbell topology:

```mermaid
graph LR
    Client[("Client\nNode")]
    R0[("Router\nR0")]
    R1[("Router\nR1")]
    Sink[("Sink\nNode")]
    
    Client --"Access Link\n10Mbps, 20ms"--> R0
    R0 --"Bottleneck Link\n2Mbps, 0.01ms"--> R1
    R1 --"Access Link\n10Mbps, 20ms"--> Sink
    
    style Client fill:white,stroke:black
    style R0 fill:white,stroke:black
    style R1 fill:white,stroke:black
    style Sink fill:white,stroke:black
```

Key simulation parameters:
- Transport protocol: TcpRl or TcpRlTimeBased
- Error rate: Configurable packet error rate
- Bottleneck bandwidth: Default 2Mbps
- Access bandwidth: Default 10Mbps
- TCP buffer size: 4MB (1 << 21 bytes)

Sources: [examples/rl-tcp/sim.cc:21-30](), [examples/rl-tcp/sim.cc:76-96](), [examples/rl-tcp/sim.cc:173-185]()

## Usage Example

To use the TCP RL Environment:

1. Configure and build ns-3 with the ns3-gym module:
```bash
./ns3 configure --enable-examples
./ns3 build
```

2. Install the ns3gym Python package:
```bash
pip3 install --user ./model/ns3gym
```

3. Run the RL-TCP example in one of two ways:

   a. Combined execution:
   ```bash
   cd ./contrib/opengym/examples/rl-tcp/
   ./test_tcp.py
   ```

   b. Separate execution (for debugging):
   ```bash
   # Terminal 1
   ./ns3 run "rl-tcp --transport_prot=TcpRl"
   
   # Terminal 2
   cd ./contrib/opengym/examples/rl-tcp/
   ./test_tcp.py --start=0
   ```

Sources: [README.md:158-181]()

## Implementation Details

### Reward Mechanism

The event-based environment includes a configurable reward mechanism:
- Default reward for increasing the congestion window: 2.0
- Default penalty for decreasing the congestion window: -30.0

These values can be adjusted when creating the simulation:

```cpp
Config::SetDefault("ns3::TcpRl::Reward", DoubleValue(2.0));
Config::SetDefault("ns3::TcpRl::Penalty", DoubleValue(-30.0));
```

Sources: [examples/rl-tcp/tcp-rl.cc:147-148](), [examples/rl-tcp/tcp-rl-env.cc:341-342](), [examples/rl-tcp/tcp-rl-env.cc:356-357]()

### Time Step Configuration

For the time-based environment, the time step interval can be configured:

```cpp
Config::SetDefault("ns3::TcpRlTimeBased::StepTime", TimeValue(Seconds(0.1)));
```

The default time step is 100ms, which determines how frequently the environment aggregates statistics and communicates with the RL agent.

Sources: [examples/rl-tcp/tcp-rl.cc:154](), [examples/rl-tcp/sim.cc:79-80]()

### Event Types

The TCP RL Environment responds to several types of TCP events:

1. **GET_SS_THRESH**: Called when packet loss is detected, used to determine the new slow start threshold.
2. **INCREASE_WINDOW**: Called when packets are acknowledged, used to adjust the congestion window.
3. **PKTS_ACKED**: Called when packets are acknowledged, used to update RTT statistics.
4. **CONGESTION_STATE_SET**: Called when the congestion state changes.
5. **CWND_EVENT**: Called for various congestion window events.

Sources: [examples/rl-tcp/tcp-rl-env.h:72-79](), [examples/rl-tcp/tcp_base.py:48-53]()

### TCP States and Events

The environment provides information about various TCP states and events:

TCP Congestion States:
- CA_OPEN: Normal state
- CA_DISORDER: Packet reordering detected
- CA_CWR: Congestion Window Reduced state
- CA_RECOVERY: Loss recovery state
- CA_LOSS: Severe congestion state

TCP Congestion Events:
- CA_EVENT_TX_START: Transmission started
- CA_EVENT_CWND_RESTART: Congestion window restart
- CA_EVENT_COMPLETE_CWR: CWR completed
- CA_EVENT_LOSS: Packet loss detected
- CA_EVENT_ECN_NO_CE: ECN no congestion encountered
- CA_EVENT_ECN_IS_CE: ECN congestion encountered
- CA_EVENT_DELAYED_ACK: Delayed acknowledgment
- CA_EVENT_NON_DELAYED_ACK: Non-delayed acknowledgment

Sources: [examples/rl-tcp/tcp-rl-env.cc:79-143](), [examples/rl-tcp/tcp_base.py:54-70]()

---

# Page: TCP Congestion Control with RL

# TCP Congestion Control with RL

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/opengym-2/mygym.h](examples/opengym-2/mygym.h)
- [examples/rl-tcp/sim.cc](examples/rl-tcp/sim.cc)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp-rl.cc](examples/rl-tcp/tcp-rl.cc)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)

</details>



This document describes how reinforcement learning (RL) is applied to TCP congestion control within the ns3-gym framework. It covers the architecture, implementation, and integration of RL agents for controlling TCP congestion windows and slow start thresholds. For information about the general ns3-gym framework, see [Overview](#1).

## 1. Introduction to RL-TCP

Transmission Control Protocol (TCP) congestion control is critical for maintaining network stability and performance. The ns3-gym framework provides a platform to explore how reinforcement learning can be used to optimize TCP congestion control algorithms, potentially improving performance over traditional rule-based approaches.

The RL-TCP implementation allows TCP's congestion window (cwnd) and slow start threshold (ssThresh) to be controlled by an RL agent rather than using fixed algorithms like TCP NewReno. This enables learning-based adaptation to network conditions.

Sources: [examples/rl-tcp/tcp-rl.cc:257-298](), [README.md:157-181]()

## 2. Architecture Overview

```mermaid
flowchart TD
    subgraph "Python Environment"
        RLAgent["RL Agent\n(TcpEventBased/TcpTimeBased)"]
        ns3gym["ns3gym Python Interface"]
    end
    
    subgraph "ns-3 Network Simulator"
        subgraph "TCP RL Components"
            TcpRl["TcpRl/TcpRlTimeBased\n(TcpCongestionOps implementation)"]
            TcpGymEnv["TcpEventGymEnv/TcpTimeStepGymEnv\n(OpenGym Environment)"]
        end
        
        TcpSocket["TcpSocketBase\n(ns-3 TCP implementation)"]
        Simulation["Network Simulation\n(Dumbbell Topology)"]
    end
    
    RLAgent -- "Actions\n(ssThresh, cwnd)" --> ns3gym
    ns3gym -- "Observations\n(TCP state)" --> RLAgent
    
    ns3gym <--> TcpGymEnv
    TcpGymEnv <--> TcpRl
    TcpRl <--> TcpSocket
    TcpSocket <--> Simulation
```

The RL-TCP system consists of two main components:

1. **NS-3 Components**:
   - **TcpRl and TcpRlTimeBased**: Custom TCP congestion control implementations that inherit from TcpCongestionOps
   - **TcpEventGymEnv and TcpTimeStepGymEnv**: OpenGym environments that interface with the TCP implementation

2. **Python Components**:
   - **RL Agent**: Implemented in Python, interacts with the ns-3 simulation via the ns3gym interface
   - **ns3gym**: Python package that handles communication with the ns-3 OpenGym interface

There are two distinct approaches for TCP congestion control with RL:
- **Event-based approach**: RL agent is called on specific TCP congestion events (packet loss, ACK)
- **Time-based approach**: RL agent is called at fixed time intervals

Sources: [examples/rl-tcp/tcp-rl.cc:258-362](), [examples/rl-tcp/tcp_base.py:20-91](), [examples/rl-tcp/tcp-rl-env.h:36-192]()

## 3. Event-Based RL-TCP Implementation

The event-based approach triggers RL agent decisions when specific TCP congestion control events occur.

```mermaid
sequenceDiagram
    participant TCP as TcpSocketBase
    participant TcpRl
    participant TcpEventGymEnv
    participant Agent as RL Agent
    
    Note over TCP,Agent: Packet Loss Event
    TCP->>TcpRl: GetSsThresh(bytesInFlight)
    TcpRl->>TcpEventGymEnv: GetSsThresh(tcb, bytesInFlight)
    TcpEventGymEnv->>Agent: Observation(state, reward=-30.0)
    Agent->>TcpEventGymEnv: Action(new_ssThresh, new_cWnd)
    TcpEventGymEnv->>TcpRl: Return new_ssThresh
    TcpRl->>TCP: Return new_ssThresh
    
    Note over TCP,Agent: Packet ACK Event
    TCP->>TcpRl: IncreaseWindow(segmentsAcked)
    TcpRl->>TcpEventGymEnv: IncreaseWindow(tcb, segmentsAcked)
    TcpEventGymEnv->>Agent: Observation(state, reward=2.0)
    Agent->>TcpEventGymEnv: Action(new_ssThresh, new_cWnd)
    TcpEventGymEnv->>TcpRl: Set tcb->m_cWnd = new_cWnd
```

### 3.1 Event-Based Observation Space

The event-based observation space includes detailed information about the current TCP state:

| Index | Observation          | Description                                         |
|-------|---------------------|-----------------------------------------------------|
| 0     | socketUuid          | Unique socket identifier                            |
| 1     | envType             | Environment type (0 for event-based)                |
| 2     | simTime_us          | Simulation time in microseconds                     |
| 3     | nodeId              | Unique node identifier                              |
| 4     | ssThresh            | Current slow start threshold                        |
| 5     | cWnd                | Current congestion window size                      |
| 6     | segmentSize         | TCP segment size                                    |
| 7     | segmentsAcked       | Number of acknowledged segments                     |
| 8     | bytesInFlight       | Estimated bytes in flight                           |
| 9     | lastRtt_us          | Last RTT estimation in microseconds                 |
| 10    | minRtt_us           | Minimum RTT in microseconds                         |
| 11    | calledFunc          | Function that triggered the event                   |
| 12    | caState             | Congestion algorithm state                          |
| 13    | caEvent             | Congestion algorithm event                          |
| 14    | ecnState            | ECN state                                           |

The `calledFunc` can be one of:
- `GET_SS_THRESH` (0): Called when a packet loss is detected
- `INCREASE_WINDOW` (1): Called when a packet is acknowledged
- `PKTS_ACKED` (2): Called when packets are acknowledged (general)
- `CONGESTION_STATE_SET` (3): Called when congestion state changes
- `CWND_EVENT` (4): Called on a congestion window event

Sources: [examples/rl-tcp/tcp-rl-env.cc:216-404](), [examples/rl-tcp/tcp_base.py:20-90]()

### 3.2 Reward Design for Event-Based Approach

The event-based approach uses a simple reward system:
- Positive reward (`m_reward`, default: 2.0) when packets are acknowledged
- Negative penalty (`m_penalty`, default: -30.0) when packets are lost

These values can be configured via attributes in the simulation script:

```cpp
Config::SetDefault("ns3::TcpRl::Reward", DoubleValue(2.0));
Config::SetDefault("ns3::TcpRl::Penalty", DoubleValue(-30.0));
```

Sources: [examples/rl-tcp/tcp-rl.cc:266-273](), [examples/rl-tcp/sim.cc:147-148]()

## 4. Time-Based RL-TCP Implementation

The time-based approach polls the TCP state at regular intervals and makes decisions based on aggregated statistics over time.

```mermaid
sequenceDiagram
    participant Simulator
    participant TcpRlTimeBased
    participant TcpTimeStepGymEnv
    participant Agent as RL Agent
    
    loop Every time step
        Simulator->>TcpTimeStepGymEnv: ScheduleNextStateRead()
        TcpTimeStepGymEnv->>TcpTimeStepGymEnv: Aggregate statistics
        TcpTimeStepGymEnv->>Agent: Observation(aggregated state)
        Agent->>TcpTimeStepGymEnv: Action(new_ssThresh, new_cWnd)
        TcpTimeStepGymEnv->>TcpRlTimeBased: Store new values
    end
    
    Note over Simulator,Agent: When TCP events occur
    Simulator->>TcpRlTimeBased: GetSsThresh/IncreaseWindow
    TcpRlTimeBased->>TcpTimeStepGymEnv: Record event data
    TcpTimeStepGymEnv->>TcpRlTimeBased: Return stored values
```

### 4.1 Time-Based Observation Space

The time-based observation space includes aggregated statistics over the time interval:

| Index | Observation       | Description                                       |
|-------|------------------|---------------------------------------------------|
| 0     | socketUuid       | Unique socket identifier                          |
| 1     | envType          | Environment type (1 for time-based)               |
| 2     | simTime_us       | Simulation time in microseconds                   |
| 3     | nodeId           | Unique node identifier                            |
| 4     | ssThresh         | Current slow start threshold                      |
| 5     | cWnd             | Current congestion window size                    |
| 6     | segmentSize      | TCP segment size                                  |
| 7     | bytesInFlightSum | Sum of bytes in flight over interval              |
| 8     | bytesInFlightAvg | Average bytes in flight over interval             |
| 9     | segmentsAckedSum | Sum of acknowledged segments over interval        |
| 10    | segmentsAckedAvg | Average acknowledged segments over interval       |
| 11    | avgRtt           | Average RTT over interval                         |
| 12    | minRtt           | Minimum RTT                                       |
| 13    | avgInterTx       | Average time between transmissions                |
| 14    | avgInterRx       | Average time between receptions                   |
| 15    | throughput       | Throughput over interval (bytes/second)           |

The time step interval can be configured via an attribute in the simulation script:

```cpp
Config::SetDefault("ns3::TcpRlTimeBased::StepTime", TimeValue(Seconds(0.1)));
```

Sources: [examples/rl-tcp/tcp-rl-env.cc:407-661](), [examples/rl-tcp/tcp_base.py:92-138](), [examples/rl-tcp/sim.cc:154-155]()

## 5. Action Space

Both approaches use the same action space, which consists of two values:

| Index | Action       | Description                          |
|-------|-------------|--------------------------------------|
| 0     | new_ssThresh | New slow start threshold to set      |
| 1     | new_cWnd     | New congestion window size to set    |

These values directly control the TCP congestion control parameters:
- `new_ssThresh`: Applied when packet loss occurs
- `new_cWnd`: Applied when increasing the congestion window

Sources: [examples/rl-tcp/tcp-rl-env.cc:148-162](), [examples/rl-tcp/tcp_base.py:83-89](), [examples/rl-tcp/tcp_base.py:132-137]()

## 6. TCP RL Integration with NS-3

The RL-TCP implementation integrates with ns-3's existing TCP stack by:

1. Implementing the `TcpCongestionOps` interface, which is used by ns-3's TCP implementation
2. Connecting to the TCP socket to trace packets and collect statistics
3. Implementing the OpenGym environment interface for communication with the RL agent

```mermaid
classDiagram
    TcpCongestionOps <|-- TcpRlBase
    TcpRlBase <|-- TcpRl
    TcpRlBase <|-- TcpRlTimeBased
    OpenGymEnv <|-- TcpGymEnv
    TcpGymEnv <|-- TcpEventGymEnv
    TcpGymEnv <|-- TcpTimeStepGymEnv
    
    class TcpCongestionOps {
        +GetSsThresh()
        +IncreaseWindow()
        +PktsAcked()
        +CongestionStateSet()
        +CwndEvent()
    }
    
    class TcpRlBase {
        #m_tcpSocket
        #m_tcpGymEnv
        +CreateGymEnv()*
        +ConnectSocketCallbacks()
    }
    
    class TcpRl {
        -m_reward
        -m_penalty
        +CreateGymEnv()
    }
    
    class TcpRlTimeBased {
        -m_timeStep
        +CreateGymEnv()
    }
    
    class OpenGymEnv {
        +GetActionSpace()
        +GetObservationSpace()
        +GetGameOver()
        +GetReward()
        +GetObservation()
        +ExecuteActions()
    }
    
    class TcpGymEnv {
        #m_socketUuid
        #m_nodeId
        +GetSsThresh()*
        +IncreaseWindow()*
        +PktsAcked()*
        +CongestionStateSet()*
        +CwndEvent()*
    }
    
    class TcpEventGymEnv {
        -m_reward
        -m_penalty
        +GetObservation()
    }
    
    class TcpTimeStepGymEnv {
        -m_timeStep
        -m_bytesInFlight[]
        -m_segmentsAcked[]
        +GetObservation()
        +ScheduleNextStateRead()
    }
```

Sources: [examples/rl-tcp/tcp-rl.cc:33-254](), [examples/rl-tcp/tcp-rl-env.h:36-192]()

## 7. Simulation Setup for RL-TCP

The simulation for RL-TCP uses a dumbbell topology with configurable parameters:

```mermaid
graph LR
    subgraph "Client Side"
        Client["TCP Client\nwith\nRL Congestion Control"]
    end
    
    subgraph "Network"
        Router1["Router R0"]
        Router2["Router R1"]
        Router1 --- |"Bottleneck Link\n(bandwidth, delay, error)"| Router2
    end
    
    subgraph "Server Side"
        Server["TCP Server\n(Packet Sink)"]
    end
    
    Client --- |"Access Link\n(high bandwidth, delay)"| Router1
    Router2 --- |"Access Link\n(high bandwidth, delay)"| Server
```

Key configuration parameters:
- Bottleneck link: Bandwidth and delay to simulate network constraints
- Access links: Higher bandwidth, configurable delay
- Error model: Packet error rate to simulate random packet losses
- TCP socket buffer sizes: 4 MB by default
- MTU: Configurable, default 400 bytes
- Duration: How long to run the simulation

Sources: [examples/rl-tcp/sim.cc:76-183](), [examples/rl-tcp/sim.cc:196-247]()

## 8. Creating a Custom RL-TCP Agent

To implement a custom RL-TCP agent, you need to create a Python class that inherits from either `TcpEventBased` or `TcpTimeBased` and implement the `get_action` method:

```python
# For an event-based agent
class MyRlTcpAgent(TcpEventBased):
    def get_action(self, obs, reward, done, info):
        # Process observation
        # Make decision based on TCP state
        # Return actions [new_ssThresh, new_cWnd]
        return [ssThresh_value, cWnd_value]

# For a time-based agent
class MyRlTcpTimeBased(TcpTimeBased):
    def get_action(self, obs, reward, done, info):
        # Process aggregated observation
        # Make decision based on statistics
        # Return actions [new_ssThresh, new_cWnd]
        return [ssThresh_value, cWnd_value]
```

The observation space differs between event-based and time-based approaches, so you need to handle the appropriate observation vector in your agent implementation.

Sources: [examples/rl-tcp/tcp_base.py:7-137]()

## 9. Running RL-TCP Simulations

To run an RL-TCP simulation:

1. Start the ns-3 simulation with the RL-TCP transport protocol:
   ```bash
   ./ns3 run "rl-tcp --transport_prot=TcpRl"
   ```

2. Start the Python agent in another terminal:
   ```bash
   cd ./contrib/opengym/examples/rl-tcp/
   ./test_tcp.py --start=0
   ```

Alternatively, you can run both in a single command:
   ```bash
   cd ./contrib/opengym/examples/rl-tcp/
   ./test_tcp.py
   ```

For comparison with standard TCP NewReno:
   ```bash
   ./ns3 run "rl-tcp --transport_prot=TcpNewReno"
   ```

The simulation will output statistics such as the number of received packets, which can be used to evaluate the performance of your RL agent.

Sources: [README.md:168-181]()

## 10. Integrating with Machine Learning Frameworks

The RL-TCP framework is designed to be compatible with popular machine learning frameworks like TensorFlow, PyTorch, or stable-baselines. The OpenGym interface provides observation and action spaces that match the OpenAI Gym API, allowing you to use existing RL algorithms.

To integrate with these frameworks, you would typically:
1. Create a custom environment class that inherits from `gym.Env`
2. Connect this environment to the ns3gym interface
3. Implement your RL algorithm using your preferred ML framework
4. Train your agent on the TCP congestion control task

This modular design allows researchers to experiment with different RL algorithms and neural network architectures for TCP congestion control.

Sources: [README.md:4-4](), [README.md:67-69]()

---

# Page: Additional Examples

# Additional Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linear-mesh-2/mygym.cc](examples/linear-mesh-2/mygym.cc)
- [examples/linear-mesh-2/sim.cc](examples/linear-mesh-2/sim.cc)
- [examples/linear-mesh/sim.cc](examples/linear-mesh/sim.cc)
- [examples/opengym-2/mygym.cc](examples/opengym-2/mygym.cc)
- [examples/opengym-2/simple_test.py](examples/opengym-2/simple_test.py)
- [examples/opengym-2/test.py](examples/opengym-2/test.py)
- [model/opengym_interface.cc](model/opengym_interface.cc)
- [test/opengym-test-suite.cc](test/opengym-test-suite.cc)

</details>



This page provides an overview of the example environments included with ns3-gym beyond the main TCP RL example. These examples demonstrate different aspects of the ns3-gym framework and showcase how to develop custom reinforcement learning environments for various network scenarios. For information about the TCP reinforcement learning environment, see [TCP RL Environment](#4).

## Overview of Example Types

The ns3-gym repository includes several example implementations that serve as reference implementations and starting points for custom environments:

1. **Linear Mesh Examples** - Demonstrate WiFi parameter optimization in linear network topologies
2. **OpenGym Basic Examples** - Show the fundamental integration patterns between ns-3 and OpenAI Gym

These examples follow the core architecture of ns3-gym while implementing specific networking scenarios and reinforcement learning tasks.

```mermaid
graph TD
    subgraph "ns3-gym Examples"
        TCP["TCP Congestion Control Examples"]
        LinearMesh["Linear Mesh Examples"]
        OpenGymBasic["OpenGym Basic Examples"]
    end
    
    subgraph "Core Components"
        OpenGymInterface["OpenGymInterface"]
        OpenGymEnv["OpenGymEnv"]
        Spaces["OpenGym Spaces"]
        Containers["OpenGym Containers"]
    end
    
    TCP --> OpenGymEnv
    LinearMesh --> OpenGymEnv
    OpenGymBasic --> OpenGymEnv
    
    OpenGymEnv --> OpenGymInterface
    OpenGymEnv --> Spaces
    OpenGymEnv --> Containers
```

Sources: [model/opengym_interface.cc:379-402]()

## Linear Mesh Examples

The linear mesh examples demonstrate how to use reinforcement learning to optimize WiFi parameters in a linear network topology. They show how to adjust parameters like contention window (CW) size to improve network performance.

### Architecture and Implementation

The linear mesh examples create a linear chain of WiFi nodes and enable a reinforcement learning agent to control the contention window size of each node. The agent receives observations about queue lengths and packet reception statistics and tries to optimize network throughput.

```mermaid
graph TD
    subgraph "Linear Mesh Example"
        MyGymEnv["MyGymEnv Class"]
        WifiNetworks["Linear WiFi Network"]
        UdpServer["UDP Server Application"]
        UdpClient["UDP Client Application"]
    end
    
    subgraph "Observation Process"
        GetObservation["GetObservation()"]
        GetReward["GetReward()"]
        GetQueue["GetQueue()"]
    end
    
    subgraph "Action Process"
        ExecuteActions["ExecuteActions()"]
        SetCw["SetCw()"]
    end
    
    subgraph "Events"
        NotifyPktRxEvent["NotifyPktRxEvent()"]
        CountRxPkts["CountRxPkts()"]
    end
    
    MyGymEnv --> GetObservation
    MyGymEnv --> GetReward
    MyGymEnv --> ExecuteActions
    
    GetObservation --> GetQueue
    ExecuteActions --> SetCw
    
    UdpServer --> NotifyPktRxEvent
    NotifyPktRxEvent --> MyGymEnv
    CountRxPkts --> MyGymEnv
    
    SetCw --> WifiNetworks
    GetQueue --> WifiNetworks
```

Sources: [examples/linear-mesh/sim.cc:67-107](), [examples/linear-mesh-2/mygym.cc:83-151]()

### Example Structure

There are two variants of the linear mesh example:

1. **linear-mesh** - Implements callbacks directly in the simulation script
2. **linear-mesh-2** - Uses a separate `MyGymEnv` class for better organization

Both examples create a linear WiFi network topology with the following characteristics:

- Linear chain of nodes (configurable number)
- 802.11p WiFi standard
- UDP traffic from first to last node
- Multihop routing configuration
- Spectrum-based WiFi physical layer with configurable error model and fading

### Key Components

| Component | Description |
|-----------|-------------|
| Observation Space | Box space containing queue lengths for each node |
| Action Space | Box space for setting contention window size for each node |
| Reward | Number of successfully received packets at the destination |
| Environment Step | Either time-based or event-based (upon packet reception) |

#### Observation Collection

The environment collects observations by querying the WiFi MAC queue length of each node in the network:

```cpp
// For each node, get its queue length and add to observation
for (NodeList::Iterator i = NodeList::Begin(); i != NodeList::End(); ++i) {
  Ptr<Node> node = *i;
  Ptr<WifiMacQueue> queue = GetQueue(node);
  uint32_t value = queue->GetNPackets();
  box->AddValue(value);
}
```

Sources: [examples/linear-mesh/sim.cc:93-104](), [examples/linear-mesh-2/mygym.cc:133-146]()

#### Action Execution

The agent sends actions to adjust the contention window size of each node:

```cpp
// For each node, set its contention window size
for (uint32_t i=0; i<nodeNum; i++) {
  Ptr<Node> node = NodeList::GetNode(i);
  uint32_t cwSize = actionVector.at(i);
  SetCw(node, cwSize, cwSize);
}
```

Sources: [examples/linear-mesh/sim.cc:172-177](), [examples/linear-mesh-2/mygym.cc:208-213]()

### Running the Examples

The linear mesh examples can be run with both time-based and event-based stepping:

- **Time-based stepping**: Environment steps occur at fixed time intervals
- **Event-based stepping**: Environment steps occur when packets are received at the destination

The examples can be configured with various parameters including number of nodes, distance between nodes, simulation time, and network characteristics.

Sources: [examples/linear-mesh-2/sim.cc:36-252]()

## OpenGym Basic Examples

The OpenGym basic examples demonstrate the fundamental concepts of integrating ns-3 with OpenAI Gym. They provide simplified environments that show how to structure the observation and action spaces, how to define rewards, and how to implement the interaction between ns-3 and Python.

### Architecture and Implementation

The basic examples implement a simple environment that generates random data for observations and accepts actions from the agent. These examples focus on demonstrating the structure and patterns of ns3-gym rather than a specific networking scenario.

```mermaid
graph TD
    subgraph "NS-3 Environment"
        MyGymEnv["MyGymEnv Class"]
        Timer["Timer Scheduling"]
        ObsGen["Random Observation Generation"]
    end
    
    subgraph "Python Client"
        SimpleTest["simple_test.py"]
        TestPy["test.py"]
        GymEnv["ns3gym Environment"]
    end
    
    subgraph "Data Structures"
        BoxSpace["OpenGymBoxSpace"]
        DiscreteSpace["OpenGymDiscreteSpace"]
        DictSpace["OpenGymDictSpace"]
        BoxContainer["OpenGymBoxContainer"]
        DiscreteContainer["OpenGymDiscreteContainer"]
        DictContainer["OpenGymDictContainer"]
    end
    
    MyGymEnv --> Timer
    Timer --> MyGymEnv
    MyGymEnv --> ObsGen
    
    MyGymEnv --> BoxSpace
    MyGymEnv --> DiscreteSpace
    MyGymEnv --> DictSpace
    
    MyGymEnv --> BoxContainer
    MyGymEnv --> DiscreteContainer
    MyGymEnv --> DictContainer
    
    SimpleTest --> GymEnv
    TestPy --> GymEnv
    GymEnv <--> MyGymEnv
```

Sources: [examples/opengym-2/mygym.cc:84-103](), [examples/opengym-2/mygym.cc:108-126]()

### Example Structure

The OpenGym basic examples demonstrate:

1. **Complex data structures**: Using dictionary spaces to combine different space types
2. **Python integration**: Different ways to interact with the ns-3 environment from Python
3. **Environment scheduling**: Time-based stepping for the environment

### Key Components

#### Complex Space Definitions

The examples show how to define complex observation and action spaces using dictionary spaces that combine box and discrete spaces:

```cpp
// Create a dictionary space with box and discrete spaces
Ptr<OpenGymDictSpace> space = CreateObject<OpenGymDictSpace>();
space->Add("myVector", box);
space->Add("myValue", discrete);
```

Sources: [examples/opengym-2/mygym.cc:97-99](), [examples/opengym-2/mygym.cc:120-122]()

#### Observation Generation

The examples generate random data for observations to demonstrate the data flow:

```cpp
// Generate random data for the box container
for (uint32_t i = 0; i<nodeNum; i++) {
  uint32_t value = rngInt->GetInteger(low, high);
  box->AddValue(value);
}

// Generate random data for the discrete container
uint32_t value = rngInt->GetInteger(low, high);
discrete->SetValue(value);
```

Sources: [examples/opengym-2/mygym.cc:160-173]()

#### Python Interaction

The Python scripts demonstrate how to interact with the ns-3 environment:

1. **simple_test.py**: A simple script that runs one episode
2. **test.py**: A more advanced script that handles multiple iterations

Both scripts show how to:
- Access the observation and action spaces
- Sample actions from the action space
- Process observations, rewards, and done flags
- Handle environment reset and cleanup

Sources: [examples/opengym-2/simple_test.py:14-49](), [examples/opengym-2/test.py:24-68]()

## Common Design Patterns

All the example environments follow some common design patterns that are essential for creating ns3-gym environments:

```mermaid
flowchart TD
    subgraph "Environment Implementation"
        A["Define Observation Space"]
        B["Define Action Space"]
        C["Define Reward Function"]
        D["Implement GetObservation()"]
        E["Implement ExecuteActions()"]
        F["Set Up Event Notification"]
    end
    
    subgraph "Environment Interaction"
        G["Initialize Environment"]
        H["Environment Steps"]
        I["Process Observations"]
        J["Execute Actions"]
        K["Calculate Rewards"]
        L["Check for Game Over"]
    end
    
    A --> D
    B --> E
    C --> K
    
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> H
    
    D --> I
    E --> J
    F --> H
```

Sources: [examples/linear-mesh-2/mygym.cc:82-238](), [examples/opengym-2/mygym.cc:84-220]()

### Key Design Elements

1. **Environment Class**: Inherits from `OpenGymEnv` and implements the required methods
2. **Space Definition**: Defines observation and action spaces using the OpenGym space classes
3. **State Collection**: Implements methods to collect state information from the simulation
4. **Action Application**: Implements methods to apply actions to the simulation
5. **Reward Calculation**: Defines a reward function based on simulation metrics
6. **Event Notification**: Sets up mechanisms to notify the environment of relevant events
7. **Scheduling**: Implements time-based or event-based stepping

By following these patterns, you can create custom ns3-gym environments for specific networking scenarios and research questions.

Sources: [model/opengym_interface.cc:390-402]()

## Conclusion

The additional examples in ns3-gym demonstrate different ways to use the framework for various networking scenarios. They serve as templates and reference implementations for creating custom reinforcement learning environments with ns-3.

The linear mesh examples show how to optimize WiFi parameters in a multi-hop network, while the basic OpenGym examples demonstrate the fundamental integration patterns between ns-3 and OpenAI Gym.

These examples can be extended and modified to fit specific research questions and networking scenarios, providing a starting point for applying reinforcement learning to network optimization and control problems.

---

# Page: Linear Mesh Examples

# Linear Mesh Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/linear-mesh-2/mygym.cc](examples/linear-mesh-2/mygym.cc)
- [examples/linear-mesh-2/sim.cc](examples/linear-mesh-2/sim.cc)
- [examples/linear-mesh/sim.cc](examples/linear-mesh/sim.cc)

</details>



## Purpose and Overview

The Linear Mesh Examples demonstrate how reinforcement learning (RL) can be applied to optimize WiFi parameters in a wireless mesh network. These examples provide environments where an RL agent can control the Contention Window (CW) size of WiFi nodes and observe the impact on network performance. This page documents the two main linear mesh examples in the ns3-gym framework, their implementation details, and how they can be used for experimentation with RL in wireless networks.

For general information about the ns3-gym framework, see [Overview](#1). For information about other examples, see [Additional Examples](#5).

Sources: [examples/linear-mesh/sim.cc](), [examples/linear-mesh-2/sim.cc]()

## Network Topology and Configuration

Both linear mesh examples implement a multi-hop wireless network with nodes arranged in a linear topology. Data flows from the first node to the last node through intermediate relay nodes.

### Linear Mesh Topology

```mermaid
graph LR
    subgraph "Linear Mesh Topology"
        N0["Node 0<br>(Source)"] --- N1["Node 1<br>(Relay)"]
        N1 --- N2["Node 2<br>(Relay)"]
        N2 --- N3["..."]
        N3 --- N4["Node N-1<br>(Destination)"]
    end
    
    style N0 stroke-width:2px
    style N4 stroke-width:2px
```

Sources: [examples/linear-mesh/sim.cc:301-310](), [examples/linear-mesh-2/sim.cc:156-165]()

### Network Configuration

The examples create a linear topology using a grid position allocator with a specified distance between nodes. The topology is created using the following key components:

| Component | Configuration | Description |
|-----------|---------------|-------------|
| WiFi Standard | 802.11p | Vehicular communication standard |
| Channel Model | SpectrumWifiPhy with Friis and Nakagami | Models signal propagation and fading |
| MAC Layer | AdhocWifiMac | Ad hoc mode for direct node-to-node communication |
| IP Routing | Static multi-hop routing | Each node routes to the next node in the chain |
| Traffic Pattern | UDP from first to last node | Constant bitrate traffic |

Sources: [examples/linear-mesh/sim.cc:252-320](), [examples/linear-mesh-2/sim.cc:107-175]()

### Routing Configuration

The examples implement static multi-hop routing, where each node forwards packets to the next node in the chain:

```mermaid
graph TD
    subgraph "Multi-hop Routing"
        R0["Node 0 Routing Table"] --> N1["Next Hop: Node 1"]
        R1["Node 1 Routing Table"] --> N2["Next Hop: Node 2"]
        R2["Node 2 Routing Table"] --> N3["Next Hop: Node 3"]
        R3["Node N-2 Routing Table"] --> N4["Next Hop: Node N-1"]
    end
```

Sources: [examples/linear-mesh/sim.cc:322-333](), [examples/linear-mesh-2/sim.cc:177-188]()

## Reinforcement Learning Environment

Both examples create an OpenGym environment that allows an RL agent to interact with the NS-3 simulation. The key components of the RL environment are:

### Observation Space

The observation space consists of the number of packets in each node's transmission queue:

```mermaid
graph LR
    subgraph "Observation Space"
        O["OpenGymBoxSpace<br>shape=[nodeNum]<br>dtype=uint32_t<br>range=[0,100]"] 
    end
```

Each element in the observation vector represents the queue size of the corresponding node. These values are collected using the `GetQueue()` function which accesses the WiFi MAC queue of each node.

Sources: [examples/linear-mesh/sim.cc:93-108](), [examples/linear-mesh-2/mygym.cc:97-109](), [examples/linear-mesh-2/mygym.cc:133-150]()

### Action Space

The action space allows the agent to set the Contention Window (CW) size for each WiFi node:

```mermaid
graph LR
    subgraph "Action Space"
        A["OpenGymBoxSpace<br>shape=[nodeNum]<br>dtype=uint32_t<br>range=[0,100]"] 
    end
```

The agent can specify a CW value between 0 and 100 for each node. These values are applied using the `SetCw()` function which modifies the minimum and maximum CW of the WiFi transmitter.

Sources: [examples/linear-mesh/sim.cc:56-66](), [examples/linear-mesh-2/mygym.cc:83-95](), [examples/linear-mesh-2/mygym.cc:177-197]()

### Reward Function

The reward is based on the number of packets successfully received at the destination node:

```mermaid
graph LR
    subgraph "Reward Calculation"
        RX["Packet Rx Counter"] --> DIFF["reward = currentRxCount - previousRxCount"]
    end
```

This incentivizes the agent to find CW configurations that maximize throughput in the network.

Sources: [examples/linear-mesh/sim.cc:110-126](), [examples/linear-mesh-2/mygym.cc:152-161]()

## Implementation Details

The ns3-gym framework provides two implementations of the linear mesh example with different architectural approaches:

### Linear Mesh (First Version)

The first implementation integrates the OpenGym interface directly within the simulation file:

```mermaid
graph TD
    subgraph "linear-mesh/sim.cc Architecture"
        NS3["NS-3 Simulation"] --- CB["Callback Functions:<br>MyGetObservation<br>MyExecuteActions<br>MyGetReward"]
        CB --- OGI["OpenGymInterface"]
        OGI --- Agent["RL Agent (Python)"]
    end
```

In this implementation, the OpenGym callbacks are defined as standalone functions within the simulation file. The simulation periodically triggers the interface to exchange data with the RL agent.

Sources: [examples/linear-mesh/sim.cc:41-180](), [examples/linear-mesh/sim.cc:381-391]()

### Linear Mesh 2 (Second Version)

The second implementation encapsulates the OpenGym environment in a separate class (`MyGymEnv`):

```mermaid
graph TD
    subgraph "linear-mesh-2 Architecture"
        NS3["NS-3 Simulation"] --- MGE["MyGymEnv Class"]
        MGE --- OGI["OpenGymInterface"]
        OGI --- Agent["RL Agent (Python)"]
    end
```

The `MyGymEnv` class implements the OpenGym interface methods and can be triggered either periodically (time-based) or on packet reception events (event-based).

Sources: [examples/linear-mesh-2/mygym.cc:36-228](), [examples/linear-mesh-2/sim.cc:234-251]()

### Time-based vs. Event-based Operation

The second implementation introduces two operation modes:

1. **Time-based**: The environment is stepped at regular time intervals
   ```cpp
   // Time-based scheduling
   myGymEnv = CreateObject<MyGymEnv>(Seconds(envStepTime));
   ```

2. **Event-based**: The environment is stepped when specific events (packet reception) occur
   ```cpp
   // Event-based scheduling
   udpServer->TraceConnectWithoutContext("Rx", MakeBoundCallback(&MyGymEnv::NotifyPktRxEvent, myGymEnv, dstNode));
   ```

The event-based mode provides more immediate feedback to the agent, potentially enabling faster learning.

Sources: [examples/linear-mesh-2/sim.cc:236-251](), [examples/linear-mesh-2/mygym.cc:53-59](), [examples/linear-mesh-2/mygym.cc:219-228]()

## Key Simulation Parameters

Both examples expose several parameters that can be configured through command-line arguments:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| openGymPort | Port number for OpenGym interface | 5555 |
| simSeed | Random seed for simulation | 1 |
| simTime | Simulation duration in seconds | 10 |
| nodeNum | Number of nodes in the linear topology | 5 |
| distance | Distance between nodes in meters | 10 |
| eventBasedEnv | Whether to use event-based or time-based triggering (linear-mesh-2 only) | true |
| pktPerSec | Number of packets sent per second | 1000 |
| payloadSize | Packet size in bytes | 1500 |

Sources: [examples/linear-mesh/sim.cc:192-230](), [examples/linear-mesh-2/sim.cc:43-94]()

## Usage Example

To run the linear mesh examples, you need to:

1. Start the ns-3 simulation with the appropriate parameters
2. Connect a Python RL agent to the OpenGym interface

### Running the Simulation

```
./waf --run "linear-mesh --openGymPort=5555 --simTime=100 --nodeNum=5"
```

Or for the second version:

```
./waf --run "linear-mesh-2 --openGymPort=5555 --simTime=100 --nodeNum=5 --eventBasedEnv=true"
```

### Python RL Agent Example

The simulation must be paired with a Python agent that connects to the port specified by `openGymPort`. The agent will:

1. Observe the queue sizes at each node
2. Take actions to set the CW size for each node
3. Receive rewards based on successful packet reception

## Practical Applications

The linear mesh examples can be used to study various aspects of wireless networks:

1. **Contention Window Optimization**: Find optimal CW sizes that maximize throughput in multi-hop networks
2. **Adaptive MAC Parameters**: Develop algorithms that adapt MAC parameters to changing network conditions
3. **QoS Improvement**: Improve Quality of Service by reducing delay and increasing throughput
4. **Fairness in Resource Allocation**: Ensure fair channel access among competing nodes

## Extending the Examples

The linear mesh examples can be extended in several ways:

1. **Modify Observation Space**: Include additional network metrics like delay, signal strength, or interference
2. **Expand Action Space**: Allow the agent to control additional parameters like transmission power or rate
3. **Customize Reward Function**: Design rewards that focus on specific network objectives like energy efficiency
4. **Change Network Topology**: Implement different topologies to study their impact on learning algorithms

Sources: [examples/linear-mesh/sim.cc](), [examples/linear-mesh-2/sim.cc](), [examples/linear-mesh-2/mygym.cc]()

---

# Page: Multi-Agent Example

# Multi-Agent Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/multi-agent/agent1.py](examples/multi-agent/agent1.py)
- [examples/multi-agent/agent2.py](examples/multi-agent/agent2.py)
- [examples/multi-agent/mygym.cc](examples/multi-agent/mygym.cc)
- [examples/multi-agent/mygym.h](examples/multi-agent/mygym.h)
- [examples/multi-agent/sim.cc](examples/multi-agent/sim.cc)

</details>



## Introduction

The Multi-Agent Example demonstrates how multiple reinforcement learning (RL) agents can interact with a single ns-3 simulation simultaneously. This example serves as a reference implementation for scenarios where multiple entities need to make decisions in a coordinated or competitive network environment. Unlike the single-agent examples covered in [Basic OpenGym Examples](#5.3), this example shows how to establish and manage multiple communication channels between the ns-3 simulator and separate Python RL agents.

Sources: [examples/multi-agent/sim.cc]()

## Architecture Overview

The multi-agent setup consists of the following components:

- An ns-3 simulation with multiple OpenGym environments
- Multiple independent RL agents in Python
- Separate communication channels for each agent

The following diagram illustrates the high-level architecture of the multi-agent example:

```mermaid
graph TB
    subgraph "Python Environment"
        Agent1["Agent 1 (Python)"]
        Agent2["Agent 2 (Python)"]
    end
    
    subgraph "ns-3 Simulator"
        SimCore["Main Simulation (sim.cc)"]
        Env1["MyGymEnv Instance 1<br>agentId = 1"]
        Env2["MyGymEnv Instance 2<br>agentId = 2"]
        Interface1["OpenGymInterface<br>Port 5555"]
        Interface2["OpenGymInterface<br>Port 5556"]
    end
    
    Agent1 -- "ZMQ (Port 5555)" --- Interface1
    Agent2 -- "ZMQ (Port 5556)" --- Interface2
    
    Interface1 --- Env1
    Interface2 --- Env2
    
    Env1 --- SimCore
    Env2 --- SimCore
```

Sources: [examples/multi-agent/sim.cc:60-72](), [examples/multi-agent/agent1.py:13-14](), [examples/multi-agent/agent2.py:13-14]()

## Simulation Setup

The simulation is configured in `sim.cc`, where two separate OpenGym environments are created and connected to their respective OpenGym interfaces on different ports.

```mermaid
sequenceDiagram
    participant Main as "Main function (sim.cc)"
    participant OGI1 as "OpenGymInterface (Port 5555)"
    participant Env1 as "MyGymEnv (Agent 1)"
    participant OGI2 as "OpenGymInterface (Port 5556)"
    participant Env2 as "MyGymEnv (Agent 2)"
    
    Main->>OGI1: CreateObject<OpenGymInterface>(5555)
    Main->>Env1: CreateObject<MyGymEnv>(1, envStepTime)
    Main->>Env1: SetOpenGymInterface(openGymInterface1)
    
    Main->>OGI2: CreateObject<OpenGymInterface>(5556)
    Main->>Env2: CreateObject<MyGymEnv>(2, envStepTime)
    Main->>Env2: SetOpenGymInterface(openGymInterface2)
    
    Main->>Main: Simulator::Run()
    
    Main->>OGI1: NotifySimulationEnd()
    Main->>OGI2: NotifySimulationEnd()
```

The simulation setup involves the following key steps:

1. Creating OpenGym interfaces for communication on specified ports
2. Creating instances of the custom environment `MyGymEnv` with unique agent IDs
3. Connecting each environment to its respective interface
4. Running the simulation for a configurable duration
5. Notifying agents when the simulation ends

Sources: [examples/multi-agent/sim.cc:60-81]()

## MyGymEnv Implementation

The `MyGymEnv` class extends the base `OpenGymEnv` class to create a custom environment that can be uniquely identified and scheduled for each agent.

### Key Components

- Each environment has a unique `m_agentId` (1 or 2) to identify which agent it's associated with
- The environment is updated at regular intervals specified by `m_interval`
- The environment uses dictionary spaces for both observations and actions

### Environment Spaces

```mermaid
graph TD
    subgraph "Action Space"
        ActionDict["OpenGymDictSpace"]
        ActionBox["OpenGymBoxSpace<br>5 uint32_t values (0-10)"]
        ActionDiscrete["OpenGymDiscreteSpace<br>5 possible values"]
        
        ActionDict --> ActionBox
        ActionDict --> ActionDiscrete
    end
    
    subgraph "Observation Space"
        ObsDict["OpenGymDictSpace"]
        ObsBox["OpenGymBoxSpace<br>5 uint32_t values (0-10)"]
        ObsDiscrete["OpenGymDiscreteSpace<br>5 possible values"]
        
        ObsDict --> ObsBox
        ObsDict --> ObsDiscrete
    end
```

Sources: [examples/multi-agent/mygym.cc:86-127](), [examples/multi-agent/mygym.h:38-44]()

### Environment Lifecycle

The environment implements the following required methods:

1. **GetObservationSpace()**: Defines the structure of observations that agents will receive
2. **GetActionSpace()**: Defines the structure of actions that agents can take
3. **GetGameOver()**: Determines when an episode is complete
4. **GetObservation()**: Generates and returns the current observation
5. **GetReward()**: Calculates and returns the current reward
6. **GetExtraInfo()**: Provides additional information to the agent
7. **ExecuteActions()**: Processes actions received from the agent

For demonstration purposes, this environment:
- Generates random observation values
- Accepts any valid actions in the defined action space
- Uses a simple incrementing reward function
- Schedules regular state updates using the ns-3 simulator's timing mechanisms

Sources: [examples/multi-agent/mygym.cc:148-221](), [examples/multi-agent/mygym.h:38-44]()

## Agent Implementation

The Python agents connect to the ns-3 simulation environment using the ns3gym library's `Ns3Env` class. Both agents are nearly identical except for the port they connect to.

### Agent Structure

Each agent follows this execution flow:

1. Connect to the ns-3 simulation on a specific port
2. Retrieve and print the observation and action spaces
3. Enter a loop for multiple iterations:
   - Reset the environment to start a new episode
   - Take steps in the environment by:
     - Sampling random actions
     - Sending actions to the environment
     - Receiving observations, rewards, and other information
     - Continuing until an episode is complete

The following table shows the key differences between the two agent implementations:

| Feature | Agent 1 | Agent 2 |
|---------|---------|---------|
| Port    | 5555    | 5556    |
| File    | agent1.py | agent2.py |
| Communication | With MyGymEnv instance 1 | With MyGymEnv instance 2 |

Sources: [examples/multi-agent/agent1.py](), [examples/multi-agent/agent2.py]()

## Execution Flow

The following diagram illustrates the interaction between the agents and the ns-3 simulation:

```mermaid
sequenceDiagram
    participant Agent1
    participant Interface1 as "OpenGymInterface 1"
    participant Env1 as "MyGymEnv 1"
    participant Sim as "ns-3 Simulator"
    participant Env2 as "MyGymEnv 2"
    participant Interface2 as "OpenGymInterface 2"
    participant Agent2
    
    Note over Sim: Simulation starts
    
    par Agent 1 Interaction
        Agent1->>Interface1: Connect (Port 5555)
        Agent1->>Interface1: Reset()
        Interface1->>Env1: GetObservationSpace()
        Interface1->>Env1: GetActionSpace()
        Interface1->>Agent1: Return spaces
        
        loop For each step
            Sim->>Env1: Schedule state update (m_interval)
            Env1->>Interface1: Notify()
            Interface1->>Agent1: Request action
            Agent1->>Interface1: Send action
            Interface1->>Env1: ExecuteActions()
            Env1->>Interface1: Return observation, reward, done
            Interface1->>Agent1: Return observation, reward, done
        end
    and Agent 2 Interaction
        Agent2->>Interface2: Connect (Port 5556)
        Agent2->>Interface2: Reset()
        Interface2->>Env2: GetObservationSpace()
        Interface2->>Env2: GetActionSpace()
        Interface2->>Agent2: Return spaces
        
        loop For each step
            Sim->>Env2: Schedule state update (m_interval)
            Env2->>Interface2: Notify()
            Interface2->>Agent2: Request action
            Agent2->>Interface2: Send action
            Interface2->>Env2: ExecuteActions()
            Env2->>Interface2: Return observation, reward, done
            Interface2->>Agent2: Return observation, reward, done
        end
    end
    
    Note over Sim: Simulation ends
    
    Sim->>Interface1: NotifySimulationEnd()
    Sim->>Interface2: NotifySimulationEnd()
    Interface1->>Agent1: Simulation ended
    Interface2->>Agent2: Simulation ended
```

Sources: [examples/multi-agent/sim.cc:74-81](), [examples/multi-agent/mygym.cc:53-59](), [examples/multi-agent/agent1.py:27-49](), [examples/multi-agent/agent2.py:27-49]()

## Running the Example

To run the multi-agent example, you need to:

1. Start the ns-3 simulation with the provided simulation script
2. Launch the two agent scripts in separate terminal windows

### Starting the ns-3 Simulation

```
./waf --run "sim --simTime=100 --stepTime=0.5"
```

### Starting the Agents

In separate terminal windows:

```
python3 agent1.py
```

```
python3 agent2.py
```

The simulation will run with both agents interacting independently with the ns-3 environment. Each agent will print its observations, actions, and rewards to the console, and will wait for user input before proceeding to the next step.

Sources: [examples/multi-agent/sim.cc:31-83](), [examples/multi-agent/agent1.py:27-55](), [examples/multi-agent/agent2.py:27-55]()

## Customization

This example uses a simple environment that generates random data for demonstration purposes. To create a realistic multi-agent RL scenario, you would need to:

1. Modify the `MyGymEnv` class to observe and control relevant aspects of the ns-3 simulation
2. Implement proper reward functions that reflect your optimization objectives
3. Replace the random action selection in the agents with actual RL algorithms
4. Design appropriate observation and action spaces for your specific networking problem

The key advantage of this multi-agent approach is that it allows RL agents to make decisions based on different local information while operating within the same simulated network. This can be used to model distributed control systems, competing network entities, or cooperative optimization scenarios.

Sources: [examples/multi-agent/mygym.cc:148-182](), [examples/multi-agent/mygym.cc:210-221]()

## Related Pages

For more examples of ns3-gym environments, see:
- [Linear Mesh Examples](#5.1)
- [Basic OpenGym Examples](#5.3)

For guidance on creating your own custom environments, see:
- [Creating Custom Environments](#6.2)

---

# Page: Basic OpenGym Examples

# Basic OpenGym Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/opengym-2/mygym.cc](examples/opengym-2/mygym.cc)
- [examples/opengym-2/simple_test.py](examples/opengym-2/simple_test.py)
- [examples/opengym-2/test.py](examples/opengym-2/test.py)
- [model/opengym_interface.cc](model/opengym_interface.cc)
- [test/opengym-test-suite.cc](test/opengym-test-suite.cc)

</details>



This page documents the basic examples provided with NS3-Gym that demonstrate the fundamental concepts of the framework. These examples serve as a starting point for understanding how to integrate NS-3 simulations with OpenAI Gym for reinforcement learning applications. For more complex examples involving specific networking scenarios, see the [TCP RL Environment](#4) and [Multi-Agent Example](#5.2).

## Purpose and Structure

The basic OpenGym examples demonstrate a simple integration between NS-3 and OpenAI Gym without focusing on a specific networking application. They showcase:

- How to define custom observation and action spaces in NS-3
- How to implement the required methods for an OpenGym environment
- How to interact with the NS-3 environment from Python using the OpenAI Gym interface

The examples consist of:
- NS-3 environment implementation (`mygym.cc`)
- Python agent scripts (`simple_test.py` and `test.py`)

Sources: [examples/opengym-2/mygym.cc](), [examples/opengym-2/simple_test.py](), [examples/opengym-2/test.py]()

## System Architecture

### OpenGym Architecture Diagram

```mermaid
graph TB
    subgraph "Python Environment"
        PythonAgent["PythonAgent"]
        GymAPI["OpenAI Gym API"]
        NS3GymPython["ns3gym Python Package"]
    end
    
    subgraph "NS-3 Environment"
        OpenGymInterface["OpenGymInterface<br>(ZMQ Communication)"]
        MyGymEnv["MyGymEnv Class<br>(Custom Environment)"]
        NS3Simulator["NS-3 Simulator"]
    end
    
    PythonAgent --> GymAPI
    GymAPI --> NS3GymPython
    NS3GymPython <--> |"ZeroMQ (port 5555)"| OpenGymInterface
    OpenGymInterface <--> |"Callback Registration"| MyGymEnv
    MyGymEnv <--> |"Scheduled Events"| NS3Simulator
```

The diagram shows how the Python agent interfaces with the NS-3 simulator through the OpenGym framework. The `OpenGymInterface` class handles communication via ZeroMQ, while the custom `MyGymEnv` class implements the environment logic.

Sources: [model/opengym_interface.cc:79-151](), [examples/opengym-2/mygym.cc:36-74]()

## NS-3 Environment Implementation

### Environment Class Structure

```mermaid
classDiagram
    OpenGymEnv <|-- MyGymEnv
    
    class OpenGymEnv {
        +GetObservationSpace() Ptr~OpenGymSpace~
        +GetActionSpace() Ptr~OpenGymSpace~
        +GetGameOver() bool
        +GetObservation() Ptr~OpenGymDataContainer~
        +GetReward() float
        +GetExtraInfo() string
        +ExecuteActions(action) bool
    }
    
    class MyGymEnv {
        -m_interval Time
        +MyGymEnv()
        +MyGymEnv(stepTime Time)
        +ScheduleNextStateRead() void
        +GetObservationSpace() Ptr~OpenGymSpace~
        +GetActionSpace() Ptr~OpenGymSpace~
        +GetGameOver() bool
        +GetObservation() Ptr~OpenGymDataContainer~
        +GetReward() float
        +GetExtraInfo() string
        +ExecuteActions(action) bool
    }
```

The `MyGymEnv` class inherits from `OpenGymEnv` and implements all the required methods. It adds a timer mechanism to periodically read the state of the simulation using the `ScheduleNextStateRead()` method.

Sources: [examples/opengym-2/mygym.cc:36-74]()

### Observation and Action Spaces

The environment defines observation and action spaces as dictionaries containing both box and discrete spaces:

| Space Type | Name | Structure |
|------------|------|-----------|
| Observation Space | Dictionary | - "myVector": Box space (5 integers, range 0-10)<br>- "myValue": Discrete space (5 possible values) |
| Action Space | Dictionary | - "myActionVector": Box space (5 integers, range 0-10)<br>- "myActionValue": Discrete space (5 possible values) |

These spaces are defined in the `GetObservationSpace()` and `GetActionSpace()` methods:

```cpp
// Observation Space
Ptr<OpenGymDictSpace> space = CreateObject<OpenGymDictSpace> ();
space->Add("myVector", box);
space->Add("myValue", discrete);

// Action Space
Ptr<OpenGymDictSpace> space = CreateObject<OpenGymDictSpace> ();
space->Add("myActionVector", box);
space->Add("myActionValue", discrete);
```

Sources: [examples/opengym-2/mygym.cc:85-126]()

### Key Environment Methods

#### Generating Observations

The `GetObservation()` method generates random data for demonstration purposes:

```cpp
// Create containers
Ptr<OpenGymBoxContainer<uint32_t>> box = CreateObject<OpenGymBoxContainer<uint32_t>>(shape);
Ptr<OpenGymDiscreteContainer> discrete = CreateObject<OpenGymDiscreteContainer>(nodeNum);

// Generate random data
uint32_t value = rngInt->GetInteger(low, high);
discrete->SetValue(value);

// Package in dictionary
Ptr<OpenGymDictContainer> data = CreateObject<OpenGymDictContainer> ();
data->Add("myVector", box);
data->Add("myValue", discrete);
```

Sources: [examples/opengym-2/mygym.cc:148-181]()

#### Reward Function

The example includes a simple, incremental reward function:

```cpp
float MyGymEnv::GetReward()
{
  static float reward = 0.0;
  reward += 1;
  return reward;
}
```

Sources: [examples/opengym-2/mygym.cc:186-192]()

#### Game Over Condition

The environment includes a game over condition that can be triggered after a certain number of steps:

```cpp
bool MyGymEnv::GetGameOver()
{
  bool isGameOver = false;
  bool test = false;
  static float stepCounter = 0.0;
  stepCounter += 1;
  if (stepCounter == 10 && test) {
      isGameOver = true;
  }
  return isGameOver;
}
```

Sources: [examples/opengym-2/mygym.cc:131-143]()

#### Executing Actions

The `ExecuteActions()` method receives actions from the agent and processes them:

```cpp
bool MyGymEnv::ExecuteActions(Ptr<OpenGymDataContainer> action)
{
  Ptr<OpenGymDictContainer> dict = DynamicCast<OpenGymDictContainer>(action);
  Ptr<OpenGymBoxContainer<uint32_t>> box = DynamicCast<OpenGymBoxContainer<uint32_t>>(dict->Get("myActionVector"));
  Ptr<OpenGymDiscreteContainer> discrete = DynamicCast<OpenGymDiscreteContainer>(dict->Get("myActionValue"));
  
  // In a real application, these actions would affect the NS-3 simulation
  return true;
}
```

Sources: [examples/opengym-2/mygym.cc:209-220]()

## Python Agent Implementation

Two Python scripts demonstrate interaction with the NS-3 environment:

### Simple Test with Standard Gym Interface

The `simple_test.py` script demonstrates basic interaction using the standard Gym interface:

```python
import gym
import ns3gym

# Create and initialize the environment
env = gym.make('ns3-v0')
env.reset()

# Print observation and action spaces
ob_space = env.observation_space
ac_space = env.action_space
print("Observation space: ", ob_space, ob_space.dtype)
print("Action space: ", ac_space, ac_space.dtype)

# Main interaction loop
try:
    obs = env.reset()
    while True:
        # Sample random action
        action = env.action_space.sample()
        
        # Step the environment
        obs, reward, done, info = env.step(action)
        
        # Extract observation components
        myVector = obs["myVector"]
        myValue = obs["myValue"]
        
        if done:
            break
finally:
    env.close()
```

Sources: [examples/opengym-2/simple_test.py:1-50]()

### Advanced Test with NS3Env Interface

The `test.py` script shows more advanced usage with direct control over simulation parameters:

```python
from ns3gym import ns3env

# Configure simulation parameters
simTime = 5  # seconds
stepTime = 0.5  # seconds
simArgs = {"--simTime": simTime, "--stepTime": stepTime, "--testArg": 123}

# Create environment with custom parameters
env = ns3env.Ns3Env(port=5555, stepTime=stepTime, startSim=False, 
                    simSeed=0, simArgs=simArgs, debug=False)
env.reset()

# Similar interaction loop as simple_test.py
```

This script demonstrates how to:
- Configure simulation parameters via command-line arguments
- Use the specialized `ns3env.Ns3Env` class for more control
- Handle multiple iterations of environment interactions

Sources: [examples/opengym-2/test.py:1-69]()

## Interaction Flow

### RL Agent-NS3 Interaction Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent as "Python Agent"
    participant NS3Gym as "ns3gym Package"
    participant Interface as "OpenGymInterface"
    participant Env as "MyGymEnv"
    participant Sim as "NS-3 Simulator"
    
    Agent->>NS3Gym: Create environment (gym.make or ns3env.Ns3Env)
    NS3Gym->>Interface: Connect via ZMQ (port 5555)
    Interface->>NS3Gym: Send simulation init message
    
    Note over Interface,Env: Environment setup phase
    Interface->>Env: Get observation space
    Env->>Interface: Return observation space
    Interface->>Env: Get action space
    Env->>Interface: Return action space
    Interface->>NS3Gym: Send space definitions
    NS3Gym->>Agent: Return initialized environment
    
    loop For each step
        Sim->>Env: Schedule state read (m_interval)
        Env->>Interface: Notify()
        Interface->>Env: GetObservation()
        Env->>Interface: Return observation data
        Interface->>Env: GetReward()
        Env->>Interface: Return reward
        Interface->>Env: GetGameOver()
        Env->>Interface: Return game over status
        Interface->>NS3Gym: Send state (observation, reward, done)
        NS3Gym->>Agent: Return step results
        
        Agent->>Agent: Select action
        Agent->>NS3Gym: Send action
        NS3Gym->>Interface: Send action
        Interface->>Env: ExecuteActions(action)
        Env->>Sim: Apply action effects
    end
```

This diagram illustrates the sequence of interactions between the Python agent and the NS-3 environment:

1. Environment initialization and space definition
2. Periodic state reading triggered by the NS-3 simulator
3. Observation collection and transmission to the agent
4. Action selection and execution cycle

Sources: [model/opengym_interface.cc:153-286](), [examples/opengym-2/mygym.cc:52-58]()

## Running the Examples

To run the basic OpenGym examples:

1. Build NS-3 with OpenGym support:
   ```bash
   ./waf configure --enable-examples
   ./waf build
   ```

2. Start the NS-3 simulation:
   ```bash
   ./waf --run "opengym-2"
   ```

3. In a separate terminal, run one of the Python scripts:
   ```bash
   cd examples/opengym-2
   python simple_test.py
   ```
   or
   ```bash
   python test.py
   ```

The NS-3 process will wait for the Python agent to connect, and then they will begin exchanging observations and actions.

## Extending the Basic Examples

To create your own OpenGym environments based on these examples:

1. Create a new C++ class that inherits from `OpenGymEnv`
2. Implement all required virtual methods:
   - `GetObservationSpace()`
   - `GetActionSpace()`
   - `GetGameOver()`
   - `GetObservation()`
   - `GetReward()`
   - `GetExtraInfo()`
   - `ExecuteActions()`
3. Define meaningful observation and action spaces for your networking scenario
4. Create a scheduler to trigger state readings at appropriate times
5. Develop a Python script to interact with your environment and implement the RL algorithm

The basic examples provide a template that can be extended to create more complex scenarios involving actual networking components like TCP congestion control, WiFi parameter optimization, or routing algorithms.

Sources: [examples/opengym-2/mygym.cc](), [model/opengym_interface.cc:390-402]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [NS3-VERSION](NS3-VERSION)
- [README.md](README.md)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [protobuf-generate.cmake](protobuf-generate.cmake)

</details>



This guide provides detailed technical information for developers who want to extend the ns3-gym framework or create custom environments. It covers the architecture, build system, and implementation details needed to develop new reinforcement learning environments for network simulations.

For basic usage and installation instructions, see [Installation and Setup](#3).

## Architecture Overview

The ns3-gym framework integrates ns-3 network simulations with OpenAI Gym, allowing reinforcement learning agents to interact with network simulations.

### High-Level System Architecture

```mermaid
graph TD
    subgraph "Python Environment"
        Agent["RL Agent"]
        GymEnv["OpenAI Gym Environment"]
        NS3Gym["ns3gym Python Package"]
    end
    
    subgraph "ns-3 Process"
        ZMQ["ZeroMQ Communication"]
        Interface["OpenGymInterface"]
        OpenGymEnv["OpenGymEnv Base Class"]
        CustomEnv["Custom Environment"]
        NS3["ns-3 Simulation Objects"]
    end
    
    Agent --> GymEnv
    GymEnv --> NS3Gym
    NS3Gym <--> ZMQ
    ZMQ <--> Interface
    Interface <--> OpenGymEnv
    OpenGymEnv <-- "inherits" --- CustomEnv
    CustomEnv <--> NS3
```

Sources: [README.md:4-4]()

### Component Interaction and Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent (Python)"
    participant NS3Gym as "ns3gym Package"
    participant ZMQ as "ZeroMQ Communication"
    participant Interface as "OpenGymInterface"
    participant Env as "Custom OpenGymEnv"
    participant NS3 as "ns-3 Simulation"
    
    Agent->>NS3Gym: reset()
    NS3Gym->>ZMQ: Send Reset Message
    ZMQ->>Interface: Process Message
    Interface->>Env: GetObservation()
    Env->>NS3: Query State
    NS3-->>Env: State Data
    Env-->>Interface: Observation
    Interface-->>ZMQ: Send Observation
    ZMQ-->>NS3Gym: Process Message
    NS3Gym-->>Agent: Initial Observation
    
    loop Until Done
        Agent->>NS3Gym: step(action)
        NS3Gym->>ZMQ: Send Action
        ZMQ->>Interface: Process Message
        Interface->>Env: ExecuteActions(action)
        Env->>NS3: Modify NS-3 State
        Interface->>Env: GetObservation()
        Env->>NS3: Query State
        NS3-->>Env: Updated State
        Env-->>Interface: Observation
        Interface->>Env: GetReward()
        Env-->>Interface: Reward
        Interface->>Env: GetGameOver()
        Env-->>Interface: GameOver Flag
        Interface-->>ZMQ: Send Response
        ZMQ-->>NS3Gym: Process Message
        NS3Gym-->>Agent: obs, reward, done, info
    end
```

Sources: [model/opengym_interface.h](), [README.md:95-113]()

## Build System

The ns3-gym framework uses CMake for building and relies on several external dependencies.

### Dependencies

The ns3-gym module has the following dependencies:

- **ZeroMQ (libzmq)**: Used for inter-process communication between ns-3 and Python
- **Protocol Buffers (protobuf)**: Used for serialization/deserialization of messages
- **pkg-config**: Used to locate libraries during the build process

Sources: [CMakeLists.txt:1-17](), [README.md:18-25]()

### CMake Configuration

The build process is configured in the CMakeLists.txt file, which:

1. Checks for required dependencies
2. Defines source files to compile
3. Sets up the library build
4. Configures Protocol Buffer message generation

```mermaid
graph TD
    A["CMake Configuration"] --> B["Check Dependencies<br>(ZMQ, Protobuf)"]
    B --> C["Define Source Files"]
    C --> D["Build Library"]
    D --> E["Generate C++ Protocol<br>Buffer Messages"]
    D --> F["Generate Python Protocol<br>Buffer Messages"]
```

Sources: [CMakeLists.txt:19-74]()

### Protobuf Message Generation

Protocol Buffer messages are automatically generated during the build process:

1. C++ messages are generated in the model directory
2. Python messages are generated in the model/ns3gym/ns3gym directory

The protocol buffer definitions are in [model/messages.proto]().

Sources: [CMakeLists.txt:62-74](), [README.md:52-52]()

## Creating Custom Environments

To create a custom environment, you need to create a new class that inherits from `OpenGymEnv` and implements all the required methods.

### OpenGymEnv Interface

The `OpenGymEnv` class defines the interface between ns-3 and OpenAI Gym. The following methods must be implemented in your custom environment:

```mermaid
classDiagram
    class OpenGymEnv {
        +GetObservationSpace() : Ptr<OpenGymSpace>
        +GetActionSpace() : Ptr<OpenGymSpace>
        +GetObservation() : Ptr<OpenGymDataContainer>
        +GetGameOver() : bool
        +GetReward() : float
        +GetExtraInfo() : string
        +ExecuteActions(Ptr<OpenGymDataContainer>) : bool
    }
    
    class YourCustomEnv {
        +GetObservationSpace() : Ptr<OpenGymSpace>
        +GetActionSpace() : Ptr<OpenGymSpace>
        +GetObservation() : Ptr<OpenGymDataContainer>
        +GetGameOver() : bool
        +GetReward() : float
        +GetExtraInfo() : string
        +ExecuteActions(Ptr<OpenGymDataContainer>) : bool
    }
    
    OpenGymEnv <|-- YourCustomEnv
```

Sources: [README.md:115-123]()

### Step-by-Step Guide to Creating a Custom Environment

1. **Create a new C++ class inheriting from OpenGymEnv**

```cpp
class MyEnv : public OpenGymEnv
{
public:
  MyEnv ();
  virtual ~MyEnv ();
  static TypeId GetTypeId (void);
  
  // OpenGym interface implementation
  Ptr<OpenGymSpace> GetObservationSpace();
  Ptr<OpenGymSpace> GetActionSpace();
  Ptr<OpenGymDataContainer> GetObservation();
  bool GetGameOver();
  float GetReward();
  std::string GetExtraInfo();
  bool ExecuteActions(Ptr<OpenGymDataContainer> action);
  
private:
  // Your custom environment state variables
};
```

2. **Define Observation and Action Spaces**

The observation and action spaces define the format of data exchanged between the agent and the environment:

```cpp
Ptr<OpenGymSpace> 
MyEnv::GetObservationSpace()
{
  // Define your observation space (e.g., Box, Discrete, Tuple, Dict)
  uint32_t shape = 4;
  double low = 0.0;
  double high = 100.0;
  std::vector<uint32_t> shape = {shape};
  std::string dtype = TypeNameGet<double>();
  
  Ptr<OpenGymBoxSpace> space = CreateObject<OpenGymBoxSpace>(low, high, shape, dtype);
  return space;
}

Ptr<OpenGymSpace> 
MyEnv::GetActionSpace()
{
  // Define your action space
  uint32_t n = 10;  // Number of possible actions
  Ptr<OpenGymDiscreteSpace> space = CreateObject<OpenGymDiscreteSpace>(n);
  return space;
}
```

3. **Implement the Observation Collection**

```cpp
Ptr<OpenGymDataContainer> 
MyEnv::GetObservation()
{
  // Collect state from ns-3 simulation and convert to observation
  std::vector<uint32_t> shape = {4};
  Ptr<OpenGymBoxContainer<double>> box = CreateObject<OpenGymBoxContainer<double>>(shape);
  
  // Fill the container with your observation values
  box->AddValue(value1);
  box->AddValue(value2);
  box->AddValue(value3);
  box->AddValue(value4);
  
  return box;
}
```

4. **Define Reward Function**

```cpp
float 
MyEnv::GetReward()
{
  // Calculate and return the reward based on current ns-3 state
  float reward = CalculateReward();
  return reward;
}
```

5. **Implement Game Over Condition**

```cpp
bool 
MyEnv::GetGameOver()
{
  // Define your termination condition
  bool isGameOver = CheckTerminationCondition();
  return isGameOver;
}
```

6. **Implement Action Execution**

```cpp
bool 
MyEnv::ExecuteActions(Ptr<OpenGymDataContainer> action)
{
  // Convert actions from the agent to changes in the ns-3 simulation
  Ptr<OpenGymDiscreteContainer> discrete = DynamicCast<OpenGymDiscreteContainer>(action);
  uint32_t actionValue = discrete->GetValue();
  
  // Apply action to ns-3 simulation
  ApplyActionToSimulation(actionValue);
  
  return true;
}
```

7. **Set up OpenGymInterface**

In your ns-3 simulation script, you need to create and configure the OpenGym interface:

```cpp
// Create OpenGym environment
Ptr<MyEnv> myEnv = CreateObject<MyEnv>();

// Get OpenGym interface
Ptr<OpenGymInterface> openGymInterface = CreateObject<OpenGymInterface>(openGymPort);

// Set OpenGym environment
openGymInterface->SetOpenGymEnv(myEnv);

// Start simulation
Simulator::Run();
```

Sources: [README.md:114-123](), [examples/opengym/sim.cc]()

### Available Space Types

ns3-gym provides several space types that match OpenAI Gym's spaces:

1. **OpenGymDiscreteSpace**: Represents a discrete space with n possible values
2. **OpenGymBoxSpace**: Represents a multi-dimensional box with bounds
3. **OpenGymTupleSpace**: Represents a tuple of simpler spaces
4. **OpenGymDictSpace**: Represents a dictionary of named spaces

Sources: [model/spaces.h](), [model/spaces.cc]()

### Available Container Types

Corresponding container types are used to hold data:

1. **OpenGymDiscreteContainer**: Holds a single discrete value
2. **OpenGymBoxContainer**: Holds a multi-dimensional array of values
3. **OpenGymTupleContainer**: Holds a tuple of containers
4. **OpenGymDictContainer**: Holds a dictionary of named containers

Sources: [model/container.h](), [model/container.cc]()

## Example: TCP RL Environment

The ns3-gym repository includes several examples, with TCP congestion control being a particularly useful reference.

### TCP Environment Classes Structure

```mermaid
classDiagram
    class TcpGymEnv {
        +SetNodeId(id)
        +SetSocketUuid(id)
        +GetActionSpace()
        +GetGameOver()
        +GetReward()
        +GetExtraInfo()
        +ExecuteActions()
        #m_new_ssThresh
        #m_new_cWnd
    }
    
    class TcpEventGymEnv {
        +SetReward(value)
        +SetPenalty(value)
        +GetObservationSpace()
        +GetObservation()
        +TxPktTrace()
        +RxPktTrace()
        +GetSsThresh()
        +IncreaseWindow()
        +PktsAcked()
        +CongestionStateSet()
        +CwndEvent()
    }
    
    class TcpTimeStepGymEnv {
        +GetObservationSpace()
        +GetObservation()
        +TxPktTrace()
        +RxPktTrace()
        +GetSsThresh()
        +IncreaseWindow()
        +PktsAcked()
        +CongestionStateSet()
        +CwndEvent()
        -ScheduleNextStateRead()
    }
    
    OpenGymEnv <|-- TcpGymEnv
    TcpGymEnv <|-- TcpEventGymEnv
    TcpGymEnv <|-- TcpTimeStepGymEnv
```

Sources: [examples/rl-tcp/tcp-rl-env.h:36-193]()

### Two Approaches to TCP Environment

The TCP RL example provides two different environment types:

1. **Event-based Environment (TcpEventGymEnv)**:
   - Triggered by TCP events (packet loss, ACK, etc.)
   - Provides detailed per-event observations
   - Agent is called on specific TCP events

2. **Time-based Environment (TcpTimeStepGymEnv)**:
   - Steps at regular time intervals
   - Collects statistics over the time step
   - Provides aggregated observations

Sources: [examples/rl-tcp/tcp-rl-env.h:103-190](), [examples/rl-tcp/tcp-rl-env.cc:217-661]()

### Python Agent Interface

The Python side requires an agent class that interfaces with the TCP environment through the ns3gym package:

```python
class TcpAgent:
    def __init__(self):
        # Initialize your agent
        pass
        
    def get_action(self, obs, reward, done, info):
        # Process observation and return action
        # For TCP, action is [new_ssThresh, new_cWnd]
        return actions
```

Sources: [examples/rl-tcp/tcp_base.py:7-17]()

## Best Practices

When developing custom environments, consider the following best practices:

### Performance Considerations

1. **Minimize communication overhead**: Only exchange necessary data between ns-3 and Python
2. **Use appropriate data types**: Choose compact representations for observations and actions
3. **Consider time-based vs. event-based environments**: Event-based can be more efficient but may be more complex

### Common Pitfalls

1. **ZeroMQ communication issues**: Ensure proper connection between ns-3 and Python processes
2. **Protocol Buffer message compatibility**: Changes to message formats require recompilation
3. **Memory management**: Use proper ns-3 smart pointer management (Ptr<> and CreateObject<>)
4. **Action space mismatch**: Ensure Python agent's actions match the expected format in the ns-3 environment
5. **Build system issues**: Verify proto files are properly generated during build

### Debugging Tips

1. Start ns-3 simulation and Python agent separately in two terminals for easier debugging
2. Use NS_LOG to track environment state and communication
3. Verify space definitions match between ns-3 and Python

```
# Terminal 1
./ns3 run "opengym"

# Terminal 2
cd ./contrib/opengym/examples/opengym/ 
./test.py --start=0
```

Sources: [README.md:76-84]()

## Future Development

If you want to contribute to ns3-gym, consider:

1. Implementing new environment types
2. Extending the Protocol Buffer message format
3. Improving the build system
4. Adding support for distributed RL algorithms
5. Creating more examples for different networking scenarios

Sources: [README.md:183-204]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [NS3-VERSION](NS3-VERSION)
- [VERSION](VERSION)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [protobuf-generate.cmake](protobuf-generate.cmake)

</details>



This document describes the build system used in the ns3-gym framework, focusing on how CMake is configured to build the library and examples, with particular emphasis on Protocol Buffer message generation. For information about installing and setting up the environment, see [Installation and Setup](#3). For details on creating custom environments, see [Creating Custom Environments](#6.2).

## Overview of the Build System

The ns3-gym framework uses CMake as its build system, with specialized components to handle Protocol Buffer message generation for both C++ and Python. This enables seamless communication between the ns-3 simulation and the OpenAI Gym environment.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMake Configuration"]
        ProtobufGen["Protocol Buffer Generation"]
        BuildLib["Library Building"]
        BuildExamples["Examples Building"]
    end
    
    CMake --> DepCheck["Dependency Checking"]
    DepCheck --> ZMQ["ZeroMQ Check"]
    DepCheck --> Proto["Protobuf Check"]
    
    CMake --> ProtobufGen
    ProtobufGen --> CppMsg["C++ Message Files"]
    ProtobufGen --> PyMsg["Python Message Files"]
    
    CMake --> BuildLib
    BuildLib --> OpenGymLib["OpenGym Library"]
    
    CMake --> BuildExamples
    BuildExamples --> RLTcpExample["RL-TCP Example"]
    BuildExamples --> OpenGymExample["OpenGym Examples"]
    BuildExamples --> LinearMeshExample["Linear Mesh Examples"]
```

Sources: [CMakeLists.txt:1-75](), [protobuf-generate.cmake:1-155](), [examples/CMakeLists.txt:1-65]()

## Dependencies and Requirements

The ns3-gym build system has two main external dependencies:

1. **ZeroMQ (libzmq)**: Used for inter-process communication between ns-3 and Python
2. **Protocol Buffers (protobuf)**: Used for message serialization/deserialization

The build system checks for these dependencies at configuration time:

| Dependency | Check Method | Required | Failure Behavior |
|------------|--------------|----------|------------------|
| pkg-config | CMake check  | Yes      | Exits gracefully |
| ZeroMQ     | pkg-config   | Yes      | Exits gracefully |
| Protobuf   | find_package | Yes      | Exits with error |

Sources: [CMakeLists.txt:1-17]()

## CMake Configuration

The main CMake configuration defines the files that comprise the OpenGym library:

### Source and Header Files

```mermaid
graph LR
    subgraph "Source Files"
        HelperSrc["helper/opengym-helper.cc"]
        ContainerSrc["model/container.cc"]
        EnvSrc["model/opengym_env.cc"]
        InterfaceSrc["model/opengym_interface.cc"]
        SpacesSrc["model/spaces.cc"]
        ProtoSrc["model/messages.proto"]
    end
    
    subgraph "Header Files"
        HelperHdr["helper/opengym-helper.h"]
        ContainerHdr["model/container.h"]
        EnvHdr["model/opengym_env.h"]
        InterfaceHdr["model/opengym_interface.h"]
        SpacesHdr["model/spaces.h"]
    end
    
    ProtoSrc --> ProtoGen["Protocol Buffer Generation"]
    ProtoGen --> CppFiles["Generated C++ Files"]
    ProtoGen --> PyFiles["Generated Python Files"]
    
    SourceFiles["Source Files Collection"] --> BuildLib["build_lib Function"]
    HeaderFiles["Header Files Collection"] --> BuildLib
    
    BuildLib --> OpenGymLib["libopengym Library"]
```

Sources: [CMakeLists.txt:19-48]()

## Protocol Buffer Message Generation

A key aspect of the ns3-gym build system is Protocol Buffer message generation. The system generates message code from `messages.proto` for both C++ and Python:

### Protocol Buffer Generation Process

The build system handles Protocol Buffer generation in two ways:
1. Using the standard `protobuf_generate` function if available
2. Using a local copy of `protobuf-generate.cmake` if the standard function is not available

```mermaid
flowchart TD
    Check["Check for protobuf_generate function"]
    Check -->|Available| StandardFn["Use standard protobuf_generate"]
    Check -->|Not available| LocalFn["Use local copy from protobuf-generate.cmake"]
    
    StandardFn --> CppGen["Generate C++ Messages"]
    LocalFn --> CppGen
    
    StandardFn --> PyGen["Generate Python Messages"]
    LocalFn --> PyGen
    
    CppGen --> CppOut["Output to model/"]
    PyGen --> PyOut["Output to model/ns3gym/ns3gym/"]
    
    subgraph "Protocol Buffer Message Flow"
        Proto["model/messages.proto"] --> CppGen
        Proto --> PyGen
    end
```

The `protobuf_generate` function:
- Takes a target (the OpenGym library object)
- Specifies import directories
- Sets the output language (C++ or Python)
- Defines the output directory

Sources: [CMakeLists.txt:52-74](), [protobuf-generate.cmake:1-155]()

## Library Building

The library is built using the `build_lib` function, which:
1. Sets the library name to "opengym"
2. Compiles source files (including generated Protocol Buffer files)
3. Includes header files
4. Links against required libraries:
   - ns-3 core
   - ZeroMQ libraries
   - Protocol Buffer library
5. Sets up test sources

```mermaid
graph LR
    subgraph "Library Building Process"
        SourceFiles["Source Files"]
        HeaderFiles["Header Files"]
        Libraries["Libraries to Link"]
        TestSources["Test Sources"]
        
        SourceFiles --> BuildLib["build_lib Function"]
        HeaderFiles --> BuildLib
        Libraries --> BuildLib
        TestSources --> BuildLib
        
        BuildLib --> OpenGymLib["libopengym Library"]
    end
    
    Libraries --> NS3Core["libcore"]
    Libraries --> ZMQLib["ZMQ_LIBRARIES"]
    Libraries --> ProtobufLib["protobuf::libprotobuf"]
```

Sources: [CMakeLists.txt:40-50]()

## Examples Building Process

The examples directory contains several example simulations that use the OpenGym library. Each example is built using the `build_lib_example` function, which:

1. Specifies the example name
2. Lists source files for the example
3. Specifies libraries to link against (always including the OpenGym library)

The main examples include:
- RL-TCP: Reinforcement learning for TCP congestion control
- Linear Mesh examples: WiFi parameter optimization
- Basic OpenGym examples: Demonstrates fundamental concepts

```mermaid
graph TB
    subgraph "Examples Building"
        BuildFunc["build_lib_example Function"]
        
        RLTcp["RL-TCP Example"]
        LinearMesh["Linear Mesh Examples"]
        OpenGym["OpenGym Basic Examples"]
        
        BuildFunc --> RLTcp
        BuildFunc --> LinearMesh
        BuildFunc --> OpenGym
    end
    
    subgraph "Common Dependencies"
        LibCore["libcore"]
        LibOpenGym["libopengym"]
    end
    
    subgraph "Additional Dependencies"
        LibApplications["libapplications"]
        LibInternet["libinternet"]
        LibWifi["libwifi"]
        LibFlowMonitor["libflow-monitor"]
        LibPTP["libptp"]
    end
    
    LibCore --> RLTcp
    LibCore --> LinearMesh
    LibCore --> OpenGym
    
    LibOpenGym --> RLTcp
    LibOpenGym --> LinearMesh
    LibOpenGym --> OpenGym
    
    LibApplications --> RLTcp
    LibApplications --> LinearMesh
    
    LibInternet --> RLTcp
    LibInternet --> LinearMesh
    
    LibWifi --> LinearMesh
    
    LibFlowMonitor --> RLTcp
    LibPTP --> RLTcp
```

Sources: [examples/CMakeLists.txt:1-65]()

## Complete Build System Workflow

The following diagram illustrates the complete build process from CMake configuration to final library and examples:

```mermaid
flowchart TB
    Start["CMake Configuration Start"] --> DependencyCheck["Check Dependencies"]
    DependencyCheck --> |Success| DefineFiles["Define Source and Header Files"]
    
    DefineFiles --> ProtoGeneration["Protocol Buffer Generation"]
    ProtoGeneration --> CppProto["Generate C++ Messages"]
    ProtoGeneration --> PyProto["Generate Python Messages"]
    
    DefineFiles --> BuildLibrary["Build OpenGym Library"]
    CppProto --> BuildLibrary
    
    BuildLibrary --> BuildExamples["Build Example Applications"]
    
    BuildExamples --> RLTcp["RL-TCP Example"]
    BuildExamples --> LinearMesh["Linear Mesh Examples"]
    BuildExamples --> OpenGymBasic["Basic OpenGym Examples"]
    
    PyProto --> PyPackage["Python Package (ns3gym)"]
```

Sources: [CMakeLists.txt:1-75](), [examples/CMakeLists.txt:1-65]()

## Integration with ns-3

The ns3-gym build system is designed to integrate with the broader ns-3 build system. It acts as a module that extends ns-3 with OpenAI Gym compatibility.

```mermaid
graph TB
    subgraph "ns-3 Build System"
        NS3Core["NS-3 Core Build"]
        NS3Modules["Other NS-3 Modules"]
    end
    
    subgraph "ns3-gym Build System"
        OpenGymBuild["OpenGym Library Build"]
        ExamplesBuild["Examples Build"]
        ProtobufGen["Protocol Buffer Generation"]
    end
    
    NS3Core --> OpenGymBuild
    OpenGymBuild --> ExamplesBuild
    ProtobufGen --> OpenGymBuild
    NS3Modules --> ExamplesBuild
```

Sources: [CMakeLists.txt:40-50](), [examples/CMakeLists.txt:1-65]()

---

# Page: Creating Custom Environments

# Creating Custom Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/multi-agent/agent1.py](examples/multi-agent/agent1.py)
- [examples/multi-agent/agent2.py](examples/multi-agent/agent2.py)
- [examples/multi-agent/mygym.cc](examples/multi-agent/mygym.cc)
- [examples/multi-agent/mygym.h](examples/multi-agent/mygym.h)
- [examples/multi-agent/sim.cc](examples/multi-agent/sim.cc)
- [examples/rl-tcp/tcp-rl-env.cc](examples/rl-tcp/tcp-rl-env.cc)
- [examples/rl-tcp/tcp-rl-env.h](examples/rl-tcp/tcp-rl-env.h)
- [examples/rl-tcp/tcp_base.py](examples/rl-tcp/tcp_base.py)
- [model/container.cc](model/container.cc)
- [model/container.h](model/container.h)
- [model/opengym_env.cc](model/opengym_env.cc)
- [model/opengym_env.h](model/opengym_env.h)
- [model/opengym_interface.h](model/opengym_interface.h)
- [model/spaces.cc](model/spaces.cc)
- [model/spaces.h](model/spaces.h)

</details>



This guide provides a step-by-step explanation of how to create custom environments in the ns3-gym framework. Custom environments allow you to interface your ns-3 simulation scenarios with reinforcement learning (RL) agents through the OpenAI Gym API. For information about the overall system architecture, see [System Architecture](#2).

## Overview of Custom Environments

In ns3-gym, a custom environment is a C++ class that inherits from the `OpenGymEnv` base class and implements specific methods that define the RL interface. This includes specifying the observation and action spaces, defining the reward function, and determining when an episode ends.

### The OpenGymEnv Base Class

The `OpenGymEnv` class serves as the foundation for custom environments in ns3-gym. This abstract class defines the interface that must be implemented by any custom environment.

**Key Components of OpenGymEnv**

```mermaid
classDiagram
    class OpenGymEnv {
        +GetActionSpace() Ptr~OpenGymSpace~
        +GetObservationSpace() Ptr~OpenGymSpace~
        +GetGameOver() bool
        +GetObservation() Ptr~OpenGymDataContainer~
        +GetReward() float
        +GetExtraInfo() string
        +ExecuteActions(Ptr~OpenGymDataContainer~) bool
        +Notify() void
        +NotifySimulationEnd() void
    }
    OpenGymEnv <|-- CustomEnvironment
    CustomEnvironment: +ImplementRequiredMethods()
    CustomEnvironment: +IntegrateWithNs3()
```

Sources: [model/opengym_env.h:29-66]()

### Interaction Flow

When creating a custom environment, it's important to understand how the different components interact:

```mermaid
sequenceDiagram
    participant "RL Agent (Python)" as Agent
    participant "ns3gym Package" as ns3gym
    participant "OpenGymInterface" as Interface
    participant "CustomEnvironment" as Env
    participant "ns-3 Simulation" as ns3

    Agent->>ns3gym: reset()/step(action)
    ns3gym->>Interface: ZMQ Communication
    Interface->>Env: GetObservation()/ExecuteActions()
    Env->>ns3: Interact with simulation
    ns3->>Env: Simulation changes
    Env->>Interface: Notify()
    Interface->>ns3gym: Return observation/reward
    ns3gym->>Agent: Return observation/reward
```

Sources: [model/opengym_interface.h:22-97](), [model/opengym_env.h:29-66]()

## Creating a Custom Environment: Step-by-Step

### 1. Create a New Environment Class

First, create a header file for your custom environment, inheriting from `OpenGymEnv`:

```mermaid
classDiagram
    class OpenGymEnv {
        +GetActionSpace() Ptr~OpenGymSpace~
        +GetObservationSpace() Ptr~OpenGymSpace~
        +GetGameOver() bool
        +GetObservation() Ptr~OpenGymDataContainer~
        +GetReward() float
        +GetExtraInfo() string
        +ExecuteActions(Ptr~OpenGymDataContainer~) bool
    }
    class MyGymEnv {
        -m_someVariable
        -m_anotherVariable
        +MyGymEnv()
        +~MyGymEnv()
        +GetTypeId() TypeId
        +DoDispose() void
    }
    OpenGymEnv <|-- MyGymEnv
```

Sources: [examples/multi-agent/mygym.h:1-56]()

### 2. Implement Required Methods

Your custom environment must implement the following abstract methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `GetActionSpace()` | Define the structure and bounds of the action space | `Ptr<OpenGymSpace>` |
| `GetObservationSpace()` | Define the structure and bounds of the observation space | `Ptr<OpenGymSpace>` |
| `GetGameOver()` | Determine if the episode has ended | `bool` |
| `GetObservation()` | Collect and return the current observation | `Ptr<OpenGymDataContainer>` |
| `GetReward()` | Calculate and return the current reward | `float` |
| `GetExtraInfo()` | Provide additional information (optional) | `std::string` |
| `ExecuteActions()` | Process the agent's action and apply it to the simulation | `bool` |

Sources: [model/opengym_env.h:29-66](), [examples/multi-agent/mygym.cc:1-223]()

### 3. Define Observation and Action Spaces

ns3-gym provides several types of spaces that you can use:

```mermaid
classDiagram
    class OpenGymSpace {
        +GetSpaceDescription() ns3opengym::SpaceDescription
        +Print(std::ostream&) void
    }
    OpenGymSpace <|-- OpenGymDiscreteSpace
    OpenGymSpace <|-- OpenGymBoxSpace
    OpenGymSpace <|-- OpenGymTupleSpace
    OpenGymSpace <|-- OpenGymDictSpace
    
    class OpenGymDiscreteSpace {
        -m_n: int
        +OpenGymDiscreteSpace(int n)
        +GetN() int
    }
    
    class OpenGymBoxSpace {
        -m_low: float
        -m_high: float
        -m_shape: std::vector~uint32_t~
        -m_dtypeName: std::string
        +OpenGymBoxSpace(float low, float high, std::vector~uint32_t~ shape, std::string dtype)
    }
    
    class OpenGymTupleSpace {
        -m_tuple: std::vector~Ptr~OpenGymSpace~~
        +Add(Ptr~OpenGymSpace~) bool
        +Get(uint32_t idx) Ptr~OpenGymSpace~
    }
    
    class OpenGymDictSpace {
        -m_dict: std::map~std::string, Ptr~OpenGymSpace~~
        +Add(std::string key, Ptr~OpenGymSpace~ value) bool
        +Get(std::string key) Ptr~OpenGymSpace~
    }
```

Sources: [model/spaces.h:22-180](), [model/spaces.cc:1-432]()

Example of defining observation and action spaces:

```cpp
// Example from multi-agent/mygym.cc
Ptr<OpenGymSpace>
MyGymEnv::GetObservationSpace()
{
  uint32_t nodeNum = 5;
  float low = 0.0;
  float high = 10.0;
  std::vector<uint32_t> shape = {nodeNum,};
  std::string dtype = TypeNameGet<uint32_t> ();

  Ptr<OpenGymDiscreteSpace> discrete = CreateObject<OpenGymDiscreteSpace> (nodeNum);
  Ptr<OpenGymBoxSpace> box = CreateObject<OpenGymBoxSpace> (low, high, shape, dtype);

  Ptr<OpenGymDictSpace> space = CreateObject<OpenGymDictSpace> ();
  space->Add("box", box);
  space->Add("discrete", discrete);

  return space;
}
```

Sources: [examples/multi-agent/mygym.cc:84-104]()

### 4. Collect Observations

Implement the `GetObservation()` method to collect the current state of your simulation:

```cpp
// Example from multi-agent/mygym.cc
Ptr<OpenGymDataContainer>
MyGymEnv::GetObservation()
{
  // Create containers for your data
  Ptr<OpenGymBoxContainer<uint32_t>> box = CreateObject<OpenGymBoxContainer<uint32_t>>(shape);
  
  // Fill containers with simulation data
  for (uint32_t i = 0; i < nodeNum; i++) {
    uint32_t value = rngInt->GetInteger(low, high);
    box->AddValue(value);
  }
  
  // Return the observation
  return box;
}
```

Sources: [examples/multi-agent/mygym.cc:149-182]()

### 5. Define Reward Function

Implement the `GetReward()` method to calculate the reward based on your simulation's performance metrics:

```cpp
// Example from multi-agent/mygym.cc
float
MyGymEnv::GetReward()
{
  static float reward = 0.0;
  reward += 1;
  return reward;
}
```

Sources: [examples/multi-agent/mygym.cc:187-193]()

### 6. Determine Episode End

Implement the `GetGameOver()` method to decide when an episode should end:

```cpp
// Example from multi-agent/mygym.cc
bool
MyGymEnv::GetGameOver()
{
  bool isGameOver = false;
  static float stepCounter = 0.0;
  stepCounter += 1;
  if (stepCounter == 10) {
      isGameOver = true;
  }
  return isGameOver;
}
```

Sources: [examples/multi-agent/mygym.cc:132-144]()

### 7. Process Agent Actions

Implement the `ExecuteActions()` method to process the actions selected by the agent:

```cpp
// Example from multi-agent/mygym.cc
bool
MyGymEnv::ExecuteActions(Ptr<OpenGymDataContainer> action)
{
  Ptr<OpenGymDictContainer> dict = DynamicCast<OpenGymDictContainer>(action);
  Ptr<OpenGymBoxContainer<uint32_t>> box = DynamicCast<OpenGymBoxContainer<uint32_t>>(dict->Get("box"));
  Ptr<OpenGymDiscreteContainer> discrete = DynamicCast<OpenGymDiscreteContainer>(dict->Get("discrete"));

  // Use the actions to modify your simulation
  
  return true;
}
```

Sources: [examples/multi-agent/mygym.cc:210-221]()

### 8. Connect to OpenGym Interface

In your simulation script, create an instance of your environment and connect it to the OpenGym interface:

```cpp
// Example from multi-agent/sim.cc
Ptr<OpenGymInterface> openGymInterface = CreateObject<OpenGymInterface>(openGymPort);
Ptr<MyGymEnv> myGymEnv = CreateObject<MyGymEnv>();
myGymEnv->SetOpenGymInterface(openGymInterface);
```

Sources: [examples/multi-agent/sim.cc:61-65]()

## Data Containers

When collecting observations and processing actions, you'll need to use OpenGym data containers:

```mermaid
classDiagram
    class OpenGymDataContainer {
        +GetDataContainerPbMsg() ns3opengym::DataContainer
        +Print(std::ostream&) void
    }
    OpenGymDataContainer <|-- OpenGymDiscreteContainer
    OpenGymDataContainer <|-- OpenGymBoxContainer
    OpenGymDataContainer <|-- OpenGymTupleContainer
    OpenGymDataContainer <|-- OpenGymDictContainer
    
    class OpenGymDiscreteContainer {
        -m_value: uint32_t
        +SetValue(uint32_t value) bool
        +GetValue() uint32_t
    }
    
    class OpenGymBoxContainer {
        -m_data: std::vector~T~
        +AddValue(T value) bool
        +GetValue(uint32_t idx) T
        +SetData(std::vector~T~ data) bool
        +GetData() std::vector~T~
    }
    
    class OpenGymTupleContainer {
        -m_tuple: std::vector~Ptr~OpenGymDataContainer~~
        +Add(Ptr~OpenGymDataContainer~) bool
        +Get(uint32_t idx) Ptr~OpenGymDataContainer~
    }
    
    class OpenGymDictContainer {
        -m_dict: std::map~std::string, Ptr~OpenGymDataContainer~~
        +Add(std::string key, Ptr~OpenGymDataContainer~) bool
        +Get(std::string key) Ptr~OpenGymDataContainer~
    }
```

Sources: [model/container.h:22-339](), [model/container.cc:1-427]()

## Advanced Example: TCP RL Environment

The ns3-gym framework includes a more complex example of a custom environment for TCP congestion control using RL:

```mermaid
classDiagram
    class OpenGymEnv {
        +GetActionSpace() Ptr~OpenGymSpace~
        +GetObservationSpace() Ptr~OpenGymSpace~
        +GetGameOver() bool
        +GetObservation() Ptr~OpenGymDataContainer~
        +GetReward() float
        +GetExtraInfo() string
        +ExecuteActions(Ptr~OpenGymDataContainer~) bool
    }
    
    class TcpGymEnv {
        +SetNodeId(uint32_t id) void
        +SetSocketUuid(uint32_t id) void
        +GetTcpCongStateName(TcpSocketState::TcpCongState_t) std::string
        +GetTcpCAEventName(TcpSocketState::TcpCAEvent_t) std::string
    }
    
    class TcpEventGymEnv {
        +SetReward(float) void
        +SetPenalty(float) void
        +TxPktTrace(Ptr~const Packet~, const TcpHeader&, Ptr~const TcpSocketBase~) void
        +RxPktTrace(Ptr~const Packet~, const TcpHeader&, Ptr~const TcpSocketBase~) void
        +GetSsThresh(Ptr~const TcpSocketState~, uint32_t) uint32_t
        +IncreaseWindow(Ptr~TcpSocketState~, uint32_t) void
    }
    
    class TcpTimeStepGymEnv {
        +TcpTimeStepGymEnv(Time timeStep)
        +ScheduleNextStateRead() void
    }
    
    OpenGymEnv <|-- TcpGymEnv
    TcpGymEnv <|-- TcpEventGymEnv
    TcpGymEnv <|-- TcpTimeStepGymEnv
```

Sources: [examples/rl-tcp/tcp-rl-env.h:21-197](), [examples/rl-tcp/tcp-rl-env.cc:1-663]()

The TCP RL environment shows two approaches to environment design:

1. **Event-based** (`TcpEventGymEnv`): Interacts with the agent on specific TCP events (e.g., packet loss, acknowledgment)
2. **Time-based** (`TcpTimeStepGymEnv`): Interacts with the agent at fixed time intervals

This example demonstrates how to integrate with ns-3's TCP modules and collect network-specific observations like RTT, congestion window size, and throughput.

Sources: [examples/rl-tcp/tcp_base.py:1-138]()

## Best Practices for Custom Environments

When designing your custom environment, consider the following best practices:

1. **Observation Space Design**
   - Include only relevant information
   - Normalize values when possible
   - Consider the tradeoff between information completeness and dimensionality

2. **Action Space Design**
   - Choose an appropriate level of granularity
   - Consider the physical constraints of the system
   - Balance exploration and exploitation

3. **Reward Function Design**
   - Align with your optimization objective
   - Avoid sparse rewards when possible
   - Consider shaping rewards to guide learning

4. **Episode Termination**
   - Set appropriate episode lengths
   - Define clear failure conditions
   - Consider early termination for efficiency

## Conclusion

Creating custom environments in ns3-gym allows you to apply reinforcement learning techniques to a wide range of networking problems. By implementing the required interface methods and connecting your environment to the ns-3 simulation, you can create a testbed for training and evaluating RL agents in realistic network scenarios.

For examples of complete custom environments, refer to the multi-agent and RL-TCP examples provided with ns3-gym.

Sources: [examples/multi-agent/mygym.cc:1-223](), [examples/rl-tcp/tcp-rl-env.cc:1-663]()