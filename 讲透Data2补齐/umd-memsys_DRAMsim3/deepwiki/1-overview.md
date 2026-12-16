<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 1 Overview · fetched 2026-11-22 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/GDDR6_8Gb_x16.ini](configs/GDDR6_8Gb_x16.ini)
- [configs/LPDDR4_8Gb_x16_2400.ini](configs/LPDDR4_8Gb_x16_2400.ini)
- [src/simple_stats.cc](src/simple_stats.cc)
- [src/simple_stats.h](src/simple_stats.h)

</details>



## Introduction

DRAMsim3 is a cycle-accurate DRAM simulator developed by the University of Maryland Memory Systems Research group. It models the timing parameters and memory controller behavior for various DRAM protocols with high fidelity. This document provides a comprehensive overview of DRAMsim3's purpose, architecture, capabilities, and supported memory technologies.

DRAMsim3 is designed to be accurate, portable, and parallel, making it suitable for research, design exploration, and performance evaluation of memory systems. It can be used as a standalone simulator or integrated with other CPU simulators like GEM5, ZSim, and SST.

For information about specific memory technologies supported, see [Memory Technologies](#5). For integration details with other simulators, refer to [CPU Interface](#6) and [Integration with Other Simulators](#9.1).

Sources: [README.md:3-6](), [LICENSE:1-20]()

## Key Features and Capabilities

DRAMsim3 provides the following key features:

- **Cycle-accurate simulation**: Models the precise timing of DRAM operations
- **Multiple memory technology support**: Simulates various DRAM protocols (DDR3/4, LPDDR3/4, GDDR5/6, HBM, HMC, STT-MRAM)
- **Configurable architecture**: Supports different channel, rank, and bank configurations
- **Detailed statistics collection**: Tracks and reports comprehensive performance metrics
- **Flexible address mapping**: Configurable mapping schemes between system addresses and DRAM addresses
- **Thermal modeling capabilities**: Optional thermal modeling for power and temperature analysis
- **Integration interfaces**: API for connecting with various CPU simulators

The simulator is implemented in C++ as an object-oriented model that includes:
- Parameterized DRAM bank model
- DRAM controllers
- Command queues
- System-level interfaces

Sources: [README.md:5-11](), [README.md:87-119]()

## System Architecture

DRAMsim3 follows a modular architecture with clear separation of concerns between configuration, memory transactions, command scheduling, and statistics gathering.

```mermaid
graph TD
    subgraph "External Interface"
        CPU["CPU/Application Interface"]
        MemSys["MemorySystem"]
    end
    
    subgraph "Core Components"
        DRAM["DRAM System"]
        HMC["HMC System"]
        Ideal["Ideal DRAM System"]
        
        Controller["Controller"]
        CmdQueue["Command Queue"]
        ChannelState["Channel State"]
        BankState["Bank State"]
        Refresh["Refresh"]
        Stats["SimpleStats"]
    end
    
    subgraph "Configuration"
        Config["Configuration"]
        Timing["Timing Parameters"]
    end
    
    CPU --> MemSys
    MemSys --> DRAM
    MemSys --> HMC
    MemSys --> Ideal
    
    DRAM --> Controller
    Controller --> CmdQueue
    Controller --> ChannelState
    Controller --> BankState
    Controller --> Refresh
    Controller --> Stats
    
    Config --> MemSys
    Config --> DRAM
    Config --> Controller
    Config --> CmdQueue
    Timing --> Controller
    Timing --> ChannelState
```

Sources: [src/memory_system.cc](), [CMakeLists.txt:29-41](), [README.md:102-119]()

### Class Hierarchy

The following diagram illustrates the class inheritance structure for the memory system:

```mermaid
classDiagram
    class MemorySystem {
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
        +RegisterCallbacks()
        +PrintStats()
    }
    
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
        +PrintStats()
    }
    
    class JedecDRAMSystem {
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    class HMCMemorySystem {
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    class IdealDRAMSystem {
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    MemorySystem *-- BaseDRAMSystem : contains
    BaseDRAMSystem <|-- JedecDRAMSystem : implements
    BaseDRAMSystem <|-- HMCMemorySystem : implements
    BaseDRAMSystem <|-- IdealDRAMSystem : implements
```

Sources: [src/memory_system.cc](), [src/dram_system.cc](), [src/hmc.cc]()

## Simulation Flow

DRAMsim3 follows a consistent flow during simulation:

```mermaid
sequenceDiagram
    participant App as Application
    participant MemSys as MemorySystem
    participant DRAM as DRAMSystem
    participant Ctrl as Controller
    participant CmdQ as CommandQueue
    participant Stats as SimpleStats
    
    App->>MemSys: Create(config_file)
    MemSys->>DRAM: Initialize
    DRAM->>Ctrl: Initialize
    Ctrl->>CmdQ: Initialize
    Ctrl->>Stats: Initialize
    
    loop For each cycle
        App->>MemSys: AddTransaction(addr, isWrite)
        MemSys->>DRAM: AddTransaction(addr, isWrite)
        DRAM->>Ctrl: AddTransaction(addr, isWrite)
        
        App->>MemSys: ClockTick()
        MemSys->>DRAM: ClockTick()
        DRAM->>Ctrl: ClockTick()
        Ctrl->>CmdQ: GetCommandToIssue()
        Ctrl->>Ctrl: IssueCommand()
        Ctrl->>Stats: Update Statistics
        
        alt Transaction Complete
            Ctrl->>DRAM: Transaction Complete
            DRAM->>MemSys: Transaction Complete
            MemSys->>App: Callback()
        end
        
        alt Epoch Complete
            Stats->>Stats: PrintEpochStats()
        end
    end
    
    App->>MemSys: PrintStats()
    MemSys->>DRAM: PrintStats()
    DRAM->>Ctrl: PrintStats()
    Ctrl->>Stats: PrintFinalStats()
```

The simulation progresses through clock cycles, with each component handling its responsibilities:
1. Adding memory transactions (read/write requests)
2. Processing these transactions into commands
3. Scheduling and issuing commands based on timing constraints
4. Tracking statistics and reporting metrics

Sources: [src/memory_system.cc](), [src/controller.cc](), [src/simple_stats.cc:106-144]()

## Core Data Structures

DRAMsim3 uses several key data structures to represent memory operations and system configuration:

```mermaid
classDiagram
    class Address {
        +channel
        +rank
        +bankgroup
        +bank
        +row
        +column
    }
    
    class Transaction {
        +address
        +is_write
        +added_cycle
        +complete_cycle
    }
    
    class Command {
        +type
        +address
        +IsRead()
        +IsWrite()
        +IsActivate()
        +IsPrecharge()
        +IsRefresh()
    }
    
    class Config {
        +protocol
        +channels
        +ranks
        +bankgroups
        +banks_per_group
        +rows
        +columns
        +address_mapping
        +refresh_policy
        +LoadConfig()
    }
    
    Transaction --> Address : uses
    Command --> Address : contains
    Config --> Address : configures
```

Sources: [configs/LPDDR4_8Gb_x16_2400.ini:1-60](), [configs/GDDR6_8Gb_x16.ini:1-63]()

## Statistics Collection

DRAMsim3 provides comprehensive statistics collection through the SimpleStats component, which tracks:

- Command counts (reads, writes, activates, precharges, refreshes)
- Latency metrics (read latency, transaction latency)
- Energy consumption (activation, read, write, refresh energy)
- Bandwidth utilization
- Bank/rank activity cycles

Statistics are reported both per-epoch (for time-series analysis) and at the end of simulation (for aggregate analysis).

| Statistic Type | Examples | Description |
|----------------|----------|-------------|
| Counters | num_reads_done, num_writes_done | Track occurrence count of events |
| Histograms | read_latency, interarrival_latency | Distribution of latency values |
| Energy | act_energy, read_energy, write_energy | Energy consumption by operation |
| Calculated | average_bandwidth, average_power | Derived metrics |

Sources: [src/simple_stats.h:1-104](), [src/simple_stats.cc:1-477]()

## Supported Memory Technologies

DRAMsim3 supports a wide range of DRAM protocols and technologies:

| Memory Technology | Key Features |
|-------------------|--------------|
| DDR3/DDR4 | Standard JEDEC DRAM protocols |
| LPDDR3/LPDDR4 | Low-power DRAM for mobile devices |
| GDDR5/GDDR6 | Graphics memory with high bandwidth |
| HBM | High Bandwidth Memory with stacked die architecture |
| HMC | Hybrid Memory Cube with logic layer |
| STT-MRAM | Spin-Transfer Torque Magnetic RAM |

Each memory technology is configured through detailed parameter files that specify timing constraints, power characteristics, and architectural features.

Sources: [README.md:5](), [configs/LPDDR4_8Gb_x16_2400.ini:1-68](), [configs/GDDR6_8Gb_x16.ini:1-68]()

## Integration Capabilities

DRAMsim3 can be used in multiple ways:

1. **Standalone simulation** - Using trace files or synthetic traffic generators
2. **Integration with CPU simulators**:
   - GEM5 integration
   - SST integration
   - ZSim integration

The simulator provides a clean API through the MemorySystem class that allows easy integration with other architectural simulators.

Sources: [README.md:79-86]()

## License and Citation

DRAMsim3 is released under the MIT license and was developed by the University of Maryland Memory Systems Research group. If you use this simulator in your work, please cite:

S. Li, Z. Yang, D. Reddy, A. Srivastava and B. Jacob, "DRAMsim3: a Cycle-accurate, Thermal-Capable DRAM Simulator," in IEEE Computer Architecture Letters.

Sources: [LICENSE:1-20](), [README.md:7-9]()

---

