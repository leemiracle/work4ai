<!-- source: DeepWiki mcp.deepwiki.com · repo milvus-io/milvus · extra page C API and CGO Integration · fetched 2026-11-19 -->

# C API and CGO Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/milvus.yaml](configs/milvus.yaml)
- [internal/core/src/common/JsonCastFunction.cpp](internal/core/src/common/JsonCastFunction.cpp)
- [internal/core/src/common/JsonCastFunction.h](internal/core/src/common/JsonCastFunction.h)
- [internal/core/src/common/type_c.h](internal/core/src/common/type_c.h)
- [internal/core/src/segcore/SegcoreConfig.h](internal/core/src/segcore/SegcoreConfig.h)
- [internal/core/src/segcore/Utils.cpp](internal/core/src/segcore/Utils.cpp)
- [internal/core/src/segcore/Utils.h](internal/core/src/segcore/Utils.h)
- [internal/core/src/segcore/segcore_init_c.cpp](internal/core/src/segcore/segcore_init_c.cpp)
- [internal/core/src/segcore/segcore_init_c.h](internal/core/src/segcore/segcore_init_c.h)
- [internal/core/src/storage/DiskFileManagerImpl.cpp](internal/core/src/storage/DiskFileManagerImpl.cpp)
- [internal/core/src/storage/DiskFileManagerImpl.h](internal/core/src/storage/DiskFileManagerImpl.h)
- [internal/core/src/storage/MemFileManagerImpl.cpp](internal/core/src/storage/MemFileManagerImpl.cpp)
- [internal/core/src/storage/MemFileManagerImpl.h](internal/core/src/storage/MemFileManagerImpl.h)
- [internal/core/src/storage/Types.h](internal/core/src/storage/Types.h)
- [internal/core/src/storage/TypesTest.cpp](internal/core/src/storage/TypesTest.cpp)
- [internal/core/src/storage/Util.cpp](internal/core/src/storage/Util.cpp)
- [internal/core/src/storage/Util.h](internal/core/src/storage/Util.h)
- [internal/core/src/storage/storage_c.cpp](internal/core/src/storage/storage_c.cpp)
- [internal/core/src/storage/storage_c.h](internal/core/src/storage/storage_c.h)
- [internal/datanode/index/init_segcore.go](internal/datanode/index/init_segcore.go)
- [internal/querynodev2/server.go](internal/querynodev2/server.go)
- [internal/util/initcore/init_core.go](internal/util/initcore/init_core.go)
- [internal/util/initcore/init_core_test.go](internal/util/initcore/init_core_test.go)
- [internal/util/initcore/query_node.go](internal/util/initcore/query_node.go)
- [pkg/streaming/walimpls/impls/wp/builder.go](pkg/streaming/walimpls/impls/wp/builder.go)
- [pkg/streaming/walimpls/impls/wp/builder_test.go](pkg/streaming/walimpls/impls/wp/builder_test.go)
- [pkg/streaming/walimpls/impls/wp/message_id.go](pkg/streaming/walimpls/impls/wp/message_id.go)
- [pkg/streaming/walimpls/impls/wp/opener.go](pkg/streaming/walimpls/impls/wp/opener.go)
- [pkg/streaming/walimpls/impls/wp/wal.go](pkg/streaming/walimpls/impls/wp/wal.go)
- [pkg/streaming/walimpls/impls/wp/wp_test.go](pkg/streaming/walimpls/impls/wp/wp_test.go)
- [pkg/util/paramtable/component_param.go](pkg/util/paramtable/component_param.go)
- [pkg/util/paramtable/component_param_test.go](pkg/util/paramtable/component_param_test.go)
- [pkg/util/paramtable/service_param.go](pkg/util/paramtable/service_param.go)
- [pkg/util/paramtable/service_param_test.go](pkg/util/paramtable/service_param_test.go)

</details>



## Purpose and Scope

This page documents the C API layer that bridges Go code in the QueryNode with the C++ segcore engine. The C API provides a stable interface for Go to interact with segment operations including search, query, data loading, and index management, alongside initialization routines via `initcore`.

For information about the C++ segment implementations themselves (growing and sealed segments), see [Segment Types and Lifecycle](#2.6.1). For details on chunked storage and memory mapping, see [Chunked Storage and Memory Mapping](#2.6.2).

---

## Architecture Overview

The C API layer uses CGO to enable Go code in QueryNode and initialization utilities to call C++ segcore functionality. It follows an opaque pointer pattern where C++ objects are exposed as void pointers to Go, with C wrapper functions handling type conversions, exception translation, and async execution via the `CFuture` mechanism.

```mermaid
graph TB
    subgraph "Go_Code_Entity_Space"
        GoCall["internal/util/initcore/init_core.go: InitLocalArrowFileSystem()"]
        GoServer["internal/querynodev2/server.go: QueryNode"]
    end
    
    subgraph "CGO_Boundary"
        CGOTypes["CGO bindings & pkgs<br/>#cgo pkg-config: milvus_core"]
    end
    
    subgraph "CPP_Segcore_API"
        InitCore["internal/core/src/segcore/segcore_init_c.cpp: SegcoreInit()"]
        SegmentC["internal/core/src/segcore/segment_c.cpp: NewSegment() / AsyncSearch()"]
    end
    
    GoCall --> CGOTypes
    GoServer --> CGOTypes
    CGOTypes --> InitCore
    CGOTypes --> SegmentC
```

```mermaid
graph TB
    subgraph "Go_Layer"
        GoCall["Go: segment.Search()"]
        GoFuture["Go: future.BlockAndLeakyGet()"]
    end
    
    subgraph "CGO_Boundary"
        CGOTypes["CGO type conversions:<br/>unsafe.Pointer -> CSegmentInterface<br/>[]byte -> uint8_t*"]
    end
    
    subgraph "C_API_segment_c"
        NewSeg["NewSegment()<br/>NewSegmentWithLoadInfo()"]
        AsyncSearch["AsyncSearch()"]
        AsyncRetrieve["AsyncRetrieve()"]
        LoadField["LoadFieldData()"]
        LoadIdx["LoadIndex()"]
        DelSeg["DeleteSegment()"]
        Future["CFuture*<br/>milvus::futures::Future"]
    end
    
    subgraph "CPP_Segcore"
        SegInterface["SegmentInterface<br/>virtual Search()<br/>virtual LoadFieldData()"]
        ChunkedSealed["ChunkedSegmentSealedImpl"]
        Growing["SegmentGrowingImpl"]
        
        SegInterface --> ChunkedSealed
        SegInterface --> Growing
    end
    
    subgraph "Async_Execution"
        Executor["futures::getGlobalCPUExecutor()"]
        Lambda["Lambda execution on<br/>CPU thread pool"]
    end
    
    GoCall --> CGOTypes
    CGOTypes --> AsyncSearch
    AsyncSearch --> Future
    Future --> Executor
    Executor --> Lambda
    Lambda --> SegInterface
    Future --> GoFuture
    
    NewSeg --> SegInterface
    LoadField --> SegInterface
    LoadIdx --> ChunkedSealed
    DelSeg --> SegInterface
    
    AsyncRetrieve --> Future
```

**Key Design Principles:**
- **Opaque Pointers**: C++ objects exposed as `void*` (e.g., `CSegmentInterface`, `CSearchResult`) across CGO boundary [internal/core/src/segcore/segment_c.h:31-219]()
- **Exception Translation**: All C++ exceptions caught and converted to `CStatus` with error code and message [internal/core/src/common/common_type_c.h:19-30]()
- **Future-Based Async**: Long operations (`AsyncSearch`, `AsyncRetrieve`) return `CFuture*` wrapping `milvus::futures::Future<T>` [internal/core/src/segcore/segment_c.cpp:206-327]()
- **Thread Pool Execution**: Async operations execute on `getGlobalCPUExecutor()` with cancellation support [internal/core/src/futures/Executor.cpp:29-31]()
- **Explicit Memory Ownership**: Go owns C++ objects and must call corresponding `Delete*()` functions [internal/core/src/segcore/segment_c.cpp:189-209]()

Sources: [internal/core/src/segcore/segment_c.h:31-219](), [internal/core/src/segcore/segment_c.cpp:93-550](), [internal/util/initcore/init_core.go:19-30]()

---

## Initialization and `initcore` Integration

The initialization bridge (`internal/util/initcore/init_core.go`) boots up the C++ segcore engine, chunk managers, and tracing configurations from Go components like QueryNode and DataNode.

```mermaid
graph TB
    subgraph "Go_Entry"
        InitGo["internal/util/initcore/init_core.go: InitStorageV2FileSystem()"]
    end
    
    subgraph "CGO_Layer"
        CGOImport["import C<br/>#include \"common/init_c.h\"<br/>#include \"segcore/segcore_init_c.h\""]
    end
    
    subgraph "CPP_Core_Init"
        SegInit["internal/core/src/segcore/segcore_init_c.cpp: SegcoreInit()"]
        ArrowFS["internal/util/initcore/init_core.go: InitArrowFileSystem()"]
    end
    
    InitGo --> CGOImport
    CGOImport --> SegInit
    CGOImport --> ArrowFS
```

**Key Initialization Functions:**
- `InitLocalChunkManager` initializes the local chunk manager singleton [internal/util/initcore/init_core.go:55-60]()
- `InitTraceConfig` / `ResetTraceConfig` configure OpenTelemetry/Jaeger tracing on the C++ side [internal/util/initcore/init_core.go:62-129]()
- `SegcoreInit` initializes Knowhere configurations and global thread pools [internal/core/src/segcore/segcore_init_c.cpp:34-37]()

Sources: [internal/util/initcore/init_core.go:19-50](), [internal/core/src/segcore/segcore_init_c.cpp:34-46]()

---

## Type System and Conversions

The C API defines a set of C types that wrap C++ objects. All interactions from Go pass through these types.

### Core Types

| C Type | C++ Type | Purpose |
|--------|----------|---------|
| `CSegmentInterface` | `SegmentInterface*` | Represents a segment (growing or sealed) |
| `CSearchResult` | `SearchResult*` | Search operation results |
| `CRetrieveResult` | `proto::segcore::RetrieveResults*` | Retrieve operation results |
| `CSearchPlan` | `query::Plan*` | Compiled search plan |
| `CRetrievePlan` | `query::RetrievePlan*` | Compiled retrieve plan |
| `CStatus` | Struct with error info | Error/success status |
| `CFuture*` | `Future<T>*` | Async operation handle |

Sources: [internal/core/src/common/type_c.h:63-64](), [internal/core/src/common/common_type_c.h:19-22]()

### Type Conversion and Exception Handling Pattern

All C API functions follow a consistent pattern for type conversion and exception handling:

```mermaid
sequenceDiagram
    participant Go as "Go Code"
    participant C as "C API (segment_c.cpp)"
    participant CPP as "C++ Segcore"
    
    Go->>C: Call with C types (CSegmentInterface*)
    Note over C: SCOPE_CGO_CALL_METRIC() - start timing
    C->>C: static_cast opaque pointer to C++ type
    
    rect rgb(240, 240, 240)
        Note over C: try block begins
        C->>CPP: Call C++ method
        
        alt Success Path
            CPP-->>C: Return result
            C->>C: Wrap result in C type
            C-->>Go: CStatus{Success, ""}
        else Exception Path
            CPP-->>C: throw std::exception
            C->>C: catch(std::exception& e)
            C->>C: FailureCStatus(&e)
            C-->>Go: CStatus{ErrorCode, error_msg}
        end
    end
    
    Note over Go: Check error_code, free error_msg if needed
```

Example from `NewSegment`:

```cpp
// From internal/core/src/segcore/segment_c.cpp:140-159
CStatus
NewSegment(CCollection collection,
           SegmentType seg_type,
           int64_t segment_id,
           CSegmentInterface* newSegment,
           bool is_sorted_by_pk) {
    SCOPE_CGO_CALL_METRIC();

    try {
        auto col = static_cast<milvus::segcore::Collection*>(collection);

        auto segment =
            CreateSegment(col, seg_type, segment_id, is_sorted_by_pk);

        *newSegment = segment.release();
        return milvus::SuccessCStatus();
    } catch (std::exception& e) {
        return milvus::FailureCStatus(&e);
    }
}
```

**Type Casting Functions:**
- `static_cast<T*>()` - Type-safe cast for known C++ types
- `reinterpret_cast<T*>()` - Low-level cast for pointer conversions
- Both used depending on the relationship between C and C++ types

**Exception Translation:**
```cpp
// From internal/core/src/common/common_type_c.h:26-30
CStatus
SuccessCStatus() {
    return CStatus{Success, ""};
}

CStatus
FailureCStatus(const std::exception* e) {
    return CStatus{UnexpectedError, strdup(e->what())};
}
```

**Metrics Collection:**
- `SCOPE_CGO_CALL_METRIC()` macro tracks CGO call duration [internal/core/src/segcore/segment_c.cpp:146]()
- Automatically measures time from function entry to exit
- Used for monitoring CGO performance overhead

Sources: [internal/core/src/segcore/segment_c.cpp:140-159](), [internal/core/src/common/common_type_c.h:26-30](), [internal/core/src/monitor/Monitor.h:100-101]()

---

## Segment Creation and Lifecycle

Segments are created through the C API and managed throughout their lifecycle. The API supports both immediate creation and creation with pre-computed load information.

```mermaid
stateDiagram-v2
    [*] --> Creating: NewSegment() or<br/>NewSegmentWithLoadInfo()
    
    Creating --> Ready: CStatus success
    Creating --> [*]: CStatus failure
    
    state Ready {
        [*] --> Unloaded
        Unloaded --> Loading: SegmentLoad()
        Loading --> Loaded: Load complete
        Loaded --> Reopening: ReopenSegment()
        Reopening --> Loaded: Reopen complete
    }
    
    Ready --> Operating: Search/Query operations
    Operating --> Ready: Operations complete
    
    Ready --> Clearing: ClearSegmentData()
    Clearing --> Ready: Data cleared
    
    Ready --> [*]: DeleteSegment()
```

### Key C API Functions

**`NewSegment()`** - Creates a new segment
```cpp
// From internal/core/src/segcore/segment_c.h:140-146
CStatus
NewSegment(CCollection collection,
           SegmentType seg_type,
           int64_t segment_id,
           CSegmentInterface* newSegment,
           bool is_sorted_by_pk);
```

**`NewSegmentWithLoadInfo()`** - Creates segment with precomputed metadata
```cpp
// From internal/core/src/segcore/segment_c.h:148-156
CStatus
NewSegmentWithLoadInfo(CCollection collection,
                       SegmentType seg_type,
                       int64_t segment_id,
                       CSegmentInterface* newSegment,
                       bool is_sorted_by_pk,
                       const uint8_t* load_info_blob,
                       const int64_t load_info_length);
```

**`SegmentLoad()`** - Initiates segment loading based on load info
```cpp
// From internal/core/src/segcore/segment_c.h:158-159
CStatus
SegmentLoad(CTraceContext c_trace, CSegmentInterface c_segment);
```

**`ReopenSegment()`** - Updates segment with new load configuration
```cpp
// From internal/core/src/segcore/segment_c.h:161-166
CStatus
ReopenSegment(CTraceContext c_trace,
              CSegmentInterface c_segment,
              const uint8_t* load_info_blob,
              const int64_t load_info_length);
```

Sources: [internal/core/src/segcore/segment_c.h:140-166](), [internal/core/src/segcore/segment_c.cpp:140-187]()

---

## Future-Based Async Execution Model

Long-running operations use a `CFuture`-based async execution model built on Folly's Future library. This prevents blocking Go goroutines while C++ code executes on a dedicated thread pool, and supports cancellation via `folly::CancellationToken`.

### CFuture Architecture and Lifecycle

```mermaid
sequenceDiagram
    participant Go as "Go Goroutine"
    participant C as "C API (segment_c.cpp)"
    participant Exec as "CPUExecutor Thread Pool"
    participant Seg as "SegmentInterface"
    
    Go->>C: AsyncSearch(segment, plan, ...)
    Note over C: Cast opaque pointers to C++ types
    C->>Exec: Future::async(lambda, HIGH priority)
    C->>Go: Return CFuture* (opaque handle)
    Note over Go: Goroutine continues, non-blocking
    
    Exec->>Exec: Schedule lambda on thread pool
    Exec->>Seg: segment->Search(plan, ..., cancel_token)
    
    alt Search completes successfully
        Seg-->>Exec: SearchResult
        Exec-->>C: Future resolves with result
    else Search cancelled
        Go->>C: future.cancel()
        C->>Exec: Trigger cancellation
        Exec-->>C: Future resolves with error
    end
    
    Go->>C: future.get() - blocks until ready
    C->>C: Extract result from Future<T>
    C-->>Go: Return result pointer
    Go->>Go: Process result
    Go->>C: DeleteSearchResult(result)
    Go->>C: DeleteFuture(future)
```

Sources: [internal/core/src/futures/Future.h:120-125](), [internal/core/src/futures/future_c.cpp:29-34]()

### AsyncSearch Implementation Details

The `AsyncSearch` function demonstrates the complete pattern:

```cpp
// From internal/core/src/segcore/segment_c.cpp:206-270
CFuture*
AsyncSearch(CTraceContext c_trace,
            CSegmentInterface c_segment,
            CSearchPlan c_plan,
            CPlaceholderGroup c_placeholder_group,
            uint64_t timestamp,
            int32_t consistency_level,
            uint64_t collection_ttl,
            int64_t entity_ttl_physical_time_us,
            bool filter_only,
            bool enable_expr_cache) {
    SCOPE_CGO_CALL_METRIC();

    auto segment = static_cast<milvus::segcore::SegmentInterface*>(c_segment);
    auto plan = static_cast<milvus::query::Plan*>(c_plan);
    auto phg_ptr = reinterpret_cast<const milvus::query::PlaceholderGroup*>(
        c_placeholder_group);

    auto future = milvus::futures::Future<milvus::SearchResult>::async(
        milvus::futures::getGlobalCPUExecutor(),
        milvus::futures::ExecutePriority::HIGH,
        [c_trace,
         segment,
         plan,
         phg_ptr,
         timestamp,
         consistency_level,
         collection_ttl,
         entity_ttl_physical_time_us,
         filter_only,
         enable_expr_cache](folly::CancellationToken cancel_token) {
            auto& trace_ctx = plan->plan_node_->search_info_.trace_ctx_;
            trace_ctx.traceID = c_trace.traceID;
            trace_ctx.spanID = c_trace.spanID;
            trace_ctx.traceFlags = c_trace.traceFlags;
            auto result = segment->Search(plan,
                                          phg_ptr,
                                          timestamp,
                                          cancel_token,
                                          consistency_level,
                                          collection_ttl,
                                          entity_ttl_physical_time_us,
                                          filter_only,
                                          enable_expr_cache);
            return std::move(*result);
        });

    return new milvus::futures::CFuture(std::move(future));
}
```

### Key Future Operations

**`CFuture::get()`** - Implemented in `internal/core/src/futures/Future.h:120-125`:
- Blocks calling thread until future resolves
- Returns pointer to result or throws exception
- Used by Go's `BlockAndLeakyGet()` wrapper

**`CFuture::cancel()`** - Cancellation mechanism:
- Triggers `cancel_token` inside lambda
- Segment operations check token periodically
- Enables early termination of long searches

**Thread Pool Management:**
- Global CPU executor shared across all async operations [internal/core/src/futures/Executor.cpp:29-31]()
- Configurable pool size based on hardware [internal/core/src/storage/ThreadPool.h:44-54]()
- Priority-based scheduling (HIGH for searches) [internal/core/src/futures/Executor.h:36]()

### AsyncRetrieve Pattern

Retrieve operations follow identical pattern:

```cpp
// From internal/core/src/segcore/segment_c.cpp:272-327
CFuture*
AsyncRetrieve(CTraceContext c_trace,
              CSegmentInterface c_segment,
              CRetrievePlan c_plan,
              uint64_t timestamp,
              int64_t limit_size,
              bool ignore_non_pk,
              int32_t consistency_level,
              uint64_t collection_ttl,
              int64_t entity_ttl_physical_time_us) {
    SCOPE_CGO_CALL_METRIC();

    auto segment = static_cast<milvus::segcore::SegmentInterface*>(c_segment);
    auto plan = static_cast<milvus::query::RetrievePlan*>(c_plan);

    auto future =
        milvus::futures::Future<milvus::proto::segcore::RetrieveResults>::async(
            milvus::futures::getGlobalCPUExecutor(),
            milvus::futures::ExecutePriority::HIGH,
            [c_trace,
             segment,
             plan,
             timestamp,
             limit_size,
             ignore_non_pk,
             consistency_level,
             collection_ttl,
             entity_ttl_physical_time_us](folly::CancellationToken cancel_token) {
                milvus::tracer::TraceContext trace_ctx;
                trace_ctx.traceID = c_trace.traceID;
                trace_ctx.spanID = c_trace.spanID;
                trace_ctx.traceFlags = c_trace.traceFlags;
                auto result = segment->Retrieve(&trace_ctx,
                                               plan,
                                               timestamp,
                                               limit_size,
                                               ignore_non_pk,
                                               cancel_token,
                                               consistency_level,
                                               collection_ttl,
                                               entity_ttl_physical_time_us);
                return std::move(*result);
            });

    return new milvus::futures::CFuture(std::move(future));
}
```

Implementation structure:
1. Cast C types to C++ types
2. Create `Future<proto::segcore::RetrieveResults>`
3. Lambda captures parameters and executes `segment->Retrieve()`
4. Returns result wrapped in `CFuture*`

Sources: [internal/core/src/segcore/segment_c.cpp:206-270](), [internal/core/src/segcore/segment_c.cpp:272-327](), [internal/core/src/futures/Future.h:120-125]()

---

## Data Loading Operations

The C API provides functions to load field data and indexes into segments. These operations populate the in-memory segment representation from object storage, using different storage formats (V1 binlog vs V2 parquet column groups).

### Field Data Loading Flow

```mermaid
sequenceDiagram
    participant Go as "Go Code"
    participant CAPI as "C API (segment_c.cpp)"
    participant Seg as "ChunkedSegmentSealedImpl"
    participant Trans as "ChunkTranslator/<br/>GroupChunkTranslator"
    participant CSlot as "CacheSlot"
    participant Storage as "MinIO/S3"
    
    Go->>CAPI: LoadFieldData(proto bytes)
    CAPI->>CAPI: Unmarshal LoadFieldDataInfo proto
    CAPI->>Seg: LoadFieldData(load_info)
    
    alt Storage Version 2 (Column Groups)
        Seg->>Seg: load_column_group_data_internal()
        Seg->>Trans: Create GroupChunkTranslator
        Trans->>Trans: Parse manifest, get field_id_mapping
        Seg->>CSlot: CreateCacheSlot(translator)
        Note over Seg: Create ProxyChunkColumn for each field
        Seg->>Seg: load_field_data_common(field_id, column, ...)
    else Storage Version 1 (Binlog)
        Seg->>Seg: load_field_data_internal()
        Seg->>Trans: Create ChunkTranslator
        Trans->>Storage: Read binlog files in parallel
        Storage-->>Trans: Raw field data
        Trans->>Trans: Create chunks with mmap if enabled
        Seg->>CSlot: CreateCacheSlot(translator)
        Seg->>Seg: MakeChunkedColumnBase(data_type, translator)
    end
    
    CSlot->>CSlot: Register with cache manager
    Seg->>Seg: Update field_data_ready_bitset_
    Seg-->>CAPI: void return
    CAPI-->>Go: CStatus{Success}
```

**`LoadFieldData()`** - Loads field data into segment from storage

```cpp
// From internal/core/src/segcore/segment_c.h:168-171
CStatus
LoadFieldData(CTraceContext c_trace,
              CSegmentInterface c_segment,
              CLoadFieldDataInfo c_load_field_data_info);
```

Implementation steps:

```cpp
// From internal/core/src/segcore/segment_c.cpp:329-362
CStatus
LoadFieldData(CTraceContext c_trace,
              CSegmentInterface c_segment,
              CLoadFieldDataInfo c_load_field_data_info) {
    SCOPE_CGO_CALL_METRIC();

    try {
        auto segment = (milvus::segcore::SegmentInterface*)c_segment;
        auto load_info_proto = (milvus::proto::segcore::LoadFieldDataInfo*)
            c_load_field_data_info;

        milvus::OpContext op_ctx;
        op_ctx.cancellation_token = c_trace.cancellation_token;
        op_ctx.runtime_load_priority = c_trace.runtime_load_priority;

        auto load_field_data_info =
            milvus::segcore::LoadFieldDataInfo::Parse(*load_info_proto);
        segment->LoadFieldData(load_field_data_info, &op_ctx);

        return milvus::SuccessCStatus();
    } catch (std::exception& e) {
        return milvus::FailureCStatus(&e);
    }
}
```

**Storage Format Handling:**

For **Storage V2** (column groups in parquet):
```cpp
// From internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:301-436
void
ChunkedSegmentSealedImpl::load_column_group_data_internal(
    const LoadFieldDataInfo& load_info, milvus::OpContext* op_ctx) {
    // ...
    auto translator = std::make_unique<storagev2translator::GroupChunkTranslator>(
        get_segment_id(),
        GroupChunkType::DEFAULT,
        field_metas,
        column_group_info,
        insert_files,
        info.enable_mmap,
        mmap_config.GetMmapPopulate(),
        milvus_field_ids.size(),
        load_info.load_priority);
    // ...
    auto chunked_column_group =
        std::make_shared<ChunkedColumnGroup>(std::move(translator));
    // ...
    for (const auto& field_id : milvus_field_ids) {
        auto column = std::make_shared<ProxyChunkColumn>(
            chunked_column_group, field_id, field_meta);
        load_field_data_common(field_id, column, num_rows, op_ctx);
    }
}
```

For **Storage V1** (binlog files):
```cpp
// From internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:439-525
void
ChunkedSegmentSealedImpl::load_field_data_internal(
    const LoadFieldDataInfo& load_info, milvus::OpContext* op_ctx) {
    // ...
    auto translator = std::make_unique<storagev1translator::ChunkTranslator>(
        this->get_segment_id(),
        field_meta,
        field_data_info,
        file_infos,
        info.enable_mmap,
        mmap_config.GetMmapPopulate(),
        load_info.load_priority);
    // ...
    auto column = MakeChunkedColumnBase(
        data_type, std::move(translator), field_meta);
    // ...
    load_field_data_common(field_id, column, num_rows, op_ctx);
}
```

### Index Loading

**`LoadIndex()`** - Loads vector or scalar index into sealed segment

```cpp
// From internal/core/src/segcore/segment_c.h:173-176
CStatus
LoadIndex(CTraceContext c_trace,
          CSegmentInterface c_segment,
          CLoadIndexInfo c_load_index_info);
```

Implementation pattern:

```cpp
// From internal/core/src/segcore/segment_c.cpp:364-418
CStatus
LoadIndex(CTraceContext c_trace,
          CSegmentInterface c_segment,
          CLoadIndexInfo c_load_index_info) {
    SCOPE_CGO_CALL_METRIC();

    try {
        auto segment_interface = (milvus::segcore::SegmentInterface*)c_segment;

        milvus::OpContext op_ctx;
        op_ctx.cancellation_token = c_trace.cancellation_token;
        op_ctx.runtime_load_priority = c_trace.runtime_load_priority;

        auto segment = dynamic_cast<milvus::segcore::SegmentSealed*>(
            segment_interface);
        AssertInfo(segment != nullptr, "segment conversion to sealed type failed");

        auto load_index_info = (milvus::proto::segcore::LoadIndexInfo*)
            c_load_index_info;
        auto index_info = milvus::segcore::LoadIndexInfo::Parse(*load_index_info);
        segment->LoadIndex(index_info, &op_ctx);

        return milvus::SuccessCStatus();
    } catch (std::exception& e) {
        return milvus::FailureCStatus(&e);
    }
}
```

**Index Types Supported:**

Vector Indexes:
- `IVF_FLAT` / `IVF_FLAT_CC` - Inverted file with flat quantization
- `HNSW` - Hierarchical navigable small world graph
- `DiskANN` - Disk-based approximate nearest neighbor
- `SCANN` - Scalable nearest neighbors
- And others via Knowhere library [internal/core/src/index/IndexFactory.cpp:185-200]()

Scalar Indexes:
- Inverted index for scalar fields [internal/core/src/index/IndexFactory.cpp:69-75]()
- Sorted index for range queries [internal/core/src/index/IndexFactory.cpp:84]()
- Bitmap index for categorical fields [internal/core/src/index/IndexFactory.cpp:77-78]()
- Ngram inverted index for text matching [internal/core/src/indexbuilder/ScalarIndexCreator.cpp:43-61]()

Sources: [internal/core/src/segcore/segment_c.cpp:329-418](), [internal/core/src/segcore/ChunkedSegmentSealedImpl.cpp:101-525]()

---

## Search and Query Operations

### Search Flow

```mermaid
graph TB
    subgraph "Go Layer"
        GoSearch["segment.Search()"]
    end
    
    subgraph "C API"
        AsyncSearch["AsyncSearch()"]
        Future["CFuture*"]
    end
    
    subgraph "C++ Execution Thread"
        SegSearch["segment->Search()"]
        Visitor["ExecPlanNodeVisitor"]
        VectorSearch["vector_search()"]
        
        subgraph "Search Execution"
            CheckIndex["Has index?"]
            IdxSearch["SearchOnSealedIndex()"]
            RawSearch["SearchOnSealedColumn()"]
        end
        
        FillPK["FillPrimaryKeys()"]
        FillTarget["FillTargetEntry()"]
    end
    
    GoSearch --> AsyncSearch
    AsyncSearch --> Future
    Future --> SegSearch
    SegSearch --> Visitor
    Visitor --> VectorSearch
    
    VectorSearch --> CheckIndex
    CheckIndex -->|Yes| IdxSearch
    CheckIndex -->|No| RawSearch
    
    IdxSearch --> FillPK
    RawSearch --> FillPK
    FillPK --> FillTarget
    FillTarget --> Future
```

**Search API Function:**

```cpp
// From internal/core/src/segcore/segment_c.h:178-187
CFuture*
AsyncSearch(CTraceContext c_trace,
            CSegmentInterface c_segment,
            CSearchPlan c_plan,
            CPlaceholderGroup c_placeholder_group,
            uint64_t timestamp,
            int32_t consistency_level,
            uint64_t collection_ttl,
            int64_t entity_ttl_physical_time_us,
            bool filter_only,
            bool enable_expr_cache);
```

The implementation creates a future that executes the search:
1. **Trace Context Setup** - Captures trace information for observability [internal/core/src/segcore/segment_c.cpp:230-233]()
2. **Cancel Token** - Supports search cancellation [internal/core/src/segcore/segment_c.cpp:235]()
3. **Search Execution** - Calls `segment->Search()` [internal/core/src/segcore/segment_c.cpp:236-239]()

Sources: [internal/core/src/segcore/segment_c.cpp:206-327](), [internal/core/src/segcore/SegmentInterface.cpp:94-193]()

---

## Deletion Operations

Segments support deletion of records by primary key through the C API.

**`Delete()`** - Deletes records from segment

```cpp
// From internal/core/src/segcore/segment_c.h:200-205
CStatus
Delete(CSegmentInterface c_segment,
       int64_t size,
       const IdArray* pks,
       const uint64_t* timestamps);
```

Implementation pattern:
1. Parse primary keys from the provided array [internal/core/src/segcore/segment_c.cpp:440]()
2. Update delete records in growing or sealed segments

Sources: [internal/core/src/segcore/segment_c.cpp:437-551]()

---

## Memory Management and Cleanup

The C API follows explicit memory management rules to prevent leaks across the CGO boundary.

```mermaid
graph TB
    subgraph "Creation"
        Create["NewSegment()"]
        CreateResult["Returns CSegmentInterface*"]
    end
    
    subgraph "Usage"
        Search["AsyncSearch()"]
        SearchResult["Returns CFuture*"]
        GetResult["future.get()"]
        ResultPtr["Returns CSearchResult*"]
    end
    
    subgraph "Cleanup"
        DeleteSeg["DeleteSegment(segment)"]
        DeleteResult["DeleteSearchResult(result)"]
        DeleteFuture["DeleteFuture(future)"]
    end
    
    Create --> CreateResult
    CreateResult --> Search
    Search --> SearchResult
    SearchResult --> GetResult
    GetResult --> ResultPtr
    
    CreateResult -.Must call.-> DeleteSeg
    ResultPtr -.Must call.-> DeleteResult
    SearchResult -.Must call.-> DeleteFuture
```

### Deletion Functions

- `DeleteSegment(CSegmentInterface c_segment)` [internal/core/src/segcore/segment_c.cpp:189-192]()
- `ClearSegmentData(CSegmentInterface c_segment)` [internal/core/src/segcore/segment_c.cpp:194-197]()
- `DeleteSearchResult(CSearchResult search_result)` [internal/core/src/segcore/segment_c.cpp:199-202]()
- `DeleteRetrieveResult(CRetrieveResult* retrieve_result)` [internal/core/src/segcore/segment_c.cpp:204-209]()

Sources: [internal/core/src/segcore/segment_c.cpp:189-209]()

---

## Error Handling and Protobuf Serialization

All C API functions return `CStatus` to indicate success or failure. Complex payloads are transferred via serialized protobuf blobs parsed using helper methods like `milvus::segcore::LoadFieldDataInfo::Parse(*load_info_proto)` [internal/core/src/segcore/segment_c.cpp:329-362]().

Sources: [internal/core/src/common/common_type_c.h:19-30](), [internal/core/src/segcore/segment_c.cpp:329-550]()

---

