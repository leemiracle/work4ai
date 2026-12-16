<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page Build and Query Pipelines · fetched 2026-11-19 -->

# Build and Query Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [internal/core/src/common/QueryResult.h](internal/core/src/common/QueryResult.h)
- [internal/core/src/config/ConfigKnowhere.cpp](internal/core/src/config/ConfigKnowhere.cpp)
- [internal/core/src/config/ConfigKnowhere.h](internal/core/src/config/ConfigKnowhere.h)
- [internal/core/src/index/TextMatchIndex.cpp](internal/core/src/index/TextMatchIndex.cpp)
- [internal/core/src/index/TextMatchIndex.h](internal/core/src/index/TextMatchIndex.h)
- [internal/core/src/index/TextMatchIndexTest.cpp](internal/core/src/index/TextMatchIndexTest.cpp)
- [internal/core/src/index/VectorDiskIndex.cpp](internal/core/src/index/VectorDiskIndex.cpp)
- [internal/core/src/index/VectorDiskIndex.h](internal/core/src/index/VectorDiskIndex.h)
- [internal/core/src/index/VectorIndex.h](internal/core/src/index/VectorIndex.h)
- [internal/core/src/index/VectorMemIndex.cpp](internal/core/src/index/VectorMemIndex.cpp)
- [internal/core/src/index/VectorMemIndex.h](internal/core/src/index/VectorMemIndex.h)
- [internal/core/src/indexbuilder/index_c.cpp](internal/core/src/indexbuilder/index_c.cpp)
- [internal/core/src/indexbuilder/index_c.h](internal/core/src/indexbuilder/index_c.h)
- [internal/core/src/indexbuilder/type_c.h](internal/core/src/indexbuilder/type_c.h)
- [internal/core/src/query/SearchBruteForce.cpp](internal/core/src/query/SearchBruteForce.cpp)
- [internal/core/src/query/SearchBruteForce.h](internal/core/src/query/SearchBruteForce.h)
- [internal/core/src/query/SearchOnGrowing.cpp](internal/core/src/query/SearchOnGrowing.cpp)
- [internal/core/src/query/SearchOnSealed.cpp](internal/core/src/query/SearchOnSealed.cpp)
- [internal/core/src/query/SearchOnSealedIndexBitsetLifetimeTest.cpp](internal/core/src/query/SearchOnSealedIndexBitsetLifetimeTest.cpp)
- [internal/core/src/query/Utils.h](internal/core/src/query/Utils.h)
- [internal/core/src/segcore/FieldIndexing.cpp](internal/core/src/segcore/FieldIndexing.cpp)
- [internal/core/src/segcore/FieldIndexing.h](internal/core/src/segcore/FieldIndexing.h)
- [internal/core/src/segcore/SegmentGrowingIndexTest.cpp](internal/core/src/segcore/SegmentGrowingIndexTest.cpp)
- [internal/core/thirdparty/knowhere/CMakeLists.txt](internal/core/thirdparty/knowhere/CMakeLists.txt)
- [internal/core/thirdparty/tantivy/CMakeLists.txt](internal/core/thirdparty/tantivy/CMakeLists.txt)
- [internal/core/thirdparty/tantivy/tantivy-binding/build.rs](internal/core/thirdparty/tantivy/tantivy-binding/build.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/include/tantivy-binding.h](internal/core/thirdparty/tantivy/tantivy-binding/include/tantivy-binding.h)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/array.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/array.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_ngram_writer.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_ngram_writer.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_reader.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_reader.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_reader_c.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_reader_c.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_c.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_c.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer_json_key_stats.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer_json_key_stats.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer_text.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v5/index_writer_text.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer_json_key_stats.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer_json_key_stats.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer_text.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/index_writer_v7/index_writer_text.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/lib.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/lib.rs)
- [internal/core/thirdparty/tantivy/tantivy-binding/src/util.rs](internal/core/thirdparty/tantivy/tantivy-binding/src/util.rs)
- [internal/core/thirdparty/tantivy/tantivy-wrapper.h](internal/core/thirdparty/tantivy/tantivy-wrapper.h)
- [internal/core/unittest/test_index_wrapper.cpp](internal/core/unittest/test_index_wrapper.cpp)
- [internal/core/unittest/test_indexing.cpp](internal/core/unittest/test_indexing.cpp)
- [internal/core/unittest/test_string_expr.cpp](internal/core/unittest/test_string_expr.cpp)
- [internal/core/unittest/test_utils/DataGen.h](internal/core/unittest/test_utils/DataGen.h)
- [internal/core/unittest/test_utils/SegcoreConfigUtils.h](internal/core/unittest/test_utils/SegcoreConfigUtils.h)
- [internal/core/unittest/test_utils/indexbuilder_test_utils.h](internal/core/unittest/test_utils/indexbuilder_test_utils.h)
- [internal/datacoord/compaction_policy_storage_version.go](internal/datacoord/compaction_policy_storage_version.go)
- [internal/datacoord/compaction_policy_storage_version_test.go](internal/datacoord/compaction_policy_storage_version_test.go)
- [internal/datacoord/task_stats.go](internal/datacoord/task_stats.go)
- [internal/datacoord/task_stats_test.go](internal/datacoord/task_stats_test.go)
- [internal/datanode/compactor/sort_compaction.go](internal/datanode/compactor/sort_compaction.go)
- [internal/datanode/index/task_stats.go](internal/datanode/index/task_stats.go)
- [internal/datanode/index/task_stats_test.go](internal/datanode/index/task_stats_test.go)
- [internal/datanode/index_services.go](internal/datanode/index_services.go)
- [internal/datanode/index_services_test.go](internal/datanode/index_services_test.go)
- [internal/util/indexcgowrapper/index.go](internal/util/indexcgowrapper/index.go)
- [pkg/metrics/datacoord_metrics_test.go](pkg/metrics/datacoord_metrics_test.go)
- [pkg/mlog/init_compat_test.go](pkg/mlog/init_compat_test.go)
- [pkg/mlog/test_sink.go](pkg/mlog/test_sink.go)
- [pkg/mlog/test_sink_test.go](pkg/mlog/test_sink_test.go)
- [pkg/proto/worker.proto](pkg/proto/worker.proto)
- [pkg/proto/workerpb/worker.pb.go](pkg/proto/workerpb/worker.pb.go)
- [pkg/util/metautil/binlog.go](pkg/util/metautil/binlog.go)
- [pkg/util/metautil/binlog_test.go](pkg/util/metautil/binlog_test.go)

</details>



This document describes the initialization, configuration, and execution pipelines for vector index building and query operations in Knowhere, Milvus's vector indexing library. It covers thread pool management, GPU acceleration setup, SIMD optimization, Tantivy full-text search integration, and the C API bridge that connects Go components to the C++ core.

## Initialization Pipeline

Knowhere initialization occurs once per process through `KnowhereInitImpl`, which configures global settings for the vector indexing library.

Title: "Knowhere Initialization Sequence"
```mermaid
sequenceDiagram
    participant QN as "QueryNode/IndexNode"
    participant CGO as "CGO Bridge"
    participant SegcoreInit as "SegcoreInit()"
    participant KnowhereInit as "KnowhereInitImpl()"
    participant KC as "KnowhereConfig"

    QN->>CGO: "Call C API during Init()"
    CGO->>SegcoreInit: "SegcoreInit(conf_file)"
    SegcoreInit->>KnowhereInit: "KnowhereInitImpl(conf_file)"
    
    Note over KnowhereInit: "std::call_once protection"
    
    KnowhereInit->>KC: "SetBlasThreshold(16384)"
    KnowhereInit->>KC: "SetEarlyStopThreshold(0)"
    KnowhereInit->>KC: "ShowVersion()"
    KnowhereInit->>KnowhereInit: "InitGoogleLoggingWithZapSink()"
    
    alt EMBEDDED_MILVUS
        KnowhereInit->>KnowhereInit: "Disable all logs (minloglevel=4)"
    else Normal Mode
        KnowhereInit->>KnowhereInit: "Load gflags from conf_file"
    end
    
    KnowhereInit->>KnowhereInit: "setbuf(stdout, NULL)"
```
Sources: [internal/core/src/config/ConfigKnowhere.cpp:31-50](), [internal/core/src/segcore/segcore_init_c.cpp:24-27]()

The initialization is protected by `std::once_flag init_knowhere_once_` to ensure it executes exactly once [internal/core/src/config/ConfigKnowhere.cpp:31-35](). Key settings include:

| Configuration | Value | Purpose |
|--------------|-------|---------|
| BLAS Threshold | 16384 | Minimum vector dimension for BLAS acceleration [internal/core/src/config/ConfigKnowhere.cpp:33-35]() |
| Early Stop Threshold | 0 | Disabled by default for accuracy [internal/core/src/config/ConfigKnowhere.cpp:33-35]() |
| Google Logging | Zap Sink | Integrates with Milvus logging system [internal/core/src/config/ConfigKnowhere.cpp:33-35]() |
| stdout Buffer | NULL | Unbuffered output for real-time logs [internal/core/src/config/ConfigKnowhere.cpp:33-35]() |

Sources: [internal/core/src/config/ConfigKnowhere.cpp:33-46]()

## Thread Pool Management

Knowhere uses dedicated thread pools to parallelize index building and search operations, preventing resource contention between different workload types.

Title: "Knowhere Thread Pool Architecture"
```mermaid
graph TB
    subgraph "Go Layer Configuration"
        QNParams["QueryNode Params<br/>querynode.knowhere.*"]
        INParams["IndexNode Params<br/>indexnode.knowhere.*"]
    end
    
    subgraph "C API Bridge"
        SetBuildTP["SegcoreSetKnowhereBuildThreadPoolNum()"]
        SetSearchTP["SegcoreSetKnowhereSearchThreadPoolNum()"]
        SetFetchTP["SegcoreSetKnowhereFetchThreadPoolNum()"]
    end
    
    subgraph "C++ Configuration Layer"
        InitBuildTP["KnowhereInitBuildThreadPool()"]
        InitSearchTP["KnowhereInitSearchThreadPool()"]
        InitFetchTP["KnowhereInitFetchThreadPool()"]
    end
    
    subgraph "Knowhere Thread Pools"
        BuildPool["Build Thread Pool<br/>Index construction"]
        SearchPool["Search Thread Pool<br/>Vector search queries"]
        FetchPool["Fetch Thread Pool<br/>Data loading I/O"]
        AIOPool["AIO Context Pool<br/>Async I/O operations"]
    end
    
    QNParams-->SetSearchTP
    QNParams-->SetFetchTP
    INParams-->SetBuildTP
    
    SetBuildTP-->InitBuildTP
    SetSearchTP-->InitSearchTP
    SetFetchTP-->InitFetchTP
    
    InitBuildTP-->BuildPool
    InitSearchTP-->SearchPool
    InitSearchTP-->AIOPool
    InitFetchTP-->FetchPool
```
Sources: [internal/core/src/config/ConfigKnowhere.cpp:80-97](), [internal/core/src/segcore/segcore_init_c.cpp:131-143]()

### Build Thread Pool
Handles clustering (IVF) or graph building (HNSW). Configuration is exposed via `SegcoreSetKnowhereBuildThreadPoolNum` [internal/core/src/config/ConfigKnowhere.cpp:80-82](), [internal/core/src/segcore/segcore_init_c.h:74]().

### Search Thread Pool and AIO Context
Executes parallel searches. It includes an AIO (Asynchronous I/O) context pool for disk-based indexes like DiskANN, preventing search threads from blocking on I/O [internal/core/src/config/ConfigKnowhere.cpp:85-92](), [internal/core/src/segcore/segcore_init_c.cpp:136-138]().

### Fetch Thread Pool
Handles data retrieval, specifically loading index files and field data from object storage [internal/core/src/config/ConfigKnowhere.cpp:95-97](), [internal/core/src/segcore/segcore_init_c.h:80]().

Sources: [internal/core/src/config/ConfigKnowhere.cpp:80-97]()

## GPU Acceleration

Knowhere manages VRAM allocation for GPU-accelerated index building and search through a memory pool configuration.

Title: "GPU Memory Pool Configuration Flow"
```mermaid
graph LR
    subgraph "Configuration Flow"
        GoParams["Go Params<br/>init_size, max_size"]
        CAPI["SegcoreSetKnowhereGpuMemoryPoolSize()"]
        CppFunc["KnowhereInitGPUMemoryPool()"]
    end
    
    subgraph "Memory Pool Modes"
        DefaultMode["Default RAFT Pool<br/>init_size=0, max_size=0"]
        CustomMode["Custom Pool<br/>init_size, max_size specified"]
    end
    
    subgraph "RAFT Memory Pool"
        RaftPool["knowhere::KnowhereConfig::SetRaftMemPool()"]
        RaftPoolParams["SetRaftMemPool(init_size, max_size)"]
    end
    
    GoParams-->CAPI
    CAPI-->CppFunc
    
    CppFunc-->|"Both = 0"|DefaultMode
    CppFunc-->|"init_size <= max_size"|CustomMode
    CppFunc-->|"init_size > max_size"|Error["ConfigInvalid Error"]
    
    DefaultMode-->RaftPool
    CustomMode-->RaftPoolParams
```
Sources: [internal/core/src/config/ConfigKnowhere.cpp:100-114]()

The memory pool utilizes RAFT. If `init_size` and `max_size` are 0, it uses defaults. Otherwise, it validates that `init_size <= max_size` before calling `SetRaftMemPool` [internal/core/src/config/ConfigKnowhere.cpp:101-113](), [internal/core/src/segcore/segcore_init_c.cpp:146-149]().

Sources: [internal/core/src/config/ConfigKnowhere.cpp:100-114]()

## SIMD Configuration

SIMD acceleration (AVX512, AVX2, SSE4_2) is auto-detected or manually set via `KnowhereSetSimdType`. The function returns the actual detected SIMD type selected after hardware detection [internal/core/src/config/ConfigKnowhere.cpp:53-72](), [internal/core/src/segcore/segcore_init_c.cpp:153-161]().

Sources: [internal/core/src/config/ConfigKnowhere.cpp:53-72]()

## Index Building Workflow

The workflow involves preparing raw data, constructing the index via Knowhere, and uploading to remote storage.

Title: "Index Building Workflow for Memory and Disk Indexes"
```mermaid
graph TD
    subgraph "Index Building Pipeline"
        A[Raw Data FieldData] --> B{VectorMemIndex::BuildWithDataset};
        B --> C["knowhere::IndexFactory::Create"];
        C --> D["knowhere::IndexNode::Build"];
        D --> E{VectorMemIndex::Serialize};
        E --> F["knowhere::BinarySet"];
        F --> G{FileManager::AddFile};
        G --> H[Remote Storage MinIO/S3];
    end

    subgraph "Disk Index Workflow"
        I[Raw Data FieldData] --> J{VectorDiskIndex::BuildWithDataset};
        J --> K["knowhere::IndexNode::Build"];
        K --> L{VectorDiskIndex::Serialize};
        L --> M[Remote Storage];
    end
```
Sources: [internal/core/src/index/VectorMemIndex.cpp:167-198](), [internal/core/src/index/VectorDiskIndex.cpp:106-176]()

### VectorMemIndex
`VectorMemIndex` wraps in-memory indexes. `BuildWithDataset` takes a `milvus::DatasetPtr` and `knowhere::Json` config to construct the index, handling metadata like `EMPTY_EMB_LIST_OFFSET_KEY` when necessary [internal/core/src/index/VectorMemIndex.cpp:84-163]().
Sources: [internal/core/src/index/VectorMemIndex.cpp:167-198]()

### VectorDiskIndex
Handles DiskANN-style indexes. It utilizes `LocalChunkManager` to manage temporary disk space during the build process before uploading to remote storage [internal/core/src/index/VectorDiskIndex.cpp:92-146]().
Sources: [internal/core/src/index/VectorDiskIndex.cpp:18-185]()

### Serialization and Upload
Indexes are serialized into a `knowhere::BinarySet`. `MemFileManagerImpl::AddBinarySet` uploads these slices to the remote chunk manager using batching to optimize network calls [internal/core/src/index/VectorMemIndex.cpp:135-154]().
Sources: [internal/core/src/index/VectorMemIndex.cpp:135-154]()

## Query Pipeline

The query pipeline executes searches on both growing (in-memory) and sealed (indexed) segments.

Title: "Search Execution Dispatch Flow"
```mermaid
graph TD
    subgraph "Search Execution"
        Request["Search Request"] --> Dispatch{Segment Type?};
        Dispatch -- "Growing" --> SearchGrowing["SearchOnGrowing"];
        Dispatch -- "Sealed" --> SearchSealed["SearchOnSealedIndex"];
        
        SearchGrowing --> BF["BruteForceSearch"];
        SearchSealed --> IndexQuery["VectorIndex::Query"];
        
        BF --> KnowhereBF["knowhere::BruteForce::Search"];
        IndexQuery --> KnowhereSearch["knowhere::IndexNode::Search"];
    end
```
Sources: [internal/core/src/query/SearchOnGrowing.cpp:109-156](), [internal/core/src/query/SearchOnSealed.cpp:51-148]()

### Search on Sealed Segments
`SearchOnSealedIndex` retrieves the `VectorIndex` from the `SealedIndexingEntry`. It supports standard queries, vector iterators, and cached search iterators [internal/core/src/query/SearchOnSealed.cpp:105-148]().
Sources: [internal/core/src/query/SearchOnSealed.cpp:51-158]()

### Brute Force Search
Used for growing segments without an index. `PrepareBFSearchParams` constructs configuration options including BM25 and MinHash/Jaccard parameters before calling `knowhere::BruteForce::Search` [internal/core/src/query/SearchBruteForce.cpp:71-144]().
Sources: [internal/core/src/query/SearchBruteForce.cpp:71-144]()

## Tantivy Full-Text Search Integration

Milvus integrates the Tantivy Rust library for inverted and text indexing via the `tantivy-binding` Rust crate and the `TextMatchIndex` C++ wrapper [internal/core/src/index/TextMatchIndex.cpp:36-61](), [internal/core/thirdparty/tantivy/tantivy-wrapper.h:35-85]().

### Configuration and Memory Budgets
Growing text segments enforce strict memory budgets (e.g., `GROWING_TEXT_MEMORY_BUDGET_IN_BYTES`) with background merges enabled, whereas sealed index builds disable background merge write amplification to optimize construction performance [internal/core/src/index/TextMatchIndex.cpp:44-59](), [internal/core/thirdparty/tantivy/tantivy-wrapper.h:27-30]().

Sources: [internal/core/src/index/TextMatchIndex.cpp:36-61](), [internal/core/thirdparty/tantivy/tantivy-wrapper.h:27-30]()

## C API and IndexBuilder

The `indexbuilder` C API bridges Go components (such as IndexNode) to the C++ core for constructing segment indexes and statistics [internal/datanode/index/task_stats.go:45-51]().

Sources: [internal/datanode/index/task_stats.go:45-51]()

## Version Management

Knowhere tracks version compatibility through `knowhere::Version`. This ensures that older Milvus instances can read legacy indexes (Minimal Version) and newer instances can read indexes built with updated formats [internal/core/src/index/VectorMemIndex.cpp:188-190]().

Sources: [internal/core/src/index/VectorMemIndex.cpp:188-190]()

---

