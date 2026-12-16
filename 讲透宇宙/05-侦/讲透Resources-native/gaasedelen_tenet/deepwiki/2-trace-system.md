<!-- source: DeepWiki mcp.deepwiki.com · repo gaasedelen/tenet · page 2 Trace System · fetched 2026-11-16 -->

# Trace System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/tenet/trace/file.py](plugins/tenet/trace/file.py)
- [plugins/tenet/trace/reader.py](plugins/tenet/trace/reader.py)
- [screenshots/tenet_overview.gif](screenshots/tenet_overview.gif)
- [tracers/README.md](tracers/README.md)

</details>



The Trace System is the core data processing and management framework that powers Tenet's execution trace analysis capabilities. It is responsible for ingesting, processing, storing, and providing efficient access to execution trace data. This system serves as the foundation upon which the user interface and analysis components are built.

For information about the specific file format used to store traces, see [Trace File Format](#2.1). For details on how traces are accessed programmatically, see [Trace Reader](#2.2).

## System Overview

The Trace System is designed to efficiently handle large execution traces while providing fast, random access to execution data at any timestamp. It implements a sophisticated multi-layer architecture that handles everything from raw trace ingestion to high-level analysis.

```mermaid
flowchart TD
    subgraph "Trace Data Flow"
        RawTrace["Raw Text Trace"]
        ProcessedTrace["Processed .tt Trace"]
        InMemoryAccess["In-Memory Access Structures"]
        QueryResults["Query Results"]
        
        RawTrace --> |"Load/Process"| ProcessedTrace
        ProcessedTrace --> |"Load/Decompress"| InMemoryAccess
        InMemoryAccess --> |"Query/Navigate"| QueryResults
    end
    
    subgraph "Core Components"
        TraceFile["TraceFile"]
        TraceSegment["TraceSegment"]
        TraceReader["TraceReader"]
        TraceAnalysis["TraceAnalysis"]
        
        TraceFile --> TraceSegment
        TraceFile --> TraceReader
        TraceReader --> TraceAnalysis
    end
    
    RawTrace -.-> TraceFile
    ProcessedTrace -.-> TraceFile
    InMemoryAccess -.-> TraceSegment
    QueryResults -.-> TraceReader
```

Sources: [plugins/tenet/trace/file.py:214-820](), [plugins/tenet/trace/reader.py:52-106]()

### Component Responsibilities

The Trace System consists of four primary components, each with specific responsibilities:

| Component | Role | Key Responsibilities |
|-----------|------|---------------------|
| `TraceFile` | Data loading & storage | Processes raw text traces, compresses them into .tt format, manages trace segments |
| `TraceSegment` | Execution segment storage | Stores execution for a fixed window of instructions (default 64k), provides efficient access to register/memory state |
| `TraceReader` | High-level API | Provides debugger-like interface for trace navigation, querying registers/memory at any timestamp |
| `TraceAnalysis` | Trace enhancement | Detects ASLR slides, identifies unmapped memory regions, enhances usability |

Sources: [plugins/tenet/trace/file.py:214-234](), [plugins/tenet/trace/file.py:856-875](), [plugins/tenet/trace/reader.py:52-65]()

## Trace Processing and Storage

Tenet processes raw text traces into an efficient binary format for storage and analysis. This approach significantly reduces both on-disk and in-memory footprint while enabling faster searching and navigation.

```mermaid
flowchart TD
    subgraph "Raw Trace Format"
        RawTrace["Raw Text Trace\n(Human-Readable)"]
        TraceEntry["Execution Delta\nesp=0xcfef4,eip=0x1005f91,mr=0xcfef0:915f0001"]
    end
    
    subgraph "Processed Trace Format"
        TTFile[".tt Compressed Trace"]
        
        subgraph "TraceFile"
            GlobalHeader["Global Header\n- Architecture Magic\n- Pointers\n- Memory Maps"]
            Segments["Trace Segments"]
        end
        
        subgraph "TraceSegment"
            SegmentHeader["Segment Header"]
            IPTrace["Instruction Pointer Trace"]
            RegMasks["Register Change Masks"]
            RegData["Register Data"]
            MemReads["Memory Read Data"]
            MemWrites["Memory Write Data"]
        end
        
        TTFile --> GlobalHeader
        GlobalHeader --> Segments
        Segments --> SegmentHeader
        SegmentHeader --> IPTrace
        SegmentHeader --> RegMasks
        SegmentHeader --> RegData
        SegmentHeader --> MemReads
        SegmentHeader --> MemWrites
    end
    
    RawTrace --> |"TraceFile._load_text_trace()"| TTFile
    TraceEntry --> |"Parse execution delta"| RegMasks
    TraceEntry --> |"Extract register changes"| RegData
    TraceEntry --> |"Extract memory accesses"| MemReads
    TraceEntry --> |"Extract memory accesses"| MemWrites
```

Sources: [plugins/tenet/trace/file.py:589-633](), [tracers/README.md:14-68]()

### Trace Compression Techniques

Tenet uses several compression techniques to reduce trace size:

1. **Instruction Pointer Deduplication**: Unique IP addresses are stored once in a global table and referenced by ID
2. **Register Delta Encoding**: Only changed registers are stored for each execution step
3. **Register Mask Compression**: Common register change patterns are deduplicated and referenced by ID
4. **Memory Address Alignment**: Memory addresses are 8-byte aligned and referenced by ID
5. **Memory Access Bitmasks**: Bitfields track which bytes within an aligned block were accessed

These techniques allow Tenet to achieve significant compression while maintaining random access to any execution point.

Sources: [plugins/tenet/trace/file.py:245-259](), [plugins/tenet/trace/file.py:268-276]()

## Segmented Storage Architecture

Traces are divided into segments of fixed length (default 64k instructions) to improve management and access efficiency.

```mermaid
flowchart TD
    subgraph "TraceFile"
        Header["Global Header & Tables"]
        SegTable["Segment Table"]
        
        subgraph "Segments"
            Seg0["Segment #0\n(0-64k)"]
            Seg1["Segment #1\n(64k-128k)"]
            Seg2["Segment #2\n(128k-192k)"]
            SegN["..."]
        end
        
        Header --> SegTable
        SegTable --> Seg0
        SegTable --> Seg1
        SegTable --> Seg2
        SegTable --> SegN
    end
    
    subgraph "Access Patterns"
        GetReg["get_register(timestamp)"]
        GetMem["read_memory(address, timestamp)"]
        FindExec["find_next_execution(address)"]
    end
    
    GetReg --> |"1. Locate segment"| SegTable
    GetReg --> |"2. Extract from segment"| Seg1
    
    GetMem --> |"1. Locate segment"| SegTable
    GetMem --> |"2. Extract from segment"| Seg2
    
    FindExec --> |"1. Search segments"| SegTable
    FindExec --> |"2. Search within segment"| Seg0
```

Sources: [plugins/tenet/trace/file.py:284-291](), [plugins/tenet/trace/file.py:856-954]()

### Segment Structure

Each segment contains several key components:

- **Instruction Pointer Trace**: Sequence of IPs for each step in the segment
- **Register Delta Masks**: Bitfields indicating which registers changed at each step
- **Register Delta Data**: Actual values of changed registers
- **Memory Read Data**: Memory read access information and content
- **Memory Write Data**: Memory write access information and content
- **Cached Register Offsets**: Acceleration structure for faster register access

This structure allows Tenet to efficiently retrieve the state at any execution point while minimizing memory usage.

Sources: [plugins/tenet/trace/file.py:856-935]()

## Trace Navigation and Querying

The `TraceReader` provides a high-level API for navigating and querying trace data, implementing debugger-like functionality.

```mermaid
flowchart TD
    subgraph "Navigation APIs"
        Seek["seek(timestamp)"]
        SeekPercent["seek_percent(percent)"]
        Step["step_forward(n, step_over)"]
        StepBack["step_backward(n, step_over)"]
        SeekBp["seek_to_next(address, type, length)"]
    end
    
    subgraph "Query APIs"
        GetReg["get_register(reg, timestamp)"]
        ReadMem["read_memory(address, size, timestamp)"]
        GetExec["get_executions(address, resolution)"]
        GetMemAccess["get_memory_accesses(address, resolution)"]
    end
    
    subgraph "Internal Components"
        Reader["TraceReader"]
        File["TraceFile"]
        Segment["TraceSegment"]
        Analysis["TraceAnalysis"]
    end
    
    Seek --> Reader
    SeekPercent --> Reader
    Step --> Reader
    StepBack --> Reader
    SeekBp --> Reader
    
    GetReg --> Reader
    ReadMem --> Reader
    GetExec --> Reader
    GetMemAccess --> Reader
    
    Reader --> File
    File --> Segment
    Reader --> Analysis
    
    style Reader fill:#f9f,stroke:#333,stroke-width:1px
```

Sources: [plugins/tenet/trace/reader.py:135-216](), [plugins/tenet/trace/reader.py:391-746]()

### Navigation Capabilities

The TraceReader provides several powerful navigation capabilities:

1. **Basic Navigation**:
   - Seek to specific timestamps
   - Step forward/backward
   - Seek to percentage of trace

2. **Breakpoint-based Navigation**:
   - Find when a specific address was executed
   - Find when memory was read/written
   - Find accesses to memory regions

3. **Smart Navigation**:
   - Step over function calls
   - Follow register value changes
   - Track memory access patterns

These capabilities make it possible to efficiently navigate even very large traces.

Sources: [plugins/tenet/trace/reader.py:135-388]()

### Resolution-Based Querying

The TraceReader implements a "resolution" system for efficient querying of large traces. This allows the UI to fetch approximate results rather than exact matches, greatly improving performance for visualization purposes.

```mermaid
flowchart LR
    subgraph "Request"
        Query["Find executions of address 0x401000\nin trace with 10M instructions"]
        Resolution["Resolution = 1000 (1 hit per 1000 instructions)"]
    end
    
    subgraph "Processing"
        Search["Search trace segments"]
        Window["Group hits by resolution window"]
        Filter["Return one hit per window"]
    end
    
    subgraph "Result"
        ReducedHits["~10,000 hits (vs potentially millions)"]
        VisData["Visualization-ready data"]
    end
    
    Query --> Search
    Resolution --> Window
    Search --> Window
    Window --> Filter
    Filter --> ReducedHits
    ReducedHits --> VisData
```

Resolution-based querying is particularly important for UI components like the timeline view, where displaying every single hit would be impractical and visually overwhelming.

Sources: [plugins/tenet/trace/reader.py:390-415](), [plugins/tenet/trace/reader.py:423-482]()

## Memory Model and Access Tracking

The Trace System implements a sophisticated memory model to efficiently track and query memory accesses throughout program execution.

```mermaid
flowchart TD
    subgraph "Memory Access Representation"
        Access["Memory Access"]
        AlignedAddr["Aligned Address (8-byte boundary)"]
        AccessMask["Access Mask (bitfield)"]
        AccessData["Access Data (bytes)"]
        
        Access --> AlignedAddr
        Access --> AccessMask
        Access --> AccessData
    end
    
    subgraph "Memory Access APIs"
        FindRead["find_next_read(address)"]
        FindWrite["find_next_write(address)"]
        FindRegionAccess["find_next_region_access(address, length)"]
        GetAccessesBetween["get_memory_accesses_between(address, start, end)"]
    end
    
    subgraph "Memory Tracking"
        GlobalMemTable["Global Memory Address Table"]
        GlobalMemMasks["Global Memory Access Masks"]
        SegmentReads["Segment Read Entries"]
        SegmentWrites["Segment Write Entries"]
    end
    
    AlignedAddr --> GlobalMemTable
    AccessMask --> GlobalMemMasks
    AccessData --> SegmentReads
    AccessData --> SegmentWrites
    
    FindRead --> GlobalMemTable
    FindRead --> SegmentReads
    FindWrite --> GlobalMemTable
    FindWrite --> SegmentWrites
    FindRegionAccess --> GlobalMemTable
    FindRegionAccess --> GlobalMemMasks
    GetAccessesBetween --> SegmentReads
    GetAccessesBetween --> SegmentWrites
```

Sources: [plugins/tenet/trace/file.py:660-694](), [plugins/tenet/trace/reader.py:484-1339]()

### Memory Access Tracking Optimizations

To minimize storage requirements while maintaining query performance, the Trace System employs several optimizations:

1. **Address Alignment**: Memory addresses are aligned to 8-byte boundaries
2. **Access Masks**: Bitfields track which specific bytes were accessed within an aligned block
3. **Segmented Storage**: Memory accesses are stored within their respective segments
4. **Global Address Table**: Unique memory addresses are deduplicated across the trace
5. **Delta Encoding**: Only memory that changed is stored for each step

These optimizations significantly reduce the storage needed for memory access tracking in large traces.

Sources: [plugins/tenet/trace/file.py:232-259](), [plugins/tenet/trace/file.py:662-694]()

## Integration with Other Systems

The Trace System is designed to integrate with other components of Tenet through well-defined interfaces.

```mermaid
flowchart TD
    subgraph "Trace System" 
        TraceFile["TraceFile"]
        TraceSegment["TraceSegment"]
        TraceReader["TraceReader"]
        TraceAnalysis["TraceAnalysis"]
    end
    
    subgraph "UI Components"
        TraceView["TraceView/Timeline"]
        RegisterView["RegisterView"]
        MemoryView["HexView/MemoryView"]
    end
    
    subgraph "Controllers"
        BreakpointCtrl["BreakpointController"]
        RegisterCtrl["RegisterController"]
        MemoryCtrl["MemoryController"]
    end
    
    subgraph "Disassembler"
        IDA["IDA Pro"]
        DisasmAPI["Disassembler API"]
    end
    
    TraceFile --> TraceSegment
    TraceReader --> TraceFile
    TraceReader --> TraceAnalysis
    
    TraceReader --> TraceView
    TraceReader --> RegisterView
    TraceReader --> MemoryView
    
    BreakpointCtrl --> TraceReader
    RegisterCtrl --> TraceReader
    MemoryCtrl --> TraceReader
    
    TraceAnalysis --> DisasmAPI
    DisasmAPI --> IDA
```

The TraceReader acts as the primary interface between the Trace System and other components of Tenet, providing a high-level API for navigation and state querying.

Sources: [plugins/tenet/trace/reader.py:52-106]()

## Performance Considerations

The Trace System is optimized for specific use cases but has some limitations:

1. **Trace Size**: The current implementation is designed for traces up to 10 million instructions
2. **Python Implementation**: The core trace handling is implemented in Python, which limits performance
3. **Memory Usage**: Large traces can consume significant memory during processing
4. **Seeking Performance**: Random seeks are optimized but still have some overhead

For future development, a native implementation of the Trace System components would significantly improve performance for larger traces.

Sources: [plugins/tenet/trace/file.py:17-36](), [plugins/tenet/trace/reader.py:18-40]()

---

