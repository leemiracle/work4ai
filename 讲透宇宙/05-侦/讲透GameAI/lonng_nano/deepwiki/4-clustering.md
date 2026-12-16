<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 4 Clustering · fetched 2026-11-12 -->

# Clustering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/cluster.go
- cluster/clusterpb/cluster.pb.go
- cluster/clusterpb/proto/cluster.proto
- cluster/handler.go
- cluster/node.go

</details>



This document describes Nano's clustering system, which enables distributed deployment of Nano applications across multiple nodes. Clustering allows you to scale your application horizontally, distribute game components across servers, and create resilient architectures. For information about specific node types and their responsibilities, see [Node Types](#4.1).

## Overview

The Nano clustering system allows applications to scale beyond a single server by distributing services across multiple nodes while maintaining transparent communication between them. This enables you to:

1. Increase capacity beyond a single server
2. Separate concerns (e.g., having dedicated gate nodes for client connections)
3. Provide redundancy for fault tolerance
4. Allocate specialized resources for different game services

```mermaid
flowchart TD
    Client["Client"] <--WebSocket/TCP--> Gate["Gate Node"]
    
    Gate --gRPC--> Backend1["Backend Node 1"]
    Gate --gRPC--> Backend2["Backend Node 2"]
    Gate --gRPC--> BackendN["Backend Node N"]
    
    Master["Master Node"] --gRPC--> Gate
    Master --gRPC--> Backend1
    Master --gRPC--> Backend2
    Master --gRPC--> BackendN
    
    subgraph "Cluster"
        Master
        Gate
        Backend1
        Backend2
        BackendN
    end
```

Sources: [cluster/node.go:61-78](), [cluster/cluster.go:34-44]()

## Cluster Architecture

The Nano cluster consists of several node types working together to provide a cohesive system. At the core of the clustering implementation are the following components:

### Key Cluster Components

```mermaid
classDiagram
    class Node {
        +ServiceAddr string
        +Options
        +cluster *cluster
        +handler *LocalHandler
        +server *grpc.Server
        +rpcClient *rpcClient
        +sessions map[int64]*Session
        +Startup() error
        +Shutdown()
    }
    
    class cluster {
        +currentNode *Node
        +members []*Member
        +Register()
        +Unregister()
        +Heartbeat()
        +checkMemberHeartbeat()
    }
    
    class LocalHandler {
        +localServices map[string]*Service
        +localHandlers map[string]*Handler
        +remoteServices map[string][]*MemberInfo
        +processMessage()
        +remoteProcess()
        +localProcess()
    }
    
    class Member {
        +isMaster bool
        +memberInfo *MemberInfo
        +lastHeartbeatAt time.Time
    }
    
    class MemberInfo {
        +Label string
        +ServiceAddr string
        +Services []string
    }
    
    Node "1" *-- "1" cluster : contains
    Node "1" *-- "1" LocalHandler : contains
    cluster "1" *-- "*" Member : contains
    Member "1" *-- "1" MemberInfo : contains
```

Sources: [cluster/node.go:61-78](), [cluster/cluster.go:34-44](), [cluster/handler.go:99-108](), [cluster/clusterpb/proto/cluster.proto:5-9]()

The core clustering components are:

1. **Node**: Represents a server in the cluster. It can be configured as a master, member, or gate node.

2. **Cluster**: Manages the collection of member nodes, handles node registration, and monitors node health.

3. **LocalHandler**: Manages local and remote service routing, determining whether to process a message locally or forward it to another node.

4. **Member**: Represents a node registered in the cluster, containing service information and status.

## Node Registration and Discovery

When Nano operates in cluster mode, nodes must register with the master node to join the cluster. This process establishes communication channels and shares service information.

### Registration Flow

```mermaid
sequenceDiagram
    participant MemberNode as Member Node
    participant MasterNode as Master Node
    participant OtherMembers as Other Members
    
    MemberNode->>MasterNode: Register(MemberInfo)
    MasterNode->>MasterNode: Add Member to registry
    
    loop For each existing member
        MasterNode->>OtherMembers: NewMember(MemberInfo)
        OtherMembers->>OtherMembers: Update remote services
    end
    
    MasterNode->>MemberNode: RegisterResponse(all members)
    MemberNode->>MemberNode: Initialize remote services
    
    loop Every heartbeat interval
        MemberNode->>MasterNode: Heartbeat(MemberInfo)
        MasterNode->>MasterNode: Update last heartbeat time
    end
```

Sources: [cluster/node.go:133-191](), [cluster/cluster.go:54-101](), [cluster/cluster.go:162-186]()

The registration process involves:

1. A member node calls the `Register` method on the master with its info (address and services)
2. The master adds the node to its registry and notifies all existing members about the new member
3. The master returns information about all existing members to the new node
4. The new node initializes its remote service registry with information about other members
5. The node begins sending periodic heartbeats to the master

If a node fails to send heartbeats for a certain period (4 times the heartbeat interval), the master will consider it failed and unregister it from the cluster.

## Service Registration and Discovery

Components running on a node register themselves as services. When a node joins the cluster, it announces its services, making them discoverable by other nodes.

### Service Management

```mermaid
graph TD
    subgraph "Member Node"
        Component1["Component 1"] --> |"register"| LocalServices["Local Services Registry"]
        Component2["Component 2"] --> |"register"| LocalServices
        RemoteServices["Remote Services Registry"]
    end
    
    subgraph "Member Node 2"
        Component3["Component 3"] --> |"register"| LocalServices2["Local Services Registry"]
        RemoteServices2["Remote Services Registry"]
    end
    
    subgraph "Master Node"
        MemberRegistry["Member Registry"]
    end
    
    LocalServices --> |"announce during registration"| MemberRegistry
    LocalServices2 --> |"announce during registration"| MemberRegistry
    
    MemberRegistry --> |"update during registration"| RemoteServices
    MemberRegistry --> |"update during registration"| RemoteServices2
```

Sources: [cluster/handler.go:122-141](), [cluster/node.go:166-176](), [cluster/handler.go:143-157]()

The service registry process:

1. Components register with their local node, creating a local service registry
2. When the node registers with the master, it announces all its local services
3. The master forwards this information to other nodes
4. Each node maintains a remote service registry with information about services on other nodes

This information is used during message routing to determine where to forward requests.

## Message Routing

When a message arrives from a client, the system needs to determine if it should be handled locally or forwarded to another node. This routing decision is based on the service requested.

### Message Routing Process

```mermaid
flowchart TD
    Start["Receive message from client"] --> CheckRoute["Extract service from route"]
    CheckRoute --> LocalCheck{"Service available locally?"}
    
    LocalCheck -->|"Yes"| ProcessLocal["Process message locally"]
    LocalCheck -->|"No"| FindRemote["Find node with service"]
    
    FindRemote --> BindCheck{"Route already bound?"}
    BindCheck -->|"Yes"| UseExisting["Use existing binding"]
    BindCheck -->|"No"| SelectNode["Select node randomly or with custom route"]
    
    SelectNode --> BindRoute["Bind route to selected node"]
    UseExisting --> Forward["Forward message to remote node"]
    BindRoute --> Forward
    
    Forward --> RemoteProcess["Remote node processes message"]
    RemoteProcess --> ResponseBack["Response sent back to gate"]
    ResponseBack --> ClientResponse["Response delivered to client"]
    
    ProcessLocal --> LocalResponse["Generate response"]
    LocalResponse --> ClientResponse
```

Sources: [cluster/handler.go:327-409](), [cluster/handler.go:411-429]()

Key points in message routing:

1. The system extracts the service name from the message route (format: `service.method`)
2. It checks if the service is available locally
3. If not, it finds nodes that provide the service
4. For the first request, it selects a node (randomly by default, or using a custom routing strategy)
5. It binds the service route to the selected node for subsequent requests
6. The message is forwarded to the remote node using gRPC
7. Responses are routed back through the original path

## Heartbeating and Health Monitoring

The cluster uses a heartbeat mechanism to detect node failures. Each member node periodically sends a heartbeat to the master, which tracks the last heartbeat time for each member.

### Heartbeat Mechanism

```mermaid
sequenceDiagram
    participant Member as Member Node
    participant Master as Master Node
    
    loop Every heartbeat interval
        Member->>Master: Heartbeat(MemberInfo)
        Master->>Master: Update lastHeartbeatAt
    end
    
    loop Every heartbeat interval (on master)
        Master->>Master: Check all members' lastHeartbeatAt
        opt If (now - lastHeartbeatAt) > 4*heartbeatInterval
            Master->>Master: Unregister member
            Master->>OtherMembers: DelMember(serviceAddr)
        end
    end
```

Sources: [cluster/node.go:425-462](), [cluster/cluster.go:162-186](), [cluster/cluster.go:188-219]()

The heartbeat process:

1. Member nodes send heartbeat messages to the master at regular intervals (defined in `env.Heartbeat`)
2. The master updates the `lastHeartbeatAt` timestamp for each member
3. The master periodically checks if any member has failed to send heartbeats
4. If a member hasn't sent a heartbeat for 4 times the heartbeat interval, it's considered failed
5. The master unregisters the failed node and notifies other members

## Session Management in Clusters

A key challenge in a clustered environment is managing sessions that span multiple nodes. Nano solves this by having the gate node maintain the physical connection with clients while creating virtual sessions on backend nodes.

### Distributed Session Mechanism

```mermaid
graph TD
    subgraph "Gate Node"
        GateSession["Physical Session"] --> |"stores"| SessionRegistry["Sessions Registry"]
    end
    
    subgraph "Backend Node 1"
        VirtualSession1["Virtual Session"] 
        Acceptor1["Acceptor"]
    end
    
    subgraph "Backend Node 2"
        VirtualSession2["Virtual Session"]
        Acceptor2["Acceptor"]
    end
    
    GateSession --> |"maps to"| VirtualSession1
    GateSession --> |"maps to"| VirtualSession2
    
    VirtualSession1 --> Acceptor1
    VirtualSession2 --> Acceptor2
    
    Acceptor1 --> |"communicates via"| GRPCToGate1["gRPC to Gate"]
    Acceptor2 --> |"communicates via"| GRPCToGate2["gRPC to Gate"]
    
    GRPCToGate1 --> GateSession
    GRPCToGate2 --> GateSession
```

Sources: [cluster/node.go:297-332](), [cluster/node.go:376-385]()

Session handling in a cluster:

1. Gate nodes maintain physical connections with clients
2. When a message is forwarded to a backend node, a virtual session is created if it doesn't exist
3. The virtual session uses an "acceptor" that communicates back to the gate node via gRPC
4. When a session is closed at the gate, the closure is propagated to all backend nodes
5. Backend nodes can push messages to clients through their virtual sessions, which route through the gate

## Configuration Options

Configuring a Nano cluster involves setting various options for each node. The `Options` struct in the `Node` type provides these configuration parameters.

### Core Cluster Configuration Parameters

| Option | Type | Description |
|--------|------|-------------|
| IsMaster | bool | Determines if the node is a master node |
| AdvertiseAddr | string | The address of the master node (for non-master nodes) |
| ServiceAddr | string | The RPC service address for this node |
| ClientAddr | string | The address for client connections (for gate nodes) |
| IsWebsocket | bool | Whether to use WebSocket for client connections |
| RetryInterval | time.Duration | Interval for registration retry on failure |
| RemoteServiceRoute | func | Custom function for routing service requests |
| UnregisterCallback | func | Callback function when a node unregisters |

Sources: [cluster/node.go:45-59]()

To configure a Nano cluster:

1. Designate one node as the master by setting `IsMaster: true`
2. For all other nodes, provide the master's address in `AdvertiseAddr`
3. Provide a unique `ServiceAddr` for each node for inter-node communication
4. For nodes that accept client connections, set `ClientAddr`

## Example Cluster Initialization

Here's a basic outline of how to initialize different node types in a Nano cluster:

### Master Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Register your game components
components.Register(...)

// Create master node
masterNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      true,
        Components:    components,
        ServiceAddr:   "127.0.0.1:3010",
    },
}

// Start the node
masterNode.Startup()
```

### Backend Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Register your game components
components.Register(...)

// Create backend node
backendNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      false,
        AdvertiseAddr: "127.0.0.1:3010", // Master address
        Components:    components,
        ServiceAddr:   "127.0.0.1:3011",
    },
}

// Start the node
backendNode.Startup()
```

### Gate Node Initialization

```go
// Initialize components
components := component.NewComponents()

// Create gate node
gateNode := &cluster.Node{
    Options: cluster.Options{
        IsMaster:      false,
        AdvertiseAddr: "127.0.0.1:3010", // Master address
        Components:    components,
        ServiceAddr:   "127.0.0.1:3012",
        ClientAddr:    "127.0.0.1:3250",
        IsWebsocket:   true,
    },
}

// Start the node
gateNode.Startup()
```

Sources: [cluster/node.go:80-123]()

## Conclusion

Nano's clustering system provides a flexible way to scale applications across multiple servers. The system handles the complexities of service discovery, message routing, session management, and health monitoring, allowing you to focus on building game components and business logic.

Key features of the clustering system include:

1. Dynamic node registration and discovery
2. Automatic service routing
3. Transparent session management across nodes
4. Health monitoring and fault detection
5. Flexible configuration options

For more detailed information on the different node types and their specific responsibilities, see [Node Types](#4.1). For information on how nodes communicate with each other, see [Inter-Node Communication](#4.2).

---

