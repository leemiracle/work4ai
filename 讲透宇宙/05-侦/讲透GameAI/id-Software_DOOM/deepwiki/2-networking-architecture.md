<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · page 2 Networking Architecture · fetched 2026-11-12 -->

# Networking Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/DOOMNET.H
- sersrc/DOOMNET.H

</details>



## Purpose and Scope

This document describes the multiplayer networking architecture used in DOOM. It covers the common components, interfaces, and design principles that form the foundation of DOOM's networking capabilities. The architecture supports two distinct networking implementations: Serial/Modem and IPX, which share a common interface but have different underlying drivers.

For detailed information about the Serial/Modem implementation, see [Serial/Modem Networking System](#2.1).
For detailed information about the IPX implementation, see [IPX Networking System](#2.2).
For information about the communication protocol and packet formats, see [Communication Protocol](#3).

## High-Level Architecture Overview

DOOM's networking architecture follows a layered design that abstracts the network implementation details from the game engine. This allows the game to operate consistently regardless of whether players are connected via serial connections or IPX networks.

```mermaid
graph TD
    subgraph "Game Layer"
        DOOM["DOOM Game Engine"]
    end
    
    subgraph "Interface Layer"
        doomcom["doomcom_t Structure"]
    end
    
    subgraph "Network Layer"
        NetISR["NetISR Interrupt Handler"]
        subgraph "Network Implementation"
            Serial["Serial/Modem Driver"]
            IPX["IPX Driver"]
        end
    end
    
    DOOM <--> doomcom
    doomcom <--> NetISR
    NetISR <--> Serial
    NetISR <--> IPX
```

**Diagram: DOOM Networking Layered Architecture**

Sources: [sersrc/DOOMNET.H](), [ipx/DOOMNET.H]()

The architecture consists of:

1. **Game Layer**: The DOOM game engine that needs to send and receive multiplayer data
2. **Interface Layer**: The `doomcom_t` structure that serves as a shared memory interface between the game and network
3. **Network Layer**: 
   - The interrupt handler (`NetISR`) that processes network commands
   - Implementation-specific drivers (Serial/Modem or IPX) that handle the physical transmission of data

## The doomcom_t Interface

The `doomcom_t` structure is the central interface between the DOOM game engine and the networking layer. It is defined identically in both networking implementations and serves as a shared memory area for communication.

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

**Diagram: doomcom_t Structure Definition**

Sources: [sersrc/DOOMNET.H:21-49](), [ipx/DOOMNET.H:19-47]()

The `doomcom_t` structure contains:

1. **Identification and Control Fields**:
   - `id`: Identification value (constant `DOOMCOM_ID`, 0x12345678)
   - `intnum`: Interrupt number for communication
   - `command`: Command type (either `CMD_SEND` or `CMD_GET`)
   - `remotenode`: Target node for sending or source node when receiving
   - `datalength`: Length of the data in bytes

2. **Game Configuration Fields**:
   - `numnodes`: Total number of nodes in the network
   - `ticdup`: Tic duplication factor for slow networks
   - `extratics`: Whether to send backup tics
   - Game settings: `deathmatch`, `savegame`, `episode`, `map`, `skill`

3. **Player-Specific Fields**:
   - `consoleplayer`: Local player number (0-3)
   - `numplayers`: Total number of players
   - `angleoffset`: Screen view angle offset
   - `drone`: Whether this node is a drone (non-player)

4. **Data Buffer**:
   - `data`: 512-byte buffer for packet data

The structure is designed to serve both as the command interface and as the data transport mechanism between the game and the network driver.

Sources: [sersrc/DOOMNET.H:21-49](), [ipx/DOOMNET.H:19-47]()

## Network Communication Flow

The network communication in DOOM follows a specific pattern for sending and receiving data between game instances.

```mermaid
sequenceDiagram
    participant Game as "DOOM Game Engine"
    participant Interface as "doomcom_t"
    participant ISR as "NetISR"
    participant Driver as "Network Driver"
    participant Remote as "Remote Computer"

    Note over Game,Remote: Sending Data
    Game->>Interface: Set command = CMD_SEND
    Game->>Interface: Fill data buffer
    Game->>Interface: Set datalength
    Game->>Interface: Set remotenode
    Game->>ISR: Trigger interrupt
    ISR->>Interface: Read command
    ISR->>Interface: Read packet data
    ISR->>Driver: Send packet data
    Driver->>Remote: Transmit data

    Note over Game,Remote: Receiving Data
    Remote->>Driver: Send packet
    Driver->>ISR: Process incoming packet
    ISR->>Interface: Set command = CMD_GET
    ISR->>Interface: Fill data buffer
    ISR->>Interface: Set remotenode
    ISR->>Interface: Set datalength
    Game->>Interface: Read command
    Game->>Interface: Read packet data
```

**Diagram: DOOM Network Communication Flow**

Sources: [sersrc/DOOMNET.H:16-17](), [ipx/DOOMNET.H:14-15]()

The communication process:

1. **Sending Data**:
   - The game engine sets the `command` field to `CMD_SEND` (value: 1)
   - It fills the `data` buffer with the packet to send
   - It sets the `datalength` field to the size of the packet
   - It sets the `remotenode` field to specify the destination
   - It triggers the interrupt specified by `intnum`
   - The interrupt service routine (`NetISR`) reads the command and data
   - The network driver sends the packet to the remote computer

2. **Receiving Data**:
   - The network driver receives a packet from a remote computer
   - It notifies the interrupt service routine
   - The ISR sets the `command` field to `CMD_GET` (value: 2)
   - It fills the `data` buffer with the received packet
   - It sets the `remotenode` field to identify the source
   - It sets the `datalength` field to the size of the received packet
   - The game engine reads the data from the structure

## Networking Infrastructure Components

The networking architecture consists of several key components that work together to provide multiplayer functionality:

```mermaid
graph TD
    subgraph "Common Components"
        doomcom["doomcom_t Interface"]
        NetISR["NetISR Interrupt Handler"]
        DOOMNET["DOOMNET.C Interface Module"]
    end

    subgraph "Serial Implementation"
        SERSETUP["SERSETUP.C - Setup Program"]
        PORT["PORT.C - Serial Driver"]
    end

    subgraph "IPX Implementation"
        IPXSETUP["IPXSETUP.C - Setup Program"]
        IPXNET["IPXNET.C - IPX Driver"]
    end

    doomcom --- NetISR
    NetISR --- DOOMNET
    DOOMNET --- SERSETUP
    DOOMNET --- IPXSETUP
    SERSETUP --- PORT
    IPXSETUP --- IPXNET
```

**Diagram: DOOM Networking Component Relationships**

Sources: [sersrc/DOOMNET.H:53-59](), [ipx/DOOMNET.H:51-57]()

The networking infrastructure includes:

1. **Common Components**:
   - `doomcom_t`: The interface structure shared between all implementations
   - `NetISR`: The interrupt service routine that handles network communication
   - `DOOMNET.C`: The interface module between the network and the DOOM executable

2. **Serial Implementation Components**:
   - `SERSETUP.C`: Program for setting up serial or modem connections
   - `PORT.C`: Driver for serial port communication

3. **IPX Implementation Components**:
   - `IPXSETUP.C`: Program for setting up IPX network connections
   - `IPXNET.C`: Driver for IPX network communication

Each implementation provides the same functionality through the common interface but uses different hardware and protocols for the actual data transmission.

## Network Initialization Process

Both networking implementations follow a similar initialization process to establish connections and prepare for gameplay.

```mermaid
flowchart TD
    Start([Start]) --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> InitHardware["Initialize Hardware\n(Serial Port or IPX)"]
    InitHardware --> FindPlayers["Find/Connect to Other Players"]
    FindPlayers --> AllocateNodes["Allocate Node IDs"]
    AllocateNodes --> SetupDoomcom["Initialize doomcom Structure"]
    SetupDoomcom --> HookInterrupt["Hook Interrupt Vector"]
    HookInterrupt --> LaunchDoom["Launch DOOM Executable"]
    LaunchDoom --> GameLoop["Game Loop Running\n(Network Active)"]
    GameLoop --> Shutdown["Shutdown Network\nUnhook Interrupt"]
    Shutdown --> End([End])
```

**Diagram: DOOM Network Initialization Process**

Sources: [sersrc/DOOMNET.H:57-58](), [ipx/DOOMNET.H:55-56]()

The initialization process includes:

1. Parsing command-line arguments to determine network configuration
2. Initializing the appropriate hardware (serial port or IPX)
3. Finding and connecting to other players
4. Allocating node IDs to each player
5. Setting up the `doomcom` structure with appropriate values
6. Hooking the interrupt vector for the `NetISR` function
7. Launching the DOOM executable with appropriate parameters
8. Game loop running with active network communication
9. Shutting down the network and unhooking the interrupt when finished

## Design Principles

DOOM's networking architecture embodies several key design principles that were innovative for its time (1993):

| Design Principle | Implementation in DOOM |
|------------------|------------------------|
| **Abstraction** | The `doomcom_t` interface abstracts network details from the game engine |
| **Modularity** | Two separate network implementations share a common interface |
| **Asynchronous Communication** | Interrupt-based mechanism allows non-blocking network operations |
| **Shared Memory Interface** | `doomcom` structure serves as a shared memory area for efficient data transfer |
| **Consistent Multiplayer Experience** | Both implementations maintain the same gameplay experience |

Sources: [sersrc/DOOMNET.H](), [ipx/DOOMNET.H]()

## Constants and Limitations

The DOOM networking architecture has some built-in constants and limitations that are defined in the header files:

| Constant | Value | Description |
|----------|-------|-------------|
| `MAXNETNODES` | 8 | Maximum number of computers in a game |
| `MAXPLAYERS` | 4 | Maximum number of players |
| `DOOMCOM_ID` | 0x12345678 | Identification value for the doomcom structure |
| Data buffer size | 512 bytes | Maximum size of packet data |

Sources: [sersrc/DOOMNET.H:12-19](), [ipx/DOOMNET.H:10-17]()

These constants define the boundaries of DOOM's multiplayer capabilities, reflecting the hardware and bandwidth limitations of the era.

## Conclusion

DOOM's networking architecture represents a well-designed, modular system that provided multiplayer capabilities across different connection methods while maintaining a consistent interface for the game engine. The design principles of abstraction, modularity, and asynchronous communication allowed for an effective multiplayer experience despite the limited networking hardware and bandwidth available in the early 1990s.

For more detailed information about the specific implementations:
- See [Serial/Modem Networking System](#2.1) for details on serial and modem connections
- See [IPX Networking System](#2.2) for details on IPX networking
- See [Communication Protocol](#3) for information about the packet formats and protocol

---

