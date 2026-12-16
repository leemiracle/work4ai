<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 1 Overview · fetched 2026-11-22 -->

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

