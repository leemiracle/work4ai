<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 5 Additional Examples · fetched 2026-11-13 -->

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

