<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · page 3 Communication Protocol · fetched 2026-11-12 -->

# Communication Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/DOOMNET.H
- ipx/IPXSETUP.C
- sersrc/DOOMNET.H
- sersrc/SERSETUP.C

</details>



## Purpose and Scope

This document describes the packet formats and communication protocol used between DOOM instances in multiplayer games. It explains how data is exchanged between different computers running DOOM, the packet structure, and the low-level communication mechanisms. For specific information about the networking systems that implement this protocol, see [Networking Architecture](#2) for an overview, [Serial/Modem Networking System](#2.1) for serial connections, or [IPX Networking System](#2.2) for LAN play.

## Communication Interface Overview

DOOM's networking system uses a common interface structure called `doomcom_t` to exchange data between the game and the network driver. This structure serves as a shared memory interface, allowing DOOM and the networking drivers to communicate without directly coupling their code.

```mermaid
flowchart TD
    subgraph "DOOM Game Engine"
        GAME["DOOM Game Logic"]
    end
    
    subgraph "Communication Interface"
        DOOMCOM["doomcom_t structure"]
    end
    
    subgraph "Network Layer"
        NETISR["NetISR Interrupt Handler"]
        DRIVER["Network Driver<br>Serial or IPX implementation"]
    end
    
    GAME <--"Sets command, data and calls interrupt"--> DOOMCOM
    DOOMCOM <--"Reads command, updates structure"--> NETISR
    NETISR <--"Low-level communication"--> DRIVER
```

Sources: [sersrc/DOOMNET.H:16-49](), [ipx/DOOMNET.H:14-47]()

## The doomcom_t Structure

The `doomcom_t` structure is the heart of DOOM's communication protocol, containing all the information needed for networking. This structure is shared between the DOOM executable and the network driver.

```mermaid
classDiagram
    class doomcom_t {
        +long id
        +short intnum
        +short command
        +short remotenode
        +short datalength
        +short numnodes
        +short ticdup
        +short extratics
        +short deathmatch
        +short savegame
        +short episode
        +short map
        +short skill
        +short consoleplayer
        +short numplayers
        +short angleoffset
        +short drone
        +char data[512]
    }
```

The structure fields are grouped into several logical sections:

1. **Identification and Communication Control**:
   - `id`: Set to `DOOMCOM_ID` (0x12345678) to verify the structure
   - `intnum`: Interrupt number used for communication 
   - `command`: Command type (CMD_SEND or CMD_GET)
   - `remotenode`: Destination for sending or source from receiving (-1 means no packet)
   - `datalength`: Length of data in bytes

2. **Global Game Configuration**:
   - `numnodes`: Total number of computers in the game (max 8)
   - `ticdup`: Packet duplication factor for slow networks (1-5)
   - `extratics`: Whether to send backup tics in each packet
   - `deathmatch`: Deathmatch flag
   - `savegame`: Save game index (-1 for new game)
   - `episode`: Episode number (1-3)
   - `map`: Map number (1-9)
   - `skill`: Skill level (1-5)

3. **Node-Specific Information**:
   - `consoleplayer`: Local player number (0-3)
   - `numplayers`: Total players in game (max 4)
   - `angleoffset`: Screen position offset
   - `drone`: Whether this node is a drone (non-player)

4. **Packet Data**:
   - `data`: 512-byte buffer for game data

Sources: [sersrc/DOOMNET.H:21-49](), [ipx/DOOMNET.H:19-47]()

## Communication Commands

The communication protocol uses two primary commands:

| Command | Value | Description |
|---------|-------|-------------|
| CMD_SEND | 1 | Instructs the network driver to send data to another node |
| CMD_GET | 2 | Retrieves incoming data from the network driver |

Sources: [sersrc/DOOMNET.H:16-17](), [ipx/DOOMNET.H:14-15]()

## Packet Transmission Process

The following sequence diagram illustrates how packets are transmitted between DOOM instances:

```mermaid
sequenceDiagram
    participant DOOM1 as "DOOM Instance 1"
    participant NetISR1 as "NetISR (Node 1)"
    participant NetISR2 as "NetISR (Node 2)"
    participant DOOM2 as "DOOM Instance 2"
    
    DOOM1->>DOOM1: Fill doomcom structure<br>- Set command = CMD_SEND<br>- Set remotenode<br>- Set data and datalength
    DOOM1->>NetISR1: Trigger interrupt
    NetISR1->>NetISR1: Process CMD_SEND command
    
    alt Serial Connection
        NetISR1->>NetISR1: Frame packet with FRAMECHAR (0x70)
        NetISR1-->>NetISR2: Transmit framed packet
        NetISR2->>NetISR2: Process incoming packet<br>Remove framing
    else IPX Connection
        NetISR1->>NetISR1: Build IPX packet
        NetISR1-->>NetISR2: Send via IPX protocol
        NetISR2->>NetISR2: Process incoming IPX packet
    end
    
    NetISR2->>NetISR2: Store in local buffer
    DOOM2->>DOOM2: Set command = CMD_GET
    DOOM2->>NetISR2: Trigger interrupt
    NetISR2->>DOOM2: Fill doomcom with received data<br>Set remotenode
```

Sources: [sersrc/SERSETUP.C:212-234](), [ipx/IPXSETUP.C:85-96]()

## Protocol Implementations

The communication protocol has two distinct implementations: Serial and IPX. Each handles the core protocol differently at the transport layer.

### Serial Protocol Implementation

The serial protocol implementation uses a simple framing mechanism to delineate packets:

1. Each packet is wrapped with a special character (FRAMECHAR, 0x70)
2. If the FRAMECHAR appears in the data, it's escaped by doubling it
3. The receiving end reconstructs the original data by handling these escape sequences

```mermaid
flowchart TD
    subgraph "Serial Protocol"
        direction LR
        RAW["Raw Data<br>512 bytes max"] -->|"1. Escape FRAMECHAR<br>2. Add FRAMECHAR at end"| FRAMED["Framed Packet"]
        FRAMED -->|"Serial Transmission"| RECEIVED["Received Packet"]
        RECEIVED -->|"1. Remove FRAMECHAR at end<br>2. Unescape FRAMECHAR pairs"| DECODED["Decoded Data"]
    end
```

The serial protocol implementation includes these key functions:

- `WritePacket`: Frames the data with escape characters and transmits it
- `ReadPacket`: Reads from the serial port and handles the framing to extract the packet

Sources: [sersrc/SERSETUP.C:106-201]()

### IPX Protocol Implementation

The IPX protocol implementation leverages the existing IPX network protocol:

1. The packet data is wrapped in an IPX packet header
2. The IPX driver handles transmission and reception
3. The NetISR function processes the received IPX packets

The IPX implementation handles packets without additional framing since the IPX protocol already provides packet delineation.

Sources: [ipx/IPXSETUP.C:85-96]()

## Network Node Discovery

Before communication can occur, nodes must discover each other on the network. The discovery process differs between the serial and IPX implementations:

### Serial Connection Negotiation

The serial connection uses a simple handshake protocol to determine node roles:

```mermaid
sequenceDiagram
    participant NodeA as "Node A"
    participant NodeB as "Node B"
    
    NodeA->>NodeB: Send "ID<uniqueid>_0"
    NodeB->>NodeA: Send "ID<uniqueid>_0"
    NodeA->>NodeB: Send "ID<uniqueid>_1"
    NodeB->>NodeA: Send "ID<uniqueid>_1"
    NodeA->>NodeB: Send "ID<uniqueid>_2"
    NodeB->>NodeA: Send "ID<uniqueid>_2"
    
    Note over NodeA, NodeB: Compare IDs to determine player numbers
    
    NodeA->>NodeA: Set consoleplayer based on ID comparison
    NodeB->>NodeB: Set consoleplayer based on ID comparison
```

Sources: [sersrc/SERSETUP.C:246-355]()

### IPX Network Discovery

IPX networking uses broadcast packets to discover other nodes on the network:

1. Each node broadcasts setup packets containing its configuration
2. Nodes maintain a list of discovered nodes
3. Once all expected nodes are found, player numbers are assigned

Sources: [ipx/IPXSETUP.C:112-253]()

## Interrupt Service Routine

The Network Interrupt Service Routine (NetISR) is the core component that handles communication between DOOM and the network. It processes the commands set in the `doomcom` structure:

```mermaid
flowchart TD
    START["NetISR Called"] --> CHECK["Check doomcom.command"]
    
    CHECK -->|"CMD_SEND"| SEND["Send Packet to remotenode"]
    CHECK -->|"CMD_GET"| GET["Check for incoming packet"]
    
    GET -->|"Packet available"| FILL["Fill doomcom with packet data<br>Set remotenode to sender"]
    GET -->|"No packet"| NOPACKET["Set remotenode = -1"]
    
    FILL --> END
    NOPACKET --> END
    SEND --> END
    
    END["Return from ISR"]
```

For the serial implementation:
- During CMD_SEND: Frames and sends the packet over the serial connection
- During CMD_GET: Checks for complete packets, decodes, and returns

For the IPX implementation:
- During CMD_SEND: Sends the packet using the IPX protocol
- During CMD_GET: Retrieves packets from the IPX driver

Sources: [sersrc/SERSETUP.C:212-234](), [ipx/IPXSETUP.C:85-96]()

## Packet Format

While the network drivers handle different transport mechanisms, the actual game data format remains consistent. The packet data is stored in the `data` field of the `doomcom_t` structure, which can hold up to 512 bytes.

The internal structure of this data field is handled by the DOOM game engine itself rather than the network drivers. The drivers are only concerned with reliably transmitting these bytes between instances.

Sources: [sersrc/DOOMNET.H:48](), [ipx/DOOMNET.H:46]()

## Communication Constants

The protocol defines several important constants:

| Constant | Value | Description |
|----------|-------|-------------|
| MAXNETNODES | 8 | Maximum number of computers in a network game |
| MAXPLAYERS | 4 | Maximum number of players in a game |
| DOOMCOM_ID | 0x12345678 | Identifier for the doomcom structure |
| CMD_SEND | 1 | Send command code |
| CMD_GET | 2 | Get command code |
| FRAMECHAR | 0x70 | Frame delimiter character (Serial only) |
| MAXPACKET | 512 | Maximum packet size |

Sources: [sersrc/DOOMNET.H:12-19](), [ipx/DOOMNET.H:10-17](), [sersrc/SERSETUP.C:114-115]()

## Error Handling

Both implementations include error handling for various scenarios:

- Communication timeouts
- Invalid packets or framing errors
- Connection/disconnection detection
- Buffer overflow prevention

The `Error` function provides a clean way to terminate the connection in case of major errors.

Sources: [sersrc/SERSETUP.C:68-103](), [ipx/IPXSETUP.C:37-50]()

## Summary

DOOM's communication protocol is a simple, efficient system designed for low-latency gameplay. The protocol:

1. Uses a shared memory interface (`doomcom_t`) for communication between the game and network drivers
2. Provides consistent command interface (CMD_SEND/CMD_GET) across different network implementations
3. Supports different transport mechanisms (Serial and IPX) while maintaining the same logical interface
4. Uses interrupt-driven I/O for efficient communication
5. Includes mechanisms for node discovery and player number assignment

This design allowed DOOM to achieve responsive multiplayer gameplay even on the limited hardware and networking technology of the early 1990s.

---

