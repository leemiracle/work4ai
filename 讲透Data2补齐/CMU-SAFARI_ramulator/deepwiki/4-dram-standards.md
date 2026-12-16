<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 4 DRAM Standards · fetched 2026-11-22 -->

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

