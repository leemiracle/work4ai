<!-- source: DeepWiki mcp.deepwiki.com · repo lsalzman/enet · page 2 Core Protocol Implementation · fetched 2026-11-12 -->

# Core Protocol Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- include/enet/protocol.h
- protocol.c

</details>



The Core Protocol Implementation of ENet contains the essential mechanisms that provide reliable communication over UDP. This document explains how ENet's protocol handles packet transmission, reliability guarantees, connection management, and congestion control. For information about the API used to interact with this protocol, see [API Reference](#3). For details about platform-specific implementations, see [Platform-Specific Implementation](#4).

## Protocol Overview

ENet's protocol is designed to provide reliable, ordered data delivery over UDP while maintaining the low latency characteristics necessary for real-time applications like games. The protocol implementation is primarily contained in `protocol.c` and its corresponding header file `protocol.h`.

The protocol operates by wrapping UDP communication with a layer that can:
- Establish and maintain connections
- Ensure reliable delivery through acknowledgments and retransmissions
- Control flow to prevent network congestion
- Fragment and reassemble large packets
- Support multiple channels for independent sequenced streams

Sources: [protocol.c:1-1920](), [include/enet/protocol.h:1-197]()

## Protocol Packet Structure

ENet packets consist of a protocol header followed by one or more commands, each potentially containing data. This structured approach allows ENet to multiplex multiple types of messages within a single UDP packet.

```mermaid
graph TD
    A["ENet Packet"] --> B["Protocol Header"]
    A --> C["Command(s)"]
    A --> D["Optional Checksum"]
    
    B --> B1["peerID (16 bits)"]
    B --> B2["sentTime (16 bits, optional)"]
    
    C --> C1["Command Header"]
    C --> C2["Command Specific Data"]
    
    C1 --> C1A["command (8 bits)"]
    C1 --> C1B["channelID (8 bits)"]
    C1 --> C1C["reliableSequenceNumber (16 bits)"]
```

The protocol header contains:
- **peerID**: Identifies the peer (with flag and session bits)
- **sentTime**: Optional timestamp for RTT calculation

Each command header includes:
- **command**: The command type plus flag bits
- **channelID**: The channel this command applies to
- **reliableSequenceNumber**: For ordering and acknowledgment

Sources: [include/enet/protocol.h:65-76](), [protocol.c:1023-1034]()

## Protocol Commands

ENet uses a command-based system to communicate different operations between peers. Each command serves a specific purpose in the protocol.

```mermaid
classDiagram
    class ENetProtocol {
        <<union>>
        ENetProtocolCommandHeader header
    }
    
    class ENetProtocolCommandHeader {
        enet_uint8 command
        enet_uint8 channelID
        enet_uint16 reliableSequenceNumber
    }
    
    ENetProtocol *-- ENetProtocolAcknowledge
    ENetProtocol *-- ENetProtocolConnect
    ENetProtocol *-- ENetProtocolVerifyConnect
    ENetProtocol *-- ENetProtocolDisconnect
    ENetProtocol *-- ENetProtocolPing
    ENetProtocol *-- ENetProtocolSendReliable
    ENetProtocol *-- ENetProtocolSendUnreliable
    ENetProtocol *-- ENetProtocolSendFragment
    ENetProtocol *-- ENetProtocolSendUnsequenced
    ENetProtocol *-- ENetProtocolBandwidthLimit
    ENetProtocol *-- ENetProtocolThrottleConfigure
    
    ENetProtocolCommandHeader <|-- ENetProtocolAcknowledge
    ENetProtocolCommandHeader <|-- ENetProtocolConnect
    ENetProtocolCommandHeader <|-- ENetProtocolVerifyConnect
    ENetProtocolCommandHeader <|-- ENetProtocolDisconnect
    ENetProtocolCommandHeader <|-- ENetProtocolPing
    ENetProtocolCommandHeader <|-- ENetProtocolSendReliable
    ENetProtocolCommandHeader <|-- ENetProtocolSendUnreliable
    ENetProtocolCommandHeader <|-- ENetProtocolSendFragment
    ENetProtocolCommandHeader <|-- ENetProtocolSendUnsequenced
    ENetProtocolCommandHeader <|-- ENetProtocolBandwidthLimit
    ENetProtocolCommandHeader <|-- ENetProtocolThrottleConfigure
```

The command types include:

| Command | Value | Purpose |
|---------|-------|---------|
| ACKNOWLEDGE | 1 | Acknowledge receipt of reliable command |
| CONNECT | 2 | Initiate connection |
| VERIFY_CONNECT | 3 | Verify connection parameters |
| DISCONNECT | 4 | Terminate connection |
| PING | 5 | Check connection liveliness |
| SEND_RELIABLE | 6 | Send reliable data |
| SEND_UNRELIABLE | 7 | Send unreliable data |
| SEND_FRAGMENT | 8 | Send fragment of large reliable packet |
| SEND_UNSEQUENCED | 9 | Send unordered unreliable data |
| BANDWIDTH_LIMIT | 10 | Update bandwidth limits |
| THROTTLE_CONFIGURE | 11 | Configure packet throttling |
| SEND_UNRELIABLE_FRAGMENT | 12 | Send fragment of unreliable packet |

Command handler functions like `enet_protocol_handle_connect`, `enet_protocol_handle_acknowledge`, etc., process these commands when received.

Sources: [include/enet/protocol.h:23-41](), [protocol.c:1127-1192]()

## Reliability Mechanism

ENet implements reliability through acknowledgments, sequence numbers, and retransmissions. This mechanism ensures that reliable packets are delivered even in the presence of packet loss.

```mermaid
sequenceDiagram
    participant S as "Sender"
    participant R as "Receiver"
    
    Note over S,R: Reliable Packet Transmission
    S->>R: Send Reliable Command (seq=N)
    S->>S: Store in sentReliableCommands
    S->>S: Start timeout timer
    R->>R: Process command
    R->>S: Send Acknowledgment (seq=N)
    S->>S: Remove from sentReliableCommands
    
    Note over S,R: Packet Loss & Retransmission
    S->>R: Send Reliable Command (seq=M)
    Note right of R: Packet lost
    S->>S: Timeout expires
    S->>S: Increase roundTripTimeout
    S->>R: Retransmit Command (seq=M)
    R->>R: Process command
    R->>S: Send Acknowledgment (seq=M)
    S->>S: Remove from sentReliableCommands
```

Key components of the reliability system:

1. **Reliable Sequence Numbers**: Each reliable command has a sequence number for ordering and acknowledgment
2. **Acknowledgment System**: The receiver acknowledges reliable commands
3. **Timeout & Retransmission**: Commands are retransmitted if not acknowledged in time
4. **Round-Trip Time Tracking**: RTT is measured and used to adjust timeouts adaptively

When a reliable command is sent, it's stored in the `sentReliableCommands` list until acknowledged. If the acknowledgment doesn't arrive within the timeout period, the command is retransmitted with a doubled timeout value.

Sources: [protocol.c:1300-1350](), [protocol.c:1353-1409](), [protocol.c:852-948]()

## Protocol State Machine

ENet uses a state machine to track connection status between peers. The different states manage the connection lifecycle from establishment to termination.

```mermaid
stateDiagram-v2
    DISCONNECTED --> CONNECTING: enet_peer_connect
    CONNECTING --> ACKNOWLEDGING_CONNECT: Receive Connect
    ACKNOWLEDGING_CONNECT --> CONNECTED: Acknowledge received
    CONNECTING --> CONNECTION_SUCCEEDED: Receive VerifyConnect
    CONNECTION_SUCCEEDED --> CONNECTED: Process event
    CONNECTED --> DISCONNECT_LATER: enet_peer_disconnect_later
    CONNECTED --> DISCONNECTING: enet_peer_disconnect
    DISCONNECTING --> ACKNOWLEDGING_DISCONNECT: Receive Disconnect with ack
    DISCONNECTING --> ZOMBIE: Receive Disconnect without ack
    DISCONNECT_LATER --> DISCONNECTING: No pending packets
    ACKNOWLEDGING_DISCONNECT --> ZOMBIE: Disconnect acknowledged  
    ZOMBIE --> DISCONNECTED: Reset peer
```

State transition functions like `enet_protocol_change_state` and `enet_protocol_dispatch_state` manage these state changes. The state machine ensures proper sequencing of connection establishment and termination.

When a state change occurs, appropriate events are dispatched to the application, such as `ENET_EVENT_TYPE_CONNECT` or `ENET_EVENT_TYPE_DISCONNECT`.

Sources: [protocol.c:35-57](), [protocol.c:119-158](), [protocol.c:294-444](), [protocol.c:823-845]()

## Command Processing Flow

When packets are received, ENet processes them through a series of steps to handle the enclosed commands and update the protocol state.

```mermaid
flowchart TD
    A["enet_host_service"] --> B["enet_protocol_receive_incoming_commands"]
    B --> C["enet_socket_receive"]
    C --> D["enet_protocol_handle_incoming_commands"]
    D --> E["Process Protocol Header"]
    E --> F["Extract Commands"]
    F --> G{{"Command Type?"}}
    
    G -->|"ACKNOWLEDGE"| H["enet_protocol_handle_acknowledge"]
    G -->|"CONNECT"| I["enet_protocol_handle_connect"]
    G -->|"VERIFY_CONNECT"| J["enet_protocol_handle_verify_connect"]
    G -->|"DISCONNECT"| K["enet_protocol_handle_disconnect"]
    G -->|"SEND_RELIABLE"| L["enet_protocol_handle_send_reliable"]
    G -->|"SEND_UNRELIABLE"| M["enet_protocol_handle_send_unreliable"]
    G -->|"SEND_FRAGMENT"| N["enet_protocol_handle_send_fragment"]
    
    H --> O["Update RTT"]
    H --> P["Remove from sentReliableCommands"]
    
    I --> Q["Create peer"]
    I --> R["Initialize channels"]
    I --> S["Send VerifyConnect"]
    
    L & M & N --> T["Queue incoming command"]
    
    D --> U["Queue acknowledgments"]
```

The main processing flow:

1. `enet_host_service` calls `enet_protocol_receive_incoming_commands` to receive UDP packets
2. `enet_protocol_handle_incoming_commands` processes each received packet:
   - Validates the packet header
   - Identifies the target peer
   - Processes each command in the packet
3. Each command type is handled by a specific function like `enet_protocol_handle_connect`, `enet_protocol_handle_send_reliable`, etc.
4. Commands requiring acknowledgment have responses queued
5. Completed events are dispatched to the application

Sources: [protocol.c:1233-1298](), [protocol.c:1012-1231](), [protocol.c:1795-1920]()

## Outgoing Packet Management

ENet efficiently groups commands into packets for transmission to minimize overhead. The outgoing packet system handles command aggregation, bandwidth throttling, and reliable retransmission.

```mermaid
flowchart TD
    A["enet_host_service"] --> B["enet_protocol_send_outgoing_commands"]
    B --> C["For each peer"]
    C --> D["enet_protocol_send_acknowledgements"]
    C --> E["enet_protocol_check_timeouts"]
    C --> F["enet_protocol_check_outgoing_commands"]
    
    F --> G["Aggregate commands into packet"]
    F --> H["Apply bandwidth throttling"]
    F --> I["Set protocol flags"]
    
    G --> J["Command requires acknowledgment?"]
    J -->|"Yes"| K["Add to sentReliableCommands"]
    J -->|"No"| L["Add to sentUnreliableCommands"]
    
    C --> M["enet_socket_send"]
    M --> N["enet_protocol_remove_sent_unreliable_commands"]
```

Key aspects of outgoing packet management:

1. **Command Aggregation**: Multiple commands are packed into a single UDP packet
2. **Prioritization**: Reliable commands are prioritized based on sequence numbers and channels
3. **Window Management**: Ensures flow control by limiting outstanding reliable data
4. **Bandwidth Throttling**: Prevents network congestion by limiting sending rate
5. **Compression**: Optional compression of packet data (when configured)

The function `enet_protocol_check_outgoing_commands` is the central component that implements these behaviors.

Sources: [protocol.c:1411-1599](), [protocol.c:1601-1745]()

## Flow Control and Congestion Management

ENet implements sophisticated flow control and congestion management to maintain optimal performance even in challenging network conditions.

```mermaid
flowchart TD
    A["RTT Measurement"] --> B["Adaptive Timeout"]
    A --> C["Packet Loss Detection"]
    
    C --> D["Packet Throttle Adjustment"]
    D --> E["Bandwidth Control"]
    
    E --> F["Window Size Calculation"]
    F --> G["Outgoing Data Rate Limiting"]
    
    H["Incoming Bandwidth Limit"] --> F
    I["Outgoing Bandwidth Limit"] --> F
```

Key components:

1. **Round-Trip Time (RTT) Tracking**: Measures and tracks network latency
2. **Packet Loss Detection**: Calculates packet loss rate to adjust sending behavior
3. **Adaptive Timeouts**: Adjusts retransmission timeouts based on RTT variability
4. **Throttling**: Controls packet sending rate to avoid congestion
5. **Window-Based Flow Control**: Limits outstanding reliable data based on bandwidth limits

The throttling mechanism uses three parameters (interval, acceleration, deceleration) to adaptively adjust to changing network conditions.

Sources: [protocol.c:853-916](), [protocol.c:1657-1674](), [protocol.c:776-808](), [protocol.c:810-821]()

## Fragmentation and Reassembly

ENet handles large packets by fragmenting them for transmission and reassembling them at the destination. This ensures that packets larger than the MTU can be transmitted reliably.

```mermaid
flowchart TD
    A["Large Packet"] --> B["Fragment into smaller pieces"]
    B --> C["Assign fragment numbers"]
    C --> D["Send individual fragments"]
    
    D --> E["Receiver collects fragments"]
    E --> F["Track using fragment bitmap"]
    F --> G["Reassemble when all fragments received"]
    
    H["Fragment loss"] --> I["Retransmit missing fragments"]
    I --> E
```

The fragmentation process:

1. Large packets are split into fragments small enough to fit within the MTU
2. Each fragment is assigned a number and contains offset information
3. Fragments are sent using the `SEND_FRAGMENT` or `SEND_UNRELIABLE_FRAGMENT` command
4. The receiver maintains a bitmap of received fragments
5. When all fragments arrive, the packet is reassembled and delivered to the application

ENet supports both reliable fragments (`enet_protocol_handle_send_fragment`) and unreliable fragments (`enet_protocol_handle_send_unreliable_fragment`).

Sources: [protocol.c:536-645](), [protocol.c:647-765]()

## Conclusion

ENet's Core Protocol Implementation provides a comprehensive framework for reliable UDP communication. By combining a command-based protocol, state machine for connection management, reliability mechanisms, flow control, and fragmentation, ENet addresses the challenges of real-time networking for games and other interactive applications.

The protocol implementation balances the need for reliability with the low-latency requirements of real-time applications, offering flexibility through multiple channel types and delivery methods.

For details on how to use the protocol through the API, see the [API Reference](#3) section.

---

