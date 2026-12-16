<!-- source: DeepWiki mcp.deepwiki.com · repo inet-framework/inet · extra page SCTP and Other Transport Protocols · fetched 2026-11-22 -->

# SCTP and Other Transport Protocols

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [__TODO](__TODO)
- [doc/src/__TODO](doc/src/__TODO)
- [src/__TODO](src/__TODO)
- [src/inet/applications/netperfmeter/NetPerfMeter.cc](src/inet/applications/netperfmeter/NetPerfMeter.cc)
- [src/inet/applications/netperfmeter/NetPerfMeter.h](src/inet/applications/netperfmeter/NetPerfMeter.h)
- [src/inet/applications/netperfmeter/NetPerfMeter.msg](src/inet/applications/netperfmeter/NetPerfMeter.msg)
- [src/inet/applications/netperfmeter/NetPerfMeter.ned](src/inet/applications/netperfmeter/NetPerfMeter.ned)
- [src/inet/applications/netperfmeter/__TODO](src/inet/applications/netperfmeter/__TODO)
- [src/inet/applications/tcpapp/TcpGenericServerApp.cc](src/inet/applications/tcpapp/TcpGenericServerApp.cc)
- [src/inet/common/packet/__TODO](src/inet/common/packet/__TODO)
- [src/inet/linklayer/ethernet/__TODO](src/inet/linklayer/ethernet/__TODO)
- [src/inet/linklayer/ieee80211/__TODO](src/inet/linklayer/ieee80211/__TODO)
- [src/inet/mobility/__TODO](src/inet/mobility/__TODO)
- [src/inet/networklayer/__TODO](src/inet/networklayer/__TODO)
- [src/inet/networklayer/mpls/__TODO](src/inet/networklayer/mpls/__TODO)
- [src/inet/networklayer/nexthop/NextHopNetworkLayer.ned](src/inet/networklayer/nexthop/NextHopNetworkLayer.ned)
- [src/inet/node/internetcloud/InternetCloud.ned](src/inet/node/internetcloud/InternetCloud.ned)
- [src/inet/physicallayer/__TODO](src/inet/physicallayer/__TODO)
- [src/inet/physicallayer/wireless/ieee80211/__TODO](src/inet/physicallayer/wireless/ieee80211/__TODO)
- [src/inet/queueing/__TODO](src/inet/queueing/__TODO)
- [src/inet/routing/ospfv2/__TODO](src/inet/routing/ospfv2/__TODO)
- [src/inet/transportlayer/__TODO](src/inet/transportlayer/__TODO)
- [src/inet/transportlayer/sctp/__TODO](src/inet/transportlayer/sctp/__TODO)
- [src/inet/visualizer/__TODO](src/inet/visualizer/__TODO)

</details>



## Purpose and Scope

This document describes the Stream Control Transmission Protocol (SCTP) implementation in INET, including its unique features, socket abstraction, and usage patterns. SCTP is a connection-oriented transport protocol that provides message-oriented delivery with optional ordering and reliability guarantees, along with multi-streaming and multi-homing capabilities.

For basic UDP implementation details, see [UDP Implementation](#2.3.1). For TCP implementation and congestion control, see [TCP Implementation](#2.3.2).

## SCTP Overview and Key Characteristics

SCTP differs from TCP and UDP in several fundamental ways:

| Feature | TCP | UDP | SCTP |
|---------|-----|-----|------|
| Connection-oriented | Yes | No | Yes |
| Message boundaries | No | Yes | Yes |
| Ordered delivery | Always | N/A | Optional |
| Reliable delivery | Always | Never | Optional |
| Multi-streaming | No | N/A | Yes |
| Multi-homing | No | No | Yes |
| Congestion control | Yes | No | Yes |

SCTP provides a message-oriented service over a connection-oriented protocol, combining advantages of both TCP and UDP while adding stream multiplexing and partial reliability features.

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:135-146](), [src/inet/applications/netperfmeter/NetPerfMeter.ned:62]()

## SctpSocket Class and Connection Management

```mermaid
graph TB
    App["Application<br/>(NetPerfMeter)"]
    SctpSocket["SctpSocket<br/>Socket abstraction"]
    SctpModule["SCTP Module<br/>Protocol implementation"]
    
    App -->|"setInboundStreams()<br/>setOutboundStreams()<br/>bind()<br/>listen()/connectx()"| SctpSocket
    SctpSocket -->|"SctpCommand messages"| SctpModule
    SctpModule -->|"Indications<br/>(SCTP_I_*)"| SctpSocket
    SctpSocket -->|"Process callbacks"| App
    
    subgraph "Socket State Management"
        direction LR
        CLOSED["CLOSED"]
        LISTENING["LISTENING"]
        ESTABLISHED["ESTABLISHED"]
        
        CLOSED -->|"listen()"| LISTENING
        CLOSED -->|"connectx()"| ESTABLISHED
        LISTENING -->|"SCTP_I_AVAILABLE"| ESTABLISHED
    end
```

**SctpSocket API Methods**

The `SctpSocket` class provides the primary interface for SCTP communication:

| Method | Purpose |
|--------|---------|
| `setInboundStreams(n)` | Configure maximum inbound streams |
| `setOutboundStreams(n)` | Configure requested outbound streams |
| `bind(port)` | Bind socket to local port |
| `listen(fork)` | Start listening for connections |
| `connectx(addressList, port)` | Connect to remote endpoint (multi-homing) |
| `send(msg, sid)` | Send message on specified stream |
| `close()` | Close connection gracefully |
| `abort()` | Abort connection immediately |

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:708-717](), [src/inet/transportlayer/contract/sctp/SctpSocket.h]()

## Multi-Streaming Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["NetPerfMeter Application"]
    end
    
    subgraph "SCTP Association"
        S0["Stream 0<br/>SenderStatistics"]
        S1["Stream 1<br/>SenderStatistics"]
        S2["Stream 2<br/>SenderStatistics"]
        SN["Stream N<br/>SenderStatistics"]
        
        R0["Stream 0<br/>ReceiverStatistics"]
        R1["Stream 1<br/>ReceiverStatistics"]
        R2["Stream 2<br/>ReceiverStatistics"]
        RN["Stream N<br/>ReceiverStatistics"]
    end
    
    subgraph "Stream Configuration"
        REQ["RequestedOutboundStreams<br/>par('outboundStreams')"]
        MAX["MaxInboundStreams<br/>par('maxInboundStreams')"]
        ACT_OUT["ActualOutboundStreams<br/>min(requested, peer_max)"]
        ACT_IN["ActualInboundStreams<br/>min(max, peer_requested)"]
    end
    
    App -->|"Configure"| REQ
    App -->|"Configure"| MAX
    REQ -->|"Negotiated"| ACT_OUT
    MAX -->|"Negotiated"| ACT_IN
    ACT_OUT -.->|"Creates"| S0
    ACT_OUT -.->|"Creates"| S1
    ACT_OUT -.->|"Creates"| SN
    ACT_IN -.->|"Creates"| R0
    ACT_IN -.->|"Creates"| R1
    ACT_IN -.->|"Creates"| RN
```

**Stream Negotiation Process**

During connection establishment, SCTP performs stream count negotiation:

1. **Local Configuration**: Application specifies `outboundStreams` (requested) and `maxInboundStreams` (maximum acceptable)
2. **INIT Exchange**: Values sent in SCTP INIT and INIT-ACK chunks
3. **Negotiation**: `ActualOutboundStreams = min(requested, peer_maxInbound)` and `ActualInboundStreams = min(maxInbound, peer_requested)`
4. **Statistics Initialization**: Per-stream sender and receiver statistics structures created

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:148-163](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:425-440](), [src/inet/applications/netperfmeter/NetPerfMeter.h:99-102]()

## SCTP-Specific Features

### Unordered and Unreliable Delivery

SCTP supports message-level control over ordering and reliability through flags on individual messages:

```mermaid
graph LR
    subgraph "Message Properties"
        MSG["Message"]
        UNORDERED["Unordered Flag<br/>uniform(0,1) < unordered"]
        UNRELIABLE["Unreliable Flag<br/>uniform(0,1) < unreliable"]
    end
    
    subgraph "Configuration"
        UN_PARAM["unordered parameter<br/>[0.0, 1.0]"]
        UR_PARAM["unreliable parameter<br/>[0.0, 1.0]"]
    end
    
    UN_PARAM -->|"Probability"| UNORDERED
    UR_PARAM -->|"Probability"| UNRELIABLE
    
    MSG --> UNORDERED
    MSG --> UNRELIABLE
    
    UNORDERED -->|"If set"| BYPASS["Bypass<br/>stream ordering"]
    UNRELIABLE -->|"If set"| LIMITED["Limited<br/>retransmissions"]
```

**Unordered Mode** (`unordered` parameter, range [0.0, 1.0]):
- Each message is randomly marked unordered with probability = `unordered`
- Unordered messages bypass per-stream ordering requirements
- Receiver may deliver messages in any order
- Useful for time-sensitive data where old data becomes stale

**Unreliable Mode** (`unreliable` parameter, range [0.0, 1.0]):
- Each message is randomly marked unreliable with probability = `unreliable`
- Unreliable messages use Partial Reliability (PR-SCTP)
- Limited retransmissions; may be dropped if not acknowledged quickly
- Useful for real-time applications where timely delivery matters more than guaranteed delivery

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:164-171](), [src/inet/applications/netperfmeter/NetPerfMeter.ned:71-72]()

### Multi-homing Support

SCTP supports multi-homing, where an association can span multiple network interfaces with different IP addresses:

```mermaid
graph TB
    subgraph "Local Host"
        App["Application"]
        SCTP["SCTP Module"]
        IF1["Interface 1<br/>IP: 10.0.0.1"]
        IF2["Interface 2<br/>IP: 192.168.0.1"]
    end
    
    subgraph "Remote Host"
        IF3["Interface 3<br/>IP: 10.0.1.1"]
        IF4["Interface 4<br/>IP: 192.168.1.1"]
        RemoteSCTP["SCTP Module"]
    end
    
    App -->|"connectx(addressList)"| SCTP
    SCTP -->|"Primary Path"| PrimaryPath["Primary Path:<br/>par('primaryPath')"]
    
    SCTP -.->|"Address List"| IF1
    SCTP -.->|"Address List"| IF2
    IF1 -->|"Primary"| IF3
    IF2 -.->|"Backup"| IF4
    IF1 -.->|"Backup"| IF4
    IF2 -.->|"Backup"| IF3
```

**Multi-homing Configuration**:
- `connectx(addressList, port)` method accepts multiple remote addresses
- `primaryPath` parameter specifies preferred network path
- SCTP automatically performs path monitoring and failover
- Backup paths used when primary path fails

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:551-557](), [src/inet/applications/netperfmeter/NetPerfMeter.ned:63]()

## Queue Management and Flow Control

```mermaid
graph TB
    subgraph "Application"
        APP["NetPerfMeter"]
        SendAllowed["SendingAllowed flag"]
    end
    
    subgraph "SCTP Send Queue"
        QUEUE["Send Queue<br/>queueSize bytes"]
        QSize["QueueSize<br/>par('queueSize')"]
        Available["Bytes Available"]
    end
    
    subgraph "Queue States"
        NORMAL["Normal<br/>Queue < threshold"]
        FULL["Full<br/>Queue ≥ queueSize"]
        ABATED["Abated<br/>Queue < threshold"]
    end
    
    APP -->|"transmitFrame()"| QUEUE
    QSize -.->|"Configures"| QUEUE
    
    QUEUE -->|"Fill"| FULL
    FULL -->|"SCTP_I_SENDQUEUE_FULL"| SendAllowed
    SendAllowed -->|"Set false"| APP
    
    FULL -->|"Drain"| ABATED
    ABATED -->|"SCTP_I_SENDQUEUE_ABATED<br/>bytesAvailable"| SendAllowed
    SendAllowed -->|"Set true"| APP
    Available -->|"Send more data"| QUEUE
```

**Queue Management Protocol**:

1. **Queue Size Configuration**: Application specifies `queueSize` parameter (default 1MB)
2. **Normal Operation**: Application sends data freely while `SendingAllowed == true`
3. **Queue Full**: SCTP sends `SCTP_I_SENDQUEUE_FULL` indication when queue fills
4. **Throttling**: Application stops sending, sets `SendingAllowed = false`
5. **Queue Abated**: SCTP sends `SCTP_I_SENDQUEUE_ABATED` with `bytesAvailable` field
6. **Resume Sending**: Application resumes, fills queue up to `bytesAvailable` bytes

This mechanism prevents unbounded memory usage and provides application-level flow control on top of SCTP's transport-level flow control.

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:443-457](), [src/inet/applications/netperfmeter/NetPerfMeter.ned:54]()

## SCTP Message Types and Indications

```mermaid
graph TB
    subgraph "Application Layer"
        APP["NetPerfMeter<br/>handleMessage()"]
    end
    
    subgraph "Data Transfer Messages"
        DATA_NOTIF["SCTP_I_DATA_NOTIFICATION<br/>Data available"]
        DATA["SCTP_I_DATA<br/>Actual data delivery"]
        SEND_REQ["SCTP_C_RECEIVE<br/>Request data"]
    end
    
    subgraph "Connection Messages"
        AVAILABLE["SCTP_I_AVAILABLE<br/>New connection"]
        ACCEPT["SCTP_C_ACCEPT_SOCKET_ID<br/>Accept connection"]
        ESTABLISHED["SCTP_I_ESTABLISHED<br/>Connection ready"]
    end
    
    subgraph "Flow Control Messages"
        QUEUE_FULL["SCTP_I_SENDQUEUE_FULL<br/>Stop sending"]
        QUEUE_ABATED["SCTP_I_SENDQUEUE_ABATED<br/>Resume sending"]
    end
    
    subgraph "Error Messages"
        PEER_CLOSED["SCTP_I_PEER_CLOSED"]
        CLOSED["SCTP_I_CLOSED"]
        REFUSED["SCTP_I_CONNECTION_REFUSED"]
        RESET["SCTP_I_CONNECTION_RESET"]
        TIMEOUT["SCTP_I_TIMED_OUT"]
        ABORT["SCTP_I_ABORT"]
        CONN_LOST["SCTP_I_CONN_LOST"]
        SHUTDOWN["SCTP_I_SHUTDOWN_RECEIVED"]
    end
    
    DATA_NOTIF -->|"1. Indication"| APP
    APP -->|"2. Request"| SEND_REQ
    SEND_REQ -->|"3. Response"| DATA
    DATA -->|"4. Process"| APP
    
    AVAILABLE --> APP
    APP --> ACCEPT
    ACCEPT --> ESTABLISHED
    ESTABLISHED --> APP
    
    QUEUE_FULL --> APP
    QUEUE_ABATED --> APP
    
    PEER_CLOSED --> APP
    CLOSED --> APP
    REFUSED --> APP
    RESET --> APP
    TIMEOUT --> APP
    ABORT --> APP
    CONN_LOST --> APP
    SHUTDOWN --> APP
```

**Key Message Types**:

| Message Type | Direction | Purpose |
|--------------|-----------|---------|
| `SCTP_I_DATA_NOTIFICATION` | SCTP → App | Data available for stream `sid`, `numMsgs` messages |
| `SCTP_C_RECEIVE` | App → SCTP | Request to receive data from stream `sid` |
| `SCTP_I_DATA` | SCTP → App | Actual data delivery |
| `SCTP_I_AVAILABLE` | SCTP → App | New incoming connection available |
| `SCTP_C_ACCEPT_SOCKET_ID` | App → SCTP | Accept incoming connection |
| `SCTP_I_ESTABLISHED` | SCTP → App | Connection established, includes negotiated stream counts |
| `SCTP_I_SENDQUEUE_FULL` | SCTP → App | Send queue full, stop sending |
| `SCTP_I_SENDQUEUE_ABATED` | SCTP → App | Send queue drained, can send `bytesAvailable` bytes |

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:386-473](), [src/inet/transportlayer/contract/sctp/SctpCommand_m.h]()

## NetPerfMeter: SCTP Performance Testing Application

NetPerfMeter is a protocol-agnostic performance testing application that demonstrates SCTP's advanced features:

```mermaid
graph TB
    subgraph "NetPerfMeter Architecture"
        direction TB
        
        subgraph "Configuration"
            PROTO["protocol = 'SCTP'"]
            STREAMS["outboundStreams = N"]
            FRAMESIZE["frameSizeString"]
            FRAMERATE["frameRateString"]
            UNORD["unordered = 0.0-1.0"]
            UNREL["unreliable = 0.0-1.0"]
        end
        
        subgraph "Per-Stream Traffic Generation"
            S0_GEN["Stream 0 Generator<br/>FrameSize, FrameRate"]
            S1_GEN["Stream 1 Generator<br/>FrameSize, FrameRate"]
            SN_GEN["Stream N Generator<br/>FrameSize, FrameRate"]
        end
        
        subgraph "Socket Management"
            SOCK["SctpSocket"]
            QUEUE["Queue Management<br/>SendingAllowed"]
        end
        
        subgraph "Statistics Collection"
            SEND_STAT["SenderStatisticsMap<br/>streamID → stats"]
            RECV_STAT["ReceiverStatisticsMap<br/>streamID → stats"]
        end
        
        PROTO --> SOCK
        STREAMS --> S0_GEN
        STREAMS --> S1_GEN
        STREAMS --> SN_GEN
        
        S0_GEN -->|"transmitFrame(size, 0)"| QUEUE
        S1_GEN -->|"transmitFrame(size, 1)"| QUEUE
        SN_GEN -->|"transmitFrame(size, N)"| QUEUE
        
        QUEUE --> SOCK
        
        SOCK -->|"Update"| SEND_STAT
        SOCK -->|"Update"| RECV_STAT
    end
```

**NetPerfMeter Key Features**:

- **Multi-Protocol Support**: Same application works with TCP, SCTP, or UDP
- **Per-Stream Configuration**: Different frame sizes and rates per stream
- **SCTP-Specific Parameters**:
  - Stream count configuration
  - Unordered message probability
  - Unreliable message probability  
  - Primary path selection
- **Performance Measurement**:
  - Per-stream transmission/reception byte and message counts
  - Per-stream bit rates, byte rates, message rates
  - Message delay histograms per stream
- **On-Off Traffic Patterns**: Configurable on/off cycles for bursty traffic

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.ned:40-78](), [src/inet/applications/netperfmeter/NetPerfMeter.h:136-177](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:129-238]()

## Stream Priority and Scheduling

NetPerfMeter implements stream-level traffic management through per-stream timers and independent frame generation:

```mermaid
graph TB
    subgraph "Stream Scheduling"
        TTV["TransmitTimerVector<br/>One timer per stream"]
        
        T0["TransmitTimer[0]<br/>Stream 0"]
        T1["TransmitTimer[1]<br/>Stream 1"]
        TN["TransmitTimer[N]<br/>Stream N"]
        
        TTV --> T0
        TTV --> T1
        TTV --> TN
    end
    
    subgraph "Frame Generation Per Stream"
        FR0["FrameRate[0]<br/>pareto() or constant"]
        FS0["FrameSize[0]<br/>pareto() or constant"]
        
        FR1["FrameRate[1]"]
        FS1["FrameSize[1]"]
        
        FRN["FrameRate[N]"]
        FSN["FrameSize[N]"]
    end
    
    subgraph "Transmission Modes"
        SAT["Saturated Streams<br/>frameRate = 0"]
        NONSAT["Non-Saturated Streams<br/>frameRate > 0"]
    end
    
    T0 -->|"Fire"| FR0
    FR0 -->|"Determines next"| T0
    T0 --> FS0
    FS0 -->|"transmitFrame()"| QUEUE0["Send Queue"]
    
    T1 --> FR1
    FR1 --> T1
    T1 --> FS1
    FS1 --> QUEUE0
    
    TN --> FRN
    FRN --> TN
    TN --> FSN
    FSN --> QUEUE0
    
    FR0 -.->|"If 0"| SAT
    FR0 -.->|"If > 0"| NONSAT
    
    SAT -->|"Send continuously"| FILL["Fill queue to limit"]
    NONSAT -->|"Timer-driven"| SCHED["Scheduled transmission"]
```

**Stream Scheduling Strategies**:

1. **Non-Saturated Streams** (`frameRate > 0`):
   - Each stream has independent `TransmitTimer`
   - Timer scheduled based on inter-frame interval from `frameRate`
   - Supports Pareto-distributed intervals for realistic traffic
   - Example: VoIP stream with 50 frames/second

2. **Saturated Streams** (`frameRate == 0`):
   - No timer, send as much as queue allows
   - Triggered by `SCTP_I_SENDQUEUE_ABATED` indications
   - Used for bulk data transfer
   - Example: FTP-like file transfer

3. **Decoupled Saturated Streams** (`decoupleSaturatedStreams = true`):
   - Multiple saturated streams share queue space fairly
   - Queue space divided among active saturated streams
   - Prevents stream starvation

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.h:97](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:294-318](), [src/inet/applications/netperfmeter/NetPerfMeter.ned:73]()

## Connection Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Initialize
    
    Initialize --> CreateSocket: createAndBindSocket()
    
    CreateSocket --> Passive: ActiveMode = false
    CreateSocket --> Active: ActiveMode = true
    
    Passive --> Listen: SocketSCTP→listen(true)
    Listen --> WaitConnection: SCTP_I_AVAILABLE
    WaitConnection --> AcceptConnection: SCTP_C_ACCEPT_SOCKET_ID
    AcceptConnection --> Established: SCTP_I_ESTABLISHED
    
    Active --> Connect: SocketSCTP→connectx()
    Connect --> Established: SCTP_I_ESTABLISHED
    
    Established --> NegotiateStreams: Parse stream counts
    NegotiateStreams --> StartTimer: Schedule transmission
    StartTimer --> Transmitting: StartTimer fires
    
    Transmitting --> Transmitting: Send data
    Transmitting --> StopTimer: StopTimer fires
    
    StopTimer --> Closing: close()
    Closing --> TeardownConnection: teardownConnection()
    TeardownConnection --> [*]
    
    Established --> Error: SCTP_I_* error
    Transmitting --> Error: SCTP_I_* error
    Error --> TeardownConnection
```

**Lifecycle Stages**:

1. **Initialization** (stage `INITSTAGE_APPLICATION_LAYER`):
   - Parse parameters
   - Initialize stream statistics maps
   - Schedule connect timer

2. **Socket Creation**:
   - Create `SctpSocket` instance
   - Set stream counts: `setInboundStreams()`, `setOutboundStreams()`
   - Bind to local address and port

3. **Connection Establishment**:
   - **Passive**: `listen(true)` → wait for `SCTP_I_AVAILABLE` → send `SCTP_C_ACCEPT_SOCKET_ID`
   - **Active**: `connectx(addressList, port)` → wait for `SCTP_I_ESTABLISHED`

4. **Stream Negotiation**:
   - Extract `ActualOutboundStreams` and `ActualInboundStreams` from `SctpConnectReq` tag
   - Adjust stream counts to negotiated values

5. **Transmission Phase**:
   - Schedule per-stream transmit timers
   - Handle `SCTP_I_SENDQUEUE_FULL` / `SCTP_I_SENDQUEUE_ABATED`
   - Process received data via `SCTP_I_DATA_NOTIFICATION` / `SCTP_I_DATA`

6. **Teardown**:
   - Cancel all transmit timers
   - Call `close()` or `abort()`
   - Clean up socket instances

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:196-238](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:541-579](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:736-787]()

## Comparison: SCTP vs TCP vs UDP in NetPerfMeter

NetPerfMeter provides identical application logic across all three transport protocols, enabling direct performance comparison:

```mermaid
graph TB
    subgraph "Common Application Logic"
        APP["NetPerfMeter Application"]
        TIMERS["Transmit Timers"]
        STATS["Statistics Collection"]
    end
    
    subgraph "Protocol-Specific Handling"
        SCTP_H["SCTP Handler<br/>Multi-stream<br/>Ordered/Unordered<br/>Reliable/Unreliable<br/>Queue management"]
        
        TCP_H["TCP Handler<br/>Single stream<br/>Always ordered<br/>Always reliable<br/>Automatic queue"]
        
        UDP_H["UDP Handler<br/>Connectionless<br/>No ordering<br/>No reliability<br/>No queue"]
    end
    
    APP -->|"protocol='SCTP'"| SCTP_H
    APP -->|"protocol='TCP'"| TCP_H
    APP -->|"protocol='UDP'"| UDP_H
    
    SCTP_H -->|"Uses"| SCTP_SOCK["SctpSocket<br/>SocketSCTP<br/>IncomingSocketSCTP"]
    TCP_H -->|"Uses"| TCP_SOCK["TcpSocket<br/>SocketTCP<br/>IncomingSocketTCP"]
    UDP_H -->|"Uses"| UDP_SOCK["UdpSocket<br/>SocketUDP"]
```

**Protocol-Specific Differences in NetPerfMeter Implementation**:

| Aspect | SCTP | TCP | UDP |
|--------|------|-----|-----|
| **Socket Variables** | `SocketSCTP`, `IncomingSocketSCTP` | `SocketTCP`, `IncomingSocketTCP` | `SocketUDP` |
| **Connection Method** | `connectx(addressList, port)` | `connect(address, port)` | `connect(address, port)` |
| **Listen Method** | `listen(true)` | `listen()` | N/A (connectionless) |
| **Stream Support** | Yes (`outboundStreams` param) | No (single stream) | N/A |
| **Message Properties** | Unordered/unreliable flags per message | Always ordered and reliable | Always unordered and unreliable |
| **Queue Management** | Explicit (`SCTP_I_SENDQUEUE_FULL`) | Implicit (`TCP_I_SEND_MSG`) | No queue |
| **Data Indications** | `SCTP_I_DATA_NOTIFICATION` + `SCTP_I_DATA` | `TCP_I_DATA` | `UDP_I_DATA` |
| **Connection Acceptance** | `SCTP_C_ACCEPT_SOCKET_ID` | `TCP_C_ACCEPT` | N/A |

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:384-540]()

## Message Structure and Tags

SCTP uses the tag-based packet metadata system for control information:

```mermaid
graph TB
    subgraph "Outgoing Message"
        PKT["Packet"]
        DATA["NetPerfMeterDataMessage<br/>extends SctpSimpleMessage"]
        
        SEND_REQ["SctpSendReq Tag<br/>socketId<br/>sid (stream ID)"]
        SOCKET_REQ["SocketReq Tag<br/>socketId"]
        DISPATCH["DispatchProtocolReq Tag<br/>protocol = &Protocol::sctp"]
    end
    
    PKT -->|"Contains"| DATA
    PKT -->|"addTag"| SEND_REQ
    PKT -->|"addTag"| SOCKET_REQ
    PKT -->|"addTag"| DISPATCH
    
    subgraph "Incoming Message"
        IND["Indication Message"]
        
        CMD_REQ["SctpCommandReq Tag<br/>socketId, sid, numMsgs"]
        AVAIL_REQ["SctpAvailableReq Tag<br/>newSocketId"]
        CONN_REQ["SctpConnectReq Tag<br/>outboundStreams<br/>inboundStreams"]
        ABATED_REQ["SctpSendQueueAbatedReq<br/>bytesAvailable"]
    end
    
    IND -->|"getTag"| CMD_REQ
    IND -->|"getTag"| AVAIL_REQ
    IND -->|"getTag"| CONN_REQ
    IND -->|"getTag"| ABATED_REQ
```

**Tag Types for SCTP**:

- **`SctpSendReq`**: Outgoing data, specifies stream ID and socket ID
- **`SctpCommandReq`**: Data notification, indicates stream ID and number of messages available
- **`SctpAvailableReq`**: New connection available, provides new socket ID
- **`SctpConnectReq`**: Connection established, contains negotiated stream counts
- **`SctpSendQueueAbatedReq`**: Queue space available, indicates bytes that can be sent
- **`SocketReq`**: Generic socket identifier for message dispatcher routing
- **`DispatchProtocolReq`**: Protocol identifier for message dispatcher routing

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.cc:392-407](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:413-422](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:425-440](), [src/inet/transportlayer/contract/sctp/SctpCommand_m.h]()

## Statistics Collection

NetPerfMeter collects comprehensive per-stream statistics for SCTP performance analysis:

```mermaid
graph TB
    subgraph "Sender Statistics Per Stream"
        SS["SenderStatistics"]
        SS_BYTES["SentBytes<br/>unsigned long long"]
        SS_MSGS["SentMessages<br/>unsigned long long"]
        
        SS --> SS_BYTES
        SS --> SS_MSGS
    end
    
    subgraph "Receiver Statistics Per Stream"
        RS["ReceiverStatistics"]
        RS_BYTES["ReceivedBytes<br/>unsigned long long"]
        RS_MSGS["ReceivedMessages<br/>unsigned long long"]
        RS_HIST["ReceivedDelayHistogram<br/>cHistogram"]
        
        RS --> RS_BYTES
        RS --> RS_MSGS
        RS --> RS_HIST
    end
    
    subgraph "Recorded Scalars"
        TOTAL["Total Statistics<br/>All streams combined"]
        PER_STREAM["Per-Stream Statistics<br/>Individual stream metrics"]
        
        TOTAL --> TB["Total Transmission Bit Rate"]
        TOTAL --> RB["Total Reception Bit Rate"]
        TOTAL --> TBY["Total Sent Bytes"]
        TOTAL --> RBY["Total Received Bytes"]
        
        PER_STREAM --> TBS["Transmission Bit Rate Stream #N"]
        PER_STREAM --> RBS["Reception Bit Rate Stream #N"]
        PER_STREAM --> SB["Sent Bytes Stream #N"]
        PER_STREAM --> RBB["Received Bytes Stream #N"]
        PER_STREAM --> DH["Received Message Delay Stream #N"]
    end
    
    subgraph "Maps"
        SEND_MAP["SenderStatisticsMap<br/>streamID → SenderStatistics*"]
        RECV_MAP["ReceiverStatisticsMap<br/>streamID → ReceiverStatistics*"]
    end
    
    SEND_MAP -->|"Contains"| SS
    RECV_MAP -->|"Contains"| RS
```

**Statistics Lifecycle**:

1. **Initialization**: Create per-stream statistics structures for all negotiated streams
2. **Update on Transmission**: Increment `SentBytes` and `SentMessages` for stream
3. **Update on Reception**: Increment `ReceivedBytes` and `ReceivedMessages`, record delay histogram
4. **Reset**: Zero all counters at `ResetTime` (relative to connection establishment)
5. **Recording**: Write scalars at `StopTime`, calculate rates based on measurement duration

**Recorded Metrics**:

- Bit rates, byte rates, message rates (both total and per-stream)
- Absolute byte and message counts (both total and per-stream)
- Message delay histograms per stream
- On-off cycle count

Sources: [src/inet/applications/netperfmeter/NetPerfMeter.h:136-177](), [src/inet/applications/netperfmeter/NetPerfMeter.cc:789-888]()

## Related Modules and Files

**Key Implementation Files**:

- SCTP socket abstraction: [src/inet/transportlayer/contract/sctp/SctpSocket.h]()
- SCTP command messages: [src/inet/transportlayer/contract/sctp/SctpCommand_m.h]()
- NetPerfMeter application: [src/inet/applications/netperfmeter/NetPerfMeter.h](), [src/inet/applications/netperfmeter/NetPerfMeter.cc]()
- NetPerfMeter NED: [src/inet/applications/netperfmeter/NetPerfMeter.ned]()
- NetPerfMeter messages: [src/inet/applications/netperfmeter/NetPerfMeter.msg]()

**Related Topics**:

- For UDP implementation and socket management, see [UDP Implementation](#2.3.1)
- For TCP implementation and congestion control, see [TCP Implementation](#2.3.2)
- For application layer protocols using transport layer, see [Application Layer](#2.4)
- For protocol identification and registration, see [Protocol Registry and Protocol Class](#3.1)
- For socket abstractions and message tags, see [Socket Abstractions and Message Tags](#3.3)

---

