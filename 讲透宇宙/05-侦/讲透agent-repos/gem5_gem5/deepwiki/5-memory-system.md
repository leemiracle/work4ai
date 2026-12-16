<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 5 Memory System · fetched 2026-11-19 -->

# Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu/checker/cpu.cc](src/cpu/checker/cpu.cc)
- [src/cpu/minor/lsq.cc](src/cpu/minor/lsq.cc)
- [src/cpu/minor/lsq.hh](src/cpu/minor/lsq.hh)
- [src/dev/io_device.cc](src/dev/io_device.cc)
- [src/dev/io_device.hh](src/dev/io_device.hh)
- [src/mem/AddrMapper.py](src/mem/AddrMapper.py)
- [src/mem/Bridge.py](src/mem/Bridge.py)
- [src/mem/CommMonitor.py](src/mem/CommMonitor.py)
- [src/mem/MemChecker.py](src/mem/MemChecker.py)
- [src/mem/MemDelay.py](src/mem/MemDelay.py)
- [src/mem/SConscript](src/mem/SConscript)
- [src/mem/SerialLink.py](src/mem/SerialLink.py)
- [src/mem/XBar.py](src/mem/XBar.py)
- [src/mem/bridge.cc](src/mem/bridge.cc)
- [src/mem/bridge.hh](src/mem/bridge.hh)
- [src/mem/cache/Cache.py](src/mem/cache/Cache.py)
- [src/mem/cache/SConscript](src/mem/cache/SConscript)
- [src/mem/cache/base.cc](src/mem/cache/base.cc)
- [src/mem/cache/base.hh](src/mem/cache/base.hh)
- [src/mem/cache/cache.cc](src/mem/cache/cache.cc)
- [src/mem/cache/cache.hh](src/mem/cache/cache.hh)
- [src/mem/cache/mshr.cc](src/mem/cache/mshr.cc)
- [src/mem/cache/mshr.hh](src/mem/cache/mshr.hh)
- [src/mem/cache/mshr_queue.cc](src/mem/cache/mshr_queue.cc)
- [src/mem/cache/mshr_queue.hh](src/mem/cache/mshr_queue.hh)
- [src/mem/cache/noncoherent_cache.cc](src/mem/cache/noncoherent_cache.cc)
- [src/mem/cache/noncoherent_cache.hh](src/mem/cache/noncoherent_cache.hh)
- [src/mem/cache/queue.hh](src/mem/cache/queue.hh)
- [src/mem/cache/queue_entry.hh](src/mem/cache/queue_entry.hh)
- [src/mem/cache/tags/SConscript](src/mem/cache/tags/SConscript)
- [src/mem/cache/tags/Tags.py](src/mem/cache/tags/Tags.py)
- [src/mem/cache/tags/base.cc](src/mem/cache/tags/base.cc)
- [src/mem/cache/tags/base.hh](src/mem/cache/tags/base.hh)
- [src/mem/cache/tags/base_set_assoc.cc](src/mem/cache/tags/base_set_assoc.cc)
- [src/mem/cache/tags/base_set_assoc.hh](src/mem/cache/tags/base_set_assoc.hh)
- [src/mem/cache/tags/fa_lru.cc](src/mem/cache/tags/fa_lru.cc)
- [src/mem/cache/tags/fa_lru.hh](src/mem/cache/tags/fa_lru.hh)
- [src/mem/cache/tags/sector_tags.cc](src/mem/cache/tags/sector_tags.cc)
- [src/mem/cache/tags/sector_tags.hh](src/mem/cache/tags/sector_tags.hh)
- [src/mem/cache/write_queue.cc](src/mem/cache/write_queue.cc)
- [src/mem/cache/write_queue.hh](src/mem/cache/write_queue.hh)
- [src/mem/cache/write_queue_entry.cc](src/mem/cache/write_queue_entry.cc)
- [src/mem/cache/write_queue_entry.hh](src/mem/cache/write_queue_entry.hh)
- [src/mem/comm_monitor.cc](src/mem/comm_monitor.cc)
- [src/mem/comm_monitor.hh](src/mem/comm_monitor.hh)
- [src/mem/packet.cc](src/mem/packet.cc)
- [src/mem/packet.hh](src/mem/packet.hh)
- [src/mem/port.cc](src/mem/port.cc)
- [src/mem/port.hh](src/mem/port.hh)
- [src/mem/qos/QoSMemCtrl.py](src/mem/qos/QoSMemCtrl.py)
- [src/mem/request.hh](src/mem/request.hh)
- [src/mem/ruby/network/MessageBuffer.cc](src/mem/ruby/network/MessageBuffer.cc)
- [src/mem/ruby/network/MessageBuffer.hh](src/mem/ruby/network/MessageBuffer.hh)
- [src/mem/ruby/network/MessageBuffer.py](src/mem/ruby/network/MessageBuffer.py)
- [src/mem/serial_link.cc](src/mem/serial_link.cc)
- [src/mem/serial_link.hh](src/mem/serial_link.hh)
- [src/mem/tport.cc](src/mem/tport.cc)
- [src/mem/tport.hh](src/mem/tport.hh)

</details>



## Purpose and Scope

This document describes gem5's memory subsystem, which handles all memory transactions from CPUs to main memory. The memory system includes transaction abstractions (`Packet` and `Request` classes), cache hierarchies with coherence protocols, TLBs with page table walkers, and memory controllers. This page covers the core memory infrastructure components and their interactions.

For details on transaction lifecycle, see [Packet and Request Transaction Model](#5.1). For details on cache organization and coherence, see [Cache Hierarchy](#5.2). For address translation mechanisms, see [TLB and Address Translation](#5.3). For memory controller details, see [Memory Controllers and DRAM Models](#5.4). For prefetching and compression, see [Cache Prefetchers and Compressors](#5.5).

---

## Memory System Architecture

The memory subsystem implements a layered hierarchy where each component communicates through standardized packet-based interfaces. Requests flow from CPUs through TLBs, caches, interconnects, and finally to memory controllers.

```mermaid
graph TB
    subgraph "CPU Interface"
        CPU["CPU Core"]
        InstPort["Instruction Port"]
        DataPort["Data Port / LSQ"]
    end
    
    subgraph "Address Translation"
        ITLB["ITLB<br/>(src/arch/arm/tlb.hh)"]
        DTLB["DTLB<br/>(src/arch/arm/tlb.hh)"]
        ITW["Instruction TableWalker"]
        DTW["Data TableWalker"]
    end
    
    subgraph "L1 Cache Layer"
        ICache["L1 ICache<br/>(Cache)"]
        DCache["L1 DCache<br/>(Cache)"]
        ICacheTags["BaseTags"]
        DCacheTags["BaseTags"]
        ICacheMSHR["MSHRQueue"]
        DCacheMSHR["MSHRQueue"]
    end
    
    subgraph "Interconnect"
        L2XBar["SystemXBar / Crossbar"]
    end
    
    subgraph "L2 Cache Layer"
        L2Cache["L2 Cache (shared)"]
        L2Tags["BaseTags"]
        L2MSHR["MSHRQueue"]
    end
    
    subgraph "Memory Side"
        MemXBar["Memory Bus"]
        MemCtrl["Memory Controller"]
    end
    
    CPU --> InstPort
    CPU --> DataPort
    
    InstPort --> ITLB
    DataPort --> DTLB
    
    ITLB --> ITW
    DTLB --> DTW
    
    ITLB --> ICache
    DTLB --> DCache
    
    ICache --> ICacheTags
    ICache --> ICacheMSHR
    DCache --> DCacheTags
    DCache --> DCacheMSHR
    
    ICache --> L2XBar
    DCache --> L2XBar
    
    L2XBar --> L2Cache
    L2Cache --> L2Tags
    L2Cache --> L2MSHR
    
    L2Cache --> MemXBar
    MemXBar --> MemCtrl
```

**Sources:** [src/mem/cache/base.hh:103-104](), [src/mem/cache/cache.hh:67-68](), [src/mem/SConscript:51-52]()

---

## Transaction Model: Packet and Request

All memory transactions in gem5 are encapsulated in two primary classes: `Request` and `Packet`. A `Request` represents the persistent state of a memory operation throughout its lifetime, while `Packet` objects are created and destroyed as the request traverses different levels of the memory hierarchy.

### Request Class

The `Request` class [src/mem/request.hh:97-428]() stores persistent information about memory operations such as:

- **Addresses and size:** Physical and virtual addresses [src/mem/request.hh:320-326]().
- **Requestor information:** ID of the requester [src/mem/request.hh:331]().
- **Operation flags:** Various flags to indicate properties like uncacheable access, instruction fetch, privileged access, strict ordering, atomic operations, and prefetch requests [src/mem/request.hh:104-171]().

These flags guide the memory system's treatment of requests for correctness and optimization.

### Packet Class

The `Packet` class [src/mem/packet.hh:294-1432]() represents a message carrying a `Request` between levels in the memory hierarchy. It specifies:

- **Command type:** The operation (e.g., `ReadReq`, `WriteReq`, `WritebackDirty`, `CleanEvict`) defined in `MemCmd` [src/mem/packet.hh:76-153]() including attributes such as `IsRead`, `IsWrite`, `NeedsResponse`, `NeedsWritable`, and `FromCache`.
- **Data payload:** A pointer to the data being transferred.
- **Sender state stack:** Maintains state across traversed components for correct response handling.

These abstractions isolate different layers and allow flexible composition of components.

For complete explanation of the packet/request design and lifecycle, see [Packet and Request Transaction Model](#5.1).

**Sources:** [src/mem/request.hh:97-428](), [src/mem/packet.hh:76-285](), [src/mem/packet.cc:65-132]()

---

## Cache Hierarchy Implementation

The gem5 memory system supports various cache organization styles, coherent protocols, and modular topology.

### Cache Class Hierarchy

```mermaid
classDiagram
    class ClockedObject {
        +clockEdge()
        +schedule()
    }
    
    class BaseCache {
        +MSHRQueue mshrQueue
        +WriteQueue writeBuffer
        +BaseTags* tags
        +prefetch::Base* prefetcher
        +CpuSidePort cpuSidePort
        +MemSidePort memSidePort
        +access()
    }
    
    class Cache {
        +satisfyRequest()
        +handleTimingReqHit()
        +handleTimingReqMiss()
        +recvTimingReq()
        +sendMSHRQueuePacket()
    }
    
    class NoncoherentCache {
        +recvTimingReq()
    }
    
    ClockedObject <|-- BaseCache
    BaseCache <|-- Cache
    BaseCache <|-- NoncoherentCache
```

- `BaseCache` forms the common cache framework including MSHRs (Miss Status Holding Registers), write buffers, tag stores, and prefetchers.
- `Cache` extends `BaseCache` to implement a fully coherent cache with flexible topologies, including mechanisms for cache line promotions, snoop handling, writebacks, and MSHR servicing.
- `NoncoherentCache` provides a cache without coherence, typically for isolated caching or special use-cases.

This class design allows modular extension for various cache protocols and structures.

**Sources:** [src/mem/cache/base.hh:103-114](), [src/mem/cache/cache.hh:67-162](), [src/mem/cache/noncoherent_cache.hh:54-55]()

### BaseCache Core Components

The key components within `BaseCache` include:

- **MSHRQueue (`mshrQueue`)**: Tracks outstanding cache misses and consolidates requests targeting the same block to avoid redundant downstream requests [src/mem/cache/base.hh:87]().

- **WriteQueue (`writeBuffer`)**: Buffers writebacks and evictions before sending them downstream [src/mem/cache/base.hh:88]().

- **Tag Store (`tags`)**: Maintains metadata about cache blocks (validity, tags, replacement state) and supports block lookup, insertion, and invalidation.

- **Prefetcher (`prefetcher`)**: Optional component predicting future accesses to improve cache hit rates [src/mem/cache/base.hh:92]().

- **Compressor (`compressor`)**: Optional cache compression algorithm to fit more data blocks effectively [src/mem/cache/base.hh:90]().

For further details on cache mechanisms and components, see [Cache Hierarchy](#5.2).

**Sources:** [src/mem/cache/base.hh:81-144](), [src/mem/cache/base.cc:81-144]()

---

## Tag Store Organization

The tag store is responsible for maintaining the mapping from addresses to cache blocks and managing replacement policies.

### BaseSetAssoc Tags

The `BaseSetAssoc` class implements a set-associative tag store. It divides the cache into multiple sets, each containing multiple ways (blocks), and employs an indexing policy to locate sets and a replacement policy to select eviction victims.

Key features:
- Tracks blocks using a vector of `CacheBlk` entries [src/mem/cache/tags/base_set_assoc.hh:82]().
- Updates replacement metadata on access [src/mem/cache/tags/base_set_assoc.hh:149]().

### FALRU (Fully Associative LRU)

The `FALRU` class implements a fully associative tag store with strict Least Recently Used (LRU) ordering.

Key traits:
- Uses doubly-linked list of blocks (`FALRUBlk`) with `head` representing the Most Recently Used and `tail` the Least Recently Used block [src/mem/cache/tags/fa_lru.hh:121-124]().
- Employs a hash table (`tagHash`) from a `(tag, security)` pair to blocks for O(1) lookup [src/mem/cache/tags/fa_lru.hh:136-139]().
- Moves blocks to the head on access to maintain recency [src/mem/cache/tags/fa_lru.cc:146-154]().

These tag store implementations enable flexible cache structures in gem5.

**Sources:** [src/mem/cache/tags/base_set_assoc.hh:75-184](), [src/mem/cache/tags/fa_lru.hh:82-187](), [src/mem/cache/tags/fa_lru.cc:42-166]()

---

## TLB and Address Translation

The Translation Lookaside Buffer (TLB) subsystem in gem5 caches virtual-to-physical address translations. It interfaces closely with the CPU and memory system to ensure efficient address translation.

TLB architecture and page table walk mechanisms are ISA-specific but integrated with the memory system for timing and correctness.

For detailed address translation and TLB design, see [TLB and Address Translation](#5.3).

---

## Memory Controllers and DRAM Models

The memory controllers in gem5 manage communication with the physical memory devices. The memory controller layer abstracts different types of memory technologies — DRAM (DDR3, DDR4), High Bandwidth Memory (HBM), and Non-Volatile Memory (NVM).

Key components include:
- `MemCtrl`, the generic memory controller [src/mem/SConscript:51-52]().
- DRAM interfaces such as `DRAMInterface` for modeling DDR3/4 [src/mem/SConscript:56-57]().
- HBM controller `HBMCtrl` supporting modern stacked memory [src/mem/SConscript:54]().

Memory interconnects like coherent crossbars and bridges connect controllers with caches.

See [Memory Controllers and DRAM Models](#5.4) for details.

---

## Cache Prefetchers and Compressors

Prefetchers in gem5 predict future cache accesses to reduce miss latency and increase cache performance. The memory system supports multiple prefetcher types (stride, queued, FDP, AMPM).

Cache compressors reduce the effective cache footprint by compressing cached blocks to store more data at the same physical capacity.

Both prefetchers and compressors integrate seamlessly with caches through the `BaseCache` class interfaces via the `prefetcher` and `compressor` pointers.

See [Cache Prefetchers and Compressors](#5.5) for detailed documentation.

**Sources:** [src/mem/cache/base.hh:90-92](), [src/mem/cache/base.cc:133-144]()

---

# Summary Diagram: Core Cache Classes and Components

```mermaid
classDiagram
    class BaseCache {
        +access(PacketPtr pkt, CacheBlk *&blk, Cycles &lat)
        +cpuSidePort
        +memSidePort
        +prefetcher
        +compressor
        +MSHRQueue mshrQueue
        +WriteQueue writeBuffer
        +BaseTags* tags
    }
    
    class Cache {
        +satisfyRequest(PacketPtr pkt, CacheBlk *blk)
        +handleTimingReqHit()
        +handleTimingReqMiss()
        +sendMSHRQueuePacket(MSHR* mshr)
    }
    
    class CacheBlk {
        +isValid()
        +tag
        +isDirty()
        +setState()
    }
    
    class MSHR {
        +add(PacketPtr pkt)
        +downstreamPending
        +pendingModified
    }
    
    BaseCache <|-- Cache
    Cache "1" o-- "many" CacheBlk : contains
    Cache "1" o-- "many" MSHR : manages
```

This diagram relates natural language concepts (Cache, CacheBlk, MSHR) to code entities and highlights central classes from `src/mem/cache/cache.hh`, `src/mem/cache/base.hh`, and `src/mem/cache/mshr.cc`.

**Sources:** [src/mem/cache/base.hh:103-104](), [src/mem/cache/cache.hh:67-173](), [src/mem/cache/mshr.cc:60-183]()

---

# Memory System Overview Diagram: Packet & Request Classes

```mermaid
classDiagram
    class Request {
        +Addr _paddr
        +Addr _vaddr
        +uint32_t _size
        +FlagsType _flags
        +RequestorID _requestorId
    }
    
    class Packet {
        +MemCmd::Command cmd
        +Request* req
        +PacketDataPtr data
        +SenderStateStack senderStates
        +setCacheResponding()
        +setHasSharers()
        +isRead()
        +isWrite()
    }
    
    class MemCmd {
        <<enumeration>>
        ReadReq
        WriteReq
        WritebackDirty
        CleanEvict
        UpgradeReq
        ...
    }
    
    Request <|-- Packet : encapsulates
    Packet --> MemCmd : has command
```

This diagram bridges the abstract transaction entities to code classes defined in `src/mem/request.hh` and `src/mem/packet.hh`.

---

# Cross-References to Child Pages

- For detailed transaction handling and port communication: see [Packet and Request Transaction Model](#5.1).
- For cache designs, coherence protocols, and configuration: see [Cache Hierarchy](#5.2).
- For TLB design and page table walking: see [TLB and Address Translation](#5.3).
- For memory controllers, DRAM models, and interconnects: see [Memory Controllers and DRAM Models](#5.4).
- For cache prefetching algorithms and compression schemes: see [Cache Prefetchers and Compressors](#5.5).

---

# Concluding Remarks

The gem5 memory system offers a comprehensive, modular, and extensible infrastructure enabling detailed memory hierarchy simulation. From transaction modeling to caches, coherence, TLBs, and memory controllers, each component plays a vital role in accurate architectural simulation.

This page has provided a high-level overview linking major subsystems to their implementation components, grounding the memory system's conceptual understanding and serving as a gateway to deeper technical details.

---

**Sources:**  
[src/mem/request.hh:97-428](), [src/mem/packet.hh:76-153](), [src/mem/packet.cc:65-132](),  
[src/mem/cache/base.hh:81-144](), [src/mem/cache/base.cc:81-144](), [src/mem/cache/cache.hh:67-173](), [src/mem/cache/mshr.cc:60-183](),  
[src/mem/cache/tags/base_set_assoc.hh:75-184](), [src/mem/cache/tags/fa_lru.hh:82-187](), [src/mem/cache/tags/fa_lru.cc:42-166](),  
[src/mem/SConscript:41-130]()

---

