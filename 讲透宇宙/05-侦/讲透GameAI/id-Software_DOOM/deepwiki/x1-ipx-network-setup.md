<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · extra page IPX Network Setup · fetched 2026-11-12 -->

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

