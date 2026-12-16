<!-- source: DeepWiki mcp.deepwiki.com · repo FlaxEngine/FlaxEngine · page 10 Networking System · fetched 2026-11-12 -->

# Networking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Source/Engine/Networking/Drivers/ENetDriver.cpp
- Source/Engine/Networking/Drivers/ENetDriver.h
- Source/Engine/Networking/Drivers/NetworkLagDriver.cpp
- Source/Engine/Networking/Drivers/NetworkLagDriver.h
- Source/Engine/Networking/INetworkDriver.h
- Source/Engine/Networking/INetworkObject.h
- Source/Engine/Networking/INetworkSerializable.h
- Source/Engine/Networking/NetworkChannelType.h
- Source/Engine/Networking/NetworkClient.cs
- Source/Engine/Networking/NetworkClient.h
- Source/Engine/Networking/NetworkConfig.h
- Source/Engine/Networking/NetworkConnection.h
- Source/Engine/Networking/NetworkEvent.h
- Source/Engine/Networking/NetworkInternal.h
- Source/Engine/Networking/NetworkManager.cpp
- Source/Engine/Networking/NetworkManager.h
- Source/Engine/Networking/NetworkMessage.cs
- Source/Engine/Networking/NetworkMessage.h
- Source/Engine/Networking/NetworkPeer.cpp
- Source/Engine/Networking/NetworkPeer.h
- Source/Engine/Networking/NetworkReplicationHierarchy.cpp
- Source/Engine/Networking/NetworkReplicationHierarchy.cs
- Source/Engine/Networking/NetworkReplicationHierarchy.h
- Source/Engine/Networking/NetworkReplicator.cpp
- Source/Engine/Networking/NetworkReplicator.h
- Source/Engine/Networking/NetworkSettings.h
- Source/Engine/Networking/NetworkStream.cpp
- Source/Engine/Networking/NetworkStream.cs
- Source/Engine/Networking/NetworkStream.h
- Source/Engine/Networking/Types.h
- Source/Engine/Tests/TestNetworking.cpp

</details>



The Networking System provides high-level client-server networking for multiplayer games. It handles object replication, Remote Procedure Calls (RPCs), connection management, and serialization. The system uses automatic code generation at build-time to create efficient serialization code for objects marked with networking attributes.

For information about the scripting interop that enables C# networking APIs, see [Native Interoperability System](#2.1). For the build system that triggers code generation, see [Bindings Generation System](#2.2).

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:29-32](), [Source/Engine/Networking/NetworkManager.h:46-48]()

---

## Architecture Overview

The networking system consists of four major layers that work together:

**Build-Time Code Generation Layer**
```mermaid
graph LR
    A["NetworkingPlugin"] --> B["Parse C# Assemblies<br/>(Mono.Cecil)"]
    B --> C["Find [NetworkReplicated]<br/>Types & Fields"]
    B --> D["Find [NetworkRpc]<br/>Methods"]
    C --> E["Generate C++<br/>Serializers"]
    D --> F["Generate C++<br/>RPC Thunks"]
    E --> G["NetworkReplicator::AddSerializer"]
    F --> H["NetworkRpcInfo::RPCsTable"]
```

**Runtime Network Stack**
```mermaid
graph TB
    subgraph "High-Level Layer"
        NM["NetworkManager<br/>Mode, State, Clients"]
        NR["NetworkReplicator<br/>Object Registry, Serialization"]
        NRH["NetworkReplicationHierarchy<br/>Culling, Frequency Control"]
    end
    
    subgraph "Message Layer"
        NP["NetworkPeer<br/>Message Queue"]
        NK["Network Keys<br/>ID/Name Compression"]
        NMsg["NetworkMessage<br/>Binary Read/Write"]
    end
    
    subgraph "Transport Layer"
        ND["INetworkDriver<br/>UDP/ENet/etc"]
    end
    
    NM --> NR
    NR --> NRH
    NR --> NP
    NP --> NK
    NP --> NMsg
    NP --> ND
```

**Sources:** [Source/Engine/Networking/NetworkManager.cpp:21-32](), [Source/Engine/Networking/NetworkReplicator.cpp:238-259]()

---

## Build-Time Code Generation

### NetworkingPlugin Overview

The `NetworkingPlugin` class in Flax.Build scans compiled C# assemblies and generates native C++ serialization code for types marked with `[NetworkReplicated]` attribute and RPC thunks for methods marked with `[NetworkRpc]` attribute.

**Key Operations**

```mermaid
sequenceDiagram
    participant B as Flax.Build
    participant NP as NetworkingPlugin
    participant MC as Mono.Cecil
    participant CPP as C++ Codegen
    
    B->>NP: OnBuildDotNetAssembly
    NP->>MC: Load Assembly
    MC->>NP: TypeDefinitions
    NP->>NP: Scan for [NetworkReplicated]
    NP->>NP: Scan for [NetworkRpc]
    NP->>CPP: Generate INetworkSerializable_Serialize
    NP->>CPP: Generate INetworkSerializable_Deserialize
    NP->>CPP: Generate RPC_Execute thunks
    NP->>CPP: Generate RPC_Invoke wrappers
    NP->>MC: Inject IL: AddSerializer calls
    NP->>MC: Inject IL: AddRPC calls
```

### Generated Serializer Structure

For each type with replicated fields, the plugin generates two functions in the `.Bindings.Gen.cpp` file:

- `INetworkSerializable_Serialize(void* instance, NetworkStream* stream, void* tag)` - writes replicated fields to stream
- `INetworkSerializable_Deserialize(void* instance, NetworkStream* stream, void* tag)` - reads replicated fields from stream

These are registered at runtime via `NetworkReplicator::AddSerializer()` calls in the type's initialization code. For details, see [RPC and Serialization](#10.2).

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:65-65]()

---

## Network Manager and Replication

### Network Manager Core

The `NetworkManager` is the central hub for network state. It manages the connection lifecycle via `NetworkConnectionState`, client registration via `NetworkClient`, and synchronization of the network clock (`Frame`). It supports `Server`, `Client`, and `Host` modes. The `NetworkManager` also provides events such as `StateChanged`, `ClientConnecting`, `ClientConnected`, and `ClientDisconnected` to allow game logic to react to network events.

**Sources:** [Source/Engine/Networking/NetworkManager.h:15-25](), [Source/Engine/Networking/NetworkManager.cpp:21-32](), [Source/Engine/Networking/NetworkManager.h:99-116]()

### Network Replicator

The `NetworkReplicator` maintains a global registry of all network objects using a `HashSet<NetworkReplicatedObject>`. It handles object registration, ownership assignment via `NetworkObjectRole`, and the core replication loop. Objects can be added, removed, spawned, and despawned from the network system. It also provides functionality to map object IDs and resolve foreign GUIDs to local `ScriptingObject` instances.

**Sources:** [Source/Engine/Networking/NetworkReplicator.cpp:238-241](), [Source/Engine/Networking/NetworkReplicator.h:78-90](), [Source/Engine/Networking/NetworkReplicator.h:124-125](), [Source/Engine/Networking/NetworkReplicator.h:135-137]()

For details on client lifecycle and ownership, see [Network Manager and Replication](#10.1).

---

## RPC and Serialization

### Remote Procedure Calls (RPC)

RPCs allow methods to be executed on remote peers. The system uses build-time code generation to create "thunks" that handle the serialization of method arguments into `NetworkStream` buffers, often utilizing `NetworkMessageIDs::ObjectRpc` as the message identifier. The `NetworkReplicator` manages the sending and receiving of these RPC messages.

**Sources:** [Source/Engine/Networking/NetworkReplicator.cpp:119-123](), [Source/Engine/Networking/NetworkReplicator.cpp:229-236]()

### Serialization and Network Keys

The `NetworkMessage` structure provides the binary protocol for writing and reading data. It includes methods for writing and reading various primitive types, vectors, quaternions, and strings. To optimize bandwidth, the system uses `NetworkKeys` to compress frequently used `Guid` identifiers and `StringAnsi` names into 4-byte indices. This mechanism ensures that full GUIDs or strings are only sent once, and subsequent transmissions use a smaller index.

**Sources:** [Source/Engine/Networking/NetworkMessage.h:15-18](), [Source/Engine/Networking/NetworkManager.cpp:41-91](), [Source/Engine/Networking/NetworkMessage.h:138-222](), [Source/Engine/Networking/NetworkManager.cpp:143-167]()

For details on the RPC protocol and buffer optimization, see [RPC and Serialization](#10.2).

---

## Network Transform and Prediction

### Network Replication Hierarchy

The `NetworkReplicationHierarchy` provides spatial partitioning and frequency control to optimize replication performance in large worlds. It allows culling objects based on their relevance to specific clients, using properties like `ReplicationFPS` and `CullDistance` on `NetworkReplicationHierarchyObject`. The hierarchy can also dynamically adjust replication rates and selectively send updates to clients based on their location.

**Sources:** [Source/Engine/Networking/NetworkReplicator.h:47-52](), [Source/Engine/Networking/NetworkReplicator.cpp:252-252](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:17-28](), [Source/Engine/Networking/NetworkReplicationHierarchy.cpp:136-168]()

### Network Transform and Transport

High-level replication of actor transforms is handled via components like `NetworkTransform` which support interpolation and client-side prediction. At the transport layer, the engine uses `INetworkDriver` abstractions, with `ENetDriver` being the default UDP implementation. The `ENetDriver` handles low-level packet sending and receiving, managing connections, and translating `NetworkChannelType` to ENet's packet flags for reliable or unreliable transmission. The `NetworkPeer` class acts as an intermediary, managing message pooling and interacting with the `INetworkDriver`.

**Sources:** [Source/Engine/Networking/Drivers/ENetDriver.h:16-18](), [Source/Engine/Networking/INetworkDriver.h:12-14](), [Source/Engine/Networking/Drivers/ENetDriver.cpp:21-33](), [Source/Engine/Networking/NetworkPeer.cpp:140-145]()

For details on spatial culling and prediction, see [Network Transform and Prediction](#10.3).

---

## Summary Tables

### Key Classes Reference

| Class | Location | Purpose |
|-------|----------|---------|
| `NetworkManager` | [Source/Engine/Networking/NetworkManager.h:48-48]() | Connection state, mode, client list |
| `NetworkReplicator` | [Source/Engine/Networking/NetworkReplicator.h:31-31]() | Object registry, serialization, RPC |
| `NetworkPeer` | [Source/Engine/Networking/NetworkPeer.h:18-18]() | Transport abstraction and message pooling |
| `NetworkMessage` | [Source/Engine/Networking/NetworkMessage.h:15-15]() | Low-level message buffer |
| `ENetDriver` | [Source/Engine/Networking/Drivers/ENetDriver.h:16-16]() | UDP transport implementation via ENet |
| `INetworkDriver` | [Source/Engine/Networking/INetworkDriver.h:12-12]() | Interface for low-level transport drivers |
| `NetworkConfig` | [Source/Engine/Networking/NetworkConfig.h:12-12]() | Settings for drivers and message pools |
| `NetworkReplicationHierarchy` | [Source/Engine/Networking/NetworkReplicationHierarchy.h:141-141]() | Spatial partitioning and relevance culling for replicated objects |

### API Functions Reference

| Function | Purpose |
|----------|---------|
| `NetworkManager::StartServer()` | Begin hosting as server | [Source/Engine/Networking/NetworkManager.h:167-167]() |
| `NetworkManager::StartClient()` | Connect to remote server | [Source/Engine/Networking/NetworkManager.h:172-172]() |
| `NetworkReplicator::AddObject()` | Register object for replication | [Source/Engine/Networking/NetworkReplicator.h:83-83]() |
| `NetworkReplicator::SpawnObject()` | Spawn across network to clients | [Source/Engine/Networking/NetworkReplicator.h:97-97]() |
| `NetworkReplicator::DespawnObject()` | Remove from network and delete on clients | [Source/Engine/Networking/NetworkReplicator.h:112-112]() |
| `NetworkPeer::CreateMessage()` | Allocate a message from the pool | [Source/Engine/Networking/NetworkPeer.cpp:140-145]() |
| `NetworkReplicator::AddSerializer()` | Adds a custom serialization callback for a scripting type | [Source/Engine/Networking/NetworkReplicator.h:58-65]() |
| `NetworkReplicationHierarchyUpdateResult::SetClientLocation()` | Sets the viewer location for a client for culling | [Source/Engine/Networking/NetworkReplicationHierarchy.h:201-202]() |

**Sources:** [Source/Engine/Networking/NetworkManager.h:164-183](), [Source/Engine/Networking/NetworkReplicator.h:57-112](), [Source/Engine/Networking/NetworkPeer.cpp:138-143](), [Source/Engine/Networking/NetworkReplicator.h:58-65](), [Source/Engine/Networking/NetworkReplicationHierarchy.h:201-202]()

---

