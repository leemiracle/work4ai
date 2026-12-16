<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 6 Developer Guide · fetched 2026-11-13 -->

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

