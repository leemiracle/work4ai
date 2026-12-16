<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/grid/backend/grid/core/server.py](packages/grid/backend/grid/core/server.py)
- [packages/grid/helm/examples/dev/base.yaml](packages/grid/helm/examples/dev/base.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-headless-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-secret.yaml](packages/grid/helm/syft/templates/postgres/postgres-secret.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-service.yaml](packages/grid/helm/syft/templates/postgres/postgres-service.yaml)
- [packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml](packages/grid/helm/syft/templates/postgres/postgres-statefuleset.yaml)
- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/client/__init__.py](packages/syft/src/syft/client/__init__.py)
- [packages/syft/src/syft/client/api.py](packages/syft/src/syft/client/api.py)
- [packages/syft/src/syft/client/client.py](packages/syft/src/syft/client/client.py)
- [packages/syft/src/syft/client/datasite_client.py](packages/syft/src/syft/client/datasite_client.py)
- [packages/syft/src/syft/orchestra.py](packages/syft/src/syft/orchestra.py)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/protocol/protocol_version.json](packages/syft/src/syft/protocol/protocol_version.json)
- [packages/syft/src/syft/server/server.py](packages/syft/src/syft/server/server.py)
- [packages/syft/src/syft/server/service_registry.py](packages/syft/src/syft/server/service_registry.py)
- [packages/syft/src/syft/server/uvicorn.py](packages/syft/src/syft/server/uvicorn.py)
- [packages/syft/src/syft/server/worker_settings.py](packages/syft/src/syft/server/worker_settings.py)
- [packages/syft/src/syft/service/action/action_object.py](packages/syft/src/syft/service/action/action_object.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_service.py](packages/syft/src/syft/service/action/action_service.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/blob_storage/remote_profile.py](packages/syft/src/syft/service/blob_storage/remote_profile.py)
- [packages/syft/src/syft/service/code/status_service.py](packages/syft/src/syft/service/code/status_service.py)
- [packages/syft/src/syft/service/code/user_code.py](packages/syft/src/syft/service/code/user_code.py)
- [packages/syft/src/syft/service/code/user_code_service.py](packages/syft/src/syft/service/code/user_code_service.py)
- [packages/syft/src/syft/service/code/user_code_stash.py](packages/syft/src/syft/service/code/user_code_stash.py)
- [packages/syft/src/syft/service/dataset/dataset.py](packages/syft/src/syft/service/dataset/dataset.py)
- [packages/syft/src/syft/service/dataset/dataset_service.py](packages/syft/src/syft/service/dataset/dataset_service.py)
- [packages/syft/src/syft/service/dataset/dataset_stash.py](packages/syft/src/syft/service/dataset/dataset_stash.py)
- [packages/syft/src/syft/service/job/job_service.py](packages/syft/src/syft/service/job/job_service.py)
- [packages/syft/src/syft/service/job/job_stash.py](packages/syft/src/syft/service/job/job_stash.py)
- [packages/syft/src/syft/service/log/log_stash.py](packages/syft/src/syft/service/log/log_stash.py)
- [packages/syft/src/syft/service/migration/migration_service.py](packages/syft/src/syft/service/migration/migration_service.py)
- [packages/syft/src/syft/service/migration/object_migration_state.py](packages/syft/src/syft/service/migration/object_migration_state.py)
- [packages/syft/src/syft/service/policy/policy.py](packages/syft/src/syft/service/policy/policy.py)
- [packages/syft/src/syft/service/project/project.py](packages/syft/src/syft/service/project/project.py)
- [packages/syft/src/syft/service/project/project_service.py](packages/syft/src/syft/service/project/project_service.py)
- [packages/syft/src/syft/service/project/project_stash.py](packages/syft/src/syft/service/project/project_stash.py)
- [packages/syft/src/syft/service/queue/base_queue.py](packages/syft/src/syft/service/queue/base_queue.py)
- [packages/syft/src/syft/service/queue/queue.py](packages/syft/src/syft/service/queue/queue.py)
- [packages/syft/src/syft/service/queue/queue_stash.py](packages/syft/src/syft/service/queue/queue_stash.py)
- [packages/syft/src/syft/service/request/request.py](packages/syft/src/syft/service/request/request.py)
- [packages/syft/src/syft/service/request/request_service.py](packages/syft/src/syft/service/request/request_service.py)
- [packages/syft/src/syft/service/request/request_stash.py](packages/syft/src/syft/service/request/request_stash.py)
- [packages/syft/src/syft/service/service.py](packages/syft/src/syft/service/service.py)
- [packages/syft/src/syft/service/settings/settings_stash.py](packages/syft/src/syft/service/settings/settings_stash.py)
- [packages/syft/src/syft/service/user/user_stash.py](packages/syft/src/syft/service/user/user_stash.py)
- [packages/syft/src/syft/store/db/db.py](packages/syft/src/syft/store/db/db.py)
- [packages/syft/src/syft/store/db/errors.py](packages/syft/src/syft/store/db/errors.py)
- [packages/syft/src/syft/store/db/postgres.py](packages/syft/src/syft/store/db/postgres.py)
- [packages/syft/src/syft/store/db/query.py](packages/syft/src/syft/store/db/query.py)
- [packages/syft/src/syft/store/db/schema.py](packages/syft/src/syft/store/db/schema.py)
- [packages/syft/src/syft/store/db/sqlite.py](packages/syft/src/syft/store/db/sqlite.py)
- [packages/syft/src/syft/store/db/stash.py](packages/syft/src/syft/store/db/stash.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/src/syft/types/syft_object.py](packages/syft/src/syft/types/syft_object.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/blob_storage/blob_storage_test.py](packages/syft/tests/syft/blob_storage/blob_storage_test.py)
- [packages/syft/tests/syft/migrations/data_migration_test.py](packages/syft/tests/syft/migrations/data_migration_test.py)
- [packages/syft/tests/syft/service/dataset/dataset_service_test.py](packages/syft/tests/syft/service/dataset/dataset_service_test.py)
- [packages/syft/tests/syft/service/sync/sync_resolve_single_test.py](packages/syft/tests/syft/service/sync/sync_resolve_single_test.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/base_stash_test.py](packages/syft/tests/syft/stores/base_stash_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/users/user_code_test.py](packages/syft/tests/syft/users/user_code_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)
- [packages/syft/tests/syft/zmq_queue_test.py](packages/syft/tests/syft/zmq_queue_test.py)
- [tests/integration/local/twin_api_sync_test.py](tests/integration/local/twin_api_sync_test.py)

</details>



This page provides a detailed explanation of PySyft's architecture, including its major components, how they interact, and the core principles underlying the system design. The architecture overview covers protocol versioning, object serialization, the service structure, and the overall system flow.

For information on specific components like User Code Execution or Data Synchronization, see [User Code Execution](#2.1) and [Data Synchronization](#2.2).

## System Overview

PySyft follows a client-server architecture designed to enable privacy-preserving machine learning. The system allows data scientists to execute code on remote data without directly accessing it, ensuring data privacy and ownership remain intact.

```mermaid
graph TD
    subgraph "Client Components"
        SyftClient[SyftClient]
        API[SyftAPI]
        Protocol[DataProtocol]
        APIRegistry[APIRegistry]
    end
    
    subgraph "Server Components"
        Server[Server]
        Services[Services]
        Store[DocumentStore]
        BlobStorage[BlobStore]
    end
    
    subgraph "Core Data Flow"
        UserCode[UserCode]
        Action[Action]
        ActionObject[ActionObject]
        Job[Job]
        Request[Request]
    end
    
    SyftClient --> API
    API --> Protocol
    API --> APIRegistry
    
    SyftClient --> UserCode
    UserCode --> Request
    Request --> Job
    Job --> Action
    Action --> ActionObject
    
    APIRegistry -. "Registers APIs" .-> API
    
    Server --> Services
    Services --> Store
    Services --> BlobStorage
    
    API -.-> Services
```

Sources: 
- [packages/syft/src/syft/client/client.py:120-136]()
- [packages/syft/src/syft/client/api.py:120-168]()
- [packages/syft/src/syft/service/action/action_object.py:684-770]()
- [packages/syft/src/syft/service/code/user_code.py:485-542]()

## Protocol Versioning

PySyft implements a protocol versioning system to ensure compatibility between clients and servers. The protocol defines how objects are serialized and transmitted, and how they evolve over time.

```mermaid
graph LR
    subgraph "Protocol System"
        ProtocolVersion["Protocol Version"] --> DataProtocol
        DataProtocol --> Serialization["Serialization/Deserialization"]
        DataProtocol --> Migration["Object Migration"]
        DataProtocol --> Compatibility["Client-Server Compatibility"]
    end
```

Protocol versions are tracked in JSON files:

```mermaid
graph TD
    subgraph "Protocol Versions"
        V1["Version 1 (0.9.1)"]
        V2["Version 2 (0.9.2)"]
        V3["Version 3 (0.9.3)"]
        V4["Version 4 (0.9.5)"]
        
        V1 --> V2
        V2 --> V3
        V3 --> V4
    end
```

Sources:
- [packages/syft/src/syft/protocol/protocol_version.json:1-14]()
- [packages/syft/src/syft/protocol/data_protocol.py:34-52]()

## Object Model

The PySyft object model is built on a versioned hierarchy that supports serialization, migration, and secure transmission.

```mermaid
classDiagram
    class SyftBaseObject {
        __canonical_name__: str
        __version__: int
        syft_server_location: UID
        syft_client_verify_key: SyftVerifyKey
        get_api()
    }
    
    class SyftObject {
        id: UID
        __canonical_name__: str
        __version__: int
    }
    
    class SyncableSyftObject {
        syft_get_diffs()
        get_sync_dependencies()
    }
    
    class ActionObject {
        syft_action_data: Any
        syft_server_uid: UID
        syft_blob_storage_entry_id: UID
        syft_twin_type: TwinMode
        
        _save_to_blob_storage()
        reload_cache()
        syft_execute_action()
    }
    
    SyftBaseObject <|-- SyftObject
    SyftObject <|-- SyncableSyftObject
    SyncableSyftObject <|-- ActionObject
    SyncableSyftObject <|-- UserCode
    SyncableSyftObject <|-- Job
    SyncableSyftObject <|-- Request
```

Sources:
- [packages/syft/src/syft/types/syft_object.py:122-179]()
- [packages/syft/src/syft/service/action/action_object.py:684-698]()
- [packages/syft/src/syft/service/code/user_code.py:484-498]()

## Client Architecture

The client architecture revolves around the `SyftClient` class and its interactions with servers.

```mermaid
classDiagram
    class SyftClient {
        connection: ServerConnection
        api: SyftAPI
        server_name: str
        
        login()
        connect()
    }
    
    class ServerConnection {
        get_server_metadata()
        get_api()
        make_call()
    }
    
    class HTTPConnection {
        url: ServerURL
        session: Session
    }
    
    class PythonConnection {
        server: AbstractServer
    }
    
    class SyftAPI {
        services: dict~str, APIModule~
        signing_key: SyftSigningKey
        communication_protocol: int
    }
    
    class APIModule {
        api: SyftAPI
        get_methods()
    }
    
    ServerConnection <|-- HTTPConnection
    ServerConnection <|-- PythonConnection
    SyftClient o-- ServerConnection
    SyftClient o-- SyftAPI
    SyftAPI o-- APIModule
```

Sources:
- [packages/syft/src/syft/client/client.py:500-683]()
- [packages/syft/src/syft/client/api.py:283-456]()

## Server Architecture

The server architecture consists of various services that handle different aspects of the system.

```mermaid
classDiagram
    class AbstractServer {
        id: UID
        services: ServiceRegistry
        get_api()
    }
    
    class Server {
        metadata: ServerMetadata
        settings: ServerSettings
        verify_key: SyftVerifyKey
        
        register_services()
        get_method_with_context()
    }
    
    class ServiceRegistry {
        action: ActionService
        code: UserCodeService
        dataset: DatasetService
        job: JobService
        request: RequestService
        queue: QueueService
        output: OutputService
    }
    
    class DBManager {
        create_connection()
        execute()
    }
    
    class BlobStorage {
        allocate()
        read()
        write()
    }
    
    AbstractServer <|-- Server
    Server o-- ServiceRegistry
    Server o-- DBManager
    Server o-- BlobStorage
```

Sources:
- [packages/syft/src/syft/server/server.py:75-98]()
- [packages/syft/src/syft/service/service.py:13-26]()

## Action System

Actions are the core building blocks for executing operations on data securely.

```mermaid
classDiagram
    class Action {
        path: str
        op: str
        remote_self: LineageID
        args: list~LineageID~
        kwargs: dict~str, LineageID~
        result_id: LineageID
        action_type: ActionType
        user_code_id: UID
    }
    
    class ActionObject {
        id: UID
        syft_action_data_cache: Any
        syft_blob_storage_entry_id: UID
        syft_server_uid: UID
        syft_twin_type: TwinMode
        
        syft_make_action_with_self()
        syft_execute_action()
        _save_to_blob_storage_()
    }
    
    class ActionType {
        <<enumeration>>
        GETATTRIBUTE
        METHOD
        SETATTRIBUTE
        FUNCTION
        CREATEOBJECT
        SYFTFUNCTION
        TWINAPI
    }
    
    class TwinMode {
        <<enumeration>>
        NONE
        PRIVATE
        MOCK
    }
    
    Action o-- ActionType
    ActionObject o-- TwinMode
    ActionObject -- Action : creates/executes
```

Sources:
- [packages/syft/src/syft/service/action/action_object.py:71-87, 684-770]()
- [packages/syft/src/syft/service/action/action_object.py:93-135]()
- [packages/syft/src/syft/service/action/action_service.py:58-87]()

## User Code Execution

The User Code execution flow is a key part of PySyft, allowing remote execution of code on private data.

```mermaid
sequenceDiagram
    participant DS as DataScientist
    participant Client as SyftClient
    participant Server as Server
    participant CodeSvc as CodeService
    participant Policy as PolicySystem
    participant Worker as WorkerPool
    participant Action as ActionSystem
    
    DS->>Client: Submit Code
    Client->>Server: Submit Request
    Server->>CodeSvc: Create UserCode
    CodeSvc->>Policy: Validate InputPolicy
    CodeSvc->>Policy: Validate OutputPolicy
    Server-->>DS: Return RequestID
    
    DS->>Client: Check Status/Approve
    Client->>Server: Approve Request
    Server->>Worker: Execute Job
    Worker->>Action: Create Actions
    Worker->>Action: Execute Actions
    Action-->>Worker: Return Result
    Worker-->>Server: Store Result
    Server-->>Client: Return Result
    Client-->>DS: Format Result
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:112-180]()
- [packages/syft/src/syft/service/code/user_code_service.py:60-136]()
- [packages/syft/src/syft/service/action/action_service.py:349-397]()

## Request and Job System

The Request and Job system tracks code approval and execution.

```mermaid
classDiagram
    class Request {
        id: UID
        requesting_user_verify_key: SyftVerifyKey
        approving_user_verify_key: SyftVerifyKey
        request_time: DateTime
        server_uid: UID
        changes: list~Change~
        history: list~ChangeStatus~
        status: RequestStatus
        
        approve()
        deny()
        apply()
    }
    
    class Change {
        id: UID
        linked_obj: LinkedObject
        
        apply()
        undo()
    }
    
    class UserCodeStatusChange {
        linked_user_code: LinkedObject
        linked_obj: LinkedObject
        code: UserCode
    }
    
    class Job {
        id: UID
        server_uid: UID
        result: Any
        resolved: bool
        status: JobStatus
        action: Action
        job_pid: int
        job_worker_id: UID
        user_code_id: UID
        requested_by: UID
        job_type: JobType
        
        wait()
        terminate()
    }
    
    class JobStatus {
        <<enumeration>>
        CREATED
        PROCESSING
        ERRORED
        COMPLETED
        TERMINATING
        INTERRUPTED
    }
    
    class RequestStatus {
        <<enumeration>>
        PENDING
        REJECTED
        APPROVED
    }
    
    Change <|-- UserCodeStatusChange
    Request o-- Change
    Request o-- RequestStatus
    Job o-- JobStatus
    UserCodeStatusChange o-- Request
```

Sources:
- [packages/syft/src/syft/service/request/request.py:63-134, 339-398]()
- [packages/syft/src/syft/service/job/job_stash.py:48-180]()

## Storage System

PySyft's storage system is based on a document store abstraction with various backend implementations.

```mermaid
graph TD
    subgraph "Storage Architecture"
        subgraph "DocumentStore"
            DBManager["DBManager"]
            SQLiteDB["SQLiteDBManager"]
            PostgresDB["PostgresDBManager"]
            ObjectStash["ObjectStash"]
        end
        
        subgraph "BlobStorage"
            BlobStorageClient["BlobStorageClient"]
            OnDiskStorage["OnDiskBlobStorage"]
            SeaweedFS["SeaweedFSBlobStorage"]
        end
        
        subgraph "Stashes"
            ActionStash["ActionObjectStash"]
            UserCodeStash["UserCodeStash"]
            JobStash["JobStash"]
            RequestStash["RequestStash"]
            QueueStash["QueueStash"]
        end
        
        DBManager --> SQLiteDB
        DBManager --> PostgresDB
        
        ObjectStash --> ActionStash
        ObjectStash --> UserCodeStash
        ObjectStash --> JobStash
        ObjectStash --> RequestStash
        ObjectStash --> QueueStash
        
        BlobStorageClient --> OnDiskStorage
        BlobStorageClient --> SeaweedFS
    end
```

Sources:
- [packages/syft/src/syft/store/document_store.py:1-22]()
- [packages/syft/src/syft/store/sqlite_document_store.py:15-21]()
- [packages/syft/src/syft/store/mongo_document_store.py:42-54]()
- [packages/syft/src/syft/store/db/stash.py:22-36]()

## Queue System

The Queue system handles asynchronous job execution.

```mermaid
classDiagram
    class QueueService {
        stash: QueueStash
        manager: QueueManager
        
        create_consumer()
        create_producer()
        submit()
    }
    
    class QueueManager {
        config: QueueConfig
        
        create_consumer()
        create_producer()
        send()
    }
    
    class QueueConsumer {
        queue_name: str
        message_handler: AbstractMessageHandler
        
        start()
        stop()
    }
    
    class QueueProducer {
        queue_name: str
        
        submit()
    }
    
    class QueueItem {
        id: UID
        status: Status
        resolved: bool
        job_id: UID
        created_at: DateTime
        queue_name: str
        executor_id: UID
    }
    
    class ActionQueueItem {
        action: Action
    }
    
    class APIEndpointQueueItem {
        api_call: SyftAPICall
    }
    
    QueueService o-- QueueManager
    QueueManager o-- QueueConsumer
    QueueManager o-- QueueProducer
    QueueItem <|-- ActionQueueItem
    QueueItem <|-- APIEndpointQueueItem
    QueueProducer -- QueueItem : produces
    QueueConsumer -- QueueItem : consumes
```

Sources:
- [packages/syft/src/syft/service/queue/queue.py:104-156]()
- [packages/syft/src/syft/service/queue/queue_stash.py:1-50]()

## Policy System

The Policy system defines how data can be accessed and what results can be returned.

```mermaid
classDiagram
    class Policy {
        id: UID
        name: str
        has_safe_serde: bool
    }
    
    class InputPolicy {
        is_valid()
        filter_kwargs()
    }
    
    class OutputPolicy {
        is_valid()
        filter_result()
    }
    
    class EmpyInputPolicy {
    }
    
    class ExactMatch {
        init_kwargs: dict
    }
    
    class SingleExecutionExactOutput {
        output_readers: list~SyftVerifyKey~
    }
    
    class UserPolicy {
        code: str
    }
    
    class CustomInputPolicy {
        policy_function: str
    }
    
    class CustomOutputPolicy {
        policy_function: str
    }
    
    Policy <|-- InputPolicy
    Policy <|-- OutputPolicy
    InputPolicy <|-- EmpyInputPolicy
    InputPolicy <|-- ExactMatch
    OutputPolicy <|-- SingleExecutionExactOutput
    Policy <|-- UserPolicy
    UserPolicy <|-- CustomInputPolicy
    UserPolicy <|-- CustomOutputPolicy
```

Sources:
- [packages/syft/src/syft/service/policy/policy.py:73-183]()
- [packages/syft/src/syft/service/code/user_code.py:654-677, 722-769]()

## Dataset System

The Dataset system manages data and its associated metadata.

```mermaid
classDiagram
    class Dataset {
        id: UID
        name: str
        server_uid: UID
        asset_list: list~Asset~
        contributors: set~Contributor~
        citation: str
        url: str
        description: MarkdownDescription
        created_at: DateTime
        uploader: Contributor
    }
    
    class Asset {
        id: UID
        action_id: UID
        server_uid: UID
        name: str
        description: MarkdownDescription
        contributors: set~Contributor~
        data_subjects: list~DataSubject~
        mock_is_real: bool
        shape: tuple
        created_at: DateTime
        uploader: Contributor
        
        pointer: ActionObject
        mock: Any
        data: Any
    }
    
    class Contributor {
        name: str
        role: str
        email: str
        phone: str
        note: str
    }
    
    class CreateAsset {
        name: str
        description: MarkdownDescription
        server_uid: UID
        action_id: UID
        data: Any
        mock: Any
        
        add_data_subject()
        add_contributor()
        set_obj()
        set_mock()
    }
    
    Dataset o-- Asset
    Asset o-- Contributor
    CreateAsset -- Asset : creates
```

Sources:
- [packages/syft/src/syft/service/dataset/dataset.py:50-170, 444-498]()

## Project System

The Project system organizes related operations and tracks their history.

```mermaid
classDiagram
    class Project {
        id: UID
        name: str
        description: str
        events: list~ProjectEvent~
        start_hash: str
        
        check_valid_events()
        add_event()
    }
    
    class ProjectEvent {
        id: UID
        timestamp: DateTime
        project_id: UID
        seq_no: int
        prev_event_uid: UID
        prev_event_hash: str
        event_hash: str
        creator_verify_key: SyftVerifyKey
        signature: bytes
        
        rebase()
        valid()
        valid_descendant()
    }
    
    Project o-- ProjectEvent
```

Sources:
- [packages/syft/src/syft/service/project/project.py:66-166]()

## Security and Privacy Model

PySyft's security and privacy model is built around several key principles:

1. **Data Never Leaves Its Source**: Instead of moving data to code, code is sent to the data.
2. **Code Approval Process**: All code must be approved before it can access private data.
3. **Input/Output Policies**: Control what data can be accessed and what results can be returned.
4. **Separate Execution Environments**: Code runs in isolated worker pools.
5. **Cryptographic Identity**: All interactions are authenticated using public key cryptography.

```mermaid
graph TD
    subgraph "Privacy Controls"
        CodeSubmit["Code Submission"]
        CodeReview["Code Review"]
        PolicyCheck["Policy Enforcement"]
        IsolatedExec["Isolated Execution"]
        ResultFiltering["Result Filtering"]
    end
    
    subgraph "Identity and Authentication"
        VerifyKey["SyftVerifyKey"]
        SigningKey["SyftSigningKey"]
        SignedCall["SignedSyftAPICall"]
    end
    
    CodeSubmit --> CodeReview
    CodeReview --> PolicyCheck
    PolicyCheck --> IsolatedExec
    IsolatedExec --> ResultFiltering
    
    VerifyKey --- SigningKey
    SigningKey --> SignedCall
    SignedCall --> CodeSubmit
```

Sources:
- [packages/syft/src/syft/client/api.py:205-237]()
- [packages/syft/src/syft/service/code/user_code.py:118-179]()
- [packages/syft/src/syft/service/policy/policy.py:73-103]()

## Synchronization Architecture

PySyft supports synchronizing data between different servers while maintaining privacy constraints.

```mermaid
graph TD
    subgraph "Sync Process"
        SyncService["Sync Service"]
        SyncState["Sync State"]
        ObjectDiff["Object Diff"]
        ResolveWidget["Resolve Widget"]
    end
    
    subgraph "Syncable Objects"
        UserCode["UserCode"]
        Request["Request"]
        Job["Job"]
        Dataset["Dataset"]
        Action["ActionObject"]
    end
    
    HighSide["High Side Server"] --> SyncService
    LowSide["Low Side Server"] --> SyncService
    SyncService --> SyncState
    SyncState --> ObjectDiff
    ObjectDiff --> ResolveWidget
    
    UserCode --> SyncState
    Request --> SyncState
    Job --> SyncState
    Dataset --> SyncState
    Action --> SyncState
    
    ResolveWidget --> HighSide
    ResolveWidget --> LowSide
```

Sources:
- [packages/syft/src/syft/service/code/user_code.py:600-617]()
- [packages/syft/src/syft/service/action/action_object.py:722-746]()

## Protocol Serialization

The serialization system in PySyft enables objects to be safely transmitted between clients and servers while maintaining version compatibility.

```mermaid
graph TD
    subgraph "Serialization Process"
        SyftObject["SyftObject"]
        Serialized["Serialized Data"]
        ProtocolVersion["Protocol Version"]
        Migration["Migration Functions"]
    end
    
    SyftObject -->|"_serialize()"| Serialized
    Serialized -->|"_deserialize()"| SyftObject
    
    ProtocolVersion --> Migration
    Migration -->|"Transform"| SyftObject
    
    SyftMigrationRegistry["SyftMigrationRegistry"] -->|"Register Migrations"| Migration
```

Sources:
- [packages/syft/src/syft/types/syft_object.py:192-333]()
- [packages/syft/src/syft/protocol/data_protocol.py:44-135]()

---

