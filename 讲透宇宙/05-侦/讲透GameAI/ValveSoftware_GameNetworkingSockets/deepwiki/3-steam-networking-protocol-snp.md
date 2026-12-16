<!-- source: DeepWiki mcp.deepwiki.com · repo ValveSoftware/GameNetworkingSockets · page 3 Steam Networking Protocol (SNP) · fetched 2026-11-12 -->

# Steam Networking Protocol (SNP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE
- README.md
- README_P2P.md
- SECURITY.md
- examples/trivial_signaling_server.py
- src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp
- src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h

</details>



The Steam Networking Protocol (SNP) is a custom reliable transport protocol layer implemented within GameNetworkingSockets. It provides reliable, ordered message delivery over inherently unreliable transport protocols (such as UDP). SNP is responsible for many core networking features including message framing, fragmentation, reassembly, ordering, reliability guarantees, bandwidth estimation, congestion control, and prioritized message delivery through lanes.

For information about P2P connectivity and NAT traversal, see [P2P Networking](#4). For details on low-level socket implementation, see [Low-Level Socket Management](#5).

## Architecture Overview

SNP operates between the high-level messaging API and the low-level transport layer. It manages the state for both sending (`SSNPSenderState`) and receiving (`SSNPReceiverState`) data.

```mermaid
graph TD
    subgraph "Application Layer"
        App["Application"] --> API["ISteamNetworkingSockets API"]
    end
    
    subgraph "SNP Layer [steamnetworkingsockets_snp.h]"
        API --> SenderState["SSNPSenderState"]
        API --> ReceiverState["SSNPReceiverState"]
        
        SenderState --> MessageQueues["Message Queues & Lanes"]
        SenderState --> TokenBucket["Token Bucket Rate Control"]
        SenderState --> ReliableSegments["Reliable Segment Tracking"]
        SenderState --> InFlightTracker["In-Flight Packet Tracking"]
        
        ReceiverState --> PacketGaps["Packet Gap Tracking"]
        ReceiverState --> AckSystem["Acknowledgment System"]
        ReceiverState --> ReliableStream["Reliable Stream Reassembly"]
        ReceiverState --> UnreliableReassembly["Unreliable Message Reassembly"]
    end
    
    subgraph "Transport Layer [steamnetworkingsockets_lowlevel.h]"
        SenderState --> Transport["CConnectionTransport"]
        Transport --> ReceiverState
    end
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:13-640]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:68-266]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.h:43-52]()

## Message Structure and Processing

SNP supports both reliable and unreliable messages. Reliable messages are treated as a continuous stream per lane, while unreliable messages are treated as discrete units that can be fragmented if they exceed the MTU.

```mermaid
flowchart TD
    App["Application"] -->|"ISteamNetworkingSockets::SendMessageToConnection"| MsgQueue["CSteamNetworkingMessage"]
    
    subgraph "Message Processing [steamnetworkingsockets_snp.cpp]"
        MsgQueue --> TypeCheck{"k_nSteamNetworkingSend_Reliable?"}
        TypeCheck -->|"Yes"| ReliableProc["Assign Stream Position"]
        TypeCheck -->|"No"| UnreliableProc["Assign Message Number"]
        
        ReliableProc --> ReliableQueue["SSNPSenderState::m_listSentReliableSegments"]
        UnreliableProc --> UnreliableQueue["SSNPSenderState::m_cbPendingUnreliable"]
    end
    
    subgraph "Packetization"
        ReliableQueue --> Fragmenter["SNPSegmentCollector"]
        UnreliableQueue --> Fragmenter
        Fragmenter --> PacketBuilder["SNP_SendPacket"]
        PacketBuilder --> RateLimit["Token Bucket"]
    end
    
    RateLimit --> Transmit["CConnectionTransport::SendPacket"]
```

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:300-533]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:81-177]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_connections.cpp:111-158]()

### Message Representation
Messages are represented by the `CSteamNetworkingMessage` class, which extends the API-visible `SteamNetworkingMessage_t`. For reliable messages, SNP reuses the `m_identityPeer` field internally to store `ReliableSendInfo_t`, which tracks stream positions and headers [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:124-141]().

## Reliability and Congestion Control
SNP uses a selective acknowledgment (SACK) system based on the "ack vector" model. This allows the sender to know the fate of every packet and retransmit only the specific missing segments rather than rewinding a sliding window.

*   **ACK/NACK Logic**: The receiver tracks gaps in packet numbers [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:38-40]() and communicates them back via `SNPAckSerializerHelper` [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:16-52]().
*   **Rate Limiting**: Bandwidth is controlled via a token bucket algorithm to prevent network congestion [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:279-317]().

For details, see [Congestion Control and Reliability](#3.2).

## Message Lanes and Prioritization
SNP supports multiple "lanes" on a single connection. Each lane can have its own priority and weight, allowing developers to prevent "head-of-line blocking" where a large bulk transfer (like a map download) stalls critical game state updates.

*   **Weighted Fair Queueing (WFQ)**: SNP uses virtual finish times to decide which lane's message to send next [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:68-76]().
*   **Lane Configuration**: Configured via `ISteamNetworkingSockets::ConfigureConnectionLanes`.

For details, see [Message Lanes and Prioritization](#3.1).

## Wire Format and Framing
SNP uses a frame-based wire format. A single UDP packet can contain multiple frames of different types:

| Frame Type | Description | Wire Prefix |
| :--- | :--- | :--- |
| **Unreliable Segment** | A fragment of an unreliable message. | `00emosss` |
| **Reliable Segment** | A fragment of the reliable stream. | `010mmsss` |
| **Stop Waiting** | Tells the receiver to stop tracking old packets. | `100000ww` |
| **Ack** | Acknowledges received packets and reports gaps. | `1001wnnn` |

The protocol uses variable-length encoding for packet numbers and stream positions to minimize overhead [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:9-150]().

Sources:
- [src/steamnetworkingsockets/clientlib/SNP_WIRE_FORMAT.md:1-150]()
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.cpp:699-1078]()

## Tuning Parameters
SNP includes several hard-coded constants to ensure stability:
*   `k_usecNackFlush`: 3ms wait before NACKing to allow for out-of-order delivery [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:34]().
*   `k_cbMaxUnreliableMsgSizeSend`: Messages larger than ~16.5KB are automatically converted to reliable to avoid fragmentation-induced loss [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:55]().
*   `k_nMaxPacketGaps`: Limits tracking to 62 gaps to prevent resource exhaustion from malicious senders [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:38]().

Sources:
- [src/steamnetworkingsockets/clientlib/steamnetworkingsockets_snp.h:18-62]()

---

