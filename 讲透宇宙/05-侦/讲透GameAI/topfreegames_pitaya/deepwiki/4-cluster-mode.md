<!-- source: DeepWiki mcp.deepwiki.com · repo topfreegames/pitaya · page 4 Cluster Mode · fetched 2026-11-12 -->

# Cluster Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/tests.yaml
- .readthedocs.yaml
- docs/configuration.rst
- go.work
- pkg/agent/agent.go
- pkg/agent/agent_test.go
- pkg/builder.go
- pkg/cluster/nats_rpc_client.go
- pkg/cluster/nats_rpc_common.go
- pkg/cluster/nats_rpc_server.go
- pkg/cluster/nats_rpc_server_test.go
- pkg/config/config.go
- pkg/config/viper_config.go
- pkg/metrics/constants.go
- pkg/metrics/prometheus_reporter.go

</details>



Cluster mode enables Pitaya applications to run as distributed systems with multiple server instances coordinating through service discovery and inter-server communication. This mode allows horizontal scaling by deploying frontend servers to handle client connections and backend servers to process game logic, all communicating through a shared message bus.

For information about standalone single-server deployment, see [Architecture](#2). For details about individual components like service discovery and RPC communication, see [Service Discovery](#4.1) and [RPC Communication](#4.2).

## Architecture Overview

Cluster mode transforms Pitaya from a single-server application into a distributed system where servers discover each other and communicate via RPC calls. The architecture separates concerns between frontend servers that manage client connections and backend servers that handle business logic.

**Cluster Architecture Diagram**
```mermaid
graph TB
    subgraph "Client Layer"
        WEB["Web Browsers"]
        MOBILE["Mobile Apps"]
        GAMES["Game Clients"]
    end
    
    subgraph "Frontend Servers"
        FE1["Frontend Server 1<br/>connector"]
        FE2["Frontend Server 2<br/>connector"]
    end
    
    subgraph "Backend Servers"
        BE1["Room Server<br/>room"]
        BE2["Game Server<br/>game"]
        BE3["Worker Server<br/>worker"]
    end
    
    subgraph "Infrastructure"
        NATS["NATS Cluster<br/>Message Bus"]
        ETCD["etcd Cluster<br/>Service Discovery"]
        REDIS["Redis<br/>Worker Queue"]
    end
    
    WEB --> FE1
    MOBILE --> FE1
    GAMES --> FE2
    
    FE1 -.->|"RPC Calls"| BE1
    FE1 -.->|"RPC Calls"| BE2
    FE2 -.->|"RPC Calls"| BE3
    
    BE1 -.->|"RPC Calls"| BE2
    BE2 -.->|"RPC Calls"| BE3
    
    FE1 --> NATS
    FE2 --> NATS
    BE1 --> NATS
    BE2 --> NATS
    BE3 --> NATS
    
    FE1 --> ETCD
    FE2 --> ETCD
    BE1 --> ETCD
    BE2 --> ETCD
    BE3 --> ETCD
    
    BE3 --> REDIS
```

The cluster operates with three core infrastructure components:

- **NATS**: Message bus for inter-server RPC communication
- **etcd**: Distributed key-value store for service discovery
- **Redis**: Queue backend for worker job coordination

Sources: [pkg/cluster/nats_rpc_server.go:42-72](), [pkg/cluster/etcd_service_discovery.go](), [docs/configuration.rst:7-82]()

## Server Types and Roles

Cluster mode distinguishes between frontend and backend servers, each serving different purposes in the distributed architecture.

**Server Role Communication Flow**
```mermaid
graph LR
    subgraph "Frontend Servers"
        CONN["Connector<br/>Frontend=true"]
    end
    
    subgraph "Backend Servers"  
        ROOM["Room<br/>Frontend=false"]
        GAME["Game<br/>Frontend=false"]
        WORKER["Worker<br/>Frontend=false"]
    end
    
    subgraph "Client Communication"
        CLIENT["Game Clients"]
    end
    
    subgraph "Service Discovery"
        ETCD_SD["EtcdServiceDiscovery"]
    end
    
    subgraph "RPC Layer"
        NATS_CLIENT["NatsRPCClient"]
        NATS_SERVER["NatsRPCServer"]
    end
    
    CLIENT -->|"WebSocket/TCP"| CONN
    CONN -->|"Call()"| NATS_CLIENT
    NATS_CLIENT -->|"NATS Messages"| NATS_SERVER
    NATS_SERVER -->|"Process"| ROOM
    NATS_SERVER -->|"Process"| GAME
    NATS_SERVER -->|"Process"| WORKER
    
    CONN --> ETCD_SD
    ROOM --> ETCD_SD
    GAME --> ETCD_SD
    WORKER --> ETCD_SD
```

### Frontend Servers
Frontend servers (`Frontend=true`) handle client connections and act as gateways to the cluster:

- Accept WebSocket/TCP connections from clients
- Route client requests to appropriate backend servers via RPC
- Manage client sessions and connection state
- Subscribe to user-specific NATS topics for server-to-client messages

### Backend Servers  
Backend servers (`Frontend=false`) process application logic without direct client connections:

- Handle specific game logic (rooms, gameplay, user management)
- Process RPC requests from frontend servers
- Communicate with other backend servers as needed
- Can run specialized worker processes for background jobs

Sources: [pkg/cluster/nats_rpc_server.go:153-166](), [pkg/builder.go:116-132](), [pkg/cluster/server.go]()

## Initialization and Builder Configuration

Cluster mode is configured during application initialization through the `Builder` with `ServerMode` set to `Cluster`. The builder automatically sets up the required cluster components.

**Cluster Initialization Flow**
```mermaid
graph TD
    START["NewBuilder()"] --> MODE{"ServerMode == Cluster?"}
    MODE -->|"Yes"| ETCD["Create EtcdServiceDiscovery"]
    MODE -->|"No"| STANDALONE["Standalone Mode"]
    
    ETCD --> NATS_SERVER["Create NatsRPCServer"]
    NATS_SERVER --> NATS_CLIENT["Create NatsRPCClient"]
    NATS_CLIENT --> WORKER["Create Worker"]
    WORKER --> BUILD["Build() App"]
    
    BUILD --> INIT["app.Start()"]
    INIT --> SD_INIT["ServiceDiscovery.Init()"]
    INIT --> RPC_INIT["RPCServer.Init()"]
    INIT --> CLIENT_INIT["RPCClient.Init()"]
```

The builder creates cluster components automatically when `ServerMode` is set to `Cluster`:

```go
if serverMode == Cluster {
    serviceDiscovery, err = cluster.NewEtcdServiceDiscovery(config.Cluster.SD.Etcd, server, dieChan)
    rpcServer, err = cluster.NewNatsRPCServer(config.Cluster.RPC.Server.Nats, server, metricsReporters, dieChan, sessionPool)  
    rpcClient, err = cluster.NewNatsRPCClient(config.Cluster.RPC.Client.Nats, server, metricsReporters, dieChan)
}
```

Sources: [pkg/builder.go:116-132](), [pkg/builder.go:188-218]()

## Configuration Requirements

Cluster mode requires configuration of three main subsystems through the configuration system. Each component has extensive configuration options for production deployment.

### Service Discovery Configuration

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.sd.etcd.endpoints` | `localhost:2379` | Comma-separated etcd endpoints |
| `pitaya.cluster.sd.etcd.prefix` | `pitaya/` | Key prefix for service registration |
| `pitaya.cluster.sd.etcd.heartbeat.ttl` | `60s` | Heartbeat lease TTL |
| `pitaya.cluster.sd.etcd.syncservers.interval` | `120s` | Server sync interval |

### RPC Server Configuration  

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.rpc.server.nats.connect` | `nats://localhost:4222` | NATS server connection string |
| `pitaya.cluster.rpc.server.nats.services` | `30` | Number of concurrent service goroutines |
| `pitaya.cluster.rpc.server.nats.buffer.messages` | `75` | Message buffer size |
| `pitaya.cluster.rpc.server.nats.buffer.push` | `100` | Push message buffer size |

### RPC Client Configuration

| Configuration Key | Default | Description |
|-------------------|---------|-------------|
| `pitaya.cluster.rpc.client.nats.connect` | `nats://localhost:4222` | NATS server connection string |
| `pitaya.cluster.rpc.client.nats.requesttimeout` | `5s` | RPC request timeout |
| `pitaya.cluster.rpc.client.nats.maxreconnectionretries` | `15` | Maximum reconnection attempts |

Sources: [docs/configuration.rst:7-201](), [pkg/config/config.go:438-481]()

## Message Routing and Topics

Cluster mode uses a structured topic naming convention for NATS messages to route communications between servers and to specific users.

**NATS Topic Structure**
```mermaid
graph TD
    subgraph "Server-to-Server Topics"
        RPC["pitaya/servers/{serverType}/{serverID}"]
        BIND["pitaya/{serverType}/bindings"]
    end
    
    subgraph "User-Specific Topics"
        PUSH["pitaya/{serverType}/user/{userID}/push"]
        KICK["pitaya/{serverType}/user/{userID}/kick"]
    end
    
    subgraph "Message Flow"
        CLIENT_REQ["Client Request"] --> FRONTEND["Frontend Server"]
        FRONTEND --> RPC
        RPC --> BACKEND["Backend Server"]
        
        BACKEND --> PUSH
        PUSH --> FRONTEND
        FRONTEND --> CLIENT_RESP["Client Response"]
        
        BACKEND --> KICK
        KICK --> FRONTEND
        FRONTEND --> CLIENT_KICK["Client Kick"]
    end
```

### Topic Functions

The cluster uses specific functions to generate topic names consistently:

- `getChannel(serverType, serverID)`: Returns `pitaya/servers/{serverType}/{serverID}` for RPC calls
- `GetUserMessagesTopic(uid, svType)`: Returns `pitaya/{svType}/user/{uid}/push` for user messages  
- `GetUserKickTopic(uid, svType)`: Returns `pitaya/{svType}/user/{uid}/kick` for user kicks
- `GetBindBroadcastTopic(svType)`: Returns `pitaya/{svType}/bindings` for session binding notifications

Sources: [pkg/cluster/nats_rpc_server.go:137-150](), [pkg/cluster/nats_rpc_common.go:30-32]()

## Error Handling and Resilience

Cluster mode implements several resilience patterns to handle network failures and server outages gracefully.

### Connection Management

NATS connections include comprehensive error handlers:

- **Disconnect Handler**: Logs disconnection events and reasons
- **Reconnect Handler**: Logs successful reconnections with server details  
- **Closed Handler**: Triggers application shutdown on connection loss
- **Error Handler**: Handles slow consumer and other NATS-specific errors

### Request Timeout and Retry

RPC calls include timeout handling and error classification:

- Configurable request timeouts with `pitaya.cluster.rpc.client.nats.requesttimeout`
- Automatic retry logic with exponential backoff for connection failures
- Proper error propagation with custom error codes for timeout scenarios

### Message Buffer Management

The system includes buffer monitoring and capacity management:

- Configurable buffer sizes for different message types
- Metrics reporting for buffer capacity and dropped messages
- Graceful degradation when buffers reach capacity

Sources: [pkg/cluster/nats_rpc_common.go:34-71](), [pkg/cluster/nats_rpc_client.go:147-246](), [pkg/cluster/nats_rpc_server.go:399-433]()

---

