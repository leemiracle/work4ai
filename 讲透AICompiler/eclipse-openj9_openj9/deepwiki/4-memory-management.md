<!-- source: DeepWiki mcp.deepwiki.com · repo eclipse-openj9/openj9 · page 4 Memory Management · fetched 2026-11-17 -->

# Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [runtime/compiler/env/J9ObjectModel.cpp](runtime/compiler/env/J9ObjectModel.cpp)
- [runtime/compiler/env/J9ObjectModel.hpp](runtime/compiler/env/J9ObjectModel.hpp)
- [runtime/gc_base/GCExtensions.cpp](runtime/gc_base/GCExtensions.cpp)
- [runtime/gc_base/GCExtensions.hpp](runtime/gc_base/GCExtensions.hpp)
- [runtime/gc_base/IndexableObjectAllocationModel.cpp](runtime/gc_base/IndexableObjectAllocationModel.cpp)
- [runtime/gc_base/IndexableObjectAllocationModel.hpp](runtime/gc_base/IndexableObjectAllocationModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModel.cpp](runtime/gc_glue_java/ArrayletObjectModel.cpp)
- [runtime/gc_glue_java/ArrayletObjectModel.hpp](runtime/gc_glue_java/ArrayletObjectModel.hpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.cpp](runtime/gc_glue_java/ArrayletObjectModelBase.cpp)
- [runtime/gc_glue_java/ArrayletObjectModelBase.hpp](runtime/gc_glue_java/ArrayletObjectModelBase.hpp)
- [runtime/gc_glue_java/ObjectModel.hpp](runtime/gc_glue_java/ObjectModel.hpp)
- [runtime/gc_glue_java/ObjectModelDelegate.cpp](runtime/gc_glue_java/ObjectModelDelegate.cpp)
- [runtime/gc_glue_java/ObjectModelDelegate.hpp](runtime/gc_glue_java/ObjectModelDelegate.hpp)
- [runtime/gc_modron_startup/mmhelpers.cpp](runtime/gc_modron_startup/mmhelpers.cpp)
- [runtime/gc_modron_startup/mminit.cpp](runtime/gc_modron_startup/mminit.cpp)
- [runtime/gc_modron_startup/mmparse.cpp](runtime/gc_modron_startup/mmparse.cpp)
- [runtime/gc_modron_startup/mmparse.h](runtime/gc_modron_startup/mmparse.h)
- [runtime/gc_modron_startup/mmparseXXgc.cpp](runtime/gc_modron_startup/mmparseXXgc.cpp)
- [runtime/gc_modron_startup/mmparseXgc.cpp](runtime/gc_modron_startup/mmparseXgc.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.cpp](runtime/gc_realtime/ConfigurationRealtime.cpp)
- [runtime/gc_realtime/ConfigurationRealtime.hpp](runtime/gc_realtime/ConfigurationRealtime.hpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp)
- [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp](runtime/gc_vlhgc/ConfigurationIncrementalGenerational.hpp)
- [runtime/gc_vlhgc/EnvironmentVLHGC.hpp](runtime/gc_vlhgc/EnvironmentVLHGC.hpp)
- [runtime/oti/j9argscan.h](runtime/oti/j9argscan.h)
- [runtime/util_core/j9argscan.c](runtime/util_core/j9argscan.c)

</details>



The Eclipse OpenJ9 JVM memory management system provides efficient memory allocation, garbage collection, and memory optimization capabilities. This page describes the core architecture, components, and configuration options of the memory management subsystem within OpenJ9. For information about specific garbage collection algorithms, see [Garbage Collection](#4.1).

## Memory Management Architecture

OpenJ9's memory management system is built on a flexible architecture that supports different heap configurations, object models, and garbage collection strategies.

```mermaid
flowchart TD
    subgraph "Memory Management Core Components"
        MemoryMgr["Memory Manager"]
        HeapMgr["Heap Management"]
        GC["Garbage Collection"]
        ObjAlloc["Object Allocation"]
        ObjModel["Object Model"]
    end

    MemoryMgr --> HeapMgr
    MemoryMgr --> GC
    MemoryMgr --> ObjAlloc
    
    HeapMgr --> |"organizes"| MemSpaces["Memory Spaces"]
    MemSpaces --> |"contains"| MemSubSpaces["Memory SubSpaces"]
    
    ObjAlloc --> |"uses"| TLH["Thread Local Heaps"]
    ObjAlloc --> |"uses"| ObjModel
    
    GC --> |"implements"| GCPolicies["GC Policies"]
    GCPolicies --> Standard["Standard (gencon)"]
    GCPolicies --> Balanced["Balanced (vlhgc)"]
    GCPolicies --> Realtime["Metronome (rtgc)"]
    
    ObjModel --> RegularObj["Regular Objects"]
    ObjModel --> IndexableObj["Indexable Objects"]
    IndexableObj --> Arraylets["Arraylet Support"]
    ObjModel --> CompressedRefs["Compressed References"]
    
    HeapConfig["Heap Configuration"] --> HeapMgr
    HeapConfig --> GC
    
    VMThread["VM Threads"] --> ObjAlloc
    VMThread --> |"trigger"| GC
```

Diagram 1: Core Memory Management Architecture

Sources: [runtime/gc_modron_startup/mminit.cpp:40-100](). [runtime/gc_base/GCExtensions.hpp:40-100](). [runtime/gc_base/GCExtensions.cpp:40-100]().

The memory management system consists of the following major components:

1. **Heap Management**: Organizes memory into spaces and subspaces
2. **Object Model**: Defines how objects are represented in memory
3. **Object Allocation**: Provides mechanisms for allocating memory for objects
4. **Garbage Collection**: Reclaims unused memory

## Heap Organization

The OpenJ9 heap is organized into a hierarchical structure of memory spaces and subspaces, which provides the foundation for various garbage collection strategies.

```mermaid
flowchart TD
    Heap["Heap"] --> DefaultMemSpace["Default Memory Space"]
    Heap --> ClassMemSpace["Class Memory Space"]
    
    DefaultMemSpace --> |"can be divided into"| NewSpace["New Space (Nursery)"]
    DefaultMemSpace --> |"can be divided into"| OldSpace["Old Space (Tenure)"]
    
    NewSpace --> |"may contain"| SurvivorSpace["Survivor Space"]
    NewSpace --> |"may contain"| EdenSpace["Eden Space"]
    
    subgraph "Memory Space Implementation"
        MemSpace["MM_MemorySpace"]
        PhysArena["Physical Arena"]
        MemSubSpace["MM_MemorySubSpace"]
        PhysSubArena["Physical SubArena"]
        MemPool["Memory Pool"]
    end
    
    MemSpace --> |"contains"| PhysArena
    MemSpace --> |"contains"| MemSubSpace
    MemSubSpace --> |"uses"| PhysSubArena
    PhysSubArena --> |"manages"| MemPool
    
    Heap --> |"implemented by"| MemSpace
```

Diagram 2: Heap Organization

Sources: [runtime/gc_modron_startup/mminit.cpp:550-638](). [runtime/gc_vlhgc/ConfigurationIncrementalGenerational.cpp:236-293]().

Key aspects of the heap organization:

1. **Memory Spaces**: Top-level division of the heap
   - Default Memory Space: Contains application objects
   - Class Memory Space: Contains class-related structures

2. **Memory SubSpaces**: Further division of spaces
   - New/Nursery Space: For recently allocated objects
   - Old/Tenure Space: For long-lived objects

3. **Physical Implementation**: 
   - Physical arenas manage the actual memory backing the logical spaces
   - Memory pools provide the actual storage for objects

## Object Model

OpenJ9's object model defines how different types of objects are represented in memory. It supports various object layouts and optimization techniques.

```mermaid
classDiagram
    class MM_ObjectModel {
        +initialize()
        +isIndexable()
        +getConsumedSizeInBytesWithHeader()
        +getHashcodeOffset()
        +initializeAllBytes()
        +calculateObjectSize()
    }
    
    class J9ObjectModel {
        -compressObjectReferences: bool
        -usesDiscontiguousArraylets: bool
        -arrayLetLeafSize: int32
        -arrayLetLeafLogSize: int32
        -readBarrierType: MM_GCReadBarrierType
        -writeBarrierType: MM_GCWriteBarrierType
        +sizeofReferenceField()
        +isHotReferenceFieldRequired()
        +elementSizeOfBooleanArray()
        +getSizeOfArrayElement()
    }
    
    class GC_ArrayletObjectModel {
        <<enumeration>> ArrayLayout {
            InlineContiguous
            Discontiguous
            Hybrid
            Illegal
        }
        +contiguousIndexableHeaderSize()
        +discontiguousIndexableHeaderSize()
        +getSpineSize()
        +numArraylets()
        +isInlineContiguousArraylet()
        +getArrayletPointer()
        +getArrayletDataAddress()
    }
    
    class MM_IndexableObjectAllocationModel {
        -numberOfIndexedFields: uint32
        -dataSize: uintptr_t
        -layout: ArrayLayout
        -isDataAdjacent: bool
        -alignSpineDataSection: bool
        -numberOfArraylets: uintptr_t
        +initializeAllocateDescription()
        +initializeIndexableObject()
    }
    
    MM_ObjectModel <|-- J9ObjectModel
    J9ObjectModel --> GC_ArrayletObjectModel
    GC_ArrayletObjectModel <-- MM_IndexableObjectAllocationModel
```

Diagram 3: Object Model Class Hierarchy

Sources: [runtime/compiler/env/J9ObjectModel.hpp:40-150](). [runtime/compiler/env/J9ObjectModel.cpp:50-150](). [runtime/gc_glue_java/ArrayletObjectModel.hpp:40-100](). [runtime/gc_base/IndexableObjectAllocationModel.hpp:40-70]().

Key aspects of the object model:

1. **Basic J9Object Structure**:
   - Object header containing class pointer, flags, etc.
   - Object body containing fields and data

2. **Indexable Objects (Arrays)**:
   - Various layouts supported:
     - **InlineContiguous**: Traditional array with contiguous elements
     - **Discontiguous**: Array elements stored in separate memory chunks (arraylets)
     - **Hybrid**: Combination of spine and arraylets

3. **Arraylet Support**:
   - Allows very large arrays that wouldn't fit in contiguous memory
   - Divides arrays into a spine and multiple leaf arraylets
   - Each arraylet has a fixed size (arraylet leaf size)

4. **Compressed References**:
   - Option to compress object references to save memory
   - Uses pointer compression techniques (shifting, encoding)

## Object Allocation

OpenJ9 employs sophisticated allocation techniques to optimize memory usage and performance.

```mermaid
flowchart TD
    VMThread["VM Thread"] --> |"requests"| Allocation["Object Allocation"]
    
    Allocation --> |"attempts"| TLH["Thread Local Heap (TLH)"]
    TLH --> |"if successful"| NewObject["New Object"]
    
    TLH --> |"if full"| RequestNew["Request New TLH"]
    RequestNew --> AllocationContext["Allocation Context"]
    AllocationContext --> |"provides"| NewTLH["New TLH"]
    NewTLH --> |"allocates"| NewObject
    
    RequestNew --> |"if fails"| GlobalAlloc["Global Allocation"]
    GlobalAlloc --> MemoryPool["Memory Pool"]
    MemoryPool --> |"provides memory"| NewObject
    
    GlobalAlloc --> |"if fails"| GCTrigger["Trigger GC"]
    GCTrigger --> |"after collection"| Retry["Retry Allocation"]
    
    Allocation --> |"for arrays"| IndexableAlloc["Indexable Allocation"]
    IndexableAlloc --> |"determines layout"| ArrayLayout["Choose Array Layout"]
    ArrayLayout --> |"contiguous"| ContiguousAlloc["Contiguous Allocation"]
    ArrayLayout --> |"discontiguous"| DiscontiguousAlloc["Arraylet Allocation"]
    
    ContiguousAlloc --> NewObject
    DiscontiguousAlloc --> |"allocate spine"| SpineAlloc["Spine Allocation"]
    DiscontiguousAlloc --> |"allocate leaves"| LeafAlloc["Leaf Allocation"]
    SpineAlloc --> |"connect to"| LeafAlloc
    LeafAlloc --> NewObject
```

Diagram 4: Object Allocation Process

Sources: [runtime/gc_base/IndexableObjectAllocationModel.cpp:40-135](). [runtime/gc_base/IndexableObjectAllocationModel.hpp:60-100]().

Key aspects of the allocation process:

1. **Thread Local Heaps (TLH)**:
   - Each thread has its own allocation area
   - Fast allocation without synchronization
   - TLH parameters configurable (size, increment)

2. **Allocation Contexts**:
   - Group threads into contexts for better locality
   - Manage TLH allocation and replenishment

3. **Indexable Object Allocation**:
   - Special handling for arrays
   - Layout selection based on array size and configuration
   - Support for arraylet allocation for large arrays

4. **Allocation Failure Handling**:
   - Trigger garbage collection when allocation fails
   - Expand heap if possible

## Memory Layout

OpenJ9 supports different memory layouts for objects, particularly for arrays, to optimize memory usage and performance.

```mermaid
flowchart TD
    subgraph "Regular Object Layout"
        Header1["Object Header"] --> ClassPtr1["Class Pointer"]
        Header1 --> Flags1["Flags"]
        Header1 --> OptHash1["Optional Hashcode"]
        Header1 --> Fields1["Object Fields"]
    end
    
    subgraph "Contiguous Array Layout"
        Header2["Array Header"] --> ClassPtr2["Class Pointer"]
        Header2 --> Flags2["Flags"]
        Header2 --> Length2["Array Length"]
        Header2 --> OptHash2["Optional Hashcode"]
        Header2 --> Elements2["Array Elements (Contiguous)"]
    end
    
    subgraph "Discontiguous Array Layout (Arraylets)"
        Header3["Array Spine"] --> ClassPtr3["Class Pointer"]
        Header3 --> Flags3["Flags"]
        Header3 --> Length3["Array Length"]
        Header3 --> DataAddr3["Data Address (Optional)"]
        Header3 --> OptHash3["Optional Hashcode"]
        Header3 --> Pointers3["Arraylet Pointers"]
        
        Pointers3 --> Leaf1["Arraylet Leaf 1"]
        Pointers3 --> Leaf2["Arraylet Leaf 2"]
        Pointers3 --> Leaf3["Arraylet Leaf 3"]
        Pointers3 --> LeafN["Arraylet Leaf N"]
    end
    
    subgraph "Hybrid Array Layout"
        Header4["Array Spine"] --> ClassPtr4["Class Pointer"]
        Header4 --> Flags4["Flags"]
        Header4 --> Length4["Array Length"]
        Header4 --> OptHash4["Optional Hashcode"]
        Header4 --> SpineData["Inline Data (Partial)"]
        Header4 --> Pointers4["Arraylet Pointers"]
        
        Pointers4 --> LeafA["Arraylet Leaf A"]
        Pointers4 --> LeafB["Arraylet Leaf B"]
    end
```

Diagram 5: Object Memory Layouts

Sources: [runtime/gc_glue_java/ArrayletObjectModel.hpp:100-220](). [runtime/gc_base/IndexableObjectAllocationModel.cpp:140-220]().

Key aspects of memory layouts:

1. **Regular Objects**:
   - Fixed header with class pointer and flags
   - Optional hashcode slot (for identity hashcode)
   - Object fields following the header

2. **Contiguous Arrays (InlineContiguous)**:
   - Traditional array layout
   - All elements stored contiguously after the header
   - Used for small to medium-sized arrays

3. **Discontiguous Arrays (Arraylets)**:
   - Spine containing header and pointers to arraylets
   - Each arraylet (leaf) contains a fixed-size chunk of the array
   - Enables very large arrays that wouldn't fit in contiguous memory
   - May include a data address field for optimization

4. **Hybrid Arrays**:
   - Combination of spine with inline data and external arraylets
   - Some data stored directly in the spine, rest in arraylets
   - Optimizes access to the first portion of the array

## Memory Management Configuration

OpenJ9 offers extensive configuration options to control memory management behavior.

| Category | Option | Description | Default |
|----------|--------|-------------|---------|
| **Heap Size** | -Xmx | Maximum heap size | 25% of physical memory |
| | -Xms | Initial heap size | Varies by policy |
| | -Xmn | Nursery size | Varies |
| | -Xmnx | Maximum nursery size | Varies |
| | -Xmos | Old space size | Varies |
| | -Xmox | Maximum old space size | Varies |
| | -XX:MaxRAMPercentage | Maximum heap as percentage of RAM | - |
| | -XX:InitialRAMPercentage | Initial heap as percentage of RAM | - |
| **GC Policy** | -Xgcpolicy:gencon | Generational concurrent GC | Default |
| | -Xgcpolicy:balanced | Balanced vertually concurrent GC | - |
| | -Xgcpolicy:metronome | Real-time GC | - |
| | -Xgcpolicy:optavgpause | Optimize for pause time | - |
| | -Xgcpolicy:optthruput | Optimize for throughput | - |
| **TLH Settings** | -Xgc:tlhInitialSize | Initial TLH size | 2KB |
| | -Xgc:tlhMaximumSize | Maximum TLH size | 1MB |
| | -Xgc:tlhMinimumSize | Minimum TLH size | 512B |
| **Arraylet Config** | -XX:+DiscontiguousArraylets | Enable arraylet support | Varies |
| | -Xgc:dnssExpectedRatio | Discontiguous nursery survival ratio | - |
| **Reference Processing** | -Xgc:referenceChainDepth | Reference processing depth | - |
| | -Xgc:maxSoftReferenceAge | Maximum age for soft references | 32 |

Sources: [runtime/gc_modron_startup/mmparse.cpp:50-150](). [runtime/gc_modron_startup/mmparseXgc.cpp:50-200](). [runtime/gc_modron_startup/mmparseXXgc.cpp:50-200]().

## Initialization and Lifecycle

The memory management system goes through a well-defined initialization and lifecycle process.

```mermaid
sequenceDiagram
    participant VM as "JVM"
    participant MM as "Memory Manager"
    participant Heap as "Heap"
    participant GC as "GC"
    participant Config as "Configuration"
    
    VM->>MM: Initialize GC Extensions
    MM->>Config: Create Configuration
    Config-->>MM: Configuration Instance
    
    MM->>Config: Initialize
    Config->>MM: Parse Memory Options
    
    MM->>Heap: j9gc_initialize_heap()
    Heap->>Heap: Create Memory Spaces
    Heap->>Heap: Set Up Memory SubSpaces
    Heap-->>MM: Initialized Heap
    
    MM->>GC: Create Global Collector
    GC-->>MM: Global Collector Instance
    
    MM->>GC: Initialize Environments
    GC-->>MM: Environment Pool
    
    VM->>MM: gcStartupHeapManagement()
    MM->>GC: Collector Startup
    MM->>GC: Start GC Threads
    
    Note over VM,GC: System Ready for Allocation
    
    VM->>MM: gcShutdownHeapManagement()
    MM->>GC: Wait for Finalizer Shutdown
    MM->>GC: Shutdown Threads
    MM->>GC: Collector Shutdown
    
    VM->>MM: gcCleanupHeapStructures()
    MM->>Heap: Clean Up Memory Spaces
    MM->>GC: Remove Hooks
```

Diagram 6: Memory Management Initialization and Lifecycle

Sources: [runtime/gc_modron_startup/mminit.cpp:150-550](). [runtime/gc_modron_startup/mminit.cpp:650-800]().

Key phases of memory management lifecycle:

1. **Initialization**:
   - Create and initialize GC extensions
   - Parse configuration options
   - Initialize heap and memory spaces
   - Create and initialize garbage collector

2. **Startup**:
   - Start garbage collection threads
   - Initialize finalizer support if enabled
   - Begin collector operations

3. **Runtime**:
   - Allocate objects
   - Perform garbage collection as needed
   - Expand/contract heap as needed

4. **Shutdown**:
   - Wait for finalizer to complete
   - Shut down GC threads
   - Clean up memory structures

## Compressed References

OpenJ9 implements compressed references to reduce memory footprint, particularly important for 64-bit systems.

```mermaid
flowchart TD
    subgraph "Compressed References Architecture"
        CR["Compressed References"] --> Compression["Compression Strategy"]
        CR --> CompressedHeap["Compressed Heap"]
        CR --> CompressionOps["Compression Operations"]
        
        Compression --> Shift["Shift-Based Compression"]
        Compression --> HeapBase["Heap Base Relative"]
        
        CompressedHeap --> HeapCeiling["Heap Ceiling (Max Size)"]
        HeapCeiling --> |"affects"| ShiftAmount["Shift Amount"]
        
        CompressionOps --> Compress["Compress References"]
        CompressionOps --> Decompress["Decompress References"]
        
        Shift --> 3Bit["3-bit Shift (8GB limit)"]
        Shift --> 4Bit["4-bit Shift (16GB limit)"]
        
        ShiftAmount --> |"determines"| MaxHeapSize["Maximum Heap Size"]
    end
```

Diagram 7: Compressed References System

Sources: [runtime/compiler/env/J9ObjectModel.cpp:180-230](). [runtime/gc_modron_startup/mmparseXXgc.cpp:245-270]().

Key aspects of compressed references:

1. **Implementation**:
   - 32-bit references used on 64-bit systems
   - Controlled by `-Xcompressedrefs` option
   - Enabled by default on 64-bit JVMs

2. **Compression Strategy**:
   - Shift-based compression (default)
   - References relative to heap base
   - Typically uses 3-bit shift (8GB heap limit)
   - Can use 4-bit shift for larger heaps

3. **Advantages**:
   - Reduced memory footprint (up to 40%)
   - Improved cache utilization
   - Lower memory bandwidth usage

4. **Limitations**:
   - Maximum heap size limited by compression scheme
   - Small CPU overhead for compression/decompression
   - Special handling required for JNI

## Specific Memory Management Features

### Thread Local Heaps (TLH)

Thread Local Heaps provide thread-local allocation areas to reduce contention and improve allocation performance.

| Feature | Description |
|---------|-------------|
| Purpose | Fast, lock-free allocation of objects |
| Configuration | Size controlled by tlhInitialSize, tlhMaximumSize, tlhMinimumSize |
| Refresh | New TLH requested when current one is exhausted |
| Optimization | Batch clearing option for performance |
| Allocation | Used for non-array and small array allocation |

Sources: [runtime/gc_modron_startup/mmparseXgc.cpp:60-110](). [runtime/gc_base/GCExtensions.hpp:85-90]().

### Arraylet Support

Arraylets allow OpenJ9 to manage very large arrays by splitting them into multiple chunks.

| Feature | Description |
|---------|-------------|
| Purpose | Support arrays larger than contiguous memory limits |
| Structure | Spine with pointers to multiple arraylet leaves |
| Leaf Size | Fixed size chunks (typically 2KB-64KB) |
| Layouts | InlineContiguous, Discontiguous, Hybrid |
| Access | Array index translated to leaf index + offset |
| Off-heap Option | Virtual Large Object Heap for very large arrays |

Sources: [runtime/gc_glue_java/ArrayletObjectModel.hpp:50-150](). [runtime/gc_base/IndexableObjectAllocationModel.cpp:60-120]().

### Heap Expansion and Contraction

OpenJ9 can dynamically adjust heap size based on memory pressure and application needs.

| Feature | Description |
|---------|-------------|
| Initial Size | Set by -Xms/InitialRAMPercentage |
| Maximum Size | Set by -Xmx/MaxRAMPercentage |
| Growth | Incremental expansion as needed |
| Contraction | Reducing heap size after GC when appropriate |
| Expansion Ratio | Controlled by allocationIncrement |
| Trigger | Expansion triggered by allocation failure or occupancy thresholds |

Sources: [runtime/gc_modron_startup/mminit.cpp:880-950](). [runtime/gc_base/GCExtensions.cpp:245-280]().

## Memory Management Relationships with Other Subsystems

Memory management interacts with several other JVM subsystems:

1. **JIT Compiler**: 
   - Object model information shared with JIT
   - Write barrier generation for GC support
   - Arraylet access code generation

2. **Class Loading System**:
   - Special handling for class memory
   - Support for class unloading

3. **Thread Management**:
   - Thread-local allocation support (TLH)
   - Thread stack scanning during GC

4. **JNI Interface**:
   - Object reference handling
   - Memory barrier support

Sources: [runtime/compiler/env/J9ObjectModel.hpp:100-150](). [runtime/gc_modron_startup/mminit.cpp:150-250]().

---

