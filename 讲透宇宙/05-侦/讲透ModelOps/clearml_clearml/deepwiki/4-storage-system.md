<!-- source: DeepWiki mcp.deepwiki.com · repo clearml/clearml · page 4 Storage System · fetched 2026-11-28 -->

# Storage System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [clearml/backend_config/bucket_config.py](clearml/backend_config/bucket_config.py)
- [clearml/backend_config/utils.py](clearml/backend_config/utils.py)
- [clearml/backend_interface/metrics/events.py](clearml/backend_interface/metrics/events.py)
- [clearml/backend_interface/setupuploadmixin.py](clearml/backend_interface/setupuploadmixin.py)
- [clearml/config/__init__.py](clearml/config/__init__.py)
- [clearml/config/default/sdk.conf](clearml/config/default/sdk.conf)
- [clearml/storage/archive.py](clearml/storage/archive.py)
- [clearml/storage/cache.py](clearml/storage/cache.py)
- [clearml/storage/callbacks.py](clearml/storage/callbacks.py)
- [clearml/storage/helper.py](clearml/storage/helper.py)
- [clearml/storage/manager.py](clearml/storage/manager.py)
- [clearml/storage/util.py](clearml/storage/util.py)
- [dev-requirements.txt](dev-requirements.txt)
- [docs/clearml.conf](docs/clearml.conf)
- [docs/trains.conf](docs/trains.conf)

</details>



The ClearML Storage System provides a unified abstraction layer for handling file operations across various storage backends. It enables seamless interaction with remote storage services, local file systems, and web servers while handling authentication, caching, transfer resumption, and progress reporting automatically.

This is a **parent page**. For detailed technical information, please refer to the following child pages:
- **[Storage Backends](#4.1)**: Details on supported drivers (S3, GS, Azure, HTTP, File), `StorageHelper` dispatching, and credential management.
- **[Caching](#4.2)**: Deep dive into `CacheManager`, LRU eviction strategies, file locking, and archive extraction.

## Storage System Architecture

The storage system is designed with multiple abstraction layers to provide a simple interface for users while supporting complex behaviors behind the scenes.

### Component Relationship Diagram
This diagram bridges the Natural Language concepts to the specific classes in the codebase.

```mermaid
graph TD
    subgraph "User Interface Space"
        Task["Task"]
        StorageManager["StorageManager"]
    end
    
    subgraph "Logic & Caching Space"
        StorageHelper["StorageHelper"]
        CacheManager["CacheManager"]
        CacheContext["CacheManager.CacheContext"]
    end
    
    subgraph "Driver Space (Code Entities)"
        HttpDriver["_HttpDriver"]
        Boto3Driver["_Boto3Driver"]
        GCSDriver["_GoogleCloudStorageDriver"]
        AzureDriver["_AzureBlobServiceStorageDriver"]
        FileDriver["_FileStorageDriver"]
    end
    
    subgraph "Physical Storage"
        HTTP["HTTP/HTTPS Servers"]
        S3["Amazon S3 / MinIO"]
        GCS["Google Cloud Storage"]
        Azure["Azure Blob Storage"]
        FileSystem["Local File System"]
    end
    
    Task -->|"Artifacts/Models"| StorageManager
    StorageManager -->|"get_local_copy / upload_file"| CacheManager
    CacheManager -->|"contextual caching"| CacheContext
    CacheContext -->|"backend access"| StorageHelper
    
    StorageHelper -->|"dispatch"| HttpDriver
    StorageHelper -->|"dispatch"| Boto3Driver
    StorageHelper -->|"dispatch"| GCSDriver
    StorageHelper -->|"dispatch"| AzureDriver
    StorageHelper -->|"dispatch"| FileDriver
    
    HttpDriver --> HTTP
    Boto3Driver --> S3
    GCSDriver --> GCS
    AzureDriver --> Azure
    FileDriver --> FileSystem
```

**Sources:**
- `StorageHelper` definition: [clearml/storage/helper.py:447-447]()
- `StorageManager` definition: [clearml/storage/manager.py:20-20]()
- `CacheManager` and `CacheContext` definitions: [clearml/storage/cache.py:21-33]()

---

## Core Components

### StorageManager
`StorageManager` is the primary high-level API. It simplifies remote file interactions by automatically detecting the required backend and applying caching logic.

*   **`get_local_copy()`**: The most common method; it checks the local cache, downloads if necessary, and returns a local path [clearml/storage/manager.py:34-89]().
*   **`upload_file()`**: Uploads local files to a target URL, supporting background execution [clearml/storage/manager.py:91-121]().

### StorageHelper
`StorageHelper` acts as a factory and router. It parses URLs (e.g., `s3://`, `gs://`, `https://`) and selects the appropriate `_Driver` implementation [clearml/storage/helper.py:447-542]().

### CacheManager & CacheContext
`CacheManager` manages local storage for remote files. It uses `CacheContext` to separate different types of cached data (e.g., "global", "certs", or task-specific contexts) [clearml/storage/cache.py:21-42](). It implements an LRU policy based on file count or disk space [clearml/storage/cache.py:204-288]().

---

## Data Flow: Remote File Retrieval
The following diagram illustrates the internal call sequence when a user requests a remote file.

```mermaid
sequenceDiagram
    participant U as User Code
    participant SM as StorageManager
    participant CM as CacheManager
    participant SH as StorageHelper
    participant D as _Driver (e.g. _Boto3Driver)

    U->>SM: get_local_copy(remote_url)
    SM->>CM: get_cache_manager(cache_context)
    CM->>CM: get_local_copy(remote_url)
    Note right of CM: Checks local disk for hashed URL
    alt File Cached
        CM-->>U: return local_path
    else Cache Miss
        CM->>SH: get(remote_url)
        SH->>D: download_to_file(remote_url, local_path)
        D->>D: auth & transfer
        D-->>CM: success
        CM->>CM: clean_cache() (LRU eviction)
        CM-->>U: return local_path
    end
```

**Sources:**
- Retrieval logic: [clearml/storage/manager.py:34-89]()
- Cache management logic: [clearml/storage/cache.py:47-90]()
- Driver download interface: [clearml/storage/helper.py:155-164]()

---

## Caching Strategies
ClearML supports two primary caching modes, configured via `clearml.conf`:

1.  **File Count Strategy**: The default mode, limiting the number of files per context (e.g., 100 files) [clearml/storage/cache.py:23-23]().
2.  **Disk Space Strategy**: A size-aware mode that monitors actual disk usage (`max_used_bytes`) and ensures a minimum amount of free space (`min_free_bytes`) [clearml/config/default/sdk.conf:10-20]().

For details, see **[Caching](#4.2)**.

---

## Configuration & Credentials
Storage behavior is primarily controlled through the `sdk.storage` section of the configuration [clearml/config/default/sdk.conf:4-65]().

Credentials for cloud backends can be provided in three ways:
1.  **Configuration File**: In the `aws.s3`, `google.storage`, or `azure.storage` sections [docs/clearml.conf:129-190]().
2.  **Environment Variables**: Standard variables like `AWS_ACCESS_KEY_ID` or `GOOGLE_APPLICATION_CREDENTIALS` [clearml/backend_config/bucket_config.py:159-174]().
3.  **Programmatic Setup**: Using `Task.setup_aws_upload`, `Task.setup_gcp_upload`, or `Task.setup_azure_upload` [clearml/backend_interface/setupuploadmixin.py:62-160]().

For details, see **[Storage Backends](#4.1)**.

---

## Utility Features
*   **Archive Extraction**: `StorageManager` can automatically extract `.zip` and `.tar.gz` files into the cache upon download [clearml/storage/manager.py:138-192]().
*   **Progress Reporting**: The system provides visual progress bars via `tqdm` for both uploads and downloads [clearml/storage/callbacks.py:14-90]().
*   **Path Substitution**: Allows remapping remote prefixes to local paths to handle different mount points across machines [docs/clearml.conf:22-34]().

**Sources:**
- Archive extraction: [clearml/storage/archive.py:1-40]()
- Progress callbacks: [clearml/storage/callbacks.py:135-218]()
- Config mapping: [clearml/storage/helper.py:202-205]()

---

