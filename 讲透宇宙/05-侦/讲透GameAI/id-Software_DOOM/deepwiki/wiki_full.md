# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- LICENSE.TXT
- README.TXT

</details>



This document provides an introduction to the DOOM source code, its historical significance, licensing, and high-level architecture. It serves as an entry point for understanding the codebase structure before diving into specific systems. For detailed information about the networking components, see [Networking Architecture](#2).

## Introduction to DOOM

DOOM is a groundbreaking first-person shooter game developed by id Software and originally released in 1993. The source code was released to the public in 1997, allowing developers to examine, modify, and learn from one of the most influential game engines in history.

The source code represents the original DOOM engine that powered DOOM and DOOM II, showcasing innovative techniques for 3D rendering, game physics, networking, and audio that were revolutionary for their time.

Sources: [README.TXT:1-9]()

## Source Code Release and Licensing

The DOOM source code was released on December 23, 1997, by John Carmack. It is licensed under the GNU General Public License version 2.0 (GPL-2.0), making it free software that can be used, modified, and shared for non-profit purposes as long as derivative works also adhere to the same license terms.

When initially released, the code was only configured to compile and run on Linux systems due to the original DOS version using a copyrighted sound library. However, the code was designed to be portable and has since been adapted to run on numerous platforms.

Sources: [README.TXT:1-19](), [README.TXT:80-81](), [LICENSE.TXT:1-341]()

## High-Level Architecture

### System Architecture Overview

```mermaid
graph TD
    subgraph "DOOM Engine Core"
        Renderer["Rendering System"]
        GameLogic["Game Logic"]
        Physics["Physics/Movement"]
        Sound["Sound System"]
        UserInput["User Input"]
    end

    subgraph "Resource Management"
        WADReader["WAD File Reader"]
        AssetManager["Game Assets"]
    end

    subgraph "Multiplayer"
        NetCode["Network Code"]
        SerialDriver["Serial/Modem Driver"]
        IPXDriver["IPX Network Driver"]
    end

    GameLogic --> Renderer
    GameLogic --> Physics
    GameLogic --> Sound
    UserInput --> GameLogic
    WADReader --> AssetManager
    AssetManager --> Renderer
    AssetManager --> Sound
    NetCode --> GameLogic
    SerialDriver --> NetCode
    IPXDriver --> NetCode
```

The DOOM engine is organized into several major systems that work together to create the game experience. The central component is the game logic, which orchestrates the interactions between rendering, physics, sound, and user input. The resource management system handles loading game assets from WAD files, while the multiplayer system enables networked gameplay through either serial connections or IPX networking.

Sources: [README.TXT:21-45]()

### Rendering Architecture

```mermaid
graph TD
    subgraph "BSP Tree Processing"
        BSPTree["Binary Space Partition Tree"]
        Subsector["Subsectors"]
    end

    subgraph "Rendering Pipeline"
        WallRenderer["Wall Rendering"]
        FloorRenderer["Floor/Ceiling Rendering"]
        SpriteRenderer["Sprite Rendering"]
    end

    subgraph "Visual Effects"
        Lighting["Lighting System"]
        TextureMapping["Texture Mapping"]
    end

    BSPTree --> Subsector
    Subsector --> WallRenderer
    Subsector --> FloorRenderer
    Subsector --> SpriteRenderer
    WallRenderer --> TextureMapping
    FloorRenderer --> TextureMapping
    SpriteRenderer --> TextureMapping
    TextureMapping --> Lighting
```

DOOM's rendering system uses a Binary Space Partition (BSP) tree to efficiently determine visible walls, floors, and ceilings from the player's perspective. The rendering pipeline processes walls, floors/ceilings, and sprites in sequence, applying texture mapping and lighting calculations. John Carmack noted that a more efficient approach would be to process everything in a subsector during a single traversal of the BSP tree.

Sources: [README.TXT:26-35]()

## Code Structure and Design Philosophy

DOOM's code was written in C and originally designed for DOS, though the released version was adapted for Linux. The codebase demonstrates several important design principles from early game development:

1. **Efficient rendering techniques** - Using horizontal and vertical lines of constant Z with fixed light shading per band.

2. **Binary Space Partition (BSP)** - Used for rendering but, as Carmack notes, could have been more thoroughly utilized for collision detection and line-of-sight calculations.

3. **Modular networking architecture** - Supporting both serial/modem connections and IPX networking through a common interface.

4. **Data-driven design** - Game content stored in WAD files that are loaded at runtime, separating code from data.

Sources: [README.TXT:21-45]()

## Original Developer's Retrospective

John Carmack provided valuable insights about the code design in the README file included with the source release. He noted several aspects that were well-conceived:

- The basic rendering concept using horizontal and vertical lines of constant Z with fixed light shading per band was "dead-on"

As well as areas he felt could have been improved:

- The rendering pipeline could be more efficient by collapsing walls, floors, and sprites processing into a single front-to-back BSP tree traversal
- Movement and line-of-sight checking could have used the BSP tree instead of the more complex line-based approach implemented
- Using polar coordinates for clipping was unnecessary in retrospect

These retrospective comments provide valuable lessons for game engine development, showing the evolution of Carmack's thinking that would later influence the design of Quake and other id Software games.

Sources: [README.TXT:21-45]()

## Suggested Projects

In the README file, Carmack suggested several projects that developers might undertake with the DOOM source code:

1. Port the code to different operating systems
2. Add new rendering features (transparency, look up/down, slopes)
3. Add new game features (weapons, jumping, ducking, flying)
4. Create internet-based multiplayer using packet servers or client/server architecture
5. Implement 3D acceleration

These suggestions have inspired countless DOOM source ports over the years, many of which have implemented these features and more.

Sources: [README.TXT:47-75]()

## Technical Limitations and Considerations

The original DOOM engine had several technical constraints that influenced its design:

- Fixed height walls and floors (no true 3D capabilities like bridges over corridors)
- 35Hz internal timebase
- Non-power-of-two texture sizes that can complicate hardware acceleration
- Walls composed of multiple textures

Understanding these limitations is important when working with the original code or developing source ports.

Sources: [README.TXT:60-65]()

---

# Page: Networking Architecture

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

# Page: Serial/Modem Networking System

# Serial/Modem Networking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sersrc/DOOMNET.C
- sersrc/DOOMNET.H
- sersrc/README.TXT

</details>



## Purpose and Scope

This document describes the Serial/Modem Networking System in DOOM, which enables multiplayer gameplay over direct serial connections or dial-up modems. The system provides a communication layer between DOOM instances running on different computers connected via serial cables or modems.

For information about LAN-based multiplayer using the IPX protocol, see [IPX Networking System](#2.2).

## Architecture Overview

The Serial/Modem Networking System uses a layered architecture to isolate the game logic from the low-level communication details. The main components communicate through a well-defined interface that uses the same structure for both serial and IPX networking.

```mermaid
graph TD
    subgraph "DOOM Game Engine"
        DoomGame["DOOM Game Logic"]
    end
    
    subgraph "Interface Layer"
        doomcom["doomcom_t Structure"]
    end
    
    subgraph "Driver Layer"
        NetISR["NetISR Interrupt Handler"]
        DoomNet["DOOMNET.C Interface"]
    end
    
    subgraph "Hardware Layer"
        PortDriver["PORT.C Serial Driver"]
        SerialPort["Serial Port/Modem Hardware"]
    end
    
    DoomGame <---> doomcom
    doomcom <---> NetISR
    NetISR <---> DoomNet
    DoomNet <---> PortDriver
    PortDriver <---> SerialPort
```

Sources: [sersrc/DOOMNET.H:21-49](), [sersrc/DOOMNET.C:17-20](), [sersrc/DOOMNET.C:65-124]()

## System Components

### DOOMNET Interface

The DOOMNET component serves as the interface between the DOOM game and the serial networking system. It manages the shared memory structure (`doomcom_t`) and handles the interrupt vector for communication.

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
    
    class LaunchDOOM {
        +void LaunchDOOM()
    }
    
    class NetISR {
        +void interrupt NetISR()
    }
    
    LaunchDOOM --> doomcom_t : initializes
    NetISR --> doomcom_t : reads/updates
```

The `doomcom_t` structure is the central communication mechanism between DOOM and the serial driver. It contains fields for:

- Connection management (`id`, `intnum`, `command`)
- Packet handling (`remotenode`, `datalength`, `data`)
- Game configuration (`numnodes`, `ticdup`, `extratics`, etc.)
- Player information (`consoleplayer`, `numplayers`, etc.)

Sources: [sersrc/DOOMNET.H:21-49](), [sersrc/DOOMNET.C:65-124]()

### Interrupt-Based Communication

The Serial Networking System uses interrupt-based communication to transfer data between the DOOM game and the network layer. This approach provides an efficient way to handle asynchronous communication without polling.

```mermaid
sequenceDiagram
    participant DOOM as DOOM Game
    participant doomcom as doomcom_t
    participant NetISR as NetISR
    participant SerialDriver as Serial Driver
    participant Remote as Remote Player
    
    Note over DOOM,doomcom: Sending Data
    DOOM->>doomcom: Set command = CMD_SEND
    DOOM->>doomcom: Fill data buffer
    DOOM->>doomcom: Set remotenode & datalength
    DOOM->>NetISR: Trigger interrupt (intnum)
    NetISR->>doomcom: Read command & data
    NetISR->>SerialDriver: Send packet
    SerialDriver->>Remote: Transmit data
    
    Note over Remote,DOOM: Receiving Data
    Remote->>SerialDriver: Send data
    SerialDriver->>NetISR: Process incoming packet
    NetISR->>doomcom: Set command = CMD_GET
    NetISR->>doomcom: Fill data buffer & length
    NetISR->>doomcom: Set remotenode
    DOOM->>doomcom: Poll and read data
```

Sources: [sersrc/DOOMNET.H:16-17](), [sersrc/DOOMNET.C:98-101]()

## Communication Protocol

The Serial Networking System uses a simple command-based protocol with two primary operations:

| Command | Value | Description |
|---------|-------|-------------|
| CMD_SEND | 1 | Send data to a remote node |
| CMD_GET | 2 | Get data received from a remote node |

When the DOOM game wants to send data, it:
1. Sets `doomcom.command` to `CMD_SEND`
2. Fills the `doomcom.data` buffer with packet data
3. Sets `doomcom.datalength` to the size of the data
4. Sets `doomcom.remotenode` to the destination node number
5. Triggers the interrupt specified by `doomcom.intnum`

When receiving data, the interrupt handler:
1. Sets `doomcom.command` to `CMD_GET`
2. Fills the `doomcom.data` buffer with received data
3. Sets `doomcom.datalength` to the size of the received data
4. Sets `doomcom.remotenode` to the source node number

Sources: [sersrc/DOOMNET.H:16-17](), [sersrc/DOOMNET.H:26-29]()

## Initialization Process

The Serial Networking System goes through a specific initialization sequence before gameplay can begin.

```mermaid
flowchart TD
    Start([Start]) --> ParseArgs["Parse Command Arguments"]
    ParseArgs --> SetupDoomcom["Initialize doomcom structure"]
    SetupDoomcom --> FindInterrupt["Find available interrupt vector"]
    FindInterrupt --> HookVector["Hook interrupt vector with NetISR"]
    HookVector --> PrepareArgs["Prepare DOOM arguments"]
    PrepareArgs --> LaunchGame["Launch DOOM executable"]
    LaunchGame --> GameLoop["Multiplayer Gameplay"]
    GameLoop --> UnhookVector["Restore original interrupt vector"]
    UnhookVector --> End([End])
```

The initialization process includes these key steps:

1. Initializing the `doomcom` structure with game settings
2. Finding an available interrupt vector (0x60-0x66)
3. Hooking the interrupt vector with the NetISR handler
4. Setting up command-line arguments for DOOM, including the memory address of the `doomcom` structure
5. Launching the DOOM executable

Sources: [sersrc/DOOMNET.C:65-124]()

## Technical Implementation Details

### Interrupt Vector Selection

The DOOMNET code automatically selects an available interrupt vector in the range 0x60-0x66:

```mermaid
flowchart LR
    Start([Start]) --> VectorSpec["Check for -vector parameter"]
    VectorSpec --> HasParam{"Parameter\nspecified?"}
    HasParam -->|Yes| UseSpecified["Use specified vector"]
    HasParam -->|No| ScanVectors["Scan vectors 0x60-0x66"]
    ScanVectors --> VectorFound{"Available\nvector found?"}
    VectorFound -->|Yes| UseFound["Use found vector"]
    VectorFound -->|No| UseDefault["Use 0x66 with warning"]
    UseSpecified --> SetVector["Set doomcom.intnum"]
    UseFound --> SetVector
    UseDefault --> SetVector
    SetVector --> HookISR["Hook interrupt with NetISR"]
    HookISR --> End([End])
```

The code first checks if a specific vector was specified with the `-vector` parameter. If not, it scans for available vectors in the range 0x60-0x66, looking for vectors that are either unused (NULL) or have a specific value (0xCF). If no available vector is found, it issues a warning and defaults to using vector 0x66.

Sources: [sersrc/DOOMNET.C:77-96]()

### Game Launch Process

The `LaunchDOOM` function prepares for DOOM execution by:
1. Setting up the `doomcom` structure
2. Hooking the interrupt vector
3. Building command-line arguments for DOOM
4. Spawning the DOOM executable with the `-net` parameter pointing to the `doomcom` structure

```mermaid
flowchart TD
    Start([Start]) --> SetupID["Set doomcom.id = DOOMCOM_ID"]
    SetupID --> SetupVector["Set up interrupt vector"]
    SetupVector --> BuildArgs["Build command-line arguments"]
    BuildArgs --> AddNetArg["Add -net parameter with doomcom address"]
    AddNetArg --> DetectExe["Detect DOOM executable"]
    DetectExe --> SpawnDoom["Spawn DOOM or DOOM2"]
    SpawnDoom --> WaitCompletion["Wait for DOOM completion"]
    WaitCompletion --> End([End])
```

Sources: [sersrc/DOOMNET.C:65-124]()

## Integration with DOOM

The DOOM game engine interacts with the Serial/Modem Networking System through the `doomcom_t` structure. When DOOM is launched with the `-net` parameter, it uses the provided memory address to access the `doomcom` structure.

The structure contains all necessary information for multiplayer gameplay:
- Number of players and nodes
- Console player index
- Game configuration (episode, map, skill, etc.)
- Network settings (ticdup, extratics, etc.)
- Communication buffer for sending/receiving data

When DOOM needs to send data to other players, it populates the `doomcom` structure and triggers the interrupt, allowing the NetISR handler to process the request and send the data over the serial connection.

Sources: [sersrc/DOOMNET.H:21-49](), [sersrc/DOOMNET.C:65-124]()

## Connection with Other Subsystems

The Serial/Modem Networking System requires additional components to function properly:

1. **Serial Port Driver** - Handles low-level communication with the serial hardware. For more details, see [Serial Port Driver](#2.1.1).

2. **Serial Connection Setup** - Manages the process of establishing connections between DOOM instances. For more details, see [Serial Connection Setup](#2.1.2).

The complete system allows DOOM players to enjoy multiplayer gaming over serial connections or modems, providing an alternative to the IPX-based LAN play option.

Sources: [sersrc/README.TXT:1-2]()

---

# Page: Serial Port Driver

# Serial Port Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sersrc/PORT.C
- sersrc/SERSETUP.H

</details>



## Introduction

The Serial Port Driver is a low-level component of DOOM's networking system that enables direct communication through the computer's serial port. It handles hardware detection, port initialization, data transmission, and interrupt-based I/O operations for multiplayer gameplay over serial connections or modems. This driver sits beneath the higher-level serial connection setup layer (see [Serial Connection Setup](#2.1.2)) and provides the fundamental communication capabilities required for DOOM's serial networking.

Sources: [sersrc/PORT.C:1-6](), [sersrc/SERSETUP.H:1-12]()

## Architecture Overview

The Serial Port Driver is designed around interrupt-driven I/O, supporting both 8250 and 16550 UART (Universal Asynchronous Receiver-Transmitter) chips commonly found in DOS-era PCs. The system uses circular buffer queues to manage incoming and outgoing data, with interrupt service routines handling the actual data transfer between these queues and the hardware.

### Serial Port Driver Architecture

```mermaid
flowchart TD
    subgraph "Higher Layers"
        SerialSetup["SERSETUP.C"]
        DoomNet["DOOMNET.C"]
    end

    subgraph "Serial Port Driver"
        InitPort["InitPort()"]
        GetUart["GetUart()"]
        ShutdownPort["ShutdownPort()"]
        
        subgraph "Data Queues"
            inque["inque (Input Queue)"]
            outque["outque (Output Queue)"]
            read_byte["read_byte()"]
            write_byte["write_byte()"]
        end
        
        subgraph "Interrupt Handlers"
            ISR_8250["isr_8250()"]
            ISR_16550["isr_16550()"]
            jump_start["jump_start()"]
        end
    end
    
    subgraph "Hardware"
        UART["UART (8250/16550)"]
        IRQ["IRQ Line"]
    end
    
    SerialSetup --> InitPort
    SerialSetup --> ShutdownPort
    DoomNet --> read_byte
    DoomNet --> write_byte
    
    InitPort --> GetUart
    InitPort --> ISR_8250
    InitPort --> ISR_16550
    
    read_byte --> inque
    write_byte --> outque
    outque --> jump_start
    
    ISR_8250 --> UART
    ISR_16550 --> UART
    UART --> ISR_8250
    UART --> ISR_16550
    IRQ --> ISR_8250
    IRQ --> ISR_16550
    
    jump_start --> UART
```

Sources: [sersrc/PORT.C:11-33](), [sersrc/SERSETUP.H:82-96]()

## Data Structures

### Queue System

The driver uses circular buffer queues to manage data. These are defined in the `que_t` structure:

```mermaid
classDiagram
    class que_t {
        +long head
        +long tail
        +unsigned char data[QUESIZE]
    }
    
    class "Global Variables" {
        +que_t inque
        +que_t outque
        +int uart
        +enum uart_type
        +int irq
        +int modem_status
        +int line_status
        +void interrupt (*oldirqvect)(void)
        +int irqintnum
        +int comport
        +int baudbits
    }
```

The queues operate on a simple principle:
- Data is added at the `head` position
- Data is removed from the `tail` position
- When `head` > `tail`, there is data available
- The queue can hold up to `QUESIZE` (2048) bytes

Sources: [sersrc/SERSETUP.H:84-90](), [sersrc/PORT.C:17-33]()

## Hardware Detection and Configuration

### UART Detection

The driver detects the type of UART (8250 or 16550) and its I/O address and IRQ through the `GetUart()` function. It handles both ISA and MCA bus architectures and supports custom port and IRQ specifications through command-line parameters.

```mermaid
flowchart TD
    Start["`GetUart() begins`"] --> CommandLine["`Check for -com parameters`"]
    CommandLine --> CheckBIOS["`Query BIOS for system type`"]
    CheckBIOS --> BIOSCheck{"`BIOS query successful?`"}
    BIOSCheck -- Yes --> SystemCheck{"`MCA system?`"}
    BIOSCheck -- No --> UseISA["`Use ISA defaults`"]
    SystemCheck -- Yes --> UseMCA["`Use MCA port/IRQ values`"]
    SystemCheck -- No --> UseISA
    UseISA --> CustomParams["`Check for custom -port/-irq parameters`"]
    UseMCA --> CustomParams
    CustomParams --> End["`Return with uart and irq values set`"]
```

Sources: [sersrc/PORT.C:35-90]()

### Port Initialization

The `InitPort()` function configures the serial port hardware for communication:

1. Calls `GetUart()` to determine the UART address and IRQ
2. Disables UART interrupts during setup
3. Sets the baud rate, line configuration (No parity, 8 data bits, 1 stop bit)
4. Configures the modem control register (sets DTR, RTS, and OUT2)
5. Detects if the UART is a 16550 type (with FIFO capabilities)
6. Clears any pending UART events
7. Hooks the appropriate interrupt vector based on UART type
8. Enables RX and TX interrupts at the UART level
9. Enables interrupts through the interrupt controller

Sources: [sersrc/PORT.C:92-222](), [sersrc/SERSETUP.H:23-81]()

## Interrupt Service Routines

The driver implements two different interrupt service routines (ISRs) depending on the detected UART type:

### ISR Handling Process

```mermaid
flowchart TD
    Interrupt["`Hardware Interrupt Triggered`"] --> ISRType{"`UART Type?`"}
    ISRType -- 8250 --> ISR8250["`isr_8250() called`"]
    ISRType -- 16550 --> ISR16550["`isr_16550() called`"]
    
    ISR8250 --> CheckIIR8250["`Check Interrupt ID Register`"]
    ISR16550 --> CheckIIR16550["`Check Interrupt ID Register`"]
    
    CheckIIR8250 --> InterruptType8250{"`Interrupt Type?`"}
    CheckIIR16550 --> InterruptType16550{"`Interrupt Type?`"}
    
    InterruptType8250 -- Transmit --> TX8250["`Process one byte for transmission`"]
    InterruptType8250 -- Receive --> RX8250["`Process one received byte`"]
    InterruptType8250 -- Other --> Other8250["`Handle other interrupt types`"]
    InterruptType8250 -- Done --> EOI8250["`Send EOI, return from interrupt`"]
    
    InterruptType16550 -- Transmit --> TX16550["`Process up to 16 bytes for transmission`"]
    InterruptType16550 -- Receive --> RX16550["`Process all available received bytes`"]
    InterruptType16550 -- Other --> Other16550["`Handle other interrupt types`"]
    InterruptType16550 -- Done --> EOI16550["`Send EOI, return from interrupt`"]
    
    TX8250 --> CheckIIR8250
    RX8250 --> CheckIIR8250
    Other8250 --> CheckIIR8250
    
    TX16550 --> CheckIIR16550
    RX16550 --> CheckIIR16550
    Other16550 --> CheckIIR16550
```

The main differences between the two ISRs:
- `isr_8250()` processes one byte at a time
- `isr_16550()` takes advantage of the 16550's FIFO capabilities:
  - Transmits up to 16 bytes at once
  - Receives multiple bytes until the FIFO is empty

Sources: [sersrc/PORT.C:277-404]()

## Data Flow

### Reading and Writing Data

The driver provides two main functions for interacting with the data queues:

1. `read_byte()`: Reads a byte from the input queue if available
2. `write_byte()`: Writes a byte to the output queue

```mermaid
sequenceDiagram
    participant HigherLayer as "Higher Layers"
    participant Queues as "Data Queues"
    participant ISR as "Interrupt Handlers"
    participant HW as "UART Hardware"
    
    Note over HigherLayer,HW: Receiving Data
    HW->>ISR: Hardware interrupt (RX data ready)
    ISR->>Queues: Add received byte to inque
    HigherLayer->>Queues: Call read_byte()
    Queues->>HigherLayer: Return data from inque
    
    Note over HigherLayer,HW: Sending Data
    HigherLayer->>Queues: Call write_byte(data)
    Queues->>Queues: Add data to outque
    HigherLayer->>ISR: Call jump_start() if needed
    ISR->>HW: Write first byte to UART
    HW->>ISR: Hardware interrupt (TX register empty)
    ISR->>Queues: Get next byte from outque
    ISR->>HW: Write next byte to UART
```

The `jump_start()` function is needed to initiate transmission by sending the first byte. After that, the interrupt-driven system takes over, with each completed transmission triggering an interrupt that processes the next byte.

Sources: [sersrc/PORT.C:254-426]()

## Port Shutdown

When serial communication is no longer needed, the `ShutdownPort()` function:

1. Disables UART interrupts
2. Clears modem control signals
3. Empties the receive buffer
4. Restores the original interrupt vector
5. Resets the serial port to default settings (9600 baud, no parity, 8 data bits, 1 stop bit)

Sources: [sersrc/PORT.C:223-253]()

## UART Register Map

The driver interacts with the UART through a set of registers at specific offsets from the base I/O address. The key registers and their functions are:

| Register Name | Offset | Purpose |
|---------------|--------|---------|
| Transmit Holding Register | 0x00 | Holds data to be transmitted |
| Receive Buffer Register | 0x00 | Contains received data |
| Interrupt Enable Register | 0x01 | Controls which conditions generate interrupts |
| Interrupt ID Register | 0x02 | Identifies which interrupt occurred |
| FIFO Control Register | 0x02 | Controls FIFO behavior (16550 only) |
| Line Control Register | 0x03 | Sets data format (bits, parity, stop bits) |
| Modem Control Register | 0x04 | Controls modem signals (RTS, DTR, etc.) |
| Line Status Register | 0x05 | Indicates transmit/receive status |
| Modem Status Register | 0x06 | Indicates modem signal states |

Sources: [sersrc/SERSETUP.H:23-80]()

## Command Line Parameters

The Serial Port Driver supports several command-line parameters for customization:

| Parameter | Purpose |
|-----------|---------|
| `-com2`, `-com3`, `-com4` | Selects which COM port to use (default is COM1) |
| `-port <address>` | Specifies a custom I/O port address (in hex, e.g., `-port 0x3f8`) |
| `-irq <number>` | Specifies a custom IRQ number |
| `-8250` | Forces the driver to use 8250 UART mode even if a 16550 is detected |

Sources: [sersrc/PORT.C:42-87](), [sersrc/PORT.C:139-159]()

## Integration with Higher Layers

The Serial Port Driver is used by higher-level components in the DOOM networking architecture:

```mermaid
flowchart TD
    DOOM["DOOM Game"] --> DoomNet["DOOMNET.C - Network Interface"]
    DoomNet --> SerSetup["SERSETUP.C - Connection Setup"]
    SerSetup --> SerPort["PORT.C - Serial Port Driver"]
    SerPort --> Hardware["PC Serial Hardware"]
    
    subgraph "This Document's Scope"
        SerPort
    end
```

The driver provides the low-level foundation for serial communication, while the higher layers handle connection establishment, network protocol, and game integration.

Sources: [sersrc/PORT.C:1-6]()

---

# Page: Serial Connection Setup

# Serial Connection Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- sersrc/SERSETUP.C
- sersrc/SERSTR.H
- sersrc/SER_FRCH.H

</details>



## Purpose and Scope

This document details the serial connection setup system used by DOOM's multiplayer networking architecture. It covers the initialization, configuration, and establishment of serial and modem connections between two DOOM instances, enabling multiplayer gameplay over serial cables or telephone lines. For information about the low-level serial port communication implementation, see [Serial Port Driver](#2.1.1). For details about the IPX networking system, see [IPX Networking System](#2.2).

## Overview

The Serial Connection Setup system serves as the initialization and connection management component of DOOM's serial networking functionality. It establishes communications between two DOOM instances, negotiates player roles, and then launches the DOOM executable with the appropriate configuration for multiplayer gameplay.

```mermaid
flowchart TD
    subgraph "Serial Connection Setup"
        direction TB
        init["Initialize Port"]
        mode{"Connection Mode?"}
        dial["Dial Remote"]
        answer["Answer Call"]
        connect["Connection Negotiation"]
        launch["Launch DOOM"]
    end

    init --> mode
    mode -->|"Dial (-dial)"| dial
    mode -->|"Answer (-answer)"| answer
    mode -->|"Direct Serial"| connect
    dial --> connect
    answer --> connect
    connect --> launch

    classDef proc fill:#ddd,stroke:#333
    class init,dial,answer,connect,launch proc
```

Sources: [sersrc/SERSETUP.C:613-679]()

## System Components

The Serial Connection Setup system consists of several key components that work together to establish and maintain the multiplayer connection.

```mermaid
graph TD
    subgraph "Serial Connection Setup"
        sersetup["SERSETUP.C<br>Main Control Flow"]
        modemcfg["MODEM.CFG<br>Configuration File"]
        cmdline["Command-line<br>Parameters"]
        strings["String Tables<br>(SERSTR.H/SER_FRCH.H)"]
    end
    
    subgraph "External Systems"
        port["PORT.C<br>Serial Port Driver"]
        doomnet["DOOMNET.C<br>DOOM Interface"]
        doom["DOOM.EXE/DOOM2.EXE"]
        hardware["Physical Hardware<br>(Serial Port/Modem)"]
    end
    
    cmdline --> sersetup
    modemcfg --> sersetup
    strings --> sersetup
    
    sersetup --> port
    port --> hardware
    sersetup --> doomnet
    doomnet --> doom
```

Sources: [sersrc/SERSETUP.C:1-22](), [sersrc/SERSTR.H:1-22](), [sersrc/SER_FRCH.H:1-26]()

## Connection Modes

The system supports three primary connection modes:

1. **Direct Serial Connection**: Direct computer-to-computer connection via null-modem cable
2. **Dial-Out Mode**: Initiates a modem call to another DOOM player
3. **Answer Mode**: Waits for and answers an incoming modem call

The connection mode is determined by command-line parameters:

| Parameter | Description |
|-----------|-------------|
| `-dial <number>` | Dials the specified phone number |
| `-answer` | Waits for and answers an incoming call |
| *(none)* | Assumes direct serial connection |

```mermaid
sequenceDiagram
    participant User as "User"
    participant SerSetup as "SERSETUP.C"
    participant Modem as "Modem"
    participant Remote as "Remote Player"
    
    alt Dial Mode
        User->>SerSetup: Launch with -dial parameter
        SerSetup->>Modem: Send startup command
        Modem-->>SerSetup: OK response
        SerSetup->>Modem: ATDT<number>
        Modem-->>SerSetup: CONNECT response
        SerSetup->>Remote: Begin connection negotiation
    else Answer Mode
        User->>SerSetup: Launch with -answer parameter
        SerSetup->>Modem: Send startup command
        Modem-->>SerSetup: OK response
        Remote->>Modem: Incoming call
        Modem-->>SerSetup: RING response
        SerSetup->>Modem: ATA command
        Modem-->>SerSetup: CONNECT response
        SerSetup->>Remote: Begin connection negotiation
    else Direct Serial
        User->>SerSetup: Launch without modem parameters
        SerSetup->>Remote: Begin connection negotiation directly
    end
```

Sources: [sersrc/SERSETUP.C:491-530](), [sersrc/SERSETUP.C:651-669]()

## Modem Configuration

When using a modem, the system reads configuration settings from a `MODEM.CFG` file, which contains:

1. Modem initialization string (startup command)
2. Modem shutdown string (command to disconnect)
3. Baud rate setting

```mermaid
graph TD
    subgraph "Modem Configuration Process"
        read["ReadModemCfg()"]
        cfg["MODEM.CFG<br>File"]
        startvar["startup[]<br>Initialization Command"]
        shutvar["shutdown[]<br>Shutdown Command"]
        baudvar["baudrate[]<br>Baud Rate Setting"]
        setbaud["Set baudbits<br>Based on Baud Rate"]
    end
    
    read --> cfg
    cfg --> startvar
    cfg --> shutvar
    cfg --> baudvar
    baudvar --> setbaud
```

Sources: [sersrc/SERSETUP.C:462-482]()

## Baud Rate Configuration

The serial port can be configured for different baud rates either through the `MODEM.CFG` file or by command-line parameters, which override the configuration file.

| Parameter | Baud Rate | Internal Value (`baudbits`) |
|-----------|-----------|----------------------------|
| `-9600`   | 9600      | 0x0c                       |
| `-14400`  | 14400     | 0x08 (default)             |
| `-19200`  | 19200     | 0x06                       |
| `-38400`  | 38400     | 0x03                       |
| `-57600`  | 57600     | 0x02                       |
| `-115200` | 115200    | 0x01                       |

Sources: [sersrc/SERSETUP.C:648-662]()

## Connection Negotiation Protocol

One of the most critical components of the Serial Connection Setup is the connection negotiation protocol, which determines which player is "Player 1" (console player 0) and which is "Player 2" (console player 1).

```mermaid
sequenceDiagram
    participant C1 as "Computer 1"
    participant C2 as "Computer 2"
    
    Note over C1,C2: Both generate unique ID strings
    
    loop Until Connection Established
        C1->>C2: Send "ID<idstring>_<stage>"
        C2->>C1: Send "ID<idstring>_<stage>"
        
        Note over C1,C2: Update stage based on received messages
    end
    
    Note over C1,C2: Compare ID strings lexicographically
    
    alt Computer 1's ID < Computer 2's ID
        Note over C1: Sets consoleplayer = 0 (Player 1)
        Note over C2: Sets consoleplayer = 1 (Player 2)
    else Computer 1's ID > Computer 2's ID
        Note over C1: Sets consoleplayer = 1 (Player 2)
        Note over C2: Sets consoleplayer = 0 (Player 1)
    end
```

The protocol follows these steps:

1. Each computer generates a unique ID string (based on system time and interrupt table values)
2. Each computer sends its ID with a stage number (starting at 0)
3. When a computer receives an ID from the other computer, it increments its own stage
4. The process continues until both computers reach stage 2
5. The computer with the lexicographically smaller ID becomes Player 1 (consoleplayer = 0)

The ID string format is: `ID<6-digit-number>_<stage>`

Sources: [sersrc/SERSETUP.C:247-355]()

## Packet Framing Mechanism

The Serial Connection Setup uses a simple packet framing mechanism to distinguish between packets in the data stream.

```mermaid
graph LR
    subgraph "Packet Format"
        content["Data Content"]
        frame["FRAMECHAR (0x70)"]
    end
    
    subgraph "Escape Mechanism"
        escchar["FRAMECHAR (0x70)"]
        literal["FRAMECHAR (0x70)<br>Literal Data"]
    end
    
    content --> frame
    escchar --> literal
    
    subgraph "Functions"
        read["ReadPacket()"]
        write["WritePacket()"]
    end
```

The framing mechanism works as follows:

1. Each packet ends with a `FRAMECHAR` (0x70) delimiter
2. To include a literal `FRAMECHAR` in the packet data, it's escaped by sending two consecutive `FRAMECHAR` values
3. `ReadPacket()` processes the incoming bytes and assembles complete packets
4. `WritePacket()` handles the framing and escaping when sending data

Sources: [sersrc/SERSETUP.C:113-201]()

## Network ISR (Interrupt Service Routine)

The system uses a software interrupt to handle communication between the game and the networking code. The `NetISR` function is installed as an interrupt handler and processes commands from the game:

```mermaid
graph TD
    subgraph "Interrupt Service Routine"
        isr["NetISR()"]
        check{"Command?"}
        send["WritePacket()"]
        recv["ReadPacket()"]
        set["Set doomcom data"]
    end
    
    isr --> check
    check -->|"CMD_SEND"| send
    check -->|"CMD_GET"| recv
    recv --> set
    
    subgraph "External Interface"
        doomcom["doomcom_t<br>Shared Structure"]
    end
    
    doomcom --> isr
    isr --> doomcom
```

The `NetISR` function:
1. Checks the command in the `doomcom` structure
2. For `CMD_SEND`, calls `WritePacket()` with the data in the `doomcom` structure
3. For `CMD_GET`, calls `ReadPacket()` and, if a packet is received, fills the `doomcom` structure with the data

Sources: [sersrc/SERSETUP.C:211-234]()

## Modem Communication

For modem-based connections, the system provides functions for sending commands to the modem and processing responses.

```mermaid
sequenceDiagram
    participant SerSetup as "SERSETUP.C"
    participant Buffer as "Serial Buffer"
    participant Modem as "Modem Hardware"
    
    par ModemCommand
        SerSetup->>SerSetup: ModemCommand("ATZ")
        SerSetup->>Buffer: write_buffer("A")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("T")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("Z")
        Buffer->>Modem: Send byte
        SerSetup->>SerSetup: Delay 100ms
        SerSetup->>Buffer: write_buffer("\r")
        Buffer->>Modem: Send byte
    and ModemResponse
        SerSetup->>SerSetup: ModemResponse("OK")
        loop Until "OK" received
            Modem->>Buffer: Send response bytes
            Buffer->>SerSetup: read_byte()
            SerSetup->>SerSetup: Accumulate bytes in response buffer
            SerSetup->>SerSetup: Check for match with expected response
        end
    end
```

Key modem-related functions:
1. `ModemCommand()`: Sends a command to the modem, character by character with delays
2. `ModemResponse()`: Waits for a specific response from the modem

Sources: [sersrc/SERSETUP.C:366-429]()

## Error Handling

The system includes comprehensive error handling to gracefully handle various failure scenarios:

1. Clean modem disconnection when errors occur
2. Timeout handling during connection attempts
3. User abort handling (via Escape key)
4. Error reporting for configuration issues

Sources: [sersrc/SERSETUP.C:67-103](), [sersrc/SERSETUP.C:28-32]()

## Initialization and Launch Process

The complete initialization and launch process follows these steps:

```mermaid
flowchart TD
    start["main()"] --> args["Process Command-line Arguments"]
    args --> resp["Process Response File (if any)"]
    resp --> setbaud["Set Baud Rate"]
    setbaud --> init["InitPort()"]
    init --> mode{"Connection Mode"}
    
    mode -->|"Dial"| dial["Dial Remote System"]
    mode -->|"Answer"| answer["Answer Incoming Call"]
    mode -->|"Direct"| connect
    
    dial --> connect["Connect() - Negotiate Player Roles"]
    answer --> connect
    
    connect --> launch["LaunchDOOM()"]
    launch --> cleanup["Error(NULL) - Clean Exit"]
    
    subgraph "External"
        doom["DOOM.EXE/DOOM2.EXE"]
    end
    
    launch --> doom
```

Sources: [sersrc/SERSETUP.C:613-679]()

## Internationalization Support

The Serial Connection Setup system includes internationalization support for French language through string tables:

1. English strings defined in `SERSTR.H`
2. French strings defined in `SER_FRCH.H`

The system is configured to use the French strings by including `SER_FRCH.H` instead of `SERSTR.H` in the main source file.

Sources: [sersrc/SERSTR.H:1-22](), [sersrc/SER_FRCH.H:1-26](), [sersrc/SERSETUP.C:4-5]()

## Command-Line Parameters

The system supports various command-line parameters to configure the connection:

| Parameter | Description |
|-----------|-------------|
| `-dial <number>` | Dials the specified phone number |
| `-answer` | Waits for and answers an incoming call |
| `-9600`, `-14400`, etc. | Sets the baud rate |
| `-player1`, `-player2` | Forces the local system to be a specific player (overrides automatic negotiation) |
| `@<file>` | Reads parameters from a response file |

Sources: [sersrc/SERSETUP.C:268-272](), [sersrc/SERSETUP.C:537-602](), [sersrc/SERSETUP.C:651-669]()

## Network Configuration

The system sets up the following network configuration for DOOM:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ticdup` | 1 | Number of duplicate packets to send (reliability) |
| `extratics` | 0 | Number of extra tics to buffer (reduces latency effects) |
| `numnodes` | 2 | Number of nodes in the network (always 2 for serial) |
| `numplayers` | 2 | Number of players in the game |
| `drone` | 0 | Whether this node is a drone (non-player) |

Sources: [sersrc/SERSETUP.C:621-625]()

---

# Page: IPX Networking System

# IPX Networking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/DOOMNET.C
- ipx/DOOMNET.H
- ipx/README

</details>



## Purpose and Scope

This document provides a comprehensive overview of DOOM's IPX networking system, which enables multiplayer gameplay over local area networks (LANs) using the IPX protocol. This system was one of two multiplayer networking options in DOOM, providing faster gameplay for LAN environments compared to the modem/serial connection alternative. For information about the Serial/Modem networking capabilities, see [Serial/Modem Networking System](#2.1).

The IPX networking system allowed up to 4 players to connect over a LAN, providing relatively low-latency gameplay for the era, making DOOM one of the first games to popularize networked multiplayer first-person shooting games.

Sources: [ipx/README](), [ipx/DOOMNET.H:10-11]()

## System Architecture Overview

```mermaid
graph TD
    subgraph "DOOM Game"
        DOOM["DOOM.EXE/DOOM2.EXE"]
    end
    
    subgraph "IPX Network System"
        doomcom["doomcom_t Interface"]
        NetISR["NetISR Interrupt Handler"]
        IPXSETUP["IPXSETUP.C - Setup Program"]
        DOOMNET["DOOMNET.C - DOOM Interface"]
        IPXNET["IPXNET.C - Protocol Driver"]
    end
    
    subgraph "Hardware Layer"
        IPXProtocol["DOS IPX API"]
        NIC["Network Interface Card"]
    end
    
    DOOM <--> doomcom
    doomcom <--> NetISR
    NetISR <--> DOOMNET
    DOOMNET <--> IPXSETUP
    IPXSETUP <--> IPXNET
    IPXNET <--> IPXProtocol
    IPXProtocol <--> NIC
```

The IPX Networking System follows a layered architecture that separates game logic from network implementation. The system begins with the IPXSETUP program that configures the network, establishes connections with other players, and launches DOOM with appropriate networking parameters. Communication between DOOM and the network driver occurs through an interrupt-based mechanism using a shared memory structure called `doomcom_t`.

Sources: [ipx/DOOMNET.C:39-73](), [ipx/DOOMNET.H:19-47]()

## Core Components

### doomcom_t Interface

The `doomcom_t` structure serves as the critical interface between DOOM and the networking layer. It contains all the information needed for network communication and game configuration.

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

The structure serves multiple purposes:
- Identifies the communication interface with a specific ID (DOOMCOM_ID)
- Contains commands for sending/receiving data
- Specifies game parameters (episode, map, skill, etc.)
- Provides player configuration details
- Includes a buffer for packet data

Sources: [ipx/DOOMNET.H:19-47]()

### Communication Commands and Constants

The IPX networking system uses a simple command protocol with two primary commands:

| Command | Value | Description |
|---------|-------|-------------|
| CMD_SEND | 1 | Send data to another node |
| CMD_GET | 2 | Get data from another node |

Other important constants include:

| Constant | Value | Description |
|----------|-------|-------------|
| DOOMCOM_ID | 0x12345678l | Identifier for the doomcom interface |
| MAXNETNODES | 8 | Maximum computers in a game |
| MAXPLAYERS | 4 | Maximum players (excluding drones) |

Sources: [ipx/DOOMNET.H:10-17]()

## Network Implementation

### Interrupt-Based Communication

The IPX networking system uses an interrupt-based approach to handle network communication. This allows DOOM to focus on game logic while network communication occurs asynchronously.

```mermaid
sequenceDiagram
    participant DOOM as "DOOM.EXE"
    participant doomcom as "doomcom_t"
    participant ISR as "NetISR"
    participant IPX as "IPX Driver"
    
    Note over DOOM,IPX: Initialization
    DOOM->>doomcom: Set game parameters
    DOOM->>ISR: Hook interrupt vector
    
    Note over DOOM,IPX: Sending Data
    DOOM->>doomcom: Set command = CMD_SEND
    DOOM->>doomcom: Fill data buffer
    DOOM->>doomcom: Set remotenode
    DOOM->>ISR: Trigger interrupt
    ISR->>IPX: Forward packet
    
    Note over DOOM,IPX: Receiving Data
    IPX->>ISR: Packet received
    ISR->>doomcom: Set command = CMD_GET
    ISR->>doomcom: Fill data buffer
    ISR->>doomcom: Set remotenode
    DOOM->>doomcom: Read received data
```

The interrupt service routine (NetISR) is installed during initialization and acts as the intermediary between DOOM and the network driver. It processes commands from DOOM and handles incoming network packets.

Sources: [ipx/DOOMNET.C:40-73](), [ipx/DOOMNET.H:51-57]()

### DOOM Launch Process

The `LaunchDOOM` function in DOOMNET.C handles setting up the network communication and launching the DOOM executable:

```mermaid
flowchart TD
    Start["LaunchDOOM()"] --> SetID["Set doomcom.id = DOOMCOM_ID"]
    SetID --> HookInt["Hook interrupt vector"]
    HookInt --> BuildArgs["Build command line arguments"]
    BuildArgs --> AddNetArg["Add -net parameter with doomcom address"]
    AddNetArg --> CheckDoom2["Check for doom2.exe"]
    CheckDoom2 -->|Found| LaunchDoom2["Launch doom2.exe"]
    CheckDoom2 -->|Not found| LaunchDoom1["Launch doom.exe"]
    LaunchDoom2 --> PrintReturn["Print return message"]
    LaunchDoom1 --> PrintReturn
    PrintReturn --> End["End LaunchDOOM()"]
```

Key steps in the launch process:
1. Initialize the `doomcom` structure with a specific ID
2. Hook the interrupt vector to install the NetISR routine
3. Build command-line arguments for DOOM, adding the `-net` parameter with the address of the `doomcom` structure
4. Launch either DOOM or DOOM2 depending on which executable is available
5. Print a return message when DOOM exits

Sources: [ipx/DOOMNET.C:39-73]()

## Integration with DOOM

### Network Parameter Passing

DOOM and the IPX networking system communicate through a memory-sharing approach:

1. The IPX setup program initializes the `doomcom` structure
2. The structure's memory address is passed to DOOM using the `-net` command-line parameter
3. DOOM uses this memory address to read and write network data

```mermaid
graph TD
    subgraph "IPXSETUP.EXE"
        Init["Initialize doomcom"]
        Hook["Hook interrupt"]
        LaunchDOOM["Launch DOOM with -net parameter"]
    end
    
    subgraph "DOOM.EXE/DOOM2.EXE"
        ParseArgs["Parse -net parameter"]
        UseNet["Access doomcom structure"]
        Game["Game loop"]
    end
    
    Init --> Hook
    Hook --> LaunchDOOM
    LaunchDOOM --> ParseArgs
    ParseArgs --> UseNet
    UseNet --> Game
    
    Game -->|"Send/Get data"| doomcom["doomcom_t (shared memory)"]
    doomcom -->|"Process data"| NetISR["NetISR interrupt handler"]
```

The memory address of the `doomcom` structure is converted to a string and passed as a command-line argument, allowing DOOM to locate and use the structure for network communication.

Sources: [ipx/DOOMNET.C:55-61]()

### Game Configuration Parameters

The `doomcom` structure contains several fields for configuring the multiplayer game:

| Field | Description |
|-------|-------------|
| numnodes | Total number of computers in the game (console is always node 0) |
| ticdup | Controls packet duplication for slow networks (1 = no duplication, 2-5 = duplication) |
| extratics | Whether to send backup tics in each packet (1 = send backup) |
| deathmatch | Game mode flag (1 = deathmatch) |
| savegame | Savegame slot (-1 = new game, 0-5 = load savegame) |
| episode | Episode number (1-3) |
| map | Map number (1-9) |
| skill | Skill level (1-5) |
| consoleplayer | Local player number (0-3) |
| numplayers | Total number of players (1-4) |
| angleoffset | Screen position adjustment (1 = left, 0 = center, -1 = right) |
| drone | Whether this is a drone (1 = drone) |

These parameters must be set before launching DOOM and determine the game configuration for the multiplayer session.

Sources: [ipx/DOOMNET.H:25-43](), [ipx/DOOMNET.C:20-38]()

## Network Data Processing

### Packet Structure

The IPX networking system uses a simple packet structure defined within the `doomcom_t` structure:

```mermaid
classDiagram
    class Packet {
        +command (CMD_SEND/CMD_GET)
        +remotenode (destination node)
        +datalength (packet size)
        +data[512] (payload)
    }
```

When DOOM needs to send data, it:
1. Sets the `command` field to CMD_SEND
2. Sets `remotenode` to the destination node number
3. Fills the `data` buffer with the packet content
4. Sets `datalength` to the size of the packet
5. Triggers the interrupt to send the packet

For receiving data, the NetISR:
1. Sets the `command` field to CMD_GET
2. Sets `remotenode` to the source node number
3. Fills the `data` buffer with the received packet
4. Sets `datalength` to the size of the received packet

Sources: [ipx/DOOMNET.H:25-47]()

## Integration with the IPX Protocol

The IPX networking system interfaces with the IPX protocol through DOS interrupt calls, allowing it to communicate with other computers on the local network. This functionality is implemented in the IPXNET.C file (not provided in the excerpts) and is referenced by the setup program.

For detailed information about the low-level implementation of the IPX protocol driver, see [IPX Protocol Driver](#2.2.1). For information about how IPX network connections are established between DOOM instances, see [IPX Network Setup](#2.2.2).

## Technical Considerations

### Memory Management

The IPX networking system uses direct memory addressing and interrupt hooking, which were common techniques for DOS applications. The system:

1. Allocates the `doomcom` structure in memory
2. Hooks an interrupt vector for communication
3. Passes the memory address to DOOM
4. Restores the original interrupt vector when done

This approach allowed for efficient communication between separate processes in the limited DOS environment.

Sources: [ipx/DOOMNET.C:50-53](), [ipx/DOOMNET.H:51-53]()

### Platform Dependencies

The IPX networking system is heavily dependent on DOS-specific functionality:

- Uses DOS interrupt vectors for communication
- Accesses memory directly using segment/offset addressing
- Uses DOS-specific functions for process spawning
- Relies on the IPX protocol which was primarily available on DOS systems

These dependencies limited the portability of the networking code to other platforms and required significant reworking for later ports of DOOM.

Sources: [ipx/DOOMNET.C:5-8](), [ipx/DOOMNET.C:50-52]()

## Conclusion

The IPX Networking System represented an innovative approach to multiplayer gaming for its time, enabling DOOM players to connect over local area networks for fast-paced action. The system's architecture with its layered approach and memory-sharing interface provides an interesting glimpse into early networked game design.

The use of interrupt-driven communication and direct memory access allowed for efficient performance on the limited hardware of the era, while the separation of concerns between game logic and network implementation created a modular design that could support multiple networking options.

For details on how the IPX connections are established and managed, see [IPX Network Setup](#2.2.2). For information about the low-level IPX protocol implementation, see [IPX Protocol Driver](#2.2.1).

---

# Page: IPX Protocol Driver

# IPX Protocol Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/IPXNET.C
- ipx/IPXNET.H

</details>



## Purpose and Scope

This document details the low-level IPX (Internetwork Packet Exchange) protocol driver implementation in DOOM. The IPX Protocol Driver is responsible for handling network communications over Local Area Networks (LANs) for multiplayer gameplay. This component provides the interface between DOOM's networking code and the underlying IPX protocol provided by DOS.

For information about how IPX network connections are established between DOOM instances, see [IPX Network Setup](#2.2.2). For an overview of the entire IPX networking system, see [IPX Networking System](#2.2).

Sources: [ipx/IPXNET.C:12-20](), [ipx/IPXNET.H:1-2]()

## Architecture Overview

The IPX Protocol Driver implements a packet-based communication system that allows DOOM instances to exchange data over an IPX network. It provides functions for initializing the network connection, sending and receiving packets, and managing network resources.

```mermaid
flowchart TD
    DOOM["DOOM Game Engine"] --> doomcom["doomcom_t Interface"]
    doomcom --> IPXDriver["IPX Protocol Driver (IPXNET.C)"]
    IPXDriver --> DOSIPX["DOS IPX API (int 0x2F)"]
    DOSIPX --> Network["Network Hardware"]

    subgraph "IPX Driver Components"
        InitNetwork["InitNetwork()"]
        GetPacket["GetPacket()"]
        SendPacket["SendPacket()"]
        ShutdownNetwork["ShutdownNetwork()"]
    end

    IPXDriver --> InitNetwork
    IPXDriver --> GetPacket
    IPXDriver --> SendPacket
    IPXDriver --> ShutdownNetwork
```

The driver interfaces with the DOS IPX API using software interrupts, manages packet buffers, and implements both synchronous and asynchronous communication with other DOOM instances on the network.

Sources: [ipx/IPXNET.C:79-147](), [ipx/IPXNET.C:150-162](), [ipx/IPXNET.C:165-205](), [ipx/IPXNET.C:214-293]()

## Key Data Structures

### Packet and Network Structures

The IPX Protocol Driver uses several custom data structures to manage network communication:

```mermaid
classDiagram
    class packet_t {
        ECB ecb
        IPXPacket ipx
        long time
        doomdata_t data
    }

    class ECB {
        WORD Link[2]
        WORD ESRAddress[2]
        BYTE InUseFlag
        BYTE CompletionCode
        WORD ECBSocket
        BYTE IPXWorkspace[4]
        BYTE DriverWorkspace[12]
        BYTE ImmediateAddress[6]
        WORD FragmentCount
        WORD fAddress[2]
        WORD fSize
        WORD f2Address[2]
        WORD f2Size
    }

    class IPXPacket {
        WORD PacketCheckSum
        WORD PacketLength
        BYTE PacketTransportControl
        BYTE PacketType
        BYTE dNetwork[4]
        BYTE dNode[6]
        BYTE dSocket[2]
        BYTE sNetwork[4]
        BYTE sNode[6]
        BYTE sSocket[2]
    }

    class nodeadr_t {
        BYTE node[6]
    }

    class localadr_t {
        BYTE network[4]
        BYTE node[6]
    }

    packet_t --> ECB
    packet_t --> IPXPacket
    packet_t --> "doomdata_t"
```

- **packet_t**: The main packet structure containing the ECB, IPX header, timestamp, and game data
- **ECB** (Event Control Block): Used by the IPX API to manage packet transmission and reception
- **IPXPacket**: Contains the IPX protocol header with source and destination information
- **nodeadr_t**: Represents a node (machine) address on the IPX network
- **localadr_t**: Contains both network and node addresses for the local machine

Sources: [ipx/IPXNET.H:31-89](), [ipx/IPXNET.C:22-28]()

### Global State

The driver maintains several global variables to track network state:

| Variable | Type | Purpose |
|----------|------|---------|
| `packets[]` | `packet_t[NUMPACKETS]` | Array of packet buffers for sending/receiving |
| `nodeadr[]` | `nodeadr_t[MAXNETNODES+1]` | Array of node addresses (first is local, last is broadcast) |
| `remoteadr` | `nodeadr_t` | Address of the remote node for the current packet |
| `localadr` | `localadr_t` | Local machine's network address |
| `IPX` | `void far (*)()` | Function pointer to the IPX API entry point |
| `localtime` | `long` | Timestamp for outgoing packets |
| `remotetime` | `long` | Timestamp from the most recently received packet |

Sources: [ipx/IPXNET.C:22-35](), [ipx/IPXNET.H:95-99]()

## IPX API Interface Functions

The driver provides several low-level functions that interface with the IPX API:

```mermaid
flowchart LR
    subgraph "IPX API Functions"
        OpenSocket["OpenSocket()"]
        CloseSocket["CloseSocket()"]
        ListenForPacket["ListenForPacket()"]
        GetLocalAddress["GetLocalAddress()"]
    end

    OpenSocket -- "BX=0" --> IPXAPI["IPX API (DOS Interrupt 0x2F)"]
    CloseSocket -- "BX=1" --> IPXAPI
    ListenForPacket -- "BX=4" --> IPXAPI
    GetLocalAddress -- "BX=9" --> IPXAPI
```

- **OpenSocket**: Requests a socket from the IPX API for sending and receiving packets
- **CloseSocket**: Releases a previously opened socket
- **ListenForPacket**: Posts an ECB to listen for incoming packets
- **GetLocalAddress**: Retrieves the local machine's network address

Sources: [ipx/IPXNET.C:39-75]()

## Initialization and Shutdown

### Network Initialization

The `InitNetwork` function initializes the IPX Protocol Driver:

```mermaid
sequenceDiagram
    participant IPXSETUP as "IPXSETUP.C"
    participant InitNetwork as "InitNetwork()"
    participant IPXAPI as "IPX API"
    
    IPXSETUP->>InitNetwork: Call
    InitNetwork->>IPXAPI: Get IPX entry point (int 0x2F, AX=0x7A00)
    IPXAPI-->>InitNetwork: Return IPX address
    InitNetwork->>IPXAPI: OpenSocket()
    IPXAPI-->>InitNetwork: Return socket ID
    InitNetwork->>IPXAPI: GetLocalAddress()
    IPXAPI-->>InitNetwork: Return local address
    InitNetwork->>InitNetwork: Setup packet buffers
    InitNetwork->>IPXAPI: ListenForPacket() for receive buffers
    InitNetwork->>InitNetwork: Configure send buffer
    InitNetwork->>InitNetwork: Initialize node address table
```

Key steps:
1. Get the IPX function address via DOS interrupt 0x2F
2. Open a socket for communication
3. Get the local machine's network address
4. Set up packet buffers for sending and receiving
5. Set up node address tables (including broadcast address)

Sources: [ipx/IPXNET.C:79-147]()

### Network Shutdown

The `ShutdownNetwork` function performs cleanup:

```c
void ShutdownNetwork (void)
{
	if (IPX)
		CloseSocket (socketid);
}
```

This function simply closes the socket if the IPX API is available.

Sources: [ipx/IPXNET.C:150-162]()

## Packet Transmission and Reception

### Sending Packets

The `SendPacket` function handles outgoing packets:

```mermaid
flowchart TD
    Start["SendPacket(destination)"] --> SetTime["Set timestamp in packet"]
    SetTime --> SetAddress["Set destination address"]
    SetAddress --> SetLength["Set packet length"]
    SetLength --> SendToIPX["Call IPX API (BX=3)"]
    SendToIPX --> WaitComplete["Wait for completion"]
    WaitComplete --> End["Return"]
```

Key operations:
1. Set the packet timestamp using the current `localtime`
2. Copy the destination node address to the packet
3. Set the packet length (IPX header + timestamp + game data)
4. Send the packet via the IPX API
5. Wait for transmission to complete

Sources: [ipx/IPXNET.C:165-205]()

### Receiving Packets

The `GetPacket` function handles incoming packets:

```mermaid
flowchart TD
    Start["GetPacket()"] --> FindBest["Find oldest waiting packet"]
    FindBest -- "No packets" --> Return0["Return 0"]
    FindBest -- "Found packet" --> CheckTime["Check timestamp"]
    CheckTime -- "Setup broadcast" --> Repost["Repost ECB"]
    Repost --> Return0
    CheckTime -- "Normal packet" --> CheckCode["Check completion code"]
    CheckCode --> FindNode["Find source node"]
    FindNode -- "Known node" --> CopyData["Copy data to doomcom"]
    FindNode -- "Unknown node" --> CheckLocal["Check if localtime is -1"]
    CheckLocal -- "Yes" --> CopyData
    CheckLocal -- "No" --> Repost
    CopyData --> RepostECB["Repost ECB for next packet"]
    RepostECB --> Return1["Return 1"]
```

Key operations:
1. Find the oldest waiting packet (lowest timestamp)
2. Process the packet based on its timestamp and the current network state
3. Identify the source node and set `doomcom.remotenode`
4. Copy the packet data to the `doomcom.data` buffer
5. Repost the ECB to listen for new packets
6. Return 1 to indicate a packet was processed

Sources: [ipx/IPXNET.C:214-293]()

## Packet Buffer Management

The driver uses a fixed-size array of packet buffers to manage network communication:

```mermaid
flowchart TD
    subgraph "Packet Buffer System"
        direction LR
        SendBuffer["packets[0]\n(Send Buffer)"]
        ReceiveBuffers["packets[1...NUMPACKETS-1]\n(Receive Buffers)"]
    end

    SendPacket["SendPacket()"] --> SendBuffer
    SendBuffer --> IPXAPI["IPX API"]
    IPXAPI --> ReceiveBuffers
    ReceiveBuffers --> GetPacket["GetPacket()"]
```

- **packets[0]**: Reserved as a dedicated send buffer
- **packets[1...NUMPACKETS-1]**: Used as receive buffers, with ECBs posted to the IPX API

This approach allows the driver to handle multiple incoming packets simultaneously and process them in order based on their timestamps.

Sources: [ipx/IPXNET.C:22](), [ipx/IPXNET.C:111-147](), [ipx/IPXNET.H:14]()

## Integration with DOOM Engine

The IPX Protocol Driver integrates with the DOOM engine through the `doomcom_t` structure, which serves as a shared interface between the networking code and the game:

```mermaid
flowchart LR
    subgraph "DOOM Engine"
        doomcom["doomcom_t\nShared Interface"]
    end

    subgraph "IPX Protocol Driver"
        direction TB
        SendPacket["SendPacket()"]
        GetPacket["GetPacket()"]
    end

    doomcom -- "doomcom.data" --> SendPacket
    doomcom -- "doomcom.remotenode" --> SendPacket
    GetPacket -- "doomcom.data" --> doomcom
    GetPacket -- "doomcom.remotenode" --> doomcom
```

When sending data:
1. DOOM populates `doomcom.data` with game information
2. DOOM sets `doomcom.datalength` and `doomcom.remotenode`
3. The IPX driver copies this data to the send buffer and transmits it

When receiving data:
1. The IPX driver identifies and processes the oldest waiting packet
2. It copies the packet data to `doomcom.data`
3. It sets `doomcom.remotenode` to identify the sender
4. DOOM reads this information to update its game state

Sources: [ipx/IPXNET.C:137-138](), [ipx/IPXNET.C:234-287](), [ipx/IPXNET.H:92]()

## Conclusion

The IPX Protocol Driver in DOOM provides a robust implementation for multiplayer gaming over IPX networks. It manages the complexity of network communication by abstracting the low-level IPX protocol details and presenting a simplified interface to the game engine. The driver's packet buffering system, coupled with timestamp-based ordering, ensures reliable delivery of game state updates between players.

---

# Page: IPX Network Setup

# IPX Network Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/IPXSETUP.C
- ipx/IPXSTR.H
- ipx/IPX_FRCH.H

</details>



## Purpose and Scope

This document details the IPX Network Setup system in DOOM, which enables multiplayer gameplay over local area networks using the IPX protocol. This component handles discovery of network nodes, establishing connections between DOOM instances, and configuring player roles in multiplayer sessions. For information about the underlying IPX protocol implementation, see [IPX Protocol Driver](#2.2.1).

The IPX Network Setup works in conjunction with the IPX Protocol Driver to provide a complete multiplayer networking solution for LAN-based gameplay in DOOM.

## System Overview

The IPX Network Setup system initializes network communications via IPX, manages the discovery of other DOOM instances on the network, negotiates player roles, and launches the DOOM executable with the appropriate configuration for multiplayer gameplay.

```mermaid
flowchart TD
    subgraph "IPX Network Setup System"
        direction TB
        Start["Program Start"] --> ParseArgs["Parse Command-Line Arguments"]
        ParseArgs --> InitNetwork["Initialize IPX Network"]
        InitNetwork --> LookForNodes["Discover Network Nodes"]
        LookForNodes --> SetPlayerRoles["Determine Player Roles"]
        SetPlayerRoles --> LaunchDOOM["Launch DOOM Executable"]
        LaunchDOOM --> ShutdownNetwork["Shutdown Network on Exit"]
    end
```

Sources: [ipx/IPXSETUP.C:329-418]()

## Key Components

The IPX Network Setup consists of several key components that work together to establish and maintain network connections:

```mermaid
classDiagram
    direction TB
    class IPXSETUP {
        "Main Setup Program"
        +main()
        +LookForNodes()
        +FindResponseFile()
        +CheckParm()
    }
    
    class doomcom_t {
        "Communication Interface"
        +int command
        +int remotenode
        +int datalength
        +setupdata_t* data
        +int numnodes
        +int numplayers
        +int consoleplayer
        +int ticdup
        +int extratics
        +int episode
        +int map
        +int skill
        +int deathmatch
        +int intnum
    }
    
    class NetISR {
        "Interrupt Handler"
        +interrupt NetISR()
    }
    
    class setupdata_t {
        "Node Setup Data"
        +int nodesfound
        +int nodeswanted
        +bool drone
    }
    
    IPXSETUP --> doomcom_t : "configures"
    IPXSETUP --> NetISR : "installs"
    doomcom_t --> setupdata_t : "contains"
```

Sources: [ipx/IPXSETUP.C:18-24](), [ipx/IPXSETUP.C:85-96]()

The system implements several data structures and key functions:

| Component | Description |
|-----------|-------------|
| `doomcom` | The primary communication structure shared between DOOM and the network driver |
| `nodesetup[]` | Array of setup data for each node in the network |
| `NetISR()` | Interrupt service routine that handles packet sending and receiving |
| `LookForNodes()` | Function that discovers other DOOM instances on the network |
| `LaunchDOOM()` | Function that executes the DOOM executable with networking enabled |

Sources: [ipx/IPXSETUP.C:18-24](), [ipx/IPXSETUP.C:85-96](), [ipx/IPXSETUP.C:112-253]()

## Initialization Process

The IPX Network Setup follows a specific sequence of operations when initializing:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Args as "Command Line Processing"
    participant IPX as "IPX Network Layer"
    participant Nodes as "LookForNodes()"
    participant DOOM as "DOOM Executable"
    
    Main->>Args: FindResponseFile()
    Main->>Args: Process command-line args
    Main->>Args: Determine interrupt vector
    Main->>IPX: InitNetwork()
    Main->>Nodes: LookForNodes()
    Nodes->>Nodes: Broadcast presence
    Nodes->>Nodes: Find other nodes
    Nodes->>Nodes: Determine player roles
    Main->>DOOM: LaunchDOOM()
    DOOM->>Main: Return when game exits
    Main->>IPX: ShutdownNetwork()
```

Sources: [ipx/IPXSETUP.C:329-418]()

### Command-Line Processing

The setup program supports several command-line arguments:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `-nodes <n>` | Number of players in the network game | 2 |
| `-vector <hex>` | Specific interrupt vector to use | Auto-detected (0x60-0x66) |
| `-port <n>` | Alternative socket ID for IPX | 0x869c (official DOOM socket) |
| `@<filename>` | Response file containing additional parameters | None |

Sources: [ipx/IPXSETUP.C:261-326](), [ipx/IPXSETUP.C:368-402]()

## Node Discovery Process

The node discovery process is central to the IPX Network Setup system. It involves broadcasting packets to find other DOOM instances on the network and establishing connections between them.

```mermaid
flowchart TD
    subgraph "Node Discovery Process"
        direction TB
        Start["LookForNodes() begins"] --> InitSetup["Initialize local setup info"]
        InitSetup --> DiscoveryLoop["Enter discovery loop"]
        
        subgraph "Discovery Loop"
            CheckAbort["Check for ESC key abort"] --> ListenNetwork["Listen for packets"]
            ListenNetwork --> UpdateNodeInfo["Update node information"]
            UpdateNodeInfo --> CheckComplete["Check if all nodes found"]
            CheckComplete -- "Not complete" --> BroadcastPresence["Broadcast presence packet"]
            BroadcastPresence --> CheckAbort
            CheckComplete -- "Complete" --> ExitLoop["Exit loop"]
        end
        
        DiscoveryLoop --> DetermineRoles["Determine player roles"]
        DetermineRoles --> SetConsolePlayers["Set console player and total players"]
    end
```

Sources: [ipx/IPXSETUP.C:112-253]()

### Node Setup Process Details

1. **Initialization**: The program initializes the local setup information, setting `nodesfound` to 1 (the local node) and `nodeswanted` to the desired number of players.

2. **Discovery Loop**:
   - Listens for incoming packets from other nodes
   - Processes setup data from new nodes
   - Broadcasts the local node's presence periodically (once per second)
   - Continues until all nodes have found all other nodes

3. **Player Role Assignment**:
   - Counts the total number of players (non-drone nodes)
   - Determines the console player based on network address ordering
   - Configures the `doomcom` structure with player information

Sources: [ipx/IPXSETUP.C:112-253]()

## Network Communication

The IPX Network Setup system uses a simple packet-based communication protocol to exchange information between nodes.

```mermaid
sequenceDiagram
    participant NodeA as "Node A"
    participant NodeB as "Node B"
    
    Note over NodeA,NodeB: Discovery Phase
    NodeA->>NodeB: Broadcast setup packet
    NodeB->>NodeA: Broadcast setup packet
    
    Note over NodeA,NodeB: Both nodes record each other's information
    
    NodeA->>NodeB: Setup packet (updated nodesfound)
    NodeB->>NodeA: Setup packet (updated nodesfound)
    
    Note over NodeA,NodeB: Once all nodes are found, discovery completes
    
    Note over NodeA,NodeB: Game Phase
    NodeA->>NodeB: Game packets via NetISR
    NodeB->>NodeA: Game packets via NetISR
```

Sources: [ipx/IPXSETUP.C:85-96](), [ipx/IPXSETUP.C:112-253]()

### Network Interrupt Service Routine

The `NetISR` function serves as the interrupt handler for network communication:

```mermaid
flowchart TD
    subgraph "NetISR Interrupt Handler"
        direction TB
        Start["NetISR called"] --> CheckCommand["Check doomcom.command"]
        CheckCommand -- "CMD_SEND" --> IncrementTime["Increment localtime"]
        IncrementTime --> SendPacket["SendPacket(doomcom.remotenode)"]
        CheckCommand -- "CMD_GET" --> GetPacket["GetPacket()"]
    end
```

Sources: [ipx/IPXSETUP.C:85-96]()

## Error Handling

The IPX Network Setup includes comprehensive error handling to manage various failure scenarios:

| Error Condition | Handling |
|-----------------|----------|
| ESC key pressed during setup | Abort with "Network game synchronization aborted" |
| Unknown game packet during setup | Abort with "Got an unknown game packet during setup" |
| More than maximum players specified | Abort with "More than X players specified!" |
| No players specified | Abort with "No players specified for game!" |
| Response file not found | Abort with "No such response file!" |
| Specified interrupt vector already hooked | Abort with "The specified vector was already hooked" |
| No available interrupt vectors | Warning message with suggestion to use `-vector` parameter |

Sources: [ipx/IPXSETUP.C:37-50](), [ipx/IPXSTR.H:1-19](), [ipx/IPX_FRCH.H:1-20]()

## Localization Support

The IPX Network Setup system includes support for different languages through string definition files:

- `IPXSTR.H`: Contains English string definitions
- `IPX_FRCH.H`: Contains French string definitions

The system uses these definitions to display appropriate messages based on the selected language.

Sources: [ipx/IPXSTR.H:1-19](), [ipx/IPX_FRCH.H:1-20]()

## Integration with DOOM

After successfully setting up the network connection, the IPX Network Setup launches the DOOM executable with the appropriate configuration:

```mermaid
flowchart TD
    subgraph "DOOM Launch Process"
        direction TB
        Prepare["Prepare doomcom structure"] --> SetLocaltime["Set localtime = 0"]
        SetLocaltime --> Launch["LaunchDOOM()"]
        Launch --> Return["Return from DOOM"]
        Return --> Cleanup["ShutdownNetwork()"]
        Cleanup --> Unhook["Unhook interrupt vector"]
    end
```

Sources: [ipx/IPXSETUP.C:407-417]()

## Complete Initialization Workflow

The complete workflow of the IPX Network Setup system can be summarized as follows:

```mermaid
flowchart TD
    subgraph "IPX Network Setup Workflow"
        direction TB
        Start["Program Start"] --> ParseArgs["Process command-line args"]
        ParseArgs --> FindVector["Find/set interrupt vector"]
        FindVector --> InitNetwork["Initialize IPX Network"]
        InitNetwork --> DiscoverNodes["Discover network nodes"]
        DiscoverNodes --> SetRoles["Set player roles"]
        SetRoles --> PrepareGame["Prepare for game"]
        PrepareGame --> LaunchDOOM["Launch DOOM executable"]
        LaunchDOOM --> GamePlay["Multiplayer gameplay"]
        GamePlay --> ReturnFromDOOM["Return from DOOM"]
        ReturnFromDOOM --> Cleanup["Clean up network"]
        Cleanup --> End["Program End"]
    end
```

Sources: [ipx/IPXSETUP.C:329-418]()

## Conclusion

The IPX Network Setup system provides a robust framework for establishing multiplayer connections between DOOM instances over IPX networks. By handling node discovery, player role assignment, and communication initialization, it enables seamless multiplayer gameplay in local area network environments. This system works in conjunction with the IPX Protocol Driver to create a complete networking solution for DOOM's multiplayer mode.

---

# Page: Communication Protocol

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

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ipx/IPX_FRCH.H
- sersrc/SER_FRCH.H

</details>



## Purpose and Scope

This document describes DOOM's internationalization (i18n) architecture, focusing specifically on localization components for networking systems. The internationalization system in DOOM is primarily implemented through header files containing localized string definitions that are used throughout the networking code. This document covers the French language support implementation for both Serial/Modem and IPX networking components.

For information about the networking systems themselves, see [Networking Architecture](#2) and its related sub-pages.

## Localization Architecture Overview

DOOM's internationalization approach for networking components follows a simple yet effective pattern: dedicated header files contain string definitions for user-facing messages. The implementation uses preprocessor `#define` directives to create constants that can be included in the appropriate networking module.

```mermaid
graph TD
    subgraph "Code Structure"
        direction TB
        MC["Main Code Files"] --> SIM["String Inclusion Mechanism"]
        SIM --> |"#include"| LFS["Localization Files"]
        
        subgraph "Localization Files"
            direction TB
            SERFRCH["SER_FRCH.H (Serial French)"]
            IPXFRCH["IPX_FRCH.H (IPX French)"]
        end
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## French Language Support

DOOM's networking components include French language support through dedicated header files that contain translated strings for user-facing messages. These translations are organized by networking system (Serial/Modem and IPX).

### String Definition Mechanism

All localized strings are defined using the C preprocessor `#define` directive, which creates constants that can be referenced elsewhere in the code. This approach allows for easy replacement of string literals with localized versions without modifying the main code structure.

```mermaid
graph TD
    subgraph "String Localization Process"
        direction TB
        CODE["Networking Code"] -->|"References"| STRDEF["String Defines (STR_*)"]
        STRDEF -->|"Resolved by"| PREPROC["C Preprocessor"]
        PREPROC -->|"Compiles with"| FINAL["Final Executable"]
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

### Serial/Modem French Localization

The Serial/Modem networking component includes a comprehensive set of French translations for connection status messages, error notifications, and modem configuration information. These translations are stored in the `SER_FRCH.H` header file.

Key message categories include:
- Connection establishment status
- Modem command and response handling
- Hardware detection messages
- Error notifications

Example string definitions from the Serial French localization:

| Define Identifier | French String | Purpose |
|-------------------|---------------|---------|
| STR_DROPDTR | "Abandon de DTR" | DTR drop notification |
| STR_DIALING | "Composition du numéro..." | Dialing status |
| STR_WAITRING | "Attente d'appel..." | Waiting for call status |
| STR_DOOMSERIAL | "GESTIONNAIRE DE LIAISON SERIE DOOM II v1.4" | Serial driver title |

Sources: [sersrc/SER_FRCH.H:1-26]()

### IPX French Localization

The IPX networking component similarly includes French translations for network discovery, connection status, and error messages. These translations are stored in the `IPX_FRCH.H` header file.

Key message categories include:
- Network node discovery
- Player count and validation
- Connection establishment
- Error notifications

Example string definitions from the IPX French localization:

| Define Identifier | French String | Purpose |
|-------------------|---------------|---------|
| STR_NETABORT | "Synchronisation du jeu sur réseau annulée." | Network abort message |
| STR_FOUND | "Noeud détecté!" | Node discovery notification |
| STR_LOOKING | "Recherche d'un noeud" | Node search status |
| STR_DOOMNETDRV | "GESTIONNAIRE DE RESEAU DOOM II" | Network driver title |

Sources: [ipx/IPX_FRCH.H:1-22]()

## Integration with Networking Components

The localization system integrates with the main networking code through conditional inclusion based on the build target's language setting. When building for French localization, the compiler includes the appropriate French header files.

```mermaid
flowchart TD
    subgraph "Internationalization Integration"
        direction TB
        BUILD["Build Process"] -->|"Language Selection"| LANG
        
        LANG{"Target Language?"}
        LANG -->|"English"| ENHEAD["English Headers"]
        LANG -->|"French"| FRHEAD["French Headers"]
        
        ENHEAD -->|"#include"| ENSTR["English String Definitions"]
        FRHEAD -->|"#include"| FRSTR["French String Definitions"]
        
        ENSTR --> COMP["Compilation"]
        FRSTR --> COMP
        
        COMP --> EXE["Final Executable"]
    end
```

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## String Definition Pattern

Both Serial and IPX localization files follow a consistent naming convention. String constants are prefixed with `STR_` followed by an uppercase identifier that describes the string's purpose. This consistent pattern facilitates maintenance and updates to the localization files.

```mermaid
graph LR
    subgraph "String Definition Pattern"
        direction TB
        PREFIX["STR_ Prefix"] -->|"Combined with"| ID["Uppercase Identifier"]
        ID -->|"Maps to"| STRING["Localized String"]
    end
```

Examples:
- `STR_NETABORT`: Network abort message
- `STR_DIALING`: Dialing status
- `STR_DOOMSERIAL`: Serial driver title

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()

## Common Strings Between Systems

Several string definitions are common across both networking implementations, indicating shared functionality between the Serial and IPX systems:

| Define Identifier | Present in | Purpose |
|-------------------|------------|---------|
| STR_NETABORT | Both | Network abort message |
| STR_NORESP | Both | Response file missing error |
| STR_RETURNED | Both | Return from DOOM notification |
| STR_NONULL/STR_WARNING | Both | Vector warning message |

This overlap demonstrates the architectural similarity between the two networking systems despite their different underlying protocols.

Sources: [sersrc/SER_FRCH.H:4,14,20,16-18](), [ipx/IPX_FRCH.H:1,8,17,12-14]()

## Technical Implementation

The implementation of internationalization in DOOM's networking components demonstrates a straightforward but effective approach to localization:

1. The use of preprocessor definitions for string constants creates a clean separation between code logic and text content
2. Consistent naming conventions make the system maintainable
3. Separate header files for each language and networking system keep the codebase organized
4. The structure allows for easy addition of support for other languages by creating new header files

The implementation is a good example of pragmatic software engineering - achieving internationalization without complex infrastructure, suitable for the early 1990s MS-DOS gaming environment.

Sources: [sersrc/SER_FRCH.H](), [ipx/IPX_FRCH.H]()