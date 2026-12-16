# Page: Overview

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

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.cc](src/common.cc)
- [src/common.h](src/common.h)
- [src/dram_system.cc](src/dram_system.cc)
- [src/dram_system.h](src/dram_system.h)
- [src/memory_system.cc](src/memory_system.cc)
- [src/memory_system.h](src/memory_system.h)

</details>



This document provides a comprehensive overview of the core architecture of DRAMsim3, a cycle-accurate DRAM simulator. It covers the high-level system organization, major components, their relationships, and how they work together to simulate memory transactions. For details about specific memory technologies, see [Memory Technologies](#5). For configuration specifics, see [Configuration System](#3).

## 1. High-Level Architecture Overview

DRAMsim3 uses a layered architecture designed for modularity and extensibility. At a high level, the system consists of a Memory System interface that acts as the primary API, various DRAM system implementations that model specific memory technologies, and controllers that manage memory transactions.

```mermaid
graph TD
    subgraph "API Layer"
        MemSys["MemorySystem"]
    end

    subgraph "DRAM System Layer"
        Base["BaseDRAMSystem"]
        Jedec["JedecDRAMSystem"]
        HMC["HMCMemorySystem"]
        Ideal["IdealDRAMSystem"]
    end

    subgraph "Controller Layer"
        Ctrl["Controller"]
        CmdQ["CommandQueue"]
        ChState["ChannelState"]
        BState["BankState"]
        Ref["Refresh"]
    end

    subgraph "Data Structures"
        Addr["Address"]
        Cmd["Command"]
        Trans["Transaction"]
        Conf["Config"]
        Tim["Timing"]
    end

    MemSys --> Base
    Base --> Jedec
    Base --> HMC
    Base --> Ideal
    
    Jedec --> Ctrl
    HMC --> Ctrl
    
    Ctrl --> CmdQ
    Ctrl --> ChState
    Ctrl --> Ref
    
    CmdQ --> BState
    
    Conf --> MemSys
    Conf --> Base
    Tim --> Ctrl
    Tim --> ChState
    
    Addr --> Cmd
    Trans --> Jedec
    Trans --> HMC
    Trans --> Ideal
```

Sources: [src/memory_system.h:12-39](), [src/dram_system.h:19-92]()

## 2. Core Components

### 2.1 Memory System Interface

The `MemorySystem` class serves as the main API for client applications to interact with the memory simulator. It hides the complexity of specific memory implementations and provides a consistent interface for adding transactions and advancing the simulation.

```mermaid
classDiagram
    class MemorySystem {
        -Config* config_
        -BaseDRAMSystem* dram_system_
        +ClockTick() void
        +WillAcceptTransaction(hex_addr, is_write) bool
        +AddTransaction(hex_addr, is_write) bool
        +RegisterCallbacks(read_callback, write_callback) void
        +PrintStats() void
        +ResetStats() void
        +GetTCK() double
        +GetBusBits() int
        +GetBurstLength() int
        +GetQueueSize() int
    }
```

The `MemorySystem` constructor determines which specific DRAM system to instantiate based on the configuration:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MemSys as "MemorySystem"
    participant Config as "Config"
    participant Jedec as "JedecDRAMSystem"
    participant HMC as "HMCMemorySystem"
    
    App->>MemSys: MemorySystem(config_file, output_dir, callbacks)
    MemSys->>Config: new Config(config_file, output_dir)
    MemSys->>MemSys: config_->IsHMC()
    alt config indicates HMC
        MemSys->>HMC: new HMCMemorySystem()
    else standard JEDEC
        MemSys->>Jedec: new JedecDRAMSystem()
    end
    MemSys-->>App: Return initialized MemorySystem
```

Sources: [src/memory_system.h:12-39](), [src/memory_system.cc:4-49]()

### 2.2 DRAM System Implementations

DRAMsim3 supports multiple memory technologies through different implementations of the `BaseDRAMSystem` abstract class:

```mermaid
classDiagram
    class BaseDRAMSystem {
        <<abstract>>
        #Config& config_
        #Timing timing_
        #uint64_t clk_
        #std::vector<Controller*> ctrls_
        +RegisterCallbacks(read_callback, write_callback) void
        +PrintStats() void
        +ResetStats() void
        +GetChannel(hex_addr) int
        +WillAcceptTransaction(hex_addr, is_write) bool*
        +AddTransaction(hex_addr, is_write) bool*
        +ClockTick() void*
    }
    class JedecDRAMSystem {
        +WillAcceptTransaction(hex_addr, is_write) bool
        +AddTransaction(hex_addr, is_write) bool
        +ClockTick() void
    }
    class HMCMemorySystem {
        +WillAcceptTransaction(hex_addr, is_write) bool
        +AddTransaction(hex_addr, is_write) bool
        +ClockTick() void
    }
    class IdealDRAMSystem {
        -int latency_
        -std::vector<Transaction> infinite_buffer_q_
        +WillAcceptTransaction(hex_addr, is_write) bool
        +AddTransaction(hex_addr, is_write) bool
        +ClockTick() void
    }
    
    BaseDRAMSystem <|-- JedecDRAMSystem
    BaseDRAMSystem <|-- HMCMemorySystem
    BaseDRAMSystem <|-- IdealDRAMSystem
```

- **JedecDRAMSystem**: Models conventional DRAM technologies like DDR3, DDR4, LPDDR, etc.
- **HMCMemorySystem**: Models Hybrid Memory Cube technology
- **IdealDRAMSystem**: Provides a simplified memory model with infinite bandwidth and fixed latency

Sources: [src/dram_system.h:19-92](), [src/dram_system.cc:11-205]()

### 2.3 Controller System

The `Controller` class manages memory transactions, issues commands to the simulated DRAM, and tracks timing constraints. Each DRAM system typically contains one or more controllers (one per channel).

```mermaid
graph TD
    subgraph "Controller Components"
        Ctrl["Controller"]
        CmdQ["CommandQueue"]
        ChState["ChannelState"]
        BState["BankState"]
        Ref["Refresh"]
        Stats["SimpleStats"]
    end
    
    Ctrl -->|"manages"| CmdQ
    Ctrl -->|"tracks"| ChState
    Ctrl -->|"handles"| Ref
    Ctrl -->|"collects"| Stats
    
    CmdQ -->|"schedules"| BState
    ChState -->|"updates"| BState
```

Sources: [src/dram_system.cc:107-112]()

## 3. Core Data Structures

DRAMsim3 uses several key data structures to represent memory elements and operations:

### 3.1 Address

The `Address` structure represents physical locations in the DRAM:

```
struct Address {
    int channel;
    int rank;
    int bankgroup;
    int bank;
    int row;
    int column;
}
```

Sources: [src/common.h:10-33]()

### 3.2 Command

The `Command` structure represents operations that can be performed on the DRAM:

```
enum class CommandType {
    READ,
    READ_PRECHARGE,
    WRITE,
    WRITE_PRECHARGE,
    ACTIVATE,
    PRECHARGE,
    REFRESH_BANK,
    REFRESH,
    SREF_ENTER,
    SREF_EXIT,
    SIZE
}

struct Command {
    CommandType cmd_type;
    Address addr;
    uint64_t hex_addr;
    
    bool IsValid() const;
    bool IsRefresh() const;
    bool IsRead() const;
    bool IsWrite() const;
    bool IsReadWrite() const;
    bool IsRankCMD() const;
}
```

Sources: [src/common.h:54-105]()

### 3.3 Transaction

The `Transaction` structure represents memory requests from the client application:

```
struct Transaction {
    uint64_t addr;
    uint64_t added_cycle;
    uint64_t complete_cycle;
    bool is_write;
}
```

Sources: [src/common.h:107-126]()

## 4. Transaction Flow

The following sequence diagram illustrates how a memory transaction flows through DRAMsim3:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MemSys as "MemorySystem"
    participant DRAM as "JedecDRAMSystem"
    participant Ctrl as "Controller"
    participant CmdQ as "CommandQueue"
    
    App->>MemSys: AddTransaction(hex_addr, is_write)
    MemSys->>DRAM: AddTransaction(hex_addr, is_write)
    DRAM->>DRAM: channel = GetChannel(hex_addr)
    DRAM->>Ctrl: WillAcceptTransaction(hex_addr, is_write)
    Ctrl-->>DRAM: true/false
    
    alt transaction accepted
        DRAM->>DRAM: Create Transaction
        DRAM->>Ctrl: AddTransaction(transaction)
        Ctrl->>Ctrl: Store transaction
        
        loop Each clock cycle
            App->>MemSys: ClockTick()
            MemSys->>DRAM: ClockTick()
            DRAM->>Ctrl: ClockTick()
            Ctrl->>CmdQ: GetCommandToIssue()
            CmdQ-->>Ctrl: Command
            Ctrl->>Ctrl: UpdateState()
            
            alt transaction completed
                Ctrl->>DRAM: Return transaction ID
                DRAM->>MemSys: Signal completion
                MemSys->>App: Callback(address)
            end
        end
    end
```

Sources: [src/memory_system.cc:45-47](), [src/dram_system.cc:122-145](), [src/dram_system.cc:147-170]()

## 5. System Initialization

The following diagram shows how the DRAMsim3 system is initialized:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MemSys as "MemorySystem"
    participant Config as "Config"
    participant DRAM as "DRAM System"
    participant Ctrl as "Controller"
    
    App->>MemSys: new MemorySystem(config_file, output_dir, callbacks)
    MemSys->>Config: new Config(config_file, output_dir)
    Config-->>MemSys: config_
    
    alt config_->IsHMC()
        MemSys->>DRAM: new HMCMemorySystem(config_, output_dir, callbacks)
    else
        MemSys->>DRAM: new JedecDRAMSystem(config_, output_dir, callbacks)
    end
    
    DRAM->>DRAM: Initialize BaseDRAMSystem
    
    loop For each channel
        DRAM->>Ctrl: new Controller(channel_id, config_, timing_)
        Ctrl->>Ctrl: Initialize components
    end
    
    DRAM-->>MemSys: Initialized DRAM system
    MemSys-->>App: Initialized MemorySystem
```

Sources: [src/memory_system.cc:4-22](), [src/dram_system.cc:11-28](), [src/dram_system.cc:97-113]()

## 6. Specific System Implementations

### 6.1 JedecDRAMSystem

The `JedecDRAMSystem` implements standard JEDEC memory technologies like DDR3, DDR4, and LPDDR. Key implementation details:

- Creates one `Controller` per channel
- Processes transactions by routing them to the appropriate channel controller
- Handles callbacks for completed read/write operations

Sources: [src/dram_system.cc:96-115](), [src/dram_system.cc:122-170]()

### 6.2 IdealDRAMSystem

The `IdealDRAMSystem` provides a simplified memory model with:

- Infinite bandwidth
- Fixed latency (configurable)
- No timing constraints
- Used to establish performance baselines

Key implementation details:
- Maintains a queue of transactions
- Completes transactions after a fixed latency
- Always accepts new transactions

Sources: [src/dram_system.cc:172-205]()

## 7. Summary

DRAMsim3's architecture is designed for:

1. **Modularity**: Different memory technologies can be simulated by implementing the `BaseDRAMSystem` interface
2. **Accuracy**: Detailed modeling of timing constraints through the `Controller` and related components
3. **Flexibility**: Configurable through extensive parameters in the `Config` class
4. **Performance Analysis**: Statistics collection at various levels of the system

This architecture allows DRAMsim3 to provide accurate simulation of different memory technologies while maintaining a clean interface for client applications.

Sources: [src/memory_system.h:12-39](), [src/dram_system.h:19-92]()

---

# Page: Memory System Interface

# Memory System Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/memory_system.cc](src/memory_system.cc)
- [src/memory_system.h](src/memory_system.h)

</details>



The Memory System Interface is the primary API that clients use to interact with the DRAMsim3 simulator. It provides a clean abstraction layer that hides the complexities of the underlying memory technology implementations while exposing a consistent interface for memory transactions, timing control, and performance statistics.

For information about the specific memory technologies supported, see [Memory Technologies](#5). For details on the core data structures used by the memory system, see [Data Structures](#2.2).

## 1. Overview

The Memory System Interface serves as the boundary between client applications (such as CPU simulators, trace players, or other hardware simulators) and the internal DRAM simulator components. It handles memory requests, manages transaction queuing, and provides callback mechanisms to notify clients when operations complete.

```mermaid
graph TD
    Client["Client Application"] --> MemSys["MemorySystem API"]
    MemSys --> DRAM["JedecDRAMSystem"]
    MemSys --> HMC["HMCMemorySystem"]
    MemSys --> Ideal["IdealDRAMSystem"]
    
    subgraph "Memory System Interface"
        MemSys
    end
    
    subgraph "Implementation Layer"
        DRAM
        HMC
        Ideal
    end
```

Sources: [src/memory_system.h:12-39](). The class is explicitly labeled as "the interface class that deals with CPU" in the code comments.

## 2. Class Structure

The Memory System Interface is primarily implemented through the `MemorySystem` class, which contains and delegates to different DRAM system implementations based on configuration.

```mermaid
classDiagram
    class MemorySystem {
        -Config* config_
        -BaseDRAMSystem* dram_system_
        +MemorySystem(config_file, output_dir, read_callback, write_callback)
        +ClockTick()
        +RegisterCallbacks(read_callback, write_callback)
        +GetTCK()
        +GetBusBits()
        +GetBurstLength()
        +GetQueueSize()
        +WillAcceptTransaction(hex_addr, is_write)
        +AddTransaction(hex_addr, is_write)
        +PrintStats()
        +ResetStats()
    }
    
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +RegisterCallbacks()
        +WillAcceptTransaction()
        +AddTransaction()
        +PrintStats()
        +ResetStats()
    }
    
    class JedecDRAMSystem {
        Implements standard DRAM systems
    }
    
    class HMCMemorySystem {
        Implements Hybrid Memory Cube
    }
    
    class IdealDRAMSystem {
        Implements simplified memory behavior
    }
    
    MemorySystem o-- "1" Config : contains
    MemorySystem o-- "1" BaseDRAMSystem : delegates to
    BaseDRAMSystem <|-- JedecDRAMSystem : implements
    BaseDRAMSystem <|-- HMCMemorySystem : implements
    BaseDRAMSystem <|-- IdealDRAMSystem : implements
```

Sources: [src/memory_system.h:14-39](), [src/memory_system.cc:4-22]()

## 3. Initialization

Creating a memory system instance requires providing configuration information and callback functions to handle completed memory operations:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant MemSys as "MemorySystem"
    participant Config as "Config"
    participant DRAM as "BaseDRAMSystem"
    
    Client->>MemSys: Create(config_file, output_dir, read_callback, write_callback)
    MemSys->>Config: new Config(config_file, output_dir)
    MemSys->>MemSys: Check if HMC configuration
    
    alt HMC Configuration
        MemSys->>DRAM: new HMCMemorySystem(config, output_dir, callbacks)
    else Standard DRAM
        MemSys->>DRAM: new JedecDRAMSystem(config, output_dir, callbacks)
    end
    
    MemSys-->>Client: Return MemorySystem instance
```

The `MemorySystem` constructor makes several important decisions:

1. It loads and parses the configuration file
2. Based on configuration, it creates the appropriate DRAM system implementation
3. It passes callback functions to the underlying system

There's also a factory function available:

```
MemorySystem* GetMemorySystem(const std::string &config_file, 
                              const std::string &output_dir,
                              std::function<void(uint64_t)> read_callback,
                              std::function<void(uint64_t)> write_callback)
```

This function provides an alternative way to create a `MemorySystem` instance.

Sources: [src/memory_system.h:16-18](), [src/memory_system.cc:4-16](), [src/memory_system.cc:53-57]()

## 4. Transaction Management

The Memory System Interface provides methods to check if a transaction can be accepted and to add new transactions to the system:

| Method | Description |
|--------|-------------|
| `WillAcceptTransaction(uint64_t hex_addr, bool is_write)` | Checks if the memory system can currently accept a new transaction |
| `AddTransaction(uint64_t hex_addr, bool is_write)` | Adds a new transaction to the memory system and returns whether it was accepted |

These methods abstract away the details of queuing and scheduling, providing a simple interface for client applications. Internally, these calls are delegated to the appropriate DRAM system implementation.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant MemSys as "MemorySystem"
    participant DRAM as "BaseDRAMSystem"
    
    Client->>MemSys: WillAcceptTransaction(address, is_write)
    MemSys->>DRAM: WillAcceptTransaction(address, is_write)
    DRAM-->>MemSys: return acceptance status
    MemSys-->>Client: return acceptance status
    
    Client->>MemSys: AddTransaction(address, is_write)
    MemSys->>DRAM: AddTransaction(address, is_write)
    DRAM-->>MemSys: return success status
    MemSys-->>Client: return success status
```

Sources: [src/memory_system.h:30-31](), [src/memory_system.cc:40-47]()

## 5. Time Advancement and Simulation

The Memory System Interface provides a `ClockTick()` method that advances the simulation by one cycle. This method should be called periodically by the client application to drive the simulation forward.

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant MemSys as "MemorySystem"
    participant DRAM as "BaseDRAMSystem"
    participant Controller as "Controller"
    
    loop Each simulation cycle
        Client->>MemSys: ClockTick()
        MemSys->>DRAM: ClockTick()
        DRAM->>Controller: ClockTick()
        Controller-->>DRAM: Completed Transactions
        DRAM-->>MemSys: Trigger callbacks for completed transactions
        MemSys-->>Client: Execute callbacks
    end
```

During each clock tick, the memory system processes pending transactions, advances internal state machines, and triggers callbacks for completed operations.

Sources: [src/memory_system.h:20](), [src/memory_system.cc:24]()

## 6. Callback Mechanism

The Memory System Interface uses callbacks to notify client applications when memory operations complete. Callbacks are registered during initialization and can also be updated later:

```mermaid
graph LR
    MemSys["MemorySystem"] --"read_callback(addr)"--> Client["Client Application"]
    MemSys --"write_callback(addr)"--> Client
```

The callbacks are functions that take a single `uint64_t` parameter, which is the address of the completed transaction.

Callbacks can be registered:
1. During initialization via the constructor
2. Later using the `RegisterCallbacks()` method

Sources: [src/memory_system.h:16-18](), [src/memory_system.h:21-22](), [src/memory_system.cc:34-38]()

## 7. Configuration Access

The Memory System Interface provides several methods to access configuration parameters:

| Method | Description |
|--------|-------------|
| `GetTCK()` | Returns the clock period (tCK) in nanoseconds |
| `GetBusBits()` | Returns the memory bus width in bits |
| `GetBurstLength()` | Returns the burst length (BL) |
| `GetQueueSize()` | Returns the transaction queue size |

These methods allow client applications to adapt their behavior based on the underlying memory system configuration.

Sources: [src/memory_system.h:23-26](), [src/memory_system.cc:26-32]()

## 8. Statistics and Reporting

The Memory System Interface provides methods to access performance statistics and control their collection:

| Method | Description |
|--------|-------------|
| `PrintStats()` | Prints the current statistics to the output directory specified during initialization |
| `ResetStats()` | Resets all statistics counters |

These methods delegate to the underlying DRAM system implementation, which may collect various performance metrics such as bandwidth, latency, queue occupancy, and power consumption.

Sources: [src/memory_system.h:27-28](), [src/memory_system.cc:49-51]()

## 9. Integration Example

The following sequence diagram illustrates how a client application might integrate with the Memory System Interface:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant MemSys as "MemorySystem"
    
    Client->>MemSys: new MemorySystem(config_file, output_dir, read_cb, write_cb)
    
    loop For each simulation cycle
        Client->>MemSys: ClockTick()
        
        alt Need to send memory request
            Client->>MemSys: WillAcceptTransaction(addr, is_write)
            MemSys-->>Client: true
            Client->>MemSys: AddTransaction(addr, is_write)
        end
        
        Note over MemSys,Client: When transaction completes
        MemSys-->>Client: read_callback(addr) or write_callback(addr)
    end
    
    Client->>MemSys: PrintStats()
    Client->>MemSys: delete MemorySystem
```

This diagram shows the typical lifecycle of interaction with the Memory System Interface, from initialization through simulation to cleanup.

Sources: [src/memory_system.h:12-39]()

## Conclusion

The Memory System Interface provides a clean, consistent API for interacting with the DRAMsim3 simulator. It abstracts away the complexities of different memory technologies and implementations, allowing client applications to focus on their own functionality rather than the details of memory system operation.

---

# Page: Data Structures

# Data Structures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/common.cc](src/common.cc)
- [src/common.h](src/common.h)

</details>



## Purpose and Scope

This document describes the core data structures used in DRAMsim3 to represent memory addresses, commands, and transactions. These foundational data structures are essential for the simulator's operation as they define how memory operations are represented, tracked, and processed throughout the simulation cycle. For information about how these data structures are configured and mapped, see [Address Mapping](#3.1).

## Overview

DRAMsim3 uses three primary data structures to model memory operations:

1. **Address** - Represents the physical location within the memory hierarchy
2. **Command** - Represents specific instructions sent to the memory controller
3. **Transaction** - Represents higher-level memory operations (reads/writes) requested by the CPU

These data structures form a hierarchy of abstraction in the memory system:

```mermaid
graph TD
    Transaction["Transaction
    (CPU Memory Request)"]
    Command["Command
    (Controller Operation)"]
    Address["Address
    (Physical Memory Location)"]
    
    Transaction --> Command
    Command --> Address
    
    style Transaction stroke-width:2px
    style Command stroke-width:2px
    style Address stroke-width:2px
```

Sources: [src/common.h:10-126]()

## Address Structure

The `Address` structure represents a physical location within the memory hierarchy, decomposed into the various hardware components of a DRAM system.

### Structure Definition

```mermaid
classDiagram
    class Address {
        +int channel
        +int rank
        +int bankgroup
        +int bank
        +int row
        +int column
        +Address()
        +Address(int, int, int, int, int, int)
        +Address(const Address&)
    }
```

### Field Descriptions

| Field      | Description |
|------------|-------------|
| `channel`  | Memory channel identifier |
| `rank`     | DIMM rank identifier |
| `bankgroup`| Group of banks (introduced in DDR4) |
| `bank`     | Bank within a group |
| `row`      | Row address within a bank |
| `column`   | Column address within a row |

The `Address` structure encapsulates the complete physical location of a memory cell within the DRAM hierarchy. This hierarchical addressing is essential for accurately modeling the timing constraints and parallelism available in modern DRAM systems.

Sources: [src/common.h:10-33]()

## Command Structure

The `Command` structure represents specific operations that can be performed on the DRAM system, such as activating a row, reading data, or refreshing memory.

### Command Types

Commands are categorized using the `CommandType` enumeration:

```mermaid
classDiagram
    class CommandType {
        <<enumeration>>
        READ
        READ_PRECHARGE
        WRITE
        WRITE_PRECHARGE
        ACTIVATE
        PRECHARGE
        REFRESH_BANK
        REFRESH
        SREF_ENTER
        SREF_EXIT
        SIZE
    }
```

### Command Structure Definition

```mermaid
classDiagram
    class Command {
        -CommandType cmd_type
        -Address addr
        -uint64_t hex_addr
        +Command()
        +Command(CommandType, Address, uint64_t)
        +bool IsValid()
        +bool IsRefresh()
        +bool IsRead()
        +bool IsWrite()
        +bool IsReadWrite()
        +bool IsRankCMD()
        +int Channel()
        +int Rank()
        +int Bankgroup()
        +int Bank()
        +int Row()
        +int Column()
    }
    
    Command o-- Address : contains
    Command o-- CommandType : has type
```

### Field Descriptions

| Field       | Description |
|-------------|-------------|
| `cmd_type`  | Type of command (READ, WRITE, ACTIVATE, etc.) |
| `addr`      | Address object specifying the location in memory |
| `hex_addr`  | Original hexadecimal address from the transaction |

### Helper Methods

The `Command` class provides several helper methods to determine the command's type and extract components of the address:

- `IsValid()` - Checks if the command has a valid type
- `IsRefresh()` - Checks if the command is a refresh operation
- `IsRead()` - Checks if the command is a read operation
- `IsWrite()` - Checks if the command is a write operation
- `IsReadWrite()` - Checks if the command is either a read or write
- `IsRankCMD()` - Checks if the command operates at the rank level

These helper methods make it easier for the controller and command queue components to process and prioritize commands based on their type and target.

Sources: [src/common.h:54-105](), [src/common.cc:9-27]()

## Transaction Structure

The `Transaction` structure represents high-level memory operations (reads or writes) requested by the CPU. Transactions are the interface between the CPU and the memory controller.

### Structure Definition

```mermaid
classDiagram
    class Transaction {
        +uint64_t addr
        +uint64_t added_cycle
        +uint64_t complete_cycle
        +bool is_write
        +Transaction()
        +Transaction(uint64_t, bool)
        +Transaction(const Transaction&)
    }
```

### Field Descriptions

| Field            | Description |
|------------------|-------------|
| `addr`           | Memory address for the transaction |
| `added_cycle`    | Cycle when the transaction was added to the queue |
| `complete_cycle` | Cycle when the transaction was completed |
| `is_write`       | Flag indicating if this is a write (true) or read (false) operation |

The controller converts transactions into a sequence of commands that are issued to the memory system. Transactions represent the programmer's view of memory operations, while commands represent the hardware-level operations needed to fulfill those transactions.

Sources: [src/common.h:107-126](), [src/common.cc:29-42]()

## Data Flow and Relationships

The following diagram illustrates how these data structures interact during the simulation process:

```mermaid
sequenceDiagram
    participant CPU as "CPU/Client"
    participant MemSys as "MemorySystem"
    participant Controller as "Controller"
    participant CmdQueue as "CommandQueue"
    participant Bank as "BankState"
    
    Note over CPU,Bank: Transaction Flow
    CPU->>MemSys: AddTransaction(Transaction)
    MemSys->>Controller: AddTransaction(Transaction)
    Controller->>Controller: Convert to Commands
    
    Note over CPU,Bank: Command Flow
    Controller->>CmdQueue: EnqueueCommand(Command)
    CmdQueue->>Bank: Check if ready
    Bank-->>CmdQueue: Status
    CmdQueue-->>Controller: GetCommandToIssue()
    Controller->>Bank: UpdateState(Command)
    
    Note over CPU,Bank: Completion
    Controller->>MemSys: Transaction completed
    MemSys->>CPU: Callback notification
```

This sequence demonstrates how:
1. A Transaction is created by the CPU (client application)
2. The MemorySystem passes it to the Controller
3. The Controller breaks it down into specific Commands
4. Commands are queued, prioritized, and issued based on bank state and timing constraints
5. Once all Commands for a Transaction are complete, the completion is reported back to the CPU

Sources: [src/common.h:10-126]()

## Helper Functions

DRAMsim3 includes several utility functions for working with these data structures:

| Function | Purpose |
|----------|---------|
| `ModuloWidth` | Extract bits from a specific position in an address |
| `GetBitInPos` | Get the binary value of a specific bit in an integer |
| `operator<<` (Command) | Format Command objects for output |
| `operator<<` (Transaction) | Format Transaction objects for output |
| `operator>>` (Transaction) | Parse Transaction objects from input |

These helper functions facilitate address mapping, bit manipulation, and I/O operations for the core data structures.

Sources: [src/common.h:35-41](), [src/common.h:44](), [src/common.cc:9-42]()

## Role in the System

These data structures interact with other components in the DRAMsim3 system as follows:

```mermaid
graph TD
    subgraph "Memory System Interface"
        CPU["CPU/Client"]
        MemSys["MemorySystem"]
    end
    
    subgraph "Core Data Structures"
        Trans["Transaction"]
        Cmd["Command"]
        Addr["Address"]
    end
    
    subgraph "Controller Components"
        Ctrl["Controller"]
        CmdQ["CommandQueue"]
        BankState["BankState"]
        ChState["ChannelState"]
    end
    
    subgraph "Configuration"
        Config["Config"]
        AddrMap["AddressMapping"]
    end
    
    CPU -->|"Creates"| Trans
    MemSys -->|"Processes"| Trans
    Ctrl -->|"Converts to"| Cmd
    Cmd -->|"Contains"| Addr
    
    Config -->|"Defines"| AddrMap
    AddrMap -->|"Creates"| Addr
    
    Ctrl -->|"Schedules"| Cmd
    CmdQ -->|"Prioritizes"| Cmd
    BankState -->|"Tracks state for"| Addr
    ChState -->|"Tracks timing for"| Cmd
    
    style Trans stroke-width:2px
    style Cmd stroke-width:2px
    style Addr stroke-width:2px
```

The data structures serve as the common language between different components of the simulator:

1. **Transactions** are the interface between the client application and the memory system
2. **Commands** are the interface between the controller and the memory hardware
3. **Addresses** define the physical location in memory that commands operate on

Together, these structures enable DRAMsim3 to accurately model memory operations from high-level requests down to the physical hardware interactions.

Sources: [src/common.h:10-126]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3_1Gb_x8_1333.ini](configs/DDR3_1Gb_x8_1333.ini)
- [configs/DDR4_8Gb_x8_2400.ini](configs/DDR4_8Gb_x8_2400.ini)
- [configs/GDDR5X_8Gb_x32.ini](configs/GDDR5X_8Gb_x32.ini)
- [configs/GDDR5_8Gb_x32.ini](configs/GDDR5_8Gb_x32.ini)
- [scripts/final_PowerTemperature_map.py](scripts/final_PowerTemperature_map.py)
- [src/configuration.cc](src/configuration.cc)
- [src/configuration.h](src/configuration.h)

</details>



The Configuration System in DRAMsim3 provides a flexible framework for defining and managing simulation parameters. This system enables users to specify various aspects of DRAM behavior, from hardware organization to timing constraints, through configuration files. For specific information about address mapping configurations, see [Address Mapping](#3.1).

## Overview

The Configuration System centralizes all parameters that control the simulation of different memory technologies. It processes configuration files, validates inputs, calculates derived parameters, and makes configuration data available to other simulator components.

```mermaid
graph TD
    subgraph "Configuration System"
        ConfigFile["Configuration File (.ini)"]
        ConfigClass["Config Class"]
        INIReader["INIReader"]
    end
    
    subgraph "Consumers"
        MemSys["MemorySystem"]
        Controller["Controller"]
        Timing["Timing Parameters"]
        DRAMSys["DRAM System"]
        Refresh["Refresh Mechanism"]
        AddrMapping["Address Mapping"]
    end
    
    ConfigFile --> INIReader
    INIReader --> ConfigClass
    ConfigClass --> MemSys
    ConfigClass --> Controller
    ConfigClass --> Timing
    ConfigClass --> DRAMSys
    ConfigClass --> Refresh
    ConfigClass --> AddrMapping
```

Sources: [src/configuration.h:34-201](), [src/configuration.cc:11-31]()

## Configuration Files

DRAMsim3 uses INI-formatted configuration files to define simulation parameters. These files are organized into sections that group related parameters:

| Section | Purpose |
|---------|---------|
| `dram_structure` | Defines memory organization (protocol, banks, rows, etc.) |
| `timing` | Sets memory timing parameters (tCK, CL, tRCD, etc.) |
| `power` | Specifies power-related parameters (voltage, current) |
| `system` | Controls system-level configurations (channels, mapping) |
| `other` | Contains miscellaneous settings (output options) |
| `thermal` | Optional section for thermal modeling parameters |

Here's a simplified example of a configuration file structure:

```
[dram_structure]
protocol = DDR4
bankgroups = 4
banks_per_group = 4
rows = 65536
columns = 1024
device_width = 8
BL = 8

[timing]
tCK = 0.83
CL = 17
...

[system]
channel_size = 16384
channels = 1
address_mapping = rochrababgco
...
```

Sources: [configs/DDR4_8Gb_x8_2400.ini:1-76](), [configs/DDR3_1Gb_x8_1333.ini:1-69]()

## The Config Class

The `Config` class is the core component of the Configuration System. It reads parameters from the INI file and makes them available to the rest of the simulator. The class maintains numerous member variables for different parameter categories.

```mermaid
classDiagram
    class Config {
        +protocol: DRAMProtocol
        +channels: int
        +ranks: int
        +banks: int
        +rows: int
        +columns: int
        +tCK: double
        +CL: int
        +address_mapping: string
        +Config(config_file, out_dir)
        +AddressMapping(hex_addr)
        -InitSystemParams()
        -InitDRAMParams()
        -InitTimingParams()
        -InitPowerParams()
        -InitOtherParams()
        -InitThermalParams()
        -SetAddressMapping()
        -CalculateSize()
    }
    
    class DRAMProtocol {
        <<enumeration>>
        DDR3
        DDR4
        GDDR5
        GDDR5X
        GDDR6
        LPDDR
        LPDDR3
        LPDDR4
        HBM
        HBM2
        HMC
    }
    
    class RefreshPolicy {
        <<enumeration>>
        RANK_LEVEL_SIMULTANEOUS
        RANK_LEVEL_STAGGERED
        BANK_LEVEL_STAGGERED
    }
    
    Config --> DRAMProtocol
    Config --> RefreshPolicy
```

The `Config` constructor follows a sequential initialization process:

1. Loads the configuration file using INIReader
2. Initializes system parameters (channels, address mapping)
3. Initializes DRAM structure parameters (protocol, banks, rows)
4. Calculates memory size
5. Sets up address mapping
6. Initializes timing parameters (tCK, CL, etc.)
7. Initializes power parameters
8. Initializes other parameters (output settings)
9. Initializes thermal parameters (if enabled)

Sources: [src/configuration.h:34-201](), [src/configuration.cc:11-31]()

## Parameter Categories

### System Parameters

System parameters define the high-level organization of the memory system:

| Parameter | Description |
|-----------|-------------|
| `channel_size` | Size of each channel in MB |
| `channels` | Number of memory channels |
| `bus_width` | Width of memory bus in bits |
| `address_mapping` | Scheme for address mapping |
| `queue_structure` | Command queue organization |
| `refresh_policy` | Policy for refresh operations |
| `row_buf_policy` | Row buffer management policy |

These parameters are initialized in the `InitSystemParams()` method.

Sources: [src/configuration.cc:217-248](), [src/configuration.h:123-135]()

### DRAM Structure Parameters

DRAM structure parameters define the physical organization of memory:

| Parameter | Description |
|-----------|-------------|
| `protocol` | Memory protocol (DDR3, DDR4, HBM, etc.) |
| `bankgroups` | Number of bank groups |
| `banks_per_group` | Banks in each bank group |
| `rows` | Number of rows per bank |
| `columns` | Number of columns per row |
| `device_width` | Width of each memory device in bits |
| `BL` | Burst length |

These parameters are initialized in the `InitDRAMParams()` method.

Sources: [src/configuration.cc:87-152](), [src/configuration.h:38-51]()

### Timing Parameters

Timing parameters define the temporal constraints of memory operations:

| Parameter | Description |
|-----------|-------------|
| `tCK` | Clock cycle time in nanoseconds |
| `CL` | CAS latency |
| `tRCD` | RAS to CAS delay |
| `tRP` | Row precharge time |
| `tRAS` | Row active time |
| `tRFC` | Refresh cycle time |
| `tREFI` | Refresh interval |

These parameters are initialized in the `InitTimingParams()` method.

Sources: [src/configuration.cc:295-345](), [src/configuration.h:58-94]()

### Power Parameters

Power parameters define the electrical characteristics for power calculation:

| Parameter | Description |
|-----------|-------------|
| `VDD` | Supply voltage |
| `IDD0` | Operating one bank active-precharge current |
| `IDD2P` | Precharge power-down current |
| `IDD2N` | Precharge standby current |
| `IDD4W` | Operating burst write current |
| `IDD4R` | Operating burst read current |
| `IDD5AB` | All bank auto-refresh current |

These parameters and derived energy values are initialized in the `InitPowerParams()` method.

Sources: [src/configuration.cc:183-215](), [src/configuration.h:102-112]()

### Other Parameters

Other parameters control simulator behavior and output:

| Parameter | Description |
|-----------|-------------|
| `epoch_period` | Statistics reporting interval |
| `output_level` | Detail level for output |
| `output_dir` | Directory for output files |
| `output_prefix` | Prefix for output filenames |

These parameters are initialized in the `InitOtherParams()` method.

Sources: [src/configuration.cc:154-181](), [src/configuration.h:138-144]()

## Address Mapping

The address mapping configuration determines how memory addresses are translated to physical locations in the DRAM system. This is a critical aspect of memory performance.

```mermaid
graph LR
    subgraph "Memory Address"
        HexAddr["Memory Address (hex)"]
    end
    
    subgraph "Physical Location"
        Channel["Channel"]
        Rank["Rank"]
        BankGroup["Bank Group"]
        Bank["Bank"]
        Row["Row"]
        Column["Column"]
    end
    
    HexAddr --> Config["Config.AddressMapping()"]
    Config --> Channel
    Config --> Rank
    Config --> BankGroup
    Config --> Bank
    Config --> Row
    Config --> Column
```

The address mapping configuration is specified by a string like `"rochrababgco"` where each two characters represent a field:
- `ch` - channel
- `ra` - rank
- `bg` - bank group
- `ba` - bank
- `ro` - row
- `co` - column

The order of these fields in the string determines the address bits' mapping.

The `SetAddressMapping()` method configures bit positions and masks for each field based on the specified mapping.

Sources: [src/configuration.cc:347-404](), [src/configuration.cc:33-42](), [src/configuration.h:53-56]()

## Thermal Configuration

When compiled with the `THERMAL` flag, DRAMsim3 includes thermal modeling capabilities. The thermal configuration parameters include:

| Parameter | Description |
|-----------|-------------|
| `const_logic_power` | Constant logic power |
| `mat_dim_x` | Matrix dimension in x direction |
| `mat_dim_y` | Matrix dimension in y direction |
| `chip_dim_x` | Chip dimension in x direction |
| `chip_dim_y` | Chip dimension in y direction |
| `amb_temp` | Ambient temperature |

These parameters are initialized in the `InitThermalParams()` method when thermal modeling is enabled.

Sources: [src/configuration.cc:250-292](), [src/configuration.h:165-182]()

## Configuration Workflow

The configuration workflow follows these steps:

1. The user provides a configuration file path
2. The `Config` constructor loads and parses the file
3. Various initialization methods process different parameter categories
4. Derived parameters are calculated based on the loaded configuration
5. Other components access configuration parameters as needed during simulation

```mermaid
sequenceDiagram
    participant User as "User"
    participant MemSys as "MemorySystem"
    participant Config as "Config"
    participant Reader as "INIReader"
    
    User->>MemSys: Create(config_file, output_dir)
    MemSys->>Config: Create(config_file, output_dir)
    Config->>Reader: Parse(config_file)
    Reader-->>Config: Return parsed data
    
    Config->>Config: InitSystemParams()
    Config->>Config: InitDRAMParams()
    Config->>Config: CalculateSize()
    Config->>Config: SetAddressMapping()
    Config->>Config: InitTimingParams()
    Config->>Config: InitPowerParams()
    Config->>Config: InitOtherParams()
    
    alt THERMAL enabled
        Config->>Config: InitThermalParams()
    end
    
    Config-->>MemSys: Return configured instance
    MemSys->>MemSys: Initialize with configuration
```

Sources: [src/configuration.cc:11-31]()

## Supported Memory Technologies

The Configuration System supports a wide range of memory technologies through the `DRAMProtocol` enumeration:

| Protocol | Description |
|----------|-------------|
| DDR3 | Double Data Rate 3 |
| DDR4 | Double Data Rate 4 |
| GDDR5 | Graphics Double Data Rate 5 |
| GDDR5X | Graphics Double Data Rate 5X |
| GDDR6 | Graphics Double Data Rate 6 |
| LPDDR | Low Power Double Data Rate |
| LPDDR3 | Low Power Double Data Rate 3 |
| LPDDR4 | Low Power Double Data Rate 4 |
| HBM | High Bandwidth Memory |
| HBM2 | High Bandwidth Memory 2 |
| HMC | Hybrid Memory Cube |

The `GetDRAMProtocol()` method converts the protocol string from the configuration file to the corresponding enumeration value.

Sources: [src/configuration.cc:65-80](), [src/configuration.h:12-25]()

---

# Page: Address Mapping

# Address Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/configuration.cc](src/configuration.cc)
- [src/configuration.h](src/configuration.h)

</details>



Address mapping in DRAMsim3 is the mechanism that translates a linear memory address from a CPU or client application into physical DRAM locations defined by channel, rank, bankgroup, bank, row, and column. This translation process is crucial for system performance as different mapping schemes can significantly impact spatial locality, bank-level parallelism, and ultimately, memory access efficiency.

This document explains how memory addresses are mapped to physical DRAM locations in DRAMsim3, including the configuration options, internal implementation, and key components involved in this process. For information about timing parameters that affect DRAM operations after an address is mapped, see [Timing Parameters](#3.2).

## Basic Concepts

In DRAMsim3, a memory address is decomposed into six fields:

- **Channel (ch)**: Selects one of multiple independent DRAM channels
- **Rank (ra)**: Selects a rank (set of DRAM chips that operate in lockstep)
- **Bankgroup (bg)**: Selects a group of banks within a rank
- **Bank (ba)**: Selects a specific bank within a bankgroup
- **Row (ro)**: Selects a row within a bank
- **Column (co)**: Selects a column within a row

The exact bit positions for each field are determined by the address mapping configuration.

Sources: [src/configuration.h:53-56]()

## Address Mapping Process

The following diagram illustrates how a memory address is translated from a linear address to a physical DRAM location:

```mermaid
flowchart LR
    CPUAddr["CPU Memory Address\n(64-bit hex)"] --> ShiftAddr["Shifted Address\n(Byte Address / Request Size)"]
    ShiftAddr --> ExtractFields["Extract Fields"]
    ExtractFields --> DRAMAddr["DRAM Physical Address\n(Channel, Rank, BankGroup, Bank, Row, Column)"]
    
    subgraph "Config::AddressMapping"
        ShiftAddr
        ExtractFields
    end
```

Sources: [src/configuration.cc:33-42]()

The address mapping process consists of these key steps:

1. The incoming 64-bit hex address is first shifted right by `shift_bits` to account for the request size (determined by bus width and burst length).
2. Each component (channel, rank, bankgroup, bank, row, column) is extracted using bit positions and masks.
3. An Address object containing all these components is returned.

## Address Mapping Configuration

DRAMsim3 allows customizing the address mapping through configuration files. The mapping is specified using a 12-character string where each two characters represent one of the six fields.

### Mapping String Format

The mapping string follows the format: `"AABBCCDDEEFF"` where each pair of letters represents:
- **ch**: Channel
- **ra**: Rank
- **bg**: Bankgroup
- **ba**: Bank
- **ro**: Row
- **co**: Column

For example, the default mapping `"chrobabgraco"` specifies the bit field order as: channel → row → bank → bankgroup → rank → column.

```mermaid
graph TD
    hex["64-bit Hex Address"] --> shift["Shift by request_size_bytes"]
    shift --> parts["Extract Components"]
    
    subgraph "Address Fields (chrobabgraco mapping)"
        c1["Channel Bits"] --- r1["Row Bits"] --- b1["Bank Bits"]
        b1 --- bg1["BankGroup Bits"] --- ra1["Rank Bits"] --- co1["Column Bits"]
    end
    
    parts --> Address["Address Object\n(Channel, Rank, BankGroup, Bank, Row, Column)"]
```

Sources: [src/configuration.cc:347-404](), [src/configuration.cc:222-223]()

### Address Bit Layout

The bit width of each field depends on the memory system configuration:

| Field | Width Calculation | Description |
|-------|-------------------|-------------|
| Channel (ch) | log₂(channels) | Bits required to address all channels |
| Rank (ra) | log₂(ranks) | Bits required to address all ranks |
| Bankgroup (bg) | log₂(bankgroups) | Bits required to address all bankgroups |
| Bank (ba) | log₂(banks_per_group) | Bits required to address banks within a group |
| Row (ro) | log₂(rows) | Bits required to address all rows |
| Column (co) | log₂(columns) - log₂(BL) | Bits required to address columns, accounting for burst length |

The bit positions for each field are calculated based on the order specified in the mapping string.

Sources: [src/configuration.cc:355-362]()

## Internal Implementation

### SetAddressMapping Method

The `SetAddressMapping()` method in the `Config` class is responsible for initializing the address mapping parameters:

1. Calculates the request size in bytes based on the bus width and burst length
2. Determines the bit width for each field (channel, rank, bankgroup, bank, row, column)
3. Parses the address mapping string to determine the order of fields
4. Calculates the bit position and mask for each field

```mermaid
flowchart TD
    A["SetAddressMapping()"] --> B["Calculate request_size_bytes"]
    B --> C["Calculate bit widths for each field"]
    C --> D["Parse address_mapping string"]
    D --> E["Calculate bit positions"]
    E --> F["Create bit masks"]
    
    subgraph "Field Bit Positions"
        ch_pos["ch_pos"] 
        ra_pos["ra_pos"]
        bg_pos["bg_pos"]
        ba_pos["ba_pos"]
        ro_pos["ro_pos"]
        co_pos["co_pos"]
    end
    
    subgraph "Field Bit Masks"
        ch_mask["ch_mask"]
        ra_mask["ra_mask"]
        bg_mask["bg_mask"]
        ba_mask["ba_mask"]
        ro_mask["ro_mask"]
        co_mask["co_mask"]
    end
    
    F --> ch_pos & ra_pos & bg_pos & ba_pos & ro_pos & co_pos
    F --> ch_mask & ra_mask & bg_mask & ba_mask & ro_mask & co_mask
```

Sources: [src/configuration.cc:347-404]()

### AddressMapping Method

Once the bit positions and masks are set up, the `AddressMapping()` method uses them to translate a hex address into an `Address` object:

```mermaid
flowchart LR
    A["AddressMapping(hex_addr)"] --> B["Shift address by shift_bits"]
    B --> C["Extract channel using ch_pos and ch_mask"]
    B --> D["Extract rank using ra_pos and ra_mask"]
    B --> E["Extract bankgroup using bg_pos and bg_mask"]
    B --> F["Extract bank using ba_pos and ba_mask"]
    B --> G["Extract row using ro_pos and ro_mask"]
    B --> H["Extract column using co_pos and co_mask"]
    C & D & E & F & G & H --> I["Create Address object"]
```

Sources: [src/configuration.cc:33-42]()

## Memory Technology Considerations

Different memory technologies have specific considerations that affect address mapping:

1. **GDDR Memory**: Column address is multiplied by BL (burst length) to account for the GDDR column definition
   ```
   if (IsGDDR()) {
       columns *= BL;
   }
   ```

2. **HBM Memory**: Column address is multiplied by 2 to account for the HBM prefetch
   ```
   else if (IsHBM()) {
       columns *= 2;
   }
   ```

Sources: [src/configuration.cc:146-150]()

## Impact of Address Mapping

The choice of address mapping can significantly impact the performance of a DRAM system:

| Mapping Approach | Benefits | Potential Issues |
|------------------|----------|------------------|
| Row-interleaved | Better spatial locality | Can cause bank conflicts |
| Bank-interleaved | Better bank parallelism | May reduce row buffer hits |
| Channel-interleaved | Distributes load across channels | May reduce channel locality |

Selecting an appropriate address mapping depends on the specific application's memory access patterns and the DRAM system architecture.

## Conclusion

Address mapping in DRAMsim3 provides a flexible mechanism to translate memory addresses from a linear space to physical DRAM locations. The mapping configuration allows users to customize how addresses are distributed across channels, ranks, bankgroups, banks, rows, and columns, which can significantly impact memory system performance.

By understanding and properly configuring address mapping, users can optimize DRAMsim3 simulations to better match the behavior of real systems or to explore the performance impacts of different mapping schemes.

---

# Page: Timing Parameters

# Timing Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/configuration.cc](src/configuration.cc)
- [src/configuration.h](src/configuration.h)
- [src/timing.cc](src/timing.cc)
- [src/timing.h](src/timing.h)

</details>



Timing parameters are essential constraints that govern DRAM operation, defining the minimum time intervals between various memory commands. These parameters are critical for ensuring accurate simulation of DRAM behavior in DRAMsim3. They dictate when commands like reads, writes, activates, and precharges can be issued, directly affecting both memory latency and bandwidth.

This page explains how timing parameters are defined, initialized, and used within DRAMsim3's simulation framework. For information about address mapping, which determines how memory addresses are translated to physical DRAM locations, see [Address Mapping](#3.1).

## Key Timing Parameters and Their Meaning

DRAMsim3 implements a comprehensive set of timing parameters to ensure accurate simulation of different DRAM protocols. These parameters are organized into several categories:

```mermaid
graph TD
    subgraph "Access Latency Parameters"
        CL["CL - CAS Latency"]
        AL["AL - Additive Latency"]
        CWL["CWL - CAS Write Latency"]
        RL["RL - Read Latency (AL+CL)"]
        WL["WL - Write Latency (AL+CWL)"]
    end
    
    subgraph "Row Operation Parameters"
        tRCD["tRCD - RAS to CAS Delay"]
        tRP["tRP - Row Precharge time"]
        tRAS["tRAS - Row Active time"]
        tRC["tRC - Row Cycle time (tRAS+tRP)"]
        tRRD_L["tRRD_L - RAS to RAS Delay (same bankgroup)"]
        tRRD_S["tRRD_S - RAS to RAS Delay (different bankgroup)"]
        tFAW["tFAW - Four Activate Window"]
    end
    
    subgraph "Column Operation Parameters"
        tCCD_L["tCCD_L - CAS to CAS Delay (same bankgroup)"]
        tCCD_S["tCCD_S - CAS to CAS Delay (different bankgroup)"]
        tWTR_L["tWTR_L - Write To Read (same bankgroup)"]
        tWTR_S["tWTR_S - Write To Read (different bankgroup)"]
        tRTP["tRTP - Read To Precharge"]
    end
    
    subgraph "Refresh Parameters"
        tRFC["tRFC - Refresh Cycle time"]
        tREFI["tREFI - Refresh Interval"]
        tRFCb["tRFCb - Per-Bank Refresh Cycle time"]
        tREFIb["tREFIb - Per-Bank Refresh Interval"]
    end
```

Sources:
- [src/configuration.h:58-93]()
- [src/configuration.cc:295-345]()

The following table lists the most important timing parameters with their descriptions and default values:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `tCK` | Clock cycle time in nanoseconds | 1.0 |
| `CL` | CAS (Column Address Strobe) Latency | 12 |
| `CWL` | CAS Write Latency | 12 |
| `AL` | Additive Latency | 0 |
| `tRCD` | RAS to CAS Delay | 10 |
| `tRP` | Row Precharge time | 10 |
| `tRAS` | Row Active time | 24 |
| `tRC` | Row Cycle time (tRAS + tRP) | Calculated |
| `tCCD_L` | CAS to CAS Delay (same bankgroup) | 6 |
| `tCCD_S` | CAS to CAS Delay (different bankgroup) | 4 |
| `tRRD_L` | RAS to RAS Delay (same bankgroup) | 4 |
| `tRRD_S` | RAS to RAS Delay (different bankgroup) | 4 |
| `tWTR_L` | Write to Read Delay (same bankgroup) | 5 |
| `tWTR_S` | Write to Read Delay (different bankgroup) | 5 |
| `tRFC` | Refresh Cycle time | 74 |
| `tREFI` | Refresh Interval | 7800 |
| `tFAW` | Four Activate Window | 50 |

Sources:
- [src/configuration.cc:300-326]()

## Timing Parameters Configuration and Initialization

Timing parameters are configured in the INI configuration file and initialized by the `Config` class during system startup.

```mermaid
sequenceDiagram
    participant CFG as Config
    participant TP as Timing Parameters
    participant TC as Timing Class
    participant CTRL as Controller
    
    CFG->>CFG: new Config(config_file, output_dir)
    CFG->>CFG: InitSystemParams()
    CFG->>CFG: InitDRAMParams()
    CFG->>TP: InitTimingParams()
    CFG->>TC: new Timing(config)
    TC->>TC: Calculate command timing constraints
    TC->>CTRL: Provide timing constraints
    CTRL->>CTRL: Use constraints for command scheduling
```

The `InitTimingParams()` method in the `Config` class reads timing parameters from the configuration file or uses default values if not specified:

```
Config::InitTimingParams() {
    tCK = reader.GetReal("timing", "tCK", 1.0);
    AL = GetInteger("timing", "AL", 0);
    CL = GetInteger("timing", "CL", 12);
    ...
    // Calculate derived parameters
    RL = AL + CL;
    WL = AL + CWL;
    read_delay = RL + burst_cycle;
    write_delay = WL + burst_cycle;
}
```

Sources:
- [src/configuration.cc:11-31]()
- [src/configuration.cc:295-345]()

## Protocol-Specific Timing Parameters

DRAMsim3 supports various DRAM protocols, each with unique timing characteristics:

### DDR3/DDR4
Standard timing parameters as listed above, with protocol-specific defaults.

### GDDR5/5X/6
Additional parameters:
- `tPPD`: Precharge to Precharge Delay
- `t32AW`: 32-bank Activation Window
- `tRCDRD`: RAS to CAS Delay for Reads (potentially different from writes)
- `tRCDWR`: RAS to CAS Delay for Writes

### HBM/HBM2
Modified timings for the high-bandwidth memory architecture with stacked dies.

### Burst Cycle Calculation
The burst cycle parameter is calculated differently based on protocol:

```
if (protocol == GDDR5) {
    burst_cycle = BL / 4;
} else if (protocol == GDDR5X) {
    burst_cycle = BL / 8;
} else if (protocol == GDDR6) {
    burst_cycle = BL / 16;
} else { // DDR3, DDR4, HBM, etc.
    burst_cycle = BL / 2;
}
```

Sources:
- [src/configuration.cc:124-137]()
- [src/configuration.cc:330-336]()

## Command Timing Visualization

The following sequence diagram illustrates how key timing parameters constrain command sequences:

```mermaid
sequenceDiagram
    participant C as Controller
    participant B as Bank
    
    Note over C,B: Row Access Sequence
    C->>B: ACTIVATE
    Note right of B: Row is activated
    Note over C,B: tRCD cycles
    C->>B: READ
    Note right of B: Data access begins
    Note over C,B: CL cycles
    B-->>C: Data returned
    Note over C,B: tRAS (minimum time row must stay active)
    C->>B: PRECHARGE
    Note right of B: Row is precharged
    Note over C,B: tRP cycles
    C->>B: ACTIVATE (new row)
    Note right of B: New row activated
    
    Note over C,B: Read to Read Timing
    C->>B: READ (Bank 0)
    Note over C,B: tCCD_L or tCCD_S cycles (depending on bank group)
    C->>B: READ (Bank 1)
    
    Note over C,B: Write to Read Timing
    C->>B: WRITE
    Note over C,B: WL + BL/2 + tWTR cycles
    C->>B: READ
```

Sources:
- [src/timing.cc:13-37]()

## Command Timing Constraints Implementation

The `Timing` class converts the individual timing parameters into comprehensive command-to-command timing constraints that the controller uses to determine when commands can be issued.

```mermaid
graph TD
    Config["Config"] -->|"Provides parameters"| Timing["Timing"]
    
    Timing -->|"Creates"| ConstraintTables["Command Timing Constraint Tables"]
    
    ConstraintTables --> SB["same_bank"]
    ConstraintTables --> SBSBG["other_banks_same_bankgroup"]
    ConstraintTables --> OBGSR["other_bankgroups_same_rank"]
    ConstraintTables --> OR["other_ranks"]
    ConstraintTables --> SR["same_rank"]
    
    SB -->|"Example"| ReadToRead["READ→READ: tCCD_L cycles"]
    SBSBG -->|"Example"| ActivateToActivate["ACTIVATE→ACTIVATE: tRRD_L cycles"]
    OBGSR -->|"Example"| WriteToRead["WRITE→READ: tWTR_S cycles"]
    
    Controller["Controller"] -->|"Uses"| ConstraintTables
    Controller -->|"Issues commands"| DRAM["DRAM System"]
```

The `Timing` class organizes constraints into five key vectors:

1. `same_bank`: Timing constraints for commands to the same bank
2. `other_banks_same_bankgroup`: Constraints for different banks in the same bankgroup  
3. `other_bankgroups_same_rank`: Constraints for different bankgroups in the same rank
4. `other_ranks`: Constraints for different ranks
5. `same_rank`: Constraints for rank-level commands like refresh

Each constraint is stored as a pair of `CommandType` and integer cycle count, representing the minimum time between commands.

Sources:
- [src/timing.h:10-20]()
- [src/timing.cc:7-265]()

## Calculation of Derived Timing Parameters

Some timing parameters are derived from others, forming a hierarchy of constraints:

```mermaid
graph TD
    tCK["tCK - Clock cycle time"]
    CL["CL - CAS Latency"]
    AL["AL - Additive Latency"]
    BL["BL - Burst Length"]
    
    tCK --> burstCycle["burst_cycle = BL/2 (DDR3/4/HBM)"]
    CL --> RL["RL = AL + CL"]
    AL --> RL
    
    BL --> burstCycle
    
    RL --> readDelay["read_delay = RL + burst_cycle"]
    burstCycle --> readDelay
    
    CWL["CWL - CAS Write Latency"]
    AL --> WL["WL = AL + CWL"]
    CWL --> WL
    
    WL --> writeDelay["write_delay = WL + burst_cycle"]
    burstCycle --> writeDelay
    
    tRAS["tRAS - Row Active time"]
    tRP["tRP - Row Precharge time"]
    
    tRAS --> tRC["tRC = tRAS + tRP"]
    tRP --> tRC
```

Sources:
- [src/configuration.cc:317-343]()

## Impact on Memory Performance

Timing parameters directly affect key performance metrics:

1. **Latency**: Parameters like CL, tRCD, and tRP determine the delay for memory accesses
2. **Bandwidth**: Parameters like tCCD_L/S limit the rate at which commands can be issued 
3. **Bank Parallelism**: Parameters like tRRD_L/S and tFAW constrain how quickly multiple banks can be activated

By adjusting these parameters in configuration files, users can model different generations of memory technologies with varying performance characteristics.

## Conclusion

Timing parameters form the foundation of accurate DRAM simulation in DRAMsim3. They define the constraints that ensure the simulator faithfully reproduces the behavior of real DRAM devices. Understanding these parameters is essential for correctly configuring the simulator and interpreting its results.

The `Timing` class transforms these individual parameters into comprehensive command scheduling constraints that the memory controller uses to determine when commands can be issued. This approach enables DRAMsim3 to provide cycle-accurate simulation across a wide range of DRAM protocols and configurations.

---

# Page: Controller

# Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/controller.cc](src/controller.cc)
- [src/controller.h](src/controller.h)

</details>



The Controller is a fundamental component of DRAMsim3 that manages memory transactions, converts them into DRAM commands, and orchestrates their execution. It acts as the decision-making center that enforces memory timing constraints, manages transaction queues, and implements memory access policies. For information about the Command Queue, which is used by the Controller to manage individual commands, see [Command Queue](#4.1).

## Overview

The Controller sits between the memory system interface and the physical DRAM devices. It receives memory transactions (reads and writes) from the processor, schedules them according to various policies, and issues the appropriate commands to the DRAM devices. The Controller also collects performance statistics and optionally interacts with thermal modeling components.

```mermaid
graph TD
    User["CPU/User Application"] --> MemSys["MemorySystem"]
    MemSys --> DRAMSys["DRAMSystem"]
    DRAMSys --> Controller["Controller"]
    
    Controller --> CmdQueue["CommandQueue"]
    Controller --> ChannelState["ChannelState"]
    Controller --> Refresh["Refresh"]
    Controller --> SimpleStats["SimpleStats"]
    
    CmdQueue --> BankState["BankState"]
    
    subgraph "Controller Internal Queues"
        TQ["Transaction Queues"]
        PQ["Pending Queues"]
        RQ["Return Queue"]
    end
    
    Controller --> TQ
    Controller --> PQ
    Controller --> RQ
    
    Controller -.-> ThermalCalc["ThermalCalculator (optional)"]
```

Sources: [src/controller.h:22-83](), [src/controller.cc:8-38]()

## Controller Components

The Controller manages several key components:

1. **Transaction Queues**: Buffers that store memory transactions from the CPU
2. **Command Queue**: Manages and schedules DRAM commands
3. **Channel State**: Tracks the state of memory channels, ranks, and banks
4. **Refresh Mechanism**: Handles memory refresh operations
5. **Statistics Collection**: Records performance metrics

### Transaction Queue Structure

```mermaid
classDiagram
    class Controller {
        -unified_queue_ : vector~Transaction~
        -read_queue_ : vector~Transaction~
        -write_buffer_ : vector~Transaction~
        -pending_rd_q_ : multimap~uint64_t, Transaction~
        -pending_wr_q_ : multimap~uint64_t, Transaction~
        -return_queue_ : vector~Transaction~
        +AddTransaction(Transaction) : bool
        +ReturnDoneTrans(uint64_t) : pair~uint64_t, int~
        -ScheduleTransaction() : void
    }
    
    class Transaction {
        +uint64_t addr
        +uint64_t added_cycle
        +uint64_t complete_cycle
        +bool is_write
    }
    
    Controller *-- Transaction : manages
```

Sources: [src/controller.h:54-65](), [src/controller.cc:161-195]()

## Controller Operation

The Controller operates on a cycle-by-cycle basis, processing transactions, issuing commands, and maintaining the state of the memory system.

### Main Control Flow

```mermaid
sequenceDiagram
    participant CPU as CPU/Application
    participant Controller as Controller
    participant CmdQueue as CommandQueue
    participant ChState as ChannelState
    participant Refresh as Refresh
    
    Note over Controller: Clock Tick Start
    Controller->>Refresh: ClockTick()
    Controller->>CmdQueue: GetCommandToIssue()
    CmdQueue-->>Controller: Command to Issue
    
    alt Command is Valid
        Controller->>Controller: IssueCommand(cmd)
        Controller->>ChState: UpdateTimingAndStates(cmd, clk_)
        Controller->>Controller: UpdateCommandStats(cmd)
    end
    
    Controller->>Controller: ScheduleTransaction()
    Controller->>CmdQueue: ClockTick()
    
    Note over Controller: Clock Tick End
    
    CPU->>Controller: AddTransaction(trans)
    Controller->>Controller: Add to appropriate queue
    
    alt Transaction Complete
        Controller-->>CPU: ReturnDoneTrans(clk)
    end
```

Sources: [src/controller.cc:65-149](), [src/controller.cc:197-227]()

### Transaction Processing Steps

1. **Transaction Acceptance**: The Controller checks if it can accept new transactions based on queue capacities ([src/controller.cc:151-159]())
2. **Transaction Queuing**: Transactions are added to the appropriate queue (read queue, write buffer, or unified queue) ([src/controller.cc:161-195]())
3. **Transaction Scheduling**: The Controller selects transactions to process and converts them to commands ([src/controller.cc:197-227]())
4. **Command Issuing**: Commands are issued to the memory system, updating timing constraints and states ([src/controller.cc:229-266]())
5. **Transaction Completion**: Completed transactions are returned to the CPU ([src/controller.cc:45-63]())

Sources: [src/controller.cc:45-266]()

## Row Buffer Management Policies

The Controller implements two row buffer management policies:

| Policy | Description | Implementation |
|--------|-------------|----------------|
| Open Page | Keeps row buffers open after access to exploit spatial locality | Uses READ/WRITE commands |
| Close Page | Automatically closes row buffers after access | Uses READ_PRECHARGE/WRITE_PRECHARGE commands |

The policy is configured during initialization based on the `row_buf_policy` parameter in the configuration file:

```cpp
row_buf_policy_(config.row_buf_policy == "CLOSE_PAGE"
                    ? RowBufPolicy::CLOSE_PAGE
                    : RowBufPolicy::OPEN_PAGE)
```

Sources: [src/controller.h:20](), [src/controller.cc:24-27](), [src/controller.cc:268-278]()

## Write Queue Management

The Controller implements a threshold-based policy for scheduling writes:

1. Normal mode prioritizes reads over writes
2. Write draining mode is triggered when:
   - Write buffer is full
   - Write buffer has > 8 entries and command queue is empty

During write draining mode, writes are processed until the write_draining_ counter reaches zero.

Sources: [src/controller.cc:197-227]()

## Refresh Handling

Memory refresh is a critical operation that maintains data integrity. The Controller:

1. Updates the refresh counter on each clock cycle
2. Checks if refresh is waiting and issues refresh commands when necessary
3. Tracks refresh command statistics

Sources: [src/controller.cc:65-72](), [src/controller.cc:307-345]()

## Self-Refresh Mode

The Controller can put memory ranks into self-refresh mode to save power when they're idle:

1. Tracks idle cycles for each rank
2. Enters self-refresh mode when a rank has been idle for longer than the configured threshold
3. Exits self-refresh mode when new commands arrive for that rank

Sources: [src/controller.cc:95-142]()

## Statistics Collection

The Controller collects various performance statistics, including:

| Statistic | Description |
|-----------|-------------|
| num_reads_done/num_writes_done | Completed read/write transactions |
| read_latency/write_latency | Average latency for read/write operations |
| num_read_cmds/num_write_cmds | Number of read/write commands issued |
| num_act_cmds/num_pre_cmds | Number of activate/precharge commands issued |
| num_ref_cmds | Number of refresh commands issued |
| num_read_row_hits/num_write_row_hits | Number of row buffer hits for reads/writes |
| sref_cycles | Cycles spent in self-refresh mode |
| all_bank_idle_cycles | Cycles when all banks in a rank are idle |
| rank_active_cycles | Cycles when a rank has active banks |

Sources: [src/controller.cc:282-304](), [src/controller.cc:306-345]()

## Thermal Modeling Interface

When built with thermal modeling support, the Controller interfaces with a ThermalCalculator to:

1. Track power consumption of commands
2. Update background energy consumption
3. Provide data for thermal analysis

Sources: [src/controller.cc:234-236](), [src/controller.cc:285-290](), [src/controller.cc:297-302]()

## Key Configuration Parameters

The Controller's behavior is influenced by several configuration parameters:

| Parameter | Description | Impact |
|-----------|-------------|--------|
| unified_queue | Whether to use a unified queue for reads and writes | Queue structure |
| row_buf_policy | Row buffer management policy (OPEN_PAGE/CLOSE_PAGE) | Command generation |
| trans_queue_size | Size of transaction queues | Queue capacity |
| read_delay | Additional delay for read operations | Read latency |
| write_delay | Additional delay for write operations | Write latency |
| enable_self_refresh | Whether to enable self-refresh mode | Power management |
| sref_threshold | Idle cycles threshold for entering self-refresh | Power management |
| enable_hbm_dual_cmd | Whether to enable dual commands for HBM | Command issuing |

Sources: [src/controller.cc:14-35](), [src/controller.cc:112-142](), [src/controller.cc:83-93]()

## Controller Interface Methods

The Controller exposes several methods for interaction with other components:

| Method | Purpose |
|--------|---------|
| ClockTick() | Advances simulation by one cycle |
| WillAcceptTransaction() | Checks if a transaction can be accepted |
| AddTransaction() | Adds a new transaction to the queue |
| ReturnDoneTrans() | Returns completed transactions |
| QueueUsage() | Reports command queue usage |
| PrintEpochStats() | Outputs statistics for the current epoch |
| PrintFinalStats() | Outputs final simulation statistics |
| ResetStats() | Resets statistics counters |

Sources: [src/controller.h:30-38]()

---

# Page: Command Queue

# Command Queue

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/command_queue.cc](src/command_queue.cc)
- [src/command_queue.h](src/command_queue.h)

</details>



The Command Queue is a critical component in DRAMsim3's memory controller that manages the queuing and scheduling of memory commands. It determines which commands should be issued at each clock cycle based on timing constraints, scheduling policies, and command dependencies.

For information about the overall Controller architecture, see [Controller](#4), and for details about how the bank state is managed, see [Bank State](#4.3).

## Overview

The Command Queue acts as a buffer between the memory controller and the DRAM devices, storing pending memory commands until they can be issued. It implements the scheduling policy that determines the order in which commands are executed, significantly affecting system performance, power consumption, and latency.

```mermaid
graph TD
    subgraph "Memory Controller"
        Controller["Controller"] --> CommandQueue["Command Queue"]
        CommandQueue --> ChannelState["Channel State"]
        CommandQueue --> BankState["Bank State"]
    end
    
    Controller --> |"Adds commands to"| CommandQueue
    CommandQueue --> |"Issues commands based on"| ChannelState
    ChannelState --> |"Provides timing constraints"| CommandQueue
    CommandQueue --> |"Checks readiness"| BankState
    BankState --> |"Reports bank status"| CommandQueue
    
    Controller --> |"Gets commands to issue"| CommandQueue
    CommandQueue --> |"Returns ready commands"| Controller
```

Sources: [src/command_queue.h:17-58](), [src/command_queue.cc:5-34]()

## Queue Structure

The Command Queue can be configured with two different organizational structures:

1. **PER_BANK**: Creates separate command queues for each bank in each rank
2. **PER_RANK**: Creates separate command queues for each rank

The structure is determined by the `queue_structure` configuration parameter.

```mermaid
graph TD
    subgraph "PER_BANK Structure"
        direction LR
        QueueB["Command Queue"] --> R0B0["Rank0-Bank0 Queue"]
        QueueB --> R0B1["Rank0-Bank1 Queue"]
        QueueB --> RnBm["..."]
        QueueB --> R1B0["Rank1-Bank0 Queue"]
        QueueB --> R1B1["Rank1-Bank1 Queue"]
    end
    
    subgraph "PER_RANK Structure"
        direction LR
        QueueR["Command Queue"] --> R0["Rank0 Queue"]
        QueueR --> R1["Rank1 Queue"]
        QueueR --> Rn["..."]
    end
```

Sources: [src/command_queue.h:15](), [src/command_queue.cc:16-26]()

## Command Queue Implementation

### Queue Initialization

The Command Queue is initialized with a specific size and structure based on configuration parameters:

```cpp
queue_size_ = static_cast<size_t>(config_.cmd_queue_size)
```

The number of internal queues is determined by the queue structure:
- PER_BANK: `num_queues_ = config_.banks * config_.ranks`
- PER_RANK: `num_queues_ = config_.ranks`

Each queue is implemented as a `std::vector<Command>`.

Sources: [src/command_queue.cc:5-34]()

### Adding Commands

Commands are added to the appropriate queue based on the memory address they target:

```mermaid
flowchart TD
    Start["AddCommand(cmd)"] --> QueueFull{"Queue Full?"}
    QueueFull -- "Yes" --> Reject["Return false"]
    QueueFull -- "No" --> GetQ["Get appropriate queue\nbased on rank/bank/bankgroup"]
    GetQ --> AddToQ["Add command to queue"]
    AddToQ --> UpdateEmpty["Update rank_q_empty flag"]
    UpdateEmpty --> Return["Return true"]
```

The `AddCommand` method first checks if the target queue has space available, adds the command if space exists, and updates a flag indicating the rank queue is not empty.

Sources: [src/command_queue.cc:127-136]()

### Command Scheduling

The Command Queue uses a round-robin approach to select which queue to service next, rotating through all queues to ensure fairness:

```cpp
CMDQueue& CommandQueue::GetNextQueue() {
    queue_idx_++;
    if (queue_idx_ == num_queues_) {
        queue_idx_ = 0;
    }
    return queues_[queue_idx_];
}
```

Sources: [src/command_queue.cc:138-144]()

## Command Issuance

The `GetCommandToIssue` method is the core functionality of the Command Queue, determining which command should be issued in the current clock cycle:

```mermaid
flowchart TD
    Start["GetCommandToIssue()"] --> Loop["For each queue (round-robin)"]
    Loop --> RefCheck{"Is refresh in progress?"}
    RefCheck -- "Yes" --> CheckRefQ{"Is current queue\ninvolved in refresh?"}
    CheckRefQ -- "Yes" --> NextQ["Continue to next queue"]
    CheckRefQ -- "No" --> FindCmd["Find first ready command"]
    RefCheck -- "No" --> FindCmd
    FindCmd --> IsValid{"Valid command\nfound?"}
    IsValid -- "Yes" --> IssueCmd["Return command\n(Erase if read/write)"]
    IsValid -- "No" --> NextQ
    NextQ --> LoopEnd{"All queues\nchecked?"}
    LoopEnd -- "No" --> Loop
    LoopEnd -- "Yes" --> ReturnInvalid["Return invalid command"]
```

For each queue, the Command Queue checks:
1. If a refresh operation is in progress and if the current queue is involved
2. Which commands in the queue are ready to be issued (using `GetFirstReadyInQueue`)
3. If a ready command is found, it is returned to the controller

Sources: [src/command_queue.cc:36-54]()

### Getting Ready Commands

When checking which commands are ready in a queue, the Command Queue:

1. Consults the Channel State to verify timing constraints
2. Applies special arbitration for PRECHARGE commands
3. Enforces dependencies between READ and WRITE commands

```cpp
Command CommandQueue::GetFirstReadyInQueue(CMDQueue& queue) const {
    for (auto cmd_it = queue.begin(); cmd_it != queue.end(); cmd_it++) {
        Command cmd = channel_state_.GetReadyCommand(*cmd_it, clk_);
        if (!cmd.IsValid()) {
            continue;
        }
        if (cmd.cmd_type == CommandType::PRECHARGE) {
            if (!ArbitratePrecharge(cmd_it, queue)) {
                continue;
            }
        } else if (cmd.IsWrite()) {
            if (HasRWDependency(cmd_it, queue)) {
                continue;
            }
        }
        return cmd;
    }
    return Command();
}
```

Sources: [src/command_queue.cc:178-196]()

## Refresh Handling

The Command Queue implements special handling for refresh operations, which require coordination across multiple banks or an entire rank:

```mermaid
flowchart TD
    Start["FinishRefresh()"] --> InRefresh{"Is refresh\nin progress?"}
    InRefresh -- "No" --> GetIndices["Get queue indices\ninvolved in refresh"]
    InRefresh -- "Yes" --> Skip["Skip"]
    GetIndices --> SetFlag["Set is_in_ref_ flag"]
    Skip --> GetCmd["Get ready refresh command"]
    GetCmd --> IsRefresh{"Is command a\nrefresh (not precharge)?"}
    IsRefresh -- "Yes" --> ClearIndices["Clear ref_q_indices"]
    ClearIndices --> ClearFlag["Clear is_in_ref_ flag"]
    IsRefresh -- "No" --> ReturnCmd["Return command"]
    ClearFlag --> ReturnCmd
```

When a refresh operation is needed, the Command Queue:
1. Marks which queues are involved in the refresh
2. Sets a flag indicating a refresh is in progress
3. Gets the appropriate command (PRECHARGE or REFRESH) based on timing
4. Clears the refresh state when the REFRESH command is issued

Sources: [src/command_queue.cc:56-75](), [src/command_queue.cc:146-162]()

## Precharge Arbitration

The Command Queue implements a policy for deciding when to issue PRECHARGE commands, balancing row buffer hits against the need to access different rows:

```cpp
bool CommandQueue::ArbitratePrecharge(const CMDIterator& cmd_it,
                                    const CMDQueue& queue) const {
    // Check if there are earlier commands to the same bank
    // ...
    
    // Check if there are pending row hits
    bool pending_row_hits_exist = false;
    // ...
    
    // Check if row hit limit reached
    bool rowhit_limit_reached =
        channel_state_.RowHitCount(cmd.Rank(), cmd.Bankgroup(), cmd.Bank()) >=
        4;
        
    // Decide whether to precharge
    if (!pending_row_hits_exist || rowhit_limit_reached) {
        simple_stats_.Increment("num_ondemand_pres");
        return true;
    }
    return false;
}
```

The method:
1. Checks if earlier commands in the queue target the same bank
2. Checks if there are pending commands that would be row hits on the currently open row
3. Checks if the row hit limit has been reached (default: 4)
4. Decides to precharge if there are no pending row hits or the limit is reached

Sources: [src/command_queue.cc:77-110]()

## Command Dependencies

The Command Queue enforces ordering dependencies between READ and WRITE commands:

```cpp
bool CommandQueue::HasRWDependency(const CMDIterator& cmd_it,
                                 const CMDQueue& queue) const {
    // Check for Write-after-Read dependency to the same address
    for (auto it = queue.begin(); it != cmd_it; it++) {
        if (it->IsRead() && it->Row() == cmd_it->Row() &&
            it->Column() == cmd_it->Column() && it->Bank() == cmd_it->Bank() &&
            it->Bankgroup() == cmd_it->Bankgroup()) {
            return true;
        }
    }
    return false;
}
```

In particular, the `HasRWDependency` method checks for Write-after-Read (WAR) hazards, where a write would overwrite data before a pending read can access it.

Sources: [src/command_queue.cc:218-230]()

## Interface with Other Components

### Command Queue-Controller Interface

The Command Queue provides these key interfaces to the Controller:

| Method | Purpose |
|--------|---------|
| `AddCommand(Command)` | Add a new command to the appropriate queue |
| `GetCommandToIssue()` | Get the next command ready to be issued |
| `FinishRefresh()` | Handle refresh operations |
| `WillAcceptCommand(rank, bankgroup, bank)` | Check if a queue has space available |
| `ClockTick()` | Update the internal clock |

Sources: [src/command_queue.h:17-58]()

### Command Queue-Channel State Interface

The Command Queue relies on the Channel State to:

1. Determine if commands are ready to be issued based on timing constraints
2. Track open rows and row hit counts for precharge decisions
3. Manage pending refresh operations

Sources: [src/command_queue.cc:178-196](), [src/command_queue.cc:77-110]()

## Key Data Structures

The Command Queue maintains these internal data structures:

| Data Structure | Purpose |
|----------------|---------|
| `queues_` | Vector of command queues |
| `rank_q_empty` | Tracks which rank queues are empty |
| `ref_q_indices_` | Set of queue indices involved in a refresh operation |
| `is_in_ref_` | Flag indicating if a refresh is in progress |
| `queue_size_` | Maximum size of each command queue |
| `queue_idx_` | Index of the current queue (for round-robin) |
| `clk_` | Current clock cycle |

Sources: [src/command_queue.h:46-57]()

## Summary

The Command Queue is responsible for buffering, prioritizing, and scheduling DRAM commands. It implements the command scheduling policy, manages refresh operations, and ensures proper command ordering. The queue structure can be configured as per-bank or per-rank, allowing flexibility in system design. The scheduling algorithm uses a round-robin approach with special handling for precharge decisions and command dependencies.

---

# Page: Channel State

# Channel State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/channel_state.cc](src/channel_state.cc)
- [src/channel_state.h](src/channel_state.h)

</details>



The Channel State component in DRAMsim3 is responsible for tracking and managing the status of memory channels, ranks, and banks. It maintains state information for all memory banks in the system and enforces timing constraints between memory commands. This is a critical component that ensures the simulator adheres to DRAM timing specifications by properly tracking when commands can be issued to different parts of the memory hierarchy.

For information about individual bank state management, see [Bank State](#4.3). For command scheduling details, see [Command Queue](#4.1).

## Structure and Organization

The Channel State organizes memory banks in a hierarchical three-dimensional structure following the physical organization of modern DRAM systems:

```mermaid
graph TD
    subgraph "ChannelState"
        Channel["Channel"] --> Rank1["Rank 0"]
        Channel --> Rank2["Rank 1"]
        Channel --> RankN["Rank N-1"]
        
        Rank1 --> BG1_1["Bankgroup 0"]
        Rank1 --> BG1_2["Bankgroup 1"]
        Rank1 --> BG1_M["Bankgroup M-1"]
        
        BG1_1 --> Bank1_1_1["Bank 0"]
        BG1_1 --> Bank1_1_2["Bank 1"]
        BG1_1 --> Bank1_1_K["Bank K-1"]
        
        BG1_2 --> Bank1_2_1["Bank 0"]
        BG1_2 --> Bank1_2_2["Bank 1"]
        BG1_2 --> Bank1_2_K["Bank K-1"]
    end
    
    class Channel,Rank1,Rank2,RankN,BG1_1,BG1_2,BG1_M,Bank1_1_1,Bank1_1_2,Bank1_1_K,Bank1_2_1,Bank1_2_2,Bank1_2_K node;
```

Sources: [src/channel_state.h:45-46](), [src/channel_state.cc:11-21]()

## Internal Components

The `ChannelState` class manages several key data structures:

```mermaid
classDiagram
    class ChannelState {
        -bank_states_[rank][bankgroup][bank]
        -refresh_q_
        -rank_is_sref_
        -four_aw_
        -thirty_two_aw_
        +GetReadyCommand()
        +UpdateState()
        +UpdateTiming()
        +UpdateTimingAndStates()
        +ActivationWindowOk()
    }
    
    class BankState {
        -state_
        -open_row_
        -row_hit_count_
        -timing_
        +IsRowOpen()
        +OpenRow()
        +UpdateState()
        +UpdateTiming()
    }
    
    ChannelState o-- BankState : contains
```

Sources: [src/channel_state.h:12-82]()

The primary internal components include:

| Component | Type | Purpose |
|-----------|------|---------|
| `bank_states_` | 3D vector of `BankState` | Stores the state of each bank organized by rank, bankgroup, and bank |
| `refresh_q_` | Vector of `Command` | Queue of pending refresh commands |
| `rank_is_sref_` | Vector of booleans | Tracks whether each rank is in self-refresh mode |
| `four_aw_` | 2D vector of timestamps | Tracks Four Activation Window timing constraints |
| `thirty_two_aw_` | 2D vector of timestamps | Tracks 32 Activation Window timing constraints (for GDDR) |

Sources: [src/channel_state.h:44-49]()

## Initialization

The Channel State is initialized with configuration parameters that define the memory structure and timing constraints:

```mermaid
sequenceDiagram
    participant Controller
    participant ChannelState
    participant Config
    participant Timing
    
    Controller->>ChannelState: Create(config, timing)
    ChannelState->>Config: Read memory structure (ranks, bankgroups, banks)
    ChannelState->>Timing: Get timing parameters
    ChannelState->>ChannelState: Initialize bank_states_ 3D structure
    ChannelState->>ChannelState: Initialize tracking vectors
```

Sources: [src/channel_state.cc:4-22]()

During initialization, the Channel State:
1. Creates a three-dimensional structure of `BankState` objects based on the configuration
2. Initializes tracking vectors for self-refresh status, activation windows, and other state information

## Command Ready Logic

The Channel State determines whether commands can be issued based on timing constraints and the current state of banks:

```mermaid
flowchart TD
    Start["GetReadyCommand()"] --> CheckRankCmd["Is it a rank-level command?"]
    
    CheckRankCmd -->|"Yes"| CheckAllBanks["Check all banks in rank"]
    CheckRankCmd -->|"No"| CheckOneBank["Check specific bank"]
    
    CheckAllBanks --> AllReady{"Are all banks ready?"}
    AllReady -->|"Yes"| ReturnCmd1["Return command"]
    AllReady -->|"No"| ReturnInvalid1["Return invalid command"]
    
    CheckOneBank --> BankReady{"Is bank ready?"}
    BankReady -->|"No"| ReturnInvalid2["Return invalid command"]
    BankReady -->|"Yes"| IsActivate{"Is it ACTIVATE?"}
    
    IsActivate -->|"No"| ReturnCmd2["Return command"]
    IsActivate -->|"Yes"| CheckActWindow["Check activation window"]
    
    CheckActWindow --> ActOk{"Activation window OK?"}
    ActOk -->|"Yes"| ReturnCmd3["Return command"]
    ActOk -->|"No"| ReturnInvalid3["Return invalid command"]
```

Sources: [src/channel_state.cc:76-115]()

## State and Timing Updates

After a command is issued, the Channel State updates both the state of banks and the timing constraints for future commands:

```mermaid
flowchart TD
    Start["UpdateTimingAndStates()"] --> UpdateState["UpdateState()"]
    UpdateState --> UpdateTiming["UpdateTiming()"]
    
    UpdateState --> IsRankCmd{"Is it a rank-level command?"}
    IsRankCmd -->|"Yes"| UpdateAllBanks["Update all banks in rank"]
    IsRankCmd -->|"No"| UpdateOneBank["Update specific bank"]
    
    UpdateAllBanks --> IsRefresh1{"Is it a refresh command?"}
    IsRefresh1 -->|"Yes"| ClearRefreshQ1["Clear from refresh queue"]
    
    UpdateOneBank --> IsRefresh2{"Is it a refresh command?"}
    IsRefresh2 -->|"Yes"| ClearRefreshQ2["Clear from refresh queue"]
    
    UpdateTiming --> CommandSwitch{"Command type?"}
    CommandSwitch --> UpdateSameBank["Update same bank timing"]
    CommandSwitch --> UpdateSameBG["Update same bankgroup timing"]
    CommandSwitch --> UpdateOtherBG["Update other bankgroups timing"]
    CommandSwitch --> UpdateOtherRanks["Update other ranks timing"]
```

Sources: [src/channel_state.cc:117-269]()

## Timing Constraint Management

The Channel State enforces various timing constraints at different levels of the memory hierarchy:

| Timing Level | Description | Update Method |
|--------------|-------------|---------------|
| Same Bank | Timing constraints for the bank receiving the command | `UpdateSameBankTiming()` |
| Same Bankgroup | Timing for other banks in the same bankgroup | `UpdateOtherBanksSameBankgroupTiming()` |
| Same Rank | Timing for banks in other bankgroups of the same rank | `UpdateOtherBankgroupsSameRankTiming()` |
| Other Ranks | Timing for banks in other ranks | `UpdateOtherRanksTiming()` |
| Rank-level | Timing for entire rank (for rank-level commands) | `UpdateSameRankTiming()` |

Sources: [src/channel_state.cc:140-263](), [src/channel_state.h:53-81]()

## Activation Window Management

The Channel State implements activation window tracking to enforce DRAM specifications that limit the number of row activations within a time window:

```mermaid
flowchart TD
    Start["ActivationWindowOk()"] --> CheckFAW["Check Four Activation Window (tFAW)"]
    CheckFAW -->|"Not OK"| ReturnFalse1["Return false"]
    CheckFAW -->|"OK"| IsGDDR{"Is it GDDR memory?"}
    
    IsGDDR -->|"No"| ReturnTrue["Return true"]
    IsGDDR -->|"Yes"| Check32AW["Check 32 Activation Window (t32AW)"]
    
    Check32AW -->|"OK"| ReturnTrue2["Return true"]
    Check32AW -->|"Not OK"| ReturnFalse2["Return false"]
    
    UpdateAct["UpdateActivationTimes()"] --> UpdateFAW["Update tFAW tracking"]
    UpdateFAW --> IsGDDR2{"Is it GDDR memory?"}
    IsGDDR2 -->|"Yes"| Update32AW["Update t32AW tracking"]
```

Sources: [src/channel_state.cc:270-314]()

The activation window tracking:
1. Maintains lists of timestamps for recent activations (`four_aw_` and `thirty_two_aw_`)
2. Enforces the Four Activation Window (tFAW) which limits 4 activations in a time window
3. For GDDR memory, also enforces the 32 Activation Window (t32AW)

## Refresh Management

The Channel State manages refresh operations by:

1. Tracking pending refresh commands in `refresh_q_`
2. Allowing rank-level or bank-level refresh commands
3. Providing methods to check if a refresh is waiting to be processed

```mermaid
flowchart TD
    Start["Refresh Management"] --> RankRefresh["RankNeedRefresh()"]
    Start --> BankRefresh["BankNeedRefresh()"]
    
    RankRefresh -->|"need=true"| AddRankRefresh["Add rank refresh to queue"]
    RankRefresh -->|"need=false"| RemoveRankRefresh["Remove rank refresh from queue"]
    
    BankRefresh -->|"need=true"| AddBankRefresh["Add bank refresh to queue"]
    BankRefresh -->|"need=false"| RemoveBankRefresh["Remove bank refresh from queue"]
    
    Check["IsRefreshWaiting()"] --> ReturnQueueStatus["Return !refresh_q_.empty()"]
    GetCmd["PendingRefCommand()"] --> ReturnCommand["Return refresh_q_.front()"]
```

Sources: [src/channel_state.cc:44-74](), [src/channel_state.h:26-30]()

## Integration with Controller

The Channel State is closely integrated with the Controller component, providing critical information for command scheduling decisions:

```mermaid
sequenceDiagram
    participant Controller
    participant ChannelState
    participant CommandQueue
    participant BankState
    
    Controller->>ChannelState: GetReadyCommand(cmd, clk)
    ChannelState->>BankState: GetReadyCommand(cmd, clk)
    BankState-->>ChannelState: Ready command or invalid
    ChannelState->>ChannelState: Check activation window if needed
    ChannelState-->>Controller: Return valid or invalid command
    
    Controller->>CommandQueue: ScheduleCommand()
    CommandQueue->>Controller: Command to issue
    
    Controller->>ChannelState: UpdateTimingAndStates(cmd, clk)
    ChannelState->>ChannelState: UpdateState(cmd)
    ChannelState->>ChannelState: UpdateTiming(cmd, clk)
```

Sources: [src/channel_state.h:15-18](), [src/channel_state.cc:76-269]()

## Key Methods

The Channel State provides several key methods:

| Method | Description |
|--------|-------------|
| `GetReadyCommand()` | Determines if a command is ready to be issued based on timing and state |
| `UpdateState()` | Updates bank state information when a command is issued |
| `UpdateTiming()` | Updates timing constraints when a command is issued |
| `UpdateTimingAndStates()` | Combines the above two methods for convenience |
| `ActivationWindowOk()` | Checks if activation window constraints allow a new activation |
| `IsRowOpen()` | Checks if a row is open in a specific bank |
| `IsAllBankIdleInRank()` | Checks if all banks in a rank are idle |
| `IsRefreshWaiting()` | Checks if there are pending refresh commands |

Sources: [src/channel_state.h:14-36]()

## Summary

The Channel State component serves as the central repository of timing and state information in DRAMsim3's memory controller implementation. It enforces DRAM timing constraints, tracks bank states, and manages refresh operations, ensuring that the DRAM simulator accurately models the complex timing requirements of modern memory systems. Its hierarchical organization mirrors the physical structure of DRAM (ranks, bankgroups, and banks), allowing it to efficiently manage state and timing at multiple levels of the memory hierarchy.

---

# Page: Bank State

# Bank State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bankstate.cc](src/bankstate.cc)
- [src/bankstate.h](src/bankstate.h)

</details>



## Purpose and Scope

The Bank State component in DRAMsim3 models the state machine governing individual DRAM banks. It tracks the current state of each bank, manages row activations, and enforces timing constraints for various DRAM commands. This component plays a critical role in the memory controller subsystem by determining which commands can be issued to a bank at any given time.

This document focuses specifically on the bank-level state management. For information about channel-level state management, see [Channel State](#4.2). For information about how commands are queued and scheduled, see [Command Queue](#4.1).

Sources: [src/bankstate.h:9-39](), [src/bankstate.cc:5-19]()

## Bank State Machine

The Bank State component models each DRAM bank as a state machine with three primary states:

```mermaid
stateDiagram-v2
    direction LR
    CLOSED --> OPEN: "ACTIVATE"
    OPEN --> CLOSED: "PRECHARGE/READ_PRECHARGE/WRITE_PRECHARGE"
    CLOSED --> SREF: "SREF_ENTER"
    SREF --> CLOSED: "SREF_EXIT"
    
    note right of OPEN: "Row is open, can perform READ/WRITE operations"
    note right of CLOSED: "No row is open, needs ACTIVATE before access"
    note right of SREF: "Self-refresh mode for power saving"
```

Sources: [src/bankstate.h:13](), [src/bankstate.cc:96-165]()

### State Descriptions

- **OPEN**: A row in the bank is currently activated (open) and can be accessed for read/write operations.
- **CLOSED**: No row is currently open in the bank. An ACTIVATE command is required before performing any read or write operations.
- **SREF**: Self-refresh mode, a power-saving state for the DRAM.

The enum in the code also includes `PD` (power-down) and `SIZE` (used as a boundary marker), but the current implementation primarily uses the three states above.

Sources: [src/bankstate.h:13](), [src/bankstate.cc:97-163]()

## Key Data Members

```mermaid
classDiagram
    class BankState {
        -State state_
        -vector<uint64_t> cmd_timing_
        -int open_row_
        -int row_hit_count_
        +GetReadyCommand()
        +UpdateState()
        +UpdateTiming()
        +IsRowOpen()
        +OpenRow()
        +RowHitCount()
    }
    
    class State {
        <<enumeration>>
        OPEN
        CLOSED
        SREF
        PD
        SIZE
    }
    
    BankState -- State
```

Sources: [src/bankstate.h:9-39]()

The `BankState` class maintains several important data members:

| Data Member | Type | Purpose |
|-------------|------|---------|
| `state_` | `State` enum | Tracks the current state of the bank (OPEN, CLOSED, SREF) |
| `cmd_timing_` | `vector<uint64_t>` | Records the earliest clock cycle when each command type can be executed |
| `open_row_` | `int` | Stores the row ID of the currently open row (when state is OPEN) |
| `row_hit_count_` | `int` | Tracks consecutive accesses to the same open row |

Sources: [src/bankstate.h:29-38](), [src/bankstate.cc:5-19]()

## Command Processing Workflow

```mermaid
flowchart TD
    subgraph "Command Queue"
        CommandQueue["CommandQueue::GetCommandToIssue()"]
    end
    
    subgraph "Bank State"
        GetReadyCommand["BankState::GetReadyCommand()"]
        UpdateState["BankState::UpdateState()"]
        UpdateTiming["BankState::UpdateTiming()"]
    end
    
    CommandQueue --> GetReadyCommand
    GetReadyCommand --> |"Returns appropriate command"| CommandQueue
    CommandQueue --> |"After command is issued"| UpdateState
    CommandQueue --> |"After command is issued"| UpdateTiming
    
    subgraph "Command Selection Process"
        CheckState["Check current bank state"]
        CheckRequested["Check requested command type"]
        CheckRowMatch["If OPEN, check row match"]
        DetermineCommand["Determine required command"]
        CheckTiming["Check if timing constraints satisfied"]
        ReturnCommand["Return command or empty command"]
    end
    
    GetReadyCommand --> CheckState
    CheckState --> CheckRequested
    CheckRequested --> CheckRowMatch
    CheckRowMatch --> DetermineCommand
    DetermineCommand --> CheckTiming
    CheckTiming --> ReturnCommand
```

Sources: [src/bankstate.cc:22-94](), [src/bankstate.cc:96-165](), [src/bankstate.cc:167-171]()

### Command Selection Logic

The core of the Bank State component is the `GetReadyCommand` method, which determines what command should be issued next based on:

1. Current bank state (OPEN, CLOSED, SREF)
2. The requested command type
3. Current timing constraints

The logic can be summarized as follows:

- If bank is **CLOSED**:
  - For READ/WRITE commands: Return ACTIVATE
  - For REFRESH commands: Return REFRESH
  - For SREF_ENTER: Return SREF_ENTER

- If bank is **OPEN**:
  - For READ/WRITE commands:
    - If row matches open row: Return the requested command
    - If row doesn't match: Return PRECHARGE
  - For REFRESH commands: Return PRECHARGE (need to close row first)

- If bank is in **SREF**:
  - For any access command: Return SREF_EXIT

Sources: [src/bankstate.cc:22-94]()

### State Transitions

When a command is executed, the bank's state is updated through the `UpdateState` method according to these rules:

- In **OPEN** state:
  - READ/WRITE: Increment row hit count
  - READ_PRECHARGE/WRITE_PRECHARGE/PRECHARGE: Transition to CLOSED
  
- In **CLOSED** state:
  - ACTIVATE: Transition to OPEN, record open row
  - REFRESH: Remain in CLOSED
  - SREF_ENTER: Transition to SREF
  
- In **SREF** state:
  - SREF_EXIT: Transition to CLOSED

Sources: [src/bankstate.cc:96-165]()

### Timing Constraints

The `UpdateTiming` method ensures all DRAM timing constraints are respected. After a command is issued, it updates the earliest time when specific commands can be executed next for this bank.

```cpp
void BankState::UpdateTiming(CommandType cmd_type, uint64_t time) {
    cmd_timing_[static_cast<int>(cmd_type)] =
        std::max(cmd_timing_[static_cast<int>(cmd_type)], time);
    return;
}
```

The timing constraints are initialized in the constructor and updated based on the DRAM protocol specifications.

Sources: [src/bankstate.cc:167-171](), [src/bankstate.cc:5-19]()

## Integration with Command Queue

```mermaid
sequenceDiagram
    participant CmdQ as "CommandQueue"
    participant BankSt as "BankState"
    participant ChannelSt as "ChannelState"
    
    CmdQ->>+BankSt: GetReadyCommand(cmd, current_clk)
    Note right of BankSt: Determines next command based on bank state
    BankSt-->>-CmdQ: Returns ready command
    
    CmdQ->>ChannelSt: IsCommandLegal(chosen_cmd)
    Note right of ChannelSt: Checks channel-level constraints
    
    alt Command is issued
        CmdQ->>BankSt: UpdateState(issued_cmd)
        Note right of BankSt: Updates bank state machine
        
        CmdQ->>BankSt: UpdateTiming(cmd_type, new_time)
        Note right of BankSt: Updates command timing constraints
    end
```

Sources: [src/bankstate.cc:22-94](), [src/bankstate.cc:96-165](), [src/bankstate.cc:167-171]()

## Key Methods

### GetReadyCommand

This method determines what command can be executed next based on the current bank state and timing constraints.

```cpp
Command BankState::GetReadyCommand(const Command& cmd, uint64_t clk) const {
    CommandType required_type = CommandType::SIZE;
    // Determine required command type based on bank state and requested command
    // [Logic to determine required_type]
    
    // Check if timing constraints allow the command
    if (required_type != CommandType::SIZE) {
        if (clk >= cmd_timing_[static_cast<int>(required_type)]) {
            return Command(required_type, cmd.addr, cmd.hex_addr);
        }
    }
    return Command(); // Return empty command if not ready
}
```

Sources: [src/bankstate.cc:22-94]()

### UpdateState

Updates the bank state after a command is executed.

```cpp
void BankState::UpdateState(const Command& cmd) {
    switch (state_) {
        case State::OPEN:
            // Handle transitions from OPEN state
        case State::CLOSED:
            // Handle transitions from CLOSED state
        case State::SREF:
            // Handle transitions from SREF state
        default:
            // Error handling
    }
    return;
}
```

Sources: [src/bankstate.cc:96-165]()

### UpdateTiming

Updates the timing constraints for future commands.

```cpp
void BankState::UpdateTiming(CommandType cmd_type, uint64_t time) {
    cmd_timing_[static_cast<int>(cmd_type)] =
        std::max(cmd_timing_[static_cast<int>(cmd_type)], time);
    return;
}
```

Sources: [src/bankstate.cc:167-171]()

## Performance Considerations

The `row_hit_count_` member tracks consecutive accesses to the same row, which serves as a performance metric. Row hits are typically more efficient than row misses, as they avoid the overhead of closing one row and opening another. The controller and command queue can use this information to optimize command scheduling for better performance.

Sources: [src/bankstate.h:38](), [src/bankstate.cc:102]()

---

# Page: Refresh Mechanism

# Refresh Mechanism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/refresh.cc](src/refresh.cc)
- [src/refresh.h](src/refresh.h)

</details>



## Purpose and Overview

This document details the Refresh Mechanism implemented in DRAMsim3. DRAM memory requires periodic refresh operations to maintain data integrity, as the capacitor-based memory cells naturally lose their charge over time. The Refresh component in DRAMsim3 is responsible for scheduling these refresh operations according to various policies.

For information about how the Controller works with the Refresh component, see [Controller](#4).
For details on Channel State tracking, see [Channel State](#4.2).

## Refresh Component Architecture

The Refresh component in DRAMsim3 is responsible for tracking refresh timing and initiating refresh operations according to the configured policy. It coordinates with the ChannelState component to manage the refresh state of ranks and banks.

```mermaid
classDiagram
    class Refresh {
        -uint64_t clk_
        -int refresh_interval_
        -Config& config_
        -ChannelState& channel_state_
        -RefreshPolicy refresh_policy_
        -int next_rank_
        -int next_bg_
        -int next_bank_
        +ClockTick()
        -InsertRefresh()
        -IterateNext()
    }
    
    class ChannelState {
        +RankNeedRefresh(int rank, bool need_refresh)
        +BankNeedRefresh(int rank, int bg, int bank, bool need_refresh)
        +IsRankSelfRefreshing(int rank)
    }
    
    class Config {
        +int tREFI
        +int tREFIb
        +int ranks
        +int bankgroups
        +int banks_per_group
        +RefreshPolicy refresh_policy
    }
    
    Refresh -- ChannelState : "updates refresh state"
    Refresh -- Config : "reads configuration"
```

Sources: [src/refresh.h:11-28](), [src/refresh.cc:4-19]()

## Refresh Policies

DRAMsim3 implements several refresh policies to model different approaches to DRAM refresh:

| Policy | Description | Interval Calculation | Implementation | 
|--------|------------|---------------------|----------------|
| RANK_LEVEL_SIMULTANEOUS | All ranks are refreshed simultaneously at fixed intervals | `tREFI` | Signals all ranks to refresh at the same time |
| RANK_LEVEL_STAGGERED | Ranks are refreshed one at a time, staggered | `tREFI / ranks` | Cycles through ranks, refreshing one per interval |
| BANK_LEVEL_STAGGERED | Individual banks are refreshed in a staggered manner | `tREFIb` | Cycles through banks in all bank groups and ranks |

The policy determines both the refresh interval and the pattern of refresh operations. This allows DRAMsim3 to model different refresh schemes used in various DRAM technologies.

Sources: [src/refresh.cc:12-18](), [src/refresh.cc:30-60]()

## Refresh Control Flow

The following diagram illustrates the refresh operation workflow:

```mermaid
sequenceDiagram
    participant C as "Controller"
    participant R as "Refresh"
    participant CS as "ChannelState"
    
    Note over R: Initialize with refresh_interval based on policy
    C->>R: ClockTick()
    
    alt Time to refresh (clk_ % refresh_interval_ == 0)
        R->>R: InsertRefresh()
        
        alt RANK_LEVEL_SIMULTANEOUS
            R->>CS: RankNeedRefresh(rank, true) for each rank
        else RANK_LEVEL_STAGGERED
            R->>CS: RankNeedRefresh(next_rank_, true)
            R->>R: IterateNext() to update next_rank_
        else BANK_LEVEL_STAGGERED
            R->>CS: BankNeedRefresh(next_rank_, next_bg_, next_bank_, true)
            R->>R: IterateNext() to update next targets
        end
    end
    
    R->>R: Increment clk_
```

Sources: [src/refresh.cc:21-27](), [src/refresh.cc:29-60]()

## Implementation Details

### Refresh Initialization

The Refresh component is initialized with a reference to the system configuration and channel state. The refresh interval is calculated based on the configured refresh policy:

```mermaid
flowchart TD
    Start["Refresh Constructor"] --> Policy{"What is the policy?"}
    Policy -- "RANK_LEVEL_SIMULTANEOUS" --> RI1["refresh_interval_ = tREFI"]
    Policy -- "BANK_LEVEL_STAGGERED" --> RI2["refresh_interval_ = tREFIb"]
    Policy -- "RANK_LEVEL_STAGGERED" --> RI3["refresh_interval_ = tREFI / ranks"]
    RI1 --> Init["Initialize counters\nnext_rank_ = 0\nnext_bg_ = 0\nnext_bank_ = 0"]
    RI2 --> Init
    RI3 --> Init
    Init --> End["Constructor Complete"]
```

Sources: [src/refresh.cc:4-19]()

### Refresh Cycle

On each clock tick, the Refresh component checks if it's time to issue a refresh operation:

1. When `clk_ % refresh_interval_ == 0`, it initiates a refresh operation
2. The `InsertRefresh()` method signals to the ChannelState that a refresh is needed
3. The specific ranks or banks to refresh depend on the refresh policy
4. For staggered policies, the `IterateNext()` method updates the next target

Sources: [src/refresh.cc:21-27](), [src/refresh.cc:29-60]()

### Iteration Mechanism

For staggered refresh policies, DRAMsim3 implements an iteration mechanism to cycle through the different targets:

```mermaid
flowchart TD
    Start["IterateNext()"] --> Policy{"What is the policy?"}
    
    Policy -- "RANK_LEVEL_STAGGERED" --> Rank["next_rank_ = (next_rank_ + 1) % ranks"]
    Rank --> End["Return"]
    
    Policy -- "BANK_LEVEL_STAGGERED" --> BG["next_bg_ = (next_bg_ + 1) % bankgroups"]
    BG --> BGCheck{"next_bg_ == 0?"}
    BGCheck -- "No" --> End
    BGCheck -- "Yes" --> Bank["next_bank_ = (next_bank_ + 1) % banks_per_group"]
    Bank --> BankCheck{"next_bank_ == 0?"}
    BankCheck -- "No" --> End
    BankCheck -- "Yes" --> NextRank["next_rank_ = (next_rank_ + 1) % ranks"]
    NextRank --> End
```

The iteration sequence for bank-level staggered refresh follows a specific pattern as per JEDEC standards, cycling through bank groups first, then banks within groups, and finally ranks.

Sources: [src/refresh.cc:62-82]()

## Integration with Controller and Channel State

The Refresh component works closely with the Controller and ChannelState components:

1. The Controller calls `Refresh::ClockTick()` on each cycle
2. When a refresh is needed, the Refresh component signals this to ChannelState using:
   - `RankNeedRefresh(rank, true)` for rank-level refresh
   - `BankNeedRefresh(rank, bg, bank, true)` for bank-level refresh
3. The ChannelState tracks which ranks/banks need refresh
4. The Controller then issues the appropriate refresh commands based on this state

This separation of responsibilities allows for flexible modeling of different refresh schemes while maintaining the timing constraints and operational details specific to each memory technology.

Sources: [src/refresh.cc:29-60]()

## Refresh Parameters

The timing parameters relevant to refresh operations are configured in the system configuration:

| Parameter | Description |
|-----------|-------------|
| tREFI | Refresh interval (time between refresh commands) |
| tREFIb | Bank-level refresh interval |
| tRFC | Refresh cycle time (time to complete a refresh operation) |

For more details on timing parameters, see [Timing Parameters](#3.2).

Sources: [src/refresh.cc:12-18]()

---

# Page: Memory Technologies

# Memory Technologies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3_1Gb_x8_1333.ini](configs/DDR3_1Gb_x8_1333.ini)
- [configs/DDR4_8Gb_x8_2400.ini](configs/DDR4_8Gb_x8_2400.ini)
- [configs/GDDR5X_8Gb_x32.ini](configs/GDDR5X_8Gb_x32.ini)
- [configs/GDDR5_8Gb_x32.ini](configs/GDDR5_8Gb_x32.ini)
- [configs/lpddr_2Gb_x16.ini](configs/lpddr_2Gb_x16.ini)
- [scripts/final_PowerTemperature_map.py](scripts/final_PowerTemperature_map.py)
- [src/dram_system.cc](src/dram_system.cc)
- [src/dram_system.h](src/dram_system.h)
- [src/hmc.cc](src/hmc.cc)
- [src/hmc.h](src/hmc.h)

</details>



This document provides an overview of the different memory technologies supported by DRAMsim3, detailing their architectures, implementation, and key characteristics. DRAMsim3 supports multiple memory types to enable comprehensive simulation across various memory technologies. For information about specific implementations of memory controllers and command queues, see [Controller](#4) and [Command Queue](#4.1).

## Memory Technology Overview

DRAMsim3 implements several memory technologies through a consistent architecture that extends from a base memory system class. Each memory technology has unique characteristics and is implemented as a separate system with its appropriate timings, organization, and protocol behavior.

```mermaid
classDiagram
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +WillAcceptTransaction()
        +AddTransaction()
        +PrintStats()
        +ResetStats()
    }
    
    class JedecDRAMSystem {
        -Controller[] ctrls_
        +ClockTick()
        +WillAcceptTransaction()
        +AddTransaction()
    }
    
    class HMCMemorySystem {
        -Controller[] ctrls_
        -link_req_queues_
        -link_resp_queues_
        -quad_req_queues_
        -quad_resp_queues_
        +ClockTick()
        +WillAcceptTransaction()
        +AddTransaction()
    }
    
    class IdealDRAMSystem {
        -Transaction[] infinite_buffer_q_
        +ClockTick()
        +WillAcceptTransaction()
        +AddTransaction()
    }
    
    BaseDRAMSystem <|-- JedecDRAMSystem
    BaseDRAMSystem <|-- HMCMemorySystem
    BaseDRAMSystem <|-- IdealDRAMSystem
```

Sources: [src/dram_system.h:18-92](), [src/dram_system.cc:9-206]()

## JEDEC DRAM Systems

JEDEC DRAM systems encompass the traditional memory technologies specified by JEDEC standards, including DDR3, DDR4, LPDDR, GDDR5, and GDDR5X. These technologies follow a common architectural pattern but differ in timing parameters, organization, and performance characteristics.

### Common Architecture

All JEDEC DRAM technologies in DRAMsim3 share a similar hierarchical organization:

```mermaid
graph TD
    Channel["Channel"]
    Rank["Rank"]
    BankGroup["Bank Group"]
    Bank["Bank"]
    Row["Row"]
    Column["Column"]
    
    Channel --> Rank
    Rank --> BankGroup
    BankGroup --> Bank
    Bank --> Row
    Bank --> Column
    
    classDef component fill:#ddd,stroke:#333,stroke-width:1px;
    class Channel,Rank,BankGroup,Bank,Row,Column component;
```

The `JedecDRAMSystem` class in DRAMsim3 implements the common interface for all JEDEC DRAM technologies, with specific configuration parameters loaded from INI files.

Sources: [src/dram_system.h:61-70](), [src/dram_system.cc:96-170]()

### Supported JEDEC Technologies

#### DDR3
Double Data Rate 3 SDRAM is supported with configurations for various densities and speeds. DDR3 features include:
- 8 banks per device
- No bank groups
- Typical speeds from 800 MHz to 2133 MHz

#### DDR4
Double Data Rate 4 SDRAM offers higher speeds and lower power consumption than DDR3, with features including:
- Bank groups (typically 4 groups of 4 banks each)
- Higher maximum density
- Speeds from 1600 MHz to 3200 MHz
- Enhanced power efficiency

#### LPDDR
Low Power DDR SDRAM is optimized for mobile and embedded applications with:
- Reduced power consumption
- Simplified interface with fewer signals
- Optimized for battery-powered devices

#### GDDR5/GDDR5X
Graphics DDR SDRAM is designed for high-bandwidth applications like graphics processing:
- Higher bandwidth than standard DDR
- Multi-bank architecture optimized for parallel access
- GDDR5X doubles the prefetch size of GDDR5 from 8n to 16n

### Configuration Example

Each memory technology is configured through an INI file that specifies its parameters. Below is a sample of the DDR4 configuration parameters:

```
[dram_structure]
protocol = DDR4
bankgroups = 4
banks_per_group = 4
rows = 65536
columns = 1024
device_width = 8
BL = 8

[timing]
tCK = 0.83
AL = 0
CL = 17
CWL = 12
tRCD = 17
...
```

Sources: [configs/DDR3_1Gb_x8_1333.ini:1-69](), [configs/DDR4_8Gb_x8_2400.ini:1-77](), [configs/GDDR5_8Gb_x32.ini:1-68](), [configs/GDDR5X_8Gb_x32.ini:1-76](), [configs/lpddr_2Gb_x16.ini:1-57]()

## Hybrid Memory Cube (HMC)

The Hybrid Memory Cube (HMC) is a 3D-stacked memory technology that represents a significant departure from traditional DRAM architectures. HMC combines high-speed logic process technology with a stack of DRAM dies connected by through-silicon vias (TSVs).

### HMC Architecture

```mermaid
graph TD
    CPU["CPU/Host"]
    Links["High-Speed Serial Links"]
    Logic["Logic Layer"]
    DRAM1["DRAM Layer 1"]
    DRAM2["DRAM Layer 2"]
    DRAM3["DRAM Layer 3"]
    DRAM4["DRAM Layer 4"]
    
    CPU <--> Links
    Links <--> Logic
    Logic <--> DRAM1
    DRAM1 <--> DRAM2
    DRAM2 <--> DRAM3
    DRAM3 <--> DRAM4
    
    subgraph "Logic Layer Details"
        Quads["Quadrants (4)"]
        Vaults["Vaults (16-32)"]
        Xbar["Crossbar"]
    end
    
    Logic --- Quads
    Quads --- Vaults
    Quads --- Xbar
    
    classDef component fill:#ddd,stroke:#333,stroke-width:1px;
    class CPU,Links,Logic,DRAM1,DRAM2,DRAM3,DRAM4,Quads,Vaults,Xbar component;
```

### HMC Implementation in DRAMsim3

The HMC implementation in DRAMsim3 models:

1. **Multiple Clock Domains**: 
   - High-speed link clock
   - Logic die clock
   - DRAM die clock

2. **HMC Organization**:
   - Links (external connections to host/other HMCs)
   - Quadrants (internal organization of the logic layer)
   - Vaults (vertical channels through the DRAM dies)

3. **Packet-Based Protocol**:
   - Request packets with various types and sizes
   - Response packets
   - Flow control mechanisms

The `HMCMemorySystem` class handles all these aspects, with additional support from `HMCRequest` and `HMCResponse` classes for packet management.

### HMC Request Types

HMC supports a rich set of operations beyond simple reads and writes:

```mermaid
classDiagram
    class HMCReqType {
        <<enumeration>>
        RD0, RD16, RD32, RD48, RD64, RD80, RD96, RD112, RD128, RD256
        WR0, WR16, WR32, WR48, WR64, WR80, WR96, WR112, WR128, WR256
        P_WR16, P_WR32, P_WR48, P_WR64, P_WR80, P_WR96, P_WR112, P_WR128, P_WR256
        ADD8, ADD16, P_2ADD8, P_ADD16, ADDS8R, ADDS16R
        INC8, P_INC8, XOR16, OR16, NOR16, AND16, NAND16
        CASGT8, CASGT16, CASLT8, CASLT16, CASEQ8, CASZERO16
        EQ8, EQ16, BWR, P_BWR, BWR8R, SWAP16
    }
```

These operations include:
- Standard reads and writes with various sizes (16-256 bytes)
- Posted writes (fire-and-forget operations)
- Atomic operations (add, increment, compare-and-swap)
- Bitwise operations (XOR, OR, AND, etc.)

Sources: [src/hmc.h:10-159](), [src/hmc.cc:5-637]()

## STT-MRAM Configuration

Spin-Transfer Torque Magnetic RAM (STT-MRAM) is a non-volatile memory technology that DRAMsim3 can simulate. STT-MRAM offers:

- Non-volatility (data retention without power)
- Near-DRAM read performance
- Higher write latency than DRAM
- Higher endurance than Flash memory

DRAMsim3 simulates STT-MRAM by using the JEDEC DRAM interface but with modified timing parameters to reflect STT-MRAM characteristics. This approach allows DRAMsim3 to model emerging memory technologies by adapting existing interfaces with appropriate timing adjustments.

## Ideal Memory System

The `IdealDRAMSystem` provides a simplified memory model with configurable latency and infinite bandwidth. This is useful for:

1. Establishing an upper bound for application performance
2. Isolating memory effects from CPU performance
3. Studying the impact of memory latency in isolation from other factors

The implementation is straightforward:

```mermaid
sequenceDiagram
    participant App as Application
    participant Ideal as IdealDRAMSystem
    participant Buffer as infinite_buffer_q_
    
    App->>Ideal: AddTransaction(addr, is_write)
    Ideal->>Buffer: Store transaction with timestamp
    
    loop Each ClockTick
        Ideal->>Buffer: Check for completed transactions
        Buffer-->>Ideal: Return completed transactions
        Ideal->>App: Callback for completed transactions
    end
```

The `IdealDRAMSystem` stores transactions in a queue with their arrival timestamp and returns them after a fixed latency specified in the configuration.

Sources: [src/dram_system.h:72-91](), [src/dram_system.cc:172-205]()

## Memory Technology Comparison

| Feature | DDR3 | DDR4 | LPDDR | GDDR5/5X | HMC | STT-MRAM |
|---------|------|------|-------|----------|-----|----------|
| **Primary Use** | General purpose | General purpose | Mobile | Graphics | High performance | Emerging NVM |
| **Bank Structure** | 8 banks | 16 banks (4 groups) | 4-8 banks | 16 banks (4 groups) | 16-32 vaults | Similar to DRAM |
| **Interface** | 1 channel | 1 channel | 1 channel | 1 channel | Multiple links | DRAM-like |
| **Bandwidth** | Medium | High | Low-Medium | Very High | Extreme | Medium |
| **Latency** | Medium | Medium | Medium | Medium-High | Low | Read: Medium <br> Write: High |
| **Power Efficiency** | Medium | High | Very High | Low | High | Very High |
| **Complexity** | Low | Medium | Low | High | Very High | Medium |

## Configuration and Usage

To use different memory technologies in DRAMsim3, you must:

1. Select an appropriate configuration file from the `configs/` directory
2. Initialize the correct memory system class
3. Set any additional parameters required for your simulation

Example initialization code:

```cpp
// For JEDEC DRAM (DDR3, DDR4, etc.)
Config config("configs/DDR4_8Gb_x8_2400.ini", ".");
auto memory_system = new JedecDRAMSystem(config, output_dir, read_callback, write_callback);

// For HMC
Config config("configs/HMC.ini", ".");
auto memory_system = new HMCMemorySystem(config, output_dir, read_callback, write_callback);

// For Ideal memory system
Config config("configs/ideal.ini", ".");
auto memory_system = new IdealDRAMSystem(config, output_dir, read_callback, write_callback);
```

The appropriate memory system is automatically selected by the top-level `MemorySystem` class based on the configuration parameters.

Sources: [src/dram_system.h:18-92](), [src/dram_system.cc:9-206]()

---

# Page: JEDEC DRAM Systems

# JEDEC DRAM Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/DDR3_1Gb_x8_1333.ini](configs/DDR3_1Gb_x8_1333.ini)
- [configs/DDR4_8Gb_x8_2400.ini](configs/DDR4_8Gb_x8_2400.ini)
- [configs/GDDR5X_8Gb_x32.ini](configs/GDDR5X_8Gb_x32.ini)
- [configs/GDDR5_8Gb_x32.ini](configs/GDDR5_8Gb_x32.ini)
- [configs/lpddr_2Gb_x16.ini](configs/lpddr_2Gb_x16.ini)
- [scripts/final_PowerTemperature_map.py](scripts/final_PowerTemperature_map.py)
- [src/dram_system.cc](src/dram_system.cc)
- [src/dram_system.h](src/dram_system.h)

</details>



This page documents the implementation of standard JEDEC DRAM protocols in DRAMsim3. It covers the `JedecDRAMSystem` class, its functionality, and supported DRAM types such as DDR3, DDR4, LPDDR, and GDDR5/5X. For information about other memory systems like Hybrid Memory Cube (HMC), see [HMC Memory System](#5.2), or for the simplified Ideal memory system, see [Ideal Memory System](#5.4).

## Overview

The `JedecDRAMSystem` class implements JEDEC-compliant DRAM protocols in DRAMsim3. It inherits from the `BaseDRAMSystem` abstract class and serves as a cycle-accurate implementation of standard DRAM technologies following JEDEC specifications.

Sources: [src/dram_system.h:61-70](), [src/dram_system.cc:96-120]()

## Class Hierarchy

```mermaid
classDiagram
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +WillAcceptTransaction()
        +AddTransaction()
        +PrintStats()
        +ResetStats()
    }
    
    class JedecDRAMSystem {
        -vector<Controller*> ctrls_
        +JedecDRAMSystem(Config&, string, function, function)
        +~JedecDRAMSystem()
        +WillAcceptTransaction(uint64_t, bool)
        +AddTransaction(uint64_t, bool)
        +ClockTick()
    }
    
    class HMCMemorySystem {
        -Controller[] ctrls_
        -link_req_queues_
        -link_resp_queues_
        -quad_req_queues_
        -quad_resp_queues_
    }
    
    class IdealDRAMSystem {
        -int latency_
        -vector<Transaction> infinite_buffer_q_
    }
    
    BaseDRAMSystem <|-- JedecDRAMSystem
    BaseDRAMSystem <|-- HMCMemorySystem
    BaseDRAMSystem <|-- IdealDRAMSystem
```

Sources: [src/dram_system.h:19-92]()

## JEDEC DRAM System Architecture

The `JedecDRAMSystem` implements standard DRAM protocols defined by the JEDEC Solid State Technology Association, which sets industry standards for memory technologies. The implementation in DRAMsim3 supports various JEDEC memory types through configuration files.

```mermaid
graph TD
    subgraph "JedecDRAMSystem"
        JDS["JedecDRAMSystem"] --> CC["Channel Configuration"]
        JDS --> CT["Controller Array"]
        
        CT --> C0["Controller[0]"]
        CT --> C1["Controller[1]"]
        CT --> CN["..."]
        
        C0 --> CQ0["Command Queue"]
        C0 --> CS0["Channel State"]
        C0 --> RF0["Refresh"]
        
        C1 --> CQ1["Command Queue"]
        C1 --> CS1["Channel State"]
        C1 --> RF1["Refresh"]
    end
    
    subgraph "External Components"
        MS["MemorySystem"]
        CFG["Config"]
        TMG["Timing"]
    end
    
    MS --> JDS
    CFG --> JDS
    TMG --> JDS
```

Sources: [src/dram_system.h:61-70](), [src/dram_system.cc:96-120]()

## Implementation Details

The `JedecDRAMSystem` class implements the core functionality required for JEDEC DRAM simulation:

1. **Constructor**: Initializes a JEDEC DRAM system with the given configuration, validating that it's not using an HMC configuration, and creates controllers for each channel.

2. **Transaction Management**:
   - `WillAcceptTransaction`: Checks if a transaction at a given address will be accepted.
   - `AddTransaction`: Adds a transaction to the appropriate channel controller.

3. **Clock Handling**:
   - `ClockTick`: Advances the simulation by one clock cycle, checking for completed transactions and callbacks.

### Key Functions

| Function | Purpose |
|----------|---------|
| WillAcceptTransaction | Determines if the system will accept a memory transaction at a specified address |
| AddTransaction | Adds a memory transaction (read or write) to the appropriate channel |
| ClockTick | Advances the simulation by one cycle, processes completed transactions and handles callbacks |

Sources: [src/dram_system.cc:122-170]()

### Memory Transaction Flow

```mermaid
sequenceDiagram
    participant APP as "Application"
    participant JDS as "JedecDRAMSystem"
    participant CTRL as "Controller"
    participant CQ as "CommandQueue"
    participant BS as "BankState"
    
    APP->>JDS: AddTransaction(addr, is_write)
    JDS->>JDS: GetChannel(addr)
    JDS->>CTRL: WillAcceptTransaction(addr, is_write)
    CTRL-->>JDS: ok (boolean)
    
    alt Transaction Accepted
        JDS->>JDS: Create Transaction
        JDS->>CTRL: AddTransaction(trans)
        
        loop For Each Clock Tick
            APP->>JDS: ClockTick()
            JDS->>CTRL: ReturnDoneTrans(clk_)
            
            alt Transaction Completed
                CTRL-->>JDS: (addr, type)
                JDS->>APP: Callback(addr)
            end
            
            JDS->>CTRL: ClockTick()
            CTRL->>CQ: GetCommandToIssue()
            CQ->>BS: GetReadyCommand()
            BS-->>CQ: Command
            CQ-->>CTRL: Command
        end
    end
```

Sources: [src/dram_system.cc:122-170]()

## Supported JEDEC DRAM Types

DRAMsim3 supports multiple JEDEC DRAM types, each with specific timing parameters and architectural characteristics:

| DRAM Type | Key Features | Configuration File |
|-----------|--------------|-------------------|
| DDR3      | 8 banks, 1.5ns tCK, BL=8 | DDR3_1Gb_x8_1333.ini |
| DDR4      | 4 bank groups, 4 banks per group, 0.83ns tCK | DDR4_8Gb_x8_2400.ini |
| LPDDR     | 4 banks, lower power, 4.8ns tCK | lpddr_2Gb_x16.ini |
| GDDR5     | 4 bank groups, 4 banks per group, 0.667ns tCK | GDDR5_8Gb_x32.ini |
| GDDR5X    | 4 bank groups, 4 banks per group, BL=16 | GDDR5X_8Gb_x32.ini |

Sources: [configs/DDR3_1Gb_x8_1333.ini](), [configs/DDR4_8Gb_x8_2400.ini](), [configs/lpddr_2Gb_x16.ini](), [configs/GDDR5_8Gb_x32.ini](), [configs/GDDR5X_8Gb_x32.ini]()

## DRAM Structure Configuration

Each JEDEC DRAM type is configured through an INI file specifying its structure, timing parameters, power characteristics, and system configuration. A typical DRAM structure configuration includes:

```
[dram_structure]
protocol = DDR4
bankgroups = 4
banks_per_group = 4
rows = 65536
columns = 1024
device_width = 8
BL = 8
```

Sources: [configs/DDR4_8Gb_x8_2400.ini:1-8]()

### Timing Parameters

Timing parameters define the operational constraints of the DRAM system:

```
[timing]
tCK = 0.83        # Clock period in ns
AL = 0            # Additive Latency
CL = 17           # CAS Latency
tRCD = 17         # RAS to CAS delay
tRP = 17          # Row Precharge time
tRAS = 39         # Row Active time
tRFC = 420        # Refresh cycle time
```

Sources: [configs/DDR4_8Gb_x8_2400.ini:10-38]()

### System Configuration

System-level parameters define how the DRAM is organized and accessed:

```
[system]
channel_size = 16384      # Size in MB
channels = 1
bus_width = 64
address_mapping = rochrababgco
queue_structure = PER_BANK
refresh_policy = RANK_LEVEL_STAGGERED
row_buf_policy = OPEN_PAGE
```

Sources: [configs/DDR4_8Gb_x8_2400.ini:53-62]()

## JEDEC DRAM Operation

The JEDEC DRAM system operation follows a specific sequence of steps for processing memory transactions:

```mermaid
graph TD
    START["Start"] --> INIT["Initialize Controllers"]
    INIT --> WAIT["Wait for Transactions"]
    WAIT --> ADDR["Determine Channel from Address"]
    ADDR --> CHECK["Check if Controller Will Accept Transaction"]
    
    CHECK --> |"Yes"| CREATE["Create Transaction"]
    CHECK --> |"No"| WAIT
    
    CREATE --> QUEUE["Add to Controller Queue"]
    QUEUE --> TICK["Clock Tick"]
    
    TICK --> DONE["Check for Completed Transactions"]
    DONE --> |"Transaction Completed"| CB["Execute Callback"]
    DONE --> |"No Completed Transactions"| ISSUE["Issue Commands"]
    
    CB --> ISSUE
    ISSUE --> STAT["Update Statistics"]
    STAT --> EPOCH["Check for Epoch Boundary"]
    
    EPOCH --> |"Epoch Complete"| PRINT["Print Epoch Stats"]
    EPOCH --> |"Not Complete"| NEXT["Next Clock Cycle"]
    
    PRINT --> NEXT
    NEXT --> TICK
```

Sources: [src/dram_system.cc:147-170]()

## Relationship to Other Components

The `JedecDRAMSystem` interacts with several other components in the DRAMsim3 architecture:

```mermaid
classDiagram
    class MemorySystem {
        -BaseDRAMSystem* dram_system_
        +ClockTick()
        +AddTransaction()
    }
    
    class JedecDRAMSystem {
        -vector<Controller*> ctrls_
        +ClockTick()
        +AddTransaction()
    }
    
    class Controller {
        -CommandQueue* cmd_queue_
        -ChannelState* channel_state_
        -RefreshManager* refresh_
        +AddTransaction()
        +ReturnDoneTrans()
    }
    
    class Transaction {
        +uint64_t addr
        +bool is_write
        +uint64_t added_cycle
        +uint64_t complete_cycle
    }
    
    class Command {
        -CommandType cmd_type
        -Address addr
        +IsRefresh()
        +IsRead()
        +IsWrite()
    }
    
    class Config {
        +LoadFromFile()
        +AddressMapping()
    }
    
    MemorySystem *-- JedecDRAMSystem
    JedecDRAMSystem *-- Controller
    Controller *-- Transaction
    Controller *-- Command
    JedecDRAMSystem *-- Config
```

Sources: [src/dram_system.h:19-70]()

## Statistics Collection

The JEDEC DRAM system collects various statistics throughout the simulation:

1. **Per-Channel Statistics**: Each controller collects statistics for its channel.
2. **Epoch-Based Reporting**: Statistics are reported at regular intervals (epochs).
3. **JSON Output**: Statistics are output in JSON format for easy parsing and analysis.

Statistics collection is managed through the `PrintEpochStats()` and `PrintStats()` methods, which are inherited from `BaseDRAMSystem`.

Sources: [src/dram_system.cc:36-80]()

---

# Page: HMC Memory System

# HMC Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/hmc.cc](src/hmc.cc)
- [src/hmc.h](src/hmc.h)

</details>



This document provides a technical overview of the Hybrid Memory Cube (HMC) memory system implementation in DRAMsim3. It covers the architecture, components, and operation of the HMC memory model within the simulator. For information about standard JEDEC DRAM implementations, see [JEDEC DRAM Systems](#5.1), and for information about the ideal memory model, see [Ideal Memory System](#5.4).

## 1. HMC Technology Overview

The Hybrid Memory Cube is a 3D-stacked memory technology that integrates vertical stacks of DRAM dies with a logic layer at the base. Unlike traditional DRAM systems, HMC features a unique architecture with:

- Multiple high-speed serial links connecting to the host
- Memory organized into "vaults" (equivalent to channels)
- Vaults grouped into quadrants for routing purposes
- Hardware-level atomic operations
- Separate clock domains for logic and DRAM layers

The DRAMsim3 HMC implementation models these distinctive characteristics to provide accurate performance simulation.

Sources: [src/hmc.h:11-104](), [src/hmc.cc:3-241]()

## 2. System Architecture

The HMC Memory System in DRAMsim3 is implemented by the `HMCMemorySystem` class, which inherits from `BaseDRAMSystem`. The implementation reuses the same `Controller` components used by standard DRAM systems but arranges them in an HMC-specific topology.

```mermaid
graph TD
    subgraph "Host/CPU"
        CPU["Host System"]
    end
    
    subgraph "HMCMemorySystem"
        Links["Links Interface"]
        XBar["Crossbar Network"]
        Quads["Quadrants (4)"]
        Vaults["Vaults/Controllers"]
        
        CPU -->|"Transactions"| Links
        Links -->|"HMCRequest"| XBar
        XBar -->|"HMCRequest"| Quads
        Quads -->|"HMCRequest"| Vaults
        Vaults -->|"HMCResponse"| Quads
        Quads -->|"HMCResponse"| XBar
        XBar -->|"HMCResponse"| Links
        Links -->|"Callbacks"| CPU
    end
```

Sources: [src/hmc.h:105-158](), [src/hmc.cc:243-297]()

### 2.1. Clock Domains

HMC has multiple clock domains:

1. **Link Clock** - Highest frequency, handles serialized link communication
2. **Logic Clock** - Handles crossbar and routing logic on the logic layer
3. **DRAM Clock** - Lowest frequency, handles memory operations in the DRAM dies

The simulation accounts for these different clock domains by tracking separate clock cycles and coordinating operations between domains.

```mermaid
sequenceDiagram
    participant Host
    participant Logic as "Logic Layer"
    participant DRAM as "DRAM Dies"
    
    Note over Logic,DRAM: Multiple Logic cycles per DRAM cycle
    
    Host->>Logic: Request
    activate Logic
    Note right of Logic: Process in logic layer
    Logic->>DRAM: Memory Command
    activate DRAM
    Note right of DRAM: Process in DRAM
    DRAM-->>Logic: Result
    deactivate DRAM
    Logic-->>Host: Response
    deactivate Logic
```

Sources: [src/hmc.cc:305-319](), [src/hmc.cc:569-587]()

## 3. Key Components

### 3.1. HMC Requests and Responses

HMC uses specialized request and response types that differ from standard DRAM transactions:

```mermaid
classDiagram
    class HMCRequest {
        +HMCReqType type
        +uint64_t mem_operand
        +int link
        +int quad
        +int vault
        +int flits
        +bool is_write
        +uint64_t exit_time
    }
    
    class HMCResponse {
        +uint64_t resp_id
        +HMCRespType type
        +int link
        +int quad
        +int flits
        +uint64_t exit_time
    }
    
    class HMCReqType {
        <<enumeration>>
        RD0, RD16, RD32, RD48, RD64...
        WR0, WR16, WR32, WR48...
        P_WR16, P_WR32...
        ADD8, ADD16...
        Atomic operations...
    }
    
    class HMCRespType {
        <<enumeration>>
        NONE
        RD_RS
        WR_RS
        ERR
    }
    
    HMCRequest --> HMCReqType: has
    HMCResponse --> HMCRespType: has
```

HMC request types include:
- **Read operations** (RD0, RD16, etc.) - Different sizes from 0 to 256 bytes
- **Write operations** (WR0, WR16, etc.) - Different sizes from 0 to 256 bytes
- **Posted writes** (P_WR16, etc.) - Writes that don't require a response
- **Atomic operations** - Hardware-level atomic memory operations (ADD, XOR, etc.)

Each request/response occupies a specific number of "flits" (flow control units) on the links, modeled by the `flits` field.

Sources: [src/hmc.h:12-78](), [src/hmc.cc:5-241]()

### 3.2. Memory Organization

The HMC model organizes memory into a hierarchical structure:

| Component | Description |
|-----------|-------------|
| Links     | High-speed serial connections to host (up to 4) |
| Quadrants | Groups of vaults (4 quadrants per device) |
| Vaults    | Individual memory channels (8 per quadrant, up to 32 total) |

Each link connects to all quadrants through a crossbar network, and each quadrant connects to its vaults.

Sources: [src/hmc.h:123-157](), [src/hmc.cc:277-289]()

## 4. Request/Response Flow

The HMC system processes requests and responses through a multi-stage flow:

### 4.1. Request Path

1. CPU submits a transaction to the HMC system
2. Transaction is converted to an HMC request with appropriate type and flit count
3. Request is inserted into a link queue (with round-robin link selection)
4. Request traverses the crossbar to the destination quadrant
5. Request arrives at the appropriate vault (controller)
6. Controller processes the request as a regular DRAM transaction

```mermaid
graph LR
    subgraph "CPU"
        Trans["Transaction"]
    end
    
    subgraph "HMCMemorySystem"
        Convert["AddTransaction()"]
        Link["link_req_queues_"]
        XBar["Crossbar"]
        Quad["quad_req_queues_"]
        Vault["Controller"]
    end
    
    Trans -->|"hex_addr, is_write"| Convert
    Convert -->|"HMCRequest"| Link
    Link -->|"flits traversal"| XBar
    XBar -->|"routing"| Quad
    Quad -->|"Transaction"| Vault
```

Sources: [src/hmc.cc:343-442](), [src/hmc.cc:444-492]()

### 4.2. Response Path

1. Controller completes a transaction and triggers a callback
2. Callback creates an HMC response
3. Response is queued in the appropriate quadrant
4. Response traverses the crossbar to the originating link
5. Response is sent back to the CPU via callback

```mermaid
graph RL
    subgraph "CPU"
        Callback["Completion Callback"]
    end
    
    subgraph "HMCMemorySystem"
        Vault["Controller"]
        QResp["quad_resp_queues_"]
        XBar["Crossbar"]
        LResp["link_resp_queues_"]
        Send["read/write_callback_"]
    end
    
    Vault -->|"VaultCallback()"| QResp
    QResp -->|"flits traversal"| XBar
    XBar -->|"routing"| LResp
    LResp -->|"HMCResponse"| Send
    Send -->|"addr"| Callback
```

Sources: [src/hmc.cc:494-542](), [src/hmc.cc:621-635]()

## 5. Clock and Timing Management

The HMC system operates with multiple clock domains that must be synchronized:

1. **Logic clock** (`logic_clk_`) - High-frequency clock for the logic layer
2. **DRAM clock** (`clk_`) - Standard DRAM clock for memory operations

The `ClockTick()` method coordinates these clock domains:

```mermaid
graph TB
    Start["ClockTick()"] --> Check{"logic_ps_ == dram_ps_?"}
    Check -->|"Yes"| Both["Process both domains"]
    Check -->|"No"| DRAM["Process DRAM domain"]
    Both --> UpdateLogic["Increment logic clock"]
    Both --> DrainReq["Drain Requests"]
    Both --> DrainResp["Drain Responses"]
    DRAM --> DRAMTick["DRAM ClockTick()"]
    DRAMTick --> Catchup["Catch up logic clock cycles"]
    UpdateLogic --> UpdatePS["Update picosecond counters"]
    DrainReq --> UpdatePS
    DrainResp --> UpdatePS
    Catchup --> UpdatePS
```

The system calculates the appropriate ratio between logic and DRAM clocks based on the link width and speed defined in the configuration.

Sources: [src/hmc.cc:305-319](), [src/hmc.cc:569-587]()

## 6. Arbitration and Flow Control

HMC implements arbitration mechanisms to handle contention:

1. **Age-based arbitration** - Tracks how long requests/responses have been waiting
2. **Round-robin starting** - Ensures fair selection when multiple sources compete
3. **Flit-based flow control** - Tracks how many flits are in transit through each component

The `BuildAgeQueue()` method constructs a priority queue based on the age of pending transactions to determine which should be serviced first.

Sources: [src/hmc.cc:589-613](), [src/hmc.cc:444-492](), [src/hmc.cc:494-542]()

## 7. Configuration Options

The HMC memory system uses the following specific configuration parameters:

| Parameter | Description |
|-----------|-------------|
| `num_links` | Number of serial links between host and HMC (1-4) |
| `link_width` | Width of each link in bits |
| `link_speed` | Speed of each link in MHz |
| `xbar_queue_depth` | Depth of crossbar queues |
| `channels` | Number of vaults in the system |
| `block_size` | Size of data block for transfers |

These parameters are specified in the configuration file and loaded via the standard configuration system.

Sources: [src/hmc.cc:243-297](), [src/hmc.cc:343-368]()

## 8. Integration with DRAMsim3

The HMC memory system integrates with the rest of DRAMsim3 through:

1. Inheriting from `BaseDRAMSystem`
2. Implementing the required interface methods (`ClockTick()`, `AddTransaction()`, etc.)
3. Reusing the `Controller` class for vault implementation
4. Using callbacks to communicate with the host system

This allows the HMC model to be used interchangeably with other memory system models in DRAMsim3.

Sources: [src/hmc.h:105-121](), [src/hmc.cc:243-267]()

## 9. Usage Example

To use the HMC memory system in DRAMsim3, you need to:

1. Create a configuration file with HMC-specific parameters
2. Initialize the memory system with this configuration
3. Add transactions to the system
4. Clock the system to simulate execution

The HMC system automatically handles the internal routing, arbitration, and timing of operations based on the HMC protocol.

Sources: [src/hmc.cc:343-395](), [src/hmc.cc:569-587]()

---

# Page: STT-MRAM Configuration

# STT-MRAM Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [configs/ST-1.2x.ini](configs/ST-1.2x.ini)
- [configs/ST-1.5x.ini](configs/ST-1.5x.ini)
- [configs/ST-2.0x.ini](configs/ST-2.0x.ini)
- [src/configuration.cc](src/configuration.cc)
- [src/configuration.h](src/configuration.h)

</details>



## Overview

This document describes how DRAMsim3 supports Spin-Transfer Torque Magnetoresistive RAM (STT-MRAM) simulation through configuration files. STT-MRAM is a non-volatile memory technology that combines the persistence of flash storage with speeds approaching DRAM. Unlike DRAM, STT-MRAM does not require periodic refresh operations to maintain data, which is reflected in the timing parameters provided in the DRAMsim3 configuration files.

For information about other memory technologies supported by DRAMsim3, see [Memory Technologies](#5) and [JEDEC DRAM Systems](#5.1). For HMC-specific implementations, see [HMC Memory System](#5.2).

## STT-MRAM Implementation Approach

DRAMsim3 simulates STT-MRAM by leveraging the existing DDR3 protocol implementation with modified timing parameters that reflect STT-MRAM's unique characteristics. This approach allows for accurate cycle-level simulation without requiring an entirely new protocol implementation.

```mermaid
flowchart TD
    subgraph "DRAMsim3 Architecture"
        Config["Config Object"] --> Timing["Timing Parameters"]
        Config --> Structure["DRAM Structure Parameters"]
        Config --> System["System Parameters"]
        
        Timing --> Controller["Memory Controller"]
        Structure --> MemSys["Memory System"]
        System --> AddressMapping["Address Mapping"]
        
        Controller --> CmdQueue["Command Queue"]
        Controller --> ChannelState["Channel State"]
    end
    
    subgraph "STT-MRAM Configuration"
        STConfig["STT-MRAM INI Files"] --> STTiming["Modified Timing Parameters:
        - Increased tRCDRD/WR
        - Increased tRP
        - Increased tRAS
        - Minimal tRFC
        - Customized tRRD, tWTR, etc."]
        
        STConfig --> STStructure["Memory Structure:
        - Uses DDR3 Protocol
        - Standard Bank Organization
        - Standard Device Width"]
    end
    
    STConfig --> Config
```

Sources: [configs/ST-1.2x.ini:15-22](), [configs/ST-1.5x.ini:15-22](), [configs/ST-2.0x.ini:15-22](), [src/configuration.cc:90-105]()

## Scaling Factors and Configuration Options

DRAMsim3 provides three different configuration profiles for STT-MRAM, each representing a different level of timing parameter deviation from standard DRAM. These profiles are based on research from the Barcelona Supercomputing Center, which established realistic timing parameters for STT-MRAM simulation.

| Profile | Description | Key Parameters |
|---------|-------------|----------------|
| ST-1.2x | 1.2x timing deviation | tRCDRD/WR=14, tRP=14, tRAS=20 |
| ST-1.5x | 1.5x timing deviation | tRCDRD/WR=17, tRP=17, tRAS=23 |
| ST-2.0x | 2.0x timing deviation | tRCDRD/WR=22, tRP=22, tRAS=28, tWR=48 |

All profiles share certain characteristics specific to STT-MRAM:
- tRFC = 1 (minimal refresh requirements)
- tREFI = 6240
- Using DDR3 protocol as a foundation

Sources: [configs/ST-1.2x.ini:24-48](), [configs/ST-1.5x.ini:24-49](), [configs/ST-2.0x.ini:24-49]()

## Configuration Parameters in Detail

The diagram below illustrates the key timing parameters that differentiate STT-MRAM from standard DRAM in DRAMsim3 simulations:

```mermaid
graph LR
    subgraph "Memory Access Timeline"
        direction LR
        ACT["ACTIVATE Command"] --> tRCD["tRCD - Row to Column Delay"]
        tRCD --> RD["READ Command"]
        RD --> tCL["tCL - CAS Latency"]
        tCL --> DATA["Data Available"]
        
        ACT --> tRAS["tRAS - Minimum Row Active Time"]
        tRAS --> PRE["PRECHARGE Command"]
        PRE --> tRP["tRP - Row Precharge Time"]
        tRP --> ACT2["Next ACTIVATE"]
    end
    
    subgraph "STT-MRAM Specific"
        direction TB
        tRCD_STT["tRCDRD/WR - Increased (1.2-2.0x)"]
        tRP_STT["tRP - Increased (1.2-2.0x)"]
        tRAS_STT["tRAS - Increased (1.2-2.0x)"]
        tWR_STT["tWR - Write Recovery (up to 4x)"]
        tRFC_STT["tRFC - Minimal (=1)"]
    end
    
    tRCD_STT -.-> tRCD
    tRP_STT -.-> tRP
    tRAS_STT -.-> tRAS
```

Sources: [configs/ST-1.2x.ini:29-35](), [configs/ST-1.5x.ini:29-36](), [configs/ST-2.0x.ini:29-41](), [src/configuration.cc:303-323]()

### Important Timing Parameters

1. **Row Access Parameters**:
   - `tRCDRD/WR`: The time between row activation and when read/write commands can be issued
   - `tRP`: The time required to precharge a row before another can be activated
   - `tRAS`: The minimum time a row must remain active

2. **Refresh Parameters**:
   - `tRFC`: The time required to refresh a row - extremely low for STT-MRAM (set to 1)
   - `tREFI`: The refresh interval - although STT-MRAM has minimal refresh requirements, this parameter is still included in the simulation

3. **Other Timing Parameters**:
   - `tWR`: Write recovery time - generally higher for STT-MRAM, especially in the 2.0x profile (48 vs 12)
   - `tFAW`: Four activation window - increased proportionally with the scaling factor
   - `tRRD_S/L`: Row-to-row activation delay (short/long) - scaled according to profile

Sources: [configs/ST-1.2x.ini:29-48](), [configs/ST-1.5x.ini:29-49](), [configs/ST-2.0x.ini:29-49]()

## Configuration Loading Process

When using STT-MRAM in DRAMsim3, the configuration files are loaded through the `Config` class, which parses the INI files and initializes the memory system accordingly:

```mermaid
sequenceDiagram
    participant App as Application
    participant MemSys as MemorySystem
    participant Config as Config
    participant Reader as INIReader
    participant DRAM as DRAMSystem
    
    App->>MemSys: Create(config_file, output_dir)
    MemSys->>Config: new Config(config_file, output_dir)
    Config->>Reader: new INIReader(config_file)
    Reader-->>Config: Return parsed config
    Config->>Config: InitSystemParams()
    Config->>Config: InitDRAMParams()
    Config->>Config: CalculateSize()
    Config->>Config: SetAddressMapping()
    Config->>Config: InitTimingParams()
    Config->>Config: InitPowerParams()
    Config->>Config: InitOtherParams()
    Config-->>MemSys: Return initialized config
    MemSys->>DRAM: Create DRAMSystem with config
    DRAM-->>MemSys: Return initialized DRAMSystem
    MemSys-->>App: Return initialized MemorySystem
```

Sources: [src/configuration.cc:11-31](), [src/configuration.cc:87-152](), [src/configuration.cc:295-345]()

## Power Estimation Limitations

It's important to note that while DRAMsim3 supports cycle-accurate timing simulation of STT-MRAM, the current implementation does not accurately model the power characteristics of STT-MRAM. The configuration files explicitly mention that the power parameters (IDD0, IDD1, etc.) do not correspond to STT-MRAM and should not be used for current/energy estimations.

```
Note: The current power parameters in the STT-MRAM configuration files are
DRAM-based placeholders and should not be used for energy calculations.
```

Sources: [configs/ST-1.2x.ini:50-66](), [configs/ST-1.5x.ini:51-67](), [configs/ST-2.0x.ini:51-67]()

## Usage Example

To use STT-MRAM in a DRAMsim3 simulation, specify one of the STT-MRAM configuration files when initializing the memory system. For example:

```cpp
// Initialize with STT-MRAM 1.5x timing deviation profile
MemorySystem memory_system("configs/ST-1.5x.ini", "results");

// The rest of the simulation proceeds as normal
```

The memory system will automatically configure itself according to the STT-MRAM parameters specified in the chosen configuration file. The simulation will then accurately model the timing behavior of STT-MRAM memory, including its unique characteristics such as minimal refresh requirements and adjusted row activation and precharge times.

## Research Background

The STT-MRAM configurations in DRAMsim3 are based on research conducted at the Barcelona Supercomputing Center (BSC) by Kazi Asifuzzaman, Rommel Sanchez Verdejo, and Petar Radojkovic. Their work established realistic timing parameters for STT-MRAM simulation by analyzing the physical characteristics of STT-MRAM cells and their impact on memory operations.

Sources: [configs/ST-1.2x.ini:1-11](), [configs/ST-1.5x.ini:1-11](), [configs/ST-2.0x.ini:1-11]()

---

# Page: Ideal Memory System

# Ideal Memory System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dram_system.cc](src/dram_system.cc)
- [src/dram_system.h](src/dram_system.h)

</details>



## Purpose and Overview

The Ideal Memory System in DRAMsim3 provides a simplified memory model with infinite bandwidth and configurable fixed latency. It serves as a baseline implementation to establish what an optimal memory system could achieve for a given workload, helping researchers understand the performance ceiling for their applications.

Unlike the more realistic JEDEC DRAM model (see [JEDEC DRAM Systems](#5.1)) or the HMC model (see [HMC Memory System](#5.2)), the Ideal Memory System does not model timing constraints, bank conflicts, or queuing delays that are present in physical memory systems. Instead, it focuses on providing a theoretical maximum performance reference point.

Sources: [src/dram_system.h:72-75]()

## Class Structure

The `IdealDRAMSystem` class inherits from the abstract `BaseDRAMSystem` class, implementing the required interface while providing its simplified behavior:

```mermaid
classDiagram
    class BaseDRAMSystem {
        <<abstract>>
        +RegisterCallbacks()
        +PrintEpochStats()
        +PrintStats()
        +ResetStats()
        +WillAcceptTransaction()* : bool
        +AddTransaction()* : bool
        +ClockTick()*
        +GetChannel() : int
    }

    class JedecDRAMSystem {
        +WillAcceptTransaction() : bool
        +AddTransaction() : bool
        +ClockTick()
        -controllers : vector<Controller*>
    }

    class IdealDRAMSystem {
        +WillAcceptTransaction() : bool
        +AddTransaction() : bool
        +ClockTick()
        -latency : int
        -infinite_buffer_q : vector<Transaction>
    }

    class HMCMemorySystem {
        +WillAcceptTransaction() : bool
        +AddTransaction() : bool
        +ClockTick()
    }

    BaseDRAMSystem <|-- JedecDRAMSystem
    BaseDRAMSystem <|-- IdealDRAMSystem
    BaseDRAMSystem <|-- HMCMemorySystem
```

Sources: [src/dram_system.h:19-91]()

## Key Components

### Configuration

The `IdealDRAMSystem` is configured through a single parameter:

- `ideal_memory_latency`: An integer that specifies the number of clock cycles a transaction takes to complete

This value is passed to the constructor and stored in the `latency_` member variable, which determines how long each transaction will take to process.

Sources: [src/dram_system.h:89](), [src/dram_system.cc:172-176]()

### Transaction Queue

The ideal memory system maintains a single, unlimited-capacity queue of memory transactions:

- `infinite_buffer_q_`: A vector of `Transaction` objects

Unlike real DRAM systems that have constraints on how many requests can be in flight, this queue can accept an unlimited number of transactions, reflecting the system's infinite bandwidth assumption.

Sources: [src/dram_system.h:90]()

## Operation

### Transaction Flow

The following diagram illustrates how transactions flow through the Ideal Memory System:

```mermaid
sequenceDiagram
    participant Client as "Client Application"
    participant IMS as "IdealDRAMSystem"
    participant Queue as "infinite_buffer_q_"
    
    Client->>IMS: WillAcceptTransaction(addr, is_write)
    Note right of IMS: Always returns true
    IMS-->>Client: true
    
    Client->>IMS: AddTransaction(addr, is_write)
    Note right of IMS: Creates a Transaction<br>Records current cycle
    IMS->>Queue: push_back(transaction)
    IMS-->>Client: true
    
    loop Every ClockTick()
        IMS->>Queue: Check each transaction
        Note right of Queue: For each transaction that has<br>waited for latency_ cycles
        Queue-->>IMS: Ready transactions
        IMS->>Client: read_callback_ or write_callback_
        IMS->>Queue: Remove completed transactions
    end
```

Sources: [src/dram_system.cc:180-205]()

### Adding Transactions

The `IdealDRAMSystem` always accepts new transactions, regardless of address or operation type:

1. `WillAcceptTransaction` always returns `true`, indicating the system can accept any transaction at any time
2. `AddTransaction` creates a new `Transaction` object with:
   - The memory address
   - The transaction type (read or write)
   - The current clock cycle as the `added_cycle`
3. The transaction is added to the `infinite_buffer_q_` vector

Sources: [src/dram_system.h:81-85](), [src/dram_system.cc:180-185]()

### Transaction Processing

Transaction processing occurs in the `ClockTick` method:

```mermaid
flowchart TD
    Start["ClockTick()"] --> LoopStart["For each transaction in infinite_buffer_q_"]
    LoopStart --> CheckLatency{"Has waited >= latency_ cycles?"}
    CheckLatency -->|"Yes"| CheckType{"Is write?"}
    CheckLatency -->|"No"| NextTrans["Move to next transaction"]
    
    CheckType -->|"Yes"| WriteCallback["Call write_callback_(addr)"]
    CheckType -->|"No"| ReadCallback["Call read_callback_(addr)"]
    
    WriteCallback --> RemoveTrans["Remove transaction from queue"]
    ReadCallback --> RemoveTrans
    
    RemoveTrans --> NextTrans
    NextTrans --> LoopEnd{"Done with all transactions?"}
    LoopEnd -->|"No"| LoopStart
    LoopEnd -->|"Yes"| IncrementClock["Increment clk_"]
    IncrementClock --> End["Return"]
```

For each clock cycle:
1. The system examines each transaction in the queue
2. If a transaction has been in the queue for at least `latency_` cycles, it is considered complete
3. For completed transactions:
   - The appropriate callback function is invoked (read or write)
   - The transaction is removed from the queue
4. The system clock is incremented

Sources: [src/dram_system.cc:187-205]()

## Implementation Details

The `IdealDRAMSystem` is implemented with minimal code compared to real DRAM models:

- Constructor: Initializes the system with the configured latency
- `WillAcceptTransaction`: Always returns true (inline implementation)
- `AddTransaction`: Creates and queues a new transaction
- `ClockTick`: Processes transactions that have reached their latency threshold

The simplicity of this implementation reflects its purpose as a baseline reference model, not attempting to model real hardware constraints.

Sources: [src/dram_system.cc:172-205]()

## Use Cases

The Ideal Memory System serves several important purposes in memory system research:

1. **Establishing Performance Bounds**: It shows the theoretical maximum performance an application could achieve if memory were not a bottleneck.

2. **Isolating Memory Effects**: By comparing application performance between ideal and realistic memory models, researchers can isolate the impact of memory system constraints.

3. **Debugging**: The predictable behavior makes it useful for validating the correctness of the memory transaction interface before moving to more complex models.

4. **Rapid Prototyping**: During early development, using the ideal model can speed up simulation while still exercising the memory interface.

## Comparison with Realistic Models

| Feature | IdealDRAMSystem | JedecDRAMSystem | HMCMemorySystem |
|---------|----------------|-----------------|-----------------|
| Bandwidth | Unlimited | Limited by DRAM architecture | Limited by HMC architecture |
| Latency | Fixed, configurable | Variable, based on timing parameters | Variable, based on HMC architecture |
| Bank conflicts | None | Modeled | Modeled |
| Command scheduling | None | Required | Required |
| Refresh operations | None | Required | Required |
| Implementation complexity | Minimal | High | Very high |

Sources: [src/dram_system.h:75-91]()

---

# Page: CPU Interface

# CPU Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cpu.cc](src/cpu.cc)
- [src/cpu.h](src/cpu.h)
- [src/main.cc](src/main.cc)
- [src/memory_system.cc](src/memory_system.cc)
- [src/memory_system.h](src/memory_system.h)

</details>



The CPU Interface in DRAMsim3 provides the primary mechanism for CPU models to interact with the memory system. This page details how applications can issue memory requests to the DRAMsim3 memory system, monitor request completion, and integrate with the cycle-based simulation framework. For information about the trace-based simulation specifically, see [Trace-Based Simulation](#6.1).

## Interface Architecture

The CPU interface in DRAMsim3 follows a transaction-based design where memory requests are submitted to the memory system as transactions, and completion notifications are received through callback functions.

```mermaid
classDiagram
    class Application {
        Create MemorySystem
        Issue memory requests
        Process callbacks
    }
    
    class MemorySystem {
        +ClockTick()
        +AddTransaction(addr, is_write)
        +WillAcceptTransaction(addr, is_write)
        +RegisterCallbacks(read_cb, write_cb)
        +PrintStats()
    }
    
    class BaseDRAMSystem {
        <<abstract>>
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    class DRAMImplementations {
        JedecDRAMSystem
        HMCMemorySystem
        IdealDRAMSystem
    }
    
    Application --> MemorySystem : uses
    MemorySystem *-- BaseDRAMSystem : contains
    BaseDRAMSystem <|-- DRAMImplementations : implements
    MemorySystem --> Application : callbacks
```

Sources: [src/memory_system.h:13-39](), [src/memory_system.cc:4-52]()

## Memory System Interface

The `MemorySystem` class provides the primary API for CPU models to interact with the DRAMsim3 memory subsystem. It encapsulates the underlying DRAM system and exposes a simplified interface for memory transactions.

### Key Methods

| Method | Description |
|--------|-------------|
| `MemorySystem(config_file, output_dir, read_callback, write_callback)` | Constructor that initializes the memory system with configuration and callbacks |
| `ClockTick()` | Advances the memory system simulation by one cycle |
| `WillAcceptTransaction(hex_addr, is_write)` | Checks if the memory system can accept a new transaction |
| `AddTransaction(hex_addr, is_write)` | Adds a new transaction to the memory system |
| `RegisterCallbacks(read_callback, write_callback)` | Registers callback functions for transaction completion |
| `PrintStats()` | Outputs performance statistics |
| `ResetStats()` | Resets collected statistics |

Sources: [src/memory_system.h:16-31](), [src/memory_system.cc:4-51]()

### Transaction Flow

```mermaid
sequenceDiagram
    participant App as "Application/CPU"
    participant MemSys as "MemorySystem"
    participant DRAM as "DRAM System"
    
    App->>MemSys: WillAcceptTransaction(addr, is_write)
    MemSys->>DRAM: WillAcceptTransaction(addr, is_write)
    DRAM-->>MemSys: true/false
    MemSys-->>App: true/false
    
    alt Transaction Accepted
        App->>MemSys: AddTransaction(addr, is_write)
        MemSys->>DRAM: AddTransaction(addr, is_write)
        DRAM-->>MemSys: true
        MemSys-->>App: true
        
        loop For each cycle
            App->>MemSys: ClockTick()
            MemSys->>DRAM: ClockTick()
            
            alt Transaction completed
                DRAM-->>MemSys: Invoke callback
                MemSys-->>App: Invoke read/write callback(addr)
            end
        end
    end
```

Sources: [src/memory_system.cc:24-47](), [src/cpu.cc:5-90]()

## Callback Mechanism

The MemorySystem uses callbacks to notify the CPU when read or write transactions complete. These callbacks are registered during MemorySystem initialization or via the `RegisterCallbacks()` method.

```mermaid
graph LR
    subgraph "CPU"
        ReadCB["Read Callback Function"]
        WriteCB["Write Callback Function"]
    end
    
    subgraph "MemorySystem"
        MS["Memory System"]
    end
    
    subgraph "DRAM System"
        DS["DRAM System Implementation"]
    end
    
    MS --"RegisterCallbacks()"--> DS
    DS --"Transaction Complete"--> MS
    MS --"Callback Invocation"--> ReadCB
    MS --"Callback Invocation"--> WriteCB
```

Sources: [src/memory_system.h:17-22](), [src/memory_system.cc:34-38]()

## CPU Models

DRAMsim3 provides several CPU model implementations that demonstrate how to interact with the memory system interface.

### Base CPU Class

The `CPU` class serves as a base class for all CPU models in DRAMsim3. It initializes the memory system and defines callback functions.

```mermaid
classDiagram
    class CPU {
        <<abstract>>
        #MemorySystem memory_system_
        #uint64_t clk_
        +CPU(config_file, output_dir)
        +virtual ClockTick() = 0
        +ReadCallBack(addr)
        +WriteCallBack(addr)
        +PrintStats()
    }
    
    class RandomCPU {
        -uint64_t last_addr_
        -bool last_write_
        -std::mt19937_64 gen
        -bool get_next_
        +ClockTick()
    }
    
    class StreamCPU {
        -uint64_t addr_a_, addr_b_, addr_c_, offset_
        -std::mt19937_64 gen
        -bool inserted_a_, inserted_b_, inserted_c_
        -const uint64_t array_size_
        -const int stride_
        +ClockTick()
    }
    
    class TraceBasedCPU {
        -std::ifstream trace_file_
        -Transaction trans_
        -bool get_next_
        +ClockTick()
    }
    
    CPU <|-- RandomCPU : extends
    CPU <|-- StreamCPU : extends
    CPU <|-- TraceBasedCPU : extends
```

Sources: [src/cpu.h:12-28]()

### CPU Model Implementations

DRAMsim3 includes three CPU model implementations:

1. **RandomCPU**: Generates random memory access patterns, which is useful for testing the parallelism of DRAM protocols.
2. **StreamCPU**: Simulates streaming memory accesses (reading from two arrays and writing to a third), which can demonstrate buffer hit behaviors.
3. **TraceBasedCPU**: Replays memory accesses from a trace file, allowing for more realistic or application-specific memory access patterns.

Sources: [src/cpu.h:30-68](), [src/cpu.cc:5-90]()

## Usage Example

The main application shows how to initialize and use a CPU model with the memory system:

```mermaid
sequenceDiagram
    participant Main as main()
    participant CPU as CPU Model
    participant MemSys as MemorySystem
    
    Main->>CPU: Create CPU (config, output_dir, trace)
    CPU->>MemSys: Create MemorySystem
    
    loop For each simulation cycle
        Main->>CPU: ClockTick()
        CPU->>MemSys: ClockTick()
        CPU->>MemSys: WillAcceptTransaction(addr, is_write)
        MemSys-->>CPU: true/false
        
        alt Will accept transaction
            CPU->>MemSys: AddTransaction(addr, is_write)
        end
        
        alt Transaction completed
            MemSys-->>CPU: ReadCallBack/WriteCallBack(addr)
        end
    end
    
    Main->>CPU: PrintStats()
    CPU->>MemSys: PrintStats()
```

Sources: [src/main.cc:7-72]()

## Integration Steps

To integrate DRAMsim3 into your own CPU model or simulator:

1. **Initialize the Memory System**:
   - Create a `MemorySystem` instance with the appropriate configuration
   - Register callback functions for read and write completions

2. **Issue Memory Requests**:
   - Check if the memory system will accept a transaction using `WillAcceptTransaction()`
   - If accepted, add the transaction using `AddTransaction()`

3. **Advance Simulation**:
   - Call `ClockTick()` to advance the memory system simulation by one cycle
   - Process any callbacks that may be invoked when transactions complete

4. **Gather Statistics**:
   - Use `PrintStats()` to output performance statistics

Sources: [src/memory_system.h:13-39](), [src/cpu.h:12-28](), [src/main.cc:52-69]()

## External Integration

The `MemorySystem` class is designed to be easily integrated with external simulators. The key methods are exposed through a well-defined API, and the `GetMemorySystem()` function provides a C-compatible entry point for creating a memory system.

```mermaid
graph TD
    subgraph "External Simulator"
        Sim["Simulator"]
    end
    
    subgraph "DRAMsim3"
        GetMemSys["GetMemorySystem()"]
        MemSys["MemorySystem"]
        DRAMSys["DRAM System Implementations"]
    end
    
    Sim --"Initialize"--> GetMemSys
    GetMemSys --"Create"--> MemSys
    MemSys --"Initialize"--> DRAMSys
    
    Sim --"AddTransaction()"--> MemSys
    Sim --"ClockTick()"--> MemSys
    MemSys --"Callbacks"--> Sim
```

Sources: [src/memory_system.cc:53-57](), [src/memory_system.cc:60-65]()

---

# Page: Trace-Based Simulation

# Trace-Based Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/validation.py](scripts/validation.py)
- [src/cpu.cc](src/cpu.cc)
- [src/cpu.h](src/cpu.h)
- [src/main.cc](src/main.cc)

</details>



Trace-based simulation provides a methodology to evaluate memory system performance using pre-recorded memory access patterns. Unlike other CPU models in DRAMsim3, such as RandomCPU (which generates random memory accesses) or StreamCPU (which creates stream-like access patterns), trace-based simulation replays specific memory transaction sequences from a file, enabling deterministic and reproducible analysis of memory system behavior.

## Overview

Trace-based simulation works by reading memory transaction data from a trace file and feeding these transactions into the memory system at the appropriate simulation cycles. This methodology allows researchers and engineers to:

- Test memory system performance with realistic workloads
- Compare different memory configurations using consistent access patterns
- Validate memory system implementations against expected behavior
- Perform deterministic debugging of memory-related issues

### Trace-Based Simulation Flow

```mermaid
sequenceDiagram
    participant "TraceFile" as T
    participant "TraceBasedCPU" as CPU
    participant "MemorySystem" as Mem

    Note over T,Mem: Initialization
    CPU->>T: "Open trace file"
    
    loop "For each simulation cycle"
        CPU->>Mem: "ClockTick()"
        
        alt "If not EOF and get_next_ is true"
            CPU->>T: "Read next transaction"
            CPU->>CPU: "get_next_ = false"
        end
        
        alt "If transaction's added_cycle <= current clock"
            CPU->>Mem: "WillAcceptTransaction(addr, is_write)"
            Mem-->>CPU: "Accept/Reject"
            
            alt "If accepted"
                CPU->>Mem: "AddTransaction(addr, is_write)"
                CPU->>CPU: "get_next_ = true"
            else "If rejected"
                CPU->>CPU: "Keep transaction for next cycle"
            end
        end
        
        CPU->>CPU: "Increment clock"
    end
```

Sources: [src/cpu.cc:73-90](), [src/cpu.h:57-68]()

## TraceBasedCPU Implementation

The `TraceBasedCPU` class extends the abstract `CPU` base class and implements the logic for reading and processing transactions from a trace file. It manages the trace file reading process and coordinates with the memory system to issue transactions at the appropriate timing.

### Class Hierarchy

```mermaid
classDiagram
    class CPU {
        <<abstract>>
        +MemorySystem memory_system_
        +uint64_t clk_
        +ClockTick()* 
        +ReadCallBack(uint64_t addr)
        +WriteCallBack(uint64_t addr)
        +PrintStats()
    }
    
    class TraceBasedCPU {
        -std::ifstream trace_file_
        -Transaction trans_
        -bool get_next_
        +TraceBasedCPU(config_file, output_dir, trace_file)
        +~TraceBasedCPU()
        +ClockTick()
    }
    
    class RandomCPU {
        -uint64_t last_addr_
        -bool last_write_
        -std::mt19937_64 gen
        -bool get_next_
        +ClockTick()
    }
    
    class StreamCPU {
        -uint64_t addr_a_, addr_b_, addr_c_, offset_
        -std::mt19937_64 gen
        -bool inserted_a_, inserted_b_, inserted_c_
        -const uint64_t array_size_
        -const int stride_
        +ClockTick()
    }
    
    CPU <|-- TraceBasedCPU
    CPU <|-- RandomCPU
    CPU <|-- StreamCPU
```

Sources: [src/cpu.h:12-70]()

### Key Components

1. **Constructor and Destructor**
   - The constructor opens the specified trace file and checks for its existence
   - The destructor closes the trace file when the CPU object is destroyed

2. **ClockTick Method**
   - Calls the memory system's `ClockTick()` method
   - Reads transactions from the trace file when appropriate
   - Attempts to add transactions to the memory system when they're ready
   - Manages the state of which transaction to process next

```
TraceBasedCPU::ClockTick()
  ├── memory_system_.ClockTick()
  ├── If !trace_file_.eof()
  │   ├── If get_next_ is true
  │   │   ├── Read next transaction from trace file
  │   │   └── Set get_next_ to false
  │   └── If transaction's added_cycle <= current clock
  │       ├── Check if memory system will accept transaction
  │       ├── If accepted
  │       │   ├── Add transaction to memory system
  │       │   └── Set get_next_ to true
  │       └── If rejected, keep get_next_ as false
  └── Increment clock counter
```

Sources: [src/cpu.cc:62-90]()

## Trace File Format

The trace file contains memory transaction records, with each line representing a single transaction. Based on the implementation, each transaction record includes:

- Memory address
- Whether the transaction is a write (true) or read (false)
- Cycle at which the transaction should be issued to the memory system

The `Transaction` object used in the simulation contains these fields:

| Field | Type | Description |
|-------|------|-------------|
| addr | uint64_t | Memory address for the transaction |
| is_write | bool | True for write operations, false for reads |
| added_cycle | uint64_t | The cycle at which the transaction should be issued |
| complete_cycle | uint64_t | The cycle at which the transaction was completed (set by memory system) |

When the `TraceBasedCPU` reads from the trace file, it populates a `Transaction` object with these values, then attempts to issue it to the memory system when the simulation reaches the specified cycle.

Sources: [src/cpu.cc:76-78](), [src/cpu.h:65-67]()

## Running Trace-Based Simulations

DRAMsim3 provides a command-line interface for running trace-based simulations. The main executable accepts several parameters to configure the simulation:

```
./build/dramsim3main configs/DDR4_8Gb_x8_3200.ini -c 100000 -t sample_trace.txt -o output_dir
```

### Command-Line Options

| Option | Long Form | Description | Default |
|--------|-----------|-------------|---------|
| -c | --cycles | Number of cycles to simulate | 100000 |
| -t | --trace | Path to the trace file | (required for trace-based) |
| -o | --output-dir | Directory for statistics output | . (current directory) |
| -s | --stream | Stream type (ignored if -t is specified) | random |

When a trace file is specified with the `-t` option, DRAMsim3 automatically creates a `TraceBasedCPU` instance instead of other CPU types, regardless of the `-s` option. The main program then runs the simulation for the specified number of cycles by calling `ClockTick()` on each cycle, and finally prints statistics.

Sources: [src/main.cc:24-27](), [src/main.cc:53-55](), [src/main.cc:64-68]()

## Integration with Memory System

The `TraceBasedCPU` interacts with the memory system through a well-defined interface:

1. `ClockTick()` - Advances the memory system by one cycle
2. `WillAcceptTransaction(addr, is_write)` - Checks if the memory system can accept a new transaction
3. `AddTransaction(addr, is_write)` - Adds a transaction to the memory system

This interaction allows the `TraceBasedCPU` to control the rate at which transactions are issued to the memory system, ensuring that transactions are issued at the appropriate cycles and that the memory system is not overwhelmed.

```mermaid
flowchart LR
    A["TraceFile"] -->|"Read Transactions"| B["TraceBasedCPU"]
    B -->|"1. ClockTick()"| C["MemorySystem"]
    B -->|"2. WillAcceptTransaction(addr, is_write)"| C
    B -->|"3. AddTransaction(addr, is_write)"| C
    C -->|"ReadCallBack(addr)"| B
    C -->|"WriteCallBack(addr)"| B
```

Sources: [src/cpu.cc:73-85](), [src/cpu.h:13-27]()

## Conclusion

Trace-based simulation in DRAMsim3 provides a powerful method for evaluating memory system performance with realistic workloads. By replaying memory transactions from trace files, researchers can conduct deterministic experiments and compare different memory configurations under identical access patterns. The `TraceBasedCPU` implementation manages the process of reading transactions from the trace file and issuing them to the memory system at the appropriate times, ensuring accurate simulation of the specified workload.

---

# Page: Statistics Collection

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/controller.cc](src/controller.cc)
- [src/controller.h](src/controller.h)
- [src/simple_stats.cc](src/simple_stats.cc)
- [src/simple_stats.h](src/simple_stats.h)

</details>



This document details the statistics collection system in DRAMsim3, which tracks and reports various performance, energy, and operational metrics during DRAM simulation. The statistics system provides both per-epoch and final summary reports, supporting both textual and JSON output formats.

## Overview

DRAMsim3 implements a comprehensive statistics collection framework through the `SimpleStats` class that records metrics such as command counts, latencies, energy consumption, and memory bandwidth. The Controller component tracks events during simulation and updates the statistics accordingly, with periodic and final output capabilities.

```mermaid
graph TD
    subgraph "Statistics Collection System"
        SimpleStats["SimpleStats Class"]
        Stats["Statistics Types"]
        Collection["Collection Process"]
        Output["Output System"]
    end

    Stats -->|"includes"| Counters["Counters"]
    Stats -->|"includes"| VecCounters["Vector Counters"]
    Stats -->|"includes"| Histograms["Histograms"]
    Stats -->|"includes"| Energy["Energy Metrics"]
    Stats -->|"includes"| Calculated["Calculated Stats"]

    Controller["Controller"] -->|"updates"| SimpleStats
    Transaction["Transaction Completion"] -->|"triggers update"| SimpleStats
    CommandIssue["Command Issue"] -->|"triggers update"| SimpleStats
    ClockTick["Clock Tick"] -->|"increments cycles"| SimpleStats

    SimpleStats -->|"manages"| Collection
    SimpleStats -->|"generates"| Output
    Output -->|"produces"| JSONOutput["JSON Output"]
    Output -->|"produces"| TextOutput["Text Output"]
    
    epoch["Epoch Boundary"] -->|"triggers"| EpochStats["PrintEpochStats()"]
    simulation["Simulation End"] -->|"triggers"| FinalStats["PrintFinalStats()"]
    
    EpochStats -->|"calls"| Output
    FinalStats -->|"calls"| Output
```

Sources: [src/simple_stats.h:1-104](), [src/controller.h:14-35]()

## SimpleStats Class Structure

The `SimpleStats` class is the core component of the statistics system, maintaining various types of statistics and providing methods to update, calculate, and report them.

```mermaid
classDiagram
    class SimpleStats {
        -Config& config_
        -int channel_id_
        
        -counters_: Map<string, uint64_t>
        -epoch_counters_: Map<string, uint64_t>
        -vec_counters_: Map<string, vector<uint64_t>>
        -epoch_vec_counters_: Map<string, vector<uint64_t>>
        -doubles_: Map<string, double>
        -vec_doubles_: Map<string, vector<double>>
        -calculated_: Map<string, double>
        -histo_counts_: Map<string, Map<int, uint64_t>>
        -epoch_histo_counts_: Map<string, Map<int, uint64_t>>
        
        +SimpleStats(Config& config, int channel_id)
        +Increment(string name)
        +IncrementVec(string name, int pos)
        +IncrementVecBy(string name, int pos, int num)
        +AddValue(string name, int value)
        +RankBackgroundEnergy(int rank): double
        +PrintEpochStats()
        +PrintFinalStats()
        +Reset()
        
        -InitStat(string name, string type, string desc)
        -InitVecStat(string name, string type, string desc, string part_name, int len)
        -InitHistoStat(string name, string desc, int start, int end, int bins)
        -UpdateCounters()
        -UpdateHistoBins()
        -GetHistoAvg(HistoCount&): double
        -UpdatePrints(bool epoch)
        -UpdateEpochStats()
        -UpdateFinalStats()
    }
```

Sources: [src/simple_stats.h:14-102]()

## Types of Statistics

DRAMsim3 collects the following types of statistics:

### 1. Counter Statistics
Simple numeric counters that track occurrences of events.

### 2. Vector Counter Statistics
Arrays of counters, typically organized per-rank or per-bank.

### 3. Histogram Statistics
Distributions of values like latencies, organized into bins.

### 4. Energy Statistics
Metrics tracking energy consumption of different operations.

### 5. Calculated Statistics
Derived metrics computed from other statistics.

Here's a table of some key statistics collected:

| Category | Statistic Name | Description |
|----------|----------------|-------------|
| Counter | num_cycles | Number of DRAM cycles |
| Counter | num_reads_done | Number of read requests completed |
| Counter | num_writes_done | Number of write requests completed |
| Counter | num_act_cmds | Number of ACTIVATE commands |
| Counter | num_pre_cmds | Number of PRECHARGE commands |
| Counter | num_ref_cmds | Number of REFRESH commands |
| Vector | all_bank_idle_cycles | Cycles where all banks in a rank are idle |
| Vector | rank_active_cycles | Cycles where a rank is active |
| Histogram | read_latency | Distribution of read request latencies |
| Histogram | write_latency | Distribution of write command latencies |
| Energy | act_energy | Energy consumed by activations |
| Energy | read_energy | Energy consumed by reads |
| Energy | write_energy | Energy consumed by writes |
| Calculated | average_bandwidth | Average bandwidth utilization |
| Calculated | total_energy | Total energy consumption |
| Calculated | average_power | Average power consumption |

Sources: [src/simple_stats.cc:19-78]()

## Statistics Initialization

All statistics are initialized in the `SimpleStats` constructor. The initialization process involves:

1. Creating counters, vectors, and histograms with names and descriptions
2. Setting up data structures to track statistics during simulation
3. Configuring output formats

There are three initialization methods used for different types of statistics:
- `InitStat()` for simple counters and double values
- `InitVecStat()` for vector statistics
- `InitHistoStat()` for histogram statistics

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant StatsContainers

    Controller->>SimpleStats: Create(config, channel_id)
    SimpleStats->>SimpleStats: Constructor
    
    loop for each statistic
        SimpleStats->>SimpleStats: InitStat(name, type, description)
        SimpleStats->>StatsContainers: Create counter/double
    end
    
    loop for each vector statistic
        SimpleStats->>SimpleStats: InitVecStat(name, type, desc, part_name, len)
        SimpleStats->>StatsContainers: Create vector counter/double
    end
    
    loop for each histogram
        SimpleStats->>SimpleStats: InitHistoStat(name, desc, start, end, bins)
        SimpleStats->>StatsContainers: Setup histogram bins
    end
```

Sources: [src/simple_stats.cc:19-234](), [src/simple_stats.h:49-55]()

## Statistics Collection Process

Statistics are collected throughout the simulation process, primarily by the Controller component. The collection happens at different points:

### Command Issuance
When commands are issued to the DRAM, the Controller updates corresponding statistics:

```mermaid
flowchart TD
    start["IssueCommand(cmd)"]
    updateStats["UpdateCommandStats(cmd)"]
    checkType["Check cmd.cmd_type"]
    incRead["Increment 'num_read_cmds'"]
    incWrite["Increment 'num_write_cmds'"]
    incAct["Increment 'num_act_cmds'"]
    incPre["Increment 'num_pre_cmds'"]
    incRef["Increment 'num_ref_cmds'"]
    incRefb["Increment 'num_refb_cmds'"]
    checkRowHit["Check for row hit"]
    incRowHit["Increment row hit counter"]
    
    start --> updateStats
    updateStats --> checkType
    
    checkType -->|"READ/READ_PRECHARGE"| incRead
    checkType -->|"WRITE/WRITE_PRECHARGE"| incWrite
    checkType -->|"ACTIVATE"| incAct
    checkType -->|"PRECHARGE"| incPre
    checkType -->|"REFRESH"| incRef
    checkType -->|"REFRESH_BANK"| incRefb
    
    incRead --> checkRowHit
    incWrite --> checkRowHit
    
    checkRowHit -->|"Row hit"| incRowHit
```

Sources: [src/controller.cc:229-345]()

### Transaction Completion
When a memory transaction is completed:

1. The appropriate counter (reads_done or writes_done) is incremented
2. For reads, the latency is calculated and added to the latency histogram
3. For writes, the latency is calculated upon command issuance

Sources: [src/controller.cc:45-63](), [src/controller.cc:229-266]()

### Clock Tick
Each simulation cycle increments the cycle counter:

```c++
void Controller::ClockTick() {
    // ... [other operations]
    
    clk_++;
    cmd_queue_.ClockTick();
    simple_stats_.Increment("num_cycles");
    return;
}
```

Sources: [src/controller.cc:65-149]()

### Histogram Data Collection
Histograms track distributions of values like latencies. Values are added to histograms using:

```c++
void SimpleStats::AddValue(const std::string name, const int value) {
    auto& epoch_counts = epoch_histo_counts_[name];
    if (epoch_counts.count(value) <= 0) {
        epoch_counts[value] = 1;
    } else {
        epoch_counts[value] += 1;
    }
}
```

Sources: [src/simple_stats.cc:80-87]()

## Energy and Performance Metrics

DRAMsim3 calculates various energy and performance metrics:

### Energy Metrics
- Command-related energy: act_energy, read_energy, write_energy, ref_energy
- Background energy: act_stb_energy, pre_stb_energy, sref_energy
- Total energy consumption

Energy calculations are performed during epoch and final statistics updates. For example:

```c++
doubles_["act_energy"] = counters_["num_act_cmds"] * config_.act_energy_inc;
doubles_["read_energy"] = counters_["num_read_cmds"] * config_.read_energy_inc;
// ... [other energy calculations]
```

### Performance Metrics
- Average bandwidth
- Average read latency
- Average request interarrival latency

These metrics are calculated using counters and histograms. For example, bandwidth is calculated as:

```c++
uint64_t total_reqs = counters_["num_reads_done"] + counters_["num_writes_done"];
double total_time = counters_["num_cycles"] * config_.tCK;
double avg_bw = total_reqs * config_.request_size_bytes / total_time;
calculated_["average_bandwidth"] = avg_bw;
```

Sources: [src/simple_stats.cc:362-477]()

## Output and Reporting

DRAMsim3 provides two main types of statistics reporting:

### Epoch Statistics
Periodically reported statistics during simulation, called from the controller's `PrintEpochStats()` method:

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant JSONOutput
    participant TextOutput
    
    Controller->>SimpleStats: PrintEpochStats()
    SimpleStats->>SimpleStats: UpdateEpochStats()
    SimpleStats->>SimpleStats: UpdateCounters()
    SimpleStats->>SimpleStats: Calculate energy metrics
    SimpleStats->>SimpleStats: UpdateHistoBins()
    SimpleStats->>SimpleStats: Calculate performance metrics
    SimpleStats->>SimpleStats: UpdatePrints(true)
    
    alt output_level >= 1
        SimpleStats->>JSONOutput: Write epoch JSON
    end
    
    alt output_level >= 2
        SimpleStats->>TextOutput: Print text stats to console
    end
    
    SimpleStats->>SimpleStats: Reset epoch counters
```

Sources: [src/controller.cc:282-292](), [src/simple_stats.cc:107-120](), [src/simple_stats.cc:362-424]()

### Final Statistics
Comprehensive statistics reported at the end of simulation:

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant JSONOutput
    participant TextOutput
    
    Controller->>SimpleStats: PrintFinalStats()
    SimpleStats->>SimpleStats: UpdateFinalStats()
    SimpleStats->>SimpleStats: UpdateCounters()
    SimpleStats->>SimpleStats: Calculate energy metrics
    SimpleStats->>SimpleStats: UpdateHistoBins()
    SimpleStats->>SimpleStats: Calculate performance metrics
    SimpleStats->>SimpleStats: UpdatePrints(false)
    
    alt output_level >= 0
        SimpleStats->>JSONOutput: Write JSON stats
    end
    
    alt output_level >= 1
        SimpleStats->>TextOutput: Write text stats to file
    end
```

Sources: [src/controller.cc:293-304](), [src/simple_stats.cc:123-144](), [src/simple_stats.cc:426-476]()

### Output Formats
DRAMsim3 statistics are output in two formats:

1. **JSON Format**: Structured data for easy parsing and analysis
2. **Text Format**: Human-readable statistics with descriptions

The output level is configurable in the DRAMsim3 configuration, allowing different levels of detail:
- Level 0: Only final JSON statistics
- Level 1: Final JSON and text statistics
- Level 2: Epoch and final statistics in both formats

Sources: [src/simple_stats.cc:107-144]()

## Integration with Controller

The statistics system is tightly integrated with the Controller component:

```mermaid
classDiagram
    class Controller {
        -uint64_t clk_
        -SimpleStats simple_stats_
        -ChannelState channel_state_
        -CommandQueue cmd_queue_
        
        +ClockTick()
        +AddTransaction(Transaction)
        +IssueCommand(Command)
        +PrintEpochStats()
        +PrintFinalStats()
        +ResetStats()
        -UpdateCommandStats(Command)
    }
    
    class SimpleStats {
        +Increment(string)
        +IncrementVec(string, int)
        +AddValue(string, int)
        +PrintEpochStats()
        +PrintFinalStats()
        +Reset()
    }
    
    Controller --> SimpleStats : uses
```

The Controller creates a SimpleStats instance during initialization and calls its methods to:
1. Increment counters when commands are issued
2. Add values to histograms for latency tracking
3. Print statistics at epoch boundaries and simulation end

Sources: [src/controller.h:14-83](), [src/controller.cc:8-29]()

## Resetting Statistics

The statistics system provides a reset capability through the `Reset()` method, which clears all counters, vectors, and histograms:

```c++
void SimpleStats::Reset() {
    // Reset all statistics containers to initial state
    // ...
}

void Controller::ResetStats() { 
    simple_stats_.Reset(); 
}
```

This feature is useful for multi-phase simulations where statistics need to be collected separately for different phases.

Sources: [src/simple_stats.cc:146-174](), [src/controller.h:37]()

---

# Page: Thermal Modeling

# Thermal Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/sp_ienv.c](src/sp_ienv.c)
- [src/thermal.cc](src/thermal.cc)
- [src/thermal.h](src/thermal.h)
- [src/thermal_config.h](src/thermal_config.h)
- [src/thermal_solver.c](src/thermal_solver.c)

</details>



The thermal modeling component in DRAMsim3 enables temperature analysis of DRAM devices during simulation by tracking power consumption and calculating the resulting temperature distribution. It supports various memory technologies including conventional DRAM, High Bandwidth Memory (HBM), and Hybrid Memory Cube (HMC). The thermal model accounts for different layer arrangements in these memory devices and provides both steady-state and transient temperature analysis capabilities.

For related thermal analysis topics, see [Thermal Replay](#8.1) and [Visualization Tools](#8.2).

## Architecture Overview

The thermal modeling subsystem consists of two primary components: the ThermalCalculator class within DRAMsim3, and the thermal solvers implemented in C. These components work together to model how memory operations generate heat and how that heat propagates through the various layers of the memory device.

```mermaid
flowchart TD
    subgraph "DRAMsim3 Core"
        MemSys["MemorySystem"]
        DRAM["JedecDRAMSystem"]
        HMC["HMCMemorySystem"]
        Ctrl["Controller"]
    end

    subgraph "Thermal Modeling"
        TCalc["ThermalCalculator"]
        SSolver["steady_thermal_solver()"]
        TSolver["transient_thermal_solver()"]
        Midx["Thermal Conductance Matrix"]
        Cap["Thermal Capacitance Array"]
    end

    subgraph "Output Files"
        Final["final_temp.csv"]
        Epoch["epoch_temp.csv"]
        MaxT["epoch_max_temp.csv"]
        BankPos["bank_pos.csv"]
    end

    MemSys --> DRAM
    MemSys --> HMC
    DRAM --> Ctrl
    HMC --> Ctrl
    
    Ctrl -->|"UpdateCMDPower()"| TCalc
    Ctrl -->|"UpdateBackgroundEnergy()"| TCalc
    
    TCalc -->|"Power Maps"| SSolver
    TCalc -->|"Power Maps"| TSolver
    SSolver -->|"Temperature"| TCalc
    TSolver -->|"Temperature"| TCalc
    
    TCalc -->|"PrintFinalPT()"| Final
    TCalc -->|"PrintTransPT()"| Epoch
    TCalc -->|"PrintTransPT()"| MaxT
    TCalc -->|"PrintCSV_bank()"| BankPos
```

Sources: [src/thermal.h:15-114](), [src/thermal.cc:21-114](), [src/thermal_solver.c:1-715]()

## ThermalCalculator Class

The ThermalCalculator class is the central component of the thermal modeling system. It maintains power maps for memory elements, handles the physical layout mapping, and interfaces with the thermal solvers.

```mermaid
classDiagram
    class ThermalCalculator {
        -Config config_
        -vector~vector~double~~ accu_Pmap
        -vector~vector~double~~ cur_Pmap
        -double **T_trans, **T_final
        -int dimX, dimY, numP
        -double **Midx
        -double *Cap
        +ThermalCalculator(const Config& config)
        +UpdateCMDPower(int channel, Command& cmd, uint64_t clk)
        +UpdateBackgroundEnergy(int channel, int rank, double energy)
        +UpdateEpoch(uint64_t clk)
        +SetLogicPower(double logic_power)
        +PrintTransPT(uint64_t clk)
        +PrintFinalPT(uint64_t clk)
        -InitPowerM(int case_id, uint64_t clk)
        -CalcTransT(int case_id)
        -CalcFinalT(int case_id, uint64_t clk)
    }
```

### Key Fields

- `accu_Pmap`: Tracks accumulated power over the entire simulation
- `cur_Pmap`: Tracks power for the current epoch (time period)
- `T_trans`: Stores transient temperature results
- `T_final`: Stores final steady-state temperature results
- `dimX, dimY, numP`: Dimensions of the memory chip model (X, Y, and number of layers)
- `Midx`: Matrix containing thermal conductance values
- `Cap`: Array containing thermal capacitance values

### Public Methods

- `UpdateCMDPower()`: Records power consumption for a memory command
- `UpdateBackgroundEnergy()`: Updates background power consumption
- `PrintTransPT()`: Calculates and outputs transient temperature
- `PrintFinalPT()`: Calculates and outputs steady-state temperature

Sources: [src/thermal.h:19-113]()

## Memory Layout Representation

The thermal model constructs a 3D grid representation of the memory device based on the configuration parameters. Different memory technologies are mapped according to their physical layouts:

### Layout Structure

```mermaid
graph TD
    subgraph "Memory Chip Layout"
        subgraph "Tier 1"
            VaultX1["Vault X"]
            BankX1["Bank X"]
            Grids1["Grids (dimX × dimY)"]
        end
        
        subgraph "Tier 2"
            VaultX2["Vault X"]
            BankX2["Bank X"]
            Grids2["Grids (dimX × dimY)"]
        end
        
        subgraph "Logic Layer"
            Logic["Logic Layer Grids"]
        end
    end
    
    VaultX1 --> BankX1
    BankX1 --> Grids1
    VaultX2 --> BankX2
    BankX2 --> Grids2
```

The thermal calculator determines grid dimensions based on the memory configuration:

```
dimX = vault_x * bank_x * config_.num_x_grids
dimY = vault_y * bank_y * config_.num_y_grids
numP = config_.num_dies + 1  // for 3D memories, +1 for logic layer
```

For conventional DRAM, HBM, and HMC, different layout arrangements are used:

- **Conventional DRAM**: Simple 2D arrangement with banks organized in X-Y grid (single tier)
- **HBM**: Multiple tiers with 8×2 banks per tier and a logic layer
- **HMC**: Multiple tiers with banks arranged in vaults plus a logic layer

Sources: [src/thermal.cc:25-85](), [src/thermal.cc:238-256](), [src/thermal.cc:259-300]()

## Physical Model Layers

Each DRAM device is modeled as multiple layers with distinct thermal properties:

```mermaid
graph TD
    HS["Heat Sink Layer"]
    
    subgraph "Die Layers (repeated for each die)"
        direction TB
        SI["Silicon Layer (Active)"]
        CU["Copper Layer (Wiring)"]
        IN["Insulator Layer"] 
    end
    
    HS --> SI
    SI --> CU
    CU --> IN
```

### Thermal Properties

Each layer has defined thermal conductance, capacitance, and height values:

| Layer | Material | Conductance (W/m·K) | Capacitance (J/m³·K) | Height (μm) |
|-------|----------|---------------------|----------------------|-------------|
| Active | Silicon | 148.0 | 1.66×10⁶ | 400 |
| Wiring | Copper | 401.0 | 3.2×10⁶ | 5 |
| Insulator | Dielectric | 1.5 | 1.65×10⁶ | 20 |
| Heat Sink | Metal | 4.0 | 2.42×10⁶ | 1000 |

The thermal model also accounts for Through-Silicon Vias (TSVs) with radius of 5μm, which provide thermal paths between layers in 3D memory devices like HMC and HBM.

Sources: [src/thermal_config.h:1-31](), [src/thermal_solver.c:89-257]()

## Memory Address Mapping

The thermal calculator maps memory addresses to physical locations on the 3D grid. This mapping process involves:

1. Mapping the channel to the vault coordinates (`MapToVault()`)
2. Mapping the bank group and bank to bank coordinates (`MapToBank()`)
3. Mapping the bank to the appropriate layer/tier (`MapToZ()`)
4. Mapping the row and column to grid coordinates (`MapToXY()`)

The mapping can be customized using the `loc_mapping` configuration parameter, which allows for flexible physical layouts.

```mermaid
sequenceDiagram
    participant Cmd as "Command"
    participant TC as "ThermalCalculator"
    participant Map as "Position Mapping"
    
    Cmd->>TC: UpdateCMDPower(channel, cmd, clk)
    TC->>Map: MapToVault(channel)
    Map-->>TC: vault_id_x, vault_id_y
    TC->>Map: MapToBank(bankgroup, bank)
    Map-->>TC: bank_id_x, bank_id_y
    TC->>Map: MapToXY(cmd, vault_x, vault_y, bank_x, bank_y)
    Map-->>TC: x[], y[]
    TC->>Map: MapToZ(channel, bank)
    Map-->>TC: z
    TC->>TC: Add energy to power map
```

Sources: [src/thermal.cc:132-348](), [src/thermal.cc:351-428]()

## Power Tracking

The thermal calculator tracks power consumption in two main ways:

1. **Command-based power**: Records energy consumption for each memory command (activate, read, write, refresh)
2. **Background power**: Tracks constant background power consumption for each channel and rank

### Command Power Processing

```mermaid
flowchart TD
    Command["Memory Command"] -->|"UpdateCMDPower()"| Type["Command Type Analysis"]
    Type -->|"ACTIVATE"| Act["act_energy_inc"]
    Type -->|"READ"| Read["read_energy_inc"]
    Type -->|"WRITE"| Write["write_energy_inc"]
    Type -->|"REFRESH"| Refresh["ref_energy_inc / banks"]
    Type -->|"REFRESH_BANK"| RefBank["refb_energy_inc"]
    
    Act --> Map["Location Mapping"]
    Read --> Map
    Write --> Map
    Refresh --> RefMap["Refresh Location Mapping"]
    RefBank --> RefMap
    
    Map --> Power["Add to Power Maps"]
    RefMap --> Power
```

When a command is processed:
1. The calculator determines the energy consumption based on command type
2. Maps the command to physical locations
3. Adds the corresponding energy to power maps (`accu_Pmap` and `cur_Pmap`)

For refresh operations, multiple rows are updated with fractional energy values.

Sources: [src/thermal.cc:448-516](), [src/thermal.cc:517-546]()

## Temperature Calculation

The thermal calculator uses two types of thermal solvers:

1. **Steady-state solver**: Calculates the final equilibrium temperature
2. **Transient solver**: Calculates temperature evolution over time

### Thermal Solver Process

```mermaid
sequenceDiagram
    participant TCalc as "ThermalCalculator"
    participant PMap as "Power Map"
    participant Solver as "Thermal Solver"
    participant TMap as "Temperature Map"
    
    TCalc->>PMap: InitPowerM(case_id, clk)
    PMap-->>TCalc: powerM[][][] 
    
    alt Transient Analysis
        TCalc->>Solver: transient_thermal_solver(powerM, ...)
        Solver-->>TCalc: T_trans[]
    else Steady-state Analysis
        TCalc->>Solver: steady_thermal_solver(powerM, ...)
        Solver-->>TCalc: T_final[]
    end
    
    TCalc->>TMap: Store temperature results
    TCalc->>TCalc: Output to CSV files
```

### Thermal Model

The thermal calculations are based on a 3D heat transfer model with:

1. **Heat conduction**: Between adjacent cells in X, Y, and Z directions
2. **Thermal capacitance**: For transient analysis, storing thermal energy
3. **Ambient heat transfer**: From the heat sink to ambient temperature
4. **Heat generation**: From power consumption in active layers

For steady-state analysis, a large sparse linear system is solved using SuperLU to find the equilibrium temperature distribution. For transient analysis, time-stepping is used to model temperature evolution over time.

Sources: [src/thermal.cc:625-644](), [src/thermal_solver.c:423-608](), [src/thermal_solver.c:610-704]()

## Output and Visualization

The thermal calculator generates several CSV files for analysis and visualization:

| File | Description | Contents |
|------|-------------|----------|
| final_temp.csv | Final steady-state temperatures | X, Y, Z coordinates, power, temperature |
| epoch_temp.csv | Temperature at each epoch | X, Y, Z coordinates, power, temperature, epoch |
| epoch_max_temp.csv | Maximum temperature by layer | Layer, max temperature, epoch time |
| bank_pos.csv | Bank positions | Vault ID, bank ID, X-Y coordinates, Z layer |

The level of output detail is controlled by the `output_level` configuration parameter:
- Level 0+: final_temp.csv, bank_pos.csv, epoch_max_temp.csv
- Level 2+: epoch_temp.csv (full temperature grid at each epoch)

```mermaid
flowchart TD
    TCalc["ThermalCalculator"] --> Final["final_temperature_file_csv_"]
    TCalc --> Max["epoch_max_temp_file_csv_"]
    TCalc --> Bank["bank_position_csv_"]
    TCalc --> Epoch["epoch_temperature_file_csv_"]
    
    Final --> Viz["Temperature Visualization"]
    Max --> Trends["Temperature Trends"]
    Bank --> Layout["Memory Layout Visualization"]
    Epoch --> Anim["Temperature Animation"]
```

Sources: [src/thermal.cc:554-622](), [src/thermal.cc:787-866]()

## Integration with DRAMsim3

The thermal calculator integrates with the rest of DRAMsim3 through the controller component, which forwards memory commands and background power information.

### Integration Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant MS as "MemorySystem"
    participant DS as "DRAMSystem"
    participant Ctrl as "Controller"
    participant TC as "ThermalCalculator"
    
    App->>MS: AddTransaction()
    MS->>DS: AddTransaction()
    DS->>Ctrl: AddTransaction()
    
    loop Each Clock Cycle
        App->>MS: ClockTick()
        MS->>DS: ClockTick()
        DS->>Ctrl: ClockTick()
        
        Ctrl->>TC: UpdateCMDPower(channel, cmd, clk)
        Ctrl->>TC: UpdateBackgroundEnergy(channel, rank, energy)
    end
    
    alt Each Epoch
        Ctrl->>TC: UpdateEpoch(clk)
        Ctrl->>TC: PrintTransPT(clk)
    end
    
    App->>MS: Exit/End
    MS->>DS: Exit/End
    DS->>Ctrl: Exit/End
    Ctrl->>TC: PrintFinalPT(clk)
```

To enable thermal modeling in DRAMsim3, the THERMAL flag must be set during compilation, and appropriate configuration parameters must be provided in the configuration file.

Key integration points:
- The Controller calls `UpdateCMDPower()` when memory commands are issued
- The Controller calls `UpdateBackgroundEnergy()` to update background power
- Periodic calls to `UpdateEpoch()` and `PrintTransPT()` generate thermal snapshots
- A final call to `PrintFinalPT()` generates the steady-state temperature analysis

Sources: [src/thermal.cc:25-130](), [src/thermal.cc:448-515](), [src/thermal.cc:554-623]()

## Initialization and Configuration

The thermal calculator is initialized with the following configuration parameters:

| Parameter | Description |
|-----------|-------------|
| chip_dim_x, chip_dim_y | Physical dimensions of the chip |
| num_x_grids, num_y_grids | Number of grid cells in X and Y |
| bank_asr | Bank aspect ratio |
| num_dies | Number of die layers |
| amb_temp | Ambient temperature (°C) |
| devices_per_rank | Number of physical devices per rank |
| num_row_refresh | Number of rows refreshed per refresh command |
| act_energy_inc | Energy for activate command (mW) |
| read_energy_inc | Energy for read command (mW) |
| write_energy_inc | Energy for write command (mW) |
| ref_energy_inc | Energy for refresh command (mW) |
| refb_energy_inc | Energy for bank refresh command (mW) |
| loc_mapping | Physical location mapping pattern |
| output_level | Thermal output detail level |
| output_prefix | Output file name prefix |

During initialization, the calculator determines the grid dimensions, creates power maps, initializes thermal conductance and capacitance matrices, and prepares output files.

Sources: [src/thermal.cc:25-128](), [src/thermal.cc:87-101](), [src/thermal.cc:688-760]()

---

# Page: Thermal Replay

# Thermal Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/thermal.cc](src/thermal.cc)
- [src/thermal.h](src/thermal.h)
- [src/thermal_replay.cc](src/thermal_replay.cc)
- [src/thermal_replay.h](src/thermal_replay.h)

</details>



## Purpose and Overview

Thermal Replay is a standalone module within DRAMsim3 that allows users to analyze the thermal behavior of DRAM systems by replaying traces of memory commands. This functionality is particularly useful for studying temperature distributions, identifying thermal hotspots, and assessing thermal reliability of different memory configurations.

Unlike the main simulation in DRAMsim3 that models both CPU requests and memory system behavior (see [System Architecture](#2)), Thermal Replay focuses exclusively on processing pre-recorded memory commands and calculating their thermal impact.

Sources: [src/thermal_replay.h:15-33](), [src/thermal_replay.cc:7-20]()

## Architecture and Components

The Thermal Replay functionality consists of two main components:

```mermaid
graph TD
    subgraph "ThermalReplay System"
        TF["Trace File"]
        CF["Config File"]
        TR["ThermalReplay Class"]
        TC["ThermalCalculator Class"]
        SS["SimpleStats"]
        OF["Output CSV Files"]

        TF -->|"Provides commands"| TR
        CF -->|"Configures"| TR
        CF -->|"Configures"| TC
        TR -->|"Processes commands"| SS
        TR -->|"Updates power data"| TC
        TC -->|"Writes thermal data"| OF
    end
```

**Diagram: Thermal Replay System Architecture**

| Component | Description |
|-----------|-------------|
| ThermalReplay | Manages the replay process, reading commands from trace files and updating power statistics |
| ThermalCalculator | Performs thermal calculations based on command energy usage and background power |
| SimpleStats | Collects statistics about command counts and background energy |

Sources: [src/thermal_replay.h:15-33](), [src/thermal.h:19-113]()

## Command Trace Processing

Thermal Replay processes a trace file containing pre-recorded DRAM commands. Each command in the trace includes timing information, command type, and address details.

```mermaid
sequenceDiagram
    participant User
    participant TR as "ThermalReplay"
    participant TC as "ThermalCalculator"
    participant SS as "SimpleStats"

    User->>TR: ThermalReplay(trace_file, config_file, output_dir, repeats)
    activate TR
    TR->>TR: Load commands from trace file
    TR->>TC: Initialize ThermalCalculator
    TR->>SS: Initialize SimpleStats
    deactivate TR

    User->>TR: Run()
    activate TR
    loop For each repeat
        loop For each command in trace
            TR->>TR: ProcessCMD(cmd, clk)
            TR->>SS: Update command statistics
            TR->>TR: Update bank states
            TR->>TC: UpdateCMDPower(channel, cmd, clk)
            
            alt At epoch boundaries
                TR->>SS: PrintEpochStats()
                TR->>TC: UpdateBackgroundEnergy()
                TR->>TC: PrintTransPT(clk)
            end
        end
    end
    TR->>SS: PrintFinalStats()
    TR->>TC: PrintFinalPT(clk)
    deactivate TR
```

**Diagram: Thermal Replay Workflow**

Sources: [src/thermal_replay.cc:51-82](), [src/thermal_replay.cc:122-199]()

### Trace File Format

The trace file contains one command per line with the following format:

```
<clock> <command_type> <channel> <rank> <bankgroup> <bank> <row> <column>
```

Example command types include: read, write, activate, precharge, refresh, etc.

Sources: [src/thermal_replay.cc:85-120]()

## Thermal Calculation Process

The `ThermalCalculator` is responsible for tracking power distribution across the DRAM device and calculating the resulting thermal effects.

```mermaid
graph TD
    subgraph "Thermal Calculation Process"
        CMD["Command"]
        LOC["Location Mapping"]
        ENE["Energy Calculation"]
        PMAP["Power Maps"]
        CALC["Thermal Solver"]
        OUT["Temperature Output"]
        
        CMD -->|"Command details"| LOC
        LOC -->|"Physical location"| ENE
        ENE -->|"Energy per grid cell"| PMAP
        PMAP -->|"Power distribution"| CALC
        CALC -->|"Temperature map"| OUT
    end
```

**Diagram: Thermal Calculation Flow**

The thermal calculation involves several key steps:

1. **Location Mapping**: Translating logical memory addresses to physical locations on the die
2. **Energy Calculation**: Determining energy consumption for each command type
3. **Power Distribution**: Accumulating power across the DRAM grid cells
4. **Thermal Solving**: Calculating temperature distribution using thermal conductance models
5. **Output Generation**: Producing statistics and visualization data

Sources: [src/thermal.cc:351-380](), [src/thermal.cc:430-446](), [src/thermal.cc:447-516]()

### Physical Mapping

Memory addresses are mapped to physical locations on the DRAM die based on the configuration parameters. The mapping uses several levels of hierarchy:

1. **Vault Mapping**: For 3D memories like HMC/HBM
2. **Bank Mapping**: Locating banks within the vault/channel
3. **Grid Mapping**: Fine-grained mapping to grid cells within banks

Sources: [src/thermal.cc:238-256](), [src/thermal.cc:258-300](), [src/thermal.cc:302-316](), [src/thermal.cc:317-349]()

### Energy Model

Different command types consume different amounts of energy:

| Command Type | Energy Source |
|--------------|---------------|
| ACTIVATE | act_energy_inc |
| READ/READ_PRECHARGE | read_energy_inc |
| WRITE/WRITE_PRECHARGE | write_energy_inc |
| REFRESH | ref_energy_inc |
| REFRESH_BANK | refb_energy_inc |
| Background | Background energy per rank/channel |

The energy is distributed across the physical locations affected by each command.

Sources: [src/thermal.cc:447-516](), [src/thermal.cc:517-522]()

## Temperature Calculation and Output

Thermal calculations are performed at two levels:

1. **Transient Temperature**: Calculated at regular epoch intervals
2. **Final Temperature**: Calculated at the end of the simulation

```mermaid
flowchart TD
    subgraph "Temperature Calculation"
        PM["Initialize Power Map"]
        TS["Thermal Solver"]
        TMT["Transient Temperature Matrix"]
        FT["Final Temperature Matrix"]
        
        PM -->|"For each epoch"| TS
        TS -->|"Intermediate results"| TMT
        PM -->|"Accumulated power"| TS
        TS -->|"Final results"| FT
    end
    
    subgraph "Output Files"
        TMT --> EMT["epoch_max_temp.csv\n(Layer temperatures per epoch)"]
        TMT --> ET["epoch_temp.csv\n(Detailed temperature distribution)"]
        FT --> FTF["final_temp.csv\n(Final temperature distribution)"]
        BP["Bank positions"] --> BPF["bank_pos.csv\n(Physical bank locations)"]
    end
```

**Diagram: Temperature Calculation and Output Flow**

Sources: [src/thermal.cc:554-582](), [src/thermal.cc:584-623](), [src/thermal.cc:646-674]()

### Output Files

The thermal replay process generates several CSV files:

| File | Description |
|------|-------------|
| epoch_max_temp.csv | Maximum temperature per layer for each epoch |
| epoch_temp.csv | Detailed temperature distribution at each epoch (optional) |
| final_temp.csv | Final temperature distribution across the device |
| bank_pos.csv | Physical locations of banks for visualization |

Sources: [src/thermal.cc:787-829](), [src/thermal.cc:830-866]()

## Command-Line Usage

The Thermal Replay module can be invoked from the command line:

```bash
./thermalreplay -t <trace-file> -c <config-file> -o <output-dir> -r <repeats>
```

Key parameters:
- `-t, --trace-file`: Trace file containing DRAM commands
- `-c, --config-file`: Configuration file for the memory system
- `-o, --output-dir`: Directory for output files (default: "results")
- `-r, --num-repeats`: Number of times to repeat the trace (default: 10)

Sources: [src/thermal_replay.cc:215-254]()

## Integration with DRAMsim3

While Thermal Replay can be used as a standalone tool, it leverages the same configuration system and thermal models as the main DRAMsim3 simulator. This ensures consistency between interactive simulations and thermal replay analysis.

The key difference is that Thermal Replay doesn't simulate the CPU or memory controller logic - it simply replays pre-recorded commands and calculates their thermal effects.

When running a DRAMsim3 simulation, users can generate a command trace that can later be analyzed with Thermal Replay for more detailed thermal analysis or to explore "what-if" scenarios by repeating the trace multiple times.

Sources: [src/thermal_replay.cc:7-20](), [src/thermal_replay.cc:51-82]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/batch_run.py](scripts/batch_run.py)
- [scripts/heatmap.py](scripts/heatmap.py)
- [scripts/parse_config.py](scripts/parse_config.py)

</details>



This document describes the visualization tools available in DRAMsim3 for analyzing and visualizing power and temperature data generated during DRAM simulations. These tools enable users to generate heatmaps and other visual representations to better understand thermal patterns and power distribution across DRAM components. For details about the thermal modeling capabilities that generate this data, see [Thermal Modeling](#8) and [Thermal Replay](#8.1).

## Overview of DRAMsim3 Visualization Support

DRAMsim3 includes Python-based visualization tools primarily focused on thermal and power data visualization. These tools are essential for analyzing the results of thermal simulations and understanding the spatial distribution of power consumption and temperature across DRAM dies, ranks, and banks.

```mermaid
graph TD
    subgraph "Thermal Simulation Process"
        S["Simulation Run"] --> PD["Power Data"]
        PD --> TC["ThermalCalculator"]
        TC --> TD["Temperature Data"]
        PD & TD --> CSV["CSV Output Files"]
        CSV --> VT["Visualization Tools"]
        VT --> HM["Heatmap Visualizations"]
    end
    
    subgraph "Visualization Components"
        HM --> PH["Power Heatmaps"]
        HM --> TH["Temperature Heatmaps"]
        PH & TH --> BO["Bank Overlay Visualization"]
    end
```

Sources: [scripts/heatmap.py:1-223]()

## Heatmap Visualization Tool

The primary visualization tool in DRAMsim3 is the heatmap generator that creates visual representations of power and temperature distributions across DRAM components.

### Architecture

The heatmap visualization tool reads CSV files containing power and temperature data generated by DRAMsim3 simulations and produces color-gradient visualizations that represent the spatial distribution of these metrics.

```mermaid
flowchart TD
    subgraph "Input Files"
        SF["Stats CSV<br>final_power_temperature.csv"] 
        BF["Bank Position CSV<br>bank_position.csv"]
    end
    
    subgraph "Heatmap Script Components"
        DP["Data Processing<br>construct_mesh()"]
        PM["Plot Generation<br>plot_multi_rank_heatmap()"]
        BP["Bank Overlay<br>plot_bank_patch()"]
        SF --> DP
        DP --> PM
        BF --> BP
        BP --> PM
    end
    
    subgraph "Output Files"
        PF["Power Heatmaps<br>fig_power_*.png"]
        TF["Temperature Heatmaps<br>fig_temp_*.png"]
    end
    
    PM --> PF
    PM --> TF
```

Sources: [scripts/heatmap.py:155-193]()

### Data Structure and Processing

The heatmap tool processes two main types of CSV files:

1. **Stats CSV File**: Contains spatial power and temperature data with the following structure:
   - X-coordinate
   - Y-coordinate
   - Z-coordinate (die level)
   - Rank/channel index
   - Power value
   - Temperature value

2. **Bank Position File**: Contains information about the physical positioning of banks:
   - Bank ID
   - Starting X-coordinate
   - Starting Y-coordinate
   - Ending X-coordinate
   - Ending Y-coordinate
   - Z-coordinate (die level)

The core of the data processing is the `construct_mesh()` function, which converts the tabular data into a format suitable for 2D heatmap visualization:

```python
def construct_mesh(df, val_key, xkey="x", ykey="y"):
    """
    Constructs mesh data structure for heatmap plotting from dataframe
    """
    # Creates a 2D grid from X and Y coordinates
    # Maps the value (power or temperature) to each grid position
```

Sources: [scripts/heatmap.py:21-40]()

### Plot Generation

The visualization tool generates two types of plots:

1. **Power Heatmaps**: Display the spatial distribution of power consumption
2. **Temperature Heatmaps**: Display the spatial distribution of temperature

For each die (Z-coordinate), separate figures are generated. Within each figure, subplots are created for different ranks or channels, allowing for comprehensive visualization of the entire memory system.

The tool also overlays bank positions on the heatmaps, making it easier to identify which banks correspond to which temperature and power regions.

Sources: [scripts/heatmap.py:154-193](), [scripts/heatmap.py:102-114]()

### Usage

The heatmap tool can be used in two ways:

1. **With a prefix**: Providing a prefix that identifies both the stats CSV file and the bank position file:
   ```
   python heatmap.py --prefix <simulation_prefix>
   ```

2. **Directly specifying files**: Explicitly providing the paths to both the stats CSV and bank position files:
   ```
   python heatmap.py --stats-csv <path_to_stats_csv> --bank-csv <path_to_bank_csv>
   ```

Sources: [scripts/heatmap.py:195-222]()

## Integration with Simulation Workflow

The visualization tools are designed to work seamlessly with the output of DRAMsim3 thermal simulations. The typical workflow is:

1. Run a DRAMsim3 simulation with thermal modeling enabled
2. Collect output CSV files containing power and temperature data
3. Use the heatmap script to generate visualizations

```mermaid
sequenceDiagram
    participant U as "User"
    participant DS as "DRAMsim3<br>Simulator"
    participant TC as "Thermal<br>Calculator"
    participant HM as "Heatmap<br>Visualization"
    
    U->>DS: Run simulation
    DS->>DS: Process memory requests
    DS->>TC: Calculate power consumption
    TC->>TC: Solve thermal equations
    DS->>U: Generate output files
    Note over DS,U: final_power_temperature.csv<br>bank_position.csv
    U->>HM: Run heatmap.py
    HM->>U: Generate visualization images
    Note over HM,U: fig_power_*.png<br>fig_temp_*.png
```

When running batch simulations, the visualization tools can be automatically integrated into the workflow using the batch run script. This ensures that visualizations are generated for each simulation in the batch.

Sources: [scripts/batch_run.py:1-158](), [scripts/heatmap.py:195-222]()

## Configuration Parsing

The visualization tools interact with DRAMsim3's configuration system to obtain relevant parameters for visualization. The `parse_config.py` script provides utilities for extracting configuration parameters that might be useful for annotating or contextualizing visualizations.

Some of the key configuration parameters that might be relevant for visualization include:

- Protocol type (DDR3, DDR4, etc.)
- DRAM device density
- Page size
- Timing parameters

Sources: [scripts/parse_config.py:1-119]()

## Batch Processing Support

For analyzing multiple simulations, the `batch_run.py` script provides support for running simulations with various configurations and collecting results in a summary format. This can be useful for comparative analysis of power and temperature patterns across different memory configurations.

The batch processing workflow includes:

1. Running simulations with multiple config files
2. Collecting stats CSV files from each simulation
3. Building a summary CSV file with key metrics
4. Optionally generating visualizations for each simulation

Sources: [scripts/batch_run.py:1-158]()

## Example Output

When executed, the heatmap visualization tool generates PNG images showing the power and temperature distributions. For each die (Z-coordinate), two figures are generated:

1. Power heatmap: Shows power consumption distribution with bank overlays
2. Temperature heatmap: Shows temperature distribution with bank overlays

The number of subplots within each figure depends on the number of ranks/channels in the simulated memory system. The tool automatically adjusts the layout based on the number of subplots required.

Each subplot is labeled with information about the die, rank/channel, and whether it represents power or temperature. The bank overlays are numbered to make it easy to identify specific banks.

## Limitations and Future Enhancements

The current visualization tools focus primarily on 2D heatmaps for power and temperature. Potential enhancements could include:

1. Time-series visualizations for dynamic thermal behavior
2. 3D visualizations for multi-die memory systems
3. Interactive visualization tools for exploring the data
4. Integration with other aspects of memory performance beyond thermal characteristics

## Summary

DRAMsim3's visualization tools provide an essential capability for understanding the thermal and power characteristics of simulated memory systems. By generating clear, visual representations of power and temperature distributions, these tools enable researchers and engineers to identify potential thermal hotspots, evaluate cooling solutions, and optimize memory configurations for better thermal performance.

Sources: [scripts/heatmap.py:1-223]()

---

# Page: Build System

# Build System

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



This document provides a detailed overview of the DRAMsim3 build system, explaining how to compile the simulator and describing the various build configurations available. For information about integrating DRAMsim3 with other simulators such as GEM5, SST, and ZSim, please see [Integration with Other Simulators](#9.1).

## Build System Overview

DRAMsim3 primarily uses CMake as its build system, with a minimum required version of 3.0.0. The CMake-based build system provides several advantages, including:

- Cross-platform compatibility
- Flexible configuration options
- Dependency management
- Support for both debug and release builds

For cases where CMake is not available, a basic Makefile is also provided, though it supports only the core functionality.

```mermaid
graph TD
    subgraph "Build System Components"
        CMake["CMakeLists.txt"]
        Makefile["Makefile (alternative)"]
    end

    subgraph "Build Options"
        Release["Release Build (default)"]
        Debug["Debug Build"]
        Thermal["Thermal Module (-DTHERMAL=1)"]
        CmdTrace["Command Trace (-DCMD_TRACE=1)"]
        AddrTrace["Address Trace (-DADDR_TRACE=1)"]
    end

    subgraph "Build Artifacts"
        LibDRAMsim3["libdramsim3.so (shared library)"]
        MainExe["dramsim3main (executable)"]
        TestExe["dramsim3test (tests)"]
        ThermalReplay["thermalreplay (optional)"]
    end

    CMake --> Release
    CMake --> Debug
    CMake --> Thermal
    CMake --> CmdTrace
    CMake --> AddrTrace
    
    Release --> LibDRAMsim3
    Release --> MainExe
    Release --> TestExe
    Debug --> LibDRAMsim3
    Debug --> MainExe
    Debug --> TestExe
    
    Thermal --> ThermalReplay
    Thermal --> LibDRAMsim3
```

Sources: [CMakeLists.txt:1-120]()

## Prerequisites

To build DRAMsim3, you need:

- CMake 3.0.0 or higher
- C++11 compatible compiler
- For thermal modeling (optional):
  - BLAS library
  - OpenMP
  - SuperLU library

## Basic Build Process

The recommended approach is to use out-of-source builds, which keep the build files separate from the source code.

```bash
# Create build directory
mkdir build
cd build

# Configure build
cmake ..

# Compile (using 4 cores)
make -j4
```

This process creates:
1. `libdramsim3.so` - The shared library in the project root directory
2. `dramsim3main` - The main executable in the build directory
3. `dramsim3test` - The test executable (exclude from all, needs to be built separately)

Sources: [README.md:14-42](), [CMakeLists.txt:29-42](), [CMakeLists.txt:90-97]()

## Build Configuration Options

DRAMsim3 supports several build configurations that can be enabled with CMake options:

| Option        | Description                                      | CMake Flag         |
|---------------|--------------------------------------------------|-------------------|
| Build Type    | Sets the build type (Debug/Release)              | `-DCMAKE_BUILD_TYPE=<type>` |
| Thermal       | Enables thermal modeling                        | `-DTHERMAL=1`      |
| Command Trace | Enables command tracing for validation          | `-DCMD_TRACE=1`    |
| Address Trace | Enables address tracing                         | `-DADDR_TRACE=1`   |

Example:
```bash
# Build with thermal module enabled
cmake .. -DTHERMAL=1

# Build with command tracing for validation with Verilog models
cmake .. -DCMD_TRACE=1
```

Sources: [CMakeLists.txt:4-12](), [CMakeLists.txt:44-76]()

## Main Components

```mermaid
classDiagram
    class "CMakeLists.txt" {
        Defines main build configuration
    }
    
    class "libdramsim3.so" {
        DRAMsim3 shared library
        +bankstate
        +channel_state
        +command_queue
        +configuration
        +controller
        +dram_system
        +memory_system
        +etc.
    }
    
    class "dramsim3main" {
        Main executable
        +main.cc
        +cpu.cc
    }
    
    class "dramsim3test" {
        Test executable
        +test_config.cc
        +test_dramsys.cc
        +test_hmcsys.cc
    }
    
    class "External Libraries" {
        Interface libraries
        +inih
        +fmt
        +args
        +json
    }
    
    "CMakeLists.txt" --> "libdramsim3.so" : configures
    "CMakeLists.txt" --> "dramsim3main" : configures
    "CMakeLists.txt" --> "dramsim3test" : configures
    "CMakeLists.txt" --> "External Libraries" : defines
    "libdramsim3.so" ..> "External Libraries" : uses
    "dramsim3main" ..> "libdramsim3.so" : links to
    "dramsim3test" ..> "libdramsim3.so" : links to
```

Sources: [CMakeLists.txt:14-28](), [CMakeLists.txt:29-42](), [CMakeLists.txt:90-97](), [CMakeLists.txt:99-119]()

### 1. DRAMsim3 Library

The core component is the shared library `libdramsim3.so`, which contains all the simulation functionality:

```cpp
add_library(dramsim3 SHARED
    src/bankstate.cc
    src/channel_state.cc
    src/command_queue.cc
    src/common.cc
    src/configuration.cc
    src/controller.cc
    src/dram_system.cc
    src/hmc.cc
    src/refresh.cc
    src/simple_stats.cc
    src/timing.cc
    src/memory_system.cc
)
```

The library includes components for:
- Memory system architecture (memory_system.cc)
- DRAM system implementation (dram_system.cc)
- Memory controller (controller.cc) 
- Command queue and scheduling (command_queue.cc)
- Bank and channel state tracking (bankstate.cc, channel_state.cc)
- Configuration handling (configuration.cc)
- Statistics collection (simple_stats.cc)
- Refresh mechanisms (refresh.cc)
- Hybrid Memory Cube support (hmc.cc)

This library is designed to be used both by the included executable and by external simulators.

Sources: [CMakeLists.txt:29-42](), [CMakeLists.txt:79-87]()

### 2. Main Executable

The `dramsim3main` executable provides a standalone way to run the DRAMsim3 simulator:

```cpp
add_executable(dramsim3main src/main.cc src/cpu.cc)
target_link_libraries(dramsim3main PRIVATE dramsim3 args)
```

It includes:
- A main program loop (main.cc) that handles simulation arguments and time advancement
- CPU models for generating memory requests (cpu.cc)

Sources: [CMakeLists.txt:90-97]()

### 3. Test Executable

The `dramsim3test` executable contains unit tests for the simulator:

```cpp
add_executable(dramsim3test EXCLUDE_FROM_ALL
    tests/test_config.cc
    tests/test_dramsys.cc
    tests/test_hmcsys.cc
)
target_link_libraries(dramsim3test Catch dramsim3)
```

Note that this is excluded from the default build target and must be built explicitly:

```bash
# Build and run tests
make dramsim3test
```

Sources: [CMakeLists.txt:99-119]()

## External Library Dependencies

DRAMsim3 depends on several external libraries, which are included as interface libraries:

| Library | Description | Usage |
|---------|-------------|-------|
| inih    | INI file parser | For reading configuration files |
| fmt     | Formatting library | For output formatting |
| args    | Argument parsing library | For command-line argument handling |
| json    | JSON library | For JSON output of statistics |
| Catch   | Unit testing framework | For test executable |

These libraries are included in the repository as header-only libraries and do not need to be installed separately.

Sources: [CMakeLists.txt:14-28]()

## Thermal Module (Optional)

DRAMsim3 includes an optional thermal modeling component that can be enabled with the `-DTHERMAL=1` CMake option.

When thermal modeling is enabled:

1. Additional dependencies are required:
   - BLAS library
   - OpenMP
   - SuperLU library (must be built separately)

2. Additional source files are compiled:
   - src/thermal.cc
   - src/sp_ienv.c
   - src/thermal_solver.c

3. An additional executable `thermalreplay` is built:
   ```cpp
   add_executable(thermalreplay src/thermal_replay.cc)
   target_link_libraries(thermalreplay dramsim3 inih)
   ```

The thermal module allows simulating the thermal behavior of DRAM systems, which is important for performance and reliability analysis in high-performance scenarios.

Sources: [CMakeLists.txt:44-68]()

## Build Output Configuration

The build process generates several artifacts:

1. The shared library is placed in the project root directory:
   ```cpp
   set_target_properties(dramsim3 PROPERTIES
       LIBRARY_OUTPUT_DIRECTORY ${PROJECT_SOURCE_DIR}
       CXX_STANDARD 11
       CXX_STANDARD_REQUIRED YES
       CXX_EXTENSIONS NO
   )
   ```

2. The main executable and test executable are placed in the build directory.

3. The C++11 standard is required for all components.

Sources: [CMakeLists.txt:82-87](), [CMakeLists.txt:93-97]()

## Runtime Output Configuration

The simulator generates statistics output at runtime. The amount and type of output are controlled by:

1. The `output_level` setting in the configuration file:
   ```ini
   [other]
   output_level = 1
   ```

2. The output formats include:
   - JSON epoch statistics (detailed timestep data)
   - JSON final statistics (summary)
   - Text format statistics

The `SimpleStats` class handles the generation of these statistics, collecting data during simulation and writing them to the appropriate output files.

Sources: [src/simple_stats.cc:107-144](), [configs/LPDDR4_8Gb_x16_2400.ini:65-68](), [configs/GDDR6_8Gb_x16.ini:65-68]()

## Troubleshooting and Common Issues

### SuperLU Dependency for Thermal Module

If building with thermal support (`-DTHERMAL=1`), you need to manually build the SuperLU library:

```bash
# Initialize git submodules to get SuperLU code
git submodule update --init

# Build SuperLU
cd ext/SuperLU_MT_3.1 && make lib
```

### Custom Build Flags

For specialized needs, you can pass additional compiler flags:

```bash
# Example: Add custom flags
cmake .. -DCMAKE_CXX_FLAGS="-fno-omit-frame-pointer -g"
```

### Out-of-Source Build Cleanup

To clean an out-of-source build:

```bash
# Remove build directory
rm -rf build/

# Create new build directory and start fresh
mkdir build
cd build
cmake ..
```

## Conclusion

The DRAMsim3 build system uses CMake to provide a flexible and portable way to compile the simulator. It supports different build configurations, optional components, and integration with other simulators. By using out-of-source builds, the process keeps the source code clean and makes it easy to try different build configurations.

For information about integrating DRAMsim3 with other simulators like GEM5, SST, and ZSim, please refer to the [Integration with Other Simulators](#9.1) wiki page.

---

# Page: Integration with Other Simulators

# Integration with Other Simulators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [configs/GDDR6_8Gb_x16.ini](configs/GDDR6_8Gb_x16.ini)
- [configs/LPDDR4_8Gb_x16_2400.ini](configs/LPDDR4_8Gb_x16_2400.ini)
- [src/memory_system.cc](src/memory_system.cc)
- [src/memory_system.h](src/memory_system.h)

</details>



This page details how to integrate DRAMsim3 with other computer architecture simulators. DRAMsim3 is designed to function as a modular component that can be incorporated into broader simulation frameworks. This document focuses specifically on the integration interfaces and methods for connecting DRAMsim3 with simulators like GEM5, SST, and ZSim.

For information about using DRAMsim3 as a standalone simulator, see [Overview](#1) and [Build System](#9).

## Integration Architecture

DRAMsim3 provides a clean abstraction through the `MemorySystem` class, which serves as the primary interface for integration with other simulators. This design allows host simulators to interact with DRAMsim3 without having to understand the internal details of the DRAM model.

```mermaid
classDiagram
    class "Host Simulator" {
        +Clock Cycle Events
        +Memory Requests
        +Statistics Collection
    }
    
    class "MemorySystem" {
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
        +RegisterCallbacks()
        +PrintStats()
    }
    
    class "BaseDRAMSystem" {
        <<abstract>>
        +ClockTick()
        +AddTransaction()
        +WillAcceptTransaction()
    }
    
    class "JedecDRAMSystem" {
        -Controller[] controllers
        +ClockTick()
    }
    
    class "HMCMemorySystem" {
        -Controller[] controllers
        +ClockTick()
    }
    
    class "Callback Functions" {
        +Read Complete Callback
        +Write Complete Callback
    }
    
    "Host Simulator" --> "MemorySystem" : uses
    "Host Simulator" --> "Callback Functions" : provides
    "MemorySystem" --> "BaseDRAMSystem" : contains
    "BaseDRAMSystem" <|-- "JedecDRAMSystem"
    "BaseDRAMSystem" <|-- "HMCMemorySystem"
    "MemorySystem" --> "Callback Functions" : invokes
```

Sources: [src/memory_system.h](), [src/memory_system.cc]()

## Integration Interface

The `MemorySystem` class provides the following key methods for integration:

| Method | Description |
|--------|-------------|
| `MemorySystem(config_file, output_dir, read_callback, write_callback)` | Constructor that initializes the memory system with specified configuration and callbacks |
| `ClockTick()` | Advances the simulation by one clock cycle |
| `AddTransaction(hex_addr, is_write)` | Adds a new memory transaction (read or write) to the system |
| `WillAcceptTransaction(hex_addr, is_write)` | Checks if the system can accept a new transaction |
| `RegisterCallbacks(read_callback, write_callback)` | Registers callback functions for completed transactions |
| `GetTCK()` | Returns the clock period |
| `GetBusBits()` | Returns the data bus width |
| `GetBurstLength()` | Returns the burst length |
| `GetQueueSize()` | Returns the transaction queue size |
| `PrintStats()` | Outputs statistics |
| `ResetStats()` | Resets statistics counters |

Additionally, a helper function `GetMemorySystem()` is provided for easier integration:

```cpp
MemorySystem* GetMemorySystem(const std::string &config_file, 
                             const std::string &output_dir,
                             std::function<void(uint64_t)> read_callback,
                             std::function<void(uint64_t)> write_callback);
```

Sources: [src/memory_system.h:14-44](), [src/memory_system.cc:3-57]()

## Integration Process Flow

The following diagram illustrates the typical interaction flow between a host simulator and DRAMsim3:

```mermaid
sequenceDiagram
    participant "Host Simulator" as Host
    participant "MemorySystem" as MS
    participant "DRAM System" as DRAM
    participant "Controller" as Ctrl
    
    Note over Host,Ctrl: Initialization Phase
    Host->>MS: Create MemorySystem(config, callbacks)
    MS->>DRAM: Initialize DRAM system
    DRAM->>Ctrl: Initialize controllers
    
    Note over Host,Ctrl: Simulation Phase
    loop For each cycle
        Host->>MS: ClockTick()
        MS->>DRAM: ClockTick()
        DRAM->>Ctrl: ClockTick()
        
        alt Memory request available
            Host->>MS: WillAcceptTransaction(addr, is_write)
            MS->>DRAM: WillAcceptTransaction(addr, is_write)
            DRAM-->>MS: boolean result
            MS-->>Host: boolean result
            
            alt Transaction accepted
                Host->>MS: AddTransaction(addr, is_write)
                MS->>DRAM: AddTransaction(addr, is_write)
            end
        end
        
        alt Transaction completed
            Ctrl->>DRAM: Complete transaction
            DRAM->>MS: Invoke callback
            MS->>Host: Callback(addr)
        end
    end
    
    Note over Host,Ctrl: Finalization Phase
    Host->>MS: PrintStats()
    MS->>DRAM: PrintStats()
```

Sources: [src/memory_system.cc:3-57]()

## Integration with Specific Simulators

### GEM5 Integration

DRAMsim3 can be integrated with GEM5 through a specific memory controller model. 

```mermaid
graph TD
    subgraph "GEM5"
        gem5["gem5 Memory System"] --> dramsim3ctrl["DRAMsim3 Memory Controller"]
    end
    
    subgraph "DRAMsim3"
        dramsim3ctrl --> memsys["MemorySystem"]
        memsys --> config["Configuration"]
        memsys --> dramsys["DRAMSystem"]
        dramsys --> ctrl["Controller"]
    end
    
    gem5 --> params["Command Line Parameters:
    --mem-type=dramsim3
    --dramsim3-ini=CONFIG_FILE.ini"]
```

When integrating with GEM5, you need to:

1. Use a GEM5 fork with DRAMsim3 support: https://github.com/umd-memsys/gem5 (dramsim3 branch)
2. Configure GEM5 to use DRAMsim3 by adding these parameters:
   ```
   --mem-type=dramsim3 --dramsim3-ini=configs/DDR4_4Gb_x4_2133.ini
   ```

Note: The `MemorySystem` class uses pointer members (`config_` and `dram_system_`) to support GEM5 integration, as GEM5 may push the object into containers that invoke copy constructors.

Sources: [src/memory_system.h:33-38](), [README.md:55-56]()

### SST Integration

Integration with Structural Simulation Toolkit (SST) is available through a custom component:

```mermaid
graph TD
    subgraph "SST"
        sst["SST Memory Component"] --> memsys["DRAMsim3 MemorySystem"]
    end
    
    subgraph "DRAMsim3"
        memsys --> dramsys["BaseDRAMSystem"]
        dramsys --> callbacks["Callbacks to SST"]
    end
```

For SST integration, refer to the custom repository: http://git.ece.umd.edu/shangli/sst-elements/tree/dramsim3

Sources: [README.md:83-84]()

### ZSim Integration

ZSim integration follows a similar pattern:

```mermaid
graph TD
    subgraph "ZSim"
        zsim["ZSim Memory Hierarchy"] --> memsys["DRAMsim3 MemorySystem"]
    end
    
    subgraph "DRAMsim3"
        memsys --> dramsys["BaseDRAMSystem"]
        memsys --> config["Configuration"]
    end
    
    zsim <--> callback["Callback Interface"]
    callback --> dramsys
```

For ZSim integration, refer to: http://git.ece.umd.edu/shangli/zsim/tree/master

Sources: [README.md:85]()

## Integration API Example

Below is a simple example of how to integrate DRAMsim3 into a host simulator:

1. Initialize the memory system with appropriate callbacks:

```cpp
// Define callback functions
void ReadDone(uint64_t addr) {
    // Handle read completion
}

void WriteDone(uint64_t addr) {
    // Handle write completion
}

// Create memory system
dramsim3::MemorySystem* memory_system = new dramsim3::MemorySystem(
    "configs/DDR4_8Gb_x8_3200.ini",  // Configuration file
    "results",                       // Output directory
    ReadDone,                        // Read callback function
    WriteDone                        // Write callback function
);
```

2. In the simulation loop:

```cpp
for (uint64_t cycle = 0; cycle < simulation_cycles; cycle++) {
    // Check if memory system will accept a new transaction
    if (has_pending_request && memory_system->WillAcceptTransaction(addr, is_write)) {
        // Add transaction to memory system
        memory_system->AddTransaction(addr, is_write);
    }
    
    // Advance memory system simulation by one cycle
    memory_system->ClockTick();
}

// Print statistics at the end
memory_system->PrintStats();
```

Sources: [src/memory_system.h:14-44](), [src/memory_system.cc:3-57]()

## External C Interface

DRAMsim3 provides a C function for detection by build systems:

```cpp
extern "C" {
    void libdramsim3_is_present(void) { ; }
}
```

This can be used by autoconf's AC_CHECK_LIB to detect the presence of the DRAMsim3 library, facilitating integration into build systems.

Sources: [src/memory_system.cc:60-65]()

## Building as a Library

When building DRAMsim3 for integration with other simulators, you'll want to build it as a shared library:

```bash
mkdir build
cd build
cmake ..
make -j4
```

This process creates `libdramsim3.so` in the project root directory, which can be linked with the host simulator.

Sources: [README.md:16-42]()

## Best Practices for Integration

1. **Initialization**: Always provide proper callback functions to handle completed transactions.
2. **Simulation Loop**: Call `ClockTick()` on every cycle of the host simulator.
3. **Transaction Management**: Always check `WillAcceptTransaction()` before calling `AddTransaction()`.
4. **Configuration**: Use appropriate configuration files for the target memory system.
5. **Statistics**: Call `PrintStats()` at appropriate intervals or at the end of simulation.

By following these guidelines, you can successfully integrate DRAMsim3 with various computer architecture simulators to provide accurate DRAM memory system modeling.