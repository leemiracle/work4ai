<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-boom/riscv-boom · page 1 Introduction to BOOM · fetched 2026-11-19 -->

# Introduction to BOOM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/sections/bibliography/bibliography.bib](docs/sections/bibliography/bibliography.bib)
- [docs/sections/intro-overview/boom.rst](docs/sections/intro-overview/boom.rst)

</details>



This document provides a high-level overview of the Berkeley Out-of-Order Machine (BOOM), its architecture, key features, and implementation details. For information about getting started with BOOM, see [Getting Started](#1.1).

## What is BOOM?

The Berkeley Out-of-Order Machine (BOOM) is a synthesizable and parameterizable open-source RISC-V RV64GC out-of-order core written in the Chisel hardware construction language. Created at the University of California, Berkeley in the Berkeley Architecture Research (BAR) group, BOOM is designed as a high-performance, configurable core for computer architecture research.

BOOM is heavily inspired by commercial out-of-order processors like the MIPS R10000 and the Alpha 21264, utilizing a unified physical register file design (also known as "explicit register renaming").

The current generation of the BOOM microarchitecture (SonicBOOM, or BOOMv3) is performance-competitive with commercial high-performance out-of-order cores, achieving 6.2 CoreMarks/MHz.

Sources: [README.md:3-9](), [docs/sections/intro-overview/boom.rst:1-18]()

## Key Features

| Feature | BOOM |
|---------|------|
| ISA | RISC-V (RV64GCB) |
| Synthesizable | ✓ |
| FPGA | ✓ |
| Parameterized | ✓ |
| IEEE 754 Floating Point | ✓ |
| Atomics | ✓ |
| Caches | ✓ |
| Virtual Memory | ✓ |
| Boots Linux | ✓ |
| Runs SPEC | ✓ |
| CoreMark/MHz | 6.2 |

Sources: [README.md:14-26]()

## System Context

BOOM is not a standalone processor implementation but is designed to be used within the Chipyard SoC generator framework. This integration enables BOOM-based systems to be deployed on both ASIC and FPGA targets, with particular support for AWS F1 FPGAs through FireSim.

```mermaid
graph TB
    subgraph "BOOM Core"
        BOOM_Core["BOOM Core"]
        Frontend["Frontend"]
        Backend["Backend"]
        MemSystem["Memory System"]
        
        BOOM_Core --- Frontend
        BOOM_Core --- Backend
        BOOM_Core --- MemSystem
    end
    
    subgraph "Integration"
        Chipyard["Chipyard SoC Generator"]
        RocketChip["Rocket Chip"]
    end
    
    subgraph "Deployment"
        ASIC["ASIC Flow"]
        FPGA["FPGA (FireSim)"]
        Simulation["Verilator Simulation"]
    end
    
    BOOM_Core --> Chipyard
    RocketChip --> Chipyard
    
    Chipyard --> ASIC
    Chipyard --> FPGA
    Chipyard --> Simulation
```

Sources: [README.md:29-40](), [docs/index.rst:15-24]()

## Architecture Overview

BOOM implements a superscalar, out-of-order execution pipeline with speculative execution. The processor core comprises three main sections: the front-end for instruction fetching and branch prediction, the back-end for out-of-order execution, and the memory system for handling loads and stores.

```mermaid
graph LR
    subgraph "Front-end"
        FetchPC["Fetch PC"]
        BPred["Branch Prediction"]
        ICache["Instruction Cache"]
        FTQ["Fetch Target Queue"]
        Decode["Decode"]
    end

    subgraph "Back-end"
        Rename["Rename"]
        Dispatch["Dispatch"]
        ROB["Reorder Buffer"]
        IssueQ["Issue Queues"]
        ExeUnits["Execution Units"]
        FPU["Floating Point"]
        LSU["Load/Store Unit"]
        Commit["Commit"]
    end

    subgraph "Memory System"
        LDQ["Load Queue"]
        STQ["Store Queue"]
        DTLB["Data TLB"]
        DCache["Data Cache"]
    end

    FetchPC --> BPred
    BPred --> ICache
    ICache --> FTQ
    FTQ --> Decode
    
    Decode --> Rename
    Rename --> Dispatch
    Dispatch --> ROB
    Dispatch --> IssueQ
    IssueQ --> ExeUnits
    IssueQ --> FPU
    IssueQ --> LSU
    ExeUnits --> ROB
    FPU --> ROB
    LSU --> ROB
    ROB --> Commit
    
    LSU --> LDQ
    LSU --> STQ
    LDQ --> DTLB
    STQ --> DTLB
    DTLB --> DCache
```

Sources: [docs/sections/intro-overview/boom.rst:4-9](), [docs/index.rst:60-73]()

## Configurability

One of BOOM's key features is its configurability. The core can be configured in multiple ways to meet different performance/area targets:

- Small BOOM: Minimal configuration for resource-constrained environments
- Medium BOOM: Balanced configuration for general use
- Large BOOM: High-performance configuration
- Mega BOOM: Maximum performance configuration
- Hwacha BOOM: Specialized configuration with vector acceleration

BOOM's configurability is achieved through parameterization in Chisel, allowing for easy adjustment of features such as:

- Pipeline width (fetch, decode, issue, commit)
- Number and type of execution units
- Branch prediction sophistication
- Cache sizes and organization
- Reorder buffer depth

Sources: [README.md:14-27](), [docs/index.rst:43-45]()

## Code Organization

The BOOM codebase is organized around the major components of the processor pipeline. Here's a mapping of architectural components to key code entities:

```mermaid
graph TD
    subgraph "Top-Level Components"
        BoomCore["BoomCore"]
        BoomTile["BoomTile"]
        BoomModule["BoomModule"]
    end
    
    subgraph "Front-End Components"
        FrontEnd["BoomFrontend"]
        FetchBuffer["FetchBuffer"]
        BranchPredictor["BranchPredictor"]
        BTB["BTB"]
        RAS["RAS"]
        TageTable["TageTable"]
        FetchTargetQueue["FetchTargetQueue"]
        PreDecode["PreDecode"]
    end
    
    subgraph "Back-End Components"
        RenameStage["RenameStage"]
        ROB["ROB"]
        Dispatcher["Dispatcher"]
        IssueUnit["IssueUnit"]
        RegisterFile["RegisterFile"]
        ExecutionUnit["ExecutionUnit"]
        ALU["ALU"]
        FPU["FPU"]
        LoadStoreUnit["LoadStoreUnit"]
    end
    
    BoomCore --> FrontEnd
    BoomCore --> RenameStage
    BoomCore --> ROB
    BoomCore --> IssueUnit
    BoomCore --> ExecutionUnit
    BoomCore --> LoadStoreUnit
    
    FrontEnd --> FetchBuffer
    FrontEnd --> BranchPredictor
    FrontEnd --> FetchTargetQueue
    FrontEnd --> PreDecode
    
    BranchPredictor --> BTB
    BranchPredictor --> RAS
    BranchPredictor --> TageTable
    
    IssueUnit --> RegisterFile
    IssueUnit --> ExecutionUnit
    
    ExecutionUnit --> ALU
    ExecutionUnit --> FPU
    
    LoadStoreUnit --> ROB
```

Sources: [docs/index.rst:60-73]()

## Integration with Chipyard

BOOM is designed to work with the Chipyard SoC generator framework, which provides infrastructure for generating complete SoCs around the BOOM core. This integration enables:

1. Comprehensive SoC generation with peripherals and accelerators
2. FPGA deployment through FireSim
3. ASIC implementation through the HAMMER flow
4. Simulation through Verilator

```mermaid
graph TB
    subgraph "User Workflow"
        Config["Configuration Selection"]
        Build["Build Process"]
        Simulate["Simulation"]
        Deploy["Deployment"]
    end
    
    subgraph "Chipyard Framework"
        ChipyardSoCGen["Chipyard SoC Generator"]
        RocketChipGen["Rocket Chip Generator"]
        TestHarness["Test Harness"]
    end
    
    subgraph "BOOM Components"
        BoomCore["BoomCore"]
        BoomConfigs["BOOM Configurations"]
    end
    
    Config --> BoomConfigs
    BoomConfigs --> ChipyardSoCGen
    BoomCore --> RocketChipGen
    RocketChipGen --> ChipyardSoCGen
    ChipyardSoCGen --> TestHarness
    
    Build --> ChipyardSoCGen
    TestHarness --> Simulate
    Simulate --> Deploy
```

Sources: [README.md:29-40](), [docs/index.rst:20-45]()

## Quick Start

While detailed setup instructions are provided in the [Getting Started](#1.1) page, here's a brief overview of how to start using BOOM through Chipyard:

1. Clone the Chipyard repository
2. Initialize submodules
3. Build the RISC-V toolchain
4. Set up environment variables
5. Build a BOOM configuration (e.g., LargeBoomConfig)
6. Run simulation or deploy to target hardware

Sources: [docs/index.rst:18-45]()

## Further Reading

For more information on specific aspects of BOOM, please refer to these related pages:

- For detailed architecture information, see [BOOM Architecture Overview](#2)
- For front-end details, see [Front-end: Branch Prediction and Instruction Fetch](#2.1)
- For back-end details, see [Back-end: Decode and Execution Units](#2.2)
- For memory system details, see [Memory System: Load/Store Unit](#2.3)
- For building and testing information, see [Building and Testing BOOM](#3)

Sources: [docs/index.rst:50-93]()

---

