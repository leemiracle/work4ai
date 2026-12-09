<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 3 ModelScope Hub · fetched 2026-11-28 -->

# ModelScope Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/command.md](docs/source/command.md)
- [modelscope/cli/cli.py](modelscope/cli/cli.py)
- [modelscope/cli/download.py](modelscope/cli/download.py)
- [modelscope/cli/scancache.py](modelscope/cli/scancache.py)
- [modelscope/cli/upload.py](modelscope/cli/upload.py)
- [modelscope/hub/api.py](modelscope/hub/api.py)
- [modelscope/hub/cache_manager.py](modelscope/hub/cache_manager.py)
- [modelscope/hub/constants.py](modelscope/hub/constants.py)
- [modelscope/hub/errors.py](modelscope/hub/errors.py)
- [modelscope/hub/file_download.py](modelscope/hub/file_download.py)
- [modelscope/hub/git.py](modelscope/hub/git.py)
- [modelscope/hub/repository.py](modelscope/hub/repository.py)
- [modelscope/hub/snapshot_download.py](modelscope/hub/snapshot_download.py)
- [modelscope/hub/utils/caching.py](modelscope/hub/utils/caching.py)
- [modelscope/hub/utils/utils.py](modelscope/hub/utils/utils.py)
- [modelscope/models/cv/image_try_on/__init__.py](modelscope/models/cv/image_try_on/__init__.py)
- [modelscope/models/cv/image_try_on/generator.py](modelscope/models/cv/image_try_on/generator.py)
- [modelscope/models/cv/image_try_on/landmark.py](modelscope/models/cv/image_try_on/landmark.py)
- [modelscope/models/cv/image_try_on/try_on_infer.py](modelscope/models/cv/image_try_on/try_on_infer.py)
- [modelscope/models/cv/video_depth_estimation/utils/load.py](modelscope/models/cv/video_depth_estimation/utils/load.py)
- [modelscope/msdatasets/utils/__init__.py](modelscope/msdatasets/utils/__init__.py)
- [modelscope/pipelines/cv/image_try_on_pipeline.py](modelscope/pipelines/cv/image_try_on_pipeline.py)
- [modelscope/utils/logger.py](modelscope/utils/logger.py)
- [tests/cli/test_download_cmd.py](tests/cli/test_download_cmd.py)
- [tests/cli/test_scancache_cmd.py](tests/cli/test_scancache_cmd.py)
- [tests/fileio/test_file.py](tests/fileio/test_file.py)
- [tests/hub/test_file_exists.py](tests/hub/test_file_exists.py)
- [tests/hub/test_hub_operation.py](tests/hub/test_hub_operation.py)
- [tests/hub/test_hub_private_files.py](tests/hub/test_hub_private_files.py)
- [tests/hub/test_hub_private_repository.py](tests/hub/test_hub_private_repository.py)
- [tests/hub/test_hub_repository.py](tests/hub/test_hub_repository.py)
- [tests/hub/test_hub_retry.py](tests/hub/test_hub_retry.py)
- [tests/hub/test_hub_revision.py](tests/hub/test_hub_revision.py)
- [tests/hub/test_hub_revision_release_mode.py](tests/hub/test_hub_revision_release_mode.py)
- [tests/hub/test_hub_scan_cache.py](tests/hub/test_hub_scan_cache.py)
- [tests/hub/test_hub_upload.py](tests/hub/test_hub_upload.py)
- [tests/pipelines/test_image_try_on.py](tests/pipelines/test_image_try_on.py)

</details>



ModelScope Hub provides a comprehensive system for downloading, uploading, and managing AI models and datasets from both ModelScope and HuggingFace repositories. It implements a unified interface for repository operations, local caching, authentication, and Git-based version control.

For information about the core pipeline system that uses ModelScope Hub, see [Pipeline System](#2.2). For dataset-specific functionality, see [Dataset System](#4).

## Core Architecture

The ModelScope Hub system centers around the `HubApi` class which provides the primary interface for all repository operations. The system supports both models and datasets, with intelligent caching and multi-source compatibility.

```mermaid
graph TB
    subgraph "Public Interface"
        HubAPI["HubApi"]
        SnapshotDownload["snapshot_download()"]
        FileDownload["model_file_download()"]
        CLI["CLI Commands"]
    end
    
    subgraph "Core Components"
        HubAPI --> Authentication["ModelScopeConfig"]
        HubAPI --> RepositoryOps["Repository Operations"]
        HubAPI --> FileOps["File Operations"]
        
        SnapshotDownload --> HubAPI
        FileDownload --> HubAPI
        CLI --> HubAPI
    end
    
    subgraph "Storage Layer"
        LocalCache["ModelFileSystemCache"]
        TempStorage["Temporary Downloads"]
        GitRepo["Git Repositories"]
    end
    
    subgraph "Remote Sources"
        MSHub["ModelScope Hub"]
        HFHub["HuggingFace Hub"]
        LocalFiles["Local Files"]
    end
    
    FileOps --> LocalCache
    FileOps --> TempStorage
    RepositoryOps --> GitRepo
    
    HubAPI --> MSHub
    HubAPI --> HFHub
    FileOps --> LocalFiles
```

Sources: [modelscope/hub/api.py:90-126](), [modelscope/hub/snapshot_download.py:33-50](), [modelscope/hub/file_download.py:42-51]()

## HubApi Class

The `HubApi` class serves as the central orchestrator for all hub operations, providing methods for authentication, model management, and file operations.

```mermaid
graph LR
    subgraph "HubApi Methods"
        Login["login()"]
        CreateModel["create_model()"]
        GetModel["get_model()"]
        DeleteModel["delete_model()"]
        ListModels["list_models()"]
        GetFiles["get_model_files()"]
        RepoExists["repo_exists()"]
        UploadFile["upload_file()"]
        UploadFolder["upload_folder()"]
    end
    
    subgraph "Internal Systems"
        Session["requests.Session"]
        Headers["HTTP Headers"]
        Cookies["Authentication Cookies"]
        Retry["Retry Logic"]
    end
    
    subgraph "Configuration"
        Endpoint["API Endpoints"]
        UserAgent["User Agent"]
        Timeout["HTTP Timeout"]
        MaxRetries["Max Retries"]
    end
    
    Login --> Cookies
    CreateModel --> Session
    GetModel --> Session
    DeleteModel --> Session
    GetFiles --> Session
    
    Session --> Headers
    Session --> Retry
    Headers --> UserAgent
    Retry --> MaxRetries
    Session --> Timeout
```

Sources: [modelscope/hub/api.py:94-126](), [modelscope/hub/api.py:136-182](), [modelscope/hub/api.py:184-241]()

### Authentication System

Authentication in ModelScope Hub uses token-based authentication with persistent cookie storage:

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Token Storage | `ModelScopeConfig.save_token()` | Persists access tokens locally |
| Cookie Management | `ModelScopeConfig.get_cookies()` | Manages session cookies |
| Login Flow | `HubApi.login()` | Exchanges tokens for session cookies |
| Credential Path | `MODELSCOPE_CREDENTIALS_PATH` | Configurable credential storage location |

The authentication flow automatically handles token refresh and supports both environment variables and explicit token passing.

Sources: [modelscope/hub/api.py:136-182](), [modelscope/hub/constants.py:18-21]()

## Download System

The download system provides both single-file and snapshot downloading capabilities with intelligent caching and resumable downloads.

```mermaid
graph TD
    subgraph "Download Entry Points"
        SnapshotFunc["snapshot_download()"]
        FileFunc["model_file_download()"]
        DatasetFunc["dataset_snapshot_download()"]
    end
    
    subgraph "Internal Download Logic"
        SnapshotFunc --> SnapshotInternal["_snapshot_download()"]
        FileFunc --> RepoFileDownload["_repo_file_download()"]
        DatasetFunc --> SnapshotInternal
        
        SnapshotInternal --> FileListDownload["_download_file_lists()"]
        RepoFileDownload --> DownloadFile["download_file()"]
        FileListDownload --> DownloadFile
    end
    
    subgraph "Download Strategies"
        DownloadFile --> ParallelDownload["parallel_download()"]
        DownloadFile --> HttpGetFile["http_get_model_file()"]
        
        ParallelDownload --> PartDownload["download_part_with_retry()"]
        HttpGetFile --> RetryLogic["Retry with backoff"]
    end
    
    subgraph "Storage Management"
        TempCache["create_temporary_directory_and_cache()"]
        CacheSystem["ModelFileSystemCache"]
        FileIntegrity["file_integrity_validation()"]
    end
    
    DownloadFile --> TempCache
    TempCache --> CacheSystem
    DownloadFile --> FileIntegrity
```

Sources: [modelscope/hub/snapshot_download.py:244-415](), [modelscope/hub/file_download.py:158-290](), [modelscope/hub/file_download.py:434-483]()

### Download Configuration

The download system supports extensive configuration through environment variables and parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `max_workers` | 8 | Concurrent download threads |
| `MODELSCOPE_DOWNLOAD_PARALLELS` | 1 | Parallel download segments |
| `MODELSCOPE_PARALLEL_DOWNLOAD_THRESHOLD_MB` | 500 | Threshold for parallel downloads |
| `API_FILE_DOWNLOAD_RETRY_TIMES` | 5 | Download retry attempts |
| `API_FILE_DOWNLOAD_TIMEOUT` | 60 | HTTP timeout in seconds |

Sources: [modelscope/hub/constants.py:10-27](), [modelscope/hub/file_download.py:434-467]()

## Caching System

ModelScope Hub implements a sophisticated caching system that tracks file metadata, supports integrity validation, and manages storage efficiently.

```mermaid
graph TB
    subgraph "Cache Interface"
        FSCache["FileSystemCache"]
        ModelCache["ModelFileSystemCache"]
    end
    
    subgraph "Cache Metadata"
        KeyFile[".msc - Cached Files Index"]
        MetaFile[".mdl - Model Metadata"]
        VersionFile[".mv - Model Version"]
    end
    
    subgraph "Cache Operations"
        LoadCache["load_cache()"]
        SaveCache["save_cached_files()"]
        ExistsCheck["exists()"]
        PutFile["put_file()"]
        GetFile["get_file_by_path()"]
        RemoveKey["remove_key()"]
    end
    
    subgraph "Integrity Validation"
        HashCheck["Sha256 Validation"]
        FileSize["Size Validation"]
        EnableValidation["MODELSCOPE_ENABLE_DEFAULT_HASH_VALIDATION"]
    end
    
    ModelCache --> KeyFile
    ModelCache --> MetaFile
    ModelCache --> VersionFile
    
    ModelCache --> LoadCache
    ModelCache --> SaveCache
    ModelCache --> ExistsCheck
    ModelCache --> PutFile
    
    ExistsCheck --> HashCheck
    ExistsCheck --> FileSize
    HashCheck --> EnableValidation
```

Sources: [modelscope/hub/utils/caching.py:120-339](), [modelscope/hub/utils/caching.py:260-299]()

### Cache Structure

The local cache follows a hierarchical structure:

```
~/.cache/modelscope/hub/
├── models/
│   └── {owner}/
│       └── {model_name}/
│           ├── .msc          # Cache index
│           ├── .mdl          # Model metadata
│           ├── .mv           # Version info
│           └── {model_files} # Actual files
└── datasets/
    └── {owner}/
        └── {dataset_name}/
            └── {dataset_files}
```

Sources: [modelscope/hub/utils/caching.py:121-149](), [modelscope/utils/file_utils.py:get_model_cache_root]()

## Repository Management

ModelScope Hub provides Git-based repository management for version control and collaboration.

```mermaid
graph LR
    subgraph "Repository Classes"
        Repository["Repository"]
        DatasetRepository["DatasetRepository"]
    end
    
    subgraph "Git Operations"
        GitWrapper["GitCommandWrapper"]
        Clone["clone()"]
        Push["push()"]
        Pull["pull()"]
        Tag["tag_and_push()"]
        AddLFS["add_lfs_type()"]
    end
    
    subgraph "Repository Lifecycle"
        Init["Repository Init"]
        ConfigAuth["config_auth_token()"]
        AddUserInfo["add_user_info()"]
        CommitPush["Commit & Push"]
    end
    
    Repository --> GitWrapper
    DatasetRepository --> GitWrapper
    
    GitWrapper --> Clone
    GitWrapper --> Push
    GitWrapper --> Pull
    GitWrapper --> Tag
    
    Init --> ConfigAuth
    ConfigAuth --> AddUserInfo
    AddUserInfo --> CommitPush
    
    Repository --> AddLFS
```

Sources: [modelscope/hub/repository.py:18-199](), [modelscope/hub/git.py:24-267]()

### Git Integration

The `GitCommandWrapper` class provides a safe interface to Git operations with error handling and authentication:

| Method | Purpose | Key Features |
|--------|---------|--------------|
| `clone()` | Repository cloning | Token injection, branch selection |
| `push()` | Upload changes | Force push support, authentication |
| `add()` | Stage files | Selective or all files |
| `commit()` | Create commits | Message validation |
| `tag()` | Create tags | Annotated tags with messages |
| `config_auth_token()` | Set authentication | OAuth2 token integration |

Sources: [modelscope/hub/git.py:111-140](), [modelscope/hub/git.py:213-230](), [modelscope/hub/git.py:249-266]()

## CLI Interface

The command-line interface provides user-friendly access to all hub operations through structured subcommands.

```mermaid
graph TB
    subgraph "CLI Commands"
        MainCLI["modelscope CLI"]
        DownloadCmd["DownloadCMD"]
        UploadCmd["UploadCMD"]
        LoginCmd["LoginCMD"]
        ScanCacheCmd["ScanCacheCMD"]
        ClearCacheCmd["ClearCacheCMD"]
    end
    
    subgraph "Download Operations"
        DownloadCmd --> SingleFile["Single File Download"]
        DownloadCmd --> MultiFile["Multiple File Download"]
        DownloadCmd --> FullRepo["Full Repository Download"]
        DownloadCmd --> PatternFilter["Pattern Filtering"]
    end
    
    subgraph "Upload Operations"
        UploadCmd --> FileUpload["upload_file()"]
        UploadCmd --> FolderUpload["upload_folder()"]
        UploadCmd --> PatternInclude["Include Patterns"]
        UploadCmd --> PatternExclude["Exclude Patterns"]
    end
    
    subgraph "Cache Management"
        ScanCacheCmd --> CacheInfo["scan_cache_dir()"]
        ClearCacheCmd --> CacheClean["Cache Cleanup"]
    end
    
    MainCLI --> DownloadCmd
    MainCLI --> UploadCmd
    MainCLI --> LoginCmd
    MainCLI --> ScanCacheCmd
```

Sources: [modelscope/cli/cli.py:22-48](), [modelscope/cli/download.py:108-196](), [modelscope/cli/upload.py:98-181]()

### CLI Command Examples

| Command | Syntax | Purpose |
|---------|--------|---------|
| Download Model | `modelscope download --model {model_id}` | Download complete model |
| Download File | `modelscope download --model {model_id} {filename}` | Download single file |
| Upload Folder | `modelscope upload {repo_id} {local_path}` | Upload directory |
| Login | `modelscope login --token {token}` | Authenticate user |
| Scan Cache | `modelscope scan-cache` | Display cache information |

Sources: [modelscope/cli/download.py:28-106](), [modelscope/cli/upload.py:24-96]()

## Error Handling

ModelScope Hub implements comprehensive error handling with specific exception types for different failure scenarios.

```mermaid
graph TB
    subgraph "Base Exceptions"
        NotExistError["NotExistError"]
        RequestError["RequestError"]
        InvalidParameter["InvalidParameter"]
        NotLoginException["NotLoginException"]
    end
    
    subgraph "File Operation Errors"
        FileDownloadError["FileDownloadError"]
        FileIntegrityError["FileIntegrityError"]
        CacheNotFound["CacheNotFound"]
        CorruptedCacheException["CorruptedCacheException"]
    end
    
    subgraph "Git Errors"
        GitError["GitError"]
        NoValidRevisionError["NoValidRevisionError"]
    end
    
    subgraph "HTTP Error Handling"
        HTTPErrorHandler["handle_http_response()"]
        StatusCode404["404 - Not Found"]
        StatusCode403["403 - Forbidden"]
        StatusCode500["500 - Server Error"]
        RetryLogic["Retry with Backoff"]
    end
    
    HTTPErrorHandler --> StatusCode404
    HTTPErrorHandler --> StatusCode403
    HTTPErrorHandler --> StatusCode500
    HTTPErrorHandler --> RetryLogic
```

Sources: [modelscope/hub/errors.py:17-221](), [modelscope/hub/errors.py:105-140]()

### Error Response Patterns

The system provides consistent error handling with automatic retries and user-friendly messages:

| Error Type | Retry Strategy | User Message |
|------------|---------------|--------------|
| Network Timeout | Exponential backoff | "Download failed, retrying..." |
| 404 Not Found | No retry | "Model/dataset does not exist" |
| 403 Forbidden | No retry | "Authentication required" |
| 500 Server Error | Fixed intervals | "Server error, retrying..." |
| File Integrity | Re-download | "File corruption detected" |

Sources: [modelscope/hub/errors.py:105-140](), [modelscope/hub/file_download.py:390-432]()

## Multi-Source Compatibility

ModelScope Hub seamlessly integrates with multiple repository sources while providing a unified interface.

| Feature | ModelScope Hub | HuggingFace Hub | Local Files |
|---------|---------------|-----------------|-------------|
| Authentication | Token-based | Transparent patching | Not required |
| Caching | Full support | Full support | Direct access |
| Git Operations | Native support | Compatible | Manual |
| File Patterns | Glob + regex | Glob patterns | Filesystem |
| Parallel Downloads | Configurable | Configurable | Not applicable |

The system automatically detects the appropriate source and handles protocol differences transparently.

Sources: [modelscope/hub/api.py:317-357](), [modelscope/hub/snapshot_download.py:297-300]()

---

