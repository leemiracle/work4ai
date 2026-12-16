<!-- source: DeepWiki mcp.deepwiki.com · repo spcl/atlahs · extra page UEC Protocol Implementation · fetched 2026-11-22 -->

# UEC Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sim/htsim-backend/sim/compositequeue.cpp](sim/htsim-backend/sim/compositequeue.cpp)
- [sim/htsim-backend/sim/datacenter/logsim-interface.h](sim/htsim-backend/sim/datacenter/logsim-interface.h)
- [sim/htsim-backend/sim/datacenter/main_ndp.cpp](sim/htsim-backend/sim/datacenter/main_ndp.cpp)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_1os.topo)
- [sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo](sim/htsim-backend/sim/datacenter/topologies/leaf_spine_64_4os.topo)
- [sim/htsim-backend/sim/ndp.cpp](sim/htsim-backend/sim/ndp.cpp)
- [sim/htsim-backend/sim/network.h](sim/htsim-backend/sim/network.h)
- [sim/htsim-backend/sim/uec.cpp](sim/htsim-backend/sim/uec.cpp)
- [sim/htsim-backend/sim/uec.h](sim/htsim-backend/sim/uec.h)
- [sim/htsim-backend/sim/uecpacket.h](sim/htsim-backend/sim/uecpacket.h)

</details>



This document covers the UEC (Unspecified Enhanced Congestion) protocol implementation within the HTSim packet-level simulator. UEC is a reliable transport protocol designed for datacenter networks, featuring congestion control mechanisms optimized for high-bandwidth, low-latency communication.

For information about other transport protocols in HTSim, see [NDP and Other Protocols](#6.2.2). For broader simulation backend architecture, see [HTSim Backend](#6.2).

## Architecture Overview

The UEC protocol implementation consists of three primary components working together to provide reliable data transport with advanced congestion control:

**UEC Protocol Architecture**
```mermaid
graph TB
    subgraph "UEC Source (UecSrc)"
        SRC_CWND["Congestion Window<br/>_cwnd"]
        SRC_SENT["Sent Packets<br/>_sent_packets"]
        SRC_RTX["Retransmission<br/>_rtx_pending"]
        SRC_CC["Congestion Control<br/>adjust_window()"]
    end
    
    subgraph "UEC Sink (UecSink)"
        SINK_ACK["ACK Generation<br/>send_ack()"]
        SINK_NACK["NACK Generation<br/>send_nack()"]
        SINK_CUMACK["Cumulative ACK<br/>_cumulative_ack"]
    end
    
    subgraph "Packet Types"
        UEC_PKT["UecPacket<br/>Data packets"]
        UEC_ACK["UecAck<br/>Acknowledgments"]
        UEC_NACK["UecNack<br/>Negative ACKs"]
    end
    
    subgraph "Queue Management"
        COMP_QUEUE["CompositeQueue<br/>ECN marking"]
        TRIM["Packet Trimming<br/>strip_payload()"]
    end
    
    SRC_CWND --> UEC_PKT
    UEC_PKT --> COMP_QUEUE
    COMP_QUEUE --> SINK_ACK
    COMP_QUEUE --> SINK_NACK
    SINK_ACK --> UEC_ACK
    SINK_NACK --> UEC_NACK
    UEC_ACK --> SRC_CC
    UEC_NACK --> SRC_RTX
    TRIM --> UEC_NACK
```

Sources: [sim/htsim-backend/sim/uec.h:41-499](), [sim/htsim-backend/sim/uec.cpp:62-143](), [sim/htsim-backend/sim/uecpacket.h:13-210]()

## Core Classes and Components

### UecSrc Class

The `UecSrc` class implements the sender-side logic, inheriting from both `PacketSink` and `EventSource` to handle incoming packets and generate transmission events.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Congestion Window | Controls transmission rate | `adjust_window()`, `check_limits_cwnd()` |
| Sent Packets Tracking | Maintains packet state | `mark_received()`, `get_sent_packet_idx()` |
| Retransmission | Handles packet loss | `retransmit_packet()`, `resend_packet()` |
| Route Selection | Path diversity | `choose_route()`, `next_route()` |

**UEC Source State Management**
```mermaid
stateDiagram-v2
    [*] --> Idle
    Idle --> Sending : startflow()
    Sending --> Waiting : send_packets()
    Waiting --> Processing : receivePacket()
    Processing --> Sending : processAck()
    Processing --> Retransmitting : processNack()
    Retransmitting --> Sending : resend_packet()
    Sending --> [*] : Flow Complete
```

Sources: [sim/htsim-backend/sim/uec.h:41-499](), [sim/htsim-backend/sim/uec.cpp:147-149](), [sim/htsim-backend/sim/uec.cpp:688-738]()

### UecSink Class

The `UecSink` class handles packet reception and generates appropriate feedback packets.

| Function | Implementation | Line Reference |
|----------|----------------|----------------|
| Packet Reception | `receivePacket()` | [sim/htsim-backend/sim/uec.cpp:953-1038]() |
| ACK Generation | `send_ack()` | [sim/htsim-backend/sim/uec.cpp:1040-1077]() |
| NACK Generation | `send_nack()` | [sim/htsim-backend/sim/uec.cpp:914-935]() |
| Duplicate Detection | `already_received()` | [sim/htsim-backend/sim/uec.cpp:937-951]() |

Sources: [sim/htsim-backend/sim/uec.h:501-551](), [sim/htsim-backend/sim/uec.cpp:910-1144]()

## Packet Flow and Processing

**UEC Packet Flow Diagram**
```mermaid
sequenceDiagram
    participant S as "UecSrc"
    participant Q as "CompositeQueue"
    participant R as "UecSink"
    
    Note over S: "Flow Start"
    S->>S: startflow()
    S->>S: send_packets()
    
    loop "For each packet in cwnd"
        S->>Q: UecPacket::newpkt()
        Note over Q: "Queue processing"
        alt "Queue not full"
            Q->>R: Forward packet
        else "Queue full"
            Q->>Q: strip_payload()
            Q->>R: Send header only
        end
    end
    
    alt "Packet received successfully"
        R->>S: UecAck
        S->>S: processAck()
        S->>S: adjust_window()
    else "Packet trimmed"
        R->>S: UecNack
        S->>S: processNack()
        S->>S: resend_packet()
    end
```

Sources: [sim/htsim-backend/sim/uec.cpp:688-738](), [sim/htsim-backend/sim/uec.cpp:422-522](), [sim/htsim-backend/sim/compositequeue.cpp:142-287]()

## Congestion Control Mechanisms

UEC supports multiple congestion control algorithms configured via the `algorithm_type` static parameter:

### Algorithm Types

| Algorithm | Behavior | Implementation |
|-----------|----------|----------------|
| `"standard_trimming"` | Default UEC behavior | Custom congestion control |
| `"mprdma"` | RDMA-style | Halve window on congestion |
| `"min_cc"` | Minimal control | Fixed 1 MSS window |
| `"no_cc"` | No congestion control | Fixed BDP window |
| `"swift_like"` | Swift-inspired | RTT-based control |

**Congestion Control Implementation**
```mermaid
graph TD
    RECV_ACK["receivePacket()<br/>ACK received"]
    CHECK_ECN["Check ECN marking<br/>pkt.flags() & ECN_ECHO"]
    MEASURE_RTT["Calculate RTT<br/>now_time - ts"]
    
    ADJUST["adjust_window()<br/>ts, ecn, rtt"]
    
    ALG_CHECK["algorithm_type"]
    MPRDMA["MPRDMA:<br/>halve on ECN"]
    SWIFT["Swift-like:<br/>RTT comparison"]
    STANDARD["Standard:<br/>check_limits_cwnd()"]
    
    SEND_MORE["send_packets()"]
    
    RECV_ACK --> CHECK_ECN
    CHECK_ECN --> MEASURE_RTT
    MEASURE_RTT --> ADJUST
    ADJUST --> ALG_CHECK
    ALG_CHECK --> MPRDMA
    ALG_CHECK --> SWIFT
    ALG_CHECK --> STANDARD
    MPRDMA --> SEND_MORE
    SWIFT --> SEND_MORE
    STANDARD --> SEND_MORE
```

Sources: [sim/htsim-backend/sim/uec.cpp:584-622](), [sim/htsim-backend/sim/uec.cpp:276-312](), [sim/htsim-backend/sim/uec.cpp:264-273]()

### Key Parameters

The UEC implementation includes numerous static configuration parameters:

| Parameter Category | Key Variables | Purpose |
|-------------------|---------------|---------|
| Window Control | `starting_cwnd`, `target_rtt_percentage_over_base` | Initial and target window sizing |
| Timing | `precision_ts`, `reaction_delay` | Timestamp precision and reaction timing |
| ECN Handling | `exp_avg_ecn_value`, `use_exp_avg_ecn` | ECN averaging and processing |
| Path Selection | `_route_strategy`, `simple_numb_paths` | Routing strategy configuration |

Sources: [sim/htsim-backend/sim/uec.h:266-340](), [sim/htsim-backend/sim/uec.cpp:16-58]()

## Route Strategy Support

UEC integrates with HTSim's routing infrastructure to support multiple path selection strategies:

**Route Strategy Implementation**
```mermaid
graph LR
    subgraph "Route Strategies"
        SINGLE["SINGLE_PATH"]
        ECMP["ECMP_FIB"]
        SCATTER["SCATTER_PERMUTE"]
        REACTIVE["REACTIVE_ECN"]
    end
    
    subgraph "Path Selection"
        CHOOSE["choose_route()"]
        NEXT["next_route()"]
        SET_PATHS["set_paths()"]
    end
    
    subgraph "Packet Routing"
        PKT_PATH["p->set_pathid()"]
        PATH_IDS["_path_ids[]"]
    end
    
    SINGLE --> CHOOSE
    ECMP --> CHOOSE
    SCATTER --> CHOOSE
    REACTIVE --> NEXT
    
    CHOOSE --> PKT_PATH
    NEXT --> PKT_PATH
    SET_PATHS --> PATH_IDS
    PATH_IDS --> PKT_PATH
```

Sources: [sim/htsim-backend/sim/uec.cpp:314-408](), [sim/htsim-backend/sim/uec.cpp:410-420](), [sim/htsim-backend/sim/uec.cpp:740-832]()

## Integration with Composite Queues

UEC packets are processed through `CompositeQueue` instances that provide ECN marking and packet trimming capabilities:

| Queue Feature | Implementation | UEC Impact |
|---------------|----------------|------------|
| ECN Marking | `decide_ECN()` in CompositeQueue | Triggers congestion response |
| Packet Trimming | `strip_payload()` when queue full | Causes NACK generation |
| Priority Queuing | High/low priority separation | ACKs get high priority |

Sources: [sim/htsim-backend/sim/compositequeue.cpp:67-83](), [sim/htsim-backend/sim/compositequeue.cpp:172-214](), [sim/htsim-backend/sim/uecpacket.h:84-90]()

## Configuration and Usage

UEC flows are typically configured through the ATLAHS interface with parameters controlling congestion control behavior, routing strategy, and performance characteristics. The protocol integrates with the broader HTSim simulation framework to provide realistic datacenter transport simulation.

Sources: [sim/htsim-backend/sim/datacenter/logsim-interface.h:26-33](), [sim/htsim-backend/sim/datacenter/main_ndp.cpp:558-588]()

---

