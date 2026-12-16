<!-- source: DeepWiki mcp.deepwiki.com · repo lsalzman/enet · page 3 API Reference · fetched 2026-11-12 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/tutorial.dox
- include/enet/enet.h

</details>



This page provides a comprehensive reference for the ENet public API. It documents the core data structures, functions, and usage patterns that form the foundation of ENet's networking capabilities. For information about the underlying protocol implementation, see [Core Protocol Implementation](#2).

## Core Data Structures

ENet's API is built around several key data structures that represent the fundamental networking concepts.

### ENetAddress

The `ENetAddress` structure represents an internet address, used for identifying network endpoints.

```c
typedef struct _ENetAddress
{
   enet_uint32 host;    // IPv4 address in network byte order
   enet_uint16 port;    // Port number in host byte order
} ENetAddress;
```

The host must be specified in network byte-order, and the port must be in host byte-order. You can use `ENET_HOST_ANY` (0) to specify the default server host or `ENET_HOST_BROADCAST` (0xFFFFFFFF) to specify the broadcast address.

Sources: [include/enet/enet.h:85-89]()

### ENetPacket

The `ENetPacket` structure represents data packets that can be sent to or received from peers.

```c
typedef struct _ENetPacket
{
   size_t                   referenceCount;  // Internal use only
   enet_uint32              flags;           // Bitwise-or of ENetPacketFlag constants
   enet_uint8 *             data;            // Allocated data for packet
   size_t                   dataLength;      // Length of data
   ENetPacketFreeCallback   freeCallback;    // Function called when packet is no longer in use
   void *                   userData;        // Application private data
} ENetPacket;
```

Packet flags:
- `ENET_PACKET_FLAG_RELIABLE`: Guarantees delivery through retransmission
- `ENET_PACKET_FLAG_UNSEQUENCED`: Packet won't be sequenced with other packets
- `ENET_PACKET_FLAG_NO_ALLOCATE`: User must supply packet data
- `ENET_PACKET_FLAG_UNRELIABLE_FRAGMENT`: Fragments using unreliable sends if exceeding MTU

Sources: [include/enet/enet.h:100-116](), [include/enet/enet.h:143-151]()

### ENetPeer

The `ENetPeer` structure represents a connection to a remote host.

```c
typedef struct _ENetPeer
{
   ENetListNode  dispatchList;
   struct _ENetHost * host;
   // ...many internal fields...
   ENetAddress   address;            // Internet address of the peer
   void *        data;               // Application private data
   ENetPeerState state;              // Current state of the connection
   // ...more internal fields...
} ENetPeer;
```

Notable fields:
- `address`: The network address of the remote peer
- `data`: User data associated with the peer
- `state`: Current connection state (connected, disconnected, etc.)

Sources: [include/enet/enet.h:259-321]()

### ENetHost

The `ENetHost` structure represents a local endpoint that can communicate with peers.

```c
typedef struct _ENetHost
{
   ENetSocket    socket;
   ENetAddress   address;                  // Internet address of the host
   enet_uint32   incomingBandwidth;        // Downstream bandwidth limit
   enet_uint32   outgoingBandwidth;        // Upstream bandwidth limit
   // ...internal fields...
   ENetPeer *    peers;                    // Array of peers
   size_t        peerCount;                // Number of peers
   size_t        channelLimit;             // Maximum channels allowed
   // ...more internal fields...
} ENetHost;
```

The host manages all connections, bandwidth allocation, and packet routing.

Sources: [include/enet/enet.h:359-397]()

### ENetEvent

The `ENetEvent` structure is used for event handling in the ENet API.

```c
typedef struct _ENetEvent 
{
   ENetEventType  type;       // Type of the event
   ENetPeer *     peer;       // Peer that generated the event
   enet_uint8     channelID;  // Channel on the peer that generated the event
   enet_uint32    data;       // Data associated with the event
   ENetPacket *   packet;     // Packet associated with the event
} ENetEvent;
```

Event types:
- `ENET_EVENT_TYPE_NONE`: No event occurred
- `ENET_EVENT_TYPE_CONNECT`: Connection established
- `ENET_EVENT_TYPE_DISCONNECT`: Peer disconnected
- `ENET_EVENT_TYPE_RECEIVE`: Packet received

Sources: [include/enet/enet.h:402-442]()

## API Component Relationships

```mermaid
classDiagram
    class ENetHost {
        ENetSocket socket
        ENetAddress address
        ENetPeer* peers
        size_t peerCount
        size_t channelLimit
    }
    
    class ENetPeer {
        ENetHost* host
        ENetAddress address
        void* data
        ENetPeerState state
        ENetChannel* channels
    }
    
    class ENetPacket {
        enet_uint32 flags
        enet_uint8* data
        size_t dataLength
    }
    
    class ENetEvent {
        ENetEventType type
        ENetPeer* peer
        enet_uint8 channelID
        ENetPacket* packet
    }
    
    class ENetAddress {
        enet_uint32 host
        enet_uint16 port
    }
    
    ENetHost "1" -- "*" ENetPeer : "manages"
    ENetHost --> ENetAddress : "bound to"
    ENetPeer --> ENetAddress : "connects to"
    ENetPeer -- ENetPacket : "sends/receives"
    ENetEvent --> ENetPeer : "references"
    ENetEvent --> ENetPacket : "may contain"
```

Sources: [include/enet/enet.h:85-442]()

## Library Initialization

Before using any ENet functions, the library must be initialized.

### enet_initialize

```c
int enet_initialize(void);
```

Initializes ENet globally. Must be called before using any other ENet functions.

**Returns:** 0 on success, < 0 on failure

### enet_initialize_with_callbacks

```c
int enet_initialize_with_callbacks(ENetVersion version, const ENetCallbacks* inits);
```

Initializes ENet with user-supplied callbacks. Do not use `enet_initialize()` if using this function.

**Parameters:**
- `version`: The constant `ENET_VERSION` to ensure proper versioning
- `inits`: User-overridden callbacks (NULL callbacks use ENet's defaults)

**Returns:** 0 on success, < 0 on failure

### enet_deinitialize

```c
void enet_deinitialize(void);
```

Shuts down ENet globally. Should be called when a program that has initialized ENet exits.

### enet_linked_version

```c
ENetVersion enet_linked_version(void);
```

Returns the version number of the linked ENet library.

Sources: [include/enet/enet.h:453-480]()

## Typical Usage Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ENetLib as "ENet Library"
    
    App->>ENetLib: "enet_initialize()"
    Note over App,ENetLib: "Library initialization"
    
    App->>ENetLib: "enet_host_create()"
    ENetLib-->>App: "ENetHost*"
    Note over App,ENetLib: "Create server or client"
    
    alt Server flow
        App->>ENetLib: "enet_host_service()"
        ENetLib-->>App: "ENET_EVENT_TYPE_CONNECT"
        Note over App,ENetLib: "Client connects"
        
        App->>ENetLib: "enet_host_service()"
        ENetLib-->>App: "ENET_EVENT_TYPE_RECEIVE"
        Note over App,ENetLib: "Receive packets"
        
        App->>ENetLib: "enet_peer_send()"
        Note over App,ENetLib: "Send response"
    else Client flow
        App->>ENetLib: "enet_host_connect()"
        ENetLib-->>App: "ENetPeer*"
        
        App->>ENetLib: "enet_host_service()"
        ENetLib-->>App: "ENET_EVENT_TYPE_CONNECT"
        Note over App,ENetLib: "Connection established"
        
        App->>ENetLib: "enet_peer_send()"
        Note over App,ENetLib: "Send data"
        
        App->>ENetLib: "enet_host_service()"
        ENetLib-->>App: "ENET_EVENT_TYPE_RECEIVE"
        Note over App,ENetLib: "Receive response"
    end
    
    App->>ENetLib: "enet_peer_disconnect()"
    ENetLib-->>App: "ENET_EVENT_TYPE_DISCONNECT"
    Note over App,ENetLib: "Clean disconnection"
    
    App->>ENetLib: "enet_host_destroy()"
    Note over App,ENetLib: "Cleanup host"
    
    App->>ENetLib: "enet_deinitialize()"
    Note over App,ENetLib: "Shutdown library"
```

Sources: [docs/tutorial.dox:18-365](), [include/enet/enet.h:453-602]()

## Host Management Functions

### enet_host_create

```c
ENetHost* enet_host_create(
    const ENetAddress* address,
    size_t peerCount,
    size_t channelLimit,
    enet_uint32 incomingBandwidth,
    enet_uint32 outgoingBandwidth
);
```

Creates a host for communicating with peers.

**Parameters:**
- `address`: Address to bind the server host to (NULL for client)
- `peerCount`: Maximum number of peers
- `channelLimit`: Maximum number of channels per peer
- `incomingBandwidth`: Downstream bandwidth limit (0 for unlimited)
- `outgoingBandwidth`: Upstream bandwidth limit (0 for unlimited)

**Returns:** A new host on success, NULL on failure

### enet_host_destroy

```c
void enet_host_destroy(ENetHost* host);
```

Destroys the host and all resources associated with it.

### enet_host_service

```c
int enet_host_service(ENetHost* host, ENetEvent* event, enet_uint32 timeout);
```

Waits for events on the host and dispatches them.

**Parameters:**
- `host`: Host to check for events
- `event`: An event structure to store the event (if any)
- `timeout`: Number of milliseconds to wait (0 for non-blocking)

**Returns:** 1 if an event occurred, 0 if no events occurred, < 0 on failure

### enet_host_flush

```c
void enet_host_flush(ENetHost* host);
```

Sends any queued packets on the host without waiting for events.

### enet_host_broadcast

```c
void enet_host_broadcast(ENetHost* host, enet_uint8 channelID, ENetPacket* packet);
```

Sends a packet to all connected peers on a host.

**Parameters:**
- `host`: Host to broadcast the packet from
- `channelID`: Channel on which to broadcast
- `packet`: Packet to broadcast

### enet_host_compress

```c
void enet_host_compress(ENetHost* host, const ENetCompressor* compressor);
```

Sets the packet compressor for the host.

### enet_host_channel_limit

```c
void enet_host_channel_limit(ENetHost* host, size_t channelLimit);
```

Limits the maximum number of channels allowed for connected peers.

### enet_host_bandwidth_limit

```c
void enet_host_bandwidth_limit(
    ENetHost* host,
    enet_uint32 incomingBandwidth,
    enet_uint32 outgoingBandwidth
);
```

Adjusts the bandwidth limits for a host.

Sources: [include/enet/enet.h:566-577]()

## Peer Management Functions

### enet_host_connect

```c
ENetPeer* enet_host_connect(
    ENetHost* host,
    const ENetAddress* address,
    size_t channelCount,
    enet_uint32 data
);
```

Initiates a connection to a foreign host.

**Parameters:**
- `host`: Host seeking the connection
- `address`: Remote address to connect to
- `channelCount`: Number of channels to allocate
- `data`: User data supplied to the receiving host

**Returns:** A peer representing the connection attempt

### enet_peer_send

```c
int enet_peer_send(ENetPeer* peer, enet_uint8 channelID, ENetPacket* packet);
```

Sends a packet to a peer.

**Parameters:**
- `peer`: Destination peer
- `channelID`: Channel on which to send the packet
- `packet`: Packet to send

**Returns:** 0 on success, < 0 on failure

### enet_peer_receive

```c
ENetPacket* enet_peer_receive(ENetPeer* peer, enet_uint8* channelID);
```

Attempts to dequeue an incoming packet from a peer.

**Parameters:**
- `peer`: Source peer
- `channelID`: Pointer to store the channel ID (may be NULL)

**Returns:** The dequeued packet, or NULL if no packets available

### enet_peer_ping

```c
void enet_peer_ping(ENetPeer* peer);
```

Sends a ping request to a peer.

### enet_peer_reset

```c
void enet_peer_reset(ENetPeer* peer);
```

Forcefully disconnects a peer (without notification).

### enet_peer_disconnect

```c
void enet_peer_disconnect(ENetPeer* peer, enet_uint32 data);
```

Requests a graceful disconnection from a peer.

**Parameters:**
- `peer`: Peer to disconnect from
- `data`: Data describing the disconnection

### enet_peer_disconnect_now

```c
void enet_peer_disconnect_now(ENetPeer* peer, enet_uint32 data);
```

Forcefully disconnects a peer, but notifies the foreign host.

### enet_peer_disconnect_later

```c
void enet_peer_disconnect_later(ENetPeer* peer, enet_uint32 data);
```

Disconnects a peer after all outgoing packets are sent.

### enet_peer_throttle_configure

```c
void enet_peer_throttle_configure(
    ENetPeer* peer,
    enet_uint32 interval,
    enet_uint32 acceleration,
    enet_uint32 deceleration
);
```

Configures throttling parameters for a peer.

Sources: [include/enet/enet.h:566-570](), [include/enet/enet.h:581-591]()

## Packet Handling Functions

### enet_packet_create

```c
ENetPacket* enet_packet_create(
    const void* data,
    size_t dataLength,
    enet_uint32 flags
);
```

Creates a packet that may be sent to a peer.

**Parameters:**
- `data`: Initial data to copy (may be NULL)
- `dataLength`: Length of the data
- `flags`: Bitwise-OR of packet flags (reliability, etc.)

**Returns:** A new packet on success, NULL on failure

### enet_packet_destroy

```c
void enet_packet_destroy(ENetPacket* packet);
```

Destroys a packet and frees its data.

### enet_packet_resize

```c
int enet_packet_resize(ENetPacket* packet, size_t dataLength);
```

Resizes the data in a packet.

**Parameters:**
- `packet`: Packet to resize
- `dataLength`: New size for the packet data

**Returns:** 0 on success, < 0 on failure

Sources: [include/enet/enet.h:561-564]()

## Address Functions

### enet_address_set_host

```c
int enet_address_set_host(ENetAddress* address, const char* hostName);
```

Resolves a hostname and sets the `host` field in the address.

**Parameters:**
- `address`: Destination address
- `hostName`: Hostname to resolve

**Returns:** 0 on success, < 0 on failure

### enet_address_set_host_ip

```c
int enet_address_set_host_ip(ENetAddress* address, const char* hostName);
```

Parses an IP address string and sets the `host` field in the address.

**Parameters:**
- `address`: Destination address
- `hostName`: IP address string

**Returns:** 0 on success, < 0 on failure

### enet_address_get_host_ip

```c
int enet_address_get_host_ip(
    const ENetAddress* address,
    char* hostName,
    size_t nameLength
);
```

Gives the printable form of the IP address.

**Parameters:**
- `address`: Address to convert
- `hostName`: Buffer to store the hostname
- `nameLength`: Maximum length of the hostName buffer

**Returns:** 0 on success, < 0 on failure

### enet_address_get_host

```c
int enet_address_get_host(
    const ENetAddress* address,
    char* hostName,
    size_t nameLength
);
```

Attempts to do a reverse lookup of the host field.

**Parameters:**
- `address`: Address to look up
- `hostName`: Buffer to store the hostname
- `nameLength`: Maximum length of the hostName buffer

**Returns:** 0 on success, < 0 on failure

Sources: [include/enet/enet.h:518-558]()

## Socket Functions

ENet provides a set of platform-independent socket functions for low-level network operations.

```mermaid
flowchart LR
    A["Application"] --> B["ENet API Layer"]
    B --> C["Socket Functions"]
    C --> D["Platform-Specific<br>Implementation"]
    
    subgraph "Socket Functions"
        E["enet_socket_create"]
        F["enet_socket_bind"]
        G["enet_socket_connect"]
        H["enet_socket_send"]
        I["enet_socket_receive"]
        J["enet_socket_destroy"]
    end
    
    D --> K["Platform Socket API<br>(WinSock/Unix Sockets)"]
```

Key socket functions include:
- `enet_socket_create`: Creates a new socket
- `enet_socket_bind`: Binds a socket to an address
- `enet_socket_connect`: Initiates a connection on a socket
- `enet_socket_send`: Sends data on a socket
- `enet_socket_receive`: Receives data from a socket
- `enet_socket_destroy`: Closes and destroys a socket

These functions are primarily used internally but can be accessed by applications needing low-level network control.

Sources: [include/enet/enet.h:498-512]()

## Error Handling

Most ENet functions return error codes when they fail:
- Zero (0) indicates success
- Negative values indicate errors

Functions that return pointers typically return NULL on failure.

Most API functions do not provide detailed error information. Applications should check return values and implement appropriate error handling based on the function's documented behavior.

## Example Usage

Here's an example of the basic flow for using the ENet API:

1. Initialize the library:
```c
if (enet_initialize() != 0) {
    // Handle error
    return -1;
}
```

2. Create a host:
```c
// For a server
ENetAddress address;
address.host = ENET_HOST_ANY;
address.port = 1234;
ENetHost* server = enet_host_create(&address, 32, 2, 0, 0);

// For a client
ENetHost* client = enet_host_create(NULL, 1, 2, 0, 0);
```

3. Connect to a server (client side):
```c
ENetAddress address;
enet_address_set_host(&address, "localhost");
address.port = 1234;
ENetPeer* peer = enet_host_connect(client, &address, 2, 0);
```

4. Send data:
```c
ENetPacket* packet = enet_packet_create("data", 4, ENET_PACKET_FLAG_RELIABLE);
enet_peer_send(peer, 0, packet);
```

5. Process network events:
```c
ENetEvent event;
while (enet_host_service(host, &event, 1000) > 0) {
    switch (event.type) {
        case ENET_EVENT_TYPE_CONNECT:
            // Handle connection
            break;
        case ENET_EVENT_TYPE_RECEIVE:
            // Process received data
            enet_packet_destroy(event.packet);
            break;
        case ENET_EVENT_TYPE_DISCONNECT:
            // Handle disconnection
            break;
    }
}
```

6. Clean up:
```c
enet_host_destroy(host);
enet_deinitialize();
```

For more detailed examples and use cases, refer to [Tutorial](#) in the ENet documentation.

Sources: [docs/tutorial.dox:18-365]()

## Best Practices

1. Always check return values from API functions for error conditions.
2. Call `enet_host_service()` regularly on both client and server to process events and send queued packets.
3. Remember to destroy packets received in `ENET_EVENT_TYPE_RECEIVE` events with `enet_packet_destroy()`.
4. Use appropriate packet flags:
   - `ENET_PACKET_FLAG_RELIABLE` for critical data
   - No flags for real-time data where occasional loss is acceptable
5. For graceful disconnection, always wait for the `ENET_EVENT_TYPE_DISCONNECT` event after calling `enet_peer_disconnect()`.
6. For high packet throughput applications, consider using bandwidth limiting to avoid network congestion.

---

