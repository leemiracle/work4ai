<!-- source: DeepWiki mcp.deepwiki.com · repo tkn-tub/ns3-gym · page 4 TCP RL Environment · fetched 2026-11-13 -->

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

