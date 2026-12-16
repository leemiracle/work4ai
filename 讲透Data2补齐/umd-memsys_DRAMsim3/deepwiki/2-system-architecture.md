<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 2 System Architecture · fetched 2026-11-22 -->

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

