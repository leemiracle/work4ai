<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-elements · page 3 Memory Hierarchy Elements · fetched 2026-11-22 -->

# Memory Hierarchy Elements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sst/elements/memHierarchy/Makefile.am](src/sst/elements/memHierarchy/Makefile.am)
- [src/sst/elements/memHierarchy/cacheController.cc](src/sst/elements/memHierarchy/cacheController.cc)
- [src/sst/elements/memHierarchy/cacheController.h](src/sst/elements/memHierarchy/cacheController.h)
- [src/sst/elements/memHierarchy/cacheFactory.cc](src/sst/elements/memHierarchy/cacheFactory.cc)
- [src/sst/elements/memHierarchy/directoryController.cc](src/sst/elements/memHierarchy/directoryController.cc)
- [src/sst/elements/memHierarchy/directoryController.h](src/sst/elements/memHierarchy/directoryController.h)
- [src/sst/elements/memHierarchy/memLink.cc](src/sst/elements/memHierarchy/memLink.cc)
- [src/sst/elements/memHierarchy/memLink.h](src/sst/elements/memHierarchy/memLink.h)
- [src/sst/elements/memHierarchy/memLinkBase.h](src/sst/elements/memHierarchy/memLinkBase.h)
- [src/sst/elements/memHierarchy/memNIC.cc](src/sst/elements/memHierarchy/memNIC.cc)
- [src/sst/elements/memHierarchy/memNIC.h](src/sst/elements/memHierarchy/memNIC.h)
- [src/sst/elements/memHierarchy/membackend/backing.h](src/sst/elements/memHierarchy/membackend/backing.h)
- [src/sst/elements/memHierarchy/membackend/memBackend.h](src/sst/elements/memHierarchy/membackend/memBackend.h)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h](src/sst/elements/memHierarchy/membackend/memBackendConvertor.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h](src/sst/elements/memHierarchy/membackend/simpleMemBackend.h)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.cc)
- [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h)
- [src/sst/elements/memHierarchy/memoryController.cc](src/sst/elements/memHierarchy/memoryController.cc)
- [src/sst/elements/memHierarchy/memoryController.h](src/sst/elements/memHierarchy/memoryController.h)
- [src/sst/elements/memHierarchy/multithreadL1Shim.cc](src/sst/elements/memHierarchy/multithreadL1Shim.cc)
- [src/sst/elements/memHierarchy/multithreadL1Shim.h](src/sst/elements/memHierarchy/multithreadL1Shim.h)
- [src/sst/elements/memHierarchy/scratchpad.cc](src/sst/elements/memHierarchy/scratchpad.cc)
- [src/sst/elements/memHierarchy/scratchpad.h](src/sst/elements/memHierarchy/scratchpad.h)
- [src/sst/elements/memHierarchy/standardInterface.cc](src/sst/elements/memHierarchy/standardInterface.cc)
- [src/sst/elements/memHierarchy/standardInterface.h](src/sst/elements/memHierarchy/standardInterface.h)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.cc](src/sst/elements/memHierarchy/testcpu/standardCPU.cc)
- [src/sst/elements/memHierarchy/testcpu/standardCPU.h](src/sst/elements/memHierarchy/testcpu/standardCPU.h)

</details>



The Memory Hierarchy Elements in SST provide a comprehensive framework for simulating memory systems with various levels of detail and complexity. This document covers the core components that make up the memory hierarchy simulation infrastructure, including memory controllers, caches, directories, and the interfaces between them.

For information about specific CPU simulation elements that connect to this memory hierarchy, see [CPU Simulation Elements](#2).

## Overview of Memory Hierarchy Architecture

The memory hierarchy in SST consists of several key components that work together to simulate memory systems with varying levels of fidelity. These components include caches, memory controllers, directory controllers, and various interfaces that connect them.

```mermaid
graph TB
    subgraph "Memory Hierarchy Components"
        CACHE["Cache<br/>Simulates cache levels (L1/L2/L3)"]
        MEMCTRL["MemoryController<br/>Interfaces with memory backends"]
        DIRCTRL["DirectoryController<br/>Manages coherence"]
        SCRATCH["Scratchpad<br/>Fast local memory"]
    end
    
    subgraph "Interfaces"
        MEMLINK["MemLink<br/>Direct component connection"]
        MEMNIC["MemNIC<br/>Network interface"]
        STDMEM["StandardInterface<br/>CPU-memory interface"]
    end
    
    subgraph "Memory Backends"
        SIMPLE["SimpleMemory<br/>Basic timing model"]
        TIMING["TimingDRAM<br/>Detailed DRAM model"]
        DRAMSIM["DRAMSim<br/>External simulator integration"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    CACHE -- "Uses" --> MEMLINK
    CACHE -- "Uses" --> MEMNIC
    MEMCTRL -- "Uses" --> MEMLINK
    MEMCTRL -- "Uses" --> MEMNIC
    MEMCTRL -- "Controls" --> SIMPLE
    MEMCTRL -- "Controls" --> TIMING
    MEMCTRL -- "Controls" --> DRAMSIM
    MEMCTRL -- "Uses" --> BACKING
    DIRCTRL -- "Uses" --> MEMLINK
    DIRCTRL -- "Uses" --> MEMNIC
    SCRATCH -- "Uses" --> MEMLINK
    SCRATCH -- "Uses" --> MEMNIC
    
    CPU[External CPU Component] -- "Connects via" --> STDMEM
    STDMEM -- "Translates to" --> MEMLINK
```

Sources: [src/sst/elements/memHierarchy/Makefile.am:1-541](src/sst/elements/memHierarchy/Makefile.am:1-541), [src/sst/elements/memHierarchy/memoryController.h:1-190](src/sst/elements/memHierarchy/memoryController.h:1-190), [src/sst/elements/memHierarchy/cacheController.h:1-500](src/sst/elements/memHierarchy/cacheController.h:1-500), [src/sst/elements/memHierarchy/directoryController.h:1-100](src/sst/elements/memHierarchy/directoryController.h:1-100)

## Core Components

### Memory Controller

The Memory Controller (`MemController`) serves as the interface between the memory hierarchy and the actual memory backend models. It handles memory requests, translates addresses, and manages the backing store for memory contents.

Key responsibilities:
- Receives memory requests from higher-level components
- Forwards requests to the appropriate memory backend
- Manages address translation between global and local memory spaces
- Handles memory content backing (storing actual memory values)
- Processes responses from memory backends and forwards them back up the hierarchy

```mermaid
graph TB
    subgraph "MemoryController"
        CTRL["MemController<br/>Main controller logic"]
        BACKCONV["MemBackendConvertor<br/>Translates requests to backend format"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    subgraph "Memory Backends"
        SIMPLE["SimpleMemory<br/>Constant latency model"]
        TIMING["TimingDRAM<br/>Detailed timing model"]
        DRAMSIM["DRAMSim/Ramulator<br/>External simulator integration"]
    end
    
    subgraph "Interfaces"
        LINK["MemLinkBase<br/>Communication interface"]
        CUSTOM["CustomCmdHandler<br/>Custom command processing"]
    end
    
    LINK -- "Memory requests" --> CTRL
    CTRL -- "Translates requests" --> BACKCONV
    BACKCONV -- "Backend-specific requests" --> SIMPLE
    BACKCONV -- "Backend-specific requests" --> TIMING
    BACKCONV -- "Backend-specific requests" --> DRAMSIM
    CTRL -- "Read/Write data" --> BACKING
    CTRL -- "Custom commands" --> CUSTOM
    SIMPLE -- "Responses" --> BACKCONV
    TIMING -- "Responses" --> BACKCONV
    DRAMSIM -- "Responses" --> BACKCONV
    BACKCONV -- "Translated responses" --> CTRL
    CTRL -- "Memory responses" --> LINK
```

The Memory Controller supports different types of backing stores for memory contents:
- `mmap`: Memory-mapped file backing
- `malloc`: Malloc-based memory allocation
- `none`: No backing (for performance-focused simulations)

Sources: [src/sst/elements/memHierarchy/memoryController.cc:1-600](src/sst/elements/memHierarchy/memoryController.cc:1-600), [src/sst/elements/memHierarchy/memoryController.h:1-190](src/sst/elements/memHierarchy/memoryController.h:1-190), [src/sst/elements/memHierarchy/membackend/backing.h:1-100](src/sst/elements/memHierarchy/membackend/backing.h:1-100)

### Cache Controller

The Cache Controller (`Cache`) simulates various levels of cache memory (L1, L2, L3) with different coherence protocols and inclusion policies. It manages cache lines, handles coherence traffic, and interfaces with both higher and lower levels of the memory hierarchy.

Key features:
- Configurable cache size, associativity, and line size
- Support for different coherence protocols (MESI, MSI, None)
- Support for inclusive and non-inclusive caches
- Prefetching capabilities through listener interfaces
- Bank conflict modeling

```mermaid
graph TB
    subgraph "Cache Controller"
        CACHE["Cache<br/>Main controller"]
        COHMGR["CoherenceController<br/>Protocol implementation"]
        MSHR["MSHR<br/>Miss Status Holding Register"]
        ARRAY["CacheArray<br/>Cache storage"]
        REPL["ReplacementManager<br/>Replacement policy"]
    end
    
    subgraph "Interfaces"
        LINKUP["MemLinkBase (high)<br/>To CPU/higher cache"]
        LINKDOWN["MemLinkBase (low)<br/>To lower cache/memory"]
        PREFETCH["CacheListener<br/>Prefetcher interface"]
    end
    
    LINKUP -- "Requests from CPU/higher" --> CACHE
    CACHE -- "Processes events" --> COHMGR
    COHMGR -- "Checks/updates" --> ARRAY
    ARRAY -- "Uses" --> REPL
    COHMGR -- "Tracks misses" --> MSHR
    COHMGR -- "Responses/requests" --> LINKDOWN
    LINKDOWN -- "Responses from lower" --> CACHE
    CACHE -- "Responses" --> LINKUP
    COHMGR -- "Prefetch requests" --> PREFETCH
    PREFETCH -- "Generated prefetches" --> CACHE
```

The Cache Controller supports different coherence protocols through specialized coherence managers:
- `MESI_L1`: MESI protocol for L1 caches
- `MESI_Inclusive`: MESI protocol for inclusive caches
- `MESI_Private_Noninclusive`: MESI protocol for non-inclusive private caches
- `MESI_Shared_Noninclusive`: MESI protocol for non-inclusive shared caches
- `Incoherent_L1`: No coherence for L1 caches
- `Incoherent`: No coherence for lower-level caches

Sources: [src/sst/elements/memHierarchy/cacheController.cc:1-450](src/sst/elements/memHierarchy/cacheController.cc:1-450), [src/sst/elements/memHierarchy/cacheController.h:1-500](src/sst/elements/memHierarchy/cacheController.h:1-500), [src/sst/elements/memHierarchy/cacheFactory.cc:1-200](src/sst/elements/memHierarchy/cacheFactory.cc:1-200)

### Directory Controller

The Directory Controller (`DirectoryController`) manages cache coherence in distributed memory systems. It tracks which caches have copies of memory blocks and coordinates coherence actions between them.

Key responsibilities:
- Tracks ownership and sharing status of memory blocks
- Processes coherence requests from caches
- Forwards requests to memory when needed
- Sends invalidation and fetch requests to maintain coherence
- Manages MSHRs for outstanding requests

```mermaid
graph TB
    subgraph "DirectoryController"
        DIR["DirectoryController<br/>Main controller"]
        MSHR["MSHR<br/>Miss Status Holding Register"]
        ENTRIES["Directory Entries<br/>Ownership tracking"]
        CACHE["Entry Cache<br/>Recently used entries"]
    end
    
    subgraph "Interfaces"
        LINKUP["MemLinkBase (high)<br/>To caches"]
        LINKDOWN["MemLinkBase (low)<br/>To memory"]
    end
    
    LINKUP -- "Coherence requests" --> DIR
    DIR -- "Tracks outstanding" --> MSHR
    DIR -- "Looks up/updates" --> ENTRIES
    DIR -- "Caches entries" --> CACHE
    DIR -- "Memory requests" --> LINKDOWN
    LINKDOWN -- "Memory responses" --> DIR
    DIR -- "Coherence responses" --> LINKUP
```

The Directory Controller supports different coherence protocols:
- MSI: Basic coherence with Modified, Shared, and Invalid states
- MESI: Extended coherence adding an Exclusive state for optimization

Sources: [src/sst/elements/memHierarchy/directoryController.cc:1-500](src/sst/elements/memHierarchy/directoryController.cc:1-500), [src/sst/elements/memHierarchy/directoryController.h:1-100](src/sst/elements/memHierarchy/directoryController.h:1-100)

### Scratchpad

The Scratchpad component simulates a fast, software-managed local memory similar to those found in GPUs and accelerators. It provides a separate address space from main memory with explicit data movement.

Key features:
- Configurable size and line size
- Support for direct scratchpad access (read/write)
- Support for DMA-like transfers between scratchpad and main memory
- Optional backing store for memory contents

```mermaid
graph TB
    subgraph "Scratchpad"
        SCRATCH["Scratchpad<br/>Main controller"]
        BACKEND["ScratchBackendConvertor<br/>Timing model"]
        BACKING["Backing Store<br/>Memory contents"]
    end
    
    subgraph "Interfaces"
        CPU["CPU Link<br/>To processor"]
        MEM["Memory Link<br/>To main memory"]
    end
    
    CPU -- "Scratchpad requests" --> SCRATCH
    SCRATCH -- "Scratchpad access" --> BACKEND
    SCRATCH -- "Read/write data" --> BACKING
    SCRATCH -- "Memory requests" --> MEM
    MEM -- "Memory responses" --> SCRATCH
    BACKEND -- "Timing responses" --> SCRATCH
    SCRATCH -- "Scratchpad responses" --> CPU
```

The Scratchpad supports several types of operations:
- `ScratchRead`: Read from scratchpad
- `ScratchWrite`: Write to scratchpad
- `ScratchGet`: Copy from main memory to scratchpad
- `ScratchPut`: Copy from scratchpad to main memory
- `RemoteRead`: Read directly from main memory
- `RemoteWrite`: Write directly to main memory

Sources: [src/sst/elements/memHierarchy/scratchpad.cc:1-200](src/sst/elements/memHierarchy/scratchpad.cc:1-200), [src/sst/elements/memHierarchy/scratchpad.h:1-100](src/sst/elements/memHierarchy/scratchpad.h:1-100)

## Communication Infrastructure

### Memory Events

Memory events are the primary communication mechanism between components in the memory hierarchy. They represent memory operations and coherence actions.

Key event types:
- `MemEvent`: Basic memory operation (read, write, etc.)
- `MemEventBase`: Base class for all memory events
- `MemEventInit`: Initialization events for setup
- `MoveEvent`: Events for scratchpad data movement
- `MemEventCustom`: Custom commands for specialized operations

```mermaid
classDiagram
    class MemEventBase {
        +id: Event::id_type
        +cmd: Command
        +getCmd()
        +getSrc()
        +getDst()
    }
    
    class MemEvent {
        +addr: Addr
        +size: uint32_t
        +payload: vector~uint8_t~
        +getAddr()
        +getSize()
        +getPayload()
    }
    
    class MemEventInit {
        +initCmd: InitCommand
        +getInitCmd()
    }
    
    class MoveEvent {
        +srcAddr: Addr
        +dstAddr: Addr
        +size: uint32_t
    }
    
    class MemEventCustom {
        +customCmd: uint32_t
        +getCustomCmd()
    }
    
    MemEventBase <|-- MemEvent
    MemEventBase <|-- MemEventInit
    MemEventBase <|-- MoveEvent
    MemEventBase <|-- MemEventCustom
```

Sources: [src/sst/elements/memHierarchy/memEvent.h](src/sst/elements/memHierarchy/memEvent.h), [src/sst/elements/memHierarchy/memEventBase.h](src/sst/elements/memHierarchy/memEventBase.h), [src/sst/elements/memHierarchy/moveEvent.h](src/sst/elements/memHierarchy/moveEvent.h)

### Memory Links

Memory links provide the communication infrastructure between components in the memory hierarchy. They handle event routing, address translation, and network interfacing.

Key link types:
- `MemLinkBase`: Base class for all memory links
- `MemLink`: Direct component-to-component link
- `MemNIC`: Network interface for memory components
- `MemNICFour`: Network interface with separate request/response networks

```mermaid
graph TB
    subgraph "Memory Link Types"
        BASE["MemLinkBase<br/>Base class"]
        LINK["MemLink<br/>Direct link"]
        NIC["MemNIC<br/>Network interface"]
        NICFOUR["MemNICFour<br/>Split network interface"]
    end
    
    subgraph "Network Components"
        SIMPLE["SimpleNetwork<br/>Core network interface"]
        MERLIN["Merlin<br/>Network model"]
    end
    
    subgraph "Memory Components"
        CACHE["Cache"]
        MEMCTRL["MemoryController"]
        DIRCTRL["DirectoryController"]
    end
    
    BASE --> LINK
    BASE --> NIC
    BASE --> NICFOUR
    
    LINK -- "Direct connection" --> CACHE
    LINK -- "Direct connection" --> MEMCTRL
    LINK -- "Direct connection" --> DIRCTRL
    
    NIC -- "Network connection" --> SIMPLE
    NICFOUR -- "Split network connection" --> SIMPLE
    SIMPLE -- "Network model" --> MERLIN
```

Memory links support address mapping and translation through region specifications:
- `start`: Starting address of the region
- `end`: Ending address of the region
- `interleaveSize`: Size of interleaved chunks
- `interleaveStep`: Distance between interleaved chunks

Sources: [src/sst/elements/memHierarchy/memLinkBase.h:1-100](src/sst/elements/memHierarchy/memLinkBase.h:1-100), [src/sst/elements/memHierarchy/memLink.h:1-100](src/sst/elements/memHierarchy/memLink.h:1-100), [src/sst/elements/memHierarchy/memNIC.h:1-100](src/sst/elements/memHierarchy/memNIC.h:1-100), [src/sst/elements/memHierarchy/memNIC.cc:1-100](src/sst/elements/memHierarchy/memNIC.cc:1-100)

### Standard Interface

The Standard Interface (`StandardInterface`) provides a standardized API for CPU components to interact with the memory hierarchy. It translates between the standard memory interface and the internal memory events.

Key features:
- Implements the `StandardMem` interface from SST Core
- Translates between `StandardMem::Request` and `MemEvent`
- Handles address translation and request tracking
- Supports both cacheable and non-cacheable requests
- Provides MMIO (memory-mapped I/O) functionality

```mermaid
graph TB
    subgraph "StandardInterface"
        STDIF["StandardInterface<br/>Main interface"]
        CONV["MemEventConverter<br/>Event translation"]
        UNCONV["UntimedMemEventConverter<br/>Init event translation"]
    end
    
    subgraph "External Components"
        CPU["CPU Component"]
    end
    
    subgraph "Memory Hierarchy"
        LINK["MemLinkBase<br/>To memory hierarchy"]
    end
    
    CPU -- "StandardMem::Request" --> STDIF
    STDIF -- "Translates requests" --> CONV
    CONV -- "Creates MemEvents" --> STDIF
    STDIF -- "Init events" --> UNCONV
    UNCONV -- "Translates init events" --> STDIF
    STDIF -- "MemEvents" --> LINK
    LINK -- "MemEvent responses" --> STDIF
    STDIF -- "StandardMem::Request" --> CPU
```

Sources: [src/sst/elements/memHierarchy/standardInterface.h:1-100](src/sst/elements/memHierarchy/standardInterface.h:1-100), [src/sst/elements/memHierarchy/standardInterface.cc:1-200](src/sst/elements/memHierarchy/standardInterface.cc:1-200)

## Memory Backend System

The memory backend system provides different models for simulating memory timing and behavior. It separates the memory controller logic from the specific timing models.

### Backend Convertors

Backend convertors translate between memory events and backend-specific requests. They handle request queuing, timing, and response generation.

Key convertor types:
- `MemBackendConvertor`: Base class for all convertors
- `SimpleMemBackendConvertor`: For simple memory models
- `FlagMemBackendConvertor`: Adds flag support for specialized operations
- `ExtMemBackendConvertor`: For external memory simulators
- `ScratchBackendConvertor`: For scratchpad memory

```mermaid
classDiagram
    class MemBackendConvertor {
        +handleMemEvent(MemEvent*)
        +clock(Cycle_t)
        +doResponse(ReqId, uint32_t)
    }
    
    class SimpleMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class FlagMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class ExtMemBackendConvertor {
        +issue(BaseReq*)
    }
    
    class ScratchBackendConvertor {
        +handleScratchEvent(MoveEvent*)
    }
    
    MemBackendConvertor <|-- SimpleMemBackendConvertor
    MemBackendConvertor <|-- FlagMemBackendConvertor
    MemBackendConvertor <|-- ExtMemBackendConvertor
    MemBackendConvertor <|-- ScratchBackendConvertor
```

Sources: [src/sst/elements/memHierarchy/membackend/memBackendConvertor.h:1-200](src/sst/elements/memHierarchy/membackend/memBackendConvertor.h:1-200), [src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:1-200](src/sst/elements/memHierarchy/membackend/memBackendConvertor.cc:1-200), [src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h:1-100](src/sst/elements/memHierarchy/membackend/simpleMemBackendConvertor.h:1-100)

### Memory Backends

Memory backends implement specific memory timing models. They determine how long memory operations take and can model various memory technologies and configurations.

Key backend types:
- `SimpleMemory`: Basic constant-latency memory model
- `TimingDRAM`: Detailed DRAM timing model with banks, rows, and columns
- `DRAMSim`: Interface to the DRAMSim external simulator
- `Ramulator`: Interface to the Ramulator external simulator
- `VaultSim`: HMC vault simulator
- `HBMDRAMSim`: High Bandwidth Memory simulator

```mermaid
graph TB
    subgraph "Memory Backends"
        BASE["MemBackend<br/>Base class"]
        SIMPLE["SimpleMemory<br/>Constant latency"]
        TIMING["TimingDRAM<br/>Detailed timing"]
        DRAMSIM["DRAMSim<br/>External simulator"]
        RAMULATOR["Ramulator<br/>External simulator"]
        VAULTSIM["VaultSim<br/>HMC simulator"]
        HBM["HBMDRAMSim<br/>HBM simulator"]
    end
    
    subgraph "Backend Convertors"
        CONV["MemBackendConvertor"]
    end
    
    BASE --> SIMPLE
    BASE --> TIMING
    BASE --> DRAMSIM
    BASE --> RAMULATOR
    BASE --> VAULTSIM
    BASE --> HBM
    
    CONV -- "Issues requests" --> BASE
    BASE -- "Completes requests" --> CONV
```

Sources: [src/sst/elements/memHierarchy/membackend/memBackend.h:1-100](src/sst/elements/memHierarchy/membackend/memBackend.h:1-100), [src/sst/elements/memHierarchy/membackend/simpleMemBackend.h:1-100](src/sst/elements/memHierarchy/membackend/simpleMemBackend.h:1-100), [src/sst/elements/memHierarchy/Makefile.am:400-500](src/sst/elements/memHierarchy/Makefile.am:400-500)

### Backing Store

The backing store system provides actual storage for memory contents during simulation. It allows reading and writing memory values and can persist memory state between simulations.

Key backing store types:
- `BackingMMAP`: Memory-mapped file backing
- `BackingMalloc`: Malloc-based memory allocation

```mermaid
classDiagram
    class Backing {
        +set(Addr, uint8_t)
        +set(Addr, size_t, vector~uint8_t~&)
        +get(Addr)
        +get(Addr, size_t, vector~uint8_t~&)
        +printToFile(string)
    }
    
    class BackingMMAP {
        -buffer_: uint8_t*
        -size_: size_t
        -offset_: size_t
        -mmapfile_: string
    }
    
    class BackingMalloc {
        -memory_: uint8_t*
        -size_: size_t
    }
    
    Backing <|-- BackingMMAP
    Backing <|-- BackingMalloc
```

Sources: [src/sst/elements/memHierarchy/membackend/backing.h:1-200](src/sst/elements/memHierarchy/membackend/backing.h:1-200)

## Integration Example

The following diagram shows how the different components of the memory hierarchy can be connected to form a complete memory system:

```mermaid
graph TB
    subgraph "CPU Components"
        CPU1["CPU Core 1"]
        CPU2["CPU Core 2"]
    end
    
    subgraph "L1 Caches"
        L1I1["L1 I-Cache 1<br/>MESI_L1"]
        L1D1["L1 D-Cache 1<br/>MESI_L1"]
        L1I2["L1 I-Cache 2<br/>MESI_L1"]
        L1D2["L1 D-Cache 2<br/>MESI_L1"]
    end
    
    subgraph "L2 Caches"
        L2_1["L2 Cache 1<br/>MESI_Inclusive"]
        L2_2["L2 Cache 2<br/>MESI_Inclusive"]
    end
    
    subgraph "Shared L3 Cache"
        L3["L3 Cache<br/>MESI_Shared_Noninclusive"]
    end
    
    subgraph "Directory"
        DIR["Directory Controller<br/>MESI protocol"]
    end
    
    subgraph "Memory"
        MEM["Memory Controller"]
        BACKEND["TimingDRAM Backend"]
        BACKING["MMAP Backing Store"]
    end
    
    CPU1 -- "StandardInterface" --> L1I1
    CPU1 -- "StandardInterface" --> L1D1
    CPU2 -- "StandardInterface" --> L1I2
    CPU2 -- "StandardInterface" --> L1D2
    
    L1I1 -- "MemLink" --> L2_1
    L1D1 -- "MemLink" --> L2_1
    L1I2 -- "MemLink" --> L2_2
    L1D2 -- "MemLink" --> L2_2
    
    L2_1 -- "MemLink" --> L3
    L2_2 -- "MemLink" --> L3
    
    L3 -- "MemNIC" --> DIR
    DIR -- "MemLink" --> MEM
    MEM -- "MemBackendConvertor" --> BACKEND
    MEM -- "Uses" --> BACKING
```

This example shows a dual-core system with private L1 and L2 caches, a shared L3 cache, a directory controller for coherence, and a memory controller with a timing DRAM backend and MMAP backing store.

Sources: [src/sst/elements/memHierarchy/cacheFactory.cc:1-200](src/sst/elements/memHierarchy/cacheFactory.cc:1-200), [src/sst/elements/memHierarchy/memoryController.cc:1-200](src/sst/elements/memHierarchy/memoryController.cc:1-200), [src/sst/elements/memHierarchy/directoryController.cc:1-200](src/sst/elements/memHierarchy/directoryController.cc:1-200)

## Configuration Parameters

The following tables summarize the key configuration parameters for the main memory hierarchy components:

### Memory Controller Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock frequency of controller | Required |
| `backend.mem_size` | Size of physical memory with units | Required |
| `addr_range_start` | Lowest address handled by this memory | 0 |
| `addr_range_end` | Highest address handled by this memory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | 0B |
| `interleave_step` | Distance between interleaved chunks | 0B |
| `backing` | Type of backing store (none, malloc, mmap) | mmap |
| `backing_in_file` | File to pre-load memory contents from | "" |
| `backing_out_file` | File to write memory contents to | "" |
| `request_width` | Max request width to the backend in bytes | 64 |

Sources: [src/sst/elements/memHierarchy/memoryController.h:40-65](src/sst/elements/memHierarchy/memoryController.h:40-65)

### Cache Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cache_frequency` | Clock frequency of cache | Required |
| `cache_size` | Cache size with units | Required |
| `associativity` | Associativity of the cache | Required |
| `access_latency_cycles` | Latency to access the cache data array | Required |
| `L1` | Whether cache is an L1 | false |
| `cache_line_size` | Size of a cache line in bytes | 64 |
| `coherence_protocol` | Coherence protocol (MESI, MSI, NONE) | MESI |
| `cache_type` | Cache type (inclusive, noninclusive, noninclusive_with_directory) | inclusive |
| `mshr_num_entries` | Number of MSHR entries | -1 |
| `replacement_policy` | Cache replacement policy | lru |
| `prefetcher` | Prefetcher to use | none |

Sources: [src/sst/elements/memHierarchy/cacheController.h:54-117](src/sst/elements/memHierarchy/cacheController.h:54-117)

### Directory Controller Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `clock` | Clock rate of controller | 1GHz |
| `entry_cache_size` | Size of directory entry cache | 0 |
| `cache_line_size` | Size of a cache line in bytes | 64 |
| `coherence_protocol` | Coherence protocol (MESI, MSI) | MESI |
| `mshr_num_entries` | Number of MSHRs | -1 |
| `access_latency_cycles` | Latency of directory access in cycles | 0 |
| `addr_range_start` | Lowest address handled by this directory | 0 |
| `addr_range_end` | Highest address handled by this directory | uint64_t-1 |
| `interleave_size` | Size of interleaved chunks | 0B |
| `interleave_step` | Distance between interleaved chunks | 0B |

Sources: [src/sst/elements/memHierarchy/directoryController.h:50-72](src/sst/elements/memHierarchy/directoryController.h:50-72)

## Conclusion

The Memory Hierarchy Elements in SST provide a flexible and extensible framework for simulating memory systems with varying levels of detail. The components can be combined in different ways to model a wide range of memory architectures, from simple single-level caches to complex multi-level hierarchies with coherence protocols and detailed DRAM timing models.

For more detailed information about specific components, refer to the source code and the SST documentation.

---

