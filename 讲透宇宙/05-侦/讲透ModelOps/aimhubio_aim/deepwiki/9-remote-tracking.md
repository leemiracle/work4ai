<!-- source: DeepWiki mcp.deepwiki.com · repo aimhubio/aim · page 9 Remote Tracking · fetched 2026-11-28 -->

# Remote Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [aim/cli/cli.py](aim/cli/cli.py)
- [aim/cli/configs.py](aim/cli/configs.py)
- [aim/cli/init/commands.py](aim/cli/init/commands.py)
- [aim/cli/server/commands.py](aim/cli/server/commands.py)
- [aim/ext/transport/client.py](aim/ext/transport/client.py)
- [aim/ext/transport/config.py](aim/ext/transport/config.py)
- [aim/ext/transport/handlers.py](aim/ext/transport/handlers.py)
- [aim/ext/transport/heartbeat.py](aim/ext/transport/heartbeat.py)
- [aim/ext/transport/message_utils.py](aim/ext/transport/message_utils.py)
- [aim/ext/transport/router.py](aim/ext/transport/router.py)
- [aim/ext/transport/server.py](aim/ext/transport/server.py)
- [aim/ext/transport/tracking.py](aim/ext/transport/tracking.py)
- [aim/ext/transport/utils.py](aim/ext/transport/utils.py)
- [aim/sdk/remote_repo_proxy.py](aim/sdk/remote_repo_proxy.py)
- [aim/storage/containertreeview.py](aim/storage/containertreeview.py)
- [aim/storage/structured/proxy.py](aim/storage/structured/proxy.py)
- [aim/storage/treearrayview.py](aim/storage/treearrayview.py)
- [aim/storage/treeviewproxy.py](aim/storage/treeviewproxy.py)
- [docs/source/understanding/overview.md](docs/source/understanding/overview.md)
- [docs/source/using/remote_tracking.md](docs/source/using/remote_tracking.md)

</details>



Remote Tracking in Aim provides a robust client-server architecture that enables experiment tracking across distributed environments. This feature allows multiple ML training processes running on different machines to log metrics and artifacts to a centralized Aim repository.

This document describes the architecture, setup, and implementation details of Aim's remote tracking capabilities. For information about the local tracking functionality or storage system, see [Architecture](#2) and [Storage System](#2.2).

## 1. Remote Tracking Architecture

Aim's remote tracking system is built on a client-server architecture that facilitates real-time tracking of ML experiments across distributed environments. The system consists of two main components: a tracking server that maintains a centralized Aim repository, and client libraries that send tracking data from training processes.

### Remote Tracking System Overview

```mermaid
flowchart TB
    subgraph "Client Environment"
        RunObj["Run(repo='aim://server:port')"]
        ClientSDK["Client SDK"]
        HBS["HeartbeatSender"]
    end

    subgraph "Server Environment"
        AimServer["Aim Tracking Server"]
        HBW["HeartbeatWatcher"]
        ResourcePool["Resource Pool"]
        AimRepo["Aim Repository"]
    end

    RunObj -- "track() calls" --> ClientSDK
    ClientSDK -- "HTTP/WebSocket" --> AimServer
    HBS -- "Heartbeat" --> AimServer
    HBS -- "Monitors Connection" --> ClientSDK
    
    AimServer -- "Stores Data" --> AimRepo
    HBW -- "Monitors Clients" --> ResourcePool
    ResourcePool -- "Manages Resources" --> AimServer
```

Sources: 
- [aim/ext/transport/client.py:36-325]()
- [aim/ext/transport/server.py:1-70]()
- [aim/ext/transport/heartbeat.py:1-167]()
- [docs/source/using/remote_tracking.md:1-237]()

### Client-Server Communication Flow

```mermaid
sequenceDiagram
    participant Client as "Client (Run)"
    participant ClientTrans as "Client Transport Layer"
    participant Server as "Server Transport Layer"
    participant Resources as "ResourceTypeRegistry"
    participant Repo as "Aim Repository"
    
    Client->>ClientTrans: Initialize with "aim://server:port"
    ClientTrans->>Server: Connect
    
    activate ClientTrans
    ClientTrans->>ClientTrans: Start HeartbeatSender
    deactivate ClientTrans
    
    Client->>ClientTrans: run_instruction(resource, method, args)
    ClientTrans->>Server: HTTP/WS Request
    Server->>Resources: Get/Create Resource
    Resources->>Repo: Access Repository Data
    Repo-->>Resources: Return Data
    Resources-->>Server: Return Resource
    Server-->>ClientTrans: Response
    ClientTrans-->>Client: Return Result
    
    loop Every 10 seconds
        ClientTrans->>Server: Heartbeat
        Server->>Server: Update Heartbeat Timestamp
    end
    
    Note over Server,Resources: Server cleans up resources if client doesn't send heartbeat
```

Sources:
- [aim/ext/transport/client.py:142-149]()
- [aim/ext/transport/heartbeat.py:14-116]()
- [aim/ext/transport/heartbeat.py:118-167]()
- [aim/ext/transport/tracking.py:62-209]()

## 2. Implementation Details

### 2.1 Client Implementation

The client-side remote tracking implementation handles communication with the server, resource management, and data transmission. It provides a transparent interface that makes remote tracking feel like local tracking to the user.

```mermaid
classDiagram
    class Client {
        +String _id
        +String _remote_path
        +WeakValueDictionary _resource_pool
        +RequestQueue _queue
        +HeartbeatSender _heartbeat_sender
        +connect()
        +run_instruction()
        +get_resource_handler()
        +release_resource()
    }
    
    class HeartbeatSender {
        +Client _remote_client
        +Float _heartbeat_send_interval
        +start()
        +stop()
        +_send_heartbeat()
        +_check_network_state()
    }
    
    class RequestQueue {
        +String name
        +Int max_queue_memory
        +register_task()
        +wait_for_finish()
    }
    
    Client "1" -- "1" HeartbeatSender : has
    Client "1" -- "1" RequestQueue : has
```

Sources:
- [aim/ext/transport/client.py:36-325]()
- [aim/ext/transport/heartbeat.py:14-116]()
- [aim/ext/transport/request_queue.py]() (referenced in client.py)

The `Client` class is responsible for:

1. Establishing and maintaining connections with the server
2. Managing resources through the `_resource_pool`
3. Executing instructions on remote resources
4. Sending heartbeats to indicate activity
5. Handling reconnection when network issues occur

Key methods include:

- `connect()`: Establishes initial connection to the server
- `run_instruction()`: Executes methods on remote resources
- `get_resource_handler()`: Creates or retrieves resource handles
- `release_resource()`: Cleans up resources when no longer needed

The client uses HTTP for metadata and read operations and WebSockets for write operations, providing efficient data transfer for different types of operations.

### 2.2 Server Implementation

The server-side implementation processes incoming requests, manages resources, and handles data storage in the Aim repository.

```mermaid
classDiagram
    class FastAPI {
        +include_router()
        +mount()
    }
    
    class ClientRouter {
        +Dict client_heartbeat_pool
        +List clients
        +get_version()
        +heartbeat()
        +connect()
        +disconnect()
    }
    
    class TrackingRouter {
        +Dict resource_pool
        +ResourceTypeRegistry registry
        +get_resource()
        +release_resource()
        +run_instruction()
        +run_write_instructions()
    }
    
    class ResourceTypeRegistry {
        +Dict _registry
        +register()
    }
    
    class HeartbeatWatcher {
        +Dict _heartbeat_pool
        +Float _client_keep_alive_time
        +start()
        +stop()
        +_release_client_resources()
    }
    
    FastAPI "1" -- "1" ClientRouter : includes
    FastAPI "1" -- "1" TrackingRouter : includes
    TrackingRouter "1" -- "1" ResourceTypeRegistry : uses
    ClientRouter "1" -- "1" HeartbeatWatcher : monitors
```

Sources:
- [aim/ext/transport/server.py:1-70]()
- [aim/ext/transport/router.py:1-49]()
- [aim/ext/transport/tracking.py:1-246]()
- [aim/ext/transport/heartbeat.py:118-167]()

The server consists of:

1. **ClientRouter**: Handles client connection management and heartbeats
2. **TrackingRouter**: Processes resource creation and method execution
3. **ResourceTypeRegistry**: Maps resource types to their implementation
4. **HeartbeatWatcher**: Monitors client activity and cleans up inactive clients

### 2.3 Message Protocol

Communication between client and server uses a binary protocol for efficient data transfer. The protocol handles serialization and deserialization of complex data structures.

Key message utilities:

- `encode_tree()`: Converts Python objects to a binary representation
- `decode_tree()`: Converts binary data back to Python objects
- `pack_args()` and `unpack_args()`: Package and unpackage method arguments
- `pack_stream()` and `unpack_stream()`: Handle streaming data

Sources:
- [aim/ext/transport/message_utils.py:1-86]()

## 3. Setting Up Remote Tracking

### 3.1 Server-Side Setup

Setting up the Aim remote tracking server involves initializing a repository and starting the server:

1. **Initialize an Aim repository** (optional if an existing repository is used):
   ```bash
   aim init
   ```

2. **Start the tracking server**:
   ```bash
   aim server --repo /path/to/repo
   ```

Key server command options:

| Option | Description | Default |
|--------|-------------|---------|
| `--host` | Host address to bind server | `0.0.0.0` |
| `--port` | Port number to listen on | `53800` |
| `--repo` | Path to Aim repository | Current directory |
| `--ssl-keyfile` | Path to SSL key file for secure mode | None |
| `--ssl-certfile` | Path to SSL certificate file | None |
| `--base-path` | Base URL path for server | Empty string |

Sources:
- [aim/cli/server/commands.py:1-100]()
- [aim/cli/configs.py:1-8]()
- [docs/source/using/remote_tracking.md:16-41]()

### 3.2 Client-Side Usage

Using remote tracking in client code is almost identical to local tracking, with the only difference being the repository URL:

```python
from aim import Run

# Connect to remote tracking server
run = Run(repo='aim://hostname:53800')

# Track metrics and parameters as usual
run['params'] = {
    'learning_rate': 0.001,
    'batch_size': 32,
}

# Track metrics
for epoch in range(10):
    run.track(loss_value, name='loss', epoch=epoch)
    run.track(accuracy_value, name='accuracy', epoch=epoch)
```

Sources:
- [docs/source/using/remote_tracking.md:48-187]()

## 4. Security Features

Aim's remote tracking system supports secure connections via SSL:

### 4.1 SSL Configuration

To enable secure communication:

1. **Server-side**: Provide SSL certificate and key files
   ```bash
   aim server --ssl-keyfile server.key --ssl-certfile server.crt
   ```

2. **Client-side**: For self-signed certificates, set environment variable
   ```bash
   export __AIM_CLIENT_SSL_CERTIFICATES_FILE__=/path/to/certificate.pem
   ```

The client will automatically detect if the server supports secure connection and switch protocols from `http://` and `ws://` to `https://` and `wss://` accordingly.

Sources:
- [aim/ext/transport/client.py:45-93]()
- [aim/ext/transport/config.py:1-10]()
- [docs/source/using/remote_tracking.md:205-232]()

## 5. Reliability Features

### 5.1 Heartbeat Mechanism

Aim implements a heartbeat mechanism to maintain connections and detect disconnections:

1. **HeartbeatSender** (client-side): Sends periodic heartbeats to server
   - Default interval: 10 seconds
   - Monitors network stability
   - Issues warnings on unstable or absent connection

2. **HeartbeatWatcher** (server-side): Monitors client activity
   - Default client timeout: 5 minutes
   - Cleans up resources for inactive clients
   - Prevents resource leaks

Sources:
- [aim/ext/transport/heartbeat.py:14-116]() (HeartbeatSender)
- [aim/ext/transport/heartbeat.py:118-167]() (HeartbeatWatcher)

### 5.2 Reconnection Handling

The client implements reconnection logic to handle temporary network disruptions:

- Client detects server disconnection via failed heartbeats
- `reconnect()` method re-establishes connection
- Resources are reinitialized using stored resource handlers
- Ensures training runs continue tracking even after brief disconnections

Sources:
- [aim/ext/transport/client.py:164-174]()

## 6. Resource Management

The remote tracking system uses a resource management system to handle objects across the client-server boundary.

```mermaid
flowchart TD
    subgraph "Client Side"
        RC["Run Client"]
        RPP["RemoteRepoProxy"]
        SRP["StructuredRunProxy"]
        RRL["Remote Resource List"]
    end
    
    subgraph "Server Side"
        RR["ResourceTypeRegistry"]
        TP["TrackingRouter"]
        RP["resource_pool"]
        RSG["Resource Getters"]
        
        RR --> RSG
        RSG --> |"get_tree()"| TR["TreeView Resource"]
        RSG --> |"get_repo()"| RE["Repo Resource"]
        RSG --> |"get_structured_run()"| SR["StructuredRun Resource"]
        RSG --> |"get_lock()"| LK["Lock Resource"]
        RSG --> |"get_run_heartbeat()"| RH["RunHeartbeat Resource"]
        RSG --> |"get_file_manager()"| FM["FileManager Resource"]
        
        TP --> RP
    end
    
    RC --> RPP
    RC --> SRP
    RC --> RRL
    
    RPP --> |"get_resource_handler()"| TP
    SRP --> |"get_resource_handler()"| TP
    
    TP --> |"Creates Resource"| RR
```

Sources:
- [aim/ext/transport/handlers.py:1-117]()
- [aim/ext/transport/tracking.py:32-101]()
- [aim/sdk/remote_repo_proxy.py:1-53]()
- [aim/storage/structured/proxy.py:1-89]()

Key aspects:

1. **Resource Handlers**: Unique identifiers for server-side resources
2. **Resource Pool**: Maintains mapping between handlers and actual resources
3. **Resource Types**: Different types of resources (Repo, Run, Lock, etc.)
4. **Proxy Objects**: Client-side proxies that represent server-side resources

The resource management system ensures proper cleanup of resources through:
- Client-side tracking of resource references
- Server-side monitoring of client activity
- Automatic cleanup of resources when clients disconnect

## 7. Version Compatibility

The system includes version compatibility checks to ensure client and server versions are compatible:

- Client checks server version during connection
- Error is raised if the server version is newer than the client
- Warning is displayed for other version mismatches
- Prevents compatibility issues between different Aim versions

Sources:
- [aim/ext/transport/client.py:105-141]()

## 8. CLI Integration

Aim's CLI provides commands for managing the remote tracking server:

```
aim server [OPTIONS]
```

The server command is integrated into the main Aim CLI, making it easy to start and configure the remote tracking server alongside other Aim functionality.

Sources:
- [aim/cli/cli.py:1-39]()
- [aim/cli/server/commands.py:1-100]()

## 9. Conclusion

Aim's Remote Tracking system provides a robust solution for tracking ML experiments in distributed environments. With minimal code changes, users can transition from local to remote tracking, enabling centralized experiment monitoring and comparison.

The architecture balances ease of use, performance, and reliability, with features like automatic reconnection and secure communications ensuring a stable and secure tracking experience.

---

