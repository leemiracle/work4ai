<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 4 Memory Hierarchy · fetched 2026-11-22 -->

# Memory Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cache.cpp](src/cache.cpp)
- [src/init.cpp](src/init.cpp)
- [src/str.h](src/str.h)
- [src/zsim.h](src/zsim.h)

</details>



## Purpose and Scope

This document describes the memory hierarchy subsystem in zsim, which is responsible for simulating memory access operations, caches, and memory controllers. The memory hierarchy in zsim is highly configurable and can model various cache configurations, replacement policies, and memory controller types to support detailed simulation of modern computer systems.

This page covers the architecture of cache components, memory controllers, and how they interact within the simulation framework. For details about how cores interact with the memory subsystem, see [Core Models](#3). For information about how events are processed in the simulation loop, see [Core Simulation Loop](#2.1).

## Memory Hierarchy Overview

The memory hierarchy in zsim consists of a tree of memory objects connected through parent-child relationships. At the top level are the cores that generate memory requests. At the bottom level are memory controllers that service these requests. In between are various levels of caches organized in a hierarchical manner.

```mermaid
graph TD
    subgraph "Memory Hierarchy Structure"
        Cores["Cores"] -->|"Memory Requests"| L1["L1 Caches"]
        L1 -->|"Misses"| L2["L2 Caches"]
        L2 -->|"Misses"| LLC["Last-Level Cache (LLC)"]
        LLC -->|"Misses"| MEM["Memory Controllers"]
        
        L1 -.->|"coherence"| L1
        L2 -.->|"coherence"| L2
        LLC -.->|"coherence"| LLC
    end
```

Sources: [src/init.cpp:422-599]()

The memory hierarchy is built during initialization by a series of functions in `init.cpp` that construct caches and memory controllers according to the simulator configuration. The hierarchy is organized as a tree where each node is a "cache group" that can contain multiple banks and instances of caches.

## Cache Architecture

Caches in zsim are implemented as composite objects consisting of four main components:

1. **Cache Bank**: The basic unit of caching that contains cache lines
2. **Cache Array**: The data structure that stores and organizes cache lines
3. **Replacement Policy**: Determines which lines to evict when space is needed
4. **Coherence Controller (CC)**: Maintains cache coherence across the hierarchy

```mermaid
graph TD
    subgraph "Cache Architecture"
        CA["Cache"] -->|"contains"| CacheArray["Cache Array"]
        CA -->|"uses"| ReplPolicy["Replacement Policy"]
        CA -->|"controlled by"| CC["Coherence Controller"]
        
        CacheArray -->|"implements"| ArrayType["Array Type (SetAssoc, Z, IdealLRU)"]
        ReplPolicy -->|"implements"| ReplType["Policy Type (LRU, LFU, TreeLRU, etc.)"]
        CC -->|"implements"| CCType["CC Type (MESI, Terminal CC)"]
    end
```

Sources: [src/cache.cpp:33-46](), [src/init.cpp:85-299]()

### Cache Types

zsim supports several types of caches:

| Cache Type | Description |
|------------|-------------|
| Simple     | Basic cache implementation for non-terminal (not connected directly to cores) caches |
| Timing     | Advanced cache with timing models for latency simulation |
| Tracing    | Cache that records memory access traces |
| FilterCache | Optimized terminal cache (connected directly to cores) that filters memory requests |

Sources: [src/init.cpp:272-290]()

### Cache Arrays

The cache array is the data structure that stores and organizes cache lines. zsim supports several types:

| Array Type | Description |
|------------|-------------|
| SetAssoc   | Traditional set-associative cache organization |
| Z          | Z-Cache organization, supporting more replacement candidates |
| IdealLRU   | Ideal LRU implementation with perfect replacement |
| IdealLRUPart | Ideal LRU with partitioning support |

Sources: [src/init.cpp:234-251]()

### Cache Replacement Policies

The replacement policy determines which cache line to evict when a cache is full. zsim supports:

| Policy Type | Description |
|-------------|-------------|
| LRU         | Least Recently Used policy |
| LFU         | Least Frequently Used policy |
| TreeLRU     | LRU implemented with a tree structure |
| NRU         | Not Recently Used policy |
| Rand        | Random replacement policy |
| WayPart     | Way partitioning for shared caches |
| Vantage     | Scalable and efficient cache partitioning scheme |
| IdealLRUPart | Ideal LRU with explicit partitioning |

Sources: [src/init.cpp:145-227]()

## Memory Controller Architecture

Memory controllers in zsim represent the interface between the cache hierarchy and main memory. Different memory controller types are available to model various memory technologies and behaviors:

```mermaid
graph TD
    subgraph "Memory Controller Types"
        MC["Memory Controller"] --> Simple["Simple Memory"]
        MC --> MD1["MD1 Memory"]
        MC --> WeaveMD1["Weave MD1 Memory"]
        MC --> WeaveSimple["Weave Simple Memory"]
        MC --> DDR["DDR Memory"]
        MC --> DRAMSim["DRAMSim Memory"]
        MC --> Detailed["Detailed Memory"]
    end
```

Sources: [src/init.cpp:326-370]()

### Memory Controller Types

| Controller Type | Description |
|-----------------|-------------|
| Simple          | Basic memory controller with fixed latency |
| MD1             | Memory controller with bandwidth modeling |
| WeaveMD1        | MD1 with support for weaved simulation |
| WeaveSimple     | Simple with support for weaved simulation |
| DDR             | Detailed DDR memory model |
| DRAMSim         | Integration with DRAMSim memory simulator |
| Detailed        | Custom detailed memory controller |

Sources: [src/init.cpp:302-323](), [src/init.cpp:334-368]()

## Cache Coherence

zsim implements the MESI (Modified, Exclusive, Shared, Invalid) cache coherence protocol to maintain consistency across the cache hierarchy. Two types of coherence controllers are available:

1. **MESICC**: Used for non-terminal caches
2. **MESITerminalCC**: Used for terminal caches (connected directly to cores)

The coherence controllers handle operations such as:
- Handling memory requests (GETS, GETX) from higher level caches
- Sending invalidation requests to maintain coherence
- Managing cache line states according to the MESI protocol
- Coordinating with other caches in the hierarchy

```mermaid
graph LR
    subgraph "MESI State Transitions"
        I["Invalid"] -->|"GETS (no sharers)"| E["Exclusive"]
        I -->|"GETS (has sharers)"| S["Shared"]
        I -->|"GETX"| M["Modified"]
        E -->|"Write"| M
        E -->|"INV"| I
        S -->|"GETX"| M
        S -->|"INV"| I
        M -->|"GETS from other"| S
        M -->|"INV"| I
    end
```

Sources: [src/init.cpp:264-269]()

## Memory Hierarchy Configuration

The memory hierarchy in zsim is highly configurable through the configuration file. Each cache and memory controller can be customized with various parameters.

### Cache Configuration Example

```
sys.caches.l1d.size = 32768  # 32KB
sys.caches.l1d.banks = 1
sys.caches.l1d.type = "Simple"
sys.caches.l1d.array.type = "SetAssoc"
sys.caches.l1d.array.ways = 8
sys.caches.l1d.repl.type = "LRU"
sys.caches.l1d.latency = 4
```

Sources: [src/init.cpp:394-417]()

### Memory Controller Configuration Example

```
sys.mem.type = "DDR"
sys.mem.ranksPerChannel = 4
sys.mem.banksPerRank = 8
sys.mem.pageSize = 8192
sys.mem.tech = "DDR3-1333-CL10"
```

Sources: [src/init.cpp:302-324]()

## Memory Hierarchy Construction

During initialization, zsim builds the memory hierarchy by constructing the caches and memory controllers and connecting them according to the configuration. This process follows these steps:

1. Parse the configuration to identify cache groups and their relationships
2. Build the memory controllers
3. Build each cache group, starting from the LLC (Last-Level Cache)
4. Connect the caches and memory controllers according to the hierarchy

```mermaid
flowchart TD
    subgraph "Memory Hierarchy Construction"
        config["Parse Configuration"] --> parentMap["Build Parent-Child Maps"]
        parentMap --> llc["Identify LLC"]
        llc --> buildCaches["Build Cache Groups"]
        buildCaches --> buildMem["Build Memory Controllers"]
        buildMem --> connect["Connect Components"]
    end
```

Sources: [src/init.cpp:422-456](), [src/init.cpp:497-520](), [src/init.cpp:525-599]()

## Memory Access Flow

When a memory access is initiated by a core, it propagates through the memory hierarchy as follows:

1. Core generates a memory request (load/store)
2. Request is sent to the L1 cache
3. If hit, the request is serviced by the L1 cache
4. If miss, the request is forwarded to the next level cache
5. This process continues until a hit occurs or the request reaches main memory
6. Response travels back through the hierarchy to the core

```mermaid
sequenceDiagram
    participant Core
    participant L1 as L1 Cache
    participant L2 as L2 Cache
    participant LLC as Last-Level Cache
    participant Mem as Memory Controller
    
    Core->>L1: "Memory Request (addr)"
    alt Hit in L1
        L1->>Core: "Response (data)"
    else Miss in L1
        L1->>L2: "GETS/GETX Request"
        alt Hit in L2
            L2->>L1: "Response (data)"
            L1->>Core: "Response (data)"
        else Miss in L2
            L2->>LLC: "GETS/GETX Request"
            alt Hit in LLC
                LLC->>L2: "Response (data)"
                L2->>L1: "Response (data)"
                L1->>Core: "Response (data)"
            else Miss in LLC
                LLC->>Mem: "Memory Request"
                Mem->>LLC: "Response (data)"
                LLC->>L2: "Response (data)"
                L2->>L1: "Response (data)"
                L1->>Core: "Response (data)"
            end
        end
    end
```

Sources: [src/cache.cpp:61-126]()

## Event Recording and Timing

The memory hierarchy is integrated with zsim's event recording system to model timing accurately. When a memory access occurs, timing events are created to represent the latency of the operation. These events are then processed by the contention simulator to model resource contention accurately.

Key components of this process include:

1. **EventRecorder**: Records timing events generated by memory accesses
2. **TimingEvent**: Represents a timing-relevant operation with start and end cycles
3. **ContentionSim**: Simulates resource contention by processing timing events

Sources: [src/cache.cpp:82-118]()

## Relation to Other Subsystems

The memory hierarchy interacts with several other subsystems in zsim:

1. **Core Models**: Generate memory requests that are serviced by the memory hierarchy
2. **Event Recording**: Records timing events generated by memory accesses
3. **Statistics Collection**: Collects and reports statistics about the memory hierarchy
4. **Process Management**: Manages processes that use the memory hierarchy

These interactions are coordinated through global structures like `GlobSimInfo` in `zsim.h`, which contains pointers to the various components of the simulation.

Sources: [src/zsim.h:76-184]()

---

