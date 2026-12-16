<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DRAM.h](src/DRAM.h)
- [src/Main.cpp](src/Main.cpp)
- [src/Memory.h](src/Memory.h)
- [src/SpeedyController.h](src/SpeedyController.h)

</details>



This document provides an overview of Ramulator's fundamental simulation architecture and core components. It covers the template-based design pattern, the hierarchical memory system structure, and how the main simulation components interact to model DRAM behavior.

For detailed information about specific aspects covered here, see:
- Simulation orchestration and execution modes: [Simulation Engine](#2.1)
- Deep dive into Memory-Controller-DRAM hierarchy: [Memory System Hierarchy](#2.2)
- Request queuing and processing details: [Request Management](#2.3)
- Scheduling algorithms and policies: [Scheduling and Policies](#2.4)
- Processor simulation components: [Processor Simulation](#3)
- DRAM standard implementations: [DRAM Standards](#4)

## Overall System Architecture

Ramulator's core architecture is built around a template-based design that enables simulation of different DRAM standards through a unified interface. The system is organized into three primary layers: the simulation orchestration layer, the memory system layer, and the DRAM modeling layer.

```mermaid
graph TB
    subgraph "Simulation Orchestration"
        Main["Main.cpp<br/>main()"]
        StartRun["start_run&lt;T&gt;()"]
        RunCPU["run_cputrace&lt;T&gt;()"]
        RunDRAM["run_dramtrace&lt;T&gt;()"]
        Config["Config"]
    end
    
    subgraph "Memory System Layer"
        Memory["Memory&lt;T, Controller&gt;<br/>Central Memory System"]
        Controllers["vector&lt;Controller&lt;T&gt;*&gt; ctrls"]
        MemoryBase["MemoryBase<br/>Interface"]
    end
    
    subgraph "DRAM Modeling Layer"
        DRAM["DRAM&lt;T&gt;<br/>Physical Hierarchy"]
        Specs["T* spec<br/>(DDR3, DDR4, HBM, etc.)"]
        Commands["Command Processing"]
        Timing["Timing Models"]
    end
    
    subgraph "External Interfaces"
        Processor["Processor<br/>CPU Simulation"]
        Gem5["gem5 Integration"]
        Traces["Trace Files"]
    end
    
    Main --> Config
    Main --> StartRun
    StartRun --> RunCPU
    StartRun --> RunDRAM
    StartRun --> Memory
    
    Memory --> Controllers
    Memory --> MemoryBase
    Controllers --> DRAM
    DRAM --> Specs
    DRAM --> Commands
    DRAM --> Timing
    
    RunCPU --> Processor
    Processor --> Memory
    Gem5 --> Memory
    RunDRAM --> Traces
    Traces --> Memory
```

Sources: [src/Main.cpp:37-176](), [src/Memory.h:46-47](), [src/DRAM.h:19-21]()

## Template-Based Design Pattern

The core of Ramulator's architecture relies on C++ templates to provide a unified interface for different DRAM standards while maintaining type safety and performance. The template parameter `T` represents a specific DRAM standard specification.

```mermaid
graph TB
    subgraph "Template Hierarchy"
        MemoryTemplate["Memory&lt;T, Controller&gt;"]
        ControllerTemplate["Controller&lt;T&gt;"]
        DRAMTemplate["DRAM&lt;T&gt;"]
    end
    
    subgraph "DRAM Standard Specifications"
        DDR3Spec["DDR3"]
        DDR4Spec["DDR4"]
        HBMSpec["HBM"]
        LPDDRSpec["LPDDR3/4"]
        SALPSpec["SALP"]
        OtherSpecs["STTMRAM, PCM, etc."]
    end
    
    subgraph "Template Instantiation"
        MainInstantiation["start_run&lt;T&gt;(configs, spec, files)"]
        ConcreteMemory["Memory&lt;DDR4, Controller&gt;"]
        ConcreteController["Controller&lt;DDR4&gt;"]
        ConcreteDRAM["DRAM&lt;DDR4&gt;"]
    end
    
    MemoryTemplate --> ControllerTemplate
    ControllerTemplate --> DRAMTemplate
    
    DDR3Spec --> MainInstantiation
    DDR4Spec --> MainInstantiation
    HBMSpec --> MainInstantiation
    LPDDRSpec --> MainInstantiation
    SALPSpec --> MainInstantiation
    OtherSpecs --> MainInstantiation
    
    MainInstantiation --> ConcreteMemory
    ConcreteMemory --> ConcreteController
    ConcreteController --> ConcreteDRAM
```

Sources: [src/Main.cpp:153-176](), [src/Main.cpp:224-272](), [src/Memory.h:46-47](), [src/DRAM.h:19-21]()

## Core Component Interaction

The three main components work together to simulate memory behavior: `Memory<T, Controller>` manages address translation and request distribution, `Controller<T>` handles request scheduling and queuing, and `DRAM<T>` models the physical memory hierarchy and timing constraints.

```mermaid
graph TB
    subgraph "Memory&lt;T, Controller&gt; Responsibilities"
        MemSend["send(Request req)"]
        AddrMapping["Address Mapping<br/>addr_vec translation"]
        ChanDistrib["Channel Distribution"]
        PageAlloc["page_allocator()"]
        MemTick["tick()"]
    end
    
    subgraph "Controller&lt;T&gt; Responsibilities"
        CtrlEnqueue["enqueue(Request& req)"]
        Queues["readq, writeq, otherq, actq"]
        Scheduling["Request Scheduling"]
        CmdIssue["Command Issuance"]
        CtrlTick["tick()"]
    end
    
    subgraph "DRAM&lt;T&gt; Responsibilities"
        PhysHier["Physical Hierarchy<br/>Channel→Rank→Bank→Row"]
        StateTrack["State Tracking"]
        TimingCheck["check(cmd, addr, clk)"]
        Update["update(cmd, addr, clk)"]
        NextTime["get_next(cmd, addr)"]
    end
    
    MemSend --> AddrMapping
    AddrMapping --> ChanDistrib
    ChanDistrib --> CtrlEnqueue
    
    CtrlEnqueue --> Queues
    Queues --> Scheduling
    Scheduling --> CmdIssue
    CmdIssue --> TimingCheck
    TimingCheck --> Update
    Update --> StateTrack
    
    MemTick --> CtrlTick
    CtrlTick --> NextTime
    NextTime --> PhysHier
    
    PageAlloc --> AddrMapping
```

Sources: [src/Memory.h:306-350](), [src/Controller.h](), [src/DRAM.h:57-72]()

## Simulation Execution Flow

The simulation follows a cycle-accurate approach where each component is advanced by one clock cycle during each iteration. The main simulation loop coordinates between CPU simulation (if enabled) and memory system simulation.

```mermaid
graph TD
    subgraph "Simulation Initialization"
        ConfigParse["Config configs(argv[1])"]
        StandardSelect["DRAM Standard Selection"]
        SpecCreate["T* spec = new T(org, speed)"]
        CtrlCreate["vector&lt;Controller&lt;T&gt;*&gt; ctrls"]
        MemCreate["Memory&lt;T, Controller&gt; memory"]
    end
    
    subgraph "Simulation Loop"
        CPUTick["proc.tick()<br/>(if CPU mode)"]
        MemTick["memory.tick()"]
        StatsTick["Stats::curTick++"]
        ExitCheck["Exit Condition Check"]
    end
    
    subgraph "Request Processing Per Tick"
        ReqSend["memory.send(req)"]
        AddrTranslate["Address Translation"]
        CtrlEnqueue["ctrl->enqueue(req)"]
        CtrlSched["Controller Scheduling"]
        DRAMUpdate["DRAM State Update"]
    end
    
    subgraph "Completion"
        MemFinish["memory.finish()"]
        StatsOutput["Stats::statlist.printall()"]
    end
    
    ConfigParse --> StandardSelect
    StandardSelect --> SpecCreate
    SpecCreate --> CtrlCreate
    CtrlCreate --> MemCreate
    
    MemCreate --> CPUTick
    CPUTick --> MemTick
    MemTick --> StatsTick
    StatsTick --> ExitCheck
    ExitCheck --> CPUTick
    
    CPUTick --> ReqSend
    ReqSend --> AddrTranslate
    AddrTranslate --> CtrlEnqueue
    CtrlEnqueue --> CtrlSched
    CtrlSched --> DRAMUpdate
    
    ExitCheck --> MemFinish
    MemFinish --> StatsOutput
```

Sources: [src/Main.cpp:83-151](), [src/Main.cpp:153-176](), [src/Memory.h:281-304]()

## Address Translation and Request Path

Ramulator implements flexible address mapping schemes to distribute requests across the memory hierarchy. The address translation process converts linear addresses into hierarchical address vectors that specify the exact DRAM components (channel, rank, bank, row, column) for each request.

```mermaid
graph LR
    subgraph "Request Generation"
        LinearAddr["Linear Address<br/>req.addr"]
        ReqType["Request::Type<br/>(READ/WRITE/REFRESH)"]
        CoreID["req.coreid"]
    end
    
    subgraph "Address Translation"
        TxBitsClear["clear_lower_bits(addr, tx_bits)"]
        PageTranslate["page_allocator(addr, coreid)"]
        AddrMapping["Address Mapping<br/>ChRaBaRoCo vs RoBaRaCoCh"]
        AddrVec["req.addr_vec<br/>[Channel][Rank][Bank][Row][Column]"]
    end
    
    subgraph "Request Distribution"
        ChanSelect["ctrls[req.addr_vec[0]]"]
        CtrlEnqueue["controller->enqueue(req)"]
        QueueSelect["readq vs writeq vs otherq"]
    end
    
    subgraph "Command Generation"
        CmdDecode["channel->decode(cmd, addr_vec)"]
        TimingCheck["channel->check(cmd, addr_vec, clk)"]
        CmdIssue["channel->update(cmd, addr_vec, clk)"]
    end
    
    LinearAddr --> TxBitsClear
    TxBitsClear --> PageTranslate
    PageTranslate --> AddrMapping
    AddrMapping --> AddrVec
    
    AddrVec --> ChanSelect
    ChanSelect --> CtrlEnqueue
    CtrlEnqueue --> QueueSelect
    
    QueueSelect --> CmdDecode
    CmdDecode --> TimingCheck
    TimingCheck --> CmdIssue
    
    ReqType --> QueueSelect
    CoreID --> PageTranslate
```

Sources: [src/Memory.h:306-350](), [src/Memory.h:318-333](), [src/Memory.h:523-574]()

The core architecture provides a flexible, extensible foundation that supports multiple DRAM standards, simulation modes, and integration scenarios while maintaining high simulation performance through its template-based design and efficient request processing pipeline.

---

