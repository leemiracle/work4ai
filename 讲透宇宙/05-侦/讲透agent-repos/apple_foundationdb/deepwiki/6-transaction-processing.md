<!-- source: DeepWiki mcp.deepwiki.com · repo apple/foundationdb · page 6 Transaction Processing · fetched 2026-11-19 -->

# Transaction Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [design/AI-generated/subsystem_10_ratekeeper.md](design/AI-generated/subsystem_10_ratekeeper.md)
- [documentation/sphinx/source/rangelock.rst](documentation/sphinx/source/rangelock.rst)
- [fdbcli/RangeLockCommand.cpp](fdbcli/RangeLockCommand.cpp)
- [fdbclient/include/fdbclient/RangeLock.h](fdbclient/include/fdbclient/RangeLock.h)
- [fdbrpc/include/fdbrpc/TimedRequest.h](fdbrpc/include/fdbrpc/TimedRequest.h)
- [fdbserver/commitproxy/CMakeLists.txt](fdbserver/commitproxy/CMakeLists.txt)
- [fdbserver/commitproxy/CommitProxyServer.cpp](fdbserver/commitproxy/CommitProxyServer.cpp)
- [fdbserver/commitproxy/ProxyCommitData.h](fdbserver/commitproxy/ProxyCommitData.h)
- [fdbserver/grvproxy/GrvProxyServer.cpp](fdbserver/grvproxy/GrvProxyServer.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.cpp](fdbserver/grvproxy/GrvQueueDelay.cpp)
- [fdbserver/grvproxy/GrvQueueDelay.h](fdbserver/grvproxy/GrvQueueDelay.h)
- [fdbserver/grvproxy/GrvQueueDelayTests.cpp](fdbserver/grvproxy/GrvQueueDelayTests.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.cpp](fdbserver/grvproxy/GrvTransactionRateInfo.cpp)
- [fdbserver/grvproxy/GrvTransactionRateInfo.h](fdbserver/grvproxy/GrvTransactionRateInfo.h)
- [fdbserver/logsystem/ApplyMetadataMutation.cpp](fdbserver/logsystem/ApplyMetadataMutation.cpp)
- [fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h](fdbserver/logsystem/include/fdbserver/logsystem/ApplyMetadataMutation.h)
- [fdbserver/ratekeeper/RkTagThrottleCollection.cpp](fdbserver/ratekeeper/RkTagThrottleCollection.cpp)
- [fdbserver/ratekeeper/TagThrottler.cpp](fdbserver/ratekeeper/TagThrottler.cpp)
- [fdbserver/resolver/Resolver.cpp](fdbserver/resolver/Resolver.cpp)
- [fdbserver/sequencer/ResolutionBalancer.cpp](fdbserver/sequencer/ResolutionBalancer.cpp)

</details>



This document provides a technical overview of how transactions are processed in FoundationDB (FDB). It covers the complete lifecycle of a transaction from client submission through resolution, logging, and commitment.

## Overview of Transaction Processing

FoundationDB provides ACID (Atomicity, Consistency, Isolation, Durability) transactions over a distributed key-value store. Transaction processing involves several system components working together to ensure these properties are maintained while achieving high performance and fault tolerance.

A typical transaction in FoundationDB goes through the following phases:
1. **Client transaction preparation**: The client collects reads and writes in a transaction
2. **Version assignment**: Get a read version for the transaction
3. **Commit submission**: The transaction is submitted to the cluster for commit
4. **Resolution**: Detect and resolve conflicts with other transactions
5. **Logging**: Write mutations to transaction logs for durability
6. **Completion**: Return results to client and update storage servers

The diagram below illustrates the high-level transaction flow through the system:

```mermaid
flowchart LR
    Client["Client"]
    NativeAPI["NativeAPI"]
    CommitProxy["CommitProxyServer"]
    GRVProxy["GRV Proxy"]
    Master["MasterServer"]
    Resolver["Resolver"]
    TLog["TLogServer"]
    SS["StorageServer"]
    
    Client -->|"1. Begin transaction"| NativeAPI
    NativeAPI -->|"2. GetReadVersionRequest"| GRVProxy
    GRVProxy -->|"3. GetCommitVersionRequest"| Master
    Master -->|"4. GetCommitVersionReply"| GRVProxy
    GRVProxy -->|"5. Return read version"| NativeAPI
    
    Client -->|"6. Read/Write operations"| NativeAPI
    NativeAPI -->|"7. GetValueRequest/GetRangeRequest"| SS
    SS -->|"8. Return data"| NativeAPI
    
    Client -->|"9. Commit transaction"| NativeAPI
    NativeAPI -->|"10. CommitTransactionRequest"| CommitProxy
    CommitProxy -->|"11. GetCommitVersionRequest"| Master
    Master -->|"12. GetCommitVersionReply"| CommitProxy
    CommitProxy -->|"13. ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"14. ResolveTransactionBatchReply"| CommitProxy
    CommitProxy -->|"15. TLogCommitRequest"| TLog
    TLog -->|"16. TLogCommitReply"| CommitProxy
    CommitProxy -->|"17. CommitTransactionReply"| NativeAPI
    NativeAPI -->|"18. Transaction complete"| Client
    
    TLog -.->|"19. Update via peek/pop"| SS
```

Sources: [fdbserver/CommitProxyServer.cpp:376-484](), [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/resolver/Resolver.cpp:125-452](), [fdbserver/TLogServer.actor.cpp:100-703]()

## Commit Proxy Server

The Commit Proxy is a central component in transaction processing, responsible for:
1. Batching client transactions for efficiency
2. Getting commit versions from the Master
3. Sending transactions to Resolvers for conflict detection
4. Committing transactions to Transaction Logs (TLogs)
5. Processing special system metadata

For details, see [Commit Proxy](#6.1).

### Transaction Batching

To improve performance, the Commit Proxy batches multiple client transactions together before processing them:

```mermaid
flowchart TD
    Client1["Client 1"]
    Client2["Client 2"]
    Client3["Client 3"]
    CommitProxy["CommitProxyServer"]
    Master["MasterServer"]
    Resolver["Resolver"]
    TLog["TLogServer"]
    
    Client1 -->|"CommitTransactionRequest"| CommitProxy
    Client2 -->|"CommitTransactionRequest"| CommitProxy
    Client3 -->|"CommitTransactionRequest"| CommitProxy
    
    subgraph "commitBatcher function"
        CommitProxy -->|"Form batch"| Batch["Transaction Batch"]
    end
    
    Batch -->|"GetCommitVersionRequest"| Master
    Master -->|"GetCommitVersionReply"| Batch
    Batch -->|"ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"ResolveTransactionBatchReply"| Batch
    Batch -->|"TLogCommitRequest"| TLog
    TLog -->|"TLogCommitReply"| Batch
    
    Batch -->|"Results"| CommitProxy
    CommitProxy -->|"CommitTransactionReply"| Client1
    CommitProxy -->|"CommitTransactionReply"| Client2
    CommitProxy -->|"CommitTransactionReply"| Client3
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:376-484]()

The batching algorithm is implemented in the `commitBatcher` function, which collects transactions until:
- A maximum batch size is reached (`SERVER_KNOBS->COMMIT_TRANSACTION_BATCH_COUNT_MAX`)
- A maximum time interval has elapsed (`SERVER_KNOBS->MAX_COMMIT_BATCH_INTERVAL`)
- The memory limit for batches is reached (`SERVER_KNOBS->COMMIT_BATCHES_MEM_BYTES_LIMIT`)

### Commit Process Flow

The Commit Proxy handles transactions through several processing stages:

1. **Batch Preparation** - Collection of transactions into a batch by `commitBatcher`
2. **Pre-resolution** - Preparing transactions for conflict resolution in `preresolutionProcessing`
3. **Resolution** - Sending transactions to Resolvers for conflict detection
4. **Post-resolution** - Processing the resolution results in `postResolution`
5. **Transaction Logging** - Sending mutations to Transaction Logs via `tlogCommit`
6. **Client Reply** - Sending results back to clients

```mermaid
sequenceDiagram
    participant Client
    participant CommitProxy as "CommitProxyServer"
    participant Master as "MasterServer"
    participant Resolver
    participant TLog as "TLogServer"
    
    Client->>CommitProxy: CommitTransactionRequest
    
    Note over CommitProxy: commitBatcher collects transactions
    
    CommitProxy->>Master: GetCommitVersionRequest
    Master->>CommitProxy: GetCommitVersionReply
    
    Note over CommitProxy: preresolutionProcessing
    
    CommitProxy->>Resolver: ResolveTransactionBatchRequest
    Resolver->>CommitProxy: ResolveTransactionBatchReply
    
    Note over CommitProxy: postResolution processing
    
    CommitProxy->>TLog: TLogCommitRequest
    TLog->>CommitProxy: TLogCommitReply
    
    CommitProxy->>Client: CommitTransactionReply
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:618-714](), [fdbserver/commitproxy/CommitProxyServer.cpp:946-1012](), [fdbserver/commitproxy/CommitProxyServer.cpp:2655-2695]()

## Resolver and Conflict Detection

Resolvers detect conflicts between concurrent transactions by checking for overlapping read-write and write-write conflict ranges. For details, see [Resolver](#6.2).

### Conflict Detection Process

1. Each transaction specifies read and write conflict ranges
2. The Resolver maintains a `ConflictSet` data structure to track recent writes by version
3. For each transaction in a batch, the Resolver checks if its read conflict ranges overlap with any write conflict ranges from other transactions at higher versions
4. If a conflict is detected, the transaction is marked as conflicted

```mermaid
flowchart LR
    subgraph "Resolver"
        ConflictSet["ConflictSet"]
        TransactionBatch["ResolveTransactionBatchRequest"]
        
        TransactionBatch -->|"resolveBatch"| ConflictBatch["ConflictBatch"]
        ConflictBatch -->|"detectConflicts"| ConflictSet
        ConflictSet -->|"Resolution results"| Results["ResolveTransactionBatchReply"]
    end
    
    CommitProxy["CommitProxyServer"] -->|"ResolveTransactionBatchRequest"| Resolver
    Resolver -->|"ResolveTransactionBatchReply"| CommitProxy
    
    Results -->|"committed/conflicted/too old"| Response["Transaction Status"]
```

Sources: [fdbserver/resolver/Resolver.cpp:222-452](), [fdbserver/ConflictSet.h]()

The Resolver's main function is `resolveBatch`, which:
1. Receives a batch of transactions from the Commit Proxy
2. For each transaction, extracts read and write conflict ranges
3. Uses a `ConflictBatch` object to detect conflicts against the `ConflictSet`
4. Classifies each transaction as committed, conflicted, or too old
5. Updates the `ConflictSet` with new write conflict ranges from committed transactions
6. Returns the results to the Commit Proxy

The Resolver also handles special state transactions that modify system metadata, which are processed separately from normal transactions.

## Transaction Logs (TLogs)

Transaction Logs provide durability for committed transactions by persistently storing mutations before they are applied to Storage Servers.

### TLog Operation

1. Commit Proxy sends mutation data to TLogs via `tlogCommit`
2. TLogs write the mutations to disk using `TLogQueue`
3. TLogs acknowledge successful writes to the Commit Proxy
4. Storage Servers later pull mutations from TLogs using peek/pop operations

```mermaid
flowchart TD
    CommitProxy["CommitProxyServer"]
    
    subgraph "LogSystem"
        TLog1["TLogServer 1"]
        TLog2["TLogServer 2"]
        TLog3["TLogServer 3"]
        LogAdapter["LogSystemDiskQueueAdapter"]
    end
    
    StorageServer1["StorageServer 1"]
    StorageServer2["StorageServer 2"]
    
    CommitProxy -->|"TLogCommitRequest"| LogAdapter
    LogAdapter -->|"TLogQueueEntry"| TLog1
    LogAdapter -->|"TLogQueueEntry"| TLog2
    LogAdapter -->|"TLogQueueEntry"| TLog3
    
    TLog1 -->|"Write to TLogQueue"| Disk1["Disk Queue 1"]
    TLog2 -->|"Write to TLogQueue"| Disk2["Disk Queue 2"]
    TLog3 -->|"Write to TLogQueue"| Disk3["Disk Queue 3"]
    
    StorageServer1 -.->|"TLogPeekRequest/TLogPopRequest"| TLog1
    StorageServer1 -.->|"TLogPeekRequest/TLogPopRequest"| TLog2
    StorageServer2 -.->|"TLogPeekRequest/TLogPopRequest"| TLog2
    StorageServer2 -.->|"TLogPeekRequest/TLogPopRequest"| TLog3
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:2655-2695](), [fdbserver/TLogServer.actor.cpp:100-197](), [fdbserver/logsystem/LogSystemDiskQueueAdapter.h]()

The Commit Proxy uses a `LogPushData` object to accumulate mutations that need to be written to TLogs. It then calls `tlogCommit` to send the mutations to the log system. The `TLogServer` processes these requests and stores the mutations in a `TLogQueue`, which is backed by a durable disk queue.

Each `TLogQueueEntry` contains:
- A unique ID
- The version number
- The known committed version
- The actual mutation data

Storage Servers later retrieve these mutations by sending `TLogPeekRequest` messages to the TLogs and tracking which data they've already consumed with `TLogPopRequest` messages.

## Special Transaction Types and System State

FoundationDB handles several special transaction types that affect system state:

### Metadata Mutations

Metadata mutations update system metadata stored in special key ranges prefixed with `\xff`. These mutations require special handling:

1. They may affect system configuration
2. Some require immediate effect on the Commit Proxy's internal state
3. Others need to be propagated to all servers that need to know about the changes

```mermaid
flowchart TD
    subgraph "Metadata Mutation Types"
        KeyServer["KeyServer Mutations \xff/keyServers/"]
        ServerTag["Server Tag Mutations \xff/serverTag/"]
        ServerKeys["Server Keys Mutations \xff/serverKeys/"]
        ConfigKeys["Configuration Keys Mutations \xff/conf/"]
        CacheMutation["Cache-related Mutations"]
        TSSMapping["TSS Mapping Mutations \xff/tss/"]
        TenantMap["Tenant Mapping \xff/tenant/"]
    end
    
    Transaction["CommitTransactionRequest"] -->|"contains"| MetadataMutation["isMetadataMutation()"]
    MetadataMutation -->|"classified in"| ApplyMetadataMutationsImpl["ApplyMetadataMutationsImpl"]
    ApplyMetadataMutationsImpl -->|"processes"| KeyServer
    ApplyMetadataMutationsImpl -->|"processes"| ServerTag
    ApplyMetadataMutationsImpl -->|"processes"| ServerKeys
    ApplyMetadataMutationsImpl -->|"processes"| ConfigKeys
    ApplyMetadataMutationsImpl -->|"processes"| CacheMutation
    ApplyMetadataMutationsImpl -->|"processes"| TSSMapping
    ApplyMetadataMutationsImpl -->|"processes"| TenantMap
    
    KeyServer -->|"updates"| KeyInfo["keyInfo in ProxyCommitData"]
    ServerTag -->|"updates"| TagAssignment["Server Tag Assignment"]
    ServerKeys -->|"updates"| KeyOwnership["Key Ownership"]
    ConfigKeys -->|"may trigger"| ConfigChange["confChange flag"]
    TenantMap -->|"updates"| TenantMapping["tenantMap in ProxyCommitData"]
```

Sources: [fdbserver/logsystem/ApplyMetadataMutation.cpp:52-623](), [fdbclient/SystemData.cpp:20-280](), [fdbclient/SystemData.h:92-130]()

### Transaction State Handling

State transactions update system state information. These are processed differently from normal transactions:

1. They are identified during batch processing in `preresolutionProcessing`
2. Their mutations are applied to both the transaction state store and the in-memory state
3. They may trigger configuration changes that affect the entire cluster

```mermaid
flowchart TD
    ClientTransaction["CommitTransactionRequest"]
    
    ClientTransaction -->|"identified in"| PreResolution["preresolutionProcessing"]
    PreResolution -->|"marks as"| StateTxn["txnStateTransactions"]
    PreResolution -->|"or"| NormalTxn["Normal Transaction"]
    
    StateTxn -->|"processed by"| ApplyMetadata["ApplyMetadataMutationsImpl"]
    ApplyMetadata -->|"updates"| TxnStateStore["txnStateStore (IKeyValueStore)"]
    ApplyMetadata -->|"updates"| InMemoryState["ProxyCommitData state"]
    ApplyMetadata -->|"may set"| ConfigChange["confChange flag"]
    
    NormalTxn -->|"processed by"| StandardCommit["Standard Commit Path"]
```

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:211-265](), [fdbserver/logsystem/ApplyMetadataMutation.cpp:52-204](), [fdbserver/commitproxy/ProxyCommitData.h:199-604]()

## Master Server and Version Assignment

The Master Server is responsible for assigning versions to transactions, which is crucial for maintaining consistency and ordering in the database. For details, see [Master Server](#6.3).

### Version Assignment Process

1. GRV Proxies request read versions from the Master
2. Commit Proxies request commit versions from the Master
3. The Master ensures versions are monotonically increasing
4. The Master tracks the latest committed version

```mermaid
flowchart TD
    subgraph "MasterServer"
        Version["version (current version)"]
        LastVersionTime["lastVersionTime"]
        LiveCommittedVersion["liveCommittedVersion"]
        ReferenceVersion["referenceVersion"]
    end
    
    GRVProxy["GRV Proxy"] -->|"GetReadVersionRequest"| GetReadVersion["getVersion()"]
    CommitProxy["CommitProxyServer"] -->|"GetCommitVersionRequest"| GetCommitVersion["getVersion()"]
    
    GetReadVersion -->|"reads"| Version
    GetCommitVersion -->|"reads/updates"| Version
    
    GetReadVersion -->|"uses"| LastVersionTime
    GetCommitVersion -->|"uses/updates"| LastVersionTime
    
    GetReadVersion -->|"returns"| ReadVersionReply["GetReadVersionReply"]
    GetCommitVersion -->|"returns"| CommitVersionReply["GetCommitVersionReply"]
    
    TLog["TLogServer"] -->|"ReportRawCommittedVersionRequest"| UpdateLiveCommitted["updateLiveCommittedVersion()"]
    UpdateLiveCommitted -->|"updates"| LiveCommittedVersion
    
    FigureVersion["figureVersion()"] -->|"calculates next version using"| ReferenceVersion
```

Sources: [fdbserver/masterserver.actor.cpp:133-235](), [fdbserver/MasterData.actor.h]()

The Master uses the `figureVersion` function to calculate the next version, which takes into account:
- The current version
- The current time
- A reference version (if available)
- The desired version increment
- Rate limiting parameters

### Version Reporting

TLog servers report committed versions back to the Master, which updates its `liveCommittedVersion`. This allows the Master to track which versions have been durably committed to the transaction logs.

## GRV Proxy and Ratekeeper

The GRV Proxy is responsible for assigning read versions to client transactions and implementing rate limiting to prevent system overload. For details, see [GRV Proxy and Ratekeeper](#6.4).

### Read Version Assignment

The `GrvProxyServer` handles `GetReadVersionRequest` messages from clients. It coordinates with the Master to obtain a new read version, ensuring that transactions operate on a consistent snapshot of the database. The `GrvTransactionRateInfo` class manages the rate at which read versions are issued.

```mermaid
flowchart TD
    Client["Client"]
    GrvProxy["GrvProxyServer"]
    Master["MasterServer"]
    RateInfo["GrvTransactionRateInfo"]
    
    Client -->|"GetReadVersionRequest"| GrvProxy
    GrvProxy -->|"estimateRemainingGrvQueueDelay()"| RateInfo
    GrvProxy -->|"GetCommitVersionRequest"| Master
    Master -->|"GetCommitVersionReply"| GrvProxy
    GrvProxy -->|"shouldRejectForMaxGrvQueueDelay()"| RateInfo
    GrvProxy -->|"GetReadVersionReply"| Client
```
Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:29-157](), [fdbserver/grvproxy/GrvTransactionRateInfo.h:21-30](), [fdbserver/grvproxy/GrvQueueDelay.h:66-70]()

### Rate Limiting

The `Ratekeeper` and `TagThrottler` components work together to enforce transaction rate limits. The `GrvProxyServer` uses `GrvTransactionRateInfo` to determine if a transaction should be throttled based on its priority and the current system load.

```mermaid
flowchart TD
    Client["Client"]
    GrvProxy["GrvProxyServer"]
    Ratekeeper["Ratekeeper"]
    TagThrottler["TagThrottler"]
    
    Client -->|"GetReadVersionRequest"| GrvProxy
    GrvProxy -->|"GrvTransactionRateInfo::canStart()"| GrvProxy
    GrvProxy -- "If throttled" --> Client: "TransactionTooOld"
    
    Ratekeeper -->|"Updates rates"| GrvProxy
    Ratekeeper -->|"Monitors tags"| TagThrottler
    TagThrottler -->|"throttleTags()"| Ratekeeper
```
Sources: [fdbserver/grvproxy/GrvProxyServer.cpp:33-88](), [fdbserver/grvproxy/GrvTransactionRateInfo.cpp:31-34](), [fdbserver/ratekeeper/TagThrottler.cpp:37-172]()

## Range Locks

Range locks allow certain operations to temporarily block writes to specific key ranges. This is particularly useful for operations like backup or bulk loading.

### Range Lock Mechanism

1. Range locks are stored in system metadata under `\xff/rangeLock/`
2. When a range is locked, the Commit Proxy rejects transactions that write to that range
3. Range locks can be owned by specific "users" (applications or features)
4. Only the owner can unlock a range it has locked

```mermaid
flowchart TD
    subgraph "RangeLock System"
        ExclusiveRead["RangeLockType::EXCLUSIVE_READ"]
        Future["Future Lock Types"]
    end
    
    ClientOperation["Special Client Operation"] -->|"acquires via"| RangeLockAPI["RangeLock API"]
    RangeLockAPI -->|"creates"| RangeLock["RangeLock"]
    RangeLock -->|"stored in"| Metadata["\xff/rangeLock/ in txnStateStore"]
    RangeLock -->|"type"| ExclusiveRead
    RangeLock -->|"potential future types"| Future
    
    Transaction["CommitTransactionRequest"] -->|"checked in"| PreResolution["preresolutionProcessing"]
    PreResolution -->|"calls"| CheckRangeLock["RangeLock::checkRangeLock()"]
    CheckRangeLock -->|"if overlapping"| RejectTransaction["Reject with range_locked error"]
```

Sources: [fdbclient/RangeLock.h:32-225](), [fdbserver/commitproxy/CommitProxyServer.cpp:618-714](), [documentation/sphinx/source/rangelock.rst:113-121]()

The range lock system is implemented in the `RangeLock` class, which provides methods to acquire, release, and check locks. The Commit Proxy checks for range locks during the pre-resolution phase of transaction processing.

## Error Handling and Recovery

Transaction processing includes robust error handling mechanisms to ensure system reliability:

### Transaction Errors

Common transaction errors include:
- Conflicts with other transactions (`not_committed` error)
- Transactions too old (`transaction_too_old` error)
- Range locked errors (`range_locked` error)
- System limit errors (e.g., `storage_queue_limit_reached` error)

The client API automatically retries many of these errors, making them transparent to applications. The Resolver is responsible for detecting conflicts and marking transactions as conflicted, while the Commit Proxy handles other error conditions.

### System Recovery

After a failure, the system goes through a recovery process:

1. The Cluster Controller recruits a new Master via `recruitNewMaster`
2. The Master coordinates recovery of the transaction subsystem
3. Transaction state is recovered from Transaction Logs
4. New proxies and resolvers are initialized
5. Normal transaction processing resumes

```mermaid
flowchart TD
    Failure["System Failure"]
    
    Failure -->|"triggers"| Recovery["ClusterRecovery"]
    Recovery -->|"calls"| RecruitMaster["recruitNewMaster()"]
    RecruitMaster -->|"creates"| Master["MasterServer"]
    Master -->|"coordinates via"| RecoveryCore["clusterRecoveryCore()"]
    
    RecoveryCore -->|"calls"| RecoverTLogs["ILogSystem::recoverAndEndEpoch()"]
    RecoveryCore -->|"recruits"| RecruitProxies["recruitCommitProxies()"]
    RecoveryCore -->|"recruits"| RecruitResolvers["recruitResolvers()"]
    
    RecoverTLogs -->|"recovers"| TxnState["Transaction State"]
    RecruitProxies -->|"creates"| CommitProxies["CommitProxyServer"]
    RecruitResolvers -->|"creates"| Resolvers["Resolver"]
    
    CommitProxies -->|"enables"| NormalOperation["Normal Transaction Processing"]
    Resolvers -->|"enables"| NormalOperation
```

Sources: [fdbserver/ClusterRecovery.actor.cpp:84-267](), [fdbserver/ClusterController.actor.cpp:84-131]()

The recovery process is coordinated by the `clusterRecoveryCore` function, which:
1. Recovers the transaction log subsystem
2. Recruits new commit proxies, GRV proxies, and resolvers
3. Initializes the new components with the recovered state
4. Updates the cluster's database info to use the new components

If a failure occurs during recovery, the process is restarted with a new Master.

## Performance Considerations

Several mechanisms optimize transaction processing performance:

### Batching

- Commit Proxies batch multiple client transactions
- This amortizes the cost of obtaining commit versions and TLog writes
- Batching parameters are configurable via knobs

### Pipelining

- The Commit Proxy pipeline overlaps different phases of commit processing
- While one batch is being resolved, another can be prepared
- This increases throughput and utilization of system resources

### Load Balancing

- Multiple Commit Proxies, GRV Proxies, and Resolvers distribute the workload
- The cluster controller monitors load and can recruit additional proxies if needed

## Technical Implementation Details

### Key System Components

| Component | Primary Role | Core Classes/Files |
|-----------|--------------|-------------------|
| Commit Proxy | Process transaction commits | `CommitProxyServer` in [fdbserver/commitproxy/CommitProxyServer.cpp]() |
| Resolver | Detect transaction conflicts | `Resolver` in [fdbserver/resolver/Resolver.cpp]() |
| Master | Provide versioning and coordination | `Master` in [fdbserver/Master.actor.cpp]() |
| GRV Proxy | Assign read versions, rate limiting | `GrvProxyServer` in [fdbserver/grvproxy/GrvProxyServer.cpp]() |
| Transaction Log | Store mutations durably | `TLogServer` in [fdbserver/TLogServer.actor.cpp]() |
| Storage Server | Store and serve data | `StorageServer` in [fdbserver/StorageServer.actor.cpp]() |

### Key Data Structures

| Data Structure | Purpose | Location |
|----------------|---------|----------|
| `CommitTransactionRequest` | Client commit request | [fdbclient/FDBTypes.h]() |
| `CommitBatchContext` | Holds batch processing state | [fdbserver/commitproxy/CommitProxyServer.cpp:628-794]() |
| `ProxyCommitData` | Commit Proxy's persistent state | [fdbserver/commitproxy/ProxyCommitData.h:199-604]() |
| `ConflictSet` | Tracks write versions for conflict detection | [fdbserver/ConflictSet.h]() |
| `ResolveTransactionBatchRequest` | Request to resolver for conflict detection | [fdbserver/ResolverInterface.h]() |
| `GrvTransactionRateInfo` | Manages GRV rate limiting | [fdbserver/grvproxy/GrvTransactionRateInfo.h]() |
| `TagThrottler` | Enforces transaction tag throttling | [fdbserver/ratekeeper/TagThrottler.h]() |

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp:74-990](), [fdbserver/commitproxy/ProxyCommitData.h:199-604](), [fdbserver/resolver/Resolver.cpp:47-222](), [fdbserver/grvproxy/GrvProxyServer.cpp:29-157](), [fdbserver/grvproxy/GrvTransactionRateInfo.h](), [fdbserver/ratekeeper/TagThrottler.cpp]()

## Summary

FoundationDB's transaction processing system provides serializable ACID transactions through a multi-stage pipeline involving Commit Proxies, Resolvers, and Transaction Logs. Key features include:

1. Optimistic concurrency control with conflict detection
2. Transaction batching for efficiency
3. Persistent logging for durability
4. Special handling for metadata mutations
5. Support for range locks and other specialized operations
6. GRV Proxies for read version assignment and rate limiting

This complex system enables FoundationDB to provide strong transactional guarantees while maintaining high performance in a distributed environment.

Sources: [fdbserver/commitproxy/CommitProxyServer.cpp](), [fdbserver/resolver/Resolver.cpp](), [fdbserver/ClusterRecovery.actor.cpp](), [fdbclient/SystemData.cpp](), [fdbserver/logsystem/ApplyMetadataMutation.cpp](), [fdbserver/grvproxy/GrvProxyServer.cpp]()

---

