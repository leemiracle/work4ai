<!-- source: DeepWiki mcp.deepwiki.com · repo lonng/nano · page 6 Configuration · fetched 2026-11-12 -->

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- cluster/clusterpb/cluster_grpc.pb.go
- cluster/errors.go
- cluster/member.go
- internal/env/env.go
- options.go

</details>



This page documents the configuration options available in the Nano framework. Nano uses a functional options pattern to configure various aspects of the server and cluster behavior. Configuration is applied when initializing the application through option functions.

For information about serialization options, see [Serialization](#5.1). For details on clustering configuration, see [Clustering](#4).

## Overview of Configuration System

Nano uses a functional options pattern where configuration is applied by passing option functions to the `nano.Listen()` or `nano.Init()` methods. Each option function modifies specific settings in the underlying configuration structure.

```mermaid
flowchart TD
    A["Application"] -->|"nano.Listen(...options)"| B["Configuration Applied"]
    B --> C["Server Started"]
    
    D["Option Functions"] -->|"Modify"| E["cluster.Options Structure"]
    E --> B
    
    subgraph "Option Categories"
        F["Network Options"]
        G["Node Options"]
        H["Cluster Options"]
        I["Message Options"]
        J["Security Options"]
        K["Debug Options"]
    end
    
    F --> D
    G --> D
    H --> D
    I --> D
    J --> D
    K --> D
```

Sources: [options.go:19-20]()

## Configuration Options

### Network Configuration

These options control how Nano listens for connections and communicates with clients and other nodes.

| Option | Description | Default |
|--------|-------------|---------|
| `WithAdvertiseAddr` | Sets the address for cluster communication | None |
| `WithClientAddr` | Sets the address for client connections | None |
| `WithIsWebsocket` | Enables/disables WebSocket for the node | false |
| `WithWSPath` | Sets the WebSocket endpoint path | "/" |
| `WithTSLConfig` | Sets TLS certificate and key for secure connections | None |
| `WithGrpcOptions` | Sets gRPC dial options for inter-node communication | `grpc.WithInsecure()` |

Example usage:

```go
nano.Listen(":3250", 
    nano.WithIsWebsocket(true),
    nano.WithWSPath("/ws"),
    nano.WithAdvertiseAddr("example.com:3251")
)
```

Sources: [options.go:34-43](), [options.go:48-52](), [options.go:137-141](), [options.go:103-107](), [options.go:144-149](), [options.go:61-66]()

### Node Configuration

These options define the role and identity of a node in the Nano system.

| Option | Description | Default |
|--------|-------------|---------|
| `WithMaster` | Designates this node as a master node | false |
| `WithLabel` | Sets a label for this node in the cluster | "" |
| `WithNodeId` | Sets node ID for session ID generation | process ID |
| `WithComponents` | Sets the component system container | None |

Example usage:

```go
nano.Listen(":3250",
    nano.WithMaster(),
    nano.WithLabel("game-server-1"),
    nano.WithComponents(components)
)
```

Sources: [options.go:54-59](), [options.go:130-134](), [options.go:166-170](), [options.go:68-73]()

### Cluster Configuration

These options control how nodes in a cluster communicate and coordinate with each other.

| Option | Description | Default |
|--------|-------------|---------|
| `WithHeartbeatInterval` | Sets interval for cluster heartbeats | 30 seconds |
| `WithCustomerRemoteServiceRoute` | Sets custom routing for remote services | None |
| `WithUnregisterCallback` | Sets callback for member unregistration | None |

Example usage:

```go
nano.Listen(":3250",
    nano.WithHeartbeatInterval(15 * time.Second),
    nano.WithUnregisterCallback(func(member cluster.Member) {
        log.Println("Member unregistered:", member.MemberInfo().ID)
    })
)
```

Sources: [options.go:75-80](), [options.go:28-32](), [options.go:173-177](), [internal/env/env.go:57-63]()

### Message Processing Configuration

These options control how messages are processed, encoded, and routed within the system.

```mermaid
graph TB
    subgraph "Message Configuration"
        A["Incoming Message"]
        B["Pipeline"]
        C["Serializer"]
        D["Dictionary"]
        E["Handler"]
        
        A -->|"Process"| B
        B -->|"Deserialize"| C
        C -->|"Route Compression"| D
        B -->|"Route to"| E
    end
    
    F["WithPipeline()"] -->|"Configure"| B
    G["WithSerializer()"] -->|"Configure"| C
    H["WithDictionary()"] -->|"Configure"| D
```

| Option | Description | Default |
|--------|-------------|---------|
| `WithPipeline` | Sets the message processing pipeline | Default pipeline |
| `WithSerializer` | Sets the serialization method | protobuf |
| `WithDictionary` | Sets route compression dictionary | None |

Sources: [options.go:21-25](), [options.go:122-127](), [options.go:97-101](), [internal/env/env.go:62]()

### Debug and Performance Configuration

These options control debugging, logging, and performance tuning.

| Option | Description | Default |
|--------|-------------|---------|
| `WithDebugMode` | Enables debug mode | false |
| `WithLogger` | Overrides the default logger | internal logger |
| `WithTimerPrecision` | Sets scheduler timer precision | 1 second |

Example usage:

```go
nano.Listen(":3250",
    nano.WithDebugMode(),
    nano.WithTimerPrecision(100 * time.Millisecond)
)
```

Sources: [options.go:89-94](), [options.go:152-156](), [options.go:112-119](), [internal/env/env.go:45]()

### Security Configuration

These options control connection security and validation.

| Option | Description | Default |
|--------|-------------|---------|
| `WithCheckOriginFunc` | Sets function to check WebSocket origin | Allow all |
| `WithHandshakeValidator` | Sets function to validate client handshakes | Accept all |

Example usage:

```go
nano.Listen(":3250",
    nano.WithCheckOriginFunc(func(r *http.Request) bool {
        return r.Header.Get("Origin") == "https://example.com"
    }),
    nano.WithHandshakeValidator(func(session *session.Session, data []byte) error {
        // Validate handshake data
        return nil
    })
)
```

Sources: [options.go:83-87](), [options.go:159-163](), [internal/env/env.go:60-61]()

## Configuration Structure and Flow

The following diagram illustrates how configuration options flow through the Nano system to configure different components:

```mermaid
classDiagram
    class "nano.Option" {
        <<function>>
        +Apply(*cluster.Options)
    }
    
    class "cluster.Options" {
        +ClientAddr string
        +AdvertiseAddr string
        +IsMaster bool
        +Components *component.Components
        +IsWebsocket bool
        +Label string
        +TSLCertificate string
        +TSLKey string
        +Pipeline pipeline.Pipeline
    }
    
    class "env" {
        +Debug bool
        +Heartbeat time.Duration
        +TimerPrecision time.Duration
        +Serializer serialize.Serializer
        +CheckOrigin func(*http.Request) bool
        +HandshakeValidator func(*session.Session, []byte) error
        +WSPath string
    }
    
    "nano.Option" --> "cluster.Options" : Modifies
    "nano.Option" --> "env" : Some options modify
    
    class "Application" {
        +Initialize()
        +Configure(options ...Option)
        +Start()
    }
    
    "Application" --> "nano.Option" : Uses
```

Sources: [options.go:19-20](), [internal/env/env.go:35-53]()

## Default Values

Nano provides sensible defaults for many configuration options:

| Option | Default Value | Source |
|--------|---------------|--------|
| Heartbeat interval | 30 seconds | [internal/env/env.go:58]() |
| Debug mode | false | [internal/env/env.go:59]() |
| WebSocket origin check | Allow all origins | [internal/env/env.go:60]() |
| Handshake validator | Accept all handshakes | [internal/env/env.go:61]() |
| Serializer | Protobuf | [internal/env/env.go:62]() |
| Timer precision | 1 second | [internal/env/env.go:45]() |

Sources: [internal/env/env.go:56-63]()

## Configuration Examples

### Basic WebSocket Server

```go
nano.Listen(":3250",
    nano.WithIsWebsocket(true),
    nano.WithDebugMode()
)
```

### Master Node in Cluster

```go
nano.Listen(":3250",
    nano.WithMaster(),
    nano.WithAdvertiseAddr("master.example.com:3250"),
    nano.WithHeartbeatInterval(15 * time.Second)
)
```

### Game Server Node with TLS

```go
nano.Listen(":3250",
    nano.WithTSLConfig("cert.pem", "key.pem"),
    nano.WithLabel("game-server"),
    nano.WithSerializer(json.NewSerializer()),
    nano.WithComponents(components)
)
```

## Best Practices

1. **Always configure the node type** - Use `WithMaster()` for master nodes to ensure proper cluster operation.

2. **Set appropriate heartbeat intervals** for your network environment - The default is 30 seconds, but you may need to adjust this for high-latency networks.

3. **Use TLS in production** - Configure TLS certificates using `WithTSLConfig()` for secure client communications.

4. **Choose appropriate serialization** - Protobuf (default) is efficient for bandwidth, but JSON might be easier for debugging.

5. **Set a custom node ID in distributed environments** - Use `WithNodeId()` to ensure unique session IDs across multiple nodes.

6. **Configure appropriate timer precision** - The default is 1 second, but you may need higher precision for certain applications.

---

