<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 5 Memory Technologies · fetched 2026-11-22 -->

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

