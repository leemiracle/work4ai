<!-- source: DeepWiki mcp.deepwiki.com · repo GameProgressive/GameSpyDocs · page 5 NAT Negotiation (NatNeg) · fetched 2026-11-16 -->

# NAT Negotiation (NatNeg)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [GameSpy Research/Research On GameSpy Protocol.tex](GameSpy Research/Research On GameSpy Protocol.tex)
- [Old/Arves Version/GameSpy protocol research and documentation.pdf](Old/Arves Version/GameSpy protocol research and documentation.pdf)
- [Old/Complete gamespy protocol.txt](Old/Complete gamespy protocol.txt)

</details>



The **NAT Negotiation (NatNeg)** protocol is a UDP-based service designed to facilitate peer-to-peer (P2P) connectivity between clients residing behind Network Address Translation (NAT) devices. By utilizing a three-stage communication process involving central servers, NatNeg allows clients to determine their NAT characteristics and perform UDP hole-punching to establish direct connections for gameplay or data transfer [Old/Complete gamespy protocol.txt:129-141]().

## Protocol Overview

NatNeg operates on three specific servers: `natneg1.gamespy.com`, `natneg2.gamespy.com`, and `natneg3.gamespy.com` [Old/Complete gamespy protocol.txt:123-125](). All communication occurs over **UDP port 27901** [Old/Complete gamespy protocol.txt:127]().

The protocol relies on a shared binary header that includes a 6-byte "magic" sequence and a cookie-based matching system to pair two clients (Client 0 and Client 1) who wish to connect [Old/Complete gamespy protocol.txt:176-181]().

### Core Packet Structure
Every NatNeg packet begins with a `BASEPACKET` header, followed by a specific payload depending on the `packettype`.

| Offset | Field | Type | Description |
| :--- | :--- | :--- | :--- |
| 0 | `magic` | `byte[6]` | Fixed sequence: `0xFD 0xFC 0x1E 0x66 0x6A 0xB2` |
| 6 | `version` | `byte` | Protocol version (typically `0x03`) |
| 7 | `packettype` | `byte` | Identifies the payload (Init, Connect, Report, etc.) |
| 8 | `cookie` | `int32` | A unique ID used to match two peers |

For a full breakdown of the binary structures and size constants, see the **[NatNeg Packet Reference](#5.1)**.

Sources: [Old/Complete gamespy protocol.txt:174-194]()

## The Negotiation Lifecycle

The NatNeg process is divided into three primary stages that move a client from initial NAT detection to a successful P2P connection.

### 1. Natify (NAT Detection)
The client sends an `InitPacket` (type `0x12`) to the NatNeg servers to determine its external reachability. This stage is crucial for identifying if the client is behind a firewall or a specific type of NAT [Old/Complete gamespy protocol.txt:196-200]().

### 2. Address Check / ERT
The **External Reachability Test (ERT)** uses multiple NatNeg servers to observe how the client's NAT maps internal ports to external ones. By comparing the source IP/port seen by `natneg1` vs `natneg2`, the SDK can determine the `NatMappingScheme` (e.g., Constant, Incremental, or Symmetric) [Old/Complete gamespy protocol.txt:201-205]().

For detailed logic on how NAT types are derived from these tests, see **[External Reachability Test (ERT) and NAT Type Detection](#5.2)**.

### 3. Connection (Hole Punching)
Once the server has gathered information from both peers (matched by the same `cookie`), it sends `ConnectPacket` payloads to both clients. These packets contain the `remoteIP` and `remotePort` of the intended peer [Old/Complete gamespy protocol.txt:165-172](). The clients then begin sending UDP packets directly to each other to "punch" a hole through their respective NATs.

## System Architecture

The following diagram illustrates how the `NatNegPacket` structure facilitates communication between the `Client` SDK and the `NatNeg Server` entities.

### NatNeg Entity Mapping
```mermaid
graph TD
    subgraph "Client SDK Space"
        A["NatNegPacket (Base)"] -- "contains" --> B["InitPacket"]
        A -- "contains" --> C["ConnectPacket"]
        A -- "contains" --> D["ReportPacket"]
    end

    subgraph "Server Space (natneg1/2/3)"
        S["NatNeg Server"]
        M["Cookie Matcher"]
    end

    B -- "packettype 0x12" --> S
    S -- "detects NAT" --> D
    D -- "negResult" --> S
    S -- "sends peer info" --> C
    C -- "remoteIP/Port" --> A
```
Sources: [Old/Complete gamespy protocol.txt:145-190]()

## Negotiation Sequence
This diagram depicts the high-level flow between two clients and the NatNeg infrastructure.

### P2P Negotiation Flow
```mermaid
sequenceDiagram
    participant C0 as Client 0
    participant S as NatNeg Server
    participant C1 as Client 1

    Note over C0, S: Stage 1: Natify / ERT
    C0->>S: InitPacket (Cookie X, PortType 1)
    S-->>C0: ReportPacket (NAT Type Detected)

    Note over C0, C1: Stage 2: Peer Matching
    C0->>S: InitPacket (Cookie X, ClientIndex 0)
    C1->>S: InitPacket (Cookie X, ClientIndex 1)

    Note over S: Server matches Cookie X

    S->>C0: ConnectPacket (C1's Public IP/Port)
    S->>C1: ConnectPacket (C0's Public IP/Port)

    Note over C0, C1: Stage 3: Hole Punching
    C0->>C1: UDP Probe
    C1->>C0: UDP Probe
    C0-->>C1: P2P Connection Established
```
Sources: [Old/Complete gamespy protocol.txt:129-141](), [Old/Complete gamespy protocol.txt:196-205]()

## Child Pages
- **[NatNeg Packet Reference](#5.1)**: Byte-level definitions for `InitPacket`, `ConnectPacket`, and `ReportPacket`.
- **[External Reachability Test (ERT) and NAT Type Detection](#5.2)**: Detailed explanation of the NAT mapping detection algorithm and server-side logic.

---

