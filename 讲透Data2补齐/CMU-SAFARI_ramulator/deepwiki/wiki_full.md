# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gem5-0e86fac7254c-ramulator.patch](gem5-0e86fac7254c-ramulator.patch)

</details>



This document provides a high-level introduction to Ramulator, a fast and cycle-accurate DRAM simulator developed at Carnegie Mellon University. It covers Ramulator's purpose, core architecture, simulation modes, and integration capabilities. For detailed information about specific DRAM standards implementations, see [DRAM Standards](#4). For gem5 integration specifics, see [gem5 Integration](#5.1). For configuration details, see [Configuration and Setup](#6).

## Purpose and Scope

Ramulator is a comprehensive DRAM simulation framework that enables accurate modeling of memory system behavior across a wide range of DRAM standards and usage scenarios. The simulator supports both standalone operation and integration with full-system simulators like gem5, making it suitable for computer architecture research, memory system optimization, and performance analysis.

**Key capabilities:**
- Cycle-accurate DRAM timing simulation
- Support for commercial and research DRAM standards
- Multiple simulation modes (trace-driven and full-system)
- Extensible architecture for new DRAM technologies
- Integration with external simulators

Sources: [README.md:3-41]()

## High-Level Architecture

Ramulator follows a modular, template-based architecture that separates concerns between memory system management, DRAM device modeling, and external integration. The core simulation engine orchestrates interactions between these components through well-defined interfaces.

### Overall System Architecture

```mermaid
graph TB
    subgraph "Simulation Engine"
        Main["main()<br/>src/Main.cpp"]
        Config["Config<br/>src/Config.h"]
        Stats["Statistics<br/>src/Statistics.h"]
    end
    
    subgraph "Memory System Core"
        MemoryT["Memory&lt;T, Controller&gt;<br/>src/Memory.h"]
        ControllerT["Controller&lt;T&gt;<br/>src/Controller.h"]
        DRAMT["DRAM&lt;T&gt;<br/>Template Base"]
        SchedulerT["Scheduler&lt;T&gt;<br/>src/Scheduler.h"]
    end
    
    subgraph "Processor Simulation"
        Processor["Processor<br/>src/Processor.h"]
        Core["Core<br/>src/Core.h"]
        Cache["Cache<br/>src/Cache.h"]
    end
    
    subgraph "DRAM Standard Implementations"
        DDR3["DDR3<br/>src/DDR3.h"]
        DDR4["DDR4<br/>src/DDR4.h"]
        HBM["HBM<br/>src/HBM.h"]
        LPDDR3["LPDDR3<br/>src/LPDDR3.h"]
    end
    
    subgraph "External Integration"
        Gem5Wrapper["Gem5Wrapper<br/>src/Gem5Wrapper.h"]
        MemoryFactory["MemoryFactory<br/>src/MemoryFactory.h"]
    end
    
    Main --> Config
    Main --> MemoryT
    Main --> Processor
    
    MemoryT --> ControllerT
    ControllerT --> DRAMT
    ControllerT --> SchedulerT
    
    Processor --> Core
    Processor --> Cache
    
    MemoryFactory --> DDR3
    MemoryFactory --> DDR4
    MemoryFactory --> HBM
    MemoryFactory --> LPDDR3
    
    Gem5Wrapper --> MemoryT
    Config --> MemoryT
    
    MemoryT --> Stats
    Processor --> Stats
```

Sources: [README.md:5-17](), [gem5-0e86fac7254c-ramulator.patch:142-175]()

## Simulation Modes

Ramulator supports three distinct simulation modes, each targeting different use cases and levels of system modeling detail.

### Mode Comparison

| Mode | Description | Input Format | Use Case |
|------|-------------|--------------|----------|
| **Memory Trace Driven** | DRAM subsystem only | Memory addresses with R/W | Memory system analysis |
| **CPU Trace Driven** | Simplified CPU + DRAM | CPU instructions + memory accesses | Processor-memory interaction |
| **gem5 Driven** | Full system integration | gem5 simulator requests | Complete system simulation |

### Memory Trace Driven Mode

Directly processes memory trace files containing hexadecimal addresses followed by read ('R') or write ('W') operations. This mode focuses exclusively on DRAM subsystem behavior without CPU modeling overhead.

**Example trace format:**
```
0x12345680 R
0x4cbd56c0 W
```

**Command line usage:**
```bash
./ramulator configs/DDR3-config.cfg --mode=dram dram.trace
```

### CPU Trace Driven Mode

Models a simplified CPU core that generates memory requests based on instruction traces. Each trace line specifies CPU instructions before memory operations and can include writeback addresses for cache evictions.

**Trace formats:**
- Two tokens: `<num-cpuinst> <addr-read>`
- Three tokens: `<num-cpuinst> <addr-read> <addr-writeback>`

**Command line usage:**
```bash
./ramulator configs/DDR3-config.cfg --mode=cpu cpu.trace
```

### gem5 Integration Mode

Operates as a memory controller within the gem5 full-system simulator, receiving memory requests through the gem5 interface and providing detailed DRAM timing simulation.

**Integration components:**
- `Ramulator` class in [src/mem/ramulator.cc]()
- `Gem5Wrapper` interface in [src/Gem5Wrapper.h]()
- Configuration through gem5 command line parameters

Sources: [README.md:43-83](), [gem5-0e86fac7254c-ramulator.patch:176-193]()

## Core Component Architecture

The simulation engine is built around template-based components that provide flexibility in DRAM standard implementation while maintaining type safety and performance.

### Memory System Hierarchy

```mermaid
graph TD
    subgraph "Memory&lt;T, Controller&gt; Template"
        MemCore["Memory::tick()<br/>Memory::send()"]
        AddrMapping["Memory::addr_mapper"]
        ChannelMgmt["Memory::channels[]"]
    end
    
    subgraph "Controller&lt;T&gt; Per Channel"
        CtrlCore["Controller::tick()<br/>Controller::receive()"]
        ReqQueues["readq, writeq, actq<br/>std::list&lt;Request&gt;"]
        RowMgmt["rowtable<br/>RowTable&lt;T&gt;"]
        RefreshMgmt["refresh<br/>Refresh&lt;T&gt;"]
    end
    
    subgraph "Scheduler&lt;T&gt; Policy"
        SchedulerCore["Scheduler::get_head()"]
        Policies["FR_FCFS, FCFS<br/>Priority Logic"]
    end
    
    subgraph "DRAM&lt;T&gt; Device Model"
        DRAMCore["DRAM::update()<br/>DRAM::check()"]
        States["State Machine<br/>Bank States"]
        Timing["Timing Model<br/>Prerequisites"]
        Commands["Command Types<br/>ACT, RD, WR, PRE"]
    end
    
    MemCore --> ChannelMgmt
    ChannelMgmt --> CtrlCore
    CtrlCore --> ReqQueues
    CtrlCore --> RowMgmt
    CtrlCore --> RefreshMgmt
    CtrlCore --> SchedulerCore
    SchedulerCore --> Policies
    CtrlCore --> DRAMCore
    DRAMCore --> States
    DRAMCore --> Timing
    DRAMCore --> Commands
```

### Key Template Classes

- **`Memory<T, Controller>`**: Central orchestrator managing address mapping and channel distribution
- **`Controller<T>`**: Per-channel request management, scheduling, and DRAM command issuance  
- **`DRAM<T>`**: Physical device model with timing constraints and state tracking
- **`Scheduler<T>`**: Request prioritization policies (FR-FCFS, FCFS, etc.)

### Request Processing Flow

1. **Request Reception**: `Memory::send()` receives requests from processor or external interface
2. **Address Translation**: Address mapper converts physical addresses to DRAM coordinates  
3. **Channel Routing**: Requests distributed to appropriate `Controller<T>` instances
4. **Queue Management**: Controllers maintain separate queues for reads, writes, and activations
5. **Scheduling**: `Scheduler<T>` selects highest priority requests based on policy
6. **Command Issuance**: Controllers issue DRAM commands when timing constraints satisfied
7. **State Updates**: `DRAM<T>` updates internal state and schedules future events

Sources: [gem5-0e86fac7254c-ramulator.patch:142-175](), [README.md:130-148]()

## DRAM Standards Support

Ramulator implements a comprehensive set of DRAM standards through the template-based architecture, enabling accurate modeling of different memory technologies.

### Supported Standards

| Standard | Implementation | Key Features |
|----------|----------------|--------------|
| **DDR3** | `src/DDR3.h` | Traditional desktop/server DRAM |
| **DDR4** | `src/DDR4.h` | Improved timing and power efficiency |
| **LPDDR3** | `src/LPDDR3.h` | Low power for mobile devices |
| **LPDDR4** | `src/LPDDR4.h` | Enhanced mobile memory |
| **HBM** | `src/HBM.h` | High bandwidth memory |
| **GDDR5** | `src/GDDR5.h` | Graphics memory |
| **SALP** | `src/SALP.h` | Subarray-level parallelism research |

### Standard Implementation Structure

Each DRAM standard implements the template interface with specific:
- **Organization parameters**: Geometry, density, interface width
- **Speed parameters**: Clock frequency, timing constraints  
- **Command definitions**: Available operations and prerequisites
- **State machine**: Bank and device state transitions

The `MemoryFactory` class instantiates appropriate DRAM models based on configuration files, providing a unified interface for standard selection.

Sources: [README.md:8-17](), [gem5-0e86fac7254c-ramulator.patch:142-175]()

## Integration and Extensibility

Ramulator's modular design enables integration with external simulators and extension with new DRAM technologies. The template-based architecture separates timing models from physical implementation details.

### gem5 Integration Architecture

The gem5 integration provides seamless memory system replacement within full-system simulations:

- **`src/mem/ramulator.cc`**: gem5 memory controller interface
- **`src/mem/Ramulator.py`**: gem5 SimObject definition  
- **`Gem5Wrapper`**: Bridges gem5 packet interface to Ramulator requests
- **Configuration integration**: Uses standard Ramulator config files within gem5

### Extension Points

- **New DRAM standards**: Implement `DRAM<T>` template interface
- **Scheduling policies**: Extend `Scheduler<T>` with custom algorithms  
- **Power models**: Integration with VAMPIRE and DRAMPower backends
- **Address mapping**: Configurable mapping schemes in `Memory<T>`

Sources: [gem5-0e86fac7254c-ramulator.patch:176-535](), [README.md:75-83](), [README.md:198-209]()

---

# Page: Core Architecture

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

# Page: Simulation Engine

# Simulation Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Main.cpp](src/Main.cpp)

</details>



This document covers Ramulator's central simulation engine, which orchestrates the execution of memory simulations across different modes and DRAM standards. The simulation engine is responsible for initialization, execution control, and coordination between processor simulation and memory system components.

For information about the memory system components being orchestrated, see [Memory System Hierarchy](#2.2). For details about processor simulation integration, see [Processor and Cache Architecture](#3.1). For configuration system details, see [Configuration System](#6.1).

## Purpose and Architecture

The simulation engine serves as the central orchestrator for Ramulator simulations, implemented primarily in the `main()` function and supporting template functions. It handles command-line argument parsing, configuration loading, DRAM standard instantiation, and execution of the main simulation loops for different trace types.

### Simulation Engine Overview

```mermaid
graph TB
    subgraph "Entry Point"
        MainFunc["main()"]
        ArgParse["Argument Parsing"]
        ConfigLoad["Config Loading"]
    end
    
    subgraph "DRAM Standard Selection"
        StandardCheck["Standard Validation"]
        DDR3Create["DDR3 Instantiation"]
        DDR4Create["DDR4 Instantiation"] 
        HBMCreate["HBM Instantiation"]
        OtherCreate["Other Standards"]
    end
    
    subgraph "Simulation Execution"
        StartRun["start_run<T>()"]
        MemoryInit["Memory<T,Controller> Init"]
        CPUTrace["run_cputrace<T>()"]
        DRAMTrace["run_dramtrace<T>()"]
    end
    
    subgraph "Statistics & Output"
        StatsCollection["Stats Collection"]
        WarmupHandling["Warmup Management"]
        OutputGeneration["Statistics Output"]
    end
    
    MainFunc --> ArgParse
    ArgParse --> ConfigLoad
    ConfigLoad --> StandardCheck
    
    StandardCheck --> DDR3Create
    StandardCheck --> DDR4Create
    StandardCheck --> HBMCreate
    StandardCheck --> OtherCreate
    
    DDR3Create --> StartRun
    DDR4Create --> StartRun
    HBMCreate --> StartRun
    OtherCreate --> StartRun
    
    StartRun --> MemoryInit
    MemoryInit --> CPUTrace
    MemoryInit --> DRAMTrace
    
    CPUTrace --> StatsCollection
    DRAMTrace --> StatsCollection
    StatsCollection --> WarmupHandling
    WarmupHandling --> OutputGeneration
```

**Sources:** [src/Main.cpp:178-277]()

## Simulation Modes

Ramulator supports two primary simulation modes, each with distinct execution characteristics and use cases.

### CPU Trace Mode

CPU trace mode simulates both processor and memory subsystems, supporting multi-core configurations with cache hierarchies. This mode includes warmup periods and detailed processor-memory interaction modeling.

```mermaid
graph TB
    subgraph "CPU Trace Execution Flow"
        CPUTraceStart["run_cputrace<T>()"]
        ProcInit["Processor Initialization"]
        WarmupLoop["Warmup Loop"]
        WarmupCheck["Warmup Complete Check"]
        MainSimLoop["Main Simulation Loop"]
        TickSync["CPU/Memory Tick Synchronization"]
    end
    
    subgraph "Processor Components"
        ProcObj["Processor Object"]
        CoreArray["proc.cores[]"]
        MemSend["Memory Send Callback"]
        TraceFiles["Trace File Processing"]
    end
    
    subgraph "Synchronization Logic"
        CPUTick["cpu_tick Cycles"]
        MemTick["mem_tick Cycles"] 
        TickMult["tick_mult = cpu_tick * mem_tick"]
        ProcTickCall["proc.tick()"]
        MemTickCall["memory.tick()"]
    end
    
    CPUTraceStart --> ProcInit
    ProcInit --> ProcObj
    ProcObj --> CoreArray
    ProcObj --> MemSend
    ProcObj --> TraceFiles
    
    ProcInit --> WarmupLoop
    WarmupLoop --> WarmupCheck
    WarmupCheck --> MainSimLoop
    
    MainSimLoop --> TickSync
    TickSync --> CPUTick
    TickSync --> MemTick
    TickSync --> TickMult
    TickSync --> ProcTickCall
    TickSync --> MemTickCall
```

**Sources:** [src/Main.cpp:82-151]()

### DRAM Trace Mode

DRAM trace mode focuses exclusively on memory system simulation, processing pre-generated memory access traces without processor simulation overhead.

```mermaid
graph TB
    subgraph "DRAM Trace Execution"
        DRAMTraceStart["run_dramtrace<T>()"]
        TraceInit["Trace Object Initialization"]
        RequestLoop["Request Processing Loop"]
        TraceRead["trace.get_dramtrace_request()"]
        MemSend["memory.send(req)"]
        MemTick["memory.tick()"]
    end
    
    subgraph "Request Management"
        ReqObj["Request Object"]
        AddrType["addr, type Variables"]
        StallLogic["Stall Handling"]
        ReadComplete["read_complete Callback"]
        LatencyMap["latencies Map"]
    end
    
    subgraph "Loop Control"
        EndFlag["end Flag"]
        StallFlag["stall Flag"]
        PendingReqs["memory.pending_requests()"]
        WriteQDrain["Write Queue Draining"]
    end
    
    DRAMTraceStart --> TraceInit
    TraceInit --> RequestLoop
    RequestLoop --> TraceRead
    TraceRead --> ReqObj
    ReqObj --> AddrType
    ReqObj --> ReadComplete
    ReadComplete --> LatencyMap
    
    TraceRead --> MemSend
    MemSend --> StallLogic
    StallLogic --> MemTick
    
    RequestLoop --> EndFlag
    RequestLoop --> StallFlag
    RequestLoop --> PendingReqs
    EndFlag --> WriteQDrain
```

**Sources:** [src/Main.cpp:37-80]()

## DRAM Standard Instantiation

The simulation engine uses a template-based pattern to instantiate different DRAM standards based on configuration parameters. Each standard is created with specific organization and speed parameters before being passed to the simulation execution functions.

### Standard Selection and Instantiation

| Standard | Class | Configuration Parameters | Line Reference |
|----------|-------|--------------------------|----------------|
| DDR3 | `DDR3` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:224-226]() |
| DDR4 | `DDR4` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:227-229]() |
| SALP-MASA | `SALP` | `configs["org"]`, `configs["speed"]`, `"SALP-MASA"`, `configs.get_subarrays()` | [src/Main.cpp:230-232]() |
| LPDDR3 | `LPDDR3` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:233-235]() |
| LPDDR4 | `LPDDR4` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:236-239]() |
| HBM | `HBM` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:243-245]() |
| STTMRAM | `STTMRAM` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:255-257]() |
| PCM | `PCM` | `configs["org"]`, `configs["speed"]` | [src/Main.cpp:258-260]() |

**Sources:** [src/Main.cpp:224-272]()

## Memory System Initialization

The `start_run()` template function handles the initialization of controllers and memory hierarchy for any DRAM standard. This function creates the necessary `Controller<T>` and `DRAM<T>` objects and assembles them into a `Memory<T, Controller>` system.

```mermaid
graph TB
    subgraph "start_run Template Function"
        StartRunEntry["start_run<T>(configs, spec, files)"]
        ChannelRankSetup["Channel/Rank Configuration"]
        ControllerLoop["Controller Creation Loop"]
        MemoryConstruct["Memory<T,Controller> Construction"]
        TraceTypeCheck["Trace Type Validation"]
    end
    
    subgraph "Controller Creation"
        ChannelVar["int C = configs.get_channels()"]
        RankVar["int R = configs.get_ranks()"]
        SpecConfig["spec->set_channel_number(C)"]
        DRAMCreate["new DRAM<T>(spec, T::Level::Channel)"]
        CtrlCreate["new Controller<T>(configs, channel)"]
        CtrlVector["std::vector<Controller<T>*> ctrls"]
    end
    
    subgraph "Execution Dispatch"
        CPUCheck["configs[trace_type] == CPU"]
        DRAMCheck["configs[trace_type] == DRAM"]
        CPUDispatch["run_cputrace(configs, memory, files)"]
        DRAMDispatch["run_dramtrace(configs, memory, files[0])"]
    end
    
    StartRunEntry --> ChannelRankSetup
    ChannelRankSetup --> ChannelVar
    ChannelRankSetup --> RankVar
    ChannelRankSetup --> SpecConfig
    
    ChannelRankSetup --> ControllerLoop
    ControllerLoop --> DRAMCreate
    DRAMCreate --> CtrlCreate
    CtrlCreate --> CtrlVector
    
    CtrlVector --> MemoryConstruct
    MemoryConstruct --> TraceTypeCheck
    TraceTypeCheck --> CPUCheck
    TraceTypeCheck --> DRAMCheck
    CPUCheck --> CPUDispatch
    DRAMCheck --> DRAMDispatch
```

**Sources:** [src/Main.cpp:153-176]()

## Statistics and Warmup Management

The simulation engine provides comprehensive statistics collection and warmup period management, essential for accurate performance measurement in memory system simulations.

### Warmup Handling in CPU Mode

```mermaid
graph TB
    subgraph "Warmup Phase Management"
        WarmupStart["Warmup Loop Start"]
        InstCheck["Instruction Count Check"]
        WarmupComplete["warmup_complete = true"]
        StatsReset["Stats::reset_stats()"]
        ProcReset["proc.reset_stats()"]
    end
    
    subgraph "Warmup Loop Logic"
        WarmupLoop["for(long i = 0; is_warming_up; i++)"]
        ProcTick["proc.tick()"]
        StatsTick["Stats::curTick++"]
        CoreLoop["for(int c = 0; c < proc.cores.size(); c++)"]
        InstCountCheck["proc.cores[c]->get_insts() < warmup_insts"]
        LimitCheck["proc.has_reached_limit()"]
    end
    
    subgraph "Statistics Management"
        GlobalTick["Stats::curTick Global Counter"]
        StatsFinish["memory.finish()"]
        StatsPrint["Stats::statlist.printall()"]
        StatsOutput["Statistics File Output"]
    end
    
    WarmupStart --> WarmupLoop
    WarmupLoop --> ProcTick
    ProcTick --> StatsTick
    StatsTick --> CoreLoop
    CoreLoop --> InstCountCheck
    InstCountCheck --> LimitCheck
    
    LimitCheck --> WarmupComplete
    WarmupComplete --> StatsReset
    StatsReset --> ProcReset
    
    ProcReset --> GlobalTick
    GlobalTick --> StatsFinish
    StatsFinish --> StatsPrint
    StatsPrint --> StatsOutput
```

**Sources:** [src/Main.cpp:90-118](), [src/Main.cpp:147-150]()

## Command Line Interface

The simulation engine accepts several command-line parameters for configuration and trace specification:

| Parameter | Purpose | Example |
|-----------|---------|---------|
| `<configs-file>` | Configuration file path | `ramulator-configs.cfg` |
| `--mode=cpu,dram` | Simulation mode selection | `--mode=cpu` |
| `--stats <filename>` | Statistics output file | `--stats results.stats` |
| `--mapping <mapping>` | Memory mapping configuration | `--mapping defaultmapping` |
| `<trace-files>` | Input trace file(s) | `cpu.trace` |

**Sources:** [src/Main.cpp:180-222]()

---

# Page: Memory System Hierarchy

# Memory System Hierarchy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/DRAM.h](src/DRAM.h)
- [src/Memory.h](src/Memory.h)
- [src/SpeedyController.h](src/SpeedyController.h)

</details>



## Purpose and Scope

This document explains Ramulator's memory system hierarchy, which forms the core architectural foundation for DRAM simulation. The hierarchy consists of template-based components that model both the logical memory system organization and the physical DRAM device structure. This covers the `Memory<T, Controller>` template system, the `DRAM<T>` hierarchy tree, and their integration patterns.

For details about request processing within this hierarchy, see [Request Management](#2.3). For information about specific DRAM standard implementations, see [DRAM Standards](#4). For controller scheduling algorithms, see [Scheduling and Policies](#2.4).

## Core Template Architecture

Ramulator's memory system is built around a template-based architecture that provides flexibility for different DRAM standards and controller implementations. The system uses three primary template classes that work together:

```mermaid
graph TD
    subgraph "Template Architecture"
        MemoryBase["MemoryBase<br/>Abstract Interface"]
        Memory["Memory&lt;T, Controller&gt;<br/>Central Memory System"]
        Controller["Controller&lt;T&gt;<br/>Per-Channel Management"]
        DRAM["DRAM&lt;T&gt;<br/>Physical Hierarchy"]
        SpeedyController["SpeedyController&lt;T&gt;<br/>Alternative Controller"]
    end
    
    subgraph "Template Parameters"
        T["T: DRAM Standard<br/>(DDR3, DDR4, HBM, etc.)"]
        ControllerTemplate["Controller Template<br/>(Controller, SpeedyController)"]
    end
    
    MemoryBase --> Memory
    Memory --> Controller
    Memory --> SpeedyController
    Controller --> DRAM
    SpeedyController --> DRAM
    
    T --> Memory
    T --> Controller
    T --> DRAM
    T --> SpeedyController
    
    ControllerTemplate --> Memory
```

The `Memory<T, Controller>` class serves as the central orchestrator, where `T` represents the DRAM standard specification (e.g., DDR4, HBM) and `Controller` is the controller template (defaulting to `Controller<T>`). This design allows the same memory system to work with different DRAM technologies and controller implementations.

**Sources:** [src/Memory.h:46-47](), [src/Memory.h:31-44](), [src/DRAM.h:19-21](), [src/SpeedyController.h:22-26]()

## Physical DRAM Hierarchy

The `DRAM<T>` class implements a recursive tree structure that mirrors the physical organization of DRAM devices. Each node in the tree represents a level in the DRAM hierarchy, from channels down to individual banks.

```mermaid
graph TD
    subgraph "DRAM Tree Structure"
        Channel["DRAM&lt;T&gt; Channel<br/>level=Channel<br/>id=0"]
        Rank1["DRAM&lt;T&gt; Rank<br/>level=Rank<br/>id=0"]
        Rank2["DRAM&lt;T&gt; Rank<br/>level=Rank<br/>id=1"]
        Bank1["DRAM&lt;T&gt; Bank<br/>level=Bank<br/>id=0"]
        Bank2["DRAM&lt;T&gt; Bank<br/>level=Bank<br/>id=1"]
        BankN["DRAM&lt;T&gt; Bank<br/>level=Bank<br/>id=N"]
        
        RowStates["Row States<br/>map&lt;int, State&gt;<br/>row_state"]
    end
    
    Channel --> Rank1
    Channel --> Rank2
    Rank1 --> Bank1
    Rank1 --> Bank2
    Rank1 --> BankN
    
    Bank1 --> RowStates
    Bank2 --> RowStates
    BankN --> RowStates
    
    subgraph "Node Properties"
        Level["typename T::Level level"]
        ID["int id"]
        Size["long size"]
        Parent["DRAM* parent"]
        Children["vector&lt;DRAM*&gt; children"]
        State["typename T::State state"]
    end
```

Each `DRAM<T>` node contains:
- **Level identification**: Specifies which level of the hierarchy this node represents
- **Hierarchical relationships**: Parent and children pointers for tree navigation
- **State management**: Current state and row state tracking for banks
- **Timing constraints**: Command timing and prerequisite tables

The tree construction stops at the Row level, as individual rows are too numerous to instantiate as separate objects. Instead, banks track row states using the `row_state` map.

**Sources:** [src/DRAM.h:38-51](), [src/DRAM.h:188-227](), [src/DRAM.h:212-214]()

## Memory System Organization

The `Memory<T, Controller>` class coordinates multiple controller instances, each managing a separate channel. The system provides address mapping, request distribution, and統計收集.

```mermaid
graph TB
    subgraph "Memory System Organization"
        MemoryCore["Memory&lt;T, Controller&gt;<br/>Central Orchestrator"]
        
        subgraph "Controllers (Per Channel)"
            Ctrl0["Controller&lt;T&gt;<br/>Channel 0<br/>ctrls[0]"]
            Ctrl1["Controller&lt;T&gt;<br/>Channel 1<br/>ctrls[1]"]
            CtrlN["Controller&lt;T&gt;<br/>Channel N<br/>ctrls[N]"]
        end
        
        subgraph "DRAM Channels"
            DRAM0["DRAM&lt;T&gt;<br/>Channel 0<br/>channel"]
            DRAM1["DRAM&lt;T&gt;<br/>Channel 1<br/>channel"]
            DRAMN["DRAM&lt;T&gt;<br/>Channel N<br/>channel"]
        end
        
        subgraph "Address Management"
            AddrBits["vector&lt;int&gt; addr_bits<br/>Bit allocation per level"]
            Mapping["Address Mapping<br/>Type: ChRaBaRoCo/RoBaRaCoCh"]
            Translation["Page Translation<br/>None/Random"]
        end
        
        subgraph "Statistics"
            Stats["Statistics Collection<br/>Bandwidth, Latency, etc."]
        end
    end
    
    MemoryCore --> Ctrl0
    MemoryCore --> Ctrl1
    MemoryCore --> CtrlN
    
    Ctrl0 --> DRAM0
    Ctrl1 --> DRAM1
    CtrlN --> DRAMN
    
    MemoryCore --> AddrBits
    MemoryCore --> Mapping
    MemoryCore --> Translation
    MemoryCore --> Stats
```

The `Memory` class maintains a vector of controllers (`ctrls`) and handles:
- **Request routing**: Distributing requests to appropriate channels based on address mapping
- **Address translation**: Converting physical addresses to DRAM address vectors
- **Statistics aggregation**: Collecting performance metrics across all channels

**Sources:** [src/Memory.h:98-99](), [src/Memory.h:100-105](), [src/Memory.h:306-350]()

## Address Mapping and Translation

Ramulator supports multiple address mapping schemes that determine how physical addresses map to DRAM hierarchy levels. The system provides built-in mapping types and supports custom mapping files.

### Built-in Mapping Schemes

The `Memory::Type` enumeration defines standard mapping patterns:

| Mapping Type | Description | Address Bit Order |
|--------------|-------------|-------------------|
| `ChRaBaRoCo` | Channel-first mapping | Channel → Rank → Bank → Row → Column |
| `RoBaRaCoCh` | Row-first mapping | Row → Bank → Rank → Column → Channel |

### Address Vector Generation

Physical addresses are converted to address vectors using the `send()` method:

```mermaid
graph LR
    subgraph "Address Translation Process"
        PhysAddr["Physical Address<br/>req.addr"]
        TxBits["Transaction Alignment<br/>clear_lower_bits(addr, tx_bits)"]
        
        subgraph "Mapping Application"
            FileMapping["Mapping File<br/>apply_mapping()"]
            BuiltinMapping["Built-in Mapping<br/>slice_lower_bits()"]
        end
        
        AddrVector["Address Vector<br/>req.addr_vec[]<br/>[ch][rank][bank][row][col]"]
        Controller["Controller Selection<br/>ctrls[req.addr_vec[0]]"]
    end
    
    PhysAddr --> TxBits
    TxBits --> FileMapping
    TxBits --> BuiltinMapping
    FileMapping --> AddrVector
    BuiltinMapping --> AddrVector
    AddrVector --> Controller
```

The address translation process:
1. **Transaction alignment**: Clears lower bits based on transaction size
2. **Mapping application**: Uses either file-based or built-in mapping schemes
3. **Vector population**: Fills `addr_vec` with hierarchy-level addresses
4. **Controller selection**: Routes request to appropriate channel controller

**Sources:** [src/Memory.h:77-82](), [src/Memory.h:306-350](), [src/Memory.h:315-333]()

## Controller Integration

Controllers serve as the interface between the memory system and individual DRAM channels. Each controller manages request queues, scheduling, and command issuance for its assigned channel.

### Controller Responsibilities

```mermaid
graph TD
    subgraph "Controller&lt;T&gt; Responsibilities"
        RequestMgmt["Request Management<br/>readq, writeq, otherq, actq<br/>pending queue"]
        Scheduling["Request Scheduling<br/>Scheduler&lt;T&gt; integration"]
        CommandIssue["Command Issuance<br/>DRAM&lt;T&gt; interaction"]
        RowPolicy["Row Policy Management<br/>Open/Close policies"]
        Refresh["Refresh Scheduling<br/>Periodic refresh commands"]
        
        subgraph "Queue Management"
            ReadQ["deque&lt;Request&gt; readq"]
            WriteQ["deque&lt;Request&gt; writeq"]
            OtherQ["deque&lt;Request&gt; otherq"]
            ActQ["deque&lt;Request&gt; actq"]
            PendingQ["deque&lt;Request&gt; pending"]
        end
        
        subgraph "DRAM Interface"
            Channel["DRAM&lt;T&gt;* channel"]
            CmdCheck["channel-&gt;check()"]
            CmdUpdate["channel-&gt;update()"]
        end
    end
    
    RequestMgmt --> ReadQ
    RequestMgmt --> WriteQ
    RequestMgmt --> OtherQ
    RequestMgmt --> ActQ
    RequestMgmt --> PendingQ
    
    Scheduling --> CommandIssue
    CommandIssue --> Channel
    Channel --> CmdCheck
    Channel --> CmdUpdate
    
    RowPolicy --> Scheduling
    Refresh --> OtherQ
```

### Alternative Controller Implementations

Ramulator supports different controller implementations through the template system. The `SpeedyController<T>` provides an optimized implementation focused on simulation speed:

- **Simplified queuing**: Uses `vector` instead of `deque` for better cache performance
- **Heap-based scheduling**: Implements priority queues using STL heap operations
- **Row hit optimization**: Fast row hit detection for improved scheduling
- **Reduced overhead**: Streamlined command processing for faster simulation

**Sources:** [src/SpeedyController.h:44-62](), [src/SpeedyController.h:108-131](), [src/SpeedyController.h:176-179]()

## Summary

The Memory System Hierarchy in Ramulator provides a flexible, template-based architecture that accurately models both the logical organization of memory systems and the physical structure of DRAM devices. The three-tier design (Memory → Controller → DRAM) allows for easy extension to new DRAM standards while maintaining separation of concerns between system-level management, channel-level control, and device-level modeling.

**Sources:** [src/Memory.h:46-609](), [src/DRAM.h:19-451](), [src/SpeedyController.h:22-304]()

---

# Page: Request Management

# Request Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller.h](src/Controller.h)

</details>



Request Management in Ramulator handles the queuing, prioritization, and processing of memory requests through the Controller system. This system manages the flow of read, write, and other memory operations from arrival through completion, coordinating with scheduling policies, row management, and DRAM timing constraints.

For information about scheduling algorithms and policies that work with request management, see [Scheduling and Policies](#2.4). For details about the broader memory system hierarchy, see [Memory System Hierarchy](#2.2).

## Controller Architecture

The `Controller<T>` template class serves as the central request management system, maintaining separate queues for different request types and coordinating with various policy components.

```mermaid
graph TB
    subgraph "Controller<T> Architecture"
        Controller["Controller&lt;T&gt;<br/>Central Request Manager"]
        
        subgraph "Request Queues"
            readq["readq<br/>Read Request Queue<br/>max=32"]
            writeq["writeq<br/>Write Request Queue<br/>max=32"]
            actq["actq<br/>Activated Request Queue<br/>Higher Priority"]
            otherq["otherq<br/>Other Request Queue<br/>Refresh, etc."]
            pending["pending<br/>Deque&lt;Request&gt;<br/>Awaiting Data"]
        end
        
        subgraph "Policy Components"
            scheduler["Scheduler&lt;T&gt;*<br/>Request Prioritization"]
            rowpolicy["RowPolicy&lt;T&gt;*<br/>Row Management Policy"]
            rowtable["RowTable&lt;T&gt;*<br/>Row State Tracking"]
            refresh["Refresh&lt;T&gt;*<br/>Refresh Coordination"]
        end
        
        subgraph "DRAM Interface"
            channel["DRAM&lt;T&gt;* channel<br/>Physical DRAM Model"]
        end
    end
    
    Controller --> readq
    Controller --> writeq
    Controller --> actq
    Controller --> otherq
    Controller --> pending
    
    Controller --> scheduler
    Controller --> rowpolicy
    Controller --> rowtable
    Controller --> refresh
    
    Controller --> channel
```

Sources: [src/Controller.h:30-113]()

## Queue Management System

The Controller implements a multi-queue system where different request types are managed in separate queues with specific priorities and flow control mechanisms.

### Queue Structure and Types

| Queue | Type | Purpose | Max Size | Priority Level |
|-------|------|---------|----------|----------------|
| `readq` | `Queue` | Read requests awaiting processing | 32 | Normal |
| `writeq` | `Queue` | Write requests awaiting processing | 32 | Mode-dependent |
| `actq` | `Queue` | Requests moved after activation | 32 | Highest |
| `otherq` | `Queue` | Refresh and special requests | 32 | Precedence |
| `pending` | `deque<Request>` | Read requests awaiting data return | Unlimited | N/A |

```mermaid
graph LR
    subgraph "Request Flow Through Queues"
        Arrival["Request Arrival<br/>enqueue()"]
        
        subgraph "Initial Queues"
            ReadQ["readq<br/>Read Requests"]
            WriteQ["writeq<br/>Write Requests"]
            OtherQ["otherq<br/>Other Requests"]
        end
        
        subgraph "Processing Queues"
            ActQ["actq<br/>After Activation<br/>Higher Priority"]
            PendingQ["pending<br/>Awaiting Data Return"]
        end
        
        Complete["Request Completion<br/>callback()"]
    end
    
    Arrival --> ReadQ
    Arrival --> WriteQ
    Arrival --> OtherQ
    
    ReadQ --> ActQ
    WriteQ --> ActQ
    ReadQ --> PendingQ
    
    OtherQ --> Complete
    ActQ --> PendingQ
    PendingQ --> Complete
```

The `Queue` structure provides basic queue operations with size limits:

```cpp
struct Queue {
    list<Request> q;
    unsigned int max = 32;
    unsigned int size() {return q.size();}
};
```

Sources: [src/Controller.h:78-82](), [src/Controller.h:84-92](), [src/Controller.h:93]()

## Request Processing Flow

The `tick()` method implements the main request processing logic, executing multiple phases each cycle to serve completed requests, manage write mode, and schedule new commands.

```mermaid
graph TD
    subgraph "Controller::tick() Processing Phases"
        Start["tick() Entry<br/>clk++"]
        
        Phase1["Phase 1: Serve Completed Reads<br/>Check pending queue<br/>Execute callbacks"]
        Phase2["Phase 2: Refresh Scheduling<br/>refresh->tick_ref()"]
        Phase3["Phase 3: Write Mode Decision<br/>Check watermarks"]
        Phase4["Phase 4: Command Scheduling<br/>Find best command"]
        
        subgraph "Queue Priority Logic"
            CheckActQ["Check actq first<br/>Higher priority"]
            CheckMainQ["Check readq/writeq<br/>Based on write_mode"]
            CheckOtherQ["Check otherq<br/>Precedence over main"]
        end
        
        subgraph "Command Processing"
            GetCmd["get_first_cmd()<br/>Determine command"]
            CheckReady["is_ready()<br/>Timing validation"]
            IssueCmd["issue_cmd()<br/>Send to DRAM"]
        end
        
        End["End of Cycle"]
    end
    
    Start --> Phase1
    Phase1 --> Phase2
    Phase2 --> Phase3
    Phase3 --> Phase4
    
    Phase4 --> CheckActQ
    CheckActQ --> CheckMainQ
    CheckMainQ --> CheckOtherQ
    
    CheckActQ --> GetCmd
    CheckMainQ --> GetCmd
    CheckOtherQ --> GetCmd
    
    GetCmd --> CheckReady
    CheckReady --> IssueCmd
    IssueCmd --> End
```

### Write Mode Management

The Controller implements write mode switching based on configurable watermarks:

- **High Watermark** (`wr_high_watermark = 0.8f`): Switch to write mode when write queue reaches 80% capacity
- **Low Watermark** (`wr_low_watermark = 0.2f`): Switch back to read mode when write queue drops to 20% capacity

```mermaid
graph LR
    subgraph "Write Mode State Machine"
        ReadMode["Read Mode<br/>write_mode = false<br/>Prioritize readq"]
        WriteMode["Write Mode<br/>write_mode = true<br/>Prioritize writeq"]
        
        ReadMode -->|"writeq.size > 80% max<br/>OR readq.size == 0"| WriteMode
        WriteMode -->|"writeq.size < 20% max<br/>AND readq.size != 0"| ReadMode
    end
```

Sources: [src/Controller.h:332-366](), [src/Controller.h:94-96]()

## Request Lifecycle

### Request Enqueueing

The `enqueue()` method handles request arrival and implements coherence shortcuts:

```mermaid
graph TD
    subgraph "enqueue() Process"
        EnqueueStart["enqueue(Request& req)"]
        GetQueue["get_queue(req.type)<br/>Route to appropriate queue"]
        CheckCapacity["queue.max == queue.size()?<br/>Check if full"]
        
        SetArrival["req.arrive = clk<br/>Timestamp arrival"]
        AddToQueue["queue.q.push_back(req)"]
        
        CheckCoherence["req.type == READ?<br/>Check write queue for same addr"]
        Shortcut["Coherence shortcut<br/>req.depart = clk + 1<br/>Move to pending"]
        
        Success["return true"]
        Failure["return false"]
    end
    
    EnqueueStart --> GetQueue
    GetQueue --> CheckCapacity
    CheckCapacity -->|"Full"| Failure
    CheckCapacity -->|"Available"| SetArrival
    
    SetArrival --> AddToQueue
    AddToQueue --> CheckCoherence
    CheckCoherence -->|"No conflict"| Success
    CheckCoherence -->|"Write exists"| Shortcut
    Shortcut --> Success
```

### Request Completion

Read requests follow a two-phase completion process through the `pending` queue:

1. **Command Completion**: Request moves to `pending` with `depart` time set
2. **Data Return**: Request completes when `depart <= clk`, callback executed

Sources: [src/Controller.h:313-330](), [src/Controller.h:340-351](), [src/Controller.h:458-462]()

## Integration with DRAM and Policies

The Controller coordinates with multiple components to make scheduling decisions:

```mermaid
graph TB
    subgraph "Controller Integration Points"
        ControllerCore["Controller Core Logic"]
        
        subgraph "Policy Integration"
            SchedulerInt["Scheduler Integration<br/>scheduler->get_head()"]
            RowPolicyInt["RowPolicy Integration<br/>rowpolicy->get_victim()"]
            RowTableInt["RowTable Integration<br/>rowtable->update()"]
            RefreshInt["Refresh Integration<br/>refresh->tick_ref()"]
        end
        
        subgraph "DRAM Integration"
            TimingCheck["Timing Validation<br/>channel->check()"]
            StateCheck["Row State Queries<br/>check_row_hit/open()"]
            CommandIssue["Command Execution<br/>channel->update()"]
            ServingTrack["Request Tracking<br/>update_serving_requests()"]
        end
    end
    
    ControllerCore --> SchedulerInt
    ControllerCore --> RowPolicyInt
    ControllerCore --> RowTableInt
    ControllerCore --> RefreshInt
    
    ControllerCore --> TimingCheck
    ControllerCore --> StateCheck
    ControllerCore --> CommandIssue
    ControllerCore --> ServingTrack
```

### Row Hit/Miss Classification

The Controller classifies requests based on row buffer state:

- **Row Hit**: Target row is already open (`is_row_hit()`)
- **Row Conflict**: Different row is open (`is_row_open()` but not hit)
- **Row Miss**: No row is open (neither hit nor conflict)

Sources: [src/Controller.h:484-506](), [src/Controller.h:417-441]()

## Statistics and Monitoring

The Controller tracks comprehensive statistics for performance analysis:

| Statistic Category | Key Metrics | Purpose |
|-------------------|-------------|---------|
| **Row Buffer** | `row_hits`, `row_misses`, `row_conflicts` | Row policy effectiveness |
| **Latency** | `read_latency_sum`, `read_latency_avg` | Request service time |
| **Queue Length** | `req_queue_length_avg`, per-queue averages | Queue utilization |
| **Bandwidth** | `read_transaction_bytes`, `write_transaction_bytes` | Throughput tracking |
| **Efficiency** | `useless_activates` | Wasted activations |

### Per-Core Statistics

Vector statistics track metrics separately for each CPU core, enabling multi-core analysis:

```cpp
VectorStat read_row_hits;     // Per-core read hit counts
VectorStat write_row_hits;    // Per-core write hit counts
// ... additional per-core metrics
```

Sources: [src/Controller.h:34-66](), [src/Controller.h:128-280](), [src/Controller.h:530-539]()

## Command Tracing

The Controller supports command tracing for external analysis tools like DRAMPower:

- **File Output**: `cmd_trace_files` write timestamped commands per rank
- **Console Output**: `print_cmd_trace` displays commands to stdout
- **Format**: `timestamp,command,bank_id` for most commands

Sources: [src/Controller.h:99-104](), [src/Controller.h:611-631]()

---

# Page: Scheduling and Policies

# Scheduling and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Controller.cpp](src/Controller.cpp)
- [src/DSARP.cpp](src/DSARP.cpp)
- [src/DSARP.h](src/DSARP.h)
- [src/Refresh.cpp](src/Refresh.cpp)
- [src/Refresh.h](src/Refresh.h)
- [src/Scheduler.h](src/Scheduler.h)

</details>



This document covers Ramulator's request scheduling algorithms, row management policies, and refresh scheduling mechanisms. These components determine how memory requests are prioritized, when rows are kept open or closed, and how DRAM refresh operations are scheduled alongside regular memory accesses.

For information about request management and queuing, see [Request Management](#2.3). For details about the Controller architecture that utilizes these policies, see [Memory System Hierarchy](#2.2).

## Request Scheduling Policies

Ramulator implements several scheduling policies in the `Scheduler<T>` class that determine the order in which memory requests are served from the controller queues.

### Scheduling Policy Types

The scheduler supports four main scheduling policies defined in the `Scheduler::Type` enumeration:

```mermaid
graph TD
    subgraph "Scheduler<T> Class"
        SchedulerCore["Scheduler Core"]
        GetHead["get_head()"]
        CompareArray["compare[] function array"]
    end
    
    subgraph "Scheduling Policies"
        FCFS["FCFS<br/>First Come First Serve"]
        FRFCFS["FRFCFS<br/>First Ready First Come First Serve"]
        FRFCFS_Cap["FRFCFS_Cap<br/>FRFCFS with Hit Cap"]
        FRFCFS_PriorHit["FRFCFS_PriorHit<br/>Prioritize Row Hits"]
    end
    
    subgraph "Decision Factors"
        Readiness["Request Readiness<br/>ctrl->is_ready()"]
        Arrival["Arrival Time<br/>req->arrive"]
        RowHits["Row Hit Count<br/>rowtable->get_hits()"]
        Cap["Hit Cap Limit<br/>cap = 16"]
    end
    
    SchedulerCore --> GetHead
    GetHead --> CompareArray
    CompareArray --> FCFS
    CompareArray --> FRFCFS
    CompareArray --> FRFCFS_Cap
    CompareArray --> FRFCFS_PriorHit
    
    FCFS --> Arrival
    FRFCFS --> Readiness
    FRFCFS --> Arrival
    FRFCFS_Cap --> Readiness
    FRFCFS_Cap --> RowHits
    FRFCFS_Cap --> Cap
    FRFCFS_PriorHit --> Readiness
    FRFCFS_PriorHit --> RowHits
```

**Sources:** [src/Scheduler.h:72-74](), [src/Scheduler.h:160-206]()

### Scheduling Algorithm Implementation

The core scheduling logic is implemented in the `get_head()` method, which returns an iterator to the best request to schedule:

| Policy | Priority Logic | Key Features |
|--------|---------------|--------------|
| **FCFS** | Arrival time only | Simple chronological ordering |
| **FRFCFS** | Ready requests first, then arrival time | Prioritizes timing-ready requests |
| **FRFCFS_Cap** | Ready requests with hit count ≤ cap, then arrival time | Prevents row hit monopolization |
| **FRFCFS_PriorHit** | Ready row hits first, then FRFCFS | Complex logic to avoid conflicts |

**Sources:** [src/Scheduler.h:80-155](), [src/Scheduler.h:162-205]()

### Row Hit Tracking and Scheduling

The scheduler integrates with the `RowTable<T>` class to track row states and hit counts:

```mermaid
graph LR
    subgraph "Request Flow"
        Request["Memory Request"]
        Scheduler["Scheduler<T>"]
        Controller["Controller<T>"]
    end
    
    subgraph "Row State Management"
        RowTable["RowTable<T>"]
        Entry["Entry<br/>{row, hits, timestamp}"]
        GetHits["get_hits()"]
        GetOpenRow["get_open_row()"]
    end
    
    subgraph "Controller Checks"
        IsReady["is_ready()"]
        IsRowHit["is_row_hit()"]
        IsRowOpen["is_row_open()"]
    end
    
    Request --> Scheduler
    Scheduler --> Controller
    Controller --> IsReady
    Controller --> IsRowHit
    Controller --> IsRowOpen
    
    IsRowHit --> RowTable
    IsRowOpen --> RowTable
    RowTable --> Entry
    RowTable --> GetHits
    RowTable --> GetOpenRow
    
    GetHits --> Scheduler
```

**Sources:** [src/Scheduler.h:270-359](), [src/Scheduler.h:184-185]()

## Row Management Policies

Row policies determine when to precharge (close) open rows, balancing row hit opportunities against resource conflicts.

### Row Policy Types

```mermaid
graph TD
    subgraph "RowPolicy<T> Class"
        PolicyCore["RowPolicy Core"]
        GetVictim["get_victim()"]
        PolicyArray["policy[] function array"]
    end
    
    subgraph "Row Policy Types"
        Closed["Closed<br/>Immediate Precharge"]
        ClosedAP["ClosedAP<br/>Closed Auto Precharge"]
        Opened["Opened<br/>Keep Rows Open"]
        Timeout["Timeout<br/>Timed Precharge"]
    end
    
    subgraph "Policy Decisions"
        NoPending["No Pending References"]
        OtherRowPending["Other Row References"]
        TimeoutReached["Timeout Reached"]
        NoAction["No Precharge"]
    end
    
    PolicyCore --> GetVictim
    GetVictim --> PolicyArray
    PolicyArray --> Closed
    PolicyArray --> ClosedAP
    PolicyArray --> Opened
    PolicyArray --> Timeout
    
    Closed --> NoPending
    ClosedAP --> NoPending
    Opened --> NoAction
    Timeout --> TimeoutReached
```

**Sources:** [src/Scheduler.h:217-219](), [src/Scheduler.h:231-265]()

### Row Policy Implementation Details

| Policy | Behavior | Use Case |
|--------|----------|----------|
| **Closed** | Precharges rows immediately when no pending references | Minimizes row conflicts |
| **ClosedAP** | Uses auto-precharge commands | Hardware-assisted row closing |
| **Opened** | Never proactively precharges rows | Maximizes row hit opportunities |
| **Timeout** | Precharges rows after timeout period (default: 50 cycles) | Balanced approach |

**Sources:** [src/Scheduler.h:221](), [src/Scheduler.h:233-264]()

## Refresh Scheduling

DRAM refresh operations must be scheduled periodically to maintain data integrity. Ramulator implements sophisticated refresh scheduling mechanisms.

### Basic Refresh Architecture

```mermaid
graph TD
    subgraph "Refresh<T> Class"
        RefreshCore["Refresh Core"]
        TickRef["tick_ref()"]
        InjectRefresh["inject_refresh()"]
        RefreshTarget["refresh_target()"]
    end
    
    subgraph "Refresh Types"
        AllBank["All-Bank Refresh<br/>REF Command"]
        PerBank["Per-Bank Refresh<br/>REFPB Command"]
    end
    
    subgraph "Timing Control"
        RefreshInterval["nREFI Interval"]
        RefreshCounter["bank_ref_counters[]"]
        LastRefreshed["refreshed timestamp"]
    end
    
    subgraph "Request Generation"
        RefreshRequest["Request::Type::REFRESH"]
        ControllerQueue["Controller otherq"]
    end
    
    RefreshCore --> TickRef
    TickRef --> RefreshInterval
    TickRef --> InjectRefresh
    InjectRefresh --> AllBank
    InjectRefresh --> PerBank
    InjectRefresh --> RefreshTarget
    RefreshTarget --> RefreshRequest
    RefreshRequest --> ControllerQueue
    
    RefreshInterval --> LastRefreshed
    PerBank --> RefreshCounter
```

**Sources:** [src/Refresh.h:36-128](), [src/Refresh.h:70-83]()

### Advanced Refresh Mechanisms (DSARP)

For DSARP (Distributed Subarray Refresh Parallelization), Ramulator implements advanced refresh scheduling:

```mermaid
graph TD
    subgraph "DSARP Refresh Features"
        EarlyRefresh["early_inject_refresh()"]
        WRP["wrp()<br/>Write-Refresh Parallelization"]
        Backlog["bank_refresh_backlog[]"]
        SubarrayCounters["subarray_ref_counters[]"]
    end
    
    subgraph "Refresh Credit System"
        BacklogMax["backlog_max = 8"]
        BacklogMin["backlog_min = -8"]
        EarlyThreshold["backlog_early_pull_threshold = -6"]
    end
    
    subgraph "Scheduling Logic"
        IdleBankDetection["Idle Bank Detection"]
        WriteMode["Controller Write Mode"]
        RefreshSkipping["Refresh Skipping"]
        SubarrayRotation["Subarray Rotation"]
    end
    
    EarlyRefresh --> IdleBankDetection
    EarlyRefresh --> Backlog
    WRP --> WriteMode
    WRP --> IdleBankDetection
    
    Backlog --> BacklogMax
    Backlog --> BacklogMin
    Backlog --> EarlyThreshold
    
    RefreshSkipping --> BacklogMin
    SubarrayRotation --> SubarrayCounters
```

**Sources:** [src/Refresh.cpp:44-98](), [src/Refresh.cpp:163-224](), [src/Refresh.cpp:227-252]()

## Integration with Controller

The scheduling and policy components integrate tightly with the memory controller's operation:

### Controller Integration Flow

```mermaid
graph TD
    subgraph "Controller<T>::tick()"
        ControllerTick["Controller tick()"]
        QueueSelection["Queue Selection<br/>readq/writeq/otherq"]
        SchedulerCall["scheduler->get_head()"]
        ReadyCheck["is_ready() check"]
        PolicyCheck["rowpolicy->get_victim()"]
        CommandIssue["issue_cmd()"]
    end
    
    subgraph "Refresh Integration"
        RefreshTick["refresh->tick_ref()"]
        RefreshRequest["Refresh Request"]
        OtherQueue["otherq priority"]
    end
    
    subgraph "Statistics Update"
        RowHitStats["Row Hit Statistics"]
        RowTableUpdate["rowtable->update()"]
        HitCounting["Hit Count Tracking"]
    end
    
    ControllerTick --> RefreshTick
    ControllerTick --> QueueSelection
    QueueSelection --> SchedulerCall
    SchedulerCall --> ReadyCheck
    ReadyCheck --> PolicyCheck
    PolicyCheck --> CommandIssue
    
    RefreshTick --> RefreshRequest
    RefreshRequest --> OtherQueue
    OtherQueue --> QueueSelection
    
    CommandIssue --> RowTableUpdate
    RowTableUpdate --> HitCounting
    HitCounting --> RowHitStats
```

**Sources:** [src/Controller.cpp:55-164](), [src/Scheduler.h:286-327]()

### Specialized Controller Support

Some DRAM standards require specialized scheduling behavior:

| Standard | Specialization | Implementation |
|----------|---------------|----------------|
| **SALP** | Subarray-level policies | `get_offending_subarray()` logic |
| **TLDRAM** | Transaction-level scheduling | Modified `tick()` method |
| **DSARP** | Advanced refresh scheduling | Template specialization |

**Sources:** [src/Controller.cpp:11-46](), [src/Controller.cpp:54-164]()

The scheduling and policy framework provides the intelligence needed for efficient DRAM operation, balancing performance optimization with timing constraint satisfaction and refresh requirements.

---

# Page: Processor Simulation

# Processor Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Cache.cpp](src/Cache.cpp)
- [src/Cache.h](src/Cache.h)
- [src/Processor.cpp](src/Processor.cpp)
- [src/Processor.h](src/Processor.h)

</details>



## Purpose and Scope

This document covers Ramulator's processor simulation capabilities, which provide CPU modeling to drive memory system simulation. The processor simulation supports trace-driven execution with configurable multi-core architectures and cache hierarchies. For detailed implementation of individual processor and cache components, see [Processor and Cache Architecture](#3.1).

## Processor Architecture Overview

Ramulator's processor simulation is built around a hierarchical architecture where the `Processor` class manages multiple `Core` instances, each with their own cache hierarchy and trace execution capabilities.

```mermaid
graph TB
    subgraph ProcessorSystem["Processor System"]
        Processor["Processor<br/>Multi-core Manager"]
        CacheSystem["CacheSystem<br/>Cache Coordination"]
        LLC["Cache (L3)<br/>Last Level Cache"]
    end
    
    subgraph CoreArray["Core Array"]
        Core0["Core[0]<br/>ID: 0"]
        Core1["Core[1]<br/>ID: 1"]
        CoreN["Core[N]<br/>ID: N"]
    end
    
    subgraph CoreComponents["Per-Core Components"]
        L1Cache["Cache (L1)<br/>First Level"]
        L2Cache["Cache (L2)<br/>Second Level"]
        Window["Window<br/>Instruction Buffer"]
        Trace["Trace<br/>Instruction Stream"]
    end
    
    subgraph MemoryInterface["Memory Interface"]
        SendMemory["send_memory<br/>Function Callback"]
        RequestQueue["Request Processing"]
        MemoryBase["MemoryBase<br/>Memory System"]
    end
    
    Processor --> Core0
    Processor --> Core1
    Processor --> CoreN
    Processor --> CacheSystem
    Processor --> LLC
    
    Core0 --> L1Cache
    Core0 --> L2Cache
    Core0 --> Window
    Core0 --> Trace
    
    L1Cache --> L2Cache
    L2Cache --> LLC
    LLC --> SendMemory
    
    SendMemory --> RequestQueue
    RequestQueue --> MemoryBase
```
Sources: [src/Processor.h:59-147](), [src/Processor.cpp:7-51]()

## Core Simulation Model

Each `Core` represents an individual CPU core with out-of-order execution capabilities modeled through an instruction window. The core processes instructions from trace files and generates memory requests.

### Core Execution Flow

```mermaid
graph TD
    subgraph TraceProcessing["Trace Processing"]
        TraceFile["Trace File<br/>Input Stream"]
        GetRequest["get_unfiltered_request()<br/>get_filtered_request()"]
        ParseInst["Parse Instruction<br/>bubble_cnt, req_addr, req_type"]
    end
    
    subgraph InstructionWindow["Instruction Window"]
        WindowCheck["window.is_full()<br/>Check Capacity"]
        WindowInsert["window.insert()<br/>Add Instruction"]
        WindowRetire["window.retire()<br/>Complete Instructions"]
    end
    
    subgraph MemoryRequests["Memory Request Generation"]
        CreateRequest["Request(req_addr, req_type, callback, id)"]
        SendRequest["send(req)<br/>To Cache Hierarchy"]
        Callback["receive(Request& req)<br/>Completion Handler"]
    end
    
    subgraph Statistics["Core Statistics"]
        CPUInst["cpu_inst<br/>Instruction Count"]
        MemoryAccessCycles["memory_access_cycles<br/>Memory Latency"]
        RecordCycs["record_cycs<br/>Cycle Count"]
    end
    
    TraceFile --> GetRequest
    GetRequest --> ParseInst
    ParseInst --> WindowCheck
    WindowCheck --> WindowInsert
    WindowInsert --> CreateRequest
    CreateRequest --> SendRequest
    SendRequest --> Callback
    Callback --> WindowRetire
    WindowRetire --> CPUInst
    Callback --> MemoryAccessCycles
```
Sources: [src/Processor.cpp:139-290](), [src/Processor.h:59-114]()

## Trace-Driven Execution

The processor simulation operates in trace-driven mode, reading instruction traces that specify memory access patterns and non-memory instruction counts (bubbles).

### Trace Formats

The `Trace` class supports multiple trace formats:

| Method | Format | Description |
|--------|--------|-------------|
| `get_unfiltered_request()` | `[bubbles] [address] [R/W]` | Raw memory access with read/write type |
| `get_filtered_request()` | `[bubbles] [read_addr] [write_addr]` | Read with optional write-back address |
| `get_dramtrace_request()` | `[address_hex] [R/W]` | DRAM-only trace format |

The trace system automatically restarts from the beginning when `expected_limit_insts` is configured, allowing precise control over simulation length.

Sources: [src/Processor.cpp:377-473](), [src/Processor.h:19-35]()

## Cache Hierarchy Integration

The processor simulation integrates with a configurable cache hierarchy through the `CacheSystem` class. Cores can operate in different cache configurations:

### Cache Configuration Modes

```mermaid
graph LR
    subgraph NoCache["No Cache Mode"]
        CoreNone["Core"] --> MemoryDirect["Memory<br/>Direct Access"]
    end
    
    subgraph CoreCacheOnly["Core Cache Only"]
        CoreL1L2["Core"] --> L1["L1 Cache"] --> L2["L2 Cache"] --> MemoryL2["Memory"]
    end
    
    subgraph FullHierarchy["Full Cache Hierarchy"]
        CoreFull["Core"] --> L1Full["L1 Cache"] --> L2Full["L2 Cache"] --> L3["L3 Cache (LLC)"] --> MemoryFull["Memory"]
    end
```
Sources: [src/Processor.cpp:27-39](), [src/Processor.cpp:150-169]()

The cache configuration is determined by configuration flags:
- `no_core_caches`: Disables L1/L2 caches
- `no_shared_cache`: Disables L3 cache

## Multi-Core Support

The `Processor` class manages multiple cores through a vector of `Core` instances, each with independent execution contexts and statistics tracking.

### Multi-Core Coordination

| Component | Responsibility |
|-----------|----------------|
| `Processor::cores` | Vector of core instances |
| `Processor::ipcs` | Per-core IPC tracking |
| `Processor::early_exit` | Exit on first core completion |
| `Cache llc` | Shared L3 cache across cores |

The processor coordinates core execution through:
- **Tick Synchronization**: All cores advance on each `Processor::tick()`
- **Statistics Aggregation**: IPC and instruction counts collected across cores
- **Completion Detection**: Simulation ends when all cores finish (or first core if `early_exit`)

Sources: [src/Processor.cpp:53-84](), [src/Processor.cpp:85-117]()

## Statistics and Performance Metrics

The processor simulation collects comprehensive performance statistics:

### Core-Level Statistics

| Statistic | Description |
|-----------|-------------|
| `cpu_instructions_core_X` | Instructions issued per core |
| `memory_access_cycles_core_X` | Memory access latency per core |
| `record_cycs_core_X` | Cycles at instruction limit |
| `record_insts_core_X` | Instructions at cycle record point |

### Processor-Level Statistics

| Statistic | Description |
|-----------|-------------|
| `cpu_cycles` | Total processor cycles |
| IPC calculation | Instructions per cycle per core |

The statistics support weighted speedup calculations through the `expected_limit_insts` mechanism, enabling precise performance comparisons.

Sources: [src/Processor.cpp:45-50](), [src/Processor.cpp:181-201](), [src/Processor.cpp:205-209]()

---

# Page: Processor and Cache Architecture

# Processor and Cache Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Cache.cpp](src/Cache.cpp)
- [src/Cache.h](src/Cache.h)
- [src/Processor.cpp](src/Processor.cpp)
- [src/Processor.h](src/Processor.h)

</details>



This page documents Ramulator's processor simulation subsystem, which provides CPU core modeling and cache hierarchy simulation. The processor system enables CPU+memory co-simulation by modeling instruction execution, cache behavior, and memory request generation. For information about the memory system that receives requests from the processor, see [Memory System Hierarchy](#2.2).

## Overview

The processor architecture in Ramulator consists of four primary components:

- **`Processor`** - Top-level orchestrator managing multiple CPU cores and shared cache
- **`Core`** - Individual CPU core with execution window, instruction processing, and private caches  
- **`Cache`** - Configurable cache levels (L1, L2, L3) with coherence and eviction policies
- **`CacheSystem`** - Global cache timing coordination and memory interface

The system supports both trace-driven simulation and integration with external simulators like gem5.

## Processor Architecture

```mermaid
graph TB
    subgraph "Processor Class"
        ProcMgr["Processor<br/>Multi-core Manager"]
        LLC["Cache llc<br/>L3 Shared Cache"]
        CacheSys["shared_ptr&lt;CacheSystem&gt;<br/>cachesys"]
        CoreVec["vector&lt;unique_ptr&lt;Core&gt;&gt;<br/>cores"]
    end
    
    subgraph "Core 0"
        Core0["Core<br/>id=0"]
        Core0L2["Cache L2<br/>caches[0]"]
        Core0L1["Cache L1<br/>caches[1]"]
        Core0Win["Window<br/>Execution Window"]
        Core0Trace["Trace<br/>trace"]
    end
    
    subgraph "Core N"
        CoreN["Core<br/>id=N"]
        CoreNL2["Cache L2<br/>caches[0]"]
        CoreNL1["Cache L1<br/>caches[1]"]
        CoreNWin["Window<br/>Execution Window"]
        CoreNTrace["Trace<br/>trace"]
    end
    
    subgraph "Memory Interface"
        SendMem["function&lt;bool(Request)&gt;<br/>send_memory"]
        MemSys["MemoryBase&<br/>memory"]
    end
    
    ProcMgr --> CoreVec
    ProcMgr --> LLC
    ProcMgr --> CacheSys
    
    CoreVec --> Core0
    CoreVec --> CoreN
    
    Core0 --> Core0L2
    Core0L2 --> Core0L1
    Core0 --> Core0Win
    Core0 --> Core0Trace
    
    CoreN --> CoreNL2
    CoreNL2 --> CoreNL1
    CoreN --> CoreNWin
    CoreN --> CoreNTrace
    
    Core0L2 --> LLC
    CoreNL2 --> LLC
    
    LLC --> CacheSys
    CacheSys --> SendMem
    SendMem --> MemSys
```

**Sources:** [src/Processor.h:116-148](), [src/Processor.cpp:7-51]()

### Processor Class

The `Processor` class serves as the top-level coordinator for multi-core simulation. It manages core instantiation, shared cache (L3), and coordinates the overall simulation lifecycle.

| Component | Type | Purpose |
|-----------|------|---------|
| `cores` | `vector<unique_ptr<Core>>` | Container for all CPU cores |
| `cachesys` | `shared_ptr<CacheSystem>` | Global cache timing system |
| `llc` | `Cache` | Last-level (L3) shared cache |
| `early_exit` | `bool` | Exit when first core finishes |
| `no_core_caches` | `bool` | Disable L1/L2 caches |
| `no_shared_cache` | `bool` | Disable L3 cache |

The constructor creates cores based on the trace list and configuration, setting up the cache hierarchy appropriately:

```cpp
// With shared cache
cores.emplace_back(new Core(configs, i, trace_list[i],
    std::bind(&Cache::send, &llc, std::placeholders::_1),
    &llc, cachesys, memory));

// Without shared cache  
cores.emplace_back(new Core(configs, i, trace_list[i], 
    send_memory, nullptr, cachesys, memory));
```

**Sources:** [src/Processor.cpp:7-51](), [src/Processor.h:116-148]()

## Core Architecture

```mermaid
graph TD
    subgraph "Core Execution Pipeline"
        CoreTick["Core::tick()"]
        TraceRead["Trace::get_request()"]
        WindowCheck["Window::is_full()"]
        WindowInsert["Window::insert()"]
        WindowRetire["Window::retire()"]
        CacheL1["Cache L1<br/>first_level_cache"]
    end
    
    subgraph "Request Processing"
        ReqGen["Request Generation"]
        AddrAlloc["memory.page_allocator()"]
        SendFunc["send(Request)"]
        CallbackReg["callback registration"]
    end
    
    subgraph "Window Management"  
        ReadyList["vector&lt;bool&gt; ready_list"]
        AddrList["vector&lt;long&gt; addr_list"]
        IPCLimit["ipc = 4"]
        DepthLimit["depth = 128"]
    end
    
    CoreTick --> TraceRead
    TraceRead --> WindowCheck
    WindowCheck --> WindowInsert
    WindowInsert --> ReqGen
    ReqGen --> AddrAlloc
    AddrAlloc --> SendFunc
    SendFunc --> CacheL1
    CoreTick --> WindowRetire
    
    WindowInsert --> ReadyList
    WindowInsert --> AddrList
    WindowRetire --> ReadyList
    
    SendFunc --> CallbackReg
```

**Sources:** [src/Processor.cpp:211-290](), [src/Processor.h:59-114]()

### Core Class

Each CPU core simulates instruction execution through an out-of-order execution window. The core processes traces to generate memory requests and coordinates with the cache hierarchy.

#### Key Components

| Component | Type | Purpose |
|-----------|------|---------|
| `window` | `Window` | Out-of-order execution window |
| `trace` | `Trace` | Instruction trace reader |
| `caches` | `vector<shared_ptr<Cache>>` | Private cache hierarchy |
| `send` | `function<bool(Request)>` | Request sending function |
| `first_level_cache` | `Cache*` | Pointer to L1 cache |

#### Execution Flow

The core's `tick()` method implements the main execution pipeline:

1. **Retirement Phase** - Instructions complete and retire from the window
2. **Bubble Processing** - Non-memory instructions are processed  
3. **Memory Request Generation** - Memory operations create `Request` objects
4. **Cache/Memory Access** - Requests are sent through cache hierarchy
5. **Trace Advancement** - Next instruction is fetched from trace

**Sources:** [src/Processor.cpp:211-290](), [src/Processor.h:59-114]()

### Window Class

The `Window` class implements an out-of-order execution window that tracks pending instructions and manages retirement.

```mermaid
graph LR
    subgraph "Window Structure"
        Head["head<br/>Insert Point"]
        Tail["tail<br/>Retire Point"] 
        ReadyVec["ready_list[128]<br/>Instruction Status"]
        AddrVec["addr_list[128]<br/>Memory Addresses"]
    end
    
    subgraph "Operations"
        Insert["insert(ready, addr)"]
        Retire["retire() -> retired_count"]
        SetReady["set_ready(addr, mask)"]
        IsFull["is_full()"]
        IsEmpty["is_empty()"]
    end
    
    Head --> ReadyVec
    Tail --> ReadyVec
    Head --> AddrVec
    Tail --> AddrVec
    
    Insert --> Head
    Retire --> Tail
    SetReady --> ReadyVec
```

#### Window Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ipc` | 4 | Instructions per cycle limit |
| `depth` | 128 | Maximum window size |  
| `load` | Dynamic | Current occupancy |

**Sources:** [src/Processor.cpp:320-374](), [src/Processor.h:38-56]()

## Cache Hierarchy

```mermaid
graph TB
    subgraph "Cache Hierarchy Structure"
        CacheSys["CacheSystem<br/>Global Coordinator"]
        
        subgraph "Core 0 Private"
            L1_0["Cache L1<br/>Level::L1<br/>32KB 8-way"]
            L2_0["Cache L2<br/>Level::L2<br/>256KB 8-way"]
        end
        
        subgraph "Core N Private"
            L1_N["Cache L1<br/>Level::L1<br/>32KB 8-way"]
            L2_N["Cache L2<br/>Level::L2<br/>256KB 8-way"]
        end
        
        L3["Cache L3 (LLC)<br/>Level::L3<br/>8MB 8-way<br/>Shared"]
        
        MemIF["Memory Interface<br/>send_memory()"]
    end
    
    subgraph "Cache Components"
        CacheLines["map&lt;int, list&lt;Line&gt;&gt;<br/>cache_lines"]
        MSHR["vector&lt;pair&lt;addr, iterator&gt;&gt;<br/>mshr_entries"]
        RetryList["list&lt;Request&gt;<br/>retry_list"]
        Stats["Cache Statistics"]
    end
    
    L1_0 --> L2_0
    L1_N --> L2_N
    L2_0 --> L3
    L2_N --> L3
    L3 --> CacheSys
    CacheSys --> MemIF
    
    L1_0 --> CacheLines
    L1_0 --> MSHR
    L1_0 --> RetryList
    L1_0 --> Stats
```

**Sources:** [src/Cache.h:21-198](), [src/Cache.cpp:16-101]()

### Cache Class

The `Cache` class implements a configurable cache level with support for hierarchical organization, MSHR (Miss Status Holding Register) management, and coherence protocols.

#### Cache Configuration

| Parameter | L1 | L2 | L3 |
|-----------|----|----|----| 
| Size | 32KB | 256KB | 8MB |
| Associativity | 8-way | 8-way | 8-way |
| Block Size | 64B | 64B | 64B |
| MSHR Entries | 16 | 16 | 16 * cores |
| Latency | 4 cycles | 12 cycles | 31 cycles |

#### Cache Line Structure

```cpp
struct Line {
    long addr;      // Cache line address
    long tag;       // Address tag
    bool lock;      // Lock bit for pending requests  
    bool dirty;     // Dirty bit for writebacks
};
```

#### Request Processing Flow

1. **Hit Detection** - Check if request hits in cache using tag comparison
2. **MSHR Check** - For misses, check if already pending in MSHR
3. **Allocation** - Allocate cache line and MSHR entry
4. **Eviction** - If needed, evict victim using LRU policy
5. **Forward** - Send request to next level in hierarchy

**Sources:** [src/Cache.cpp:103-197](), [src/Cache.h:42-198]()

### CacheSystem Class

The `CacheSystem` class coordinates timing across the entire cache hierarchy and manages the interface to the memory system.

#### Timing Management

```mermaid
graph LR
    subgraph "Timing Queues"
        WaitList["wait_list<br/>pair&lt;time, Request&gt;<br/>Memory-bound Requests"]
        HitList["hit_list<br/>pair&lt;time, Request&gt;<br/>Cache Hit Completions"]
    end
    
    subgraph "Clock Management"
        ClkTick["clk++"]
        CheckWait["Check wait_list"]
        CheckHit["Check hit_list"]
        SendMem["send_memory()"]
        Callback["req.callback()"]
    end
    
    ClkTick --> CheckWait
    ClkTick --> CheckHit
    CheckWait --> WaitList
    CheckHit --> HitList
    WaitList --> SendMem
    HitList --> Callback
```

The `tick()` method processes both queues each cycle, sending ready requests to memory and completing cache hits by invoking callbacks.

**Sources:** [src/Cache.cpp:399-431](), [src/Cache.h:200-239]()

## Trace Processing

```mermaid
graph TD
    subgraph "Trace Format Support"
        UnfiltTrace["get_unfiltered_request()<br/>bubble_cnt addr R/W"]
        FiltTrace["get_filtered_request()<br/>bubble_cnt read_addr [write_addr]"]
        DRAMTrace["get_dramtrace_request()<br/>hex_addr R/W"]
    end
    
    subgraph "Trace Processing"
        FileRead["ifstream file"]
        LineParser["Line Parsing"]
        AddrExtract["Address Extraction"]  
        TypeDecode["Request Type Decode"]
        BubbleCnt["Bubble Count"]
    end
    
    subgraph "Request Generation"
        ReqCreate["Request(addr, type, callback, coreid)"]
        PageAlloc["memory.page_allocator()"]
        SendReq["send(Request)"]
    end
    
    FileRead --> LineParser
    LineParser --> AddrExtract
    LineParser --> TypeDecode  
    LineParser --> BubbleCnt
    
    UnfiltTrace --> ReqCreate
    FiltTrace --> ReqCreate
    DRAMTrace --> ReqCreate
    
    AddrExtract --> PageAlloc
    PageAlloc --> ReqCreate
    ReqCreate --> SendReq
```

### Trace Formats

The `Trace` class supports multiple trace formats:

1. **Unfiltered Format**: `bubble_count address R/W`
2. **Filtered Format**: `bubble_count read_addr [optional_write_addr]`  
3. **DRAM Trace Format**: `hex_address R/W`

When traces reach end-of-file, they automatically restart from the beginning if `expected_limit_insts` is configured, enabling long-running simulations.

**Sources:** [src/Processor.cpp:377-473](), [src/Processor.h:19-35]()

## Statistics and Performance Metrics

The processor system tracks comprehensive performance statistics:

### Core-Level Statistics

| Metric | Description |
|--------|-------------|
| `cpu_instructions_core_X` | Instructions issued per core |
| `record_cycs_core_X` | Cycles when limit reached |
| `memory_access_cycles_core_X` | Memory access latency |

### Cache-Level Statistics  

| Metric | Description |
|--------|-------------|
| `LX_cache_read_miss` | Read misses per level |
| `LX_cache_write_miss` | Write misses per level |
| `LX_cache_eviction` | Evictions per level |
| `LX_cache_mshr_hit` | MSHR hits per level |

### Processor-Level Statistics

| Metric | Description |
|--------|-------------|
| `cpu_cycles` | Total CPU cycles simulated |
| `ipc` | Instructions per cycle (aggregate) |

Statistics are automatically registered and updated during simulation, providing detailed insight into processor and cache behavior.

**Sources:** [src/Processor.cpp:46-50, 182-201](), [src/Cache.cpp:54-101]()

---

# Page: DRAM Standards

# DRAM Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/DDR4.cpp](src/DDR4.cpp)
- [src/DDR4.h](src/DDR4.h)
- [src/MemoryFactory.cpp](src/MemoryFactory.cpp)
- [src/MemoryFactory.h](src/MemoryFactory.h)

</details>



## Purpose and Scope

This document provides an overview of DRAM memory standard implementations in Ramulator. It covers the architecture for modeling different DRAM technologies, the factory pattern used for instantiation, and the common interfaces shared across all standards. For detailed implementation of specific standards, see [DDR Standards](#4.1), [Low Power Memory](#4.2), [High Performance Memory](#4.3), and [Advanced and Research Standards](#4.4). For memory system integration, see [Memory System Hierarchy](#2.2).

## DRAM Standard Architecture

Ramulator implements DRAM standards as template-compatible classes that provide standardized interfaces for timing, organization, commands, and state management. Each DRAM standard implements a common set of enums, data structures, and function objects that integrate with the `DRAM<T>` and `Controller<T>` template system.

### Standard Class Structure

```mermaid
classDiagram
    class DDR4 {
        +enum class Org
        +enum class Speed
        +enum class Level
        +enum class Command
        +enum class State
        +OrgEntry org_entry
        +SpeedEntry speed_entry
        +prereq[][] : function~Command~
        +rowhit[][] : function~bool~
        +timing[][] : vector~TimingEntry~
        +lambda[][] : function~void~
        +DDR4(Org, Speed)
        +init_speed()
        +init_prereq()
        +init_timing()
    }
    
    class MemoryFactory~T~ {
        +static create(Config, int) : MemoryBase*
        +static populate_memory(Config, T*, int, int) : Memory~T~*
        +static extend_channel_width(T*, int)
        +static validate(int, int, Config)
    }
    
    class Memory~T~ {
        +Memory(Config, vector~Controller~T~*~)
        +send(Request) : bool
        +tick()
    }
    
    class Controller~T~ {
        +Controller(Config, DRAM~T~*)
        +enqueue(Request) : bool
        +tick()
    }
    
    class DRAM~T~ {
        +DRAM(T*, Level)
        +decode(Command, vector~int~) : vector~int~
        +check(Command, vector~int~, long) : bool
        +update(Command, vector~int~, long)
    }
    
    MemoryFactory~T~ --> Memory~T~ : creates
    Memory~T~ --> Controller~T~ : contains
    Controller~T~ --> DRAM~T~ : manages
    DRAM~T~ --> DDR4 : uses spec
```

Sources: [src/DDR4.h:14-216](), [src/MemoryFactory.h:19-73]()

### Level Hierarchy

All DRAM standards implement a hierarchical organization structure through the `Level` enum that defines the physical hierarchy from channels down to individual memory cells.

```mermaid
graph TD
    Channel["Level::Channel<br/>Physical Channel"] --> Rank["Level::Rank<br/>Memory Rank"]
    Rank --> BankGroup["Level::BankGroup<br/>Bank Group<br/>(DDR4 specific)"]
    BankGroup --> Bank["Level::Bank<br/>Memory Bank"]
    Bank --> Row["Level::Row<br/>Row/Page"]
    Row --> Column["Level::Column<br/>Column/Word"]
    
    subgraph "DDR4 Example"
        Ch0["Channel 0"] --> R0["Rank 0"]
        R0 --> BG0["BankGroup 0"]
        BG0 --> B0["Bank 0"]
        B0 --> Row0["Row 32768"]
        Row0 --> Col0["Column 1024"]
    end
    
    subgraph "Level Scope Mapping"
        ACT["Command::ACT<br/>scope = Level::Row"]
        RD["Command::RD<br/>scope = Level::Column"]
        REF["Command::REF<br/>scope = Level::Rank"]
    end
```

Sources: [src/DDR4.h:26-29](), [src/DDR4.h:48-52]()

## Command System

DRAM standards define a common command interface that maps memory operations to physical DRAM commands with associated timing constraints and prerequisites.

### Command Types and State Transitions

```mermaid
stateDiagram-v2
    [*] --> PowerUp
    PowerUp --> Closed : initialization
    
    Closed --> Opened : ACT (activate row)
    Opened --> Closed : PRE (precharge)
    Opened --> Opened : RD/WR (if row hit)
    Opened --> Closed : RDA/WRA (read/write with auto-precharge)
    
    PowerUp --> ActPowerDown : PDE (with open banks)
    PowerUp --> PrePowerDown : PDE (all banks closed)
    ActPowerDown --> PowerUp : PDX
    PrePowerDown --> PowerUp : PDX
    
    PowerUp --> SelfRefresh : SRE
    SelfRefresh --> PowerUp : SRX
    
    note right of Opened : Row buffer hit:<br/>RD/WR to same row
    note left of Closed : Row buffer miss:<br/>requires ACT first
```

Sources: [src/DDR4.h:34-40](), [src/DDR4.h:101-106]()

### Command Prerequisites and Timing

The prerequisite system ensures commands are issued in the correct order and with proper timing constraints.

```mermaid
graph LR
    subgraph "Read Request Flow"
        ReadReq["Request::Type::READ"] --> RD["Command::RD"]
        RD --> PrereqCheck["prereq[Level::Bank][RD]"]
        PrereqCheck --> ACT["Command::ACT<br/>(if bank closed)"]
        PrereqCheck --> DirectRD["Direct RD<br/>(if row hit)"]
        ACT --> DelayedRD["Command::RD<br/>(after nRCD delay)"]
    end
    
    subgraph "Timing Constraints"
        CmdA["Command A"] --> TimingCheck["timing[level][cmd_a]"]
        TimingCheck --> CmdB["Command B<br/>(after timing delay)"]
        TimingCheck --> Constraint["TimingEntry:<br/>- cmd: target command<br/>- dist: distance requirement<br/>- val: timing value<br/>- sibling: cross-rank"]
    end
```

Sources: [src/DDR4.cpp:117-171](), [src/DDR4.h:123-130]()

## Factory Pattern Implementation

The `MemoryFactory<T>` template provides a standardized way to instantiate and configure different DRAM standards with validation and channel width extension.

### Factory Creation Flow

```mermaid
flowchart TD
    Config["Config Object<br/>channels, ranks, org, speed"] --> Factory["MemoryFactory&lt;T&gt;::create()"]
    Factory --> Validate["validate(channels, ranks, config)"]
    Validate --> Extract["Extract org_name, speed_name"]
    Extract --> Instantiate["new T(org_name, speed_name)"]
    Instantiate --> Extend["extend_channel_width(spec, cacheline)"]
    Extend --> Populate["populate_memory(config, spec, channels, ranks)"]
    
    Populate --> CreateChannels["for each channel:<br/>new DRAM&lt;T&gt;(spec, Level::Channel)"]
    CreateChannels --> CreateControllers["new Controller&lt;T&gt;(config, channel)"]
    CreateControllers --> CreateMemory["new Memory&lt;T&gt;(config, controllers)"]
    CreateMemory --> MemoryBase["return MemoryBase*"]
    
    subgraph "Specialized Factories"
        WideIO2Factory["MemoryFactory&lt;WideIO2&gt;"]
        SALPFactory["MemoryFactory&lt;SALP&gt;"]
        DefaultFactory["MemoryFactory&lt;T&gt; default"]
    end
```

Sources: [src/MemoryFactory.h:57-72](), [src/MemoryFactory.h:36-51]()

## Organization and Speed Configuration

Each DRAM standard defines organization and speed tables that specify physical characteristics and timing parameters.

### Organization Configuration

| Organization | Size | Data Width | BankGroups | Banks | Rows | Columns |
|--------------|------|------------|------------|-------|------|---------|
| `DDR4_2Gb_x4` | 2Gb | 4-bit | 4 | 4 | 32K | 1K |
| `DDR4_4Gb_x8` | 4Gb | 8-bit | 4 | 4 | 32K | 1K |
| `DDR4_8Gb_x16` | 8Gb | 16-bit | 2 | 4 | 64K | 1K |

### Speed Grades and Timing

```mermaid
graph LR
    subgraph "Speed Configuration"
        SpeedEnum["Speed Enum<br/>DDR4_3200"] --> SpeedTable["speed_table[int(Speed)]"]
        SpeedTable --> SpeedEntry["SpeedEntry:<br/>rate: 3200<br/>freq: 1600 MHz<br/>tCK: 0.625ns<br/>nCL: 22<br/>nRCD: 22<br/>nRP: 22"]
    end
    
    subgraph "Dynamic Timing Calculation"
        InitSpeed["init_speed()"] --> Tables["Lookup Tables:<br/>RRDS_TABLE<br/>RRDL_TABLE<br/>FAW_TABLE<br/>RFC_TABLE"]
        Tables --> Calculate["Calculate based on:<br/>- Speed grade<br/>- Memory density<br/>- Data width"]
        Calculate --> UpdateEntry["Update SpeedEntry<br/>with calculated values"]
    end
```

Sources: [src/DDR4.h:144-152](), [src/DDR4.h:179-201](), [src/DDR4.cpp:55-114]()

## Supported DRAM Standards

Ramulator supports multiple categories of DRAM standards, each implemented as template-compatible classes:

| Category | Standards | Key Features |
|----------|-----------|--------------|
| **DDR Standards** | DDR3, DDR4 | Mainstream desktop/server memory |
| **Low Power** | LPDDR3, LPDDR4 | Mobile and embedded applications |
| **High Performance** | HBM, GDDR5 | Graphics and HPC workloads |
| **Research Standards** | SALP, STTMRAM, PCM, TLDRAM | Advanced memory technologies |

### Standard Interface Compatibility

All DRAM standards implement the following interface requirements:

- `Level` enum defining memory hierarchy
- `Command` enum with timing scope mapping  
- `State` enum for bank and rank states
- `Org` and `Speed` enums with lookup tables
- Prerequisite functions: `prereq[level][command]`
- Timing constraints: `timing[level][command]`
- State update functions: `lambda[level][command]`
- Row hit detection: `rowhit[level][command]`

Sources: [src/MemoryFactory.cpp:1-81](), [src/DDR4.h:115-134]()

## Integration Points

DRAM standards integrate with the broader Ramulator architecture through several key interfaces:

- **Template Compatibility**: All standards work with `DRAM<T>`, `Controller<T>`, and `Memory<T>` templates
- **Request Translation**: `translate[]` array maps `Request::Type` to DRAM commands
- **Factory Pattern**: `MemoryFactory<T>` provides standardized instantiation
- **Configuration System**: Integration with `Config` class for parameter specification
- **Statistics Framework**: Automatic registration of timing and performance metrics

For implementation details of specific DRAM standards, see the child pages [DDR Standards](#4.1), [Low Power Memory](#4.2), [High Performance Memory](#4.3), and [Advanced and Research Standards](#4.4). For the factory system details, see [Memory Factory System](#4.5).

Sources: [src/DDR4.h:109-112](), [src/MemoryFactory.h:36-51]()

---

# Page: DDR Standards

# DDR Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ALDRAM.cpp](src/ALDRAM.cpp)
- [src/DDR3.cpp](src/DDR3.cpp)
- [src/DDR4.cpp](src/DDR4.cpp)
- [src/DDR4.h](src/DDR4.h)
- [src/GDDR5.cpp](src/GDDR5.cpp)

</details>



This document covers the implementation of standard DDR (Double Data Rate) SDRAM memory technologies in Ramulator, specifically focusing on DDR3 and DDR4 standards. These form the foundation of mainstream DRAM simulation in the system.

For low-power DDR variants (LPDDR3/4), see [Low Power Memory](#4.2). For high-bandwidth memory technologies (HBM, GDDR5), see [High Performance Memory](#4.3). For advanced research memory standards, see [Advanced and Research Standards](#4.4).

## DDR Standard Architecture

DDR standards in Ramulator follow a common architectural pattern implemented through template-based C++ classes. Each standard defines organization hierarchies, speed parameters, command sets, timing constraints, and state machines.

### Class Structure

```mermaid
classDiagram
    class DDR3 {
        +standard_name: string
        +org_table: OrgEntry[]
        +speed_table: SpeedEntry[]
        +timing: TimingEntry[][]
        +prereq: function[][]
        +init_speed()
        +init_timing()
        +init_prereq()
    }
    
    class DDR4 {
        +standard_name: string
        +org_table: OrgEntry[]
        +speed_table: SpeedEntry[]
        +timing: TimingEntry[][]
        +prereq: function[][]
        +refresh_mode: RefreshMode
        +init_speed()
        +init_timing()
        +init_prereq()
    }
    
    class DRAM_T {
        +state: State
        +row_state: map
        +children: DRAM*[]
    }
    
    DDR3 --> DRAM_T : "configures"
    DDR4 --> DRAM_T : "configures"
```

Sources: [src/DDR3.cpp:10-11](), [src/DDR4.cpp:11-12](), [src/DDR4.h:14-25]()

### Memory Hierarchy Levels

DDR standards define hierarchical organization levels that map to physical DRAM structure:

```mermaid
graph TD
    Channel["Channel<br/>Physical Interface"] --> Rank["Rank<br/>Collection of Chips"]
    Rank --> BankGroup["Bank Group<br/>(DDR4 only)"]
    Rank --> Bank["Bank<br/>(DDR3)"]
    BankGroup --> BankDDR4["Bank<br/>(DDR4)"]
    Bank --> Row["Row<br/>Activated Page"]
    BankDDR4 --> RowDDR4["Row<br/>Activated Page"]
    Row --> Column["Column<br/>Data Access Point"]
    RowDDR4 --> ColumnDDR4["Column<br/>Data Access Point"]
    
    class Channel,Rank,BankGroup,Bank,BankDDR4,Row,RowDDR4,Column,ColumnDDR4 fill:none
```

Sources: [src/DDR3.h:26-29](), [src/DDR4.h:26-29]()

## DDR3 Implementation

DDR3 represents the third generation of DDR SDRAM, implemented in the `DDR3` class with a simpler bank organization compared to DDR4.

### Organization Structure

DDR3 uses a four-level hierarchy: Channel → Rank → Bank → Row → Column.

| Level | DDR3 Structure | Count Range |
|-------|---------------|-------------|
| Channel | Physical interface | Configurable |
| Rank | Chip collection | 1-8 typical |
| Bank | Memory bank | 8 banks |
| Row | Page buffer | 8K-64K rows |
| Column | Data width | 1K-2K columns |

The organization is defined through enum values and lookup tables:

```cpp
enum class Org : int {
    DDR3_512Mb_x4, DDR3_512Mb_x8, DDR3_512Mb_x16,
    DDR3_1Gb_x4,   DDR3_1Gb_x8,   DDR3_1Gb_x16,
    // ... additional configurations
};
```

Sources: [src/DDR3.cpp:13-19](), [src/DDR3.cpp:31-42]()

### Speed Grades

DDR3 supports multiple speed grades with different timing parameters:

| Speed Grade | Data Rate (MT/s) | CAS Latency Range |
|-------------|------------------|-------------------|
| DDR3-800 | 800 | 5-6 |
| DDR3-1066 | 1066 | 6-8 |
| DDR3-1333 | 1333 | 9-10 |
| DDR3-1600 | 1600 | 10-12 |
| DDR3-1866 | 1866 | 12-14 |
| DDR3-2133 | 2133 | 14-16 |

Sources: [src/DDR3.cpp:21-28](), [src/DDR3.cpp:57-91]()

## DDR4 Implementation

DDR4 introduces bank groups as an additional hierarchy level and supports higher speeds with improved power efficiency.

### Bank Group Architecture

DDR4's key innovation is the bank group structure that enables higher parallelism:

```mermaid
graph TB
    subgraph "DDR4 Organization"
        Channel --> Rank
        Rank --> BG1["Bank Group 0"]
        Rank --> BG2["Bank Group 1"] 
        Rank --> BG3["Bank Group 2"]
        Rank --> BG4["Bank Group 3"]
        BG1 --> B1["Bank 0"]
        BG1 --> B2["Bank 1"]
        BG2 --> B3["Bank 2"]
        BG2 --> B4["Bank 3"]
        BG3 --> B5["Bank 4"]
        BG3 --> B6["Bank 5"]
        BG4 --> B7["Bank 6"]
        BG4 --> B8["Bank 7"]
    end
```

Sources: [src/DDR4.h:26-29](), [src/DDR4.cpp:366-384]()

### Enhanced Command Set

DDR4 implements timing constraints at both bank and bank group levels:

```mermaid
graph LR
    subgraph "Timing Levels"
        ChannelLevel["Channel Level<br/>nBL constraints"]
        RankLevel["Rank Level<br/>nCCDS, nCCDL"]  
        BankGroupLevel["Bank Group Level<br/>nCCDL, nRRDL"]
        BankLevel["Bank Level<br/>nRCD, nRP, nRAS"]
    end
    
    Command["DRAM Command"] --> ChannelLevel
    Command --> RankLevel
    Command --> BankGroupLevel
    Command --> BankLevel
```

Sources: [src/DDR4.cpp:251-404](), [src/DDR4.h:122-133]()

### Refresh Modes

DDR4 supports multiple refresh modes for different temperature conditions:

| Refresh Mode | Multiplier | Use Case |
|--------------|------------|----------|
| Refresh_1X | 1x | Normal operation |
| Refresh_2X | 2x | Extended temperature |
| Refresh_4X | 4x | High temperature |

Sources: [src/DDR4.h:168-175](), [src/DDR4.cpp:70-83]()

## Organization and Speed Parameters

### Organization Entries

Both DDR3 and DDR4 use `OrgEntry` structures to define physical organization:

```cpp
struct OrgEntry {
    int size;        // Chip size in Mb
    int dq;          // Data width (x4, x8, x16)
    int count[int(Level::MAX)];  // Count at each level
};
```

### Speed Entries

Speed characteristics are captured in `SpeedEntry` structures:

```cpp
struct SpeedEntry {
    int rate;        // Data rate (MT/s)
    double freq, tCK; // Frequency and clock period
    int nCL, nRCD, nRP, nCWL;  // Basic timing parameters
    int nRAS, nRC;   // Row timing
    int nRFC, nREFI; // Refresh timing
    // ... additional timing parameters
};
```

Sources: [src/DDR4.h:144-152](), [src/DDR4.h:179-201]()

## Command Set and Timing

### Core Commands

DDR standards implement a common set of DRAM commands:

| Command | Scope | Purpose |
|---------|--------|---------|
| `ACT` | Row | Activate row (open page) |
| `PRE` | Bank | Precharge bank (close page) |
| `PREA` | Rank | Precharge all banks |
| `RD` | Column | Read data |
| `WR` | Column | Write data |
| `RDA` | Column | Read with auto-precharge |
| `WRA` | Column | Write with auto-precharge |
| `REF` | Rank | Refresh operation |

Sources: [src/DDR4.h:34-40](), [src/DDR3.cpp:94-147]()

### Timing Constraint System

Timing constraints are enforced through multi-dimensional arrays that specify minimum delays between command pairs:

```mermaid
graph TD
    Command1["Source Command"] --> TimingCheck["Timing Constraint Check"]
    Command2["Target Command"] --> TimingCheck
    Level["Hierarchy Level"] --> TimingCheck
    TimingCheck --> Delay["Minimum Delay (cycles)"]
    
    subgraph "Constraint Types"
        SameLevel["Same Level<br/>(e.g., Bank to Bank)"]
        SiblingLevel["Sibling Level<br/>(e.g., Rank to Rank)"]
    end
```

The timing system uses `TimingEntry` structures:

```cpp
struct TimingEntry {
    Command cmd;    // Target command
    int dist;       // Distance constraint
    int val;        // Timing value (cycles)
    bool sibling;   // Sibling constraint flag
};
```

Sources: [src/DDR4.h:123-130](), [src/DDR4.cpp:246-404]()

### Prerequisite System

Before executing commands, the prerequisite system ensures proper DRAM state transitions:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Opened : ACT command
    Opened --> Closed : PRE command
    Opened --> Opened : RD/WR (same row)
    Opened --> Closed : RDA/WRA
    Closed --> PowerDown : PDE
    PowerDown --> Closed : PDX
    Closed --> SelfRefresh : SRE
    SelfRefresh --> Closed : SRX
```

Sources: [src/DDR4.cpp:117-171](), [src/DDR3.cpp:94-147]()

## State Machine

### DRAM States

DDR standards define a comprehensive state machine for DRAM operation:

| State | Description | Valid Transitions |
|-------|-------------|-------------------|
| `Closed` | Bank precharged | ACT, PDE, SRE |
| `Opened` | Row activated | RD, WR, PRE, RDA, WRA |
| `PowerUp` | Normal operation | All commands |
| `ActPowerDown` | Power-down with open rows | PDX |
| `PrePowerDown` | Power-down with closed banks | PDX |
| `SelfRefresh` | Self-refresh mode | SRX |

### Row Hit Detection

The system tracks open rows for performance optimization:

```cpp
// Row hit check function
rowhit[int(Level::Bank)][int(Command::RD)] = [] (DRAM<DDR4>* node, Command cmd, int id) {
    switch (int(node->state)) {
        case int(State::Closed): return false;
        case int(State::Opened):
            if (node->row_state.find(id) != node->row_state.end())
                return true;
            return false;
        default: assert(false);
    }
};
```

Sources: [src/DDR4.h:100-106](), [src/DDR4.cpp:174-189](), [src/DDR4.cpp:205-243]()

---

# Page: Low Power Memory

# Low Power Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/LPDDR3.cpp](src/LPDDR3.cpp)
- [src/LPDDR4.cpp](src/LPDDR4.cpp)
- [src/TLDRAM.cpp](src/TLDRAM.cpp)
- [src/TLDRAM.h](src/TLDRAM.h)

</details>



This document covers the implementation of Low Power Double Data Rate (LPDDR) memory standards in Ramulator, specifically LPDDR3 and LPDDR4. These standards are designed for mobile and battery-powered devices where power efficiency is critical. The implementations provide accurate timing models, power state management, and specialized commands for low power operation.

For information about standard DDR memory implementations, see [DDR Standards](#4.1). For high-bandwidth memory standards, see [High Performance Memory](#4.3).

## LPDDR Standards Overview

Ramulator implements two major low power memory standards through dedicated classes that follow the standard DRAM template architecture. Both standards share common low power features while providing generation-specific optimizations.

```mermaid
graph TD
    subgraph "LPDDR Standard Classes"
        LPDDR3["LPDDR3<br/>Mobile DDR3<br/>Low Power Variant"]
        LPDDR4["LPDDR4<br/>Mobile DDR4<br/>Advanced Low Power"]
    end
    
    subgraph "Common DRAM Framework"
        DRAM["DRAM&lt;T&gt;<br/>Base Template"]
        Controller["Controller&lt;T&gt;<br/>Memory Controller"]
        Memory["Memory&lt;T&gt;<br/>System Interface"]
    end
    
    subgraph "Power Management Features"
        PowerDown["Power Down States<br/>ActPowerDown, PrePowerDown"]
        SelfRefresh["Self Refresh<br/>Deep Sleep Mode"]
        PerBankRefresh["Per-Bank Refresh<br/>REFPB Command"]
        AutoPrecharge["Auto-Precharge<br/>RDA, WRA Commands"]
    end
    
    LPDDR3 --> DRAM
    LPDDR4 --> DRAM
    DRAM --> Controller
    Controller --> Memory
    
    LPDDR3 --> PowerDown
    LPDDR3 --> SelfRefresh
    LPDDR3 --> PerBankRefresh
    LPDDR3 --> AutoPrecharge
    
    LPDDR4 --> PowerDown
    LPDDR4 --> SelfRefresh
    LPDDR4 --> PerBankRefresh
    LPDDR4 --> AutoPrecharge
```

Sources: [src/LPDDR3.cpp:11-12](), [src/LPDDR4.cpp:11-12]()

## LPDDR3 Implementation

The `LPDDR3` class provides a complete implementation of the LPDDR3 standard with mobile-optimized timing parameters and power management capabilities.

### Organization and Speed Options

LPDDR3 supports multiple density and width configurations optimized for mobile devices:

| Density | x16 Width | x32 Width |
|---------|-----------|-----------|
| 4Gb | LPDDR3_4Gb_x16 | LPDDR3_4Gb_x32 |
| 6Gb | LPDDR3_6Gb_x16 | LPDDR3_6Gb_x32 |
| 8Gb | LPDDR3_8Gb_x16 | LPDDR3_8Gb_x32 |
| 12Gb | LPDDR3_12Gb_x16 | LPDDR3_12Gb_x32 |
| 16Gb | LPDDR3_16Gb_x16 | LPDDR3_16Gb_x32 |

Speed grades range from 1333 MT/s to 2133 MT/s, balancing performance with power efficiency:

```mermaid
graph LR
    subgraph "LPDDR3 Speed Grades"
        S1333["LPDDR3_1333<br/>1333 MT/s"]
        S1600["LPDDR3_1600<br/>1600 MT/s"]
        S1866["LPDDR3_1866<br/>1866 MT/s"]
        S2133["LPDDR3_2133<br/>2133 MT/s"]
    end
    
    S1333 --> S1600
    S1600 --> S1866
    S1866 --> S2133
```

Sources: [src/LPDDR3.cpp:14-20](), [src/LPDDR3.cpp:22-27]()

### Command Set and Power Management

LPDDR3 implements specialized commands for power efficiency:

```mermaid
graph TD
    subgraph "Memory Access Commands"
        RD["RD<br/>Read"]
        WR["WR<br/>Write"]
        RDA["RDA<br/>Read with Auto-Precharge"]
        WRA["WRA<br/>Write with Auto-Precharge"]
    end
    
    subgraph "Row Management Commands"
        ACT["ACT<br/>Activate"]
        PRE["PRE<br/>Precharge"]
        PRA["PRA<br/>Precharge All"]
    end
    
    subgraph "Power Management Commands"
        PD["PD<br/>Power Down Entry"]
        PDX["PDX<br/>Power Down Exit"]
        SREF["SREF<br/>Self Refresh Entry"]
        SREFX["SREFX<br/>Self Refresh Exit"]
    end
    
    subgraph "Refresh Commands"
        REF["REF<br/>All Bank Refresh"]
        REFPB["REFPB<br/>Per Bank Refresh"]
    end
    
    RD --> RDA
    WR --> WRA
    ACT --> PRE
    PRE --> PRA
    PD --> PDX
    SREF --> SREFX
    REF --> REFPB
```

Sources: [src/LPDDR3.h:38-47](), [src/LPDDR3.cpp:137-154]()

## LPDDR4 Implementation

The `LPDDR4` class represents the next generation of low power memory with enhanced performance and additional power optimization features.

### Enhanced Organization Options

LPDDR4 focuses on higher densities with x16 width configurations:

```mermaid
graph TB
    subgraph "LPDDR4 Organizations"
        Org1["LPDDR4_4Gb_x16<br/>4Gb x16 width"]
        Org2["LPDDR4_6Gb_x16<br/>6Gb x16 width"]  
        Org3["LPDDR4_8Gb_x16<br/>8Gb x16 width"]
    end
    
    subgraph "Speed Grades"
        Speed1["LPDDR4_1600<br/>1600 MT/s"]
        Speed2["LPDDR4_2400<br/>2400 MT/s"]
        Speed3["LPDDR4_3200<br/>3200 MT/s"]
    end
    
    Org1 --> Speed1
    Org2 --> Speed2  
    Org3 --> Speed3
```

Sources: [src/LPDDR4.cpp:14-18](), [src/LPDDR4.cpp:20-24]()

### Refresh Mode Management

LPDDR4 introduces configurable refresh modes for power optimization:

```mermaid
graph LR
    subgraph "LPDDR4 Refresh Modes"
        RefreshNormal["Normal Mode<br/>Standard Refresh Rate"]
        RefreshHalf["Half Rate Mode<br/>Reduced Refresh"]
        RefreshQuarter["Quarter Rate Mode<br/>Minimal Refresh"]
    end
    
    RefreshNormal --> RefreshHalf
    RefreshHalf --> RefreshQuarter
```

The refresh interval (REFI) is dynamically calculated based on the selected mode and speed grade.

Sources: [src/LPDDR4.cpp:69-73](), [src/LPDDR4.cpp:96]()

## Power State Management

Both LPDDR3 and LPDDR4 implement sophisticated power state machines to minimize energy consumption during idle periods.

### Power States

```mermaid
stateDiagram-v2
    [*] --> PowerUp
    PowerUp --> ActPowerDown: PD (with open banks)
    PowerUp --> PrePowerDown: PD (all banks closed)
    PowerUp --> SelfRefresh: SREF
    
    ActPowerDown --> PowerUp: PDX
    PrePowerDown --> PowerUp: PDX
    
    SelfRefresh --> PowerUp: SREFX
    
    ActPowerDown --> SelfRefresh: PDX then SREF
    PrePowerDown --> SelfRefresh: PDX then SREF
```

### Power Management Implementation

The power state transitions are managed through lambda functions that update the DRAM node state:

```mermaid
graph TD
    subgraph "Power Down Logic"
        PDEntry["PD Command<br/>Power Down Entry"]
        StateCheck["Check Bank States<br/>All Closed?"]
        ActPD["ActPowerDown<br/>Banks Open"]
        PrePD["PrePowerDown<br/>Banks Closed"]
    end
    
    subgraph "Self Refresh Logic"
        SREFEntry["SREF Command<br/>Self Refresh Entry"]
        SREFState["SelfRefresh State<br/>Deep Sleep"]
        SREFExit["SREFX Command<br/>Exit Self Refresh"]
    end
    
    PDEntry --> StateCheck
    StateCheck --> ActPD
    StateCheck --> PrePD
    
    SREFEntry --> SREFState
    SREFState --> SREFExit
```

Sources: [src/LPDDR3.cpp:210-224](), [src/LPDDR4.cpp:209-223]()

## Timing Parameter Management

Both LPDDR standards implement dynamic timing parameter calculation based on density and speed grade combinations.

### LPDDR3 Timing Tables

The timing parameters are calculated using lookup tables that consider both memory density and operating frequency:

```mermaid
graph TB
    subgraph "Timing Parameter Calculation"
        SpeedGrade["Speed Grade<br/>1333-2133 MT/s"]
        Density["Memory Density<br/>4Gb-8Gb"]
        
        RFCTable["RFC Lookup Tables<br/>RFCPB_TABLE, RFCAB_TABLE"]
        XSRTable["Exit Self Refresh<br/>XSR_TABLE"]
        
        TimingParams["Final Timing Parameters<br/>nRFCpb, nRFCab, nXSR"]
    end
    
    SpeedGrade --> RFCTable
    Density --> RFCTable
    RFCTable --> TimingParams
    
    SpeedGrade --> XSRTable
    Density --> XSRTable
    XSRTable --> TimingParams
```

Sources: [src/LPDDR3.cpp:59-94]()

### LPDDR4 Enhanced Timing

LPDDR4 adds refresh interval (REFI) management based on refresh modes:

```mermaid
graph LR
    subgraph "LPDDR4 Timing Calculation"
        RefreshMode["Refresh Mode<br/>Normal/Half/Quarter"]
        SpeedRate["Speed Rate<br/>1600/2400/3200"]
        
        REFICalc["REFI Calculation<br/>REFI_TABLE lookup"]
        RFCCalc["RFC Calculation<br/>RFCPB/RFCAB tables"]
        
        FinalTiming["Final Parameters<br/>nREFI, nRFCpb, nRFCab"]
    end
    
    RefreshMode --> REFICalc
    SpeedRate --> REFICalc
    SpeedRate --> RFCCalc
    
    REFICalc --> FinalTiming
    RFCCalc --> FinalTiming
```

Sources: [src/LPDDR4.cpp:57-98]()

## Integration with Ramulator Framework

The LPDDR implementations integrate seamlessly with Ramulator's template-based architecture through the standard DRAM interface.

### Template Instantiation

```mermaid
graph TD
    subgraph "Factory Creation"
        MemoryFactory["MemoryFactory&lt;T&gt;<br/>Standard Selection"]
        ConfigParser["Configuration Parser<br/>LPDDR3/4 Detection"]
    end
    
    subgraph "Template Instantiation"
        LPDDR3Template["DRAM&lt;LPDDR3&gt;<br/>Template Instance"]
        LPDDR4Template["DRAM&lt;LPDDR4&gt;<br/>Template Instance"]
        
        Controller3["Controller&lt;LPDDR3&gt;<br/>Memory Controller"]
        Controller4["Controller&lt;LPDDR4&gt;<br/>Memory Controller"]
    end
    
    ConfigParser --> MemoryFactory
    MemoryFactory --> LPDDR3Template
    MemoryFactory --> LPDDR4Template
    
    LPDDR3Template --> Controller3
    LPDDR4Template --> Controller4
```

### Command Processing Flow

Both LPDDR standards follow the standard command processing pipeline with power-aware optimizations:

```mermaid
graph LR
    subgraph "Request Processing"
        Request["Memory Request<br/>RD/WR/REF"]
        Prereq["Prerequisite Check<br/>Power State Aware"]
        StateUpdate["State Update<br/>Lambda Functions"]
        TimingCheck["Timing Constraints<br/>Power-Optimized"]
    end
    
    Request --> Prereq
    Prereq --> StateUpdate
    StateUpdate --> TimingCheck
```

Sources: [src/LPDDR3.cpp:29-40](), [src/LPDDR4.cpp:26-37]()

The LPDDR implementations provide comprehensive support for mobile and low-power applications while maintaining full compatibility with Ramulator's simulation framework. The power management features, specialized command sets, and optimized timing parameters enable accurate modeling of modern mobile memory subsystems.

---

# Page: High Performance Memory

# High Performance Memory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ALDRAM.cpp](src/ALDRAM.cpp)
- [src/DDR3.cpp](src/DDR3.cpp)
- [src/GDDR5.cpp](src/GDDR5.cpp)
- [src/HBM.cpp](src/HBM.cpp)
- [src/HBM.h](src/HBM.h)

</details>



This document covers the implementation of high-bandwidth memory standards in Ramulator, specifically HBM (High Bandwidth Memory) and GDDR5. These memory technologies are designed for applications requiring extreme memory bandwidth, such as graphics processing and high-performance computing. For standard DDR memory implementations, see [DDR Standards](#4.1). For low-power variants, see [Low Power Memory](#4.2).

## Overview

Ramulator implements two primary high-performance memory standards optimized for bandwidth-intensive applications:

- **HBM (High Bandwidth Memory)**: 3D-stacked memory with wide interfaces and high bandwidth
- **GDDR5**: Graphics-oriented memory with high data rates and specialized timing

Both standards extend the core DRAM simulation framework with specialized organization structures, timing parameters, and command sets tailored for high-bandwidth scenarios.

## HBM (High Bandwidth Memory) Implementation

### HBM Class Structure

```mermaid
graph TB
    subgraph "HBM Class Implementation"
        HBMClass["HBM<br/>src/HBM.h"]
        OrgEnum["enum Org<br/>HBM_1Gb, HBM_2Gb, HBM_4Gb"]
        SpeedEnum["enum Speed<br/>HBM_1Gbps"]
        LevelEnum["enum Level<br/>Channel, Rank, BankGroup, Bank, Row, Column"]
    end
    
    subgraph "Organization Parameters"
        OrgTable["org_table[]<br/>Size, DQ width, Level counts"]
        SpeedTable["speed_table[]<br/>Timing parameters"]
        ChannelWidth["channel_width = 128"]
        PrefetchSize["prefetch_size = 4"]
    end
    
    subgraph "Command Set"
        BasicCmds["ACT, PRE, PREA<br/>RD, WR, RDA, WRA"]
        RefreshCmds["REF, REFSB"]
        PowerCmds["PDE, PDX, SRE, SRX"]
    end
    
    subgraph "DRAM Integration"
        DRAMTemplate["DRAM&lt;HBM&gt;"]
        Controller["Controller&lt;HBM&gt;"]
        Memory["Memory&lt;HBM, Controller&gt;"]
    end
    
    HBMClass --> OrgEnum
    HBMClass --> SpeedEnum
    HBMClass --> LevelEnum
    OrgEnum --> OrgTable
    SpeedEnum --> SpeedTable
    HBMClass --> BasicCmds
    HBMClass --> RefreshCmds
    HBMClass --> PowerCmds
    HBMClass --> DRAMTemplate
    DRAMTemplate --> Controller
    Controller --> Memory
```

The `HBM` class implements a 6-level memory hierarchy with bank groups providing additional parallelism. The organization table defines three density options with consistent 128-bit channel width.

Sources: [src/HBM.h:14-197](), [src/HBM.cpp:24-40]()

### HBM Organization and Timing

| Parameter | HBM_1Gb | HBM_2Gb | HBM_4Gb |
|-----------|---------|---------|---------|
| Size (MB) | 1024 | 2048 | 4096 |
| Data Width | 128 bits | 128 bits | 128 bits |
| Bank Groups | 4 | 4 | 4 |
| Banks per BG | 2 | 2 | 4 |
| Rows | 8192 | 16384 | 16384 |
| Columns | 128 | 128 | 128 |

The HBM implementation includes specialized timing parameters optimized for 3D-stacked operation:

```mermaid
graph LR
    subgraph "HBM Timing Categories"
        CAS["CAS Timing<br/>nCL=7, nCWL=4<br/>nCCDS=2, nCCDL=3"]
        RAS["RAS Timing<br/>nRAS=17, nRC=24<br/>nRRDS=4, nRRDL=5"]
        Refresh["Refresh Timing<br/>nRFC: 55/80/130<br/>nREFI1B: 64/128/256"]
        Power["Power Timing<br/>nPD=5, nXP=5<br/>nCKESR=5, nXS=60/85/135"]
    end
    
    CAS --> BankGroup["Bank Group<br/>nCCDL enforcement"]
    RAS --> FAW["nFAW=20<br/>Four-activation window"]
    Refresh --> PerBank["REFSB<br/>Per-bank refresh"]
```

Sources: [src/HBM.h:170-186](), [src/HBM.cpp:51-77]()

### HBM Command Processing

HBM supports both traditional rank-level refresh (`REF`) and per-bank refresh (`REFSB`) for improved efficiency:

```mermaid
graph TD
    subgraph "HBM Refresh Strategies"
        RefReq["Refresh Request"]
        RefChoice{"Refresh Type?"}
        RankRef["REF Command<br/>All banks precharged"]
        BankRef["REFSB Command<br/>Individual bank"]
    end
    
    subgraph "Command Prerequisites"
        REFPrereq["REF Prerequisites<br/>All banks closed"]
        REFSBPrereq["REFSB Prerequisites<br/>Target bank closed"]
        PreCheck["prereq functions<br/>src/HBM.cpp:106-118"]
    end
    
    RefReq --> RefChoice
    RefChoice -->|"Rank-level"| RankRef
    RefChoice -->|"Bank-level"| BankRef
    RankRef --> REFPrereq
    BankRef --> REFSBPrereq
    REFPrereq --> PreCheck
    REFSBPrereq --> PreCheck
```

Sources: [src/HBM.cpp:106-139](), [src/HBM.cpp:356-360]()

## GDDR5 Implementation

### GDDR5 Class Structure

```mermaid
graph TB
    subgraph "GDDR5 Class Implementation"
        GDDR5Class["GDDR5<br/>src/GDDR5.cpp"]
        OrgTypes["Organization Types<br/>512Mb-8Gb x16/x32"]
        SpeedGrades["Speed Grades<br/>4000-7000 Mbps"]
        Levels["Level Hierarchy<br/>Ch, Ra, Bg, Ba, Ro, Co"]
    end
    
    subgraph "GDDR5 Characteristics"
        FixedRank["Fixed single rank<br/>assert(rank == 1)"]
        BankGroups["Bank Groups<br/>Enhanced parallelism"]
        HighSpeed["High data rates<br/>4-7 Gbps"]
    end
    
    subgraph "Specialized Timing"
        ActivationWindow["n32AW<br/>32-activation window"]
        PrechargeDelay["nPPD<br/>Precharge-to-precharge delay"]
        PowerExit["nXPN<br/>Power exit timing"]
    end
    
    GDDR5Class --> OrgTypes
    GDDR5Class --> SpeedGrades  
    GDDR5Class --> Levels
    GDDR5Class --> FixedRank
    GDDR5Class --> BankGroups
    GDDR5Class --> HighSpeed
    GDDR5Class --> ActivationWindow
    GDDR5Class --> PrechargeDelay
    GDDR5Class --> PowerExit
```

Sources: [src/GDDR5.cpp:29-53](), [src/GDDR5.cpp:220-357]()

### GDDR5 Speed and Organization Matrix

GDDR5 supports a wide range of speeds and configurations optimized for graphics workloads:

| Speed Grade | Data Rate | nRFC (1Gb) | nRFC (4Gb) | nREFI |
|-------------|-----------|------------|------------|-------|
| GDDR5_4000 | 4000 Mbps | 110 | 260 | 3900/1900 |
| GDDR5_5000 | 5000 Mbps | 138 | 325 | 4875/2375 |
| GDDR5_6000 | 6000 Mbps | 165 | 390 | 5850/2850 |
| GDDR5_7000 | 7000 Mbps | 193 | 455 | 6825/3325 |

The implementation includes density-dependent refresh parameters and two refresh interval modes based on capacity.

Sources: [src/GDDR5.cpp:56-89]()

### GDDR5 Timing Constraints

```mermaid
graph LR
    subgraph "GDDR5 Advanced Timing"
        WindowTiming["Activation Windows<br/>nFAW: 4-activation<br/>n32AW: 32-activation"]
        BankGroupTiming["Bank Group Timing<br/>nCCDL: Long CAS-to-CAS<br/>Enhanced parallelism"]
        GraphicsTiming["Graphics Optimizations<br/>nPPD: PRE-to-PRE<br/>nXPN: Power exit"]
    end
    
    subgraph "Implementation Details"
        TimingInit["init_timing()<br/>src/GDDR5.cpp:220-357"]
        FAWImpl["nFAW implementation<br/>Line 277-278"]
        AW32Impl["n32AW implementation<br/>Line 278"]
        PPDImpl["nPPD implementation<br/>Line 281"]
    end
    
    WindowTiming --> TimingInit
    BankGroupTiming --> TimingInit
    GraphicsTiming --> TimingInit
    TimingInit --> FAWImpl
    TimingInit --> AW32Impl
    TimingInit --> PPDImpl
```

Sources: [src/GDDR5.cpp:275-281](), [src/GDDR5.cpp:322-337]()

## Memory Standard Comparison

### Architectural Differences

```mermaid
graph TB
    subgraph "HBM Architecture"
        HBMStack["3D Stacked Dies<br/>128-bit channels<br/>8 channels per stack"]
        HBMBandwidth["Ultra-wide interface<br/>1024-bit total width"]
        HBMPower["Lower voltage<br/>Power efficient"]
    end
    
    subgraph "GDDR5 Architecture" 
        GDDRPlanar["Planar dies<br/>x16/x32 interface<br/>Higher frequencies"]
        GDDRSpeed["High data rates<br/>4-7 Gbps"]
        GDDRGraphics["Graphics optimized<br/>Burst-oriented"]
    end
    
    subgraph "Ramulator Integration"
        MemoryFactory["MemoryFactory&lt;T&gt;<br/>Standard selection"]
        DRAMTemplate["DRAM&lt;T&gt; template<br/>Unified interface"]
        ControllerTemplate["Controller&lt;T&gt;<br/>Standard-agnostic"]
    end
    
    HBMStack --> MemoryFactory
    GDDRPlanar --> MemoryFactory
    MemoryFactory --> DRAMTemplate
    DRAMTemplate --> ControllerTemplate
```

### Feature Comparison Table

| Feature | HBM | GDDR5 |
|---------|-----|--------|
| **Hierarchy Levels** | 6 (includes BankGroup) | 6 (includes BankGroup) |
| **Channel Width** | 128 bits | 16/32 bits |
| **Bank Groups** | 4 groups, 2-4 banks each | 4 groups |
| **Special Commands** | REFSB (per-bank refresh) | n32AW (32-activation window) |
| **Refresh Strategy** | REF + REFSB options | REF only |
| **Power Modes** | Standard DDR-like | Graphics-optimized |
| **Primary Use Case** | HPC, AI accelerators | Graphics, gaming |

Sources: [src/HBM.h:154-158](), [src/GDDR5.cpp:14-20]()

## Integration with Ramulator Framework

Both HBM and GDDR5 integrate seamlessly with Ramulator's template-based architecture:

```mermaid
graph TD
    subgraph "Template Instantiation"
        FactoryCreate["MemoryFactory::create()"]
        StandardSelect{"Standard Selection"}
        HBMInstance["Memory&lt;HBM, Controller&gt;"]
        GDDR5Instance["Memory&lt;GDDR5, Controller&gt;"]
    end
    
    subgraph "Configuration Integration"
        ConfigFiles["HBM.cfg<br/>GDDR5.cfg"]
        OrgSpeedMaps["org_map, speed_map<br/>String to enum mapping"]
        Constructors["HBM(org_str, speed_str)<br/>GDDR5(org_str, speed_str)"]
    end
    
    subgraph "Runtime Operations"
        RequestTranslation["Request translation<br/>Address mapping"]
        CommandScheduling["Command scheduling<br/>Timing enforcement"]
        StateTracking["State tracking<br/>Row buffers, power states"]
    end
    
    FactoryCreate --> StandardSelect
    StandardSelect -->|"HBM"| HBMInstance
    StandardSelect -->|"GDDR5"| GDDR5Instance
    ConfigFiles --> OrgSpeedMaps
    OrgSpeedMaps --> Constructors
    Constructors --> HBMInstance
    Constructors --> GDDR5Instance
    HBMInstance --> RequestTranslation
    GDDR5Instance --> RequestTranslation
    RequestTranslation --> CommandScheduling
    CommandScheduling --> StateTracking
```

The framework provides unified interfaces while allowing each standard to implement specialized behaviors through the template system and virtual function overrides.

Sources: [src/HBM.cpp:37-40](), [src/GDDR5.cpp:42-45](), [src/HBM.h:23-24](), [src/GDDR5.cpp:22-27]()

---

# Page: Advanced and Research Standards

# Advanced and Research Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/PCM-config.cfg](configs/PCM-config.cfg)
- [configs/STTMRAM-config.cfg](configs/STTMRAM-config.cfg)
- [src/LPDDR3.cpp](src/LPDDR3.cpp)
- [src/LPDDR4.cpp](src/LPDDR4.cpp)
- [src/PCM.cpp](src/PCM.cpp)
- [src/PCM.h](src/PCM.h)
- [src/SALP.cpp](src/SALP.cpp)
- [src/SALP.h](src/SALP.h)
- [src/STTMRAM.cpp](src/STTMRAM.cpp)
- [src/STTMRAM.h](src/STTMRAM.h)
- [src/TLDRAM.cpp](src/TLDRAM.cpp)
- [src/TLDRAM.h](src/TLDRAM.h)

</details>



This document covers the implementation of advanced and experimental DRAM standards in Ramulator that go beyond mainstream DDR3/DDR4 technologies. These include research-oriented memory technologies, low-power variants, and architectures with novel access patterns designed to improve performance, energy efficiency, or enable new capabilities.

For information about mainstream DDR standards, see [DDR Standards](#4.1). For low-power memory implementations, see [Low Power Memory](#4.2). For high-bandwidth memory technologies, see [High Performance Memory](#4.3).

## Overview of Advanced Standards

Ramulator implements several categories of advanced memory standards:

| Standard | Type | Key Innovation | Files |
|----------|------|----------------|-------|
| **SALP** | SubArray-Level Parallelism | Multiple subarrays per bank with independent access | `SALP.h`, `SALP.cpp` |
| **STTMRAM** | Spin-Transfer Torque MRAM | Non-volatile magnetic memory with DRAM interface | `STTMRAM.h`, `STTMRAM.cpp` |
| **PCM** | Phase Change Memory | Non-volatile storage with asymmetric read/write latency | `PCM.h`, `PCM.cpp` |
| **TLDRAM** | Tiered-Latency DRAM | Fast and slow segments within memory arrays | `TLDRAM.h`, `TLDRAM.cpp` |
| **LPDDR3/4** | Low Power DDR | Mobile-optimized with bank-level refresh | `LPDDR3.h`, `LPDDR4.h` |

## Implementation Architecture

All advanced standards follow the same architectural pattern as mainstream DRAM implementations, ensuring consistent integration with Ramulator's core simulation engine.

### Class Structure Pattern

```mermaid
graph TD
    subgraph "Advanced Standard Implementation"
        Class["Standard Class<br/>(e.g., SALP, STTMRAM)"]
        OrgEnum["Org Enum<br/>Memory Organizations"]
        SpeedEnum["Speed Enum<br/>Timing Specifications"]
        StateEnum["State Enum<br/>Component States"]
        CmdEnum["Command Enum<br/>Operation Types"]
    end
    
    subgraph "Core Integration"
        DRAM["DRAM&lt;T&gt; Template"]
        Factory["MemoryFactory"]
        Controller["Controller&lt;T&gt;"]
    end
    
    subgraph "Standard Methods"
        InitMethods["init_speed()<br/>init_prereq()<br/>init_rowhit()<br/>init_timing()"]
        Maps["org_map<br/>speed_map<br/>type_map"]
        Timing["TimingEntry[]<br/>timing constraints"]
    end
    
    Class --> OrgEnum
    Class --> SpeedEnum
    Class --> StateEnum
    Class --> CmdEnum
    Class --> InitMethods
    Class --> Maps
    Class --> Timing
    
    Factory --> Class
    DRAM --> Class
    Controller --> DRAM
```

Sources: [src/SALP.h:14-227](), [src/STTMRAM.h:25-210](), [src/PCM.h:26-207](), [src/TLDRAM.h:16-257]()

### Memory Hierarchy Extensions

Advanced standards extend the basic Channel-Rank-Bank-Row-Column hierarchy with additional levels:

```mermaid
graph TD
    subgraph "Standard Hierarchy"
        Ch1["Channel"] --> Ra1["Rank"] --> Ba1["Bank"] --> Ro1["Row"] --> Co1["Column"]
    end
    
    subgraph "SALP Extended Hierarchy"
        Ch2["Channel"] --> Ra2["Rank"] --> Ba2["Bank"] --> Sa2["SubArray"] --> Ro2["Row"] --> Co2["Column"]
    end
    
    subgraph "Command Scopes"
        ActCmd["ACT<br/>Level::Row"]
        SaselCmd["SASEL<br/>Level::SubArray"]
        PreCmd["PRE<br/>Level::SubArray"]
        RdCmd["RD<br/>Level::Column"]
    end
    
    Sa2 -.-> ActCmd
    Sa2 -.-> SaselCmd
    Sa2 -.-> PreCmd
    Co2 -.-> RdCmd
```

Sources: [src/SALP.h:33-36](), [src/SALP.cpp:9]()

## SubArray-Level Parallelism (SALP)

SALP enables multiple independent operations within a single bank by dividing it into subarrays. Three variants are implemented: SALP-1, SALP-2, and MASA.

### SALP Type Variants

```mermaid
graph LR
    subgraph "SALP-1: Bank-Level Constraint"
        B1["Bank"]
        SA1_1["SubArray 1<br/>Row Open"]
        SA1_2["SubArray 2<br/>Closed"]
        SA1_3["SubArray 3<br/>Closed"]
        B1 --> SA1_1
        B1 --> SA1_2
        B1 --> SA1_3
        SA1_1 -.-> Constraint1["Only one row<br/>open per bank"]
    end
    
    subgraph "SALP-2: SubArray Independence"
        B2["Bank"]
        SA2_1["SubArray 1<br/>Row A Open"]
        SA2_2["SubArray 2<br/>Row B Open"]
        SA2_3["SubArray 3<br/>Closed"]
        B2 --> SA2_1
        B2 --> SA2_2
        B2 --> SA2_3
        SA2_1 -.-> Constraint2["Multiple rows<br/>open simultaneously"]
        SA2_2 -.-> Constraint2
    end
    
    subgraph "MASA: Shared Global Buffer"
        B3["Bank"]
        SA3_1["SubArray 1<br/>Selected"]
        SA3_2["SubArray 2<br/>Opened"]
        SA3_3["SubArray 3<br/>Closed"]
        GB["Global Buffer"]
        B3 --> SA3_1
        B3 --> SA3_2
        B3 --> SA3_3
        SA3_1 -.-> GB
        GB -.-> Constraint3["One selected<br/>subarray at a time"]
    end
```

Sources: [src/SALP.h:28-31](), [src/SALP.cpp:123-201]()

### SALP Command Set

The SALP implementation extends the basic DRAM command set with subarray-specific operations:

| Command | Scope | SALP-1 | SALP-2 | MASA | Purpose |
|---------|-------|--------|--------|------|---------|
| `ACT` | Row | ✓ | ✓ | ✓ | Activate row in subarray |
| `SASEL` | SubArray | ✗ | ✗ | ✓ | Select subarray for global buffer |
| `PRE` | SubArray | ✓ | ✓ | ✓ | Precharge specific subarray |
| `PRE_OTHER` | SubArray | ✓ | ✓ | ✗ | Precharge conflicting subarrays |
| `PRER` | Rank | ✓ | ✓ | ✓ | Precharge all subarrays in rank |

Sources: [src/SALP.h:41-48](), [src/SALP.cpp:124-200]()

## Non-Volatile Memory Technologies

### STTMRAM (Spin-Transfer Torque MRAM)

STTMRAM provides non-volatile storage with DRAM-compatible interfaces but different timing characteristics:

```mermaid
graph TD
    subgraph "STTMRAM Timing Multipliers"
        Base["Base DDR Timing"]
        Write12["1.2x Write Latency<br/>STT_1600_1_2"]
        Write15["1.5x Write Latency<br/>STT_1600_1_5"]
        Write20["2.0x Write Latency<br/>STT_1600_2_0"]
        
        Base --> Write12
        Base --> Write15
        Base --> Write20
    end
    
    subgraph "Memory Organization"
        Org1["STTMRAM_512Mb_x4"]
        Org2["STTMRAM_1Gb_x8"]
        Org3["STTMRAM_8Gb_x16"]
        
        TimingTable["Speed Table<br/>rate: 1600<br/>tCK: 1.25ns"]
        
        Org1 --> TimingTable
        Org2 --> TimingTable
        Org3 --> TimingTable
    end
```

Sources: [src/STTMRAM.h:174-198](), [src/STTMRAM.cpp:31-33]()

The write latency multipliers reflect the physical characteristics of magnetic switching:

- **1.2x**: Optimized switching with minimal reliability impact
- **1.5x**: Balanced performance and endurance  
- **2.0x**: Conservative switching for maximum reliability

Sources: [src/STTMRAM.h:195-197](), [src/STTMRAM.cpp:1-8]()

### PCM (Phase Change Memory)

PCM implements chalcogenide glass-based storage with dramatically different read/write characteristics:

```mermaid
graph LR
    subgraph "PCM Characteristics"
        ReadFast["Fast Reads<br/>~5ns RCD"]
        WriteSlow["Slow Writes<br/>22ns RCD<br/>60ns RP"]
        NoRefresh["No Refresh<br/>nRFC = 0"]
        
        Interface["DRAM Interface"]
        Interface --> ReadFast
        Interface --> WriteSlow
        Interface --> NoRefresh
    end
    
    subgraph "Timing Parameters"
        PCMSpeed["PCM_800D<br/>800 MT/s"]
        RCDRead["nRCD = 22<br/>Read Latency"]
        RPWrite["nRP = 60<br/>Write Recovery"]
        RASWrite["nRAS = 22<br/>Write Duration"]
        
        PCMSpeed --> RCDRead
        PCMSpeed --> RPWrite
        PCMSpeed --> RASWrite
    end
```

Sources: [src/PCM.h:194-196](), [src/PCM.cpp:67-80]()

## Tiered-Latency DRAM (TLDRAM)

TLDRAM partitions memory arrays into fast and slow segments, enabling heterogeneous access patterns:

### Segment Architecture

```mermaid
graph TD
    subgraph "TLDRAM Bank Organization"
        Bank["Bank"]
        FastSeg["Fast Segment<br/>Low Latency"]
        SlowSeg["Slow Segment<br/>High Density"]
        MigSeg["Migration Buffer<br/>Data Movement"]
        
        Bank --> FastSeg
        Bank --> SlowSeg
        Bank --> MigSeg
    end
    
    subgraph "Command Variants"
        ActF["ACTF<br/>Fast Activate<br/>nRCDF timing"]
        ActM["ACTM<br/>Migration Activate<br/>nRCDM timing"]
        Act["ACT<br/>Standard Activate<br/>nRCD timing"]
        
        Mig["MIG<br/>Migration Operation"]
        
        PreF["PREF<br/>Fast Precharge<br/>nRPF timing"]
        PreM["PREM<br/>Migration Precharge<br/>nRPM timing"]
    end
    
    FastSeg --> ActF
    SlowSeg --> Act
    MigSeg --> ActM
    MigSeg --> Mig
    
    FastSeg --> PreF
    MigSeg --> PreM
```

Sources: [src/TLDRAM.h:37-65](), [src/TLDRAM.cpp:159-186]()

### Segment Ratio Configuration

The `segment_ratio` parameter determines the proportion of fast vs slow segments:

```cpp
// Example: segment_ratio = 16 means 1/16 of rows are fast
bool is_fast_segment = (row_id % segment_ratio == 0);
```

This affects command selection in prerequisites:

```cpp
if (id % node->spec->segment_ratio)
    return Command::ACT;    // Slow segment
else
    return Command::ACTF;   // Fast segment
```

Sources: [src/TLDRAM.h:19](), [src/TLDRAM.cpp:162-165]()

## Low Power DDR Variants

### LPDDR3/LPDDR4 Enhancements

Low power DDR standards add bank-level refresh and optimized power states:

```mermaid
graph TD
    subgraph "Refresh Modes"
        AllBank["All-Bank Refresh<br/>REF Command<br/>nRFCab timing"]
        PerBank["Per-Bank Refresh<br/>REFPB Command<br/>nRFCpb timing"]
        
        RefMode["refresh_mode<br/>Configuration"]
        RefMode --> AllBank
        RefMode --> PerBank
    end
    
    subgraph "Power States"
        PowerUp["PowerUp<br/>Active State"]
        ActPD["ActPowerDown<br/>Banks Open"]
        PrePD["PrePowerDown<br/>Banks Closed"]
        SelfRef["SelfRefresh<br/>Data Retained"]
        
        PDE["PDE<br/>Power Down Entry"]
        PDX["PDX<br/>Power Down Exit"]
        SREF["SREF<br/>Self Refresh Entry"]
        SREFX["SREFX<br/>Self Refresh Exit"]
        
        PowerUp --> PDE
        PDE --> ActPD
        PDE --> PrePD
        ActPD --> PDX
        PrePD --> PDX
        PDX --> PowerUp
        
        PowerUp --> SREF
        SREF --> SelfRef
        SelfRef --> SREFX
        SREFX --> PowerUp
    end
```

Sources: [src/LPDDR4.h:18-24](), [src/LPDDR4.cpp:69-98]()

## Configuration and Usage

### Configuration Files

Each advanced standard has dedicated configuration files with appropriate parameters:

**STTMRAM Configuration:**
```
standard = STTMRAM
speed = STT_1600_1_2
org = STTMRAM_2Gb_x8
```

**SALP Configuration:**
```
standard = SALP-MASA
speed = SALP_1600K  
org = SALP_2Gb_x8
n_sa = 8  # Number of subarrays per bank
```

Sources: [configs/STTMRAM-config.cfg:5-9](), [src/SALP.cpp:61-64]()

### Factory Integration

Advanced standards integrate with the memory factory system through standard template instantiation:

```cpp
// Factory creates appropriate DRAM<T> instance
Memory<SALP, Controller> memory_system;
Memory<STTMRAM, Controller> nvram_system;
Memory<PCM, Controller> pcm_system;
```

The factory resolves the appropriate standard class based on configuration parameters and instantiates the corresponding `DRAM<T>` template specialization.

Sources: [src/SALP.h:21-22](), [src/STTMRAM.h:31-32](), [src/PCM.h:32-33]()

---

# Page: Memory Factory System

# Memory Factory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [src/MemoryFactory.cpp](src/MemoryFactory.cpp)
- [src/MemoryFactory.h](src/MemoryFactory.h)

</details>



## Purpose and Scope

The Memory Factory System provides a unified interface for instantiating different DRAM memory models in Ramulator through the factory design pattern. This system handles the creation, configuration, and validation of memory specifications and their associated memory systems, including controllers and DRAM hierarchies.

The factory system abstracts the complexity of creating different memory standards while ensuring proper configuration validation and system integration. For information about the specific DRAM standards that can be instantiated, see [DDR Standards](#4.1), [Low Power Memory](#4.2), [High Performance Memory](#4.3), and [Advanced and Research Standards](#4.4). For details on the overall memory system architecture that the factory creates, see [Memory System Hierarchy](#2.2).

## Factory Pattern Overview

The `MemoryFactory<T>` template class serves as the central factory for creating memory systems. It provides a generic interface that can be specialized for different memory types while maintaining consistent behavior across all DRAM standards.

```mermaid
graph TD
    Config["Config Object<br/>channels, ranks, org, speed"] --> Factory["MemoryFactory&lt;T&gt;::create()"]
    Factory --> Validate["validate()<br/>Parameter Validation"]
    Validate --> SpecCreate["T* spec = new T(org, speed)<br/>DRAM Specification"]
    SpecCreate --> ExtendWidth["extend_channel_width()<br/>Cacheline Alignment"]
    ExtendWidth --> PopulateMemory["populate_memory()<br/>Memory System Creation"]
    
    PopulateMemory --> Controllers["vector&lt;Controller&lt;T&gt;*&gt;<br/>Per-Channel Controllers"]
    PopulateMemory --> DRAMHierarchy["DRAM&lt;T&gt;* channel<br/>Physical DRAM Model"]
    PopulateMemory --> MemorySystem["Memory&lt;T&gt;*<br/>Complete Memory System"]
    
    Controllers --> MemorySystem
    DRAMHierarchy --> Controllers
```

**Factory Method Creation Flow**

Sources: [src/MemoryFactory.h:57-72]()

## Core Factory Methods

The `MemoryFactory<T>` class provides four primary static methods that work together to create complete memory systems:

### Configuration Validation

The `validate()` method ensures that configuration parameters are valid for the specific memory type:

```mermaid
graph LR
    Input["channels, ranks, configs"] --> GenericValidate["validate()<br/>channels &gt; 0<br/>ranks &gt; 0"]
    GenericValidate --> SpecializedValidate["Specialized validate()<br/>Memory-specific constraints"]
    
    SpecializedValidate --> LPDDR4Check["LPDDR4: channels &gt;= 2"]
    SpecializedValidate --> WideIOCheck["WideIO: channels == 4"]
    SpecializedValidate --> WideIO2Check["WideIO2: channels == 4|8<br/>ranks == 1|2"]
    SpecializedValidate --> HBMCheck["HBM: channels == 8"]
```

**Memory Type Validation Requirements**

Sources: [src/MemoryFactory.h:53-55](), [src/MemoryFactory.cpp:14-32]()

### Channel Width Extension

The `extend_channel_width()` method adjusts the channel width to match the system's cacheline size:

| Parameter | Description | Validation |
|-----------|-------------|------------|
| `channel_unit` | `prefetch_size * channel_width / 8` | Minimum channel transfer unit |
| `gang_number` | `cacheline / channel_unit` | Number of channel gangs needed |
| `cacheline` | System cacheline size | Must be multiple of `channel_unit` |

The method multiplies the specification's `channel_width` by `gang_number` to ensure proper alignment.

Sources: [src/MemoryFactory.h:22-34]()

### Memory System Population

The `populate_memory()` method creates the complete memory hierarchy:

```mermaid
graph TD
    PopulateStart["populate_memory(configs, spec, channels, ranks)"] --> SetDefaults["Set default_channels<br/>Set default_ranks"]
    SetDefaults --> CreateLoop["for c = 0 to channels"]
    CreateLoop --> CreateDRAM["DRAM&lt;T&gt;* channel = new DRAM&lt;T&gt;(spec, Channel)"]
    CreateDRAM --> SetID["channel->id = c"]
    SetID --> RegStats["channel->regStats()"]
    RegStats --> CreateController["Controller&lt;T&gt;* ctrl = new Controller&lt;T&gt;(configs, channel)"]
    CreateController --> AddToVector["ctrls.push_back(ctrl)"]
    AddToVector --> NextChannel["Next Channel"]
    NextChannel --> CreateLoop
    CreateLoop --> CreateMemory["return new Memory&lt;T&gt;(configs, ctrls)"]
```

**Memory System Instantiation Process**

Sources: [src/MemoryFactory.h:36-51]()

## Memory Type Specializations

The factory system provides specialized implementations for memory types that require custom configuration logic:

### WideIO2 Specialization

WideIO2 requires special handling due to its unique channel and rank constraints:

```mermaid
graph TD
    WideIO2Create["MemoryFactory&lt;WideIO2&gt;::create()"] --> ParseConfig["Parse channels, ranks"]
    ParseConfig --> ValidateWideIO2["validate()<br/>channels: 4 or 8<br/>ranks: 1 or 2"]
    ValidateWideIO2 --> CreateSpec["WideIO2* spec = new WideIO2(org, speed, channels)"]
    CreateSpec --> ExtendWideIO2["extend_channel_width(spec, cacheline)"]
    ExtendWideIO2 --> PopulateWideIO2["populate_memory(configs, spec, channels, ranks)"]
```

**WideIO2 Factory Specialization**

Sources: [src/MemoryFactory.cpp:35-48]()

### SALP Specialization

SALP (SubArray-Level Parallelism) requires additional subarray configuration:

```mermaid
graph TD
    SALPCreate["MemoryFactory&lt;SALP&gt;::create()"] --> ParseSALPConfig["Parse channels, ranks, subarrays"]
    ParseSALPConfig --> ValidateSALP["validate(channels, ranks, configs)"]
    ValidateSALP --> CreateSALPSpec["SALP* spec = new SALP(org, speed, std_name, subarrays)"]
    CreateSALPSpec --> ExtendSALP["extend_channel_width(spec, cacheline)"]
    ExtendSALP --> PopulateSALP["populate_memory(configs, spec, channels, ranks)"]
```

**SALP Factory Specialization**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `std_name` | `configs["standard"]` | Base DRAM standard |
| `org_name` | `configs["org"]` | Organization specification |
| `speed_name` | `configs["speed"]` | Speed grade |
| `subarrays` | `configs["subarrays"]` | Number of subarrays |

Sources: [src/MemoryFactory.cpp:52-67]()

## Configuration Integration

The factory system integrates with Ramulator's configuration system to provide a seamless interface:

```mermaid
graph LR
    ConfigFile["Configuration File<br/>.cfg"] --> ConfigParser["Config Parser"]
    ConfigParser --> ConfigObj["Config Object<br/>key-value pairs"]
    ConfigObj --> FactoryCreate["MemoryFactory&lt;T&gt;::create(configs, cacheline)"]
    FactoryCreate --> MemorySystem["Memory&lt;T&gt;*<br/>Ready for Simulation"]
    
    ConfigObj --> ChannelsParam["configs[\"channels\"]"]
    ConfigObj --> RanksParam["configs[\"ranks\"]"]
    ConfigObj --> OrgParam["configs[\"org\"]"]
    ConfigObj --> SpeedParam["configs[\"speed\"]"]
```

**Configuration Parameter Flow**

The factory expects the following configuration parameters:

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `channels` | `string` | Number of memory channels | `"1"`, `"4"`, `"8"` |
| `ranks` | `string` | Number of ranks per channel | `"1"`, `"2"` |
| `org` | `string` | Memory organization | `"JEDEC_DDR4_2400_1Gb_x8"` |
| `speed` | `string` | Speed grade | `"DDR4_2400"` |

Additional parameters may be required for specialized memory types like SALP's `subarrays` parameter.

Sources: [src/MemoryFactory.h:57-72](), [src/MemoryFactory.cpp:35-67]()

## Template Specialization Declarations

The factory system uses explicit template specialization declarations to ensure proper linkage:

```mermaid
graph TD
    GenericFactory["template &lt;typename T&gt;<br/>class MemoryFactory"] --> DefaultCreate["static MemoryBase* create()"]
    GenericFactory --> SpecializedDeclarations["Template Specialization Declarations"]
    
    SpecializedDeclarations --> WideIO2Decl["template &lt;&gt;<br/>MemoryBase* MemoryFactory&lt;WideIO2&gt;::create()"]
    SpecializedDeclarations --> SALPDecl["template &lt;&gt;<br/>MemoryBase* MemoryFactory&lt;SALP&gt;::create()"]
    
    WideIO2Decl --> WideIO2Impl["Implementation in MemoryFactory.cpp"]
    SALPDecl --> SALPImpl["Implementation in MemoryFactory.cpp"]
```

**Template Specialization Architecture**

The explicit specialization declarations in the header ensure that the linker can find the specialized implementations when the factory is used with these memory types.

Sources: [src/MemoryFactory.h:75-78]()

---

# Page: Integration and Interfaces

# Integration and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gem5-0e86fac7254c-ramulator.patch](gem5-0e86fac7254c-ramulator.patch)
- [src/Gem5Wrapper.cpp](src/Gem5Wrapper.cpp)
- [src/Gem5Wrapper.h](src/Gem5Wrapper.h)

</details>



This document covers Ramulator's external integration capabilities and interfaces for connecting with other simulators and simulation frameworks. It explains the different simulation modes, integration architectures, and the interface contracts that enable Ramulator to function as a memory subsystem component within larger simulation environments. For detailed information about gem5-specific integration, see [gem5 Integration](#5.1).

## Simulation Modes and Integration Approaches

Ramulator supports three distinct simulation modes, each with different integration requirements and interfaces:

```mermaid
graph TB
    subgraph "Ramulator Integration Modes"
        Standalone["Standalone Mode<br/>Memory/CPU Trace Driven"]
        Integrated["Integrated Mode<br/>External Simulator Driven"]
    end
    
    subgraph "Standalone Interfaces"
        TraceFiles["Trace Files<br/>dram.trace, cpu.trace"]
        MainCpp["Main.cpp<br/>Simulation Orchestrator"]
        StatsOutput["Statistics Output<br/>DDR3.stats"]
    end
    
    subgraph "Integration Interfaces"
        Gem5Port["gem5 SlavePort<br/>TestPort"]
        Gem5Wrapper["Gem5Wrapper<br/>ramulator::Gem5Wrapper"]
        ConfigInterface["Config Interface<br/>ramulator::Config"]
        CallbackSystem["Callback System<br/>read_cb_func, write_cb_func"]
    end
    
    Standalone --> TraceFiles
    Standalone --> MainCpp
    Standalone --> StatsOutput
    
    Integrated --> Gem5Port
    Integrated --> Gem5Wrapper
    Integrated --> ConfigInterface
    Integrated --> CallbackSystem
```

**Memory Trace Driven Mode**: Ramulator reads hexadecimal addresses with read/write operations directly from trace files, simulating only the DRAM subsystem.

**CPU Trace Driven Mode**: Ramulator simulates a simplified CPU core model that generates memory requests from instruction traces, including CPU instruction counts and memory operations.

**External Simulator Integration**: Ramulator functions as a memory controller component within full-system simulators, receiving memory requests through standardized interfaces.

Sources: [README.md:45-74](), [src/main.cpp]()

## External Simulator Interface Architecture

The integration architecture centers around the `Gem5Wrapper` class, which provides a clean interface between Ramulator's internal memory system and external simulators:

```mermaid
graph TB
    subgraph "External Simulator (gem5)"
        Gem5System["gem5 System"]
        RamulatorObj["Ramulator SimObject<br/>AbstractMemory"]
        TestPort["TestPort<br/>SlavePort Interface"]
    end
    
    subgraph "Integration Layer"
        Gem5WrapperCpp["Gem5Wrapper<br/>src/Gem5Wrapper.cpp"]
        ConfigObj["Config Object<br/>ramulator::Config"]
        MemoryFactory["MemoryFactory<br/>name_to_func map"]
    end
    
    subgraph "Ramulator Core"
        MemoryBase["MemoryBase<br/>Abstract Memory Interface"]
        MemoryImpl["Memory<T, Controller><br/>Concrete Implementation"]
        DRAMStandards["DRAM Standards<br/>DDR3, DDR4, HBM, etc."]
    end
    
    Gem5System --> RamulatorObj
    RamulatorObj --> TestPort
    TestPort --> Gem5WrapperCpp
    
    Gem5WrapperCpp --> ConfigObj
    Gem5WrapperCpp --> MemoryFactory
    MemoryFactory --> MemoryBase
    MemoryBase --> MemoryImpl
    MemoryImpl --> DRAMStandards
```

The `Gem5Wrapper` class implements the following key interface methods:

| Method | Purpose | Interface Contract |
|--------|---------|-------------------|
| `tick()` | Advance simulation clock | Called every memory controller cycle |
| `send(Request req)` | Submit memory request | Returns `bool` indicating acceptance |
| `tCK` | Clock timing | Provides cycle time in nanoseconds |
| `finish()` | Simulation cleanup | Called at simulation end |

Sources: [src/Gem5Wrapper.h:16-27](), [src/Gem5Wrapper.cpp:30-55]()

## Request and Response Interfaces

Ramulator's request interface uses the `ramulator::Request` class to encapsulate memory operations with callback mechanisms for completion notification:

```mermaid
graph LR
    subgraph "Request Flow"
        ExtReq["External Request<br/>PacketPtr (gem5)"]
        RamReq["ramulator::Request<br/>addr, type, callback"]
        MemSys["Memory System<br/>Memory::send()"]
        Completion["Request Completion<br/>callback execution"]
    end
    
    subgraph "Request Types"
        ReadReq["READ Request<br/>ramulator::Request::Type::READ"]
        WriteReq["WRITE Request<br/>ramulator::Request::Type::WRITE"]
    end
    
    subgraph "Callback Functions"
        ReadCB["read_cb_func<br/>readComplete()"]
        WriteCB["write_cb_func<br/>writeComplete()"]
    end
    
    ExtReq --> RamReq
    RamReq --> MemSys
    MemSys --> Completion
    
    ReadReq --> ReadCB
    WriteReq --> WriteCB
```

### Request Processing Pipeline

The request processing follows this sequence in the gem5 integration:

1. **Request Reception**: `recvTimingReq()` receives `PacketPtr` from gem5
2. **Request Translation**: Convert gem5 packet to `ramulator::Request`
3. **Request Submission**: Call `wrapper->send(req)` with callback functions
4. **Completion Handling**: Execute callback when memory operation completes
5. **Response Generation**: Create and queue response packet for gem5

The callback system enables asynchronous request processing:
- `read_cb_func`: Bound to `readComplete()` method
- `write_cb_func`: Bound to `writeComplete()` method

Sources: [gem5-0e86fac7254c-ramulator.patch:346-380](), [src/Gem5Wrapper.cpp:48-51]()

## Configuration Integration

Configuration integration allows external simulators to specify DRAM parameters and simulation settings through Ramulator's configuration system:

```mermaid
graph TB
    subgraph "Configuration Sources"
        ConfigFile["Configuration File<br/>DDR3-config.cfg"]
        CmdLine["Command Line<br/>--ramulator-config"]
        SimParams["Simulator Parameters<br/>num_cpus, cacheline"]
    end
    
    subgraph "Configuration Processing"
        ConfigClass["ramulator::Config<br/>Key-Value Store"]
        StandardSelect["Standard Selection<br/>configs[\"standard\"]"]
        FactoryLookup["Factory Lookup<br/>name_to_func map"]
    end
    
    subgraph "Memory Instantiation"
        MemCreate["MemoryFactory::create()"]
        MemInstance["Concrete Memory Instance<br/>DDR3, DDR4, HBM, etc."]
    end
    
    ConfigFile --> ConfigClass
    CmdLine --> ConfigClass
    SimParams --> ConfigClass
    
    ConfigClass --> StandardSelect
    StandardSelect --> FactoryLookup
    FactoryLookup --> MemCreate
    MemCreate --> MemInstance
```

### Configuration Interface Contract

The configuration system expects these key parameters:

| Parameter | Purpose | Source |
|-----------|---------|--------|
| `standard` | DRAM standard selection | Configuration file |
| `num_cpus` | Number of CPU cores | External simulator |
| `cacheline` | Cache line size | External simulator |

The factory system maps standard names to creation functions:

```cpp
static map<string, function<MemoryBase *(const Config&, int)> > name_to_func = {
    {"DDR3", &MemoryFactory<DDR3>::create}, 
    {"DDR4", &MemoryFactory<DDR4>::create},
    {"LPDDR3", &MemoryFactory<LPDDR3>::create}, 
    // ... additional standards
};
```

Sources: [src/Gem5Wrapper.cpp:20-27](), [src/Gem5Wrapper.cpp:30-36](), [gem5-0e86fac7254c-ramulator.patch:236-237]()

## Statistics Integration

Ramulator integrates its statistics collection with external simulators to provide unified performance reporting:

```mermaid
graph TB
    subgraph "Statistics Collection"
        RamStats["Ramulator Statistics<br/>Memory Controller Metrics"]
        Gem5Stats["gem5 Statistics<br/>System-wide Metrics"]
    end
    
    subgraph "Integration Mechanisms"
        Callbacks["Exit Callbacks<br/>MakeCallback<>"]
        StatsMerge["Statistics Merging<br/>ramulator.* prefix"]
        OutputFile["Unified Output<br/>gem5 stats file"]
    end
    
    subgraph "Lifecycle Management"
        RegExit["registerExitCallback()"]
        WrapperFinish["Gem5Wrapper::finish()"]
        MemFinish["MemoryBase::finish()"]
    end
    
    RamStats --> Callbacks
    Gem5Stats --> StatsMerge
    Callbacks --> OutputFile
    StatsMerge --> OutputFile
    
    RegExit --> WrapperFinish
    WrapperFinish --> MemFinish
```

### Statistics Lifecycle

The statistics integration follows this lifecycle:

1. **Registration**: `registerExitCallback()` registers completion callback
2. **Collection**: Statistics accumulate during simulation execution  
3. **Finalization**: `finish()` method finalizes and outputs statistics
4. **Integration**: gem5 merges Ramulator stats with `ramulator.` prefix

The callback registration ensures proper cleanup:
```cpp
Callback* cb = new MakeCallback<ramulator::Gem5Wrapper, 
                                &ramulator::Gem5Wrapper::finish>(wrapper);
registerExitCallback(cb);
```

Sources: [gem5-0e86fac7254c-ramulator.patch:254-255](), [src/Gem5Wrapper.cpp:53-55](), [README.md:140-142]()

---

# Page: gem5 Integration

# gem5 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gem5-0e86fac7254c-ramulator.patch](gem5-0e86fac7254c-ramulator.patch)
- [src/Gem5Wrapper.cpp](src/Gem5Wrapper.cpp)
- [src/Gem5Wrapper.h](src/Gem5Wrapper.h)

</details>



This document covers Ramulator's integration with the gem5 full-system simulator. The integration allows gem5 to use Ramulator as its memory subsystem, providing detailed DRAM simulation within full-system simulations. For information about other simulation modes, see the Core Architecture section [2](#2).

## Integration Architecture

The gem5 integration follows a wrapper-based architecture that bridges gem5's memory interface with Ramulator's memory simulation engine. The integration consists of two main components: a gem5-side adapter and a Ramulator-side wrapper.

### High-Level Integration Flow

```mermaid
graph TB
    subgraph "gem5 System"
        CPU["gem5 CPU Models"]
        Cache["Cache Hierarchy"]
        MemController["Ramulator Memory Controller<br/>(gem5 side)"]
    end
    
    subgraph "Integration Layer"
        Gem5Wrapper["Gem5Wrapper<br/>ramulator::Gem5Wrapper"]
        MemoryFactory["MemoryFactory"]
    end
    
    subgraph "Ramulator Core"
        Memory["Memory<T>"]
        Controller["Controller<T>"]
        DRAM["DRAM Standard<br/>(DDR3/DDR4/HBM/etc)"]
    end
    
    CPU --> Cache
    Cache --> MemController
    MemController --> Gem5Wrapper
    Gem5Wrapper --> MemoryFactory
    MemoryFactory --> Memory
    Memory --> Controller
    Controller --> DRAM
    
    Gem5Wrapper -.->|"Callbacks"| MemController
```

Sources: [gem5-0e86fac7254c-ramulator.patch:209-437](), [src/Gem5Wrapper.h:1-31](), [src/Gem5Wrapper.cpp:1-56]()

### Core Integration Components

```mermaid
graph LR
    subgraph "gem5 Memory Interface"
        RamulatorClass["Ramulator<br/>(AbstractMemory)"]
        TestPort["TestPort<br/>(SlavePort)"]
        PacketHandling["PacketPtr Processing"]
    end
    
    subgraph "Wrapper Layer"
        Gem5WrapperClass["Gem5Wrapper"]
        RequestConversion["Request Conversion"]
        CallbackSystem["Callback System"]
    end
    
    subgraph "Ramulator Memory System"
        MemoryBase["MemoryBase"]
        RequestQueue["Request Processing"]
        DRAMSim["DRAM Simulation"]
    end
    
    RamulatorClass --> TestPort
    TestPort --> PacketHandling
    PacketHandling --> RequestConversion
    RequestConversion --> Gem5WrapperClass
    Gem5WrapperClass --> MemoryBase
    MemoryBase --> RequestQueue
    RequestQueue --> DRAMSim
    
    CallbackSystem -.->|"readComplete<br/>writeComplete"| PacketHandling
```

Sources: [gem5-0e86fac7254c-ramulator.patch:439-535](), [src/Gem5Wrapper.cpp:48-55]()

## Build System Integration

The integration modifies gem5's build system to include Ramulator as an external library. The build process compiles Ramulator's source files and links them with gem5.

### Build Configuration

| Component | File | Purpose |
|-----------|------|---------|
| Main Build Script | `ext/ramulator/SConscript` | Compiles Ramulator source files |
| Build Detection | `SConstruct` modifications | Adds Ramulator to gem5 build |
| Memory Interface | `src/mem/SConscript` | Registers Ramulator memory type |
| Python Interface | `src/mem/Ramulator.py` | Defines SimObject parameters |

The build system includes these Ramulator source files:
- `Config.cpp`, `Controller.cpp`
- DRAM standards: `DDR3.cpp`, `DDR4.cpp`, `GDDR5.cpp`, `HBM.cpp`, `LPDDR3.cpp`, `LPDDR4.cpp`
- Integration: `Gem5Wrapper.cpp`, `MemoryFactory.cpp`
- Advanced standards: `SALP.cpp`, `WideIO.cpp`, `WideIO2.cpp`, `TLDRAM.cpp`, `ALDRAM.cpp`

Sources: [gem5-0e86fac7254c-ramulator.patch:125-176](), [gem5-0e86fac7254c-ramulator.patch:194-208]()

## Memory Interface Implementation

### gem5-Side Implementation

The `Ramulator` class in gem5 inherits from `AbstractMemory` and implements the standard gem5 memory interface. It handles three types of memory accesses:

```mermaid
graph TD
    subgraph "Memory Access Types"
        TimingReq["recvTimingReq<br/>Detailed Simulation"]
        AtomicReq["recvAtomic<br/>Fast Forwarding"]
        FunctionalReq["recvFunctional<br/>Debug Access"]
    end
    
    subgraph "Request Processing"
        PacketInspection["Packet Type Check"]
        AddressExtraction["Address Extraction"]
        RequestCreation["ramulator::Request Creation"]
    end
    
    subgraph "Ramulator Interface"
        Gem5WrapperSend["wrapper->send(req)"]
        CallbackRegistration["Callback Registration"]
        ResponseHandling["Response Queue Management"]
    end
    
    TimingReq --> PacketInspection
    AtomicReq --> PacketInspection
    FunctionalReq --> PacketInspection
    
    PacketInspection --> AddressExtraction
    AddressExtraction --> RequestCreation
    RequestCreation --> Gem5WrapperSend
    Gem5WrapperSend --> CallbackRegistration
    CallbackRegistration --> ResponseHandling
```

Key methods in the gem5 `Ramulator` class:
- `recvTimingReq()`: Processes timing requests and forwards to Ramulator
- `readComplete()` / `writeComplete()`: Callback functions for request completion
- `tick()`: Advances Ramulator's simulation clock
- `sendResponse()`: Sends completed responses back to gem5

Sources: [gem5-0e86fac7254c-ramulator.patch:331-433]()

### Ramulator-Side Wrapper

The `Gem5Wrapper` class provides the interface between gem5 and Ramulator's memory system:

```mermaid
graph LR
    subgraph "Gem5Wrapper Interface"
        Constructor["Gem5Wrapper(configs, cacheline)"]
        TickMethod["tick()"]
        SendMethod["send(Request)"]
        FinishMethod["finish()"]
    end
    
    subgraph "DRAM Standard Selection"
        StandardMap["name_to_func map"]
        MemoryFactory["MemoryFactory<T>::create"]
        StandardList["DDR3, DDR4, LPDDR3/4<br/>GDDR5, WideIO, HBM<br/>SALP variants"]
    end
    
    subgraph "Memory System"
        MemoryBase["MemoryBase instance"]
        ClockTiming["tCK timing"]
        RequestProcessing["Request Processing"]
    end
    
    Constructor --> StandardMap
    StandardMap --> MemoryFactory
    MemoryFactory --> StandardList
    StandardList --> MemoryBase
    MemoryBase --> ClockTiming
    
    SendMethod --> RequestProcessing
    TickMethod --> MemoryBase
    FinishMethod --> MemoryBase
```

The wrapper maintains a map of DRAM standard names to factory functions, supporting all major DRAM types including DDR3, DDR4, LPDDR3/4, GDDR5, WideIO, HBM, and SALP variants.

Sources: [src/Gem5Wrapper.cpp:20-27](), [src/Gem5Wrapper.cpp:30-55]()

## Configuration and Command Line Interface

### Command Line Options

The integration adds gem5 command line options for Ramulator configuration:

| Option | Purpose | Required |
|--------|---------|----------|
| `--mem-type=ramulator` | Selects Ramulator as memory controller | Yes |
| `--ramulator-config=<file>` | Specifies Ramulator configuration file | Yes |
| `--cpu-type=timing` | Enables detailed timing simulation | Recommended |

### Configuration Flow

```mermaid
graph TD
    subgraph "Configuration Sources"
        CmdLine["Command Line<br/>--ramulator-config"]
        ConfigFile["Configuration File<br/>(e.g., DDR3-config.cfg)"]
    end
    
    subgraph "gem5 Configuration"
        MemConfig["MemConfig.py"]
        RamulatorPy["Ramulator.py SimObject"]
        ParameterValidation["Parameter Validation"]
    end
    
    subgraph "Ramulator Configuration"
        ConfigClass["ramulator::Config"]
        CoreNumSetting["set_core_num()"]
        StandardSelection["Standard Selection"]
    end
    
    CmdLine --> MemConfig
    ConfigFile --> MemConfig
    MemConfig --> RamulatorPy
    RamulatorPy --> ParameterValidation
    ParameterValidation --> ConfigClass
    ConfigClass --> CoreNumSetting
    ConfigClass --> StandardSelection
```

The `Ramulator.py` SimObject defines two key parameters:
- `config_file`: Path to Ramulator configuration file  
- `num_cpus`: Number of CPU cores for statistics tracking

Sources: [gem5-0e86fac7254c-ramulator.patch:177-193](), [gem5-0e86fac7254c-ramulator.patch:59-94]()

## Request Processing and Callbacks

### Request Lifecycle

The integration uses a callback-based system to handle asynchronous memory request completion:

```mermaid
graph TD
    subgraph "Request Initiation"
        Gem5Request["gem5 PacketPtr"]
        AddressExtract["Extract Address"]
        RequestCreate["Create ramulator::Request"]
        CallbackBind["Bind Completion Callback"]
    end
    
    subgraph "Ramulator Processing"
        WrapperSend["wrapper->send(req)"]
        MemorySystem["Memory System Processing"]
        RequestCompletion["Request Completion"]
    end
    
    subgraph "Response Handling"
        CallbackExecution["Execute Callback"]
        ResponseQueue["Response Queue"]
        Gem5Response["Send gem5 Response"]
    end
    
    Gem5Request --> AddressExtract
    AddressExtract --> RequestCreate
    RequestCreate --> CallbackBind
    CallbackBind --> WrapperSend
    WrapperSend --> MemorySystem
    MemorySystem --> RequestCompletion
    RequestCompletion --> CallbackExecution
    CallbackExecution --> ResponseQueue
    ResponseQueue --> Gem5Response
```

### Callback Function Implementation

The integration uses C++ function objects for callbacks:
- `read_cb_func`: Bound to `readComplete()` method
- `write_cb_func`: Bound to `writeComplete()` method

Read requests are queued by address in the `reads` map until completion, while write requests are handled immediately with background completion tracking.

Sources: [gem5-0e86fac7254c-ramulator.patch:346-380](), [gem5-0e86fac7254c-ramulator.patch:408-433]()

## Timing and Synchronization

### Clock Domain Integration

```mermaid
graph LR
    subgraph "gem5 Clock Domain"
        Gem5Clock["gem5 Simulation Clock"]
        TickEvent["tick_event"]
        ScheduledTicking["Scheduled Ticking"]
    end
    
    subgraph "Ramulator Clock Domain"
        RamulatorClock["Ramulator tCK"]
        ClockConversion["ticks_per_clk"]
        WrapperTick["wrapper->tick()"]
    end
    
    subgraph "Synchronization"
        EventScheduling["Event Scheduling"]
        ClockEdgeAlignment["Clock Edge Alignment"]
        RequestStalling["Request Stalling"]
    end
    
    Gem5Clock --> TickEvent
    TickEvent --> ScheduledTicking
    ScheduledTicking --> EventScheduling
    
    RamulatorClock --> ClockConversion
    ClockConversion --> WrapperTick
    WrapperTick --> EventScheduling
    
    EventScheduling --> ClockEdgeAlignment
    ClockEdgeAlignment --> RequestStalling
```

The integration calculates `ticks_per_clk` based on Ramulator's `tCK` value and gem5's simulation clock frequency. The `tick()` method is scheduled at regular intervals to advance Ramulator's simulation state.

### Flow Control

The system implements flow control through stalling mechanisms:
- `req_stall`: Set when Ramulator cannot accept new requests
- `resp_stall`: Set when gem5 cannot accept responses
- Retry mechanism: `port.sendRetry()` called when conditions improve

Sources: [gem5-0e86fac7254c-ramulator.patch:306-313](), [gem5-0e86fac7254c-ramulator.patch:250-256]()

## Statistics Integration

The integration automatically merges Ramulator statistics into gem5's statistics system. Ramulator statistics appear in gem5 output files with the `ramulator.` prefix, enabling unified performance analysis across the entire system.

The integration also supports gem5's drain mechanism for proper simulation termination and checkpoint support.

Sources: [README.md:140-142](), [gem5-0e86fac7254c-ramulator.patch:262-274]()

---

# Page: Configuration and Setup

# Configuration and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3-config.cfg](configs/DDR3-config.cfg)
- [src/Config.cpp](src/Config.cpp)
- [src/Config.h](src/Config.h)
- [src/Request.h](src/Request.h)

</details>



This document covers how to configure and set up Ramulator simulations, including the configuration file format, key parameters, and the underlying configuration system architecture. Configuration is essential for specifying DRAM standards, memory hierarchy parameters, simulation modes, and performance tuning options.

For detailed information about the `Config` class implementation and `Request` structures used throughout the system, see [Configuration System](#6.1). For comprehensive coverage of configuration file syntax and available parameters for different DRAM standards, see [Configuration Files](#6.2).

## Configuration File Structure

Ramulator uses text-based configuration files to specify simulation parameters. The configuration format follows a simple key-value pair structure with support for comments and parameter validation.

### Configuration File Format

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(.cfg)"]
    
    subgraph "File Structure"
        Comments["Comments<br/># prefix"]
        KeyValue["Key-Value Pairs<br/>parameter = value"]
        Delimiters["Delimiters<br/>space, tab, equals"]
        EmptyLines["Empty Lines<br/>(ignored)"]
    end
    
    subgraph "Parameter Categories"
        DRAMParams["DRAM Parameters<br/>standard, speed, org"]
        MemoryHierarchy["Memory Hierarchy<br/>channels, ranks, subarrays"]
        SimulationControl["Simulation Control<br/>cpu_tick, mem_tick"]
        ProcessorConfig["Processor Config<br/>cache, translation, early_exit"]
        TracingOptions["Tracing Options<br/>record_cmd_trace, print_cmd_trace"]
        MulticoreParams["Multicore Parameters<br/>expected_limit_insts, warmup_insts"]
    end
    
    ConfigFile --> Comments
    ConfigFile --> KeyValue
    ConfigFile --> Delimiters
    ConfigFile --> EmptyLines
    
    KeyValue --> DRAMParams
    KeyValue --> MemoryHierarchy
    KeyValue --> SimulationControl
    KeyValue --> ProcessorConfig
    KeyValue --> TracingOptions
    KeyValue --> MulticoreParams
```

Sources: [configs/DDR3-config.cfg:1-32](), [src/Config.cpp:10-64]()

## Core Configuration Parameters

The following table outlines the essential configuration parameters available in Ramulator:

| Parameter | Description | Example Values | Usage |
|-----------|-------------|----------------|-------|
| `standard` | DRAM standard specification | `DDR3`, `DDR4`, `HBM`, `LPDDR4` | Selects DRAM technology |
| `channels` | Number of memory channels | `1`, `2`, `4`, `8` | Memory parallelism |
| `ranks` | Number of ranks per channel | `1`, `2`, `4` | Rank-level parallelism |
| `speed` | Speed/timing configuration | `DDR3_1600K`, `DDR4_2400R` | Performance specification |
| `org` | Organization specification | `DDR3_2Gb_x8`, `DDR4_4Gb_x8` | Capacity and width |
| `cpu_tick` | CPU clock tick ratio | `4`, `8` | Processor timing |
| `mem_tick` | Memory clock tick ratio | `1`, `2` | Memory timing |
| `cache` | Cache configuration | `no`, `L1L2`, `L3`, `all` | Cache hierarchy |

Sources: [configs/DDR3-config.cfg:5-28](), [src/Config.h:18-25]()

## Configuration System Architecture

The configuration system is built around the `Config` class, which parses configuration files and provides access to parameters throughout the simulation.

### Config Class Structure and Methods

```mermaid
graph TB
    subgraph "Config Class Components"
        ConfigClass["Config"]
        OptionsMap["std::map&lt;std::string, std::string&gt;<br/>options"]
        MemberVars["Member Variables<br/>channels, ranks, subarrays<br/>cpu_tick, mem_tick, core_num<br/>expected_limit_insts, warmup_insts"]
    end
    
    subgraph "Parsing Methods"
        Constructor["Config(const std::string& fname)"]
        ParseMethod["parse(const std::string& fname)"]
        TokenParser["Token Parser<br/>Delimiter: space, tab, equals"]
        CommentFilter["Comment Filter<br/># prefix detection"]
    end
    
    subgraph "Access Methods"
        OperatorBracket["operator[](const std::string& name)"]
        ContainsMethod["contains(const std::string& name)"]
        AddMethod["add(const std::string& name, value)"]
        GetterMethods["Getter Methods<br/>get_channels(), get_ranks()<br/>get_cpu_tick(), get_mem_tick()<br/>get_core_num(), get_expected_limit_insts()"]
    end
    
    subgraph "Configuration Queries"
        CacheQueries["Cache Queries<br/>has_l3_cache(), has_core_caches()"]
        SimulationQueries["Simulation Queries<br/>is_early_exit(), calc_weighted_speedup()"]
        TracingQueries["Tracing Queries<br/>record_cmd_trace(), print_cmd_trace()"]
    end
    
    ConfigClass --> OptionsMap
    ConfigClass --> MemberVars
    
    Constructor --> ParseMethod
    ParseMethod --> TokenParser
    ParseMethod --> CommentFilter
    TokenParser --> OptionsMap
    
    OperatorBracket --> OptionsMap
    ContainsMethod --> OptionsMap
    AddMethod --> OptionsMap
    GetterMethods --> MemberVars
    
    CacheQueries --> OptionsMap
    SimulationQueries --> OptionsMap
    TracingQueries --> OptionsMap
```

Sources: [src/Config.h:14-115](), [src/Config.cpp:6-64]()

## Configuration Parameter Categories

### DRAM Standard Configuration

DRAM standard parameters define the memory technology and its characteristics:

- **`standard`**: Specifies the DRAM technology (DDR3, DDR4, HBM, etc.)
- **`speed`**: Defines timing parameters and frequency specifications  
- **`org`**: Sets memory organization including capacity and data width

### Memory Hierarchy Configuration

Memory hierarchy parameters control the physical memory system structure:

- **`channels`**: Number of independent memory channels for parallelism
- **`ranks`**: Number of ranks per channel for additional parallelism
- **`subarrays`**: Number of subarrays for advanced parallelism techniques

### Simulation Control Parameters

These parameters control simulation timing and execution behavior:

- **`cpu_tick`** and **`mem_tick`**: Define the ratio between CPU and memory clock domains
- **`early_exit`**: Controls whether multicore simulations terminate when the first core finishes
- **`expected_limit_insts`**: Sets instruction limits for performance analysis
- **`warmup_insts`**: Specifies warmup period before statistics collection

Sources: [configs/DDR3-config.cfg:5-28](), [src/Config.h:47-64]()

## Request Structure Integration

The configuration system works closely with the `Request` structure, which represents memory requests throughout the simulation:

```mermaid
graph LR
    subgraph "Request Class Structure"
        RequestClass["Request"]
        AddressInfo["Address Information<br/>addr (long)<br/>addr_vec (vector&lt;int&gt;)"]
        RequestType["Request::Type<br/>READ, WRITE, REFRESH<br/>POWERDOWN, SELFREFRESH<br/>EXTENSION"]
        TimingInfo["Timing Information<br/>arrive, depart (long)"]
        CoreInfo["Core Information<br/>coreid (int)"]
        CallbackInfo["Callback Function<br/>function&lt;void(Request&)&gt; callback"]
        CommandFlag["Command Flag<br/>is_first_command (bool)"]
    end
    
    subgraph "Configuration Impact"
        ChannelMapping["Channel Mapping<br/>Based on channels config"]
        RankMapping["Rank Mapping<br/>Based on ranks config"]
        AddressTranslation["Address Translation<br/>Based on translation config"]
        CoreConfiguration["Core Configuration<br/>Based on core_num config"]
    end
    
    RequestClass --> AddressInfo
    RequestClass --> RequestType
    RequestClass --> TimingInfo
    RequestClass --> CoreInfo
    RequestClass --> CallbackInfo
    RequestClass --> CommandFlag
    
    AddressInfo --> ChannelMapping
    AddressInfo --> RankMapping
    AddressInfo --> AddressTranslation
    CoreInfo --> CoreConfiguration
```

Sources: [src/Request.h:12-49](), [src/Config.h:55-64]()

## Configuration Usage in Simulation

The configuration system integrates with all major simulation components through standardized interfaces and parameter access patterns. The `Config` object is typically passed to constructors and initialization methods throughout the simulation framework, ensuring consistent parameter access across memory controllers, DRAM models, and processor components.

Configuration parameters directly influence memory system instantiation through the factory pattern, determine simulation execution modes, and control performance analysis features such as statistics collection and trace generation.

Sources: [src/Config.h:14-115](), [src/Config.cpp:6-64](), [configs/DDR3-config.cfg:1-32]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Config.cpp](src/Config.cpp)
- [src/Config.h](src/Config.h)
- [src/Request.h](src/Request.h)

</details>



## Purpose and Scope

This document covers the core configuration infrastructure in Ramulator, focusing on the `Config` class and `Request` structures that provide the foundation for parameterizing simulations and managing memory requests throughout the system. The configuration system handles parsing of configuration files, storing simulation parameters, and providing standardized interfaces for accessing these parameters across all Ramulator components.

For information about the actual configuration file formats and available parameters for different DRAM standards, see [Configuration Files](#6.2).

## Overview

The configuration system in Ramulator consists of two primary components:

- **Config Class**: Manages simulation parameters, parses configuration files, and provides accessor methods for various system components
- **Request Structure**: Defines the standard format for memory requests flowing through the simulation

These components work together to provide a centralized configuration management system that supports different simulation modes and DRAM standards.

## Config Class Architecture

### Core Structure

The `Config` class serves as the central repository for all simulation parameters. It maintains both a generic key-value store and specific member variables for frequently accessed parameters.

```mermaid
classDiagram
    class Config {
        -map~string,string~ options
        -int channels
        -int ranks  
        -int subarrays
        -int cpu_tick
        -int mem_tick
        -int core_num
        -long expected_limit_insts
        -long warmup_insts
        +Config()
        +Config(string fname)
        +parse(string fname)
        +operator[](string name) string
        +contains(string name) bool
        +add(string name, string value)
        +get_channels() int
        +get_ranks() int
        +get_subarrays() int
        +has_l3_cache() bool
        +has_core_caches() bool
        +is_early_exit() bool
        +record_cmd_trace() bool
    }
```

**Sources**: [src/Config.h:14-115]()

### Configuration Parameter Categories

The configuration system organizes parameters into several categories:

| Category | Parameters | Purpose |
|----------|------------|---------|
| **Memory Hierarchy** | `channels`, `ranks`, `subarrays` | Physical memory organization |
| **Timing** | `cpu_tick`, `mem_tick` | Clock domain specifications |
| **Simulation Control** | `expected_limit_insts`, `warmup_insts`, `core_num` | Simulation boundaries and multicore setup |
| **Cache Configuration** | `cache` | Cache hierarchy enablement |
| **Debug/Analysis** | `early_exit`, `record_cmd_trace`, `print_cmd_trace` | Debugging and tracing controls |

**Sources**: [src/Config.h:18-25](), [src/Config.cpp:47-61]()

## Request Structure

### Request Class Definition

The `Request` class provides a standardized format for memory operations flowing through the simulation system.

```mermaid
classDiagram
    class Request {
        +bool is_first_command
        +long addr
        +vector~int~ addr_vec
        +int coreid
        +Type type
        +long arrive
        +long depart
        +function~void(Request&)~ callback
        +Request(long addr, Type type, int coreid)
        +Request(long addr, Type type, function callback, int coreid)
        +Request(vector addr_vec, Type type, function callback, int coreid)
    }
    
    class Type {
        <<enumeration>>
        READ
        WRITE
        REFRESH
        POWERDOWN
        SELFREFRESH
        EXTENSION
        MAX
    }
    
    Request --> Type : contains
```

**Sources**: [src/Request.h:12-49]()

### Request Types and Usage

The request system supports multiple operation types that correspond to different DRAM commands and system operations:

- **READ/WRITE**: Standard memory operations initiated by processors or traces
- **REFRESH**: Memory refresh operations for data integrity
- **POWERDOWN/SELFREFRESH**: Power management operations
- **EXTENSION**: Extensible type for custom operations

**Sources**: [src/Request.h:22-31]()

## Configuration Parsing Process

### File Format Processing

The configuration parsing follows a simple key-value format with specific parsing rules:

```mermaid
flowchart TD
    Start["parse(filename)"] --> Open["Open config file"]
    Open --> ReadLine["Read next line"]
    ReadLine --> CheckEmpty{"Empty line?"}
    CheckEmpty -->|Yes| ReadLine
    CheckEmpty -->|No| CheckComment{"Comment line (#)?"}
    CheckComment -->|Yes| ReadLine
    CheckComment -->|No| Tokenize["Tokenize with delimiters"]
    Tokenize --> Validate{"Exactly 2 tokens?"}
    Validate -->|No| Error["Assert failure"]
    Validate -->|Yes| Store["Store in options map"]
    Store --> CheckSpecial{"Special parameter?"}
    CheckSpecial -->|Yes| SetSpecific["Set specific member variable"]
    CheckSpecial -->|No| Continue
    SetSpecific --> Continue["Continue"]
    Continue --> ReadLine
    ReadLine --> EOF{"End of file?"}
    EOF -->|No| ReadLine
    EOF -->|Yes| Close["Close file"]
```

**Sources**: [src/Config.cpp:10-64]()

### Parameter Access Patterns

The configuration system provides multiple access patterns for different use cases:

```mermaid
graph LR
    subgraph "Generic Access"
        A["config[\"param_name\"]"] --> B["String value or empty"]
        C["config.contains(\"param_name\")"] --> D["Boolean check"]
    end
    
    subgraph "Typed Access"
        E["config.get_channels()"] --> F["int channels"]
        G["config.get_cpu_tick()"] --> H["int cpu_tick"]
        I["config.get_core_num()"] --> J["int core_num"]
    end
    
    subgraph "Boolean Logic"
        K["config.has_l3_cache()"] --> L["Cache configuration logic"]
        M["config.is_early_exit()"] --> N["Simulation control logic"]
        O["config.record_cmd_trace()"] --> P["Debug trace control"]
    end
```

**Sources**: [src/Config.h:31-37](), [src/Config.h:57-64](), [src/Config.h:66-114]()

## Integration with Simulation Components

### Configuration Distribution

The configuration system integrates with major simulation components through standardized interfaces:

```mermaid
graph TD
    subgraph "Config System"
        Config["Config Class"]
        ConfigFile["Configuration File"]
    end
    
    subgraph "Memory System"
        Memory["Memory&lt;T&gt;"]
        Controller["Controller&lt;T&gt;"]
        DRAM["DRAM&lt;T&gt;"]
    end
    
    subgraph "Processor System"
        Processor["Processor"]
        Core["Core"]
        Cache["Cache"]
    end
    
    subgraph "Simulation Engine"
        Main["Main Simulation Loop"]
        Factory["MemoryFactory"]
    end
    
    ConfigFile --> Config
    Config --> Memory
    Config --> Processor
    Config --> Main
    Config --> Factory
    
    Memory --> Controller
    Memory --> DRAM
    Processor --> Core
    Processor --> Cache
    
    Factory --> Memory
```

**Sources**: [src/Config.h:14-115]()

### Request Flow Integration

Requests created throughout the system follow standardized patterns for integration with the memory hierarchy:

```mermaid
sequenceDiagram
    participant Proc as "Processor/Trace"
    participant Req as "Request"
    participant Mem as "Memory System"
    participant Ctrl as "Controller"
    
    Proc->>+Req: Create Request(addr, type, callback)
    Req->>Req: Set coreid, arrive time
    Proc->>+Mem: send(Request)
    Mem->>Mem: Address mapping
    Mem->>+Ctrl: enqueue(Request)
    Ctrl->>Ctrl: Schedule and execute
    Ctrl->>Req: Set depart time
    Ctrl->>-Req: Execute callback
    Req->>-Proc: Request completion
    Mem->>-Proc: Return success
```

**Sources**: [src/Request.h:33-42]()

## Advanced Configuration Features

### Cache Configuration Logic

The configuration system includes specialized logic for cache hierarchy management:

```mermaid
flowchart TD
    CacheParam["cache parameter"] --> CheckValue{"Parameter value?"}
    CheckValue -->|"all"| EnableBoth["Enable L1/L2 + L3"]
    CheckValue -->|"L1L2"| EnableCore["Enable L1/L2 only"]
    CheckValue -->|"L3"| EnableL3["Enable L3 only"]
    CheckValue -->|missing| DisableAll["Disable all caches"]
    
    EnableBoth --> CoreCache["has_core_caches() = true"]
    EnableBoth --> L3Cache["has_l3_cache() = true"]
    EnableCore --> CoreCacheOnly["has_core_caches() = true"]
    EnableL3 --> L3CacheOnly["has_l3_cache() = true"]
```

**Sources**: [src/Config.h:66-81]()

### Trace and Debug Configuration

The system provides flexible debugging and tracing capabilities through boolean configuration flags:

- `early_exit`: Controls whether simulation terminates early (default: true)
- `record_cmd_trace`: Enables command trace recording (default: false)  
- `print_cmd_trace`: Enables command trace printing (default: false)

**Sources**: [src/Config.h:82-114]()

## Configuration Validation and Error Handling

The configuration parsing includes basic validation mechanisms:

- **File existence**: Asserts that configuration files can be opened
- **Line format**: Requires exactly two tokens per configuration line
- **Parameter overwrite protection**: Prevents duplicate parameter definitions

**Sources**: [src/Config.cpp:13](), [src/Config.cpp:43](), [src/Config.h:47-53]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3-config.cfg](configs/DDR3-config.cfg)
- [configs/DDR4-config.cfg](configs/DDR4-config.cfg)

</details>



Configuration files in Ramulator define the parameters for DRAM simulation runs, including memory organization, timing specifications, and simulation control settings. These files use a simple key-value format and are parsed by the configuration system to initialize DRAM standards and simulation behavior.

For information about the underlying Config class and how configuration parameters are processed programmatically, see [Configuration System](#6.1).

## Configuration File Format

Ramulator configuration files use a straightforward text-based format with the following characteristics:

- **Comments**: Lines beginning with `#` are treated as comments
- **Key-Value Pairs**: Configuration parameters use the format `key = value`
- **Whitespace**: Leading and trailing whitespace is ignored
- **File Extension**: Configuration files typically use the `.cfg` extension

The basic structure follows this pattern:

```
# Comment describing the configuration
parameter_name = parameter_value
# Additional comments explaining specific parameters
another_parameter = another_value
```

Sources: [configs/DDR3-config.cfg:1-32](), [configs/DDR4-config.cfg:1-32]()

## Configuration Parameter Categories

Configuration parameters in Ramulator are organized into several logical categories that control different aspects of the simulation:

```mermaid
graph TD
    ConfigFile["Configuration File<br/>(.cfg)"]
    
    subgraph "Core DRAM Parameters"
        Standard["standard<br/>(DDR3, DDR4, HBM, etc.)"]
        Channels["channels<br/>(Memory channels)"]
        Ranks["ranks<br/>(Ranks per channel)"]
        Speed["speed<br/>(Timing specification)"]
        Organization["org<br/>(Density and width)"]
    end
    
    subgraph "Tracing Parameters"
        RecordTrace["record_cmd_trace<br/>(on/off)"]
        PrintTrace["print_cmd_trace<br/>(on/off)"]
    end
    
    subgraph "CPU Simulation Parameters"
        CPUTick["cpu_tick<br/>(CPU clock ratio)"]
        MemTick["mem_tick<br/>(Memory clock ratio)"]
    end
    
    subgraph "Multicore Parameters"
        EarlyExit["early_exit<br/>(on/off)"]
        ExpectedLimit["expected_limit_insts<br/>(Instruction limit)"]
        WarmupInsts["warmup_insts<br/>(Warmup instructions)"]
    end
    
    subgraph "Cache and Translation"
        Cache["cache<br/>(no/L1L2/L3/all)"]
        Translation["translation<br/>(None/Random)"]
    end
    
    ConfigFile --> Standard
    ConfigFile --> Channels
    ConfigFile --> Ranks
    ConfigFile --> Speed
    ConfigFile --> Organization
    ConfigFile --> RecordTrace
    ConfigFile --> PrintTrace
    ConfigFile --> CPUTick
    ConfigFile --> MemTick
    ConfigFile --> EarlyExit
    ConfigFile --> ExpectedLimit
    ConfigFile --> WarmupInsts
    ConfigFile --> Cache
    ConfigFile --> Translation
```

Sources: [configs/DDR3-config.cfg:5-29](), [configs/DDR4-config.cfg:5-29]()

## Core DRAM Parameters

The core DRAM parameters define the fundamental characteristics of the memory system being simulated:

| Parameter | Description | Example Values |
|-----------|-------------|----------------|
| `standard` | DRAM technology standard | `DDR3`, `DDR4`, `HBM`, `LPDDR4` |
| `channels` | Number of memory channels | `1`, `2`, `4`, `8` |
| `ranks` | Number of ranks per channel | `1`, `2`, `4` |
| `speed` | Speed/timing specification | `DDR3_1600K`, `DDR4_2400R` |
| `org` | Memory organization (density × width) | `DDR3_2Gb_x8`, `DDR4_4Gb_x8` |

### DRAM Standard Selection

The `standard` parameter determines which DRAM model implementation will be instantiated by the Memory Factory system. Each standard corresponds to a specific DRAM class implementation:

```mermaid
graph LR
    StandardParam["standard = DDR4"]
    
    subgraph "MemoryFactory Selection"
        Factory["MemoryFactory<T>"]
        CreateMethod["create() method"]
    end
    
    subgraph "DRAM Implementations"
        DDR3Class["DDR3<T> class"]
        DDR4Class["DDR4<T> class"]
        HBMClass["HBM<T> class"]
        LPDDRClass["LPDDR4<T> class"]
    end
    
    StandardParam --> Factory
    Factory --> CreateMethod
    CreateMethod --> DDR4Class
    CreateMethod -.-> DDR3Class
    CreateMethod -.-> HBMClass
    CreateMethod -.-> LPDDRClass
```

### Speed and Organization Parameters

The `speed` and `org` parameters work together to define the specific variant of a DRAM standard:

- **Speed Parameters**: Define timing specifications (e.g., `DDR3_1600K` for DDR3-1600 with 1600 MT/s data rate)
- **Organization Parameters**: Define memory density and data width (e.g., `DDR3_2Gb_x8` for 2Gb density with 8-bit width)

Sources: [configs/DDR3-config.cfg:5-9](), [configs/DDR4-config.cfg:5-9]()

## Tracing and Debug Parameters

Ramulator provides command-level tracing capabilities for debugging and analysis:

| Parameter | Values | Description |
|-----------|--------|-------------|
| `record_cmd_trace` | `on`, `off` | Records DRAM commands to trace file |
| `print_cmd_trace` | `on`, `off` | Prints DRAM commands to console |

Both parameters default to `off` to avoid performance overhead during normal simulation runs.

Sources: [configs/DDR3-config.cfg:10-13](), [configs/DDR4-config.cfg:10-13]()

## CPU Simulation Parameters

For CPU trace simulation mode, timing relationships between the processor and memory system are configured using clock tick ratios:

| Parameter | Description | DDR3 Example | DDR4 Example |
|-----------|-------------|--------------|--------------|
| `cpu_tick` | CPU clock cycles per simulation tick | `4` | `8` |
| `mem_tick` | Memory clock cycles per simulation tick | `1` | `3` |

These parameters establish the relative clock frequencies between the CPU and memory subsystems, enabling accurate timing simulation.

Sources: [configs/DDR3-config.cfg:16-17](), [configs/DDR4-config.cfg:16-17]()

## Multicore Simulation Parameters

When running multicore workloads, several parameters control simulation behavior and statistics collection:

### Early Exit Control

```
early_exit = on
```

When enabled, all cores terminate when the first core completes its workload. When disabled, simulation continues until all cores finish.

### Instruction Limits and Warmup

```
expected_limit_insts = 200000000
warmup_insts = 0
```

- **`expected_limit_insts`**: Sets per-core instruction limit for statistics collection. Statistics are recorded when each core reaches this limit or completes its trace.
- **`warmup_insts`**: Number of instructions to execute before beginning statistics collection, allowing system state to stabilize.

Sources: [configs/DDR3-config.cfg:19-25](), [configs/DDR4-config.cfg:19-25]()

## Cache and Address Translation Parameters

### Cache Hierarchy Configuration

```
cache = no
```

The `cache` parameter controls which cache levels are included in the simulation:

| Value | Description |
|-------|-------------|
| `no` | No cache simulation (direct CPU-to-memory) |
| `L1L2` | L1 and L2 cache levels |
| `L3` | L3 cache level only |
| `all` | Complete cache hierarchy |

### Address Translation

```
translation = None
```

The `translation` parameter configures virtual-to-physical address translation:

| Value | Description |
|-------|-------------|
| `None` | No address translation (physical addresses) |
| `Random` | Random address translation mapping |

Sources: [configs/DDR3-config.cfg:26-29](), [configs/DDR4-config.cfg:26-29]()

## Configuration File Usage

Configuration files are typically loaded during simulation initialization and parsed by the configuration system. The parameters are used to:

1. **Initialize DRAM Models**: Core DRAM parameters are passed to the Memory Factory for instantiating the appropriate DRAM standard implementation
2. **Configure Simulation Control**: Tracing, multicore, and timing parameters control simulation behavior
3. **Set Up Processor Components**: Cache and translation parameters configure the CPU simulation subsystem

The configuration system validates parameter values and ensures compatibility between different settings before beginning simulation execution.

Sources: [configs/DDR3-config.cfg:1-32](), [configs/DDR4-config.cfg:1-32]()

---

# Page: Analysis and Testing

# Analysis and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/StatType.cpp](src/StatType.cpp)
- [src/StatType.h](src/StatType.h)
- [src/Statistics.h](src/Statistics.h)
- [test_ddr3.py](test_ddr3.py)

</details>



This document covers Ramulator's capabilities for analyzing simulation results and testing the simulator's correctness and performance. The analysis framework centers around a comprehensive statistics collection system that tracks performance metrics during simulation, while the testing infrastructure provides tools for benchmarking and cross-simulator validation.

For detailed information about configuring simulations, see [Configuration and Setup](#6). For integration with external simulators, see [Integration and Interfaces](#5).

## Overview

Ramulator provides two main analysis and testing capabilities:

1. **Statistics Framework** - A comprehensive system for collecting, aggregating, and reporting performance metrics during simulation
2. **Testing Infrastructure** - Tools for benchmarking Ramulator against other DRAM simulators and validating correctness

The statistics system supports both standalone operation and integration with gem5, while the testing infrastructure enables comparative analysis across multiple simulator platforms.

## Core Components Architecture

```mermaid
graph TB
    subgraph "Statistics Framework"
        StatBase["StatBase<br/>Base Statistics Class"]
        StatList["StatList<br/>Statistics Management"]
        StatTypes["Statistical Types"]
        Output["Statistics Output"]
    end
    
    subgraph "Statistical Types"
        Scalar["Stats::Scalar<br/>Simple Counters"]
        Average["Stats::Average<br/>Time-weighted Averages"]
        Vector["Stats::Vector<br/>Array of Scalars"]
        Distribution["Stats::Distribution<br/>Value Distributions"]
        Histogram["Stats::Histogram<br/>Dynamic Histograms"]
    end
    
    subgraph "Wrapper Layer"
        ScalarStat["ScalarStat<br/>Ramulator Wrapper"]
        AverageStat["AverageStat<br/>Ramulator Wrapper"]
        VectorStat["VectorStat<br/>Ramulator Wrapper"]
        DistributionStat["DistributionStat<br/>Ramulator Wrapper"]
    end
    
    subgraph "Testing Infrastructure"
        TestScript["test_ddr3.py<br/>Cross-simulator Testing"]
        TraceGen["Trace Generation<br/>gen_random(), gen_stream()"]
        SimCompare["Simulator Comparison<br/>Ramulator, DRAMSim2, USIMM, etc."]
        PerfMeasure["Performance Measurement<br/>Runtime, Memory, Cycles"]
    end
    
    subgraph "Integration Points"
        Gem5Stats["gem5 Statistics<br/>Stats::* classes"]
        StandaloneStats["Standalone Statistics<br/>Custom StatType classes"]
        TraceFormats["Multiple Trace Formats<br/>ramulator, usimm, drsim, nvmain"]
    end
    
    StatBase --> StatTypes
    StatList --> StatBase
    StatBase --> Output
    
    Scalar --> ScalarStat
    Average --> AverageStat
    Vector --> VectorStat
    Distribution --> DistributionStat
    
    TestScript --> TraceGen
    TestScript --> SimCompare
    SimCompare --> PerfMeasure
    
    ScalarStat --> Gem5Stats
    ScalarStat --> StandaloneStats
    TraceGen --> TraceFormats
```

Sources: [src/StatType.h:1-669](), [src/Statistics.h:1-246](), [test_ddr3.py:1-171]()

## Statistics Collection Flow

The statistics framework operates through a hierarchical collection system that automatically registers and manages performance metrics:

```mermaid
graph TD
    subgraph "Registration Phase"
        StatCreation["Statistic Creation<br/>ScalarStat, VectorStat, etc."]
        AutoRegister["Automatic Registration<br/>all_stats.push_back()"]
        StatList["StatList Registration<br/>statlist.add()"]
    end
    
    subgraph "Collection Phase"
        SimEvents["Simulation Events<br/>Memory Requests, DRAM Operations"]
        StatUpdate["Statistic Updates<br/>operator++, operator+=, sample()"]
        TimeTracking["Time Tracking<br/>curTick, prepare()"]
    end
    
    subgraph "Output Phase"
        PrepareStats["Prepare Statistics<br/>stat.prepare()"]
        FilterStats["Filter Statistics<br/>is_display(), is_nozero()"]
        PrintStats["Print Statistics<br/>stat.print()"]
        OutputFile["Output File<br/>*.stats"]
    end
    
    subgraph "Stat Types Processing"
        ScalarProcess["Scalar Processing<br/>Simple Value Storage"]
        AverageProcess["Average Processing<br/>Time-weighted Calculation"]
        VectorProcess["Vector Processing<br/>Element-wise Operations"]
        DistProcess["Distribution Processing<br/>Bucket Management"]
    end
    
    StatCreation --> AutoRegister
    AutoRegister --> StatList
    
    SimEvents --> StatUpdate
    StatUpdate --> TimeTracking
    
    StatUpdate --> ScalarProcess
    StatUpdate --> AverageProcess
    StatUpdate --> VectorProcess
    StatUpdate --> DistProcess
    
    TimeTracking --> PrepareStats
    PrepareStats --> FilterStats
    FilterStats --> PrintStats
    PrintStats --> OutputFile
```

The `all_stats` vector at [src/StatType.h:35]() automatically collects all created statistics, while the `StatList` class at [src/StatType.h:86-117]() manages output formatting and filtering.

Sources: [src/StatType.h:34-84](), [src/StatType.h:86-117](), [src/Statistics.h:45-111]()

## Testing Infrastructure Components

The testing system provides comprehensive benchmarking and validation capabilities through automated trace generation and cross-simulator comparison:

```mermaid
graph TB
    subgraph "Trace Generation System"
        TraceTypes["Trace Types<br/>Random, Stream"]
        GenRandom["gen_random()<br/>Random Address Patterns"]
        GenStream["gen_stream()<br/>Sequential Access Patterns"]
        TraceFormats["Output Formats<br/>ramulator, usimm, drsim, nvmain"]
    end
    
    subgraph "Simulator Integration"
        RamulatorSim["Ramulator<br/>./ramulator configs/DDR3-config.cfg"]
        DRAMSim2["DRAMSim2<br/>DRAMSim -t trace -s system.ini"]
        USIMM["USIMM<br/>usimm 2Gb_x8.vi trace"]
        DrSim["DrSim<br/>drsim --config ddr3-1600.cfg"]
        NVMain["NVMain<br/>nvmain.fast config trace"]
    end
    
    subgraph "Performance Measurement"
        RuntimeMeasure["Runtime Measurement<br/>psutil.Process.cpu_times()"]
        MemoryMeasure["Memory Measurement<br/>psutil.Process.memory_info()"]
        CycleMeasure["Cycle Measurement<br/>parse_clk() methods"]
        ResultCompare["Result Comparison<br/>Cross-simulator Validation"]
    end
    
    subgraph "Output Analysis"
        ResultDict["Result Dictionary<br/>Trace, Cycles, Runtime, Memory"]
        StatsParsing["Statistics Parsing<br/>Simulator-specific Output"]
        ReportGen["Report Generation<br/>Formatted Results"]
    end
    
    TraceTypes --> GenRandom
    TraceTypes --> GenStream
    GenRandom --> TraceFormats
    GenStream --> TraceFormats
    
    TraceFormats --> RamulatorSim
    TraceFormats --> DRAMSim2
    TraceFormats --> USIMM
    TraceFormats --> DrSim
    TraceFormats --> NVMain
    
    RamulatorSim --> RuntimeMeasure
    RamulatorSim --> MemoryMeasure
    RamulatorSim --> CycleMeasure
    
    RuntimeMeasure --> ResultDict
    MemoryMeasure --> ResultDict
    CycleMeasure --> ResultDict
    ResultDict --> ResultCompare
    ResultCompare --> ReportGen
    
    CycleMeasure --> StatsParsing
    StatsParsing --> ReportGen
```

The main testing script implements the `Sim` base class at [test_ddr3.py:11-18]() with specific implementations for each simulator, including `Ramulator` at [test_ddr3.py:20-31](), `DRAMSim2` at [test_ddr3.py:32-45](), and others.

Sources: [test_ddr3.py:11-82](), [test_ddr3.py:83-99](), [test_ddr3.py:101-168]()

## Statistics Framework Integration

The statistics system provides dual-mode operation supporting both standalone and gem5-integrated execution:

| Mode | Base Classes | Wrapper Classes | Output Method |
|------|--------------|-----------------|---------------|
| Standalone | `Stats::Scalar`, `Stats::Vector` | `ScalarStat`, `VectorStat` | Custom `StatType.h` system |
| gem5 Integration | `gem5::Stats::Scalar`, `gem5::Stats::Vector` | `ScalarStat`, `VectorStat` | gem5 statistics framework |

The integration is controlled by the `INTEGRATED_WITH_GEM5` preprocessor directive at [src/Statistics.h:11](), which switches between implementation backends while maintaining identical API through the wrapper classes at [src/Statistics.h:189-232]().

Key statistic types include:
- **ScalarStat** - Simple counters for events like memory requests
- **AverageStat** - Time-weighted averages for metrics like queue occupancy  
- **VectorStat** - Arrays of scalars for per-bank or per-channel metrics
- **DistributionStat** - Value distributions for latency analysis

Sources: [src/Statistics.h:7-16](), [src/Statistics.h:45-111](), [src/Statistics.h:189-232]()

## Cross-Simulator Testing Workflow

The testing infrastructure enables comprehensive validation through automated comparison across multiple DRAM simulators:

```mermaid
graph LR
    subgraph "Test Configuration"
        TestParams["Test Parameters<br/>n_reqs, rw_ratio, trace_type"]
        SimList["Simulator List<br/>sims = [Ramulator(), DRAMSim2(), ...]"]
        TraceConfig["Trace Configuration<br/>tempfile.NamedTemporaryFile()"]
    end
    
    subgraph "Trace Generation"
        MakeCB["make_cb(files)<br/>Multi-format Callback"]
        RandomTrace["Random Trace<br/>gen_random(cb, n, rw, s, bits)"]
        StreamTrace["Stream Trace<br/>gen_stream(cb, n, rw)"]
        TraceFiles["Trace Files<br/>{name: tempfile} dict"]
    end
    
    subgraph "Simulation Execution"
        SimLoop["Simulator Loop<br/>for sim in sims"]
        ProcessLaunch["Process Launch<br/>subprocess.Popen(sim.argv())"]
        MonitorLoop["Monitoring Loop<br/>psutil.Process monitoring"]
        ResultParsing["Result Parsing<br/>sim.parse_clk()"]
    end
    
    subgraph "Performance Analysis"
        MetricCollection["Metric Collection<br/>Runtime, Memory, Cycles"]
        ResultDict["Result Dictionary<br/>per-simulator results"]
        CrossValidation["Cross Validation<br/>Cycle count comparison"]
        ReportOutput["Report Output<br/>Formatted results"]
    end
    
    TestParams --> SimList
    TestParams --> TraceConfig
    TraceConfig --> MakeCB
    MakeCB --> RandomTrace
    MakeCB --> StreamTrace
    RandomTrace --> TraceFiles
    StreamTrace --> TraceFiles
    
    TraceFiles --> SimLoop
    SimLoop --> ProcessLaunch
    ProcessLaunch --> MonitorLoop
    MonitorLoop --> ResultParsing
    
    ResultParsing --> MetricCollection
    MetricCollection --> ResultDict
    ResultDict --> CrossValidation
    CrossValidation --> ReportOutput
```

The testing system uses the `main()` function at [test_ddr3.py:101-168]() to orchestrate the entire workflow, with performance monitoring via `psutil` at [test_ddr3.py:146-156]() and result parsing through simulator-specific `parse_clk()` methods.

Sources: [test_ddr3.py:101-168](), [test_ddr3.py:83-99](), [test_ddr3.py:20-82]()

---

# Page: Statistics Framework

# Statistics Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/StatType.cpp](src/StatType.cpp)
- [src/StatType.h](src/StatType.h)
- [src/Statistics.h](src/Statistics.h)

</details>



The Statistics Framework provides comprehensive performance metric collection, aggregation, and reporting capabilities for Ramulator simulations. It supports both standalone operation and integration with gem5, offering a rich set of statistical data types from simple counters to complex distributions and histograms.

For information about configuration parameters that control statistics output, see [Configuration System](#6.1). For details about testing and benchmarking tools that analyze statistics, see [Testing Infrastructure](#7.2).

## Architecture Overview

The Statistics Framework operates in dual modes: standalone Ramulator statistics and gem5-integrated statistics. The framework automatically detects the integration mode and provides appropriate wrappers to ensure consistent functionality across both environments.

### Statistics Framework Architecture
```mermaid
graph TB
    subgraph "Statistics Integration Layer"
        Detect["Integration Detection<br/>#ifdef INTEGRATED_WITH_GEM5"]
        StatsH["Statistics.h<br/>Wrapper Classes"]
        StatTypeH["StatType.h<br/>Core Implementation"]
    end
    
    subgraph "Core Statistics Engine"
        StatBase["StatBase<br/>Base Class"]
        StatList["StatList<br/>Collection Manager"]
        AllStats["all_stats<br/>Global Registry"]
    end
    
    subgraph "Statistic Types"
        Scalar["Scalar<br/>Simple Counters"]
        Average["Average<br/>Time-Weighted"]
        Vector["Vector<br/>Arrays of Stats"]
        Distribution["Distribution<br/>Histograms"]
        Histogram["Histogram<br/>Dynamic Buckets"]
    end
    
    subgraph "Wrapper Classes (gem5 Mode)"
        ScalarStat["ScalarStat"]
        VectorStat["VectorStat"] 
        DistributionStat["DistributionStat"]
        AverageStat["AverageStat"]
    end
    
    subgraph "Output System"
        Flags["Flags<br/>Display Control"]
        Print["print()<br/>Formatted Output"]
        FileOut["File Output<br/>.stats files"]
    end
    
    Detect --> StatsH
    Detect --> StatTypeH
    StatsH --> ScalarStat
    StatsH --> VectorStat
    StatsH --> DistributionStat
    StatsH --> AverageStat
    
    StatTypeH --> StatBase
    StatBase --> StatList
    StatBase --> AllStats
    
    StatBase --> Scalar
    StatBase --> Average
    StatBase --> Vector
    StatBase --> Distribution
    StatBase --> Histogram
    
    ScalarStat --> Scalar
    VectorStat --> Vector
    DistributionStat --> Distribution
    AverageStat --> Average
    
    StatList --> Flags
    StatList --> Print
    Print --> FileOut
```

Sources: [src/Statistics.h:6-15](), [src/StatType.h:34-36](), [src/StatType.h:86-119]()

## Core Statistics Types

The framework provides several fundamental statistic types, each designed for specific measurement scenarios. All types inherit from common base classes that provide consistent interfaces for registration, output, and lifecycle management.

### Scalar Statistics

**Scalar** statistics are the most basic type, representing simple counters or values that can be incremented, decremented, or set directly.

```mermaid
graph TB
    subgraph "Scalar Hierarchy"
        ScalarBase["ScalarBase&lt;ScalarType&gt;<br/>Template Base"]
        Scalar["Scalar<br/>Mutable Counter"]
        ConstValue["ConstValue<br/>Constant Value"]
        Average["Average<br/>Time-Weighted"]
    end
    
    subgraph "Operations"
        Increment["++, --<br/>Increment/Decrement"]
        Assignment["=, +=, -=<br/>Assignment Operators"]
        Value["value()<br/>Get Current Value"]
        Result["result()<br/>Get Final Result"]
    end
    
    subgraph "Wrapper (gem5 mode)"
        ScalarStat["ScalarStat<br/>Wrapper Class"]
        AverageStat["AverageStat<br/>Average Wrapper"]
    end
    
    ScalarBase --> Scalar
    ScalarBase --> ConstValue
    ScalarBase --> Average
    
    Scalar --> Increment
    Scalar --> Assignment
    Scalar --> Value
    Scalar --> Result
    
    ScalarStat --> Scalar
    AverageStat --> Average
```

Sources: [src/StatType.h:187-206](), [src/StatType.h:237-265](), [src/StatType.h:269-321](), [src/Statistics.h:189-197]()

### Vector Statistics

**Vector** statistics represent arrays of scalar values, useful for tracking metrics across multiple channels, cores, or other indexed entities.

```mermaid
graph TB
    subgraph "Vector Implementation"
        VectorBase["VectorBase&lt;Derived, Element&gt;<br/>Template Base"]
        Vector["Vector<br/>Array of Scalars"]
        AverageVector["AverageVector<br/>Array of Averages"]
        DataVector["data[Element]<br/>Internal Storage"]
    end
    
    subgraph "Vector Operations"
        Init["init(size)<br/>Initialize Size"]
        Index["operator[]<br/>Element Access"]
        Total["total()<br/>Sum All Elements"]
        VResult["vresult()<br/>Get All Results"]
    end
    
    subgraph "Wrappers"
        VectorStat["VectorStat<br/>Vector Wrapper"]
        AverageVectorStat["AverageVectorStat<br/>Average Vector Wrapper"]
    end
    
    VectorBase --> Vector
    VectorBase --> AverageVector
    VectorBase --> DataVector
    
    Vector --> Init
    Vector --> Index
    Vector --> Total
    Vector --> VResult
    
    VectorStat --> Vector
    AverageVectorStat --> AverageVector
```

Sources: [src/StatType.h:323-405](), [src/StatType.h:407-411](), [src/Statistics.h:199-203]()

### Distribution and Histogram Statistics

**Distribution** and **Histogram** statistics collect sample data and organize it into buckets for statistical analysis, supporting both fixed-range distributions and dynamic histograms.

```mermaid
graph TB
    subgraph "Distribution Types"
        DistBase["DistStatBase&lt;StatType&gt;<br/>Distribution Base"]
        Distribution["Distribution<br/>Fixed Range Buckets"]
        Histogram["Histogram<br/>Dynamic Buckets"]
    end
    
    subgraph "Distribution Components"
        Buckets["cvec[Counter]<br/>Bucket Counters"]
        Params["min, max, bucket_size<br/>Range Parameters"]
        Stats["sum, squares, samples<br/>Summary Statistics"]
        Overflow["underflow, overflow<br/>Out-of-Range Tracking"]
    end
    
    subgraph "Histogram Growth"
        GrowUp["grow_up()<br/>Expand Upper Range"]
        GrowOut["grow_out()<br/>Expand Both Ends"]
        GrowConvert["grow_convert()<br/>Convert to Bidirectional"]
    end
    
    subgraph "Operations"
        Sample["sample(val, n)<br/>Add Sample"]
        Add["add(dist)<br/>Merge Distributions"]
        Reset["reset()<br/>Clear Data"]
    end
    
    DistBase --> Distribution
    DistBase --> Histogram
    
    Distribution --> Buckets
    Distribution --> Params
    Distribution --> Stats
    Distribution --> Overflow
    
    Histogram --> GrowUp
    Histogram --> GrowOut
    Histogram --> GrowConvert
    
    Distribution --> Sample
    Histogram --> Sample
    Distribution --> Add
    Histogram --> Add
    Distribution --> Reset
    Histogram --> Reset
```

Sources: [src/StatType.h:413-527](), [src/StatType.h:529-581](), [src/StatType.cpp:17-151](), [src/Statistics.h:205-226]()

## Statistics Registration and Management

The framework automatically registers all statistics in global collections for centralized management, output formatting, and lifecycle control.

### Registration System
```mermaid
graph TB
    subgraph "Registration Flow"
        Create["Statistic Creation<br/>Constructor Called"]
        Register["StatBase Constructor<br/>all_stats.push_back(this)"]
        StatList["StatList.add()<br/>Add to Output List"]
    end
    
    subgraph "Global Collections"
        AllStats["all_stats<br/>vector&lt;StatBase*&gt;"]
        StatListGlobal["statlist<br/>StatList Instance"]
    end
    
    subgraph "Management Operations"
        Reset["reset_stats()<br/>Reset All Statistics"]
        Prepare["prepare()<br/>Finalize Values"]
        Print["printall()<br/>Output All Stats"]
    end
    
    subgraph "Output Control"
        Flags["Flags<br/>display, nozero, etc."]
        Filter["Filtering<br/>Skip Zero/Hidden Stats"]
        Format["Formatting<br/>Precision, Width"]
    end
    
    Create --> Register
    Register --> AllStats
    Register --> StatList
    StatList --> StatListGlobal
    
    AllStats --> Reset
    StatListGlobal --> Prepare
    StatListGlobal --> Print
    
    Print --> Flags
    Flags --> Filter
    Filter --> Format
```

Sources: [src/StatType.h:65-67](), [src/StatType.h:130-132](), [src/StatType.h:35-36](), [src/StatType.h:86-119](), [src/StatType.cpp:11-15]()

## gem5 Integration Layer

The Statistics Framework provides seamless integration with gem5 through wrapper classes that adapt Ramulator statistics to gem5's statistics interface while maintaining identical functionality.

### Integration Architecture
```mermaid
graph TB
    subgraph "Integration Detection"
        Ifdef["#ifdef INTEGRATED_WITH_GEM5"]
        Gem5Stats["#include base/statistics.hh"]
        RamStats["#include StatType.h"]
    end
    
    subgraph "Wrapper Hierarchy"
        StatBaseWrapper["StatBase&lt;StatType&gt;<br/>Base Wrapper"]
        StatBaseVec["StatBaseVec&lt;StatType&gt;<br/>Vector Wrapper"]
        ScalarStatBase["ScalarStatBase&lt;StatType&gt;<br/>Scalar Wrapper"]
        VectorStatBase["VectorStatBase&lt;StatType, Element&gt;<br/>Vector Base Wrapper"]
        DistStatBase["DistStatBase&lt;StatType&gt;<br/>Distribution Wrapper"]
    end
    
    subgraph "Concrete Wrappers"
        ScalarStat["ScalarStat<br/>Stats::Scalar Wrapper"]
        VectorStat["VectorStat<br/>Stats::Vector Wrapper"]  
        DistributionStat["DistributionStat<br/>Stats::Distribution Wrapper"]
        AverageStat["AverageStat<br/>Stats::Average Wrapper"]
    end
    
    subgraph "Automatic Naming"
        NamePrefix["ramulator.&lt;name&gt;<br/>Automatic Prefixing"]
        Gem5Output["gem5 Stats File<br/>Integrated Output"]
    end
    
    Ifdef --> Gem5Stats
    Ifdef --> RamStats
    
    StatBaseWrapper --> StatBaseVec
    StatBaseWrapper --> ScalarStatBase
    StatBaseWrapper --> VectorStatBase
    StatBaseWrapper --> DistStatBase
    
    ScalarStatBase --> ScalarStat
    VectorStatBase --> VectorStat
    DistStatBase --> DistributionStat
    ScalarStatBase --> AverageStat
    
    ScalarStat --> NamePrefix
    VectorStat --> NamePrefix
    DistributionStat --> NamePrefix
    AverageStat --> NamePrefix
    
    NamePrefix --> Gem5Output
```

Sources: [src/Statistics.h:6-15](), [src/Statistics.h:45-111](), [src/Statistics.h:70-72](), [src/Statistics.h:189-232]()

## Output and Formatting System

The framework provides comprehensive control over statistics output, including filtering, formatting, and file management through the `StatList` class and flag system.

### Output Pipeline
```mermaid
graph TB
    subgraph "Output Initiation"
        OutputCall["statlist.output(filename)<br/>Set Output File"]
        PrintCall["statlist.printall()<br/>Print All Stats"]
    end
    
    subgraph "Filtering Logic"
        CheckNull["if (!list[i])<br/>Skip Null Stats"]
        CheckZero["if (is_nozero() && zero())<br/>Skip Zero Stats"]
        CheckDisplay["if (is_display())<br/>Check Display Flag"]
    end
    
    subgraph "Processing Steps"
        Prepare["stat.prepare()<br/>Finalize Values"]
        Print["stat.print(file)<br/>Format and Output"]
        PrintName["printname(file)<br/>Output Name"]
        PrintDesc["printdesc(file)<br/>Output Description"]
    end
    
    subgraph "Flag System"
        DisplayFlag["display = 0x00000002<br/>Show in Output"]
        NozeroFlag["nozero = 0x00000100<br/>Hide Zero Values"]
        TotalFlag["total = 0x00000010<br/>Show Total"]
        PdfFlag["pdf = 0x00000020<br/>Probability Distribution"]
    end
    
    subgraph "Formatting"
        Precision["precision(n)<br/>Decimal Places"]
        Width["width(n)<br/>Field Width"]
        Fixed["std::fixed<br/>Fixed Point Format"]
    end
    
    OutputCall --> PrintCall
    PrintCall --> CheckNull
    CheckNull --> CheckZero
    CheckZero --> CheckDisplay
    CheckDisplay --> Prepare
    Prepare --> Print
    Print --> PrintName
    Print --> PrintDesc
    
    CheckDisplay --> DisplayFlag
    CheckZero --> NozeroFlag
    Print --> TotalFlag
    Print --> PdfFlag
    
    PrintName --> Precision
    PrintName --> Width
    PrintName --> Fixed
```

Sources: [src/StatType.h:38-61](), [src/StatType.h:94-116](), [src/StatType.h:167-205](), [src/StatType.h:395-404]()

## Usage in Memory System Components

The Statistics Framework is extensively used throughout Ramulator's memory system components to collect performance metrics. Statistics are typically declared as member variables and updated during simulation execution.

### Statistics Integration Points
```mermaid
graph TB
    subgraph "Memory System Components"
        Memory["Memory&lt;T, Controller&gt;<br/>Central Memory System"]
        Controller["Controller&lt;T&gt;<br/>Request Management"]
        Scheduler["Scheduler&lt;T&gt;<br/>Request Scheduling"]
        DRAM["DRAM&lt;T&gt;<br/>Physical Model"]
    end
    
    subgraph "Processor Components"
        Processor["Processor<br/>CPU Simulation"]
        Core["Core<br/>Individual CPU Core"]
        Cache["Cache<br/>Cache Hierarchy"]
    end
    
    subgraph "Common Statistics"
        RequestStats["Request Counts<br/>read_reqs, write_reqs"]
        LatencyStats["Latency Measurements<br/>avg_latency, max_latency"]
        BandwidthStats["Bandwidth Metrics<br/>bytes_read, bytes_written"]
        UtilizationStats["Utilization Tracking<br/>bank_utilization, channel_util"]
    end
    
    subgraph "Statistics Collection"
        ScalarCounters["ScalarStat<br/>Simple Counters"]
        VectorMetrics["VectorStat<br/>Per-Channel/Bank Metrics"]
        AverageTracking["AverageStat<br/>Time-Weighted Averages"]
        DistributionData["DistributionStat<br/>Latency Distributions"]
    end
    
    Memory --> RequestStats
    Controller --> LatencyStats
    Scheduler --> BandwidthStats
    DRAM --> UtilizationStats
    
    Processor --> RequestStats
    Core --> LatencyStats
    Cache --> BandwidthStats
    
    RequestStats --> ScalarCounters
    LatencyStats --> AverageTracking
    BandwidthStats --> VectorMetrics
    UtilizationStats --> DistributionData
```

Sources: [src/Statistics.h:27-41](), [src/StatType.h:121-185]()

## Advanced Features

The Statistics Framework includes several advanced features for specialized measurement scenarios and complex statistical analysis.

### Time-Based Statistics

The **Average** statistic type provides time-weighted averaging using the global `curTick` variable to track simulation time progression.

**Key Implementation Details:**
- `curTick` tracks current simulation time [src/StatType.h:267](), [src/StatType.cpp:9]()
- `set()` method updates cumulative total with time weighting [src/StatType.h:278-282]()
- `result()` calculates final average over simulation duration [src/StatType.h:316-320]()

### Dynamic Histogram Growth

The **Histogram** class automatically expands its bucket ranges as new data points fall outside current boundaries:

**Growth Algorithms:**
- `grow_up()` - Expands upper range by doubling bucket size [src/StatType.cpp:79-98]()
- `grow_out()` - Expands both ends symmetrically [src/StatType.cpp:18-54]()
- `grow_convert()` - Converts unidirectional to bidirectional histogram [src/StatType.cpp:57-76]()

### Statistical Aggregation

Both **Distribution** and **Histogram** maintain comprehensive statistical summaries:
- Sum of all samples for mean calculation
- Sum of squares for variance/standard deviation
- Sample count for statistical significance
- Min/max tracking for range analysis

Sources: [src/StatType.h:269-321](), [src/StatType.h:529-581](), [src/StatType.cpp:17-151]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test_ddr3.py](test_ddr3.py)

</details>



This document describes Ramulator's testing infrastructure, which provides tools for validating simulator correctness and comparing performance against other DRAM simulators. The testing framework includes comparative benchmarking capabilities, synthetic trace generation, and automated performance measurement tools.

For information about runtime statistics collection during simulation, see [Statistics Framework](#7.1).

## Overview

Ramulator's testing infrastructure is primarily implemented through a Python-based comparative testing framework that can benchmark Ramulator against multiple other DRAM simulators including DRAMSim2, USIMM, DrSim, and NVMain. The framework generates synthetic memory traces, executes simulations across different simulators, and collects performance metrics for comparison.

**Comparative Testing Framework Architecture**

```mermaid
graph TB
    subgraph "Test Orchestration"
        TestScript["test_ddr3.py<br/>Main Test Controller"]
        TraceGen["Trace Generation<br/>gen_random(), gen_stream()"]
        SimManager["Simulation Management<br/>Process Monitoring"]
    end
    
    subgraph "Simulator Abstractions"
        RamulatorSim["Ramulator Class<br/>./ramulator DDR3-config.cfg"]
        DRAMSim2["DRAMSim2 Class<br/>External Simulator"]
        USIMM["USIMM Class<br/>External Simulator"]
        DrSim["DrSim Class<br/>External Simulator"]
        NVMain["NVMain Class<br/>External Simulator"]
    end
    
    subgraph "Trace Formats"
        RamTrace["Ramulator Format<br/>0xaddr R/W"]
        USIMMTrace["USIMM Format<br/>0 R/W 0xaddr"]
        DrSimTrace["DrSim Format<br/>0xaddr READ/WRITE id"]
        NVMainTrace["NVMain Format<br/>id R/W 0xaddr data"]
    end
    
    subgraph "Metrics Collection"
        RuntimeMetrics["Runtime Measurement<br/>CPU Time, Memory Usage"]
        CycleExtraction["Cycle Count Parsing<br/>parse_clk() methods"]
        ResultAggregation["Results Compilation"]
    end
    
    TestScript --> TraceGen
    TestScript --> SimManager
    
    SimManager --> RamulatorSim
    SimManager --> DRAMSim2
    SimManager --> USIMM
    SimManager --> DrSim
    SimManager --> NVMain
    
    TraceGen --> RamTrace
    TraceGen --> USIMMTrace
    TraceGen --> DrSimTrace
    TraceGen --> NVMainTrace
    
    SimManager --> RuntimeMetrics
    SimManager --> CycleExtraction
    RuntimeMetrics --> ResultAggregation
    CycleExtraction --> ResultAggregation
```

Sources: [test_ddr3.py:1-171]()

## Simulator Abstraction Layer

The testing framework uses an object-oriented approach to abstract different DRAM simulators through a common interface. Each simulator is represented by a class that inherits from a base `Sim` class and implements specific methods for command-line argument generation and result parsing.

### Base Simulator Interface

The `Sim` base class defines the common interface that all simulator implementations must follow:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(name, trace)` | Initialize simulator with name and trace format | None |
| `argv(trc)` | Generate command-line arguments for execution | List[str] |
| `parse_clk(stdout)` | Extract simulated cycle count from output | int |

### Simulator Implementations

**Ramulator Implementation**
- **Class**: `Ramulator` [test_ddr3.py:20-30]()
- **Command**: `./ramulator configs/DDR3-config.cfg --mode=dram <trace>`
- **Output Parsing**: Reads `DDR3.stats` file and extracts `ramulator.dram_cycles`

**External Simulator Support**
- **DRAMSim2**: Uses system.ini and DDR3-1600K-2Gbx8.ini configuration files
- **USIMM**: Requires 2Gb_x8.vi input configuration
- **DrSim**: Uses ddr3-1600.cfg configuration
- **NVMain**: Uses 2D_DRAM_example.config with 2B cycle limit

Sources: [test_ddr3.py:11-82]()

## Trace Generation System

The testing framework includes sophisticated trace generation capabilities that create synthetic memory access patterns for consistent benchmarking across different simulators.

**Trace Generation Architecture**

```mermaid
graph TD
    subgraph "Generation Functions"
        GenRandom["gen_random()<br/>Random Access Pattern"]
        GenStream["gen_stream()<br/>Sequential Access Pattern"]
        MakeCB["make_cb()<br/>Multi-format Writer"]
    end
    
    subgraph "Access Pattern Parameters"
        NumReqs["n_reqs<br/>Total Request Count"]
        ReadWrite["rw<br/>Read/Write Ratio"]
        StrideSize["s<br/>Stride Size (64B)"]
        AddrBits["bits<br/>Address Space Size"]
    end
    
    subgraph "Trace File Outputs"
        TempFiles["Temporary Files<br/>Per Simulator Format"]
        RecordFiles["Persistent Files<br/>*.trace Archives"]
    end
    
    subgraph "Multi-Format Output"
        RamulatorFormat["0xaddr R/W"]
        USIMMFormat["0 R/W 0xaddr data"]
        DrSimFormat["0xaddr READ/WRITE id"]
        NVMainFormat["id R/W 0xaddr 128-bit-data"]
    end
    
    GenRandom --> MakeCB
    GenStream --> MakeCB
    
    NumReqs --> GenRandom
    ReadWrite --> GenRandom
    StrideSize --> GenRandom
    AddrBits --> GenRandom
    
    NumReqs --> GenStream
    ReadWrite --> GenStream
    
    MakeCB --> TempFiles
    TempFiles --> RecordFiles
    
    MakeCB --> RamulatorFormat
    MakeCB --> USIMMFormat
    MakeCB --> DrSimFormat
    MakeCB --> NVMainFormat
```

### Random Access Pattern Generation

The `gen_random()` function creates memory traces with randomized access patterns:
- **Address Generation**: Uses `random.getrandbits(bits)` with 64-byte alignment
- **Access Clustering**: Groups requests into blocks based on stride size
- **Read/Write Distribution**: Maintains specified read/write ratio across requests

### Sequential Access Pattern Generation

The `gen_stream()` function generates streaming memory access patterns:
- **Sequential Addressing**: Creates consecutive 64-byte aligned addresses
- **Separated Phases**: First all reads, then all writes based on ratio
- **Predictable Patterns**: Enables testing of prefetcher and row buffer policies

Sources: [test_ddr3.py:83-133]()

## Benchmarking and Measurement

The testing framework provides comprehensive performance measurement capabilities that monitor both simulation accuracy and execution efficiency across different DRAM simulators.

**Benchmarking Workflow**

```mermaid
graph TB
    subgraph "Test Execution Pipeline"
        TracePrep["Trace Preparation<br/>Multiple Format Generation"]
        SimLaunch["Simulation Launch<br/>subprocess.Popen()"]
        ProcMonitor["Process Monitoring<br/>psutil.Process()"]
        ResultParse["Result Parsing<br/>Simulator-specific"]
    end
    
    subgraph "Monitoring Metrics"
        CPUTime["CPU Time<br/>sum(proc.cpu_times())"]
        Memory["Memory Usage<br/>proc.memory_info()[0]"]
        Runtime["Wall Clock Time<br/>Execution Duration"]
    end
    
    subgraph "Simulation Metrics"
        DRAMCycles["DRAM Cycles<br/>parse_clk() Output"]
        TraceInfo["Trace Metadata<br/>File Path, Parameters"]
        ExitStatus["Process Status<br/>Completion Verification"]
    end
    
    subgraph "Results Compilation"
        MetricsDict["Results Dictionary<br/>Per Simulator"]
        Comparison["Cross-Simulator<br/>Performance Comparison"]
        Output["Formatted Output<br/>Console Display"]
    end
    
    TracePrep --> SimLaunch
    SimLaunch --> ProcMonitor
    ProcMonitor --> ResultParse
    
    ProcMonitor --> CPUTime
    ProcMonitor --> Memory
    ProcMonitor --> Runtime
    
    ResultParse --> DRAMCycles
    ResultParse --> TraceInfo
    ResultParse --> ExitStatus
    
    CPUTime --> MetricsDict
    Memory --> MetricsDict
    DRAMCycles --> MetricsDict
    TraceInfo --> MetricsDict
    
    MetricsDict --> Comparison
    Comparison --> Output
```

### Performance Metrics Collection

The framework collects multiple performance dimensions for each simulation:

| Metric Category | Measurement | Purpose |
|----------------|-------------|---------|
| **Simulation Accuracy** | DRAM Cycles | Verify functional correctness |
| **Execution Efficiency** | CPU Time (seconds) | Compare simulator performance |
| **Resource Usage** | Memory Usage (MB) | Monitor resource requirements |
| **Trace Metadata** | File Path | Track test configuration |

### Automated Monitoring

The monitoring system uses the `psutil` library to track simulator processes:
- **Real-time Monitoring**: Samples CPU and memory usage every 100ms
- **Peak Tracking**: Records maximum memory usage during execution
- **Robust Handling**: Continues monitoring despite occasional sampling failures
- **Process Lifecycle**: Tracks from launch to completion

Sources: [test_ddr3.py:134-168]()

## Usage and Configuration

### Command Line Interface

The testing framework is invoked through the command line with configurable parameters:

```bash
python test_ddr3.py <n-requests> <read-proportion> [record]
```

**Parameters:**
- `n-requests`: Total number of memory requests to generate
- `read-proportion`: Fraction of requests that should be reads (0.0-1.0)
- `record`: Optional flag to save generated traces to disk

### Simulator Selection

By default, only Ramulator is enabled for testing. To include additional simulators, modify the simulator list in the main function and ensure external simulators are properly installed with correct base paths configured.

### Example Test Execution

```bash
# Generate 10000 requests with 70% reads, save traces
python test_ddr3.py 10000 0.7 record

# Quick test with 1000 requests, 50% reads
python test_ddr3.py 1000 0.5
```

The framework automatically generates both random and streaming access patterns for comprehensive testing coverage.

Sources: [test_ddr3.py:166-168]()