<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · extra page NDP and Other Protocols · fetched 2026-11-22 -->

# NDP and Other Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/sim/datacenter/htsim_eqds](sim/htsim-backend/sim/datacenter/htsim_eqds)
- [sim/htsim-backend/sim/datacenter/htsim_ndp](sim/htsim-backend/sim/datacenter/htsim_ndp)
- [sim/htsim-backend/sim/datacenter/htsim_uec](sim/htsim-backend/sim/datacenter/htsim_uec)
- [sim/htsim-backend/sim/datacenter/logsim-interface.h](sim/htsim-backend/sim/datacenter/logsim-interface.h)
- [sim/htsim-backend/sim/datacenter/main_ndp.cpp](sim/htsim-backend/sim/datacenter/main_ndp.cpp)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo)
- [sim/htsim-backend/sim/ndp.cpp](sim/htsim-backend/sim/ndp.cpp)
- [sim/htsim-backend/sim/tests/htsim_bidir_ndp](sim/htsim-backend/sim/tests/htsim_bidir_ndp)
- [sim/htsim-backend/sim/tests/htsim_bidir_swift](sim/htsim-backend/sim/tests/htsim_bidir_swift)
- [sim/htsim-backend/sim/tests/htsim_dumbell_hpcc](sim/htsim-backend/sim/tests/htsim_dumbell_hpcc)
- [sim/htsim-backend/sim/tests/htsim_dumbell_ndp](sim/htsim-backend/sim/tests/htsim_dumbell_ndp)
- [sim/htsim-backend/sim/tests/htsim_dumbell_ndptunnel](sim/htsim-backend/sim/tests/htsim_dumbell_ndptunnel)
- [sim/htsim-backend/sim/tests/htsim_dumbell_roce](sim/htsim-backend/sim/tests/htsim_dumbell_roce)
- [sim/htsim-backend/sim/tests/htsim_dumbell_strack](sim/htsim-backend/sim/tests/htsim_dumbell_strack)
- [sim/htsim-backend/sim/uec.h](sim/htsim-backend/sim/uec.h)

</details>



This document covers the implementation of NDP (New Datacenter Protocol) and other transport protocols supported by the HTSim packet-level simulator backend. For information about the UEC protocol specifically, see [UEC Protocol Implementation](#6.2.1). For broader HTSim backend documentation, see [HTSim Backend](#6.2).

## Protocol Ecosystem Overview

HTSim supports multiple transport protocols through a unified simulation framework. The protocols are managed through the `LogSimInterface` class which coordinates between different protocol implementations and the simulation engine.

```mermaid
graph TB
    LogSimInterface["LogSimInterface<br/>Protocol Coordinator"]
    
    subgraph "Supported Protocols"
        NDP["NDP_PROTOCOL<br/>New Datacenter Protocol"]
        UEC["UEC_PROTOCOL<br/>Ultra-low Latency"]
        SWIFT["SWIFT_PROTOCOL<br/>Swift Transport"]
        EQDS["EQDS_PROTOCOL<br/>Earliest Queue Departure First"]
        SENDER["SENDER_PROTOCOL<br/>Generic Sender"]
        UEC_DROP["UEC_DROP_PROTOCOL<br/>UEC with Dropping"]
    end
    
    subgraph "Implementation Classes"
        NdpSrc["NdpSrc<br/>NDP Source"]
        NdpSink["NdpSink<br/>NDP Sink"]
        UecSrc["UecSrc<br/>UEC Source"]
        UecSink["UecSink<br/>UEC Sink"]
    end
    
    LogSimInterface --> NDP
    LogSimInterface --> UEC
    LogSimInterface --> SWIFT
    LogSimInterface --> EQDS
    LogSimInterface --> SENDER
    LogSimInterface --> UEC_DROP
    
    NDP --> NdpSrc
    NDP --> NdpSink
    UEC --> UecSrc
    UEC --> UecSink
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:26-33]()

## NDP Protocol Implementation

NDP (New Datacenter Protocol) is a pull-based transport protocol designed for datacenter environments. The implementation consists of source and sink components that work together to provide reliable, efficient data transfer with congestion control.

### Core NDP Classes

```mermaid
graph TB
    subgraph "NDP Core Components"
        NdpSrc["NdpSrc<br/>PacketSink, EventSource, TriggerTarget"]
        NdpSink["NdpSink<br/>PacketSink, DataReceiver"]
        NdpRtxTimerScanner["NdpRtxTimerScanner<br/>Retransmission Timer"]
    end
    
    subgraph "Packet Types"
        NdpPacket["NdpPacket<br/>Data Packet"]
        NdpAck["NdpAck<br/>Acknowledgment"]
        NdpNack["NdpNack<br/>Negative Ack"]
        NdpPull["NdpPull<br/>Pull Request"]
        NdpRTS["NdpRTS<br/>Request to Send"]
    end
    
    subgraph "Support Components"
        NdpLogger["NdpLogger<br/>Event Logging"]
        TrafficLogger["TrafficLogger<br/>Traffic Analysis"]
        Route["Route<br/>Path Management"]
    end
    
    NdpSrc --> NdpPacket
    NdpSrc --> NdpRTS
    NdpSink --> NdpAck
    NdpSink --> NdpNack
    NdpSink --> NdpPull
    
    NdpSrc --> NdpLogger
    NdpSrc --> TrafficLogger
    NdpSrc --> Route
    NdpSink --> Route
```

Sources: [sim/htsim-backend/sim/ndp.cpp:57-112](), [sim/htsim-backend/sim/ndp.cpp:501-551]()

### NDP Flow Control Mechanism

NDP uses a pull-based flow control system where the receiver explicitly requests data from the sender. This helps prevent buffer overflow and provides better congestion control.

```mermaid
sequenceDiagram
    participant Sender as "NdpSrc"
    participant Network as "Network Path"
    participant Receiver as "NdpSink"
    
    Note over Sender,Receiver: Initial Window Setup
    Sender->>Network: NdpPacket (initial window)
    Network->>Receiver: NdpPacket
    
    Note over Sender,Receiver: Pull-based Flow Control
    Receiver->>Network: NdpPull (request more data)
    Network->>Sender: NdpPull
    Sender->>Network: NdpPacket (respond to pull)
    Network->>Receiver: NdpPacket
    
    Note over Sender,Receiver: Acknowledgment
    Receiver->>Network: NdpAck (with pull bit)
    Network->>Sender: NdpAck
    
    Note over Sender,Receiver: Congestion Handling
    Network-->>Sender: NdpPacket (return-to-sender)
    Note over Sender: Queue for retransmission
```

Sources: [sim/htsim-backend/sim/ndp.cpp:586-711](), [sim/htsim-backend/sim/ndp.cpp:745-784]()

### Route Selection Strategies

NDP supports multiple routing strategies for path selection and load balancing:

```mermaid
graph LR
    subgraph "Route Strategies"
        SINGLE["SINGLE_PATH<br/>Fixed single path"]
        SCATTER_RANDOM["SCATTER_RANDOM<br/>Random path selection"]
        SCATTER_PERMUTE["SCATTER_PERMUTE<br/>Permuted path cycling"]
        SCATTER_ECMP["SCATTER_ECMP<br/>ECMP load balancing"]
        PULL_BASED["PULL_BASED<br/>Adaptive path selection"]
        ECMP_FIB["ECMP_FIB<br/>Switch-based ECMP"]
        REACTIVE_ECN["REACTIVE_ECN<br/>ECN-reactive routing"]
    end
    
    subgraph "Path Management"
        choose_route["choose_route()<br/>Path selection logic"]
        permute_paths["permute_paths()<br/>Path randomization"]
        count_feedback["count_feedback()<br/>Path quality tracking"]
    end
    
    SINGLE --> choose_route
    SCATTER_RANDOM --> choose_route
    SCATTER_PERMUTE --> choose_route
    SCATTER_ECMP --> choose_route
    PULL_BASED --> choose_route
    ECMP_FIB --> choose_route
    REACTIVE_ECN --> choose_route
    
    choose_route --> permute_paths
    choose_route --> count_feedback
```

Sources: [sim/htsim-backend/sim/ndp.cpp:786-843](), [sim/htsim-backend/sim/ndp.cpp:367-422]()

## Other Supported Protocols

### SWIFT Protocol
SWIFT is a low-latency transport protocol optimized for short flows in datacenter environments. It uses different congestion control mechanisms compared to NDP.

### EQDS Protocol  
EQDS (Earliest Queue Departure First) implements a scheduling-based approach to packet transmission, prioritizing packets based on their expected departure times from network queues.

### Protocol Selection and Configuration

The protocol selection is handled through the `LogSimInterface` class:

```mermaid
graph TB
    subgraph "Protocol Configuration"
        LogSimInterface["LogSimInterface"]
        set_protocol["set_protocol(ProtocolName)"]
        get_protocol["get_protocol()"]
    end
    
    subgraph "Protocol-Specific Settings"
        NDP_Config["NDP Configuration<br/>• Pull window size<br/>• Path entropy<br/>• RTX timeouts"]
        UEC_Config["UEC Configuration<br/>• Congestion window<br/>• ECN thresholds<br/>• Fast recovery"]
        SWIFT_Config["SWIFT Configuration<br/>• Priority queues<br/>• Deadline scheduling"]
    end
    
    LogSimInterface --> set_protocol
    LogSimInterface --> get_protocol
    
    set_protocol --> NDP_Config
    set_protocol --> UEC_Config
    set_protocol --> SWIFT_Config
```

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:67-68]()

## Integration with HTSim

### Main NDP Simulation Setup

The NDP protocol integrates with HTSim through the main simulation loop defined in `main_ndp.cpp`:

```mermaid
graph TB
    subgraph "Simulation Setup"
        main["main(argc, argv)"]
        parse_args["Argument Parsing<br/>• Topology parameters<br/>• Protocol settings<br/>• Route strategies"]
        create_topology["FatTreeTopology Creation"]
        setup_connections["Connection Matrix Setup"]
    end
    
    subgraph "Protocol Instantiation"
        create_sources["NdpSrc Creation"]
        create_sinks["NdpSink Creation"]
        setup_routes["Route Configuration"]
        register_scanner["NdpRtxTimerScanner Registration"]
    end
    
    subgraph "Simulation Execution"
        event_loop["Event Loop<br/>eventlist.doNextEvent()"]
        flow_completion["Flow Completion Tracking"]
        statistics["Statistics Collection"]
    end
    
    main --> parse_args
    parse_args --> create_topology
    create_topology --> setup_connections
    setup_connections --> create_sources
    create_sources --> create_sinks
    create_sinks --> setup_routes
    setup_routes --> register_scanner
    register_scanner --> event_loop
    event_loop --> flow_completion
    flow_completion --> statistics
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:76-817]()

### GOAL File Integration

When using GOAL files for workload specification, NDP integrates through the ATLAHS API:

```mermaid
graph LR
    subgraph "GOAL Integration"
        goal_file["GOAL File Input"]
        AtlahsHtsimApi["AtlahsHtsimApi"]
        LogSimInterface_goal["LogSimInterface"]
        protocol_setup["Protocol Setup<br/>NDP_PROTOCOL"]
    end
    
    subgraph "Simulation Execution"
        start_lgs["start_lgs()"]
        event_processing["Event Processing"]
        flow_completion_api["Flow Completion<br/>via ATLAHS API"]
    end
    
    goal_file --> AtlahsHtsimApi
    AtlahsHtsimApi --> LogSimInterface_goal
    LogSimInterface_goal --> protocol_setup
    protocol_setup --> start_lgs
    start_lgs --> event_processing
    event_processing --> flow_completion_api
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:558-590]()

## Configuration Examples

### Basic NDP Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `cwnd` | 50 packets | Initial congestion window |
| `_min_rto` | 50ms | Minimum retransmission timeout |
| `_path_entropy_size` | Variable | Number of paths for load balancing |
| `route_strategy` | NOT_SET | Routing strategy selection |

### Route Strategy Configuration

```cpp
// Example route strategy settings from main_ndp.cpp
NdpSrc::setRouteStrategy(route_strategy);
NdpSink::setRouteStrategy(route_strategy);
NdpSrc::setPathEntropySize(path_entropy_size);
```

Sources: [sim/htsim-backend/sim/datacenter/main_ndp.cpp:454-457]()

The protocol implementations provide a flexible foundation for experimenting with different transport protocols in datacenter environments, with NDP serving as the primary pull-based protocol and other protocols offering alternative approaches to congestion control and flow management.

---

