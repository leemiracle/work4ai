<!-- source: DeepWiki mcp.deepwiki.com · repo godotengine/godot · page 16 Multiplayer & Networking · fetched 2026-11-12 -->

# Multiplayer & Networking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- core/io/http_client.cpp
- core/io/http_client.h
- core/io/http_client_tcp.cpp
- core/io/http_client_tcp.h
- core/io/marshalls.cpp
- core/io/marshalls.h
- core/io/packet_peer.cpp
- core/io/packet_peer.h
- core/io/packet_peer_udp.cpp
- core/io/packet_peer_udp.h
- core/io/stream_peer.cpp
- core/io/stream_peer.h
- core/io/stream_peer_tcp.cpp
- core/io/stream_peer_tcp.h
- core/io/tcp_server.cpp
- core/io/tcp_server.h
- core/io/udp_server.cpp
- core/io/udp_server.h
- core/variant/native_ptr.h
- doc/classes/HTTPClient.xml
- doc/classes/HTTPRequest.xml
- doc/classes/PacketPeer.xml
- doc/classes/PacketPeerDTLS.xml
- doc/classes/PacketPeerStream.xml
- doc/classes/PacketPeerUDP.xml
- doc/classes/StreamPeer.xml
- doc/classes/StreamPeerTCP.xml
- doc/classes/TCPServer.xml
- scene/main/http_request.cpp
- scene/main/http_request.h

</details>



Godot provides a multi-layered networking stack ranging from low-level TCP, UDP, and HTTP protocols to a high-level scene replication and RPC system. The architecture abstracts the underlying transport layer, allowing developers to switch between protocols like ENet, WebSockets, or WebRTC without modifying core game logic.

For deep technical details, see the child pages:
- [High-Level Multiplayer](#16.1)
- [Network Transport Layer](#16.2)

---

## High-Level Multiplayer

The high-level multiplayer system is integrated directly into the `Node` hierarchy and orchestrated via the `MultiplayerAPI` interface. By default, it provides a server-authoritative model while remaining flexible enough to support alternative network topologies. The system relies on consistent `NodePath` identifiers across connected peers to route remote procedure calls and synchronize property states.

Core components include `SceneMultiplayer` as the default `MultiplayerAPI` backend, the `rpc` mechanism for remote function invocation, and node replication utilities such as `MultiplayerSpawner` and `MultiplayerSynchronizer`.

### System Architecture: High-Level Networking
```mermaid
graph TD
    subgraph "Node_Hierarchy"
        [NodeA]
        [NodeB]
    end

    subgraph "High_Level_API_Space"
        [MultiplayerAPI]
        [SceneMultiplayer]
        [SceneRPCInterface]
        [MultiplayerSynchronizer]
        [MultiplayerSpawner]
        [SceneReplicationInterface]
    end

    subgraph "Transport_Space"
        [MultiplayerPeer]
    end

    [NodeA] -- "calls_rpc" --> [SceneRPCInterface]
    [NodeB] -- "sync_properties" --> [MultiplayerSynchronizer]
    [NodeA] -- "spawn_nodes" --> [MultiplayerSpawner]
    [SceneRPCInterface] -- "delegates_to" --> [SceneMultiplayer]
    [MultiplayerSynchronizer] -- "notifies" --> [SceneReplicationInterface]
    [MultiplayerSpawner] -- "notifies" --> [SceneReplicationInterface]
    [SceneReplicationInterface] -- "on_network_process" --> [SceneMultiplayer]
    [SceneMultiplayer] -- "poll_packets" --> [MultiplayerPeer]
```
Sources: [modules/multiplayer/scene_multiplayer.h:40-41](), [modules/multiplayer/scene_multiplayer.cpp:31](), [modules/multiplayer/scene_rpc_interface.cpp:31](), [modules/multiplayer/multiplayer_spawner.cpp:31](), [modules/multiplayer/multiplayer_synchronizer.cpp:31](), [modules/multiplayer/scene_replication_interface.cpp:129-154]()

For details on replication, spawning, and RPC configuration, see [High-Level Multiplayer](#16.1).

---

## Network Transport Layer

Godot abstracts low-level transport mechanisms using the `MultiplayerPeer` base class. This decoupling ensures that high-level replication and RPC systems operate independently of whether the underlying connection uses unreliable datagrams, reliable streams, or web protocols.

Supported low-level transport drivers include ENet for traditional UDP multiplayer, WebSockets for firewall-friendly browser and client-server traffic, and WebRTC for peer-to-peer web connectivity.

### Transport Abstraction Map
```mermaid
graph LR
    subgraph "Scene_Space"
        [Node]
    end

    subgraph "Multiplayer_Interface"
        [MultiplayerAPI]
    end

    subgraph "MultiplayerPeer_Implementations"
        [ENetMultiplayerPeer]
        [WebSocketMultiplayerPeer]
        [WebRTCMultiplayerPeer]
    end

    [Node] -- "rpc" --> [MultiplayerAPI]
    [MultiplayerAPI] -- "poll/send" --> [ENetMultiplayerPeer]
    [MultiplayerAPI] -- "poll/send" --> [WebSocketMultiplayerPeer]
    [MultiplayerAPI] -- "poll/send" --> [WebRTCMultiplayerPeer]
```
Sources: [modules/multiplayer/scene_multiplayer.h:40-41](), [core/io/http_client.h:37](), [modules/multiplayer/scene_multiplayer.cpp:73-89]()

For details on configuring specific network transports and managing low-level packet loops, see [Network Transport Layer](#16.2).

---

## Low-Level Networking APIs

For direct control over network sockets, streams, and web requests, Godot provides lower-level utility classes built around `PacketPeer` [core/io/packet_peer.cpp:39-48]() and `StreamPeer` [core/io/stream_peer.cpp:112-118]().

### UDP and TCP Classes
*   **`PacketPeerUDP`**: Manages connectionless UDP communication, supporting binding to local ports [core/io/packet_peer_udp.cpp:174-176](), joining multicast groups [core/io/packet_peer_udp.cpp:49-62](), and broadcasting.
*   **`StreamPeerTCP`**: Handles connection-oriented TCP streams, providing non-blocking connection attempts [core/io/stream_peer_tcp.cpp:62-92]() and configuration for TCP no-delay options [core/io/stream_peer_tcp.cpp:94-97]().

### `HTTPClient` and `HTTPRequest`
HTTP communication is supported via a low-level client and a node-based automation wrapper:

*   **`HTTPClient`**: Defined in `core/io/http_client.h` as a `RefCounted` class [core/io/http_client.h:37]() managing HTTP/1.1 connections, request headers, and status polling [doc/classes/HTTPClient.xml:71-76](). It supports standard HTTP methods such as `GET`, `POST`, and `PUT` [core/io/http_client.cpp:35-45]().
*   **`HTTPRequest`**: Defined in `scene/main/http_request.h` as a `Node` [scene/main/http_request.h:41-42]() that wraps `HTTPClient` to simplify asynchronous file downloads, automatic redirect following [scene/main/http_request.h:98-102](), and gzip decompression [scene/main/http_request.h:80]().

### HTTP Request Workflow
```mermaid
graph TD
    subgraph "Scene_Tree_Space"
        [HTTPRequest]
    end

    subgraph "Core_IO_Entities"
        [HTTPClient]
        [HTTPClientTCP]
        [StreamPeerTCP]
    end

    subgraph "Security_Entities"
        [TLSOptions]
        [StreamPeerTLS]
    end

    [HTTPRequest] -- "manages" --> [HTTPClient]
    [HTTPClient] -- "instantiates" --> [HTTPClientTCP]
    [HTTPClientTCP] -- "connects" --> [StreamPeerTCP]
    [HTTPClientTCP] -- "secures" --> [StreamPeerTLS]
    [StreamPeerTLS] -- "configures" --> [TLSOptions]
```
Sources: [scene/main/http_request.cpp:42-44](), [core/io/http_client.cpp:143-147](), [scene/main/http_request.h:179-180](), [core/io/http_client.h:168-169]()

### Security and TLS
Transport Layer Security (TLS) is integrated across network streams using `StreamPeerTLS` backed by cryptographic libraries. `TLSOptions` provides factory methods for configuring client and server certificate verification.

Sources: [core/io/http_client.cpp:35-45](), [core/io/http_client.h:37](), [core/io/packet_peer.cpp:39-48](), [core/io/packet_peer_udp.cpp:49-62](), [core/io/stream_peer.cpp:112-118](), [core/io/stream_peer_tcp.cpp:62-97](), [scene/main/http_request.cpp:42-122](), [scene/main/http_request.h:41-42]()

---

