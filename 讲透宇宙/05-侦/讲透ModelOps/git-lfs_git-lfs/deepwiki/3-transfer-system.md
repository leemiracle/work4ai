<!-- source: DeepWiki mcp.deepwiki.com · repo git-lfs/git-lfs · page 3 Transfer System · fetched 2026-11-28 -->

# Transfer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [creds/creds.go](creds/creds.go)
- [creds/creds_test.go](creds/creds_test.go)
- [errors/types.go](errors/types.go)
- [lfsapi/auth.go](lfsapi/auth.go)
- [lfsapi/auth_test.go](lfsapi/auth_test.go)
- [lfsapi/client.go](lfsapi/client.go)
- [lfsapi/lfsapi.go](lfsapi/lfsapi.go)
- [lfshttp/standalone/standalone.go](lfshttp/standalone/standalone.go)
- [t/t-credentials-protect.sh](t/t-credentials-protect.sh)
- [tq/adapterbase.go](tq/adapterbase.go)
- [tq/api.go](tq/api.go)
- [tq/api_test.go](tq/api_test.go)
- [tq/basic_download.go](tq/basic_download.go)
- [tq/basic_upload.go](tq/basic_upload.go)
- [tq/custom.go](tq/custom.go)
- [tq/custom_test.go](tq/custom_test.go)
- [tq/manifest.go](tq/manifest.go)
- [tq/manifest_test.go](tq/manifest_test.go)
- [tq/ssh.go](tq/ssh.go)
- [tq/transfer.go](tq/transfer.go)
- [tq/transfer_queue.go](tq/transfer_queue.go)
- [tq/transfer_queue_test.go](tq/transfer_queue_test.go)
- [tq/transfer_test.go](tq/transfer_test.go)
- [tq/tus_upload.go](tq/tus_upload.go)

</details>



The Transfer System in Git LFS is responsible for efficiently transferring large files between local repositories and remote storage. It handles the complex tasks of uploading and downloading large objects, including authentication, concurrency management, retry logic, progress reporting, and supporting multiple transfer protocols.

For information about how Git LFS integrates with Git, see [Git Integration](#4). For details on how Git LFS formats and processes pointers, see [Pointer System](#4.1).

## Architecture Overview

The Transfer System is built around the `TransferQueue`, which orchestrates the entire transfer process. It interfaces with the Batch API to obtain transfer URLs and authentication details, then delegates the actual transfers to specialized adapters.

```mermaid
graph TD
    subgraph "Core Components"
        TQ["TransferQueue"]
        Manifest["Manifest"]
        BatchClient["BatchClient"]
    end
    
    subgraph "Transfer Adapters"
        BasicDownload["basicDownloadAdapter"]
        BasicUpload["basicUploadAdapter"]
        TusUpload["tusUploadAdapter"]
        CustomAdapter["customAdapter"]
        SSHAdapter["SSHAdapter"]
    end
    
    subgraph "Supporting Systems"
        API["LFS API Client"]
        Auth["Authentication"]
        Creds["Credential System"]
    end
    
    CLI["Git LFS Command"] --> TQ
    TQ --> Manifest
    TQ --> BatchClient
    Manifest --> BasicDownload
    Manifest --> BasicUpload
    Manifest --> TusUpload
    Manifest --> CustomAdapter
    Manifest --> SSHAdapter
    
    BatchClient --> API
    API --> Auth
    Auth --> Creds
    
    BasicDownload --> API
    BasicUpload --> API
    TusUpload --> API
    SSHAdapter --> SSH["SSH Client"]
```

Sources: [tq/transfer_queue.go](), [tq/manifest.go](), [tq/api.go]()

## Transfer Queue

The `TransferQueue` is the central orchestrator for all transfers in Git LFS. It manages:

1. Collecting transfers into batches for efficiency
2. Getting transfer information from the server through the Batch API
3. Selecting appropriate transfer adapters
4. Managing worker concurrency
5. Handling retries with exponential backoff
6. Reporting progress

```mermaid
graph TD
    subgraph "Transfer Queue Flow"
        Add["Add(transfer)"] --> Remember["remember(transfer)"]
        Add --> Incoming["incoming channel"]
        Incoming --> CollectBatches["collectBatches()"]
        CollectBatches --> EnqueueBatch["enqueueAndCollectRetriesFor(batch)"]
        EnqueueBatch --> BatchAPI["Batch API Request"]
        BatchAPI --> SelectAdapter["useAdapter(name)"]
        EnqueueBatch --> AddToAdapter["addToAdapter(transfers)"]
        AddToAdapter --> Adapter["Selected Adapter"]
        Adapter --> Results["TransferResults"]
        Results --> HandleResult["handleTransferResult()"]
        HandleResult -->|"Success"| Complete["Mark Complete"]
        HandleResult -->|"Error"| Retry["Retry Logic"]
        Retry -->|"Can Retry"| Incoming
        Retry -->|"Cannot Retry"| Error["Error Handling"]
    end
```

The key elements of `TransferQueue` include:

- **Batching**: Groups transfers for efficiency via the `collectBatches` method
- **Worker Pool**: Manages concurrent transfers (default: 8)
- **Retry Mechanism**: Implements exponential backoff with configurable limits
- **Progress Reporting**: Reports progress through callbacks

Sources: [tq/transfer_queue.go:184-215](), [tq/transfer_queue.go:437-505](), [tq/transfer_queue.go:541-689]()

## Transfer Adapters

The Transfer System supports multiple transfer protocols through its adapter architecture. All adapters implement the `Adapter` interface:

```mermaid
classDiagram
    class Adapter {
        <<interface>>
        +Name() string
        +Direction() Direction
        +Begin(cfg AdapterConfig, cb ProgressCallback) error
        +Add(transfers []*Transfer) chan TransferResult
        +End()
    }
    
    class adapterBase {
        +name string
        +direction Direction
        +transferImpl transferImplementation
        +Begin()
        +Add()
        +End()
        +worker()
    }
    
    class basicDownloadAdapter {
        +DoTransfer()
        +download()
    }
    
    class basicUploadAdapter {
        +DoTransfer()
    }
    
    class tusUploadAdapter {
        +DoTransfer()
    }
    
    class customAdapter {
        +path string
        +args string
        +DoTransfer()
        +exchangeMessage()
    }
    
    class SSHAdapter {
        +DoTransfer()
        +upload()
        +download()
    }
    
    Adapter <|.. adapterBase
    adapterBase <|-- basicDownloadAdapter
    adapterBase <|-- basicUploadAdapter
    adapterBase <|-- tusUploadAdapter
    adapterBase <|-- customAdapter
    adapterBase <|-- SSHAdapter
```

The system includes the following built-in adapters:

1. **Basic**: Simple HTTP transfers using standard GET/PUT operations
2. **TUS**: Resumable uploads using the TUS protocol
3. **Custom**: External process-based transfers for extensibility
4. **SSH**: Git LFS SSH protocol for direct SSH transfers

Sources: [tq/transfer.go:223-253](), [tq/adapterbase.go:20-35](), [tq/basic_download.go:19-22](), [tq/basic_upload.go:23-26](), [tq/tus_upload.go:20-23](), [tq/custom.go:24-31](), [tq/ssh.go:151-155]()

## Transfer Process

A typical transfer follows this sequence:

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant TQ as "TransferQueue"
    participant Batch as "BatchClient"
    participant Server as "LFS Server"
    participant Adapter as "Transfer Adapter"
    
    Client->>TQ: Add(transfer)
    TQ->>TQ: Collect into batch
    TQ->>Batch: Batch(transfers)
    Batch->>Server: POST /objects/batch
    Server-->>Batch: URLs, auth info, actions
    Batch-->>TQ: BatchResponse
    TQ->>TQ: Select adapter
    TQ->>Adapter: Add(transfers)
    Adapter->>Server: Transfer data
    Server-->>Adapter: Response
    Adapter-->>TQ: TransferResult
    TQ-->>Client: Complete via Watch channel
```

### Upload Process

1. Client adds transfers to the queue with `Add()`
2. Queue collects transfers into batches
3. Queue gets upload URLs from the server via `Batch()`
4. Queue selects an appropriate adapter
5. Adapter uploads objects using the provided URLs
6. Queue verifies uploads and reports completion

### Download Process

1. Client adds transfers to the queue with `Add()`
2. Queue collects transfers into batches
3. Queue gets download URLs from the server via `Batch()`
4. Queue selects an appropriate adapter
5. Adapter downloads objects using the provided URLs
6. Queue verifies downloads and updates the local cache
7. Queue moves objects to their final location

Sources: [tq/transfer_queue.go:357-390](), [tq/api.go:45-56](), [tq/transfer_queue.go:699-739]()

## Batch API

The Batch API is central to the transfer process, allowing the client to efficiently request transfer information for multiple objects at once:

```mermaid
graph TD
    subgraph "batchRequest"
        Operation["operation: upload/download"]
        Objects["objects: array of transfers"]
        Adapters["transfers: available adapters"]
    end
    
    subgraph "BatchResponse"
        ResObjects["objects: array with actions"]
        ResAdapter["transfer: selected adapter"]
    end
    
    BatchClient["BatchClient"] --> BatchRequest["POST /objects/batch"]
    BatchRequest --> BatchResponse["Process response"]
    BatchResponse --> HandleObjects["Process object actions"]
```

The Batch API provides several key benefits:

- Groups multiple objects into a single request to reduce connection overhead
- Allows the server to select the optimal transfer adapter
- Provides authentication information for all transfers
- Returns object-specific URLs and actions

Sources: [tq/api.go:38-56](), [tq/api.go:68-120]()

## Retry Mechanism

Git LFS includes a sophisticated retry system for handling transient failures:

```mermaid
graph TD
    Error["Transfer Error"] --> IsRetriable{"Is Retriable?"}
    IsRetriable -->|"Yes"| UnderLimit{"Under Retry Limit?"}
    IsRetriable -->|"No"| Fail["Fail Transfer"]
    
    UnderLimit -->|"Yes"| Delay["Calculate Delay"]
    UnderLimit -->|"No"| Fail
    
    Delay --> ScheduleRetry["Schedule Retry"]
    ScheduleRetry --> RetryQueue["Retry Queue"]
    RetryQueue --> ProcessBatch["Process in Next Batch"]
```

The retry system includes:

- **Exponential Backoff**: Base delay doubles with each retry (starting at 250ms)
- **Maximum Retries**: Configurable maximum retry count (default: 8)
- **Maximum Delay**: Configurable maximum delay between retries (default: 10s)
- **Server-Controlled Delays**: Supports Retry-After headers
- **Error Classification**: Different handling for different error types

Sources: [tq/transfer_queue.go:23-82](), [tq/transfer_queue.go:799-1051](), [errors/types.go:177-204]()

## Authentication

The transfer system integrates with Git LFS's authentication system to securely access remote repositories:

```mermaid
graph TD
    Request["Transfer Request"] --> NeedsAuth{"Needs Auth?"}
    NeedsAuth -->|"Yes"| GetCreds["Get Credentials"]
    NeedsAuth -->|"No"| Execute["Execute Transfer"]
    
    GetCreds --> CredSources["Credential Sources"]
    CredSources --> Netrc["Netrc File"]
    CredSources --> GitCred["Git Credential"]
    CredSources --> Cache["Credential Cache"]
    CredSources --> AskPass["Git AskPass"]
    
    Netrc --> SetAuth["Set Auth Header"]
    GitCred --> SetAuth
    Cache --> SetAuth
    AskPass --> SetAuth
    
    SetAuth --> Execute
    Execute --> Result{"Success?"}
    
    Result -->|"Yes"| ApproveCreds["Approve Credentials"]
    Result -->|"No"| RejectCreds["Reject Credentials"]
```

The authentication process:

1. Checks if authentication is needed for the request
2. Uses various credential sources to obtain credentials
3. Sets appropriate authorization headers
4. Approves or rejects credentials based on the response
5. Caches successful credentials for reuse

Sources: [lfsapi/auth.go:25-43](), [lfsapi/auth.go:70-104](), [creds/creds.go:19-36](), [creds/creds.go:133-185]()

## Manifest

The `Manifest` manages available transfer adapters and their configuration:

```mermaid
graph TD
    subgraph "Manifest"
        Config["Configuration"]
        AdapterReg["Adapter Registry"]
        Factory["Adapter Factory"]
    end
    
    Config --> MaxRetries["maxRetries"]
    Config --> MaxDelay["maxRetryDelay"]
    Config --> Concurrency["concurrentTransfers"]
    Config --> BasicOnly["basicTransfersOnly"]
    
    AdapterReg --> DownloadAdapters["downloadAdapterFuncs"]
    AdapterReg --> UploadAdapters["uploadAdapterFuncs"]
    
    Factory --> NewAdapter["NewAdapter()"]
    Factory --> NewAdapterOrDefault["NewAdapterOrDefault()"]
    
    External["External Config"] --> Config
    NewAdapter --> AdapterReg
    NewAdapterOrDefault --> AdapterReg
```

The `Manifest` provides:

- Registration of transfer adapters
- Configuration of transfer parameters
- Selection of appropriate adapters
- Creation of adapter instances

Sources: [tq/manifest.go:20-38](), [tq/manifest.go:129-148](), [tq/manifest.go:296-337]()

## Configuration

The Transfer System is highly configurable through Git config:

| Configuration | Default | Description |
|---------------|---------|-------------|
| `lfs.concurrenttransfers` | 8 | Number of concurrent transfers |
| `lfs.basictransfersonly` | false | Use only basic HTTP adapter |
| `lfs.transfer.maxretries` | 8 | Maximum number of retries per object |
| `lfs.transfer.maxretrydelay` | 10 | Maximum retry delay in seconds |
| `lfs.tustransfers` | false | Enable TUS protocol for uploads |
| `lfs.customtransfer.<name>.path` | - | Path to custom transfer adapter |
| `lfs.customtransfer.<name>.args` | - | Arguments for custom adapter |
| `lfs.customtransfer.<name>.concurrent` | true | Whether adapter supports concurrency |
| `lfs.customtransfer.<name>.direction` | both | Transfer direction (upload, download, both) |
| `lfs.standalonetransferagent` | - | Custom transfer adapter for all transfers |

Sources: [tq/manifest.go:187-261](), [tq/custom.go:354-399]()

## Custom Transfer Adapters

Git LFS supports custom transfer adapters for extending its capabilities:

```mermaid
sequenceDiagram
    participant LFS as "Git LFS"
    participant Custom as "Custom Adapter"
    
    LFS->>Custom: init {"event":"init","operation":"download","remote":"origin","concurrent":true}
    Custom-->>LFS: {"event":"init"}
    
    LFS->>Custom: download {"event":"download","oid":"abc123","size":123,"action":{...}}
    Custom-->>LFS: {"event":"progress","oid":"abc123","bytesSoFar":50,"bytesSinceLast":50}
    Custom-->>LFS: {"event":"complete","oid":"abc123","path":"/tmp/file"}
    
    LFS->>Custom: terminate {"event":"terminate"}
```

Custom adapters:
- Are external processes that communicate via line-delimited JSON
- Can implement any transfer protocol
- Can provide progress updates
- Have a defined lifecycle (init, transfer, terminate)

Sources: [tq/custom.go:64-110](), [tq/custom.go:259-340]()

## Basic HTTP Adapter Implementation

The basic HTTP adapters implement straightforward HTTP transfers:

### Download

The `basicDownloadAdapter` works as follows:
1. Creates a temporary file to save the download
2. Attempts to resume a partial download if possible
3. Makes an HTTP request with Range header if resuming
4. Streams the download to a temporary file
5. Verifies the SHA-256 hash of the downloaded content
6. Moves the file to its final location

### Upload

The `basicUploadAdapter` works as follows:
1. Opens the file to upload
2. Sets appropriate headers (Content-Length, Content-Type)
3. Streams the file content to the server
4. Handles authentication if needed
5. Verifies the upload was successful

Sources: [tq/basic_download.go:40-263](), [tq/basic_upload.go:44-156]()

## Performance Considerations

The Transfer System includes several optimizations:

1. **Batch Processing**: Reduces API overhead by grouping transfers
2. **Concurrency**: Parallel transfers with configurable limits
3. **Sorting**: Processes smallest objects first to maximize throughput (see `batch.Less` and `batch.Swap`)
4. **Resumable Transfers**: Can resume interrupted downloads
5. **Worker Pooling**: Reuses connections and resources
6. **Retry Management**: Exponential backoff with configurable limits
7. **Credential Caching**: Reduces authentication overhead

Sources: [tq/transfer_queue.go:84-139](), [tq/transfer_queue.go:437-505](), [tq/basic_download.go:40-157]()

## Error Handling

The Transfer System includes sophisticated error handling:

1. **Retriable Errors**: Automatically retried with backoff
2. **Authentication Errors**: Prompt for credentials and retry
3. **Rate Limiting**: Respect server-provided `Retry-After` headers
4. **Corruption Detection**: Verify object integrity after transfer
5. **Non-existence Errors**: Report clearly when objects don't exist

Sources: [tq/transfer_queue.go:1020-1051](), [errors/types.go:177-204]()

## Integration with Other Git LFS Components

The Transfer System integrates with several other Git LFS components:

1. **Command Line Interface**: Commands like `fetch`, `push`, and `pull` use the Transfer System
2. **Pointer System**: Translates between pointers and actual content using the Transfer System
3. **Filter Process**: Uses the Transfer System during smudge operations
4. **Progress Reporting**: Reports transfer progress to the user interface
5. **Locking System**: Verifies locks before transfers

The Transfer System is central to Git LFS's ability to efficiently manage large files while keeping the Git repository lightweight.

Sources: [tq/transfer_queue.go:302-334]()

---

