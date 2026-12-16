<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 3 Server Components · fetched 2026-11-19 -->

# Server Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/client/enclave_client.py](packages/syft/src/syft/client/enclave_client.py)
- [packages/syft/src/syft/client/gateway_client.py](packages/syft/src/syft/client/gateway_client.py)
- [packages/syft/src/syft/client/registry.py](packages/syft/src/syft/client/registry.py)
- [packages/syft/src/syft/client/search.py](packages/syft/src/syft/client/search.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/server/run.py](packages/syft/src/syft/server/run.py)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/network/association_request.py](packages/syft/src/syft/service/network/association_request.py)
- [packages/syft/src/syft/service/network/network_service.py](packages/syft/src/syft/service/network/network_service.py)
- [packages/syft/src/syft/service/network/rathole_config_builder.py](packages/syft/src/syft/service/network/rathole_config_builder.py)
- [packages/syft/src/syft/service/network/reverse_tunnel_service.py](packages/syft/src/syft/service/network/reverse_tunnel_service.py)
- [packages/syft/src/syft/service/network/routes.py](packages/syft/src/syft/service/network/routes.py)
- [packages/syft/src/syft/service/network/utils.py](packages/syft/src/syft/service/network/utils.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/util/util.py](packages/syft/src/syft/util/util.py)
- [packages/syft/tests/syft/client_test.py](packages/syft/tests/syft/client_test.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/project/project_test.py](packages/syft/tests/syft/project/project_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [tests/integration/local/__init__.py](tests/integration/local/__init__.py)
- [tests/integration/local/conftest.py](tests/integration/local/conftest.py)
- [tests/integration/local/enclave_local_test.py](tests/integration/local/enclave_local_test.py)
- [tests/integration/local/gateway_local_test.py](tests/integration/local/gateway_local_test.py)
- [tests/integration/local/syft_worker_deletion_test.py](tests/integration/local/syft_worker_deletion_test.py)
- [tests/integration/network/gateway_test.py](tests/integration/network/gateway_test.py)
- [tests/integration/orchestra/orchestra_test.py](tests/integration/orchestra/orchestra_test.py)

</details>



This page provides a comprehensive overview of the server infrastructure in PySyft, describing the different server types, their architectures, and how they interact with each other. For information about client-side components, see [System Components](#1.2).

## Core Server Architecture

PySyft implements a distributed architecture with three primary server types, each serving a specific purpose in the privacy-preserving machine learning ecosystem. Each server type is built on a common base class that provides shared functionality.

### Server Base Implementation

All server types extend the base `Server` class, which provides:

- Identity management (server keys, verification)
- Service registration and initialization
- Database and storage interfaces
- Network capabilities
- Queue management
- Worker pool orchestration

```mermaid
graph TD
    subgraph "Base Server Architecture"
        Server["Server"] --> id["UID"]
        Server --> name["Name"]
        Server --> signing_key["SyftSigningKey"]
        Server --> server_type["ServerType"]
        Server --> server_side_type["ServerSideType"]
        Server --> db["DBManager"]
        Server --> services["ServiceRegistry"]
        Server --> queue_manager["QueueManager"]
        Server --> blob_storage["BlobStorage"]
    end

    subgraph "Storage Layer"
        db --> SQLiteDBManager["SQLiteDBManager"]
        db --> PostgresDBManager["PostgresDBManager"]
        blob_storage --> OnDiskStorage["OnDiskBlobStorage"]
        blob_storage --> SeaweedFS["SeaweedFSBlobDeposit"]
    end

    subgraph "Services Layer"
        services --> NetworkService["NetworkService"]
        services --> ActionService["ActionService"]
        services --> UserService["UserService"]
        services --> RequestService["RequestService"]
        services --> DatasetService["DatasetService"]
        services --> JobService["JobService"]
        services --> Other["...Other Services"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:194-504](packages/syft/src/syft/server/server.py:194-504), [packages/syft/src/syft/service/network/network_service.py:139-839](packages/syft/src/syft/service/network/network_service.py:139-839)

### Server Initialization

When initializing a server, several key steps occur:

1. Server identity creation (UID, name, keys)
2. Database configuration (SQLite or PostgreSQL)
3. Services initialization
4. Blob storage setup
5. Queue system configuration
6. Worker pool initialization

The server's identity is tied to its signing key, which is used to authenticate with other servers and validate messages.

Sources: [packages/syft/src/syft/server/server.py:199-365](packages/syft/src/syft/server/server.py:199-365)

## Server Types

PySyft implements three distinct server types, each with specific roles in the privacy-preserving ecosystem:

```mermaid
graph LR
    subgraph "Server Types"
        DS["Datasite Server"]
        GW["Gateway Server"]
        EN["Enclave Server"]
    end

    DS -->|"Stores data<br>Executes code"| DS_Props["- Hosts datasets<br>- Enforces privacy policies<br>- Handles code execution<br>- Manages worker pools"]
    GW -->|"Routes traffic<br>Connects networks"| GW_Props["- Serves as connection point<br>- Maintains peer registry<br>- Proxies requests<br>- Facilitates discovery"]
    EN -->|"Secure execution<br>environment"| EN_Props["- Isolated computation<br>- Enhanced security<br>- Protected execution<br>- Specialized infrastructure"]
```

Sources: [packages/syft/src/syft/orchestra.py:188-192](packages/syft/src/syft/orchestra.py:188-192)

### Server Type Comparison

| Feature | Datasite | Gateway | Enclave |
|---------|----------|---------|---------|
| Primary Purpose | Data storage and computation | Network routing and discovery | Secure isolated execution |
| Hosts Data | ✓ | - | - |
| Executes Code | ✓ | - | ✓ |
| Routes Network Traffic | - | ✓ | - |
| Manages Peer Registry | ✓ | ✓ | ✓ |
| Enforces Privacy Policies | ✓ | - | ✓ |
| Specialized Worker Pools | ✓ | - | ✓ |

Sources: [packages/syft/src/syft/client/gateway_client.py:20-80](packages/syft/src/syft/client/gateway_client.py:20-80), [packages/syft/src/syft/client/enclave_client.py:29-170](packages/syft/src/syft/client/enclave_client.py:29-170), [packages/syft/src/syft/client/datasite_client.py:63-120](packages/syft/src/syft/client/datasite_client.py:63-120)

## Network Infrastructure

The network infrastructure enables communication between different server components.

### Server Peers and Routes

Servers connect to each other using peer relationships and server routes:

```mermaid
graph TD
    subgraph "Network Components"
        SP["ServerPeer"] -->|"contains"| SR["ServerRoutes"]
        SR -->|"types"| HTTP["HTTPServerRoute"]
        SR -->|"types"| Python["PythonServerRoute"]
        NW["NetworkService"] -->|"manages"| SP
    end
    
    subgraph "Route Properties"
        HTTP -->|"has"| Protocol["protocol: str"]
        HTTP -->|"has"| HostIP["host_or_ip: str"]
        HTTP -->|"has"| Port["port: int"]
        HTTP -->|"has"| Priority["priority: int"]
        Python -->|"has"| WorkerSettings["worker_settings: WorkerSettings"]
        Python -->|"has"| ServerPriority["priority: int"]
    end
```

Sources: [packages/syft/src/syft/service/network/routes.py:34-201](packages/syft/src/syft/service/network/routes.py:34-201)

### Network Service

The `NetworkService` handles peer relationships, route management, and health checking:

1. **Peer Management**: Add, update, and remove peers
2. **Route Management**: Add, update, and delete routes
3. **Health Checking**: Verify connectivity with peers
4. **Association Requests**: Handle peer association requests

```mermaid
sequenceDiagram
    participant DS as Datasite
    participant GW as Gateway
    
    DS->>GW: exchange_credentials_with(self_route, remote_route)
    GW->>DS: Check if DS is already a peer
    
    alt New Peer
        GW->>DS: add_peer(peer, challenge, route)
        DS->>GW: Create association request
        
        alt Auto Approval Enabled
            GW->>DS: Apply request immediately
        else Manual Approval
            GW->>Admin: Request approval
            Admin->>GW: Approve request
            GW->>DS: Complete association
        end
    end
    
    DS->>DS: Save GW as peer
    GW->>GW: Save DS as peer
```

Sources: [packages/syft/src/syft/service/network/network_service.py:147-215](packages/syft/src/syft/service/network/network_service.py:147-215), [packages/syft/src/syft/service/network/association_request.py:17-91](packages/syft/src/syft/service/network/association_request.py:17-91)

### Peer Health Checking

The network maintains awareness of peer status through regular health checks:

```mermaid
graph TD
    subgraph "Health Check System"
        PHC["PeerHealthCheckTask"] -->|"runs periodically"| CheckProcess["peer_route_heathcheck()"]
        CheckProcess -->|"for each peer"| GetClient["Create peer client"]
        GetClient -->|"if successful"| Ping["Ping peer"]
        Ping -->|"update"| Status["Update ping_status"]
        GetClient -->|"if failed"| Timeout["Mark as TIMEOUT"]
        Status -->|"store"| DB[(Database)]
    end
```

Sources: [packages/syft/src/syft/service/network/utils.py:21-138](packages/syft/src/syft/service/network/utils.py:21-138)

## Server Storage

PySyft servers use multiple storage mechanisms for different types of data.

### Document Store

The document store provides a structured storage system for SyftObjects:

```mermaid
graph TD
    subgraph "Document Store Architecture"
        DB["DBManager"] -->|"implements"| SQLite["SQLiteDBManager"]
        DB -->|"implements"| Postgres["PostgresDBManager"]
        DB -->|"creates"| Stash["ObjectStash<T>"]
        
        Stash -->|"specialized for"| UserStash["UserStash"]
        Stash -->|"specialized for"| DatasetStash["DatasetStash"]
        Stash -->|"specialized for"| NetworkStash["NetworkStash"]
        Stash -->|"specialized for"| RequestStash["RequestStash"]
        Stash -->|"specialized for"| JobStash["JobStash"]
        Stash -->|"specialized for"| OtherStashes["Other stashes..."]
    end
```

Sources: [packages/syft/src/syft/store/db/stash.py:101-840](packages/syft/src/syft/store/db/stash.py:101-840), [packages/syft/src/syft/server/server.py:814-834](packages/syft/src/syft/server/server.py:814-834)

### Object Stash

The `ObjectStash` class provides a generic persistence layer for SyftObjects with:

- CRUD operations with permission checking
- Filter and search capabilities
- Object validation
- Unique constraint enforcement
- Permission management

Sources: [packages/syft/src/syft/store/db/stash.py:101-350](packages/syft/src/syft/store/db/stash.py:101-350)

### Blob Storage

Servers also implement blob storage for binary data like large tensors or model files:

```mermaid
graph TD
    subgraph "Blob Storage Options"
        BS["BlobStorageConfig"] -->|"implements"| OD["OnDiskBlobStorageConfig"]
        BS -->|"implements"| SW["SeaweedFSConfig"]
        
        OD -->|"stores in"| FS["File System"]
        SW -->|"stores in"| SWF["SeaweedFS Cluster"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:439-475](packages/syft/src/syft/server/server.py:439-475)

## Server Deployment Models

PySyft servers can be deployed in different ways:

```mermaid
graph TD
    subgraph "Deployment Options"
        DO["Orchestra.launch()"] -->|"deploy_to=python"| Python["Python Process"]
        DO -->|"deploy_to=remote"| Remote["Remote Server"]
        
        Python -->|"mode"| Embedded["In-memory Server"]
        Python -->|"mode"| FastAPI["Uvicorn/FastAPI Server"]
        
        Remote -->|"connection"| HTTP["HTTP Connection"]
    end
```

Sources: [packages/syft/src/syft/orchestra.py:164-381](packages/syft/src/syft/orchestra.py:164-381), [packages/syft/src/syft/server/uvicorn.py:76-298](packages/syft/src/syft/server/uvicorn.py:76-298)

### Server Configuration

Servers can be configured with numerous options:

- Database type and connection settings
- Blob storage configuration
- Worker pool settings
- Queue system configuration
- Network settings
- Authentication options

```mermaid
graph LR
    subgraph "Server Configuration"
        Init["Server.__init__()"] -->|"configures"| DB["Database (SQLite/Postgres)"]
        Init -->|"configures"| BS["Blob Storage"]
        Init -->|"configures"| QM["Queue Manager"]
        Init -->|"configures"| WP["Worker Pools"]
        Init -->|"configures"| NS["Network Services"]
        Init -->|"configures"| Auth["Authentication"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:199-347](packages/syft/src/syft/server/server.py:199-347)

## Network Registry

PySyft maintains a registry of available networks for discovery:

```mermaid
graph TD
    subgraph "Network Discovery"
        NR["NetworkRegistry"] -->|"discovers"| Gateways["Available Gateways"]
        NR -->|"checks"| Online["Online Status"]
        NR -->|"provides"| Clients["Gateway Clients"]
        
        OnlineNetworks["online_networks"] -->|"filters"| AllNetworks["all_networks"]
    end
```

Sources: [packages/syft/src/syft/client/registry.py:41-188](packages/syft/src/syft/client/registry.py:41-188)

## Queue System

Servers use a message queue system for asynchronous job processing:

```mermaid
graph TD
    subgraph "Queue Architecture"
        QM["QueueManager"] -->|"manages"| QP["QueueProducer"]
        QM -->|"manages"| QC["QueueConsumer"]
        
        QP -->|"sends jobs to"| Queue["ZMQ Queue"]
        Queue -->|"processed by"| QC
        
        QC -->|"handles"| MessageHandler["MessageHandler"]
        MessageHandler -->|"processes"| APICall["API Calls"]
    end
```

Sources: [packages/syft/src/syft/server/server.py:502-622](packages/syft/src/syft/server/server.py:502-622)

## Worker Settings

Worker settings define the configuration for workers in the pool:

```mermaid
graph TD
    subgraph "Worker Configuration"
        WS["WorkerSettings"] -->|"contains"| ID["id: UID"]
        WS -->|"contains"| Name["name: str"]
        WS -->|"contains"| Type["server_type: ServerType"]
        WS -->|"contains"| SideType["server_side_type: ServerSideType"]
        WS -->|"contains"| Key["signing_key: SyftSigningKey"]
        WS -->|"contains"| Config["db_config: DBConfig"]
    end
```

Sources: [packages/syft/src/syft/server/worker_settings.py:10-35](packages/syft/src/syft/server/worker_settings.py:10-35)

## Conclusion

The server components in PySyft form a robust, distributed architecture for privacy-preserving machine learning. The system is designed with flexibility in mind, supporting various deployment options, storage backends, and network configurations. The modular design allows for extensibility and customization to meet specific use case requirements.

For more detailed information about specific server types, please see:
- [Datasite Server](#3.1)
- [Gateway Server](#3.2)
- [Worker Pool System](#3.3)

---

