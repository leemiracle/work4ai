<!-- source: DeepWiki mcp.deepwiki.com · repo antgroup/vsag · page 3 Data Management · fetched 2026-11-22 -->

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/vsag/index.h](include/vsag/index.h)
- [include/vsag/index_features.h](include/vsag/index_features.h)
- [src/algorithm/hgraph.cpp](src/algorithm/hgraph.cpp)
- [src/algorithm/hgraph.h](src/algorithm/hgraph.h)
- [src/algorithm/inner_index_interface.cpp](src/algorithm/inner_index_interface.cpp)
- [src/algorithm/inner_index_interface.h](src/algorithm/inner_index_interface.h)
- [src/index/index_impl.h](src/index/index_impl.h)
- [src/io/basic_io.h](src/io/basic_io.h)
- [src/io/memory_block_io.h](src/io/memory_block_io.h)
- [src/io/memory_block_io_test.cpp](src/io/memory_block_io_test.cpp)
- [src/io/memory_io.cpp](src/io/memory_io.cpp)
- [src/io/memory_io.h](src/io/memory_io.h)
- [src/io/memory_io_test.cpp](src/io/memory_io_test.cpp)
- [src/metric_type.h](src/metric_type.h)
- [src/quantization/computer.h](src/quantization/computer.h)
- [src/quantization/fp32_quantizer.h](src/quantization/fp32_quantizer.h)
- [src/quantization/fp32_quantizer_test.cpp](src/quantization/fp32_quantizer_test.cpp)
- [src/quantization/quantizer.h](src/quantization/quantizer.h)
- [src/quantization/quantizer_test.h](src/quantization/quantizer_test.h)
- [tests/test_hgraph.cpp](tests/test_hgraph.cpp)
- [tests/test_index.cpp](tests/test_index.cpp)
- [tests/test_index.h](tests/test_index.h)

</details>



This document describes the data management subsystems in vsag, covering how vectors, graphs, and metadata are stored, compressed, serialized, and accessed. Data management provides the foundational storage abstractions that index algorithms build upon.

For information about specific index algorithm implementations, see [Index Algorithms](#2). For performance optimization techniques that use these storage systems, see [Performance Optimizations](#4).

---

## Overview

The vsag data management layer consists of six major subsystems:

| Subsystem | Purpose | Key Abstractions |
|-----------|---------|------------------|
| **Vector Storage** | Store and retrieve vector data with various I/O backends | `BasicIO`, `MemoryIO`, `MemoryBlockIO`, `FlattenInterface` |
| **Graph Structures** | Manage graph connectivity for navigation-based indexes | `GraphInterface`, `SparseGraphDataCell` |
| **Quantization** | Compress vectors to reduce memory footprint | `Quantizer<T>`, `Computer<T>`, quantizer implementations |
| **Serialization** | Persist and load index data structures | `StreamWriter`, `StreamReader`, `BinarySet`, `ReaderSet` |
| **Filtering** | Support filtered search operations | `Filter`, `AttributeInvertedInterface`, filter wrappers |
| **ID Mapping** | Map external user IDs to internal sequential IDs | `LabelTable` |

Each subsystem is designed with template-based abstractions to support multiple implementations and optimization strategies.

**Sources:** [src/algorithm/hgraph.h:1-386](), [src/algorithm/inner_index_interface.h:1-466](), [include/vsag/index.h:1-601]()

---

## Data Management Architecture

```mermaid
graph TB
    subgraph "Index Algorithms Layer"
        HGraph["HGraph"]
        HNSW["HNSW"]
        IVF["IVF"]
    end
    
    subgraph "Storage Abstraction Layer"
        FlattenInterface["FlattenInterface<br/>Vector Storage API"]
        GraphInterface["GraphInterface<br/>Graph Storage API"]
        ExtraInfoInterface["ExtraInfoInterface<br/>Metadata Storage"]
    end
    
    subgraph "I/O Backend Layer"
        BasicIO["BasicIO&lt;IOTmpl&gt;<br/>CRTP Base"]
        MemoryIO["MemoryIO<br/>Contiguous Memory"]
        MemoryBlockIO["MemoryBlockIO<br/>Fixed-Size Blocks"]
        MMapIO["MMapIO<br/>File-Mapped"]
    end
    
    subgraph "Quantization Layer"
        Quantizer["Quantizer&lt;QuantT&gt;<br/>Compression API"]
        Computer["Computer&lt;QuantT&gt;<br/>Distance Computation"]
        FP32["FP32Quantizer"]
        SQ8["SQ8Quantizer"]
        PQ["PQQuantizer"]
        RaBitQ["RaBitQQuantizer"]
    end
    
    subgraph "Serialization Layer"
        StreamWriter["StreamWriter<br/>Write Operations"]
        StreamReader["StreamReader<br/>Read Operations"]
        BinarySet["BinarySet<br/>Memory Serialization"]
        ReaderSet["ReaderSet<br/>Stream Deserialization"]
    end
    
    subgraph "Filtering & Mapping Layer"
        LabelTable["LabelTable<br/>ID Mapping"]
        AttrInverted["AttributeInvertedInterface<br/>Attribute Index"]
        FilterWrappers["InnerIdWrapperFilter<br/>ExtraInfoWrapperFilter"]
    end
    
    HGraph --> FlattenInterface
    HGraph --> GraphInterface
    HGraph --> ExtraInfoInterface
    HGraph --> LabelTable
    HGraph --> AttrInverted
    
    HNSW --> FlattenInterface
    IVF --> FlattenInterface
    
    FlattenInterface --> Quantizer
    FlattenInterface --> BasicIO
    GraphInterface --> BasicIO
    ExtraInfoInterface --> BasicIO
    
    BasicIO --> MemoryIO
    BasicIO --> MemoryBlockIO
    BasicIO --> MMapIO
    
    Quantizer --> FP32
    Quantizer --> SQ8
    Quantizer --> PQ
    Quantizer --> RaBitQ
    
    Quantizer --> Computer
    Computer --> StreamWriter
    
    FlattenInterface --> StreamWriter
    GraphInterface --> StreamWriter
    
    StreamWriter --> BinarySet
    StreamReader --> ReaderSet
    
    style FlattenInterface fill:#f9f9f9
    style GraphInterface fill:#f9f9f9
    style BasicIO fill:#e8e8e8
    style Quantizer fill:#f0f0f0
    style LabelTable fill:#f9f9f9
```

**Architecture Overview Diagram**

This diagram shows the layered architecture of data management. Index algorithms interact with high-level storage abstractions (`FlattenInterface`, `GraphInterface`), which delegate to I/O backends and quantization layers for actual storage and compression.

**Sources:** [src/algorithm/hgraph.h:334-384](), [src/io/basic_io.h:1-235](), [src/quantization/quantizer.h:1-246](), [src/algorithm/inner_index_interface.h:419-463]()

---

## Vector Storage and I/O

Vector storage is managed through a three-tier abstraction:

1. **FlattenInterface**: High-level vector storage API
2. **BasicIO<IOTmpl>**: CRTP-based I/O abstraction
3. **Concrete I/O implementations**: MemoryIO, MemoryBlockIO, MMapIO

### BasicIO Template (CRTP Pattern)

The `BasicIO<IOTmpl>` template uses the Curiously Recurring Template Pattern (CRTP) to provide a compile-time polymorphic I/O interface with zero overhead:

```mermaid
classDiagram
    class BasicIO~IOTmpl~ {
        +Write(data, size, offset)
        +Read(size, offset, data) bool
        +Read(size, offset, need_release) uint8_t*
        +MultiRead(datas, sizes, offsets, count) bool
        +Prefetch(offset, cache_line)
        +Serialize(writer)
        +Deserialize(reader)
        #allocator_ Allocator*
        #size_ uint64_t
    }
    
    class MemoryIO {
        +WriteImpl(data, size, offset)
        +ReadImpl(size, offset, data) bool
        +DirectReadImpl(size, offset, need_release) uint8_t*
        +MultiReadImpl(datas, sizes, offsets, count) bool
        +PrefetchImpl(offset, cache_line)
        -start_ uint8_t*
        -check_and_realloc(size)
    }
    
    class MemoryBlockIO {
        +WriteImpl(data, size, offset)
        +ReadImpl(size, offset, data) bool
        +DirectReadImpl(size, offset, need_release) uint8_t*
        +MultiReadImpl(datas, sizes, offsets, count) bool
        +PrefetchImpl(offset, cache_line)
        -blocks_ Vector~uint8_t*~
        -block_size_ uint64_t
        -block_bit_ uint64_t
        -in_block_mask_ uint64_t
        -get_data_ptr(offset) uint8_t*
        -check_in_one_block(off1, off2) bool
    }
    
    BasicIO~IOTmpl~ <|-- MemoryIO : CRTP
    BasicIO~IOTmpl~ <|-- MemoryBlockIO : CRTP
```

**BasicIO Class Hierarchy**

The CRTP pattern enables static dispatch to derived implementations without virtual function overhead. Each derived class must implement `*Impl` methods that are called through the base class interface.

**Sources:** [src/io/basic_io.h:38-196](), [src/io/memory_io.h:27-77](), [src/io/memory_block_io.h:24-92]()

### MemoryIO: Contiguous Storage

`MemoryIO` provides contiguous memory storage using dynamic reallocation:

| Feature | Implementation |
|---------|----------------|
| **Memory Layout** | Single contiguous buffer (`start_`) |
| **Reallocation** | `Allocator::Reallocate()` when size exceeds capacity |
| **Direct Read** | Returns pointer into buffer (zero-copy) |
| **Performance** | Fast for sequential access, potential fragmentation on resize |

Key methods in [src/io/memory_io.cpp:20-56]():
- `WriteImpl`: Reallocates if necessary, then `memcpy` at offset
- `DirectReadImpl`: Returns `start_ + offset` (no allocation)
- `MultiReadImpl`: Sequential reads with validation

**Sources:** [src/io/memory_io.h:27-77](), [src/io/memory_io.cpp:1-57]()

### MemoryBlockIO: Block-Based Storage

`MemoryBlockIO` uses fixed-size blocks to avoid reallocation overhead and memory fragmentation:

| Feature | Implementation |
|---------|----------------|
| **Memory Layout** | Array of fixed-size blocks (`blocks_` vector) |
| **Block Size** | Default 128MB, configurable via constructor |
| **Block Addressing** | `block_no = offset >> block_bit_`, `block_offset = offset & in_block_mask_` |
| **Direct Read** | Returns pointer within block, or allocates copy if spans blocks |
| **Performance** | Predictable allocation, good for large datasets |

The block addressing scheme in [src/io/memory_block_io.h:67-77]() enables O(1) offset-to-pointer conversion:

```cpp
const uint8_t* get_data_ptr(uint64_t offset) const {
    auto block_no = offset >> block_bit_;
    auto block_off = offset & in_block_mask_;
    return blocks_[block_no] + block_off;
}
```

**Sources:** [src/io/memory_block_io.h:24-92](), [src/io/memory_block_io_test.cpp:1-44]()

### FlattenInterface: Vector Storage API

`FlattenInterface` wraps I/O backends with vector-specific operations and integrates quantization:

```mermaid
graph LR
    FlattenInterface["FlattenInterface"]
    
    subgraph "Core Operations"
        Train["Train(data, count)"]
        InsertVector["InsertVector(data, id)"]
        GetVector["GetVector(id, dest)"]
    end
    
    subgraph "Integrated Components"
        Quantizer["Quantizer&lt;QuantT&gt;"]
        BasicIO["BasicIO&lt;IOTmpl&gt;"]
        Computer["Computer&lt;QuantT&gt;"]
    end
    
    FlattenInterface --> Train
    FlattenInterface --> InsertVector
    FlattenInterface --> GetVector
    
    Train --> Quantizer
    InsertVector --> Quantizer
    InsertVector --> BasicIO
    GetVector --> BasicIO
    GetVector --> Quantizer
    
    Quantizer --> Computer
```

**FlattenInterface Data Flow**

`FlattenInterface` coordinates quantization and storage:
1. **Train**: Learns quantizer parameters from training data
2. **InsertVector**: Encodes vector via quantizer, writes code to I/O backend
3. **GetVector**: Reads code from I/O, decodes via quantizer

The `code_size_` member determines storage size per vector, computed by the quantizer during initialization.

**Sources:** [src/algorithm/hgraph.cpp:60-82](), [src/algorithm/hgraph.h:334-336]()

---

## Graph Structures

Graph-based indexes (HGraph, HNSW, Pyramid) store neighbor connectivity using `GraphInterface`:

### GraphInterface Abstraction

```mermaid
classDiagram
    class GraphInterface {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        +GetNeighborSize(id) uint32_t
        +MaximumDegree() uint32_t
        +TotalCount() uint64_t
        +InMemory() bool
        +Serialize(writer)
        +Deserialize(reader)
        #maximum_degree_ uint32_t
        #max_capacity_ uint64_t
    }
    
    class SparseGraphDataCell {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        -data_ UnorderedMap~InnerIdType, Vector~InnerIdType~~
        -io_ BasicIO*
    }
    
    class DenseGraphDataCell {
        +GetNeighbors(id, count) InnerIdType*
        +SetNeighbors(id, neighbors, count)
        -io_ BasicIO*
        -layout_ Fixed~max_degree + 1~ * id
    }
    
    GraphInterface <|-- SparseGraphDataCell : implements
    GraphInterface <|-- DenseGraphDataCell : implements
```

**GraphInterface Implementations**

- **SparseGraphDataCell**: Uses `UnorderedMap` for sparse graphs (route graphs in HGraph)
- **DenseGraphDataCell**: Uses fixed-layout storage for dense graphs (bottom graph in HGraph)

**Sources:** [src/algorithm/hgraph.h:337-339](), [src/algorithm/hgraph.cpp:946-949]()

### Graph Storage in HGraph

HGraph uses a hierarchical graph structure with different storage strategies:

```mermaid
graph TB
    subgraph "HGraph Structure"
        EntryPoint["entry_point_id_<br/>InnerIdType"]
        
        subgraph "Route Graphs (Sparse)"
            RouteGraphs["route_graphs_<br/>Vector&lt;GraphInterfacePtr&gt;"]
            Level2["Route Graph Level 2<br/>SparseGraphDataCell"]
            Level1["Route Graph Level 1<br/>SparseGraphDataCell"]
        end
        
        subgraph "Bottom Graph (Dense)"
            BottomGraph["bottom_graph_<br/>GraphInterfacePtr"]
            DenseCell["Dense Storage<br/>All base vectors"]
        end
    end
    
    EntryPoint --> Level2
    Level2 --> Level1
    Level1 --> BottomGraph
    
    RouteGraphs --> Level2
    RouteGraphs --> Level1
    BottomGraph --> DenseCell
    
    Level2 -.- SparseMap["UnorderedMap storage<br/>~5% of vectors"]
    Level1 -.- SparseMap2["UnorderedMap storage<br/>~20% of vectors"]
    DenseCell -.- DenseLayout["Fixed layout<br/>degree * sizeof(InnerIdType)"]
```

**HGraph Hierarchical Storage**

HGraph's hierarchical design in [src/algorithm/hgraph.h:337-339]() uses:
- **Route graphs**: Sparse storage via `SparseGraphDataCell`, generated probabilistically during build
- **Bottom graph**: Dense storage for all vectors, supports efficient navigation

The route graphs enable efficient multi-level search with reduced memory overhead for upper levels.

**Sources:** [src/algorithm/hgraph.cpp:68-69](), [src/algorithm/hgraph.cpp:639-647](), [src/algorithm/hgraph.h:337-339]()

---

## Quantization and Compression

Quantization reduces memory footprint by encoding float32 vectors into compressed representations. The quantization layer provides a template-based framework with multiple implementations.

### Quantizer Template Design

```mermaid
classDiagram
    class Quantizer~QuantT~ {
        +Train(data, count) bool
        +EncodeOne(data, codes) bool
        +EncodeBatch(data, codes, count) bool
        +DecodeOne(codes, data) bool
        +DecodeBatch(codes, data, count) bool
        +Compute(codes1, codes2) float
        +ProcessQuery(query, computer)
        +ComputeDist(computer, codes, dists)
        +FactoryComputer() Computer~QuantT~
        +Serialize(writer)
        +Deserialize(reader)
        #dim_ int
        #code_size_ uint64_t
        #metric_ MetricType
        #is_trained_ bool
        #allocator_ Allocator*
    }
    
    class Computer~QuantT~ {
        +SetQuery(query)
        +ComputeDist(codes, dists)
        +ScanBatchDists(count, codes, dists)
        +ComputeDistsBatch4(codes1-4, dists1-4)
        -quantizer_ QuantT*
        -buf_ uint8_t*
        -raw_query_ Vector~float~
        -allocator_ Allocator*
    }
    
    class FP32Quantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        +DecodeOneImpl(codes, data) bool
        +ComputeImpl(codes1, codes2) float
        +ProcessQueryImpl(query, computer)
        +ComputeDistImpl(computer, codes, dists)
    }
    
    class SQ8Quantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        +DecodeOneImpl(codes, data) bool
        -min_ Vector~float~
        -diff_ Vector~float~
    }
    
    class PQQuantizer~metric~ {
        +TrainImpl(data, count) bool
        +EncodeOneImpl(data, codes) bool
        -subspace_centroids_ Vector~float~
        -nsub_ int
    }
    
    Quantizer~QuantT~ <|-- FP32Quantizer~metric~ : CRTP
    Quantizer~QuantT~ <|-- SQ8Quantizer~metric~ : CRTP
    Quantizer~QuantT~ <|-- PQQuantizer~metric~ : CRTP
    
    Quantizer~QuantT~ --> Computer~QuantT~ : creates
    Computer~QuantT~ --> Quantizer~QuantT~ : uses
```

**Quantizer Template Architecture**

The CRTP pattern enables:
- **Static dispatch**: Zero overhead compared to virtual functions
- **Type-safe Computer pairing**: Each quantizer gets a typed `Computer<QuantT>`
- **Optimized distance computation**: Quantizer-specific implementations

**Sources:** [src/quantization/quantizer.h:35-246](), [src/quantization/computer.h:38-117]()

### Quantizer Implementations

| Quantizer | Code Size | Compression Ratio | Accuracy | Use Case |
|-----------|-----------|-------------------|----------|----------|
| **FP32** | `dim * 4 bytes` | 1x (no compression) | 100% | Baseline, high precision |
| **FP16** | `dim * 2 bytes` | 2x | ~99.9% | Balanced accuracy/memory |
| **SQ8** | `dim * 1 byte` | 4x | ~95% | Good compression, moderate accuracy |
| **SQ4** | `dim * 0.5 bytes` | 8x | ~90% | High compression |
| **PQ** | `nsub * 1 byte` | `dim/nsub` x | Configurable | Extreme compression |
| **RaBitQ** | `dim/8 bytes + residual` | Variable | ~85% | Binary + residual refinement |

### FP32Quantizer: Identity Encoding

`FP32Quantizer` provides no compression but establishes the baseline interface:

```cpp
// From fp32_quantizer.h - no actual compression
bool EncodeOneImpl(const DataType* data, uint8_t* codes) {
    memcpy(codes, data, dim_ * sizeof(float));
    return true;
}

bool DecodeOneImpl(const uint8_t* codes, DataType* data) {
    memcpy(data, codes, dim_ * sizeof(float));
    return true;
}
```

The `ProcessQueryImpl` method in [src/quantization/fp32_quantizer.h:61-62]() prepares distance computation by storing the raw query in the `Computer` object for SIMD-optimized distance calculations.

**Sources:** [src/quantization/fp32_quantizer.h:26-91](), [src/quantization/fp32_quantizer_test.cpp:1-100]()

### Computer: Distance Computation State

The `Computer<QuantT>` class maintains per-query state for optimized distance computation:

```mermaid
sequenceDiagram
    participant Query as Query Vector
    participant Computer as Computer<QuantT>
    participant Quantizer as Quantizer<QuantT>
    participant Codes as Encoded Vectors
    
    Query->>Computer: SetQuery(query)
    Computer->>Quantizer: ProcessQuery(query, computer)
    Quantizer->>Computer: Stores preprocessed query state
    
    loop For each candidate
        Codes->>Computer: ComputeDist(codes, &dist)
        Computer->>Quantizer: ComputeDistImpl(computer, codes, &dist)
        Quantizer->>Computer: Returns computed distance
    end
    
    Note over Computer,Quantizer: Computer maintains:<br/>- Preprocessed query<br/>- Temporary buffers<br/>- SIMD-aligned data
```

**Computer Query Processing Flow**

The `Computer` object lifecycle:
1. **Creation**: Allocated once per search via `FactoryComputer()` [src/quantization/quantizer.h:152-155]()
2. **Query setup**: `SetQuery()` calls quantizer's `ProcessQuery()` to preprocess
3. **Distance computation**: Reused across multiple candidates with `ComputeDist()`
4. **Cleanup**: Destructor calls `ReleaseComputer()` to free buffers

This design amortizes query preprocessing cost across multiple distance calculations.

**Sources:** [src/quantization/computer.h:38-82](), [src/quantization/quantizer.h:152-166]()

### Quantization Integration in FlattenInterface

`FlattenInterface` integrates quantization for transparent compressed storage:

```mermaid
graph LR
    subgraph "Write Path"
        RawVec["float* vector<br/>dim floats"]
        Encode["EncodeOne()<br/>Quantizer"]
        Codes["uint8_t* codes<br/>code_size bytes"]
        Write["Write()<br/>BasicIO"]
        Storage["Storage Backend"]
    end
    
    subgraph "Read Path"
        ReadOp["Read()<br/>BasicIO"]
        ReadCodes["uint8_t* codes"]
        Decode["DecodeOne()<br/>Quantizer"]
        OutVec["float* vector"]
    end
    
    RawVec --> Encode --> Codes --> Write --> Storage
    Storage --> ReadOp --> ReadCodes --> Decode --> OutVec
    
    style Encode fill:#f0f0f0
    style Decode fill:#f0f0f0
```

**FlattenInterface Quantization Pipeline**

The quantization is transparent to index algorithms - they always work with float vectors, while `FlattenInterface` handles encoding/decoding automatically at storage boundaries.

**Sources:** [src/algorithm/hgraph.cpp:60-66](), [tests/test_hgraph.cpp:137-249]()

---

## Serialization

Serialization enables index persistence and loading through a stream-based abstraction:

### StreamWriter and StreamReader

```mermaid
classDiagram
    class StreamWriter {
        +Write(data, size)
        +WriteObj~T~(obj)
        +WriteVector~T~(vec)
        +WriteString(str)
        +cursor_ uint64_t
    }
    
    class StreamReader {
        +Read(size, dest)
        +ReadObj~T~(obj)
        +ReadVector~T~(vec)
        +ReadString() string
        +cursor_ uint64_t
    }
    
    class BufferStreamWriter {
        +Write(data, size)
        -buffer_ char*
    }
    
    class WriteFuncStreamWriter {
        +Write(data, size)
        -write_func_ WriteFuncType
    }
    
    class IOStreamWriter {
        +Write(data, size)
        -stream_ ostream
    }
    
    class ReadFuncStreamReader {
        +Read(size, dest)
        -read_func_ ReadFuncType
    }
    
    class IOStreamReader {
        +Read(size, dest)
        -stream_ istream
    }
    
    StreamWriter <|-- BufferStreamWriter
    StreamWriter <|-- WriteFuncStreamWriter
    StreamWriter <|-- IOStreamWriter
    
    StreamReader <|-- ReadFuncStreamReader
    StreamReader <|-- IOStreamReader
```

**StreamWriter/StreamReader Hierarchy**

The stream abstraction supports multiple backends:
- **BufferStreamWriter**: Direct memory buffer
- **WriteFuncStreamWriter**: Custom write function (e.g., user-provided callback)
- **IOStreamWriter**: Standard C++ iostream
- **ReadFuncStreamReader**: Custom read function (supports Reader interface)
- **IOStreamReader**: Standard C++ istream

**Sources:** [src/algorithm/inner_index_interface.cpp:128-270]()

### Serialization Format

The serialization format includes metadata and index-specific data:

```mermaid
graph LR
    subgraph "Serialization Structure"
        Meta["Metadata<br/>SERIAL_META_KEY"]
        Index["Index Data<br/>index.GetName()"]
        Footer["Footer<br/>(optional)"]
    end
    
    subgraph "Metadata Contents"
        Version["Version Info"]
        EmptyFlag["Empty Index Flag"]
        IndexType["Index Type"]
    end
    
    subgraph "Index Data Contents"
        BasicInfo["Basic Info<br/>dim, metric, etc."]
        LabelInfo["Label Table<br/>ID mappings"]
        VectorData["Vector Data<br/>via FlattenInterface"]
        GraphData["Graph Data<br/>via GraphInterface"]
        ExtraInfo["Extra Info<br/>via ExtraInfoInterface"]
    end
    
    Meta --> Index --> Footer
    Meta --> Version
    Meta --> EmptyFlag
    Meta --> IndexType
    
    Index --> BasicInfo
    Index --> LabelInfo
    Index --> VectorData
    Index --> GraphData
    Index --> ExtraInfo
```

**Serialization Format Structure**

The format supports:
- **BinarySet**: In-memory binary dictionary [src/algorithm/inner_index_interface.cpp:128-148]()
- **ReaderSet**: Stream-based reading with lazy loading [src/algorithm/inner_index_interface.cpp:196-231]()
- **Iostream**: Standard file I/O [src/algorithm/inner_index_interface.cpp:244-270]()

**Sources:** [src/algorithm/inner_index_interface.cpp:128-278](), [src/algorithm/hgraph.cpp:280-298]()

### HGraph Serialization Example

HGraph serialization demonstrates the multi-component approach:

```cpp
// From hgraph.cpp serialization
void HGraph::Serialize(StreamWriter& writer) const {
    // 1. Basic info (JSON)
    auto basic_info = serialize_basic_info();  // dim, metric, count, etc.
    StreamWriter::WriteString(writer, basic_info.Dump());
    
    // 2. Label table (ID mappings)
    serialize_label_info(writer);
    
    // 3. Vector data
    basic_flatten_codes_->Serialize(writer);
    if (use_reorder_) {
        high_precise_codes_->Serialize(writer);
    }
    
    // 4. Graph structure
    bottom_graph_->Serialize(writer);
    for (auto& route_graph : route_graphs_) {
        route_graph->Serialize(writer);
    }
    
    // 5. Extra info and attributes
    if (extra_infos_) extra_infos_->Serialize(writer);
    if (attr_filter_index_) attr_filter_index_->Serialize(writer);
}
```

Each component serializes independently, enabling modular deserialization and potential lazy loading via `ReaderSet`.

**Sources:** [src/algorithm/hgraph.cpp:1630-1773]()

---

## Filtering and Attributes

Filtering enables subset search based on ID predicates or attribute constraints:

### Filter Interface Hierarchy

```mermaid
classDiagram
    class Filter {
        +CheckValid(id) bool
        +CheckValid(data) bool
        +ValidRatio() float
    }
    
    class BlackListFilter {
        +CheckValid(id) bool
        -filter_func_ function~bool(int64_t)~
        -bitset_ BitsetPtr
    }
    
    class InnerIdWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -label_table_ LabelTable
    }
    
    class ExtraInfoWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -extra_infos_ ExtraInfoInterface
    }
    
    Filter <|-- BlackListFilter : implements
    Filter <|-- InnerIdWrapperFilter : wraps
    Filter <|-- ExtraInfoWrapperFilter : wraps
    
    InnerIdWrapperFilter --> Filter : uses
    ExtraInfoWrapperFilter --> Filter : uses
```

**Filter Implementation Hierarchy**

The filter system supports two access patterns:
1. **ID-based filtering**: `CheckValid(int64_t id)` for user-facing external IDs
2. **Data-based filtering**: `CheckValid(const char* data)` for extra info filtering

**Sources:** [tests/test_index.cpp:492-524](), [src/algorithm/hgraph.cpp:795-802]()

### Filter Wrapping Pattern

Index implementations use wrapper filters to translate between external and internal representations:

```mermaid
sequenceDiagram
    participant User as User Filter
    participant Wrapper as InnerIdWrapperFilter
    participant LabelTable as LabelTable
    participant Index as Index Search
    
    User->>Wrapper: Create with external filter
    Wrapper->>LabelTable: Store reference
    
    Index->>Wrapper: CheckValid(inner_id)
    Wrapper->>LabelTable: GetLabelById(inner_id)
    LabelTable->>Wrapper: Returns external_id
    Wrapper->>User: CheckValid(external_id)
    User->>Wrapper: Returns bool
    Wrapper->>Index: Returns bool
```

**Filter Wrapping Flow**

The wrapping pattern in [src/algorithm/hgraph.cpp:795-802]() enables:
- Index algorithms to work with internal IDs exclusively
- Users to provide filters based on external IDs
- Automatic translation at filter evaluation time

**Sources:** [src/algorithm/hgraph.cpp:795-802](), [src/algorithm/inner_index_interface.cpp:78-126]()

### AttributeInvertedInterface: Attribute Indexing

For attribute-based filtering, `AttributeInvertedInterface` maintains an inverted index:

```mermaid
graph TB
    subgraph "Attribute Storage"
        AttrIndex["AttributeInvertedInterface"]
        AttrData["attribute → Set&lt;InnerIdType&gt;"]
    end
    
    subgraph "Operations"
        Insert["Insert(attrs, inner_id)"]
        Search["Search(attrs) Set&lt;InnerIdType&gt;"]
        Update["UpdateAttribute(inner_id, new_attrs, old_attrs)"]
    end
    
    subgraph "Integration"
        HGraph["HGraph"]
        SearchOp["KnnSearch with attr filter"]
    end
    
    AttrIndex --> AttrData
    
    Insert --> AttrData
    Search --> AttrData
    Update --> AttrData
    
    HGraph --> AttrIndex
    SearchOp --> Search
```

**Attribute Inverted Index Structure**

When `use_attribute_filter_` is enabled, the index maintains:
- Forward mapping: `inner_id → AttributeSet`
- Inverted mapping: `attribute → Set<InnerIdType>` for efficient lookup

Attribute filtering intersects search results with attribute match sets.

**Sources:** [src/algorithm/inner_index_interface.h:62-67](), [src/algorithm/hgraph.cpp:674-678]()

---

## ID Mapping

### LabelTable: External to Internal ID Mapping

The `LabelTable` class maps user-facing external IDs (int64_t) to internal sequential IDs (InnerIdType):

```mermaid
graph LR
    subgraph "External API"
        UserID["User ID<br/>int64_t"]
    end
    
    subgraph "LabelTable"
        ForwardMap["labels_<br/>Vector&lt;LabelType&gt;<br/>inner_id → label"]
        ReverseMap["label_lookup_<br/>UnorderedMap<br/>label → inner_id"]
    end
    
    subgraph "Internal Index"
        InnerID["Inner ID<br/>InnerIdType<br/>Sequential: 0, 1, 2..."]
    end
    
    UserID --> ReverseMap
    ReverseMap --> InnerID
    InnerID --> ForwardMap
    ForwardMap --> UserID
```

**LabelTable Bidirectional Mapping**

Key operations:
- **Insert(inner_id, label)**: Adds bidirectional mapping
- **GetInnerIdByLabel(label)**: Returns internal ID for user ID
- **GetLabelById(inner_id)**: Returns user ID for internal ID
- **CheckLabel(label)**: Tests if external ID exists

The table supports:
- **Duplicate handling**: Multiple user IDs can map to same internal ID when `compress_duplicate_data_` is enabled [src/algorithm/hgraph.h:57]()
- **Tombstone support**: Tracks removed IDs when `support_tombstone_` is enabled [src/algorithm/hgraph.h:58]()

**Sources:** [src/algorithm/inner_index_interface.h:431-432](), [src/algorithm/hgraph.cpp:609-710](), [tests/test_index.cpp:92-172]()

### ID Mapping in Search Operations

ID translation happens at API boundaries:

```mermaid
sequenceDiagram
    participant User as User
    participant API as Index API
    participant Core as Index Core
    participant LabelTable as LabelTable
    
    User->>API: KnnSearch(query, k, filter)
    API->>Core: KnnSearch (internal)
    
    Core->>Core: Search with inner IDs
    Core->>LabelTable: GetLabelById(inner_id)
    LabelTable->>Core: Returns external_id
    
    Core->>API: Results with external IDs
    API->>User: Dataset with external IDs
```

**ID Translation in Search Flow**

The translation occurs in [src/algorithm/hgraph.cpp:880-882]() during result construction, ensuring users never see internal IDs.

**Sources:** [src/algorithm/hgraph.cpp:880-882](), [src/algorithm/inner_index_interface.h:431-432]()

---

## Extra Info Storage

The `ExtraInfoInterface` provides arbitrary metadata storage per vector:

```mermaid
classDiagram
    class ExtraInfoInterface {
        +InsertExtraInfo(data, inner_id)
        +GetExtraInfoById(inner_id, dest)
        +ExtraInfoSize() uint64_t
        +Serialize(writer)
        +Deserialize(reader)
        +InMemory() bool
        #io_ BasicIO*
        #extra_info_size_ uint64_t
    }
    
    class ExtraInfoWrapperFilter {
        +CheckValid(inner_id) bool
        -external_filter_ FilterPtr
        -extra_infos_ ExtraInfoInterface*
    }
    
    ExtraInfoInterface --> BasicIO : uses
    ExtraInfoWrapperFilter --> ExtraInfoInterface : reads
```

**Extra Info Storage**

Extra info storage enables:
- **Metadata per vector**: Arbitrary binary blobs up to `extra_info_size_` bytes
- **Filter by extra info**: `ExtraInfoWrapperFilter` reads extra info and passes to user filter [src/algorithm/hgraph.cpp:797-798]()
- **Result enrichment**: Extra info returned with search results [src/algorithm/hgraph.cpp:875-887]()

Configuration:
```cpp
// Set extra_info_size in IndexCommonParam
IndexCommonParam common_param;
common_param.extra_info_size_ = 64;  // 64 bytes per vector

// Access in search results
auto results = index->KnnSearch(query, k, params);
const char* extra_infos = results->GetExtraInfos();
```

**Sources:** [src/algorithm/inner_index_interface.h:49-53](), [src/algorithm/hgraph.cpp:673-678](), [src/algorithm/hgraph.cpp:875-887]()

---

## Memory Management and Allocation

All data management components use a custom allocator interface:

### Allocator Interface

```mermaid
graph TB
    subgraph "Allocator Interface"
        Alloc["Allocator<br/>Virtual Interface"]
        Methods["Allocate(size)<br/>Deallocate(ptr)<br/>Reallocate(ptr, size)<br/>Name()"]
    end
    
    subgraph "Implementations"
        Default["DefaultAllocator<br/>malloc/free"]
        Safe["SafeAllocator<br/>Thread-safe wrapper"]
        Custom["User Custom<br/>Pool, Arena, etc."]
    end
    
    subgraph "Usage"
        BasicIO["BasicIO<br/>allocator_"]
        Quantizer["Quantizer<br/>allocator_"]
        LabelTable["LabelTable<br/>allocator_"]
        Vector["Vector&lt;T&gt;<br/>allocator_"]
    end
    
    Alloc --> Methods
    Alloc --> Default
    Alloc --> Safe
    Alloc --> Custom
    
    Default --> BasicIO
    Default --> Quantizer
    Default --> LabelTable
    Default --> Vector
```

**Allocator Usage Pattern**

All allocations flow through the allocator interface, enabling:
- **Custom memory management**: Users can provide pool allocators, NUMA-aware allocators, etc.
- **Memory tracking**: Wrapper allocators can track allocation statistics
- **Thread safety**: `SafeAllocator` adds locking for multi-threaded scenarios

The allocator is passed through `IndexCommonParam` during index creation [src/algorithm/inner_index_interface.h:35-68]().

**Sources:** [src/algorithm/inner_index_interface.h:35-68](), [src/io/basic_io.h:46-58](), [src/quantization/quantizer.h:38-39]()

---

## Performance Considerations

### Memory Layout Optimization

Data management components optimize memory layout for cache efficiency:

| Component | Optimization | Benefit |
|-----------|-------------|---------|
| **MemoryBlockIO** | Fixed block size (128MB default) | Reduces allocator overhead, improves cache locality |
| **DenseGraphDataCell** | Fixed-stride layout per vector | Sequential access during graph traversal |
| **Quantizer codes** | Compact encoding (SQ8: 1 byte/dim) | More vectors fit in cache |
| **Computer buffers** | SIMD-aligned allocations | Efficient SIMD distance computation |

### I/O Performance

```mermaid
graph LR
    subgraph "Read Patterns"
        Sequential["Sequential Read<br/>MemoryIO fastest"]
        Random["Random Access<br/>MemoryBlockIO better"]
        Prefetch["Prefetch<br/>PrefetchImpl()"]
    end
    
    subgraph "Write Patterns"
        Batch["Batch Write<br/>EncodeBatch()"]
        Streaming["Streaming<br/>Serialize()"]
    end
    
    subgraph "Optimizations"
        ZeroCopy["Zero-copy Read<br/>DirectReadImpl()"]
        BlockCache["Block Caching<br/>Fixed blocks"]
    end
    
    Sequential --> ZeroCopy
    Random --> BlockCache
    Batch --> Streaming
```

**I/O Performance Patterns**

Best practices:
- Use `MemoryIO` for small datasets or sequential access
- Use `MemoryBlockIO` for large datasets with random access [src/io/memory_block_io.h:84]()
- Batch operations (`EncodeBatch`, `MultiRead`) amortize overhead
- Prefetch graph neighbors before distance computation [src/algorithm/hgraph.cpp:95]()

**Sources:** [src/io/memory_block_io.h:80-90](), [src/algorithm/hgraph.cpp:93-96]()

---

## Summary

The data management layer provides:

1. **Flexible I/O**: Template-based abstractions supporting memory, block, and file-mapped backends
2. **Transparent quantization**: Automatic encoding/decoding with minimal overhead via CRTP
3. **Efficient serialization**: Stream-based format with multiple backend support
4. **Rich filtering**: ID-based and attribute-based filtering with wrapper pattern
5. **ID mapping**: Bidirectional mapping between external and internal ID spaces
6. **Custom allocation**: Pluggable allocator interface throughout the stack

These components work together to provide index algorithms with high-performance, flexible storage abstractions while maintaining clean separation of concerns.

**Sources:** [src/algorithm/hgraph.h:1-386](), [src/io/basic_io.h:1-235](), [src/quantization/quantizer.h:1-246](), [src/algorithm/inner_index_interface.h:1-466]()

---

