<!-- source: DeepWiki mcp.deepwiki.com · repo mit-han-lab/spatten · extra page Buffer Management · fetched 2026-11-22 -->

# Buffer Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala)
- [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala](spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala)

</details>



## Purpose and Scope

This document describes the buffer management system in the SpAtten hardware accelerator, which provides temporary storage for key and value matrices during attention computation. The buffer management system consists of two main components: `BufferManager` for allocation/deallocation of buffer regions, and `Buffer` for actual data storage with multi-ported access.

For information about how buffers are accessed during computation, see [Compute Units](#4.2.4). For details on how data is loaded into buffers from DRAM, see [Matrix Fetcher](#4.2.3).

---

## System Overview

The buffer management system implements a two-level hierarchy to efficiently manage temporary storage of key and value matrices in the SpAtten pipeline. The system prevents memory fragmentation while supporting concurrent allocation, access, and deallocation operations.

### Component Hierarchy

```mermaid
graph TB
    subgraph SpAttenController["SpAttenController Pipeline"]
        MATFETCH["MatrixFetcher"]
        DOTPROD["DotProduct"]
        MULTVAL["MultiplyValue"]
    end
    
    subgraph BufferManagement["Buffer Management System"]
        BUFMGR_K["BufferManager (Key)"]
        BUFMGR_V["BufferManager (Value)"]
        BUF_K["Buffer (Key)"]
        BUF_V["Buffer (Value)"]
    end
    
    subgraph Storage["Physical Storage"]
        MBRAM_K["MultiBankRAM (Key Data)"]
        MBRAM_V["MultiBankRAM (Value Data)"]
    end
    
    MATFETCH -->|"alloc_req/alloc_resp"| BUFMGR_K
    MATFETCH -->|"alloc_req/alloc_resp"| BUFMGR_V
    MATFETCH -->|"write_req/write_data"| BUF_K
    MATFETCH -->|"write_req/write_data"| BUF_V
    
    DOTPROD -->|"read_req/read_data"| BUF_K
    MULTVAL -->|"read_req/read_data"| BUF_V
    
    DOTPROD -->|"release_req"| BUFMGR_K
    MULTVAL -->|"release_req"| BUFMGR_V
    
    BUF_K --> MBRAM_K
    BUF_V --> MBRAM_V
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](), [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala](), [README.md:100]()

The system separates concerns into two components:

| Component | Responsibility | Key Features |
|-----------|---------------|--------------|
| `BufferManager` | Allocation/deallocation of buffer regions | Handle-based tracking, circular buffer management, prevents fragmentation |
| `Buffer` | Multi-ported data storage and access | Tag matching, rollback support, banked RAM for parallelism |

---

## BufferManager: Allocation and Deallocation

The `BufferManager` component [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:33-187]() manages allocation and deallocation of buffer space using a handle-based system. It maintains a circular buffer structure with head/tail pointers to track available space.

### Configuration Parameters

```mermaid
graph LR
    CONFIG["BufferManager.Config"]
    
    CONFIG --> CAPACITY["capacity: Int<br/>Total buffer size in lines"]
    CONFIG --> MAXREQ["maxReq: Int<br/>Maximum concurrent requests"]
    
    CAPACITY --> GENSIZE["genSize(): UInt<br/>log2Up(capacity+1) bits"]
    CAPACITY --> GENADDR["genAddr(): UInt<br/>log2Up(capacity) bits"]
    MAXREQ --> GENHANDLE["genHandle(): UInt<br/>log2Up(maxReq) bits"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:8-12]()

### State Management

The `BufferManager` maintains several key state variables [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:58-66]():

| State Variable | Type | Purpose |
|----------------|------|---------|
| `tags` | `Mem(Tag(), maxReq)` | Metadata for each allocated region |
| `tags_diff` | `MultiPortRAM(TagDiff(), maxReq)` | Release status tracking |
| `tags_head/tail` | `Counter(0 until maxReq)` | Circular queue of allocation handles |
| `tags_occupancy` | `UInt` | Number of active allocations |
| `buf_head/tail` | `UInt` | Circular buffer space pointers |
| `buf_occupancy` | `UInt` | Currently allocated buffer space |

### Allocation Flow

```mermaid
graph TB
    ALLOC_REQ["io.alloc_req<br/>(size, context)"]
    
    CHECK_SPACE{"Space available?<br/>tags_occupancy < maxReq<br/>buf_occupancy + size <= capacity"}
    
    WRITE_TAG["Write Tag to tags[tags_tail]:<br/>- released_diff<br/>- start_addr = buf_tail<br/>- size"]
    
    UPDATE_STATE["Update State:<br/>- tags_tail++<br/>- buf_tail += size<br/>- tags_occupancy++<br/>- buf_occupancy += size"]
    
    ALLOC_RESP["io.alloc_resp<br/>(start_addr, size, handle, context)"]
    
    STALL["Stall request"]
    
    ALLOC_REQ --> CHECK_SPACE
    CHECK_SPACE -->|Yes| WRITE_TAG
    CHECK_SPACE -->|No| STALL
    WRITE_TAG --> UPDATE_STATE
    UPDATE_STATE --> ALLOC_RESP
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:96-123]()

The allocation process:
1. Checks if sufficient space exists (`buf_occupancy + size <= capacity`) and handle slots are available (`tags_occupancy < maxReq`)
2. Writes a `Tag` entry containing `start_addr`, `size`, and `released_diff` to `tags[tags_tail]` [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:102-106]()
3. Increments `tags_tail` and `buf_tail`, updates occupancy counters
4. Returns `handle` (equal to `tags_tail` before increment) for later deallocation

### Deallocation and Recycling

The `BufferManager` uses a two-phase release mechanism to support concurrent operations:

```mermaid
graph TB
    subgraph Release["Release Phase"]
        REL_REQ["io.release_req<br/>(handle)"]
        REL_RESP["io.release_resp<br/>(handle)"]
        FLIP_BIT["Flip released_diff bit<br/>in tags_diff[handle]"]
        
        REL_REQ --> FLIP_BIT
        FLIP_BIT --> REL_RESP
    end
    
    subgraph Recycle["Recycle Phase (Background)"]
        CHECK_HEAD["Check tags_head:<br/>released_diff XOR match?"]
        RECLAIM["Reclaim space:<br/>- tags_head++<br/>- buf_head += size<br/>- occupancy--"]
        
        CHECK_HEAD -->|Released| RECLAIM
        CHECK_HEAD -->|Not Released| WAIT["Wait"]
    end
    
    FLIP_BIT -.Marks for recycling.-> CHECK_HEAD
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:125-184]()

The release mechanism works as follows:

1. **Release Phase** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:125-167](): Client requests release via `io.release_req` with a handle. The manager flips the `released_diff` bit in `tags_diff[handle]`, marking the region for recycling.

2. **Recycle Phase** [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:169-184](): Background logic continuously checks if `tags[tags_head].released_diff XOR tags_diff[tags_head].released_diff` is true, indicating the head allocation has been released. When true, it reclaims the space by incrementing `buf_head` and `tags_head`.

This design ensures in-order recycling (preventing fragmentation) while allowing out-of-order releases.

---

## Buffer: Multi-Ported Storage

The `Buffer` component [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:52-285]() provides multi-ported read/write access to stored data with tag-based validation and rollback support.

### Buffer Configuration

```mermaid
graph TB
    CONFIG["Buffer.Config[T, TTag, TWriteContext, TReadContext]"]
    
    CONFIG --> TYPE["Type Parameters:<br/>- genT: Data element type<br/>- genTag: Tag type for validation<br/>- genWriteContext: Write metadata<br/>- genReadContext: Read metadata"]
    
    CONFIG --> SIZE["Size Parameters:<br/>- sizeLine: Elements per line<br/>- numLines: Total lines<br/>- numBanks: Banking factor"]
    
    CONFIG --> PORTS["Port Configuration:<br/>- numWritePorts<br/>- numReadPorts"]
    
    CONFIG --> INIT["Optional Initialization:<br/>- initT: Initial data<br/>- initTag: Initial tags"]
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:7-23]()

### Internal Architecture

The `Buffer` uses separate RAM instances for data bits and tags to support efficient multi-port access:

```mermaid
graph TB
    subgraph BufferInternal["Buffer Internal Structure"]
        WRITE_PORTS["Write Ports<br/>(write_req, write_data)"]
        READ_PORTS["Read Ports<br/>(read_req, read_data)"]
        
        subgraph DataRAMs["Data RAMs (per bit)"]
            RAM_BIT0["MultiBankRAM[0]<br/>(LSB)"]
            RAM_BITN["MultiBankRAM[n-1]<br/>(MSB)"]
        end
        
        TAG_RAM["MultiBankRAM<br/>(Tags)"]
        
        WRITE_PORTS -->|"Bit-sliced write"| RAM_BIT0
        WRITE_PORTS -->|"Bit-sliced write"| RAM_BITN
        WRITE_PORTS -->|"Tag write"| TAG_RAM
        
        TAG_RAM -->|"Tag validation"| READ_PORTS
        RAM_BIT0 -->|"Data assembly"| READ_PORTS
        RAM_BITN -->|"Data assembly"| READ_PORTS
    end
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-88]()

The buffer creates:
- One `MultiBankRAM` instance per data bit [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-83]()
- One `MultiBankRAM` instance for tags [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:85-88]()
- All RAMs operate in lockstep mode for consistent read/write operations

### Write Path

```mermaid
graph TB
    WRITE_REQ["io.write_req[portId]<br/>(start_addr, size, addr_inc, mask, tag)"]
    WRITE_DATA["io.write_data[portId]<br/>(data[sizeLine], last)"]
    
    OFFSET_REG["offset: Reg<br/>(tracks current position)"]
    SIZE_COUNTER["size: Counter<br/>(counts written lines)"]
    
    FORK["StreamFork<br/>(widthOf(genT) + 1 streams)"]
    
    BIT_RAMS["Data RAMs<br/>(bit-sliced writes)"]
    TAG_RAM["Tag RAM<br/>(tag writes)"]
    
    WRITE_REQ --> OFFSET_REG
    WRITE_DATA --> SIZE_COUNTER
    WRITE_DATA --> FORK
    
    FORK -->|"Per-bit data"| BIT_RAMS
    FORK -->|"Tag"| TAG_RAM
    
    OFFSET_REG -->|"start_addr + offset"| BIT_RAMS
    OFFSET_REG -->|"start_addr + offset"| TAG_RAM
    
    SIZE_COUNTER -->|"last signal"| WRITE_REQ
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:90-147]()

The write path [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:90-147]():
1. Maintains `offset` and `size` registers to track write progress [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:95-108]()
2. Forks the write data stream to each bit-sliced RAM and the tag RAM [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:112]()
3. Writes data with mask support [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:118-122]() and corresponding tags [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:131-136]()
4. Increments offset by `addr_inc` on each write [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:105]()
5. Completes when `last` flag is set on `write_data` [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:101-107]()

### Read Path with Tag Validation

The read path implements a sophisticated three-stage pipeline with tag validation and rollback support:

```mermaid
graph TB
    subgraph StageGenReq["Stage 1: Generate Requests"]
        READ_REQ["io.read_req[portId]<br/>(start_addr, size, tag)"]
        SIZE_CTR["size: Counter<br/>(iterate through addresses)"]
        GEN_REQ["Generated Request:<br/>- addr = start_addr + size<br/>- tag<br/>- rollback_flag<br/>- last"]
    end
    
    subgraph StageSendReq["Stage 2: Send Requests (with Rollback)"]
        FIFO["Request FIFO<br/>(depth=16)"]
        HEAD_COMMIT["head_commit<br/>(recycled entries)"]
        HEAD_ISSUE["head_issue<br/>(issued entries)"]
        ROLLBACK_FLAG["rollback_flag<br/>(toggle on mismatch)"]
        
        FORK_SEND["StreamFork to RAMs"]
    end
    
    subgraph StageResp["Stage 3: Response & Validation"]
        TAG_CHECK["Tag Match:<br/>rollback_flag match?<br/>tag match?"]
        NEED_ROLLBACK["need_rollback<br/>decision"]
        READ_DATA["io.read_data[portId]<br/>(data, context, last)"]
    end
    
    READ_REQ --> SIZE_CTR
    SIZE_CTR --> GEN_REQ
    GEN_REQ --> FIFO
    
    FIFO --> HEAD_ISSUE
    HEAD_ISSUE --> FORK_SEND
    FORK_SEND --> TAG_CHECK
    
    TAG_CHECK -->|Match| READ_DATA
    TAG_CHECK -->|Mismatch| NEED_ROLLBACK
    
    NEED_ROLLBACK -->|Rollback| ROLLBACK_FLAG
    ROLLBACK_FLAG -->|Update| HEAD_ISSUE
    
    READ_DATA -->|Commit| HEAD_COMMIT
```

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:149-284]()

#### Stage 1: Request Generation [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:150-178]()

Generates sequential read requests by iterating through addresses from `start_addr` to `start_addr + size - 1`. Each request includes the read tag and a `last` flag.

#### Stage 2: Request Buffering with Rollback [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:180-243]()

Implements a speculative issue mechanism:
- Maintains a FIFO of pending requests [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:196]()
- Tracks `head_commit` (confirmed valid), `head_issue` (speculatively issued), and `tail` (next free) pointers [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:188-191]()
- On tag mismatch, rolls back `head_issue` to `head_commit` and toggles `rollback_flag` [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:209-215]()
- Forks requests to all bit-sliced data RAMs and tag RAM [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:224-242]()

#### Stage 3: Response Validation [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:245-284]()

Performs tag validation on responses:
1. Checks `rollback_flag` matches between request and current state [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:257]()
2. Validates tag using `funcMatchTag` callback [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:258]()
3. On mismatch, triggers rollback via `input_need_rollback` signal [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:266-269]()
4. Discards mismatched responses [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:277]()
5. Assembles bit-sliced data back into elements [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:279]()

This rollback mechanism allows the buffer to handle concurrent writes to the same address space, ensuring read consistency even when tags are updated mid-read.

---

## Integration with Pipeline

The buffer management system integrates with the SpAtten pipeline through well-defined interfaces:

### Matrix Fetcher Integration

```mermaid
graph LR
    MATFETCH["MatrixFetcher"]
    
    subgraph Allocation["Allocation Phase"]
        ALLOC["1. alloc_req<br/>(size)"]
        RESP["2. alloc_resp<br/>(start_addr, handle)"]
    end
    
    subgraph Writing["Writing Phase"]
        WRITE_REQ["3. write_req<br/>(start_addr, size, tag)"]
        WRITE_DATA["4. write_data<br/>(data vectors)"]
    end
    
    MATFETCH --> ALLOC
    ALLOC --> RESP
    RESP --> WRITE_REQ
    WRITE_REQ --> WRITE_DATA
```

The `MatrixFetcher` [spatten_hardware/hardware/src/main/scala/spatten/MatrixFetcher.scala]():
1. Requests buffer allocation before fetching from DRAM
2. Receives `start_addr` and `handle` for the allocated region
3. Streams fetched data into the buffer via `write_req`/`write_data`
4. Passes the `handle` to compute units for later deallocation

### Compute Unit Integration

```mermaid
graph LR
    COMPUTE["DotProduct / MultiplyValue"]
    
    subgraph Reading["Reading Phase"]
        READ_REQ["1. read_req<br/>(start_addr, size, tag)"]
        READ_DATA["2. read_data<br/>(data vectors)"]
    end
    
    subgraph Release["Release Phase"]
        RELEASE["3. release_req<br/>(handle)"]
    end
    
    COMPUTE --> READ_REQ
    READ_REQ --> READ_DATA
    READ_DATA --> COMPUTE
    COMPUTE --> RELEASE
```

Compute units (`DotProduct`, `MultiplyValue`):
1. Read data from buffers using `start_addr` and `size` provided by upstream stages
2. Provide a `tag` for validation (e.g., request ID)
3. Release the buffer via `handle` once computation completes

---

## Configuration in SpAttenController

The `SpAttenController` [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]() instantiates separate buffer management systems for keys and values:

| Buffer System | Purpose | Typical Size |
|--------------|---------|--------------|
| Key Buffer | Stores key matrices for Q*K computation | Determined by `config.buffer.key` |
| Value Buffer | Stores value matrices for Prob*V computation | Determined by `config.buffer.value` |

Both systems use the same `Buffer` and `BufferManager` components but with independent allocation state, allowing concurrent key and value operations without interference.

**Sources:** [README.md:100](), [spatten_hardware/hardware/src/main/scala/spatten/SpAttenController.scala]()

---

## Key Design Features

The buffer management system implements several important design patterns:

| Feature | Implementation | Benefit |
|---------|---------------|----------|
| **Circular Buffer Management** | Head/tail pointers with wraparound [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:61-83]() | Prevents fragmentation, maximizes utilization |
| **Handle-Based Allocation** | Return opaque handles instead of raw addresses [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala:20]() | Allows out-of-order release with in-order recycling |
| **Tag-Based Validation** | Each buffer line has an associated tag [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:85-88]() | Detects stale reads from concurrent writes |
| **Rollback Support** | Speculative issue with rollback on tag mismatch [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:180-243]() | Maintains consistency without blocking |
| **Bit-Sliced Storage** | Separate RAM per data bit [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:78-83]() | Enables efficient multi-port access via banking |
| **Mask-Based Writes** | Per-bit write masks [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala:29]() | Supports partial updates (e.g., progressive quantization) |

These features enable efficient, concurrent buffer operations while maintaining data consistency across the multi-stage SpAtten pipeline.

**Sources:** [spatten_hardware/hardware/src/main/scala/spatten/Buffer.scala](), [spatten_hardware/hardware/src/main/scala/spatten/BufferManager.scala]()

---

