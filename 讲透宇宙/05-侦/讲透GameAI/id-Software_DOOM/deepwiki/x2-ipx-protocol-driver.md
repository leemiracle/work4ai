<!-- source: DeepWiki mcp.deepwiki.com · repo id-Software/DOOM · extra page IPX Protocol Driver · fetched 2026-11-12 -->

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

