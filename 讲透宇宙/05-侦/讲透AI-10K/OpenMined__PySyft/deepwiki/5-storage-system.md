<!-- source: DeepWiki mcp.deepwiki.com · repo OpenMined/PySyft · page 5 Storage System · fetched 2026-11-19 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/syft/MANIFEST.in](packages/syft/MANIFEST.in)
- [packages/syft/src/syft/protocol/data_protocol.py](packages/syft/src/syft/protocol/data_protocol.py)
- [packages/syft/src/syft/serde/json_serde.py](packages/syft/src/syft/serde/json_serde.py)
- [packages/syft/src/syft/service/action/action_permissions.py](packages/syft/src/syft/service/action/action_permissions.py)
- [packages/syft/src/syft/service/action/action_store.py](packages/syft/src/syft/service/action/action_store.py)
- [packages/syft/src/syft/service/action/numpy.py](packages/syft/src/syft/service/action/numpy.py)
- [packages/syft/src/syft/service/action/pandas.py](packages/syft/src/syft/service/action/pandas.py)
- [packages/syft/src/syft/service/blob_storage/service.py](packages/syft/src/syft/service/blob_storage/service.py)
- [packages/syft/src/syft/service/blob_storage/stash.py](packages/syft/src/syft/service/blob_storage/stash.py)
- [packages/syft/src/syft/store/blob_storage/__init__.py](packages/syft/src/syft/store/blob_storage/__init__.py)
- [packages/syft/src/syft/store/blob_storage/on_disk.py](packages/syft/src/syft/store/blob_storage/on_disk.py)
- [packages/syft/src/syft/store/blob_storage/seaweedfs.py](packages/syft/src/syft/store/blob_storage/seaweedfs.py)
- [packages/syft/src/syft/store/document_store.py](packages/syft/src/syft/store/document_store.py)
- [packages/syft/src/syft/store/kv_document_store.py](packages/syft/src/syft/store/kv_document_store.py)
- [packages/syft/src/syft/store/linked_obj.py](packages/syft/src/syft/store/linked_obj.py)
- [packages/syft/src/syft/store/locks.py](packages/syft/src/syft/store/locks.py)
- [packages/syft/src/syft/store/mongo_client.py](packages/syft/src/syft/store/mongo_client.py)
- [packages/syft/src/syft/store/mongo_document_store.py](packages/syft/src/syft/store/mongo_document_store.py)
- [packages/syft/src/syft/store/sqlite_document_store.py](packages/syft/src/syft/store/sqlite_document_store.py)
- [packages/syft/src/syft/types/blob_storage.py](packages/syft/src/syft/types/blob_storage.py)
- [packages/syft/src/syft/types/uid.py](packages/syft/src/syft/types/uid.py)
- [packages/syft/tests/conftest.py](packages/syft/tests/conftest.py)
- [packages/syft/tests/syft/stores/action_store_test.py](packages/syft/tests/syft/stores/action_store_test.py)
- [packages/syft/tests/syft/stores/queue_stash_test.py](packages/syft/tests/syft/stores/queue_stash_test.py)
- [packages/syft/tests/syft/stores/store_constants_test.py](packages/syft/tests/syft/stores/store_constants_test.py)
- [packages/syft/tests/syft/worker_test.py](packages/syft/tests/syft/worker_test.py)

</details>



This document provides an overview of the storage system within PySyft, explaining how data is stored, retrieved, and managed throughout the platform. The storage system is a core component that enables persistent data management for both structured data and binary objects used in privacy-preserving machine learning.

For details about document-specific storage and querying, see [Document Store](#5.1). For information about binary data storage, see [Blob Storage](#5.2).

## Storage System Architecture

PySyft's storage architecture consists of a multi-layered system with abstractions that allow for different storage backends to be used interchangeably. The core architecture includes:

1. **Document Store**: For storing structured data like user information, metadata, and configurations
2. **Blob Storage**: For storing binary data like datasets, model artifacts, and serialized objects
3. **Permissions System**: Controls access to stored data
4. **Storage Backends**: Various implementations including SQLite, MongoDB, on-disk storage, and SeaweedFS

```mermaid
graph TD
    subgraph "Storage Architecture"
        Client[Client Applications]
        Services[Service Layer]
        
        subgraph "Document Store System"
            DocStore["DocumentStore<br>Interface"]
            StoreConfig["StoreConfig"]
            SQLite["SQLiteDocumentStore"]
            Mongo["MongoDocumentStore"]
        end
        
        subgraph "Blob Storage System"
            BlobStore["BlobStorage<br>Interface"]
            BlobConfig["BlobStorageConfig"]
            OnDisk["OnDiskBlobStorage"]
            SeaweedFS["SeaweedFSBlobStorage"]
        end
        
        subgraph "Data Permissions"
            Permission["ActionPermission"]
            StorePermission["StoragePermission"]
            ObjectPermission["ActionObjectPermission"]
        end
    end
    
    Client --> Services
    Services --> DocStore
    Services --> BlobStore
    
    DocStore --> SQLite
    DocStore --> Mongo
    StoreConfig --> DocStore
    
    BlobStore --> OnDisk
    BlobStore --> SeaweedFS
    BlobConfig --> BlobStore
    
    Permission --> ObjectPermission
    Permission --> StorePermission
    DocStore --> Permission
    BlobStore --> Permission
```

Sources: 
- [packages/syft/src/syft/store/document_store.py]()
- [packages/syft/src/syft/store/blob_storage/__init__.py]()
- [packages/syft/src/syft/service/action/action_permissions.py]()

## Document Store

The DocumentStore is the foundation for structured data storage in PySyft. It provides an abstraction layer that allows different database backends to be used interchangeably.

### Document Store Interface

The core of the document storage system is built around a few key abstractions:

```mermaid
classDiagram
    class StoreConfig {
        +Type[DocumentStore] store_type
        +StoreClientConfig client_config
        +LockingConfig locking_config
    }
    
    class DocumentStore {
        +partition_type: Type[StorePartition]
    }
    
    class StorePartition {
        +settings: PartitionSettings
        +store_config: StoreConfig
    }
    
    class KeyValueBackingStore {
    }
    
    class KeyValueStorePartition {
    }
    
    DocumentStore <-- StoreConfig
    StorePartition <-- DocumentStore
    KeyValueBackingStore <.. KeyValueStorePartition
    StorePartition <|-- KeyValueStorePartition
```

Sources:
- [packages/syft/src/syft/store/document_store.py:16-63]()
- [packages/syft/src/syft/store/kv_document_store.py:1-15]()

The DocumentStore system follows a clear hierarchy:

1. **StoreConfig**: Configures the document store with settings for the database backend
2. **DocumentStore**: Base interface for all document stores
3. **StorePartition**: Manages partitioning of data within the store
4. **KeyValueBackingStore/KeyValueStorePartition**: Specific implementations for key-value stores

### Document Store Implementations

PySyft comes with several document store implementations:

#### SQLite Document Store

```mermaid
classDiagram
    class DocumentStore {
    }
    
    class KeyValueBackingStore {
    }
    
    class KeyValueStorePartition {
    }
    
    class SQLiteBackingStore {
    }
    
    class SQLiteStorePartition {
    }
    
    class SQLiteDocumentStore {
        +partition_type: SQLiteStorePartition
    }
    
    class SQLiteStoreConfig {
        +SQLiteStoreClientConfig client_config
        +Type[DocumentStore] store_type
        +Type[KeyValueBackingStore] backing_store
        +LockingConfig locking_config
    }
    
    DocumentStore <|-- SQLiteDocumentStore
    KeyValueBackingStore <|-- SQLiteBackingStore
    KeyValueStorePartition <|-- SQLiteStorePartition
    SQLiteDocumentStore <-- SQLiteStoreConfig
    SQLiteBackingStore <-- SQLiteStoreConfig
```

Sources:
- [packages/syft/src/syft/store/sqlite_document_store.py:1-78]()

#### MongoDB Document Store

```mermaid
classDiagram
    class DocumentStore {
    }
    
    class StorePartition {
    }
    
    class KeyValueBackingStore {
    }
    
    class MongoBackingStore {
    }
    
    class MongoStorePartition {
        +Type[StorableObjectType] storage_type
    }
    
    class MongoDocumentStore {
        +partition_type: MongoStorePartition
    }
    
    class MongoStoreConfig {
        +MongoStoreClientConfig client_config
        +Type[DocumentStore] store_type
        +String db_name
        +Type[KeyValueBackingStore] backing_store
        +LockingConfig locking_config
    }
    
    DocumentStore <|-- MongoDocumentStore
    KeyValueBackingStore <|-- MongoBackingStore
    StorePartition <|-- MongoStorePartition
    MongoDocumentStore <-- MongoStoreConfig
    MongoBackingStore <-- MongoStoreConfig
```

Sources:
- [packages/syft/src/syft/store/mongo_document_store.py:1-78]()
- [packages/syft/src/syft/store/mongo_client.py:1-9]()

## Blob Storage System

The Blob Storage system is designed for storing binary objects such as serialized PySyft objects, datasets, and model artifacts. It provides mechanisms for allocating storage space, writing data, and retrieving stored objects.

### Blob Storage Interface

```mermaid
classDiagram
    class BlobStorageConfig {
        +Type[BlobStorageClient] client_type
        +BlobStorageClientConfig client_config
        +int min_blob_size
    }
    
    class BlobStorageClient {
        +BlobStorageClientConfig config
        +connect() BlobStorageConnection
    }
    
    class BlobStorageConnection {
        +__enter__() Self
        +__exit__(*exc) None
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +delete(fp) bool
    }
    
    class BlobRetrieval {
        +type_: Type
        +file_name: str
        +syft_blob_storage_entry_id: UID
        +file_size: int
        +read() SyftObject
    }
    
    class BlobDeposit {
        +blob_storage_entry_id: UID
        +write(data) SyftSuccess
    }
    
    BlobStorageConfig --> BlobStorageClient
    BlobStorageClient --> BlobStorageConnection
    BlobStorageConnection --> BlobRetrieval
    BlobStorageConnection --> BlobDeposit
```

Sources:
- [packages/syft/src/syft/store/blob_storage/__init__.py:76-266]()

### Blob Storage Implementations

PySyft supports multiple implementations for blob storage:

#### On-Disk Blob Storage

```mermaid
classDiagram
    class BlobStorageClient {
    }
    
    class BlobStorageConnection {
    }
    
    class BlobDeposit {
    }
    
    class OnDiskBlobDeposit {
        +write(data) SyftSuccess
    }
    
    class OnDiskBlobStorageConnection {
        +Path _base_directory
        +__init__(base_directory)
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +delete(fp) SyftSuccess
    }
    
    class OnDiskBlobStorageClient {
        +OnDiskBlobStorageClientConfig config
        +connect() BlobStorageConnection
    }
    
    class OnDiskBlobStorageConfig {
        +Type[BlobStorageClient] client_type
        +OnDiskBlobStorageClientConfig client_config
    }
    
    BlobDeposit <|-- OnDiskBlobDeposit
    BlobStorageConnection <|-- OnDiskBlobStorageConnection
    BlobStorageClient <|-- OnDiskBlobStorageClient
    OnDiskBlobStorageClient <-- OnDiskBlobStorageConfig
```

Sources:
- [packages/syft/src/syft/store/blob_storage/on_disk.py:1-109]()

#### SeaweedFS Blob Storage

For larger deployment scenarios, PySyft provides a SeaweedFS-based blob storage implementation, which offers scalable distributed storage with S3-compatible API:

```mermaid
classDiagram
    class BlobStorageClient {
    }
    
    class BlobStorageConnection {
    }
    
    class BlobDeposit {
    }
    
    class SeaweedFSBlobDeposit {
        +list[ServerURL] urls
        +int size
        +UID proxy_server_uid
        +write(data) SyftSuccess
    }
    
    class SeaweedFSConnection {
        +S3BaseClient client
        +str default_bucket_name
        +SeaweedFSClientConfig config
        +read(fp, type_) BlobRetrieval
        +allocate(obj) SecureFilePathLocation
        +write(obj) BlobDeposit
        +complete_multipart_upload(blob_entry, etags) SyftSuccess
        +delete(fp) SyftSuccess
    }
    
    class SeaweedFSClient {
        +SeaweedFSClientConfig config
        +connect() BlobStorageConnection
    }
    
    class SeaweedFSClientConfig {
        +str host
        +int port
        +str access_key
        +str secret_key
        +str region
        +str default_bucket_name
        +dict[str, AzureRemoteProfile] remote_profiles
        +endpoint_url() str
        +mount_url() str
    }
    
    BlobDeposit <|-- SeaweedFSBlobDeposit
    BlobStorageConnection <|-- SeaweedFSConnection
    BlobStorageClient <|-- SeaweedFSClient
    BlobStorageClientConfig <|-- SeaweedFSClientConfig
    SeaweedFSClient --> SeaweedFSClientConfig
    SeaweedFSClient --> SeaweedFSConnection
```

Sources:
- [packages/syft/src/syft/store/blob_storage/seaweedfs.py:1-331]()

### BlobStorageService

The BlobStorageService provides the API interface for interacting with the blob storage system:

```mermaid
sequenceDiagram
    participant Client
    participant BlobStorageService
    participant BlobStorageStash
    participant BlobStorageClient
    participant BlobStorageConnection
    
    Client->>BlobStorageService: allocate(CreateBlobStorageEntry)
    BlobStorageService->>BlobStorageClient: connect()
    BlobStorageClient->>BlobStorageConnection: allocate(obj)
    BlobStorageConnection-->>BlobStorageService: SecureFilePathLocation
    BlobStorageService->>BlobStorageConnection: write(BlobStorageEntry)
    BlobStorageConnection-->>BlobStorageService: BlobDeposit
    BlobStorageService->>BlobStorageStash: set(BlobStorageEntry)
    BlobStorageService-->>Client: BlobDeposit
    
    Client->>BlobStorageService: read(uid)
    BlobStorageService->>BlobStorageStash: get_by_uid(uid)
    BlobStorageStash-->>BlobStorageService: BlobStorageEntry
    BlobStorageService->>BlobStorageClient: connect()
    BlobStorageClient->>BlobStorageConnection: read(location, type)
    BlobStorageConnection-->>BlobStorageService: BlobRetrieval
    BlobStorageService-->>Client: BlobRetrieval
    
    Client->>BlobDeposit: write(data)
    BlobDeposit->>BlobStorageService: write_to_disk(data, uid)
    BlobStorageService-->>Client: SyftSuccess
```

Sources:
- [packages/syft/src/syft/service/blob_storage/service.py:1-336]()
- [packages/syft/src/syft/service/blob_storage/stash.py:1-10]()

## BlobFile Type System

PySyft includes a dedicated type system for file objects in blob storage:

```mermaid
classDiagram
    class BlobFile {
        +str file_name
        +UID syft_blob_storage_entry_id
        +int file_size
        +Path path
        +bool uploaded
        +read(stream, chunk_size, force) Any
        +upload_to_blobstorage(client) None
        +_iter_lines(chunk_size) Iterator[bytes]
        +iter_lines(chunk_size, progress) Iterator[str]
    }
    
    class BlobFileType {
    }
    
    class BlobStorageEntry {
        +UID id
        +SecureFilePathLocation location
        +Type type_
        +str mimetype
        +int file_size
        +int no_lines
        +SyftVerifyKey uploaded_by
        +DateTime created_at
        +str bucket_name
    }
    
    class CreateBlobStorageEntry {
        +UID id
        +Type type_
        +str mimetype
        +int file_size
        +list[str] extensions
        +from_obj(obj, file_size) Self
        +from_path(fp, mimetype) Self
        +file_name() str
    }
    
    class SecureFilePathLocation {
        +UID id
        +str path
        +generate_url(connection, type_, bucket_name) BlobRetrievalByURL
    }
    
    BlobFile ..> BlobFileType
    BlobStorageEntry --> SecureFilePathLocation
    CreateBlobStorageEntry ..> BlobStorageEntry
```

Sources:
- [packages/syft/src/syft/types/blob_storage.py:44-370]()

## Permissions and Access Control

The storage system includes a comprehensive permissions model that controls access to stored objects:

```mermaid
classDiagram
    class ActionPermission {
        <<enumeration>>
        OWNER
        READ
        ALL_READ
        WRITE
        ALL_WRITE
        EXECUTE
        ALL_EXECUTE
        ALL_OWNER
        +as_compound() ActionPermission
    }
    
    class ActionObjectPermission {
        +UID uid
        +SyftVerifyKey credentials
        +ActionPermission permission
        +from_permission_string(uid, permission_string) ActionObjectPermission
        +permission_string() str
        +compound_permission_string() str
    }
    
    class ActionObjectOWNER {
    }
    
    class ActionObjectREAD {
    }
    
    class ActionObjectWRITE {
    }
    
    class ActionObjectEXECUTE {
    }
    
    class StoragePermission {
        +UID uid
        +UID server_uid
        +permission_string() str
    }
    
    ActionPermission <-- ActionObjectPermission
    ActionObjectPermission <|-- ActionObjectOWNER
    ActionObjectPermission <|-- ActionObjectREAD
    ActionObjectPermission <|-- ActionObjectWRITE
    ActionObjectPermission <|-- ActionObjectEXECUTE
    ActionPermission ..> StoragePermission
```

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:1-150]()

## Action Store: Object Storage with Permissions

PySyft includes a specialized store called ActionObjectStash that adds permission handling to object storage:

```mermaid
classDiagram
    class ObjectStash {
        +get_by_uid(credentials, uid) Result[T]
        +set(credentials, obj) Result[UID]
        +update(credentials, obj) Result[T]
        +delete_by_uid(credentials, uid) Result[bool]
    }
    
    class ActionObjectStash {
        +bool allow_any_type
        +get(uid, credentials, has_permission) ActionObject
        +get_mock(credentials, uid) SyftObject
        +get_pointer(uid, credentials, server_uid) SyftObject
        +set_or_update(uid, credentials, syft_object, has_result_read_permission, add_storage_permission) UID
    }
    
    ObjectStash <|-- ActionObjectStash
```

Sources:
- [packages/syft/src/syft/service/action/action_store.py:1-135]()
- [packages/syft/tests/syft/stores/action_store_test.py:1-119]()

## Integration with Other Systems

### Worker Integration

The storage system is integrated with the Worker class, which serves as the main server component in PySyft:

```mermaid
graph TD
    subgraph "Worker System"
        Worker["Worker"] -->|uses| DocumentStore
        Worker -->|uses| BlobStorageClient
        Worker -->|creates| ActionObjectStash["ActionObjectStash"]
        Worker -->|creates| UserStash["UserStash"]
        Worker -->|creates| QueueStash["QueueStash"]
    end

    DocumentStore --> DB[("Database<br>(SQLite/MongoDB)")]
    BlobStorageClient --> BlobSystem[("Blob Storage<br>(OnDisk/SeaweedFS)")]
    
    ActionObjectStash --> DocumentStore
    UserStash --> DocumentStore
    QueueStash --> DocumentStore
```

Sources:
- [packages/syft/tests/syft/worker_test.py:109-131]()
- [packages/syft/tests/syft/stores/queue_stash_test.py:17-286]()

### Linked Objects

PySyft provides a linking mechanism that allows objects stored in one system to be referenced in another:

```mermaid
classDiagram
    class LinkedObject {
        +UID server_uid
        +Type[Any] service_type
        +Type[SyftObject] object_type
        +UID object_uid
        +SyftObject _resolve_cache
        +resolve() SyftObject
        +_resolve(load_cached) SyftObject
        +resolve_dynamic(context, load_cached) SyftObject
        +resolve_with_context(context, load_cached) Any
        +update_with_context(context, obj) SyftSuccess
        +from_obj(obj, service_type, server_uid) Self
        +with_context(obj, context, object_uid, service_type) Self
        +from_uid(object_uid, object_type, service_type, server_uid) Self
    }
```

Sources:
- [packages/syft/src/syft/store/linked_obj.py:1-184]()

## Common Usage Patterns

### Storing and Retrieving Documents

```python
# Create a document store
store_config = SQLiteStoreConfig(client_config=SQLiteStoreClientConfig())
document_store = SQLiteDocumentStore(store_config=store_config)

# Store an object
obj_id = document_store.set(credentials=verify_key, obj=my_object).unwrap()

# Retrieve an object
retrieved_obj = document_store.get_by_uid(credentials=verify_key, uid=obj_id).unwrap()
```

### Storing and Retrieving Blobs

```python
# Create a blob from a SyftObject
create_entry = CreateBlobStorageEntry.from_obj(my_object)

# Allocate storage
blob_deposit = blob_storage_service.allocate(context, create_entry)

# Write the blob
blob_deposit.write(io.BytesIO(serialized_data))

# Read the blob
blob_retrieval = blob_storage_service.read(context, create_entry.id)
deserialized_object = blob_retrieval.read()
```

## Security Considerations

The storage system implements several security features:

1. **Authentication**: All storage operations require valid credentials
2. **Authorization**: Granular permissions control access to stored objects
3. **Isolation**: ActionObjectStash ensures objects are only accessible to authorized users
4. **Data Protection**: BlobStorage provides secure access controls for binary data

Sources:
- [packages/syft/src/syft/service/action/action_permissions.py:1-150]()
- [packages/syft/src/syft/service/action/action_store.py:1-135]()

## Conclusion

The PySyft storage system provides a flexible and secure foundation for storing both structured data and binary objects. The use of interfaces and abstractions allows for different storage backends to be used interchangeably, while the permission system ensures that data is only accessible to authorized users. This architecture enables PySyft to support a wide range of deployment scenarios, from local development to large-scale distributed systems.

---

