<!-- source: DeepWiki mcp.deepwiki.com · repo Kong/kong · page 7 Clustering and Hybrid Mode · fetched 2026-11-16 -->

# Clustering and Hybrid Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [kong/clustering/control_plane.lua](kong/clustering/control_plane.lua)
- [kong/clustering/data_plane.lua](kong/clustering/data_plane.lua)
- [kong/clustering/init.lua](kong/clustering/init.lua)
- [kong/clustering/rpc/concentrator.lua](kong/clustering/rpc/concentrator.lua)
- [kong/clustering/rpc/future.lua](kong/clustering/rpc/future.lua)
- [kong/clustering/rpc/json_rpc_v2.lua](kong/clustering/rpc/json_rpc_v2.lua)
- [kong/clustering/rpc/manager.lua](kong/clustering/rpc/manager.lua)
- [kong/clustering/rpc/socket.lua](kong/clustering/rpc/socket.lua)
- [kong/clustering/services/sync/init.lua](kong/clustering/services/sync/init.lua)
- [kong/clustering/utils.lua](kong/clustering/utils.lua)
- [spec/02-integration/07-sdk/03-cluster_spec.lua](spec/02-integration/07-sdk/03-cluster_spec.lua)
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua](spec/02-integration/09-hybrid_mode/01-sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua](spec/02-integration/09-hybrid_mode/02-start_stop_spec.lua)
- [spec/02-integration/09-hybrid_mode/03-pki_spec.lua](spec/02-integration/09-hybrid_mode/03-pki_spec.lua)
- [spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua](spec/02-integration/09-hybrid_mode/04-cp_cluster_sync_spec.lua)
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua](spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua)
- [spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua](spec/02-integration/09-hybrid_mode/08-lazy_export_spec.lua)
- [spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua](spec/02-integration/09-hybrid_mode/10-forward-proxy_spec.lua)
- [spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua](spec/02-integration/09-hybrid_mode/13-deprecations_spec.lua)
- [spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua](spec/02-integration/09-hybrid_mode/14-dp_privileged_agent_spec.lua)
- [spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua](spec/03-plugins/09-key-auth/04-hybrid_mode_spec.lua)
- [spec/03-plugins/11-correlation-id/02-schema_spec.lua](spec/03-plugins/11-correlation-id/02-schema_spec.lua)

</details>



Kong's clustering architecture enables distributed deployment through a hybrid mode that separates control plane and data plane responsibilities. This architecture allows for scalable, resilient API gateway deployments where configuration management is centralized while traffic processing is distributed.

## 1. Control Plane and Data Plane Architecture

Kong's hybrid mode separates functionality into Control Plane (CP) and Data Plane (DP) nodes, each with distinct responsibilities and initialization processes.

### Kong Clustering Architecture

```mermaid
graph TD
    subgraph "Control Plane Cluster"
        CP1["control_plane.lua"]
        CP2["control_plane.lua"]
        AdminAPI["Admin API"]
        CPDB[("Database<br>PostgreSQL/Cassandra")]
        
        CPWebSocket["handle_cp_websocket()"]
        CPExport["export_deflated_reconfigure_payload()"]
        CPPush["push_config()"]
    end
    
    subgraph "Data Plane Cluster"
        DP1["data_plane.lua"]
        DP2["data_plane.lua"]
        DP3["data_plane.lua"]
        
        DPCommunicate["communicate()"]
        DPConnect["clustering_utils.connect_cp()"]
        DPLMDB[("LMDB<br>declarative_config")]
    end
    
    subgraph "Sync Communication"
        WSConnection["WebSocket Connection<br>/v1/outlet"]
        BasicInfo["basic_info message"]
        ReconfigureMsg["reconfigure message"]
        PingPong["ping/pong frames"]
    end
    
    AdminAPI --> CPDB
    CP1 --> CPWebSocket
    CP1 --> CPExport
    CP1 --> CPPush
    
    DP1 --> DPCommunicate
    DP1 --> DPConnect
    DPCommunicate --> DPLMDB
    
    CPWebSocket <--> WSConnection
    DPConnect <--> WSConnection
    
    WSConnection --> BasicInfo
    WSConnection --> ReconfigureMsg
    WSConnection --> PingPong
```

### Control Plane Components

The Control Plane implements the following core components:

- **Admin API**: Configuration management interface.
- **Database Storage**: PostgreSQL or Cassandra for persistent configuration.
- **`control_plane.lua`**: Main CP logic with `handle_cp_websocket()` [kong/clustering/control_plane.lua:191-201]() for DP connections.
- **Configuration Export**: `export_deflated_reconfigure_payload()` [kong/clustering/control_plane.lua:113-163]() for config distribution.
- **Push Service**: `push_config()` [kong/clustering/control_plane.lua:166-184]() broadcasts changes to connected DPs.

### Data Plane Components

Data Planes operate independently with these key components:

- **`data_plane.lua`**: Main DP logic with `communicate()` [kong/clustering/data_plane.lua:200-221]() for CP connection.
- **LMDB Storage**: Local `declarative_config` database for configuration caching [kong/clustering/data_plane.lua:59-63]().
- **Connection Management**: `clustering_utils.connect_cp()` [kong/clustering/utils.lua:69-114]() handles WebSocket connections.
- **Proxy Engine**: Serves API traffic using locally cached configuration.

### Initialization Flow

```mermaid
sequenceDiagram
    participant Init as "clustering/init.lua"
    participant CP as "control_plane.lua" 
    participant DP as "data_plane.lua"
    participant Utils as "clustering/utils.lua"
    
    Init->>Init: "new(conf)"
    Init->>Init: "get_cluster_cert(conf)"
    Init->>Init: "get_cluster_cert_key(conf)"
    
    alt "role == control_plane"
        Init->>CP: "init_cp_worker(basic_info)"
        CP->>CP: "new(clustering)"
        CP->>CP: "init_worker(basic_info)"
    else "role == data_plane"
        Init->>DP: "init_dp_worker(basic_info)"
        DP->>DP: "new(clustering)"
        DP->>Utils: "is_dp_worker_process()"
        DP->>DP: "init_worker(basic_info)"
    end
```

Sources:
- [kong/clustering/init.lua:33-45]()
- [kong/clustering/init.lua:76-92]()
- [kong/clustering/control_plane.lua:96-110]()
- [kong/clustering/data_plane.lua:46-74]()
- [kong/clustering/utils.lua:163-171]()

## 2. Configuration Synchronization

Kong supports two synchronization mechanisms between Control Plane and Data Plane. For details, see [Configuration Synchronization](#7.2).

1. **Sync v1**: WebSocket-based configuration synchronization (traditional).
2. **Sync v2**: RPC-based synchronization with delta updates (advanced).

### WebSocket Communication Protocol

Data Planes establish WebSocket connections to Control Planes using specific message types and flow patterns.

#### WebSocket Connection Flow

```mermaid
sequenceDiagram
    participant DP as "data_plane.lua"
    participant Utils as "clustering_utils"
    participant CP as "control_plane.lua"
    participant DB as "clustering_data_planes"
    
    DP->>Utils: "connect_cp(self, '/v1/outlet')"
    Utils->>CP: "WebSocket connection"
    
    DP->>CP: "basic_info message"
    Note over DP,CP: Contains plugins_list, process_conf, filters, labels
    
    CP->>CP: "check_version_compatibility()"
    CP->>CP: "check_configuration_compatibility()"
    CP->>DB: "upsert() DP status"
    
    CP->>DP: "deflated_reconfigure_payload"
    
    par "Health Check Loop"
        loop "Every PING_INTERVAL (30s)"
            DP->>CP: "send_ping(hash)"
            CP->>DP: "send_pong()"
            CP->>DB: "update() last_seen"
        end
    and "Configuration Updates"
        CP->>DP: "send_binary(deflated_payload)"
        DP->>DP: "config_helper.update()"
        DP->>CP: "send_ping(new_hash)"
    end
```

### Sync Version Negotiation

The system determines which sync version to use based on capabilities during worker initialization [kong/clustering/data_plane.lua:109-137]().

```mermaid
flowchart TD
    DPStart["DP Worker Init"] --> CheckRPC{"kong.sync available?"}
    
    CheckRPC -->|No| StartV1["Start communicate()"]
    CheckRPC -->|Yes| WaitCaps["Wait for capabilities"]
    
    WaitCaps --> CheckCaps{"CP supports kong.sync.v2?"}
    CheckCaps -->|Yes| UseV2["run_communicate = false<br>Use RPC Sync v2"]
    CheckCaps -->|No| UseV1["run_communicate = true<br>Start communicate()"]
    
    UseV1 --> StartV1
    StartV1 --> WebSocketSync["WebSocket Sync v1"]
    UseV2 --> RPCSync["RPC Sync v2"]
```

Sources:
- [kong/clustering/data_plane.lua:85-137]()
- [kong/clustering/data_plane.lua:200-255]()
- [kong/clustering/control_plane.lua:191-236]()
- [kong/clustering/utils.lua:69-114]()

## 3. RPC Communication System

Kong implements an advanced RPC (Remote Procedure Call) system for Sync v2, enabling efficient bidirectional communication and delta-based configuration updates. For details, see [RPC Communication System](#7.3).

### RPC Sync v2 Architecture

```mermaid
graph TD
    subgraph "Control Plane RPC"
        SyncInit["services/sync/init.lua"]
        SyncRPC["services/sync/rpc.lua"]
        SyncStrategy["strategies/postgres.lua"]
        SyncHooks["sync/hooks.lua"]
    end
    
    subgraph "RPC Framework"
        RPCManager["rpc/manager.lua"]
        RPCSocket["rpc/socket.lua"]
        JSONRPCv2["rpc/json_rpc_v2.lua"]
    end
    
    subgraph "Data Plane RPC"
        DPSync["DP sync/rpc.lua"]
        LMDB["LMDB Operations"]
    end
    
    SyncInit --> SyncRPC
    SyncRPC --> SyncStrategy
    SyncInit --> SyncHooks
    
    SyncRPC --> RPCManager
    RPCManager --> RPCSocket
    RPCSocket --> JSONRPCv2
    
    RPCManager <--> DPSync
    DPSync --> LMDB
```

### Configuration Hash Management

The system maintains configuration integrity through hash validation [kong/clustering/data_plane.lua:140-163]().

| Component | Hash Usage |
|-----------|------------|
| `DECLARATIVE_EMPTY_CONFIG_HASH` | Default hash for empty configuration [kong/constants.lua]() |
| `declarative.get_current_hash()` | Returns current DP configuration hash [kong/db/declarative/init.lua]() |
| `calculate_config_hash()` | Computes hash from configuration table [kong/clustering/config_helper.lua]() |
| `send_ping(hash)` | DP reports current hash to CP [kong/clustering/data_plane.lua:149]() |

Sources:
- [kong/clustering/services/sync/init.lua:14-38]()
- [kong/clustering/rpc/manager.lua:63-86]()
- [kong/clustering/rpc/socket.lua:46-57]()
- [kong/clustering/data_plane.lua:140-163]()

## 4. Data Plane Status Tracking

Kong maintains comprehensive tracking of Data Plane status and connectivity through the `clustering_data_planes` entity. For architecture details, see [Control Plane and Data Plane Architecture](#7.1).

### Status API Endpoints

Kong provides Admin API endpoints for monitoring Data Plane status [spec/02-integration/09-hybrid_mode/01-sync_spec.lua:66-88]().

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/clustering/data-planes` | GET | List all connected Data Planes with full status. |
| `/clustering/status` | GET | Legacy endpoint (deprecated) for DP status. |

### Compatibility Checking

The Control Plane performs multiple compatibility checks when Data Planes connect via `compat.lua` [kong/clustering/control_plane.lua:187-188]().

```mermaid
flowchart TD
    DPConnect["DP Connection"] --> VersionCheck["check_version_compatibility()"]
    
    VersionCheck --> MajorCheck{"Major version compatible?"}
    MajorCheck -->|No| RejectKong["KONG_VERSION_INCOMPATIBLE"]
    MajorCheck -->|Yes| MinorCheck{"Minor version compatible?"}
    
    MinorCheck -->|No| RejectKong
    MinorCheck -->|Yes| PluginCheck["check_configuration_compatibility()"]
    
    PluginCheck --> PluginSetCheck{"Plugin sets compatible?"}
    PluginSetCheck -->|No| RejectPluginSet["PLUGIN_SET_INCOMPATIBLE"]
    PluginSetCheck -->|Yes| PluginVersionCheck{"Plugin versions compatible?"}
    
    PluginVersionCheck -->|No| RejectPluginVersion["PLUGIN_VERSION_INCOMPATIBLE"]
    PluginVersionCheck -->|Yes| AcceptNormal["NORMAL"]
```

Sources:
- [kong/clustering/control_plane.lua:187-188]()
- [kong/clustering/control_plane.lua:244-278]()
- [spec/02-integration/09-hybrid_mode/01-sync_spec.lua:58-98]()

## 5. Connection Management and Security

Kong implements comprehensive connection management and security features for hybrid mode deployments, including mutual TLS and OCSP revocation checks.

### TLS and Certificate Management

| Feature | Description |
|---------|-------------|
| **mTLS** | DP must present a certificate validated by CP [kong/clustering/init.lua:57-62](). |
| **PKI Mode** | Support for standard CA-signed certificates [spec/02-integration/09-hybrid_mode/03-pki_spec.lua:28-30](). |
| **OCSP** | Revocation checking for DP certificates [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua:38](). |

### Connection Health Monitoring

Kong maintains connection health through ping/pong mechanisms and timeout detection.

| Component | Timeout | Purpose |
|-----------|---------|---------|
| `PING_INTERVAL` | 30 seconds | DP ping frequency [kong/constants.lua](). |
| `PING_WAIT` | 45 seconds | CP pong timeout [kong/clustering/data_plane.lua:34](). |
| `CLUSTERING_TIMEOUT` | 5 seconds | WebSocket operation timeout [kong/constants.lua](). |

Sources:
- [kong/clustering/init.lua:57-62]()
- [kong/clustering/utils.lua:63-66]()
- [kong/clustering/data_plane.lua:33-34]()
- [spec/02-integration/09-hybrid_mode/05-ocsp_spec.lua:34-48]()

## 6. Error Handling and Fault Tolerance

Kong's clustering system implements comprehensive error handling and fault tolerance mechanisms to ensure system reliability.

### Connection Recovery Mechanisms

If a connection is broken, the Data Plane enters a reconnection loop with a random delay [kong/clustering/data_plane.lua:209-219]().

```mermaid
flowchart TD
    ConnectionLoss["Connection Lost"] --> SetDisconnected["set_control_plane_connected(false)"]
    SetDisconnected --> ReconnectDelay["Random delay 5-10 seconds"]
    ReconnectDelay --> ReconnectAttempt["Retry communicate()"]
```

### Error Reporting System

Data Planes can report configuration errors back to Control Planes via `send_error()` [kong/clustering/data_plane.lua:169-197]().

Sources:
- [kong/clustering/data_plane.lua:77-82]()
- [kong/clustering/data_plane.lua:169-197]()
- [kong/clustering/data_plane.lua:209-221]()

---

