<!-- source: DeepWiki mcp.deepwiki.com · repo cloudwu/skynet · page 4 Distributed Computing · fetched 2026-11-12 -->

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/cluster1.lua
- examples/cluster2.lua
- examples/config.c1
- examples/config.c2
- examples/simpledb.lua
- lualib-src/lua-cluster.c
- lualib/skynet/cluster.lua
- service-src/service_harbor.c
- service/clusteragent.lua
- service/clusterd.lua
- service/clusterproxy.lua
- service/clustersender.lua
- skynet-src/skynet_error.c
- skynet-src/skynet_harbor.c
- skynet-src/skynet_harbor.h

</details>



## Purpose and Scope

This document describes Skynet's distributed computing capabilities, which enable communication and coordination between multiple Skynet nodes. The distributed computing system in Skynet provides the infrastructure for constructing cluster-based applications that can scale horizontally across multiple machines or processes.

For details on the core architecture and message passing within a single Skynet node, see [Core Architecture](#2). For information about the network system that underpins cluster communication, see [Network System](#3).

## Cluster System Overview

Skynet's distributed computing is implemented through its cluster system, which allows services on different Skynet nodes to communicate seamlessly. The cluster system provides a layer of abstraction that makes remote service calls look similar to local ones, while handling the complexities of network communication, node discovery, and message serialization.

```mermaid
graph TD
    subgraph "Cluster System Architecture"
        A["clusterd.lua<br>Main Cluster Service"] --- B["clusteragent.lua<br>Handles Incoming Connections"]
        A --- C["clustersender.lua<br>Handles Outgoing Connections"]
        A --- D["service_harbor.c<br>Low-level Communication"]
        E["cluster.lua<br>Cluster API"] --- A
        
        F["Application Service"] --- E
        G["lua-cluster.c<br>Protocol Implementation"] --- A
        G --- B
        G --- C
    end
    
    subgraph "Multi-Node Setup"
        H["Node 1"] <--> I["Node 2"]
        I <--> J["Node 3"]
        
        H1["Harbor Service<br>(Node 1)"] --- H
        I1["Harbor Service<br>(Node 2)"] --- I
        J1["Harbor Service<br>(Node 3)"] --- J
    end
    
    A -.- H1
```

Sources: [service/clusterd.lua](), [service/clusteragent.lua](), [service/clustersender.lua](), [service-src/service_harbor.c](), [lualib/skynet/cluster.lua](), [lualib-src/lua-cluster.c]()

## Core Components

### Cluster Service (`clusterd.lua`)

The Cluster Service is the central component that manages cluster configuration, node connections, and message routing. It maintains information about other nodes in the cluster and facilitates communication between them.

Key responsibilities:
- Loading and managing cluster configuration
- Establishing connections to other nodes
- Handling global name registration
- Managing socket events for inter-node communication

### Cluster Agent (`clusteragent.lua`)

The Cluster Agent handles incoming connections from other nodes, processes requests, and returns responses. Each connection from another node gets its own Cluster Agent service instance.

### Cluster Sender (`clustersender.lua`)

The Cluster Sender handles outgoing connections to other nodes. It's responsible for:
- Establishing and maintaining socket connections
- Serializing and sending messages
- Handling responses
- Managing session tracking for request/response pairs

### Harbor Service (`service_harbor.c`)

The Harbor Service provides low-level communication capabilities between nodes. It's implemented in C for performance and handles the actual data transmission between Skynet instances.

Sources: [service/clusterd.lua](), [service/clusteragent.lua](), [service/clustersender.lua](), [service-src/service_harbor.c]()

## Architecture and Communication Flow

```mermaid
sequenceDiagram
    participant "App Service (Node 1)" as A
    participant "cluster.lua (Node 1)" as C1
    participant "clusterd (Node 1)" as D1
    participant "clustersender (Node 1)" as S1
    participant "clusteragent (Node 2)" as A2
    participant "Target Service (Node 2)" as T

    A->>C1: cluster.call("node2", "service_name", ...)
    C1->>D1: Get sender for "node2"
    D1->>S1: Create if not exists
    C1->>S1: Send request
    S1->>A2: Binary protocol message
    A2->>T: Forward request
    T->>A2: Return response
    A2->>S1: Binary protocol response
    S1->>C1: Return response
    C1->>A: Return result
```

Sources: [lualib/skynet/cluster.lua:60-68](), [service/clustersender.lua:12-30](), [service/clusteragent.lua:47-124]()

## Cluster Protocol

The cluster system uses a custom binary protocol for communication between nodes. This protocol is implemented in `lua-cluster.c` and handles various message types:

1. **Request**: Call a service on another node and expect a response
2. **Push**: Send a message to a service on another node without expecting a response
3. **Response**: Return the result of a request
4. **Multi-part**: Handle large messages by splitting them into multiple parts

### Message Format

Request packages for addressing by numeric ID:
```
WORD sz+9
BYTE 0
DWORD addr      (Service address)
DWORD session   (Session ID)
PADDING msg(sz) (Message payload)
```

Request packages for addressing by name:
```
WORD sz+6+namelen
BYTE 0x80
BYTE namelen    (Length of service name)
STRING name     (Service name)
DWORD session   (Session ID)
PADDING msg(sz) (Message payload)
```

For large messages, the protocol switches to a multi-part format to efficiently handle data that exceeds buffer limits.

Sources: [lualib-src/lua-cluster.c:40-82](), [lualib-src/lua-cluster.c:395-409]()

## Cluster API

The cluster API is provided through `lualib/skynet/cluster.lua` and offers a high-level interface for interacting with the cluster system:

### Key Functions

| Function | Description | Example |
|----------|-------------|---------|
| `cluster.call(node, address, ...)` | Make a synchronous call to a service on another node | `local result = cluster.call("db", "service_name", "method", args)` |
| `cluster.send(node, address, ...)` | Send an asynchronous message to a service on another node | `cluster.send("db", "service_name", "notify", data)` |
| `cluster.open(port[, maxclient])` | Open a port for cluster communication | `cluster.open(8001)` |
| `cluster.reload(config)` | Update cluster configuration | `cluster.reload({db = "127.0.0.1:2528"})` |
| `cluster.register(name, addr)` | Register a global service name | `cluster.register("myservice", service_addr)` |
| `cluster.proxy(node, name)` | Create a local proxy for a remote service | `local proxy = cluster.proxy("db", "service_name")` |

### Configuration

Cluster configuration defines the network addresses of other nodes. It can be loaded from a file specified by the `cluster` configuration parameter or updated at runtime using `cluster.reload()`.

Example configuration:
```lua
cluster.reload {
    db = "127.0.0.1:2528",
    compute = "127.0.0.1:2529",
}
```

Sources: [lualib/skynet/cluster.lua:60-118](), [examples/cluster1.lua:6-9]()

## Global Name Service

The cluster system includes a global name service that allows services to be registered with a name that can be accessed from any node in the cluster.

### Name Registration and Resolution

1. Services can be registered with a name using `cluster.register(name, addr)`
2. Other nodes can access the service using the `@name` format
3. Names are resolved to addresses through the cluster system

```mermaid
graph LR
    subgraph "Node 1"
        A["Application<br>Service"] --> B["cluster.register<br>'sdb'"]
        B --> C["clusterd<br>Service"]
    end
    
    subgraph "Node 2"
        D["Application<br>Service"] --> E["cluster.call<br>'node1', '@sdb'"]
        E --> F["clusterd<br>Service"]
        F -- "Query name 'sdb'" --> G["clustersender"]
        G -- "network request" --> C
        C -- "return service address" --> G
        G -- "forward request" --> H["clusteragent"]
        H --> I["Target Service"]
    end
```

Sources: [service/clusterd.lua:203-231](), [service/clusteragent.lua:15-43]()

## Implementation Details

### Connection Management

When a node needs to communicate with another node for the first time:

1. The clusterd service creates a clustersender service for that node
2. The clustersender establishes a socket connection to the target node
3. The target node's clusterd service creates a clusteragent to handle the incoming connection
4. Messages can now flow between the nodes

### Message Queuing

Messages that cannot be sent immediately (e.g., when a connection is being established) are queued:

1. Each sender maintains a queue of pending messages
2. Messages are sent once the connection is established
3. For named services that haven't been resolved yet, messages are queued until the name is resolved

Sources: [service/clusterd.lua:90-138](), [lualib/skynet/cluster.lua:12-44]()

## Harbor System

The Harbor system is the low-level component responsible for routing messages between nodes. Each Skynet instance has a unique Harbor ID that's used to identify it within the cluster.

### Harbor ID and Address Format

Skynet handles are 32-bit values. The high bits are used to store the Harbor ID, allowing the system to determine if a message is local or should be forwarded to another node.

```
Handle format: [Harbor ID] [Service ID]
```

The Harbor service intercepts messages to remote handles and forwards them to the appropriate node using the Harbor ID.

Sources: [service-src/service_harbor.c:1-14](), [skynet-src/skynet_harbor.c:25-30]()

## Usage Examples

### Basic Cluster Setup

```lua
-- Node 1
skynet.start(function()
    -- Configure the cluster
    cluster.reload {
        db = "127.0.0.1:2528",
        compute = "127.0.0.1:2529",
    }
    
    -- Create and register a service
    local service = skynet.newservice("myservice")
    cluster.register("shared_service", service)
    
    -- Open the cluster port
    cluster.open(2528)
end)

-- Node 2
skynet.start(function()
    -- Configure the cluster
    cluster.reload {
        db = "127.0.0.1:2528",
        compute = "127.0.0.1:2529",
    }
    
    -- Call the registered service on Node 1
    local result = cluster.call("db", "@shared_service", "method", args)
    
    -- Create a proxy for simpler access
    local proxy = cluster.proxy("db", "@shared_service")
    local result2 = skynet.call(proxy, "lua", "method", args)
end)
```

Sources: [examples/cluster1.lua](), [examples/cluster2.lua]()

## Error Handling

The cluster system includes mechanisms for handling various error conditions:

1. **Node Failure**: If a node becomes unreachable, pending requests will fail with errors
2. **Service Not Found**: If a requested service doesn't exist, an error is returned
3. **Connection Failures**: Connection issues are reported to the calling service

When a node goes down, the system detects this and reports it, allowing services to react appropriately.

Sources: [service/clusterd.lua:249-258](), [service/clustersender.lua:60-70]()

## Summary

Skynet's distributed computing capabilities, implemented through its cluster system, provide a powerful foundation for building scalable, multi-node applications. The system abstracts away the complexities of network communication, allowing services to communicate across nodes with an API similar to local service calls.

The combination of the clusterd service, cluster agents, cluster senders, and the harbor system creates a robust infrastructure for distributed computing that balances performance, ease of use, and reliability.

---

