<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 2 System Architecture · fetched 2026-11-13 -->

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

