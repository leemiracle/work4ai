<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 5 Integration and Interfaces · fetched 2026-11-22 -->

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

