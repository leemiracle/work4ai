# Page: Introduction to BOOM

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/README.md](.circleci/README.md)
- [.circleci/build-run-csmith-tests.sh](.circleci/build-run-csmith-tests.sh)
- [.circleci/build-toolchains.sh](.circleci/build-toolchains.sh)
- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/create-hash.sh](.circleci/create-hash.sh)
- [.circleci/defaults.sh](.circleci/defaults.sh)
- [.circleci/do-rtl-build.sh](.circleci/do-rtl-build.sh)
- [.circleci/prepare-for-rtl-build.sh](.circleci/prepare-for-rtl-build.sh)
- [.circleci/run-tests.sh](.circleci/run-tests.sh)
- [.gitignore](.gitignore)
- [CHIPYARD.hash](CHIPYARD.hash)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)

</details>



This page guides you through the initial steps to start working with the RISC-V BOOM (Berkeley Out-of-Order Machine) processor. It covers the prerequisites, environment setup, building BOOM through Chipyard, and basic usage instructions. For information about the BOOM architecture itself, see [BOOM Architecture Overview](#2).

## Prerequisites

Before working with BOOM, ensure you have the following prerequisites installed:

- Linux-based operating system (Ubuntu 18.04+ recommended)
- Git
- Java JDK 8 or 11
- Python 3.6+
- C/C++ compiler (GCC)
- SBT or Mill build tool
- Verilator (v4.034+) for RTL simulation

### Required Hardware

For simulation:
- At least 16GB RAM
- Multiple CPU cores (8+ recommended for faster builds)

For FPGA deployment:
- AWS account (for FireSim FPGA-accelerated simulation)

Sources: [README.md:28-41](), [.circleci/defaults.sh:97-105]()

## Development Workflow

The following diagram illustrates the typical development workflow when working with BOOM:

```mermaid
flowchart TD
    A["Clone Chipyard"] --> B["Set up RISC-V Toolchain"]
    B --> C["Configure BOOM"]
    C --> D["Build Simulator"]
    D --> E1["Run Tests"]
    D --> E2["Run Benchmarks"]
    D --> E3["Deploy to FPGA via FireSim"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E1 fill:white,stroke:black
    style E2 fill:white,stroke:black
    style E3 fill:white,stroke:black
```

Sources: [README.md:28-41](), [.circleci/config.yml:1-50]()

## Setting Up The Environment

### 1. Clone Chipyard

BOOM is not a standalone project - it must be used as part of the Chipyard SoC generator framework. Chipyard provides the necessary infrastructure to build and test BOOM.

```bash
git clone https://github.com/ucb-bar/chipyard.git
cd chipyard
```

### 2. Install the RISC-V Toolchain

The RISC-V toolchain is required to compile programs for BOOM and run tests. Chipyard provides a script to build the toolchain:

```bash
# Build the RISC-V toolchain (this may take 1-2 hours)
./scripts/build-toolchains.sh riscv-tools
```

Sources: [.circleci/build-toolchains.sh:19-32](), [.circleci/defaults.sh:109-111]()

### 3. Initialize Chipyard Submodules

Initialize all the necessary submodules in Chipyard:

```bash
./scripts/init-submodules-no-riscv-tools.sh
```

Sources: [.circleci/prepare-for-rtl-build.sh:25-37]()

## BOOM Integration with Chipyard

The following diagram shows how BOOM integrates with Chipyard and the surrounding ecosystem:

```mermaid
graph TB
    subgraph "User Environment"
        BOOM["BOOM Repository"]
        Chipyard["Chipyard SoC Generator"]
        RiscvTools["RISC-V Toolchain"]
    end
    
    subgraph "Build System"
        SBT["SBT/Mill Build"]
        Chisel["Chisel HDL (v6.5.0)"]
        Verilator["Verilator Simulation"]
    end
    
    subgraph "Deployment Options"
        VCS["VCS Simulation"]
        FireSim["FireSim FPGA Simulation"]
    end
    
    BOOM --> Chipyard
    RiscvTools --> Chipyard
    Chipyard --> SBT
    SBT --> Chisel
    SBT --> Verilator
    Chipyard --> VCS
    Chipyard --> FireSim
    
    style BOOM fill:white,stroke:black
    style Chipyard fill:white,stroke:black
    style RiscvTools fill:white,stroke:black
    style SBT fill:white,stroke:black
    style Chisel fill:white,stroke:black
    style Verilator fill:white,stroke:black
    style VCS fill:white,stroke:black
    style FireSim fill:white,stroke:black
```

Sources: [README.md:28-40](), [build.sbt:1-36](), [build.sc:1-36]()

## Building BOOM

To build BOOM with Chipyard, follow these steps:

### 1. Configure Your BOOM Variant

BOOM offers several configurations with different performance characteristics:

| Configuration | Description | Features |
|---------------|-------------|----------|
| `SmallBoomConfig` | Minimal configuration | 2-wide, small ROB, small caches |
| `MediumBoomConfig` | Balanced configuration | 3-wide, medium ROB, balanced resources |
| `LargeBoomConfig` | Performance-oriented | 4-wide, large ROB, larger caches |
| `MegaBoomConfig` | Maximum performance | 5-wide, very large ROB, large caches |
| `SmallRV32BoomConfig` | 32-bit variant | 2-wide, RV32GC ISA |
| `HwachaLargeBoomConfig` | Vector acceleration | Large BOOM with Hwacha vector unit |

Sources: [.circleci/defaults.sh:142-148](), [.circleci/config.yml:212-244]()

### 2. Build the Verilator Simulator

Navigate to Chipyard's Verilator simulation directory and build your chosen configuration:

```bash
cd sims/verilator
make CONFIG=MediumBoomConfig
```

This generates a Verilator-based simulator in the `generated-src` directory.

Sources: [.circleci/do-rtl-build.sh:1-57](), [.circleci/defaults.sh:113-114]()

## Running Tests

Chipyard provides several options for testing BOOM:

### RISC-V ISA Tests

Run the official RISC-V ISA test suite to verify basic functionality:

```bash
cd sims/verilator
# Run assembly tests
make run-asm-tests-fast
# Run benchmark tests
make run-bmark-tests-fast
```

Sources: [.circleci/run-tests.sh:18-29](), [.circleci/config.yml:254-313]()

### Random Instruction Testing (Csmith)

BOOM also supports random instruction testing through the Csmith tool:

```bash
cd boom/util/csmith
./install-csmith.sh
./run-csmith.sh --sim ../../sims/verilator/simulator-chipyard-MediumBoomConfig --run 50
```

Sources: [.circleci/build-run-csmith-tests.sh:1-28]()

## FPGA Simulation with FireSim

For FPGA-accelerated simulation, BOOM integrates with FireSim on AWS EC2 F1 instances:

```mermaid
flowchart LR
    A["BOOM Configuration"] --> B["Chipyard"]
    B --> C["FireSim Manager"]
    C --> D["AWS F1 Instance"]
    D --> E["FPGA Simulation"]
    E --> F["Linux Boot/Benchmarks"]
    
    style A fill:white,stroke:black
    style B fill:white,stroke:black
    style C fill:white,stroke:black
    style D fill:white,stroke:black
    style E fill:white,stroke:black
    style F fill:white,stroke:black
```

To set up FireSim for BOOM:

1. Follow the Chipyard FireSim setup instructions to configure AWS credentials
2. Build a BOOM configuration for FireSim:
   ```bash
   cd sims/firesim
   make TARGET_CONFIG=LargeBoomConfig
   ```
3. Launch the simulation following FireSim documentation

Sources: [.circleci/config.yml:362-396](), [README.md:38-40]()

## Troubleshooting Common Issues

### Build Failures

If build fails with memory errors:
- Increase JVM memory allocation: `export JAVA_OPTS="-Xmx16G -Xss8M"`
- Reduce parallel jobs: `make CONFIG=MediumBoomConfig -j4`

Sources: [.circleci/defaults.sh:114-115]()

### Toolchain Issues

If you encounter errors related to the RISC-V toolchain:
- Verify that `RISCV` environment variable is set correctly
- Ensure the toolchain binaries are in your `PATH`

```bash
export RISCV=/path/to/riscv/toolchain
export PATH=$RISCV/bin:$PATH
```

Sources: [.circleci/run-tests.sh:51-53]()

## Next Steps

After successfully setting up and building BOOM, you may want to:

1. Explore the BOOM architecture in more detail - see [BOOM Architecture Overview](#2)
2. Learn about the front-end design - see [Front-end: Branch Prediction and Instruction Fetch](#2.1)
3. Understand the back-end implementation - see [Back-end: Decode and Execution Units](#2.2)
4. Experiment with different configuration parameters - see [Configuration Parameters](#2.5)
5. Learn how to modify or extend BOOM - see [Developer Guide](#4)

Sources: [README.md:41-44]()

---

# Page: BOOM Architecture Overview

# BOOM Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/sections/bibliography/bibliography.bib](docs/sections/bibliography/bibliography.bib)
- [docs/sections/decode-stage.rst](docs/sections/decode-stage.rst)
- [docs/sections/execution-stages.rst](docs/sections/execution-stages.rst)
- [docs/sections/future-work.rst](docs/sections/future-work.rst)
- [docs/sections/intro-overview/boom.rst](docs/sections/intro-overview/boom.rst)
- [docs/sections/issue-units.rst](docs/sections/issue-units.rst)
- [docs/sections/load-store-unit.rst](docs/sections/load-store-unit.rst)
- [docs/sections/memory-system.rst](docs/sections/memory-system.rst)
- [docs/sections/physical-realization.rst](docs/sections/physical-realization.rst)
- [docs/sections/reg-file-bypass-network.rst](docs/sections/reg-file-bypass-network.rst)
- [docs/sections/rename-stage.rst](docs/sections/rename-stage.rst)
- [docs/sections/reorder-buffer.rst](docs/sections/reorder-buffer.rst)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)

</details>



This page provides a comprehensive overview of the Berkeley Out-of-Order Machine (BOOM) architecture, focusing on its core components, pipeline structure, and execution model. For information on setting up and using BOOM, see [Getting Started](#1.1), and for detailed information on individual components, refer to their respective pages.

## Architecture Philosophy

BOOM is a superscalar, out-of-order RISC-V processor implemented in the Chisel hardware construction language. Its design is heavily inspired by the MIPS R10000 and Alpha 21264 processors, following a unified physical register file design (also known as "explicit register renaming").

BOOM is designed as a parameterizable generator, meaning it can produce a range of processors with different performance characteristics based on configuration settings. This allows for a spectrum of designs from small, low-power cores to high-performance superscalar implementations.

Sources: [docs/sections/intro-overview/boom.rst:1-22](docs/sections/intro-overview/boom.rst:1-22), [src/main/scala/v4/common/parameters.scala:22-127]()

## Pipeline Overview

The BOOM pipeline consists of the following conceptual stages:

- **if0-if4**: Instruction Fetch stages (next-PC selection, I$ access, instruction return, fetch buffer enqueue, BPD redirect)
- **dec**: Decode
- **ren**: Rename1
- **dis**: Rename2/Dispatch
- **iss**: Issue
- **rrd**: Register Read
- **exe**: Execute
- **mem**: Memory
- **sxt**: Sign-extend
- **wb**: Writeback
- **com**: Commit

Instructions flow through these stages, with the front-end handling instruction fetch and decode, and the back-end handling execution and commit.

```mermaid
graph LR
    subgraph "Front-end"
        if0["Fetch"] --> if1["I-Cache"]
        if1 --> if2["Fetch Buffer"]
        if2 --> dec["Decode"]
    end
    subgraph "Back-end"
        dec --> ren["Rename"]
        ren --> dis["Dispatch"]
        dis --> iss["Issue"]
        iss --> rrd["Register Read"]
        rrd --> exe["Execute"]
        exe --> wb["Writeback"]
        wb --> com["Commit"]
    end
    
    subgraph "Memory System"
        exe --> mem["Memory"]
        mem --> wb
    end
    
    subgraph "ROB"
        dis --> rob["Reorder Buffer"]
        rob --> com
    end
```

Sources: [src/main/scala/v4/exu/core.scala:11-27](), [docs/sections/execution-stages.rst:1-21]()

## Core Components

The BOOM processor consists of several key components that work together to implement out-of-order execution while maintaining the illusion of in-order execution to the programmer.

```mermaid
graph TB
    subgraph "BOOM Core Architecture"
        frontend["Front-end (IFU)"]
        backend["Back-end"]
        rob["Reorder Buffer (ROB)"]
        lsu["Load/Store Unit (LSU)"]
        FPU["Floating Point Units"]
        
        frontend --> backend
        backend --> rob
        backend --> lsu
        backend --> FPU
        rob --> lsu
    end
    
    subgraph "Front-end"
        BPU["Branch Prediction Unit"]
        ftq["Fetch Target Queue (FTQ)"]
        fetchbuf["Fetch Buffer"]
        decode["Decode Units"]
        
        frontend --> BPU
        frontend --> ftq
        frontend --> fetchbuf
        fetchbuf --> decode
    end
    
    subgraph "Back-end"
        rename["Rename Stage"]
        dispatch["Dispatch"]
        issueunits["Issue Units"]
        exeunits["Execution Units"]
        regfile["Register Files"]
        bypass["Bypass Network"]
        
        backend --> rename
        rename --> dispatch
        dispatch --> issueunits
        issueunits --> exeunits
        exeunits --> regfile
        exeunits --> bypass
        bypass --> exeunits
    end
```

Sources: [src/main/scala/v4/exu/core.scala:72-176]()

## Execution Units

BOOM provides a flexible architecture with different types of execution units:

1. **ALU Execution Units**: Handle basic arithmetic and logical operations
2. **Memory Execution Units**: Handle load and store address generation and data handling
3. **Unique Execution Unit**: Handles special operations like CSR, RoCC, multiply, and divide
4. **FP Pipeline**: Contains floating-point execution units

These execution units connect to the issue units, which schedule instructions when their operands are ready.

```mermaid
graph TD
    subgraph "Execution Units"
        ALUs["ALU Execution Units"]
        MEMs["Memory Execution Units"]
        UNQ["Unique Execution Unit"]
        FP["FP Pipeline"]
    end
    
    subgraph "Issue Units"
        alu_issue["ALU Issue Unit"]
        mem_issue["Memory Issue Unit"]
        unq_issue["Unique Issue Unit"]
        fp_issue["FP Issue Unit"]
    end
    
    alu_issue --> ALUs
    mem_issue --> MEMs
    unq_issue --> UNQ
    fp_issue --> FP
    
    subgraph "Register Files"
        irf["Integer Register File"]
        frf["FP Register File"]
        prf["Predicate Register File"]
        immrf["Immediate Register File"]
        brf["Branch Register File"]
    end
    
    ALUs --> irf
    MEMs --> irf
    MEMs --> frf
    UNQ --> irf
    FP --> frf
```

Sources: [src/main/scala/v4/exu/core.scala:74-100](), [src/main/scala/v4/exu/fp-pipeline.scala:58-84]()

## Reorder Buffer (ROB)

The Reorder Buffer (ROB) is a critical component that provides the illusion of in-order execution while allowing instructions to execute out-of-order. It tracks all in-flight instructions and ensures they commit in program order.

The ROB operates as follows:
- Instructions are dispatched to the ROB after renaming
- As instructions finish execution, they mark themselves as "not busy"
- Instructions at the head of the ROB that are "not busy" can commit
- Exceptions and flushes are handled when they reach the head of the ROB
- The ROB implementation is organized as a circular buffer with multiple banks to support superscalar operation

```mermaid
graph TD
    subgraph "Reorder Buffer Operation"
        dispatch["Dispatch"] --> rob["ROB Entries"]
        rob --> wb["Writeback (Mark Not Busy)"]
        wb --> commit["Commit"]
        commit --> free["Free Physical Registers"]
        
        exception["Exception Detection"] --> flush["Flush Pipeline"]
        rob --> exception
    end
    
    subgraph "ROB Structure"
        head["Commit Head"]
        tail["Dispatch Tail"]
        entries["ROB Entries (Banks x Rows)"]
        
        head --> entries
        entries --> tail
    end
```

Sources: [docs/sections/reorder-buffer.rst:6-24](), [docs/sections/reorder-buffer.rst:30-47]()

## Rename Stage

The Rename Stage maps logical registers (ISA registers) to physical registers to eliminate false dependencies (WAW and WAR hazards). BOOM uses an explicit renaming design with separate Rename Map Tables for integer and floating-point registers.

Key components include:
- **Rename Map Tables**: Track mapping from logical to physical registers
- **Free List**: Tracks available physical registers
- **Busy Table**: Tracks which physical registers have pending writes

```mermaid
graph LR
    subgraph "Rename Stage"
        LogicalRegs["Logical Registers (ISA)"]
        MapTable["Rename Map Tables"]
        PhysicalRegs["Physical Registers"]
        FreeList["Free List"]
        BusyTable["Busy Table"]
        
        LogicalRegs --> MapTable
        MapTable --> PhysicalRegs
        FreeList --> MapTable
        PhysicalRegs --> BusyTable
    end
    
    subgraph "Components"
        rename_stage["RenameStage (Integer)"]
        fp_rename_stage["RenameStage (FP)"]
        pred_rename_stage["PredRenameStage"]
        imm_rename_stage["ImmRenameStage"]
    end
```

Sources: [docs/sections/rename-stage.rst:1-6](), [src/main/scala/v4/exu/core.scala:117-121]()

## Issue Units

Issue Units hold dispatched micro-ops (uops) that are waiting for their operands to become ready. When all operands are ready, the instruction requests to be issued, and the issue select logic chooses which instructions to execute on each cycle.

BOOM uses split issue queues for different types of instructions:
- Integer Issue Queue
- Floating Point Issue Queue
- Memory Issue Queue
- Unique (Special Operations) Issue Queue

```mermaid
graph TB
    subgraph "Issue Units Structure"
        dis["Dispatch"] --> issueQ["Issue Queues"]
        issueQ --> selectLogic["Issue Select Logic"]
        selectLogic --> exeUnits["Execution Units"]
        
        wakeup["Wakeup Logic"] --> issueQ
    end
    
    subgraph "Issue Queue Types"
        intQ["Integer Queue"]
        fpQ["FP Queue"]
        memQ["Memory Queue"]
        unqQ["Unique Ops Queue"]
    end
    
    issueQ --> intQ
    issueQ --> fpQ
    issueQ --> memQ
    issueQ --> unqQ
```

Sources: [docs/sections/issue-units.rst:1-21](), [src/main/scala/v4/exu/core.scala:123-126]()

## Load/Store Unit

The Load/Store Unit (LSU) manages memory operations, including:
- Load Queue (LDQ): Tracks in-flight loads
- Store Queue (STQ): Tracks in-flight stores
- Memory ordering enforcement
- Store-to-load forwarding

Memory operations are tracked and executed carefully to maintain proper ordering as required by the RISC-V memory model (RVWMO).

```mermaid
graph TB
    subgraph "Load/Store Unit"
        ldq["Load Queue (LDQ)"]
        stq["Store Queue (STQ)"]
        memOps["Memory Ops"]
        
        memOps --> ldq
        memOps --> stq
        ldq --> dcache["Data Cache"]
        stq --> dcache
    end
    
    subgraph "Address Generation"
        agen["Address Generation"]
        dgen["Data Generation"]
        
        agen --> ldq
        agen --> stq
        dgen --> stq
    end
```

Sources: [docs/sections/load-store-unit.rst:1-27](), [src/main/scala/v4/exu/core.scala:250-264]()

## Configuration and Parameterization

BOOM is highly configurable through a set of parameters that affect its performance, power, and area. Key parameters include:

- **fetchWidth**: Width of the front-end (instructions fetched per cycle)
- **decodeWidth**: Number of instructions decoded per cycle
- **numRobEntries**: Size of the reorder buffer
- **issueParams**: Configuration of issue units (width, entries, type)
- **numIntPhysRegisters** and **numFpPhysRegisters**: Number of physical registers
- **maxBrCount**: Maximum number of inflight branches
- **enableBranchPrediction**: Enable/disable branch prediction

These parameters allow customizing the processor for different performance/power targets, from small embedded cores to high-performance server processors.

The code defines several standard configurations like Small, Medium, Large, and Mega BOOM.

```mermaid
graph LR
    subgraph "Configuration Parameters"
        FetchWidth["fetchWidth"]
        DecodeWidth["decodeWidth"]
        ROBEntries["numRobEntries"]
        PhysRegs["numIntPhysRegisters / numFpPhysRegisters"]
        IssueParams["issueParams"]
        BrCount["maxBrCount"]
    end
    
    subgraph "Standard Configurations"
        SmallBoom["Small BOOM"]
        MediumBoom["Medium BOOM"]
        LargeBoom["Large BOOM"]
        MegaBoom["Mega BOOM"]
    end
    
    FetchWidth --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    DecodeWidth --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    ROBEntries --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    PhysRegs --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    IssueParams --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
    BrCount --> SmallBoom & MediumBoom & LargeBoom & MegaBoom
```

Sources: [src/main/scala/v4/common/parameters.scala:25-127](), [src/main/scala/v4/common/parameters.scala:191-368]()

## Floating Point Support

BOOM includes comprehensive floating-point support through its FP pipeline. The floating-point execution units include:

- FP arithmetic operations
- FP multiply/add (FMA)
- FP divide/square root (if enabled)
- FP-to-Int and Int-to-FP conversion

The FP pipeline is integrated with the rest of the processor, sharing the load/store unit for memory operations and providing conversion to/from integer registers.

```mermaid
graph TB
    subgraph "FP Pipeline"
        fp_issue["FP Issue Unit"]
        fp_exe["FP Execution Units"]
        fp_rf["FP Register File"]
        
        fp_issue --> fp_exe
        fp_exe --> fp_rf
        fp_rf --> fp_exe
    end
    
    subgraph "FP Execution Units"
        fpArith["FP Arithmetic"]
        fpMulAdd["FP Multiply/Add"]
        fpDivSqrt["FP Divide/Sqrt"]
        fpConv["FP Conversion"]
    end
    
    fp_exe --> fpArith
    fp_exe --> fpMulAdd
    fp_exe --> fpDivSqrt
    fp_exe --> fpConv
```

Sources: [src/main/scala/v4/exu/fp-pipeline.scala:27-83](), [docs/sections/execution-stages.rst:176-197]()

## Branch Prediction and Speculation

BOOM uses a sophisticated branch prediction system to speculatively execute instructions beyond branches. Key components include:

- Branch predictor banks (configurable)
- Global history tracking
- Return address stack
- Fetch target queue (FTQ)
- Branch tags for tracking speculative instructions

When a branch is resolved, its result is broadcast to all in-flight instructions. If the branch was mispredicted, the pipeline is flushed and fetch redirected to the correct path.

```mermaid
graph TB
    subgraph "Branch Prediction"
        bpu["Branch Prediction Unit"]
        gHist["Global History"]
        ras["Return Address Stack"]
        ftq["Fetch Target Queue"]
        
        bpu --> gHist
        bpu --> ras
        bpu --> ftq
    end
    
    subgraph "Branch Resolution"
        brUnit["Branch Unit"]
        brMask["Branch Masks"]
        brTag["Branch Tags"]
        
        brUnit --> brMask
        brUnit --> brTag
        brUnit --> redirect["Redirect Logic"]
    end
```

Sources: [src/main/scala/v4/exu/core.scala:203-235](), [docs/sections/execution-stages.rst:128-163]()

## Memory Consistency Model

BOOM implements the RISC-V Weak Memory Ordering (RVWMO) memory consistency model. Key aspects include:

- Loads can execute before older stores (Write -> Read reordering)
- Loads to the same address appear in order (Read -> Read ordering)
- A thread can read its own writes early (store-to-load forwarding)

The LSU enforces this model by detecting and handling memory ordering failures when needed.

Sources: [docs/sections/load-store-unit.rst:76-101]()

---

# Page: Front-end: Branch Prediction and Instruction Fetch

# Front-end: Branch Prediction and Instruction Fetch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/index.rst](docs/index.rst)
- [docs/sections/bibliography/bibliography.bib](docs/sections/bibliography/bibliography.bib)
- [docs/sections/branch-prediction/backing-predictor.rst](docs/sections/branch-prediction/backing-predictor.rst)
- [docs/sections/branch-prediction/index.rst](docs/sections/branch-prediction/index.rst)
- [docs/sections/branch-prediction/nl-predictor.rst](docs/sections/branch-prediction/nl-predictor.rst)
- [docs/sections/instruction-fetch-stage.rst](docs/sections/instruction-fetch-stage.rst)
- [docs/sections/intro-overview/boom-pipeline.rst](docs/sections/intro-overview/boom-pipeline.rst)
- [docs/sections/intro-overview/boom.rst](docs/sections/intro-overview/boom.rst)
- [docs/sections/terminology.rst](docs/sections/terminology.rst)

</details>



## Purpose and Scope

This document describes the front-end of the BOOM processor, focusing on the instruction fetch mechanism and branch prediction components. The front-end is responsible for fetching instructions from memory and predicting branches to maintain a continuous flow of instructions to the execution pipeline. For information about the decode stage and execution units, see [Back-end: Decode and Execution Units](#2.2). For details on the reorder buffer and commit process, see [Reorder Buffer and Commit](#2.4).

## Front-end Overview

The BOOM front-end fetches instructions and makes branch predictions to direct the instruction stream. The front-end runs through multiple fetch stages (F0-F4) and uses a two-level branch prediction scheme consisting of a fast Next-Line Predictor (NLP) and a more accurate but slower Backing Predictor (BPD).

```mermaid
graph TB
    subgraph "Front-end"
        FetchPC["Fetch PC"]
        NLP["Next-Line Predictor (NLP)"]
        BPD["Backing Predictor (BPD)"]
        ICache["Instruction Cache"]
        FetchBuffer["Fetch Buffer"]
        FTQ["Fetch Target Queue (FTQ)"]
    end

    subgraph "Branch Prediction Components"
        subgraph "Next-Line Predictor"
            BTB["Branch Target Buffer"]
            BIM["Bi-Modal Table"]
            RAS["Return Address Stack"]
        end
        
        subgraph "Backing Predictors"
            GShare["GShare Predictor"]
            TAGE["TAGE Predictor"]
            Base["Base-Only Predictor"]
            Null["Null Predictor"]
        end
    end
    
    subgraph "Back-end"
        Decode["Decode"]
        BranchUnit["Branch Unit"]
        ROB["Reorder Buffer"]
    end
    
    FetchPC --> NLP
    FetchPC --> BPD
    NLP --> ICache
    BTB --> NLP
    BIM --> NLP
    RAS --> NLP
    ICache --> FetchBuffer
    BPD --> FTQ
    FetchBuffer --> Decode
    FTQ --> Decode
    BranchUnit --> FetchPC
    
    GShare --> BPD
    TAGE --> BPD
    Base --> BPD
    Null --> BPD
    
    BranchUnit -.-> FTQ
    ROB -.-> FTQ
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/index.rst](), [docs/sections/instruction-fetch-stage.rst](), [docs/sections/branch-prediction/backing-predictor.rst]()

## Fetch Pipeline 

The front-end fetch pipeline consists of multiple stages that work together to fetch instructions and predict branches:

```mermaid
sequenceDiagram
    participant F0 as "F0 (PC Gen)"
    participant F1 as "F1 (ICache Access)"
    participant F2 as "F2 (ICache Response)" 
    participant F3 as "F3 (Fetch Buffer)"
    participant F4 as "F4 (Decode/Redirect)"
    participant BE as "Back-end"
    
    F0->>F1: Send Next PC
    F0->>F1: Access NLP
    F1->>F2: Access I-Cache
    F1->>F2: Initiate BPD lookup
    F2->>F3: Receive instructions
    F2->>F3: Continue BPD lookup
    F3->>F4: Enqueue into Fetch Buffer
    F3->>F4: Store prediction in FTQ
    F4->>BE: Decode & send to Back-end
    F4-->>F0: Redirect on BPD prediction
    BE-->>F0: Redirect on misprediction
```

Sources: [docs/sections/instruction-fetch-stage.rst](), [docs/sections/branch-prediction/backing-predictor.rst]()

## Instruction Fetch Mechanism

The front-end retrieves instructions from the instruction cache and passes them to the back-end for execution. A Fetch Packet contains a group of instructions along with metadata such as a valid mask and branch prediction information.

### I-Cache

BOOM uses the I-Cache from the Rocket core, which is a virtually indexed, physically tagged set-associative cache. The I-Cache reads out a fixed number of bytes aligned to a boundary and stores them in a register. The I-Cache has some limitations:
- Does not support fetching across cache lines
- Does not support unaligned fetches relative to the superscalar fetch address
- Does not support hit-under-miss operation

Sources: [docs/sections/instruction-fetch-stage.rst]()

### Fetch Buffer

The Fetch Buffer decouples the front-end from the back-end by buffering Fetch Packets coming from the I-Cache. It is a parameterizable FIFO queue that can be configured as a "flow-through" queue, allowing entries being enqueued to be immediately dequeued if the queue is empty and the consumer is requesting.

Sources: [docs/sections/instruction-fetch-stage.rst]()

### Fetch Target Queue (FTQ)

The FTQ holds the PC and branch prediction information for each Fetch Packet. This information is used by the back-end for branch resolution and predictor updates. Key features of the FTQ include:

- Maintains a record of all inflight branch predictions
- Each entry corresponds to one Fetch cycle
- Stores predictor-specific data needed for later updates
- Deallocated when the last instruction in a Fetch Packet is committed
- Used to update branch predictors during the Commit stage

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

### Handling Compressed Instructions

BOOM supports the RISC-V Compressed ISA extension (RVC), which allows 16-bit encodings of common instructions. Implementation details include:

- 32-bit instructions have no alignment requirement and can start on half-word boundaries
- The front-end maintains state to handle instructions that cross fetch boundaries
- F3 stage tracks the trailing 16-bit, PC, and instruction boundaries of the last Fetch Packet
- Predecode determines instruction start addresses and creates appropriate masks
- The Fetch Buffer compacts away invalid or misaligned instructions

Sources: [docs/sections/instruction-fetch-stage.rst]()

## Branch Prediction Hierarchy

BOOM uses a two-level branch prediction scheme:

1. **Next-Line Predictor (NLP)**: Fast, first-level predictor that makes quick predictions to redirect the front-end in the same cycle
2. **Backing Predictor (BPD)**: More complex and accurate predictor that makes predictions that can override the NLP

```mermaid
graph TD
    subgraph "Next-Line Predictor (NLP)"
        BTB["Branch Target Buffer (BTB)"]
        BIM["Bi-Modal Table (BIM)"]
        RAS["Return Address Stack (RAS)"]
    end
    
    subgraph "Backing Predictor (BPD)"
        AbstractPredictor["Abstract Branch Predictor"]
        GShare["GShare"]
        TAGE["TAGE"]
        OtherPred["Other Predictors"]
    end
    
    subgraph "Prediction Flow"
        FetchPC["Fetch PC"]
        Prediction["Final Prediction"]
        FTQ["Fetch Target Queue"]
        BranchRename["Branch Rename Snapshot"]
        Execute["Execute Stage"]
        Commit["Commit Stage"]
    end
    
    FetchPC --> BTB
    FetchPC --> AbstractPredictor
    BTB --> BIM
    BTB --> RAS
    
    BTB --> Prediction
    BIM --> Prediction
    RAS --> Prediction
    AbstractPredictor --> Prediction
    
    AbstractPredictor --> GShare
    AbstractPredictor --> TAGE
    AbstractPredictor --> OtherPred
    
    Prediction --> FTQ
    Prediction --> BranchRename
    
    Execute -.-> BranchRename
    Commit -.-> FTQ
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/index.rst](), [docs/sections/branch-prediction/backing-predictor.rst](), [docs/sections/branch-prediction/nl-predictor.rst]()

## Next-Line Predictor (NLP)

The NLP is a fast, first-level predictor that makes quick predictions to redirect the front-end in the same cycle. It consists of three main components:

1. **Branch Target Buffer (BTB)**: A fully-associative table that stores branch targets
2. **Bi-Modal Table (BIM)**: Provides hysteresis bits for taken/not-taken decisions
3. **Return Address Stack (RAS)**: Manages function call/return prediction

### NLP Prediction Process

1. The Fetch PC is used to search for a matching BTB entry
2. If a hit occurs, the BTB entry identifies which instruction in the Fetch Packet is a control flow instruction
3. For branch instructions, the BIM determines if the branch is taken or not
4. For return instructions, the RAS provides the predicted return address
5. For jump instructions, the BTB entry directly provides the target

```mermaid
graph TD
    FetchPC["Fetch PC"] --> BTB["BTB Lookup"]
    BTB --> Hit{"BTB Hit?"}
    Hit -->|"Yes"| InstrType{"Instruction Type"}
    Hit -->|"No"| NoRedirect["No Redirect (Next Line)"]
    
    InstrType -->|"Branch"| BIM["Check BIM"]
    InstrType -->|"Jump"| BTBTarget["Use BTB Target"]
    InstrType -->|"Return"| RAS["Use RAS Target"]
    
    BIM --> Taken{"Taken?"}
    Taken -->|"Yes"| BTBTarget
    Taken -->|"No"| NoRedirect
    
    BTBTarget --> RedirectPC["Redirect Fetch PC"]
    RAS --> RedirectPC
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/nl-predictor.rst]()

### NLP Updates

- **BTB Updates**: Updated when the front-end is redirected to take a branch or jump by either the Branch Unit or the BPD
- **RAS Updates**: Updated during the Fetch stages after instructions in the Fetch Packet are decoded
- **BIM Updates**: Updated with the actual branch outcome

Sources: [docs/sections/branch-prediction/nl-predictor.rst]()

## Backing Predictor (BPD)

The BPD is a more complex and accurate predictor that makes taken/not-taken predictions. Unlike the NLP, the BPD does not predict branch targets but relies on other components (like the BTB) for target information.

### BPD Architecture

The BPD is implemented as an abstract class (`BranchPredictor`) that can be extended with different prediction algorithms:

1. **GShare Predictor**: Uses global history XORed with PC to index into a table of 2-bit counters
2. **TAGE Predictor**: Uses multiple tables with different history lengths for more accurate prediction
3. **Base-Only Predictor**: Uses the BTB's BIM to make predictions
4. **Null Predictor**: Always predicts "not taken" (used when no BPD is desired)
5. **Random Predictor**: Uses an LFSR to make random predictions (useful for testing)

```mermaid
graph TD
    subgraph "Abstract BranchPredictor Class"
        GHR["Global History Register"]
        OSHistory["OS-aware History"]
        Prediction["Prediction Logic"]
        Update["Update Logic"]
    end
    
    subgraph "Implemented Predictors"
        GShare["GShare Predictor"]
        TAGE["TAGE Predictor"]
        Base["Base-Only Predictor"]
        Null["Null Predictor"]
        Random["Random Predictor"]
    end
    
    GShare --> GHR
    TAGE --> GHR
    TAGE --> OSHistory
    Base --> GHR
    Random --> Prediction
    
    GShare --> TwoBitCounter["Two-bit Counter Tables"]
    TAGE --> TAGETables["TAGE Tables with Tags"]
    
    TwoBitCounter --> PBits["P-bits (Prediction)"]
    TwoBitCounter --> HBits["H-bits (Hysteresis)"]
    
    TAGETables --> UseCounter["Usefulness Counters"]
    TAGETables --> TagHash["Tag Hash"]
    TAGETables --> IdxHash["Index Hash"]
    TAGETables --> CSR["Circular Shift Registers"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

### GShare Predictor

The GShare predictor is a simple but effective branch predictor that hashes the instruction address with the Global History Register (GHR) to index into a table of two-bit counters. The high-order bit of the counter determines the prediction (taken or not-taken).

```mermaid
graph TD
    PC["Branch PC"] --> XOR{{"XOR"}}
    GHR["Global History Register"] --> XOR
    XOR --> Index["Index"]
    Index --> TwoBitTable["Two-Bit Counter Table"]
    TwoBitTable --> Prediction["Prediction (high-order bit)"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

### TAGE Predictor

The TAGE (TAgged GEometric history length) predictor is a more sophisticated predictor that maintains multiple tables with different history lengths. Each table has entries containing a prediction counter, a usefulness counter, and a tag.

```mermaid
graph TD
    PC["Branch PC"] --> HashFunctions["Hash Functions"]
    GHR["Global History"] --> HashFunctions
    
    HashFunctions --> IndexHash["Index Hash"]
    HashFunctions --> TagHash["Tag Hash"]
    
    IndexHash --> Table1["Table 1 (Short History)"]
    IndexHash --> Table2["Table 2"]
    IndexHash --> Table3["Table 3"]
    IndexHash --> TableN["Table N (Long History)"]
    
    TagHash --> Table1Tag["Table 1 Tag Match"]
    TagHash --> Table2Tag["Table 2 Tag Match"]
    TagHash --> Table3Tag["Table 3 Tag Match"]
    TagHash --> TableNTag["Table N Tag Match"]
    
    Table1 --> Table1Tag
    Table2 --> Table2Tag
    Table3 --> Table3Tag
    TableN --> TableNTag
    
    Table1Tag --> Hit1{"Hit?"}
    Table2Tag --> Hit2{"Hit?"}
    Table3Tag --> Hit3{"Hit?"}
    TableNTag --> HitN{"Hit?"}
    
    Hit1 -->|"Yes"| Pred1["Prediction 1"]
    Hit2 -->|"Yes"| Pred2["Prediction 2"]
    Hit3 -->|"Yes"| Pred3["Prediction 3"]
    HitN -->|"Yes"| PredN["Prediction N"]
    
    Pred1 --> ChoosePred["Choose Longest History Match"]
    Pred2 --> ChoosePred
    Pred3 --> ChoosePred
    PredN --> ChoosePred
    
    ChoosePred --> FinalPrediction["Final Prediction"]
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

### Global History Register (GHR)

The GHR is a key component in branch prediction that stores the outcomes of previous branches. In BOOM:

- The GHR is updated speculatively when a branch is fetched and predicted
- Each branch snapshots the GHR in case of a misprediction
- A commit copy of the GHR is maintained to handle pipeline flushes
- BOOM also supports OS-aware global histories that track only user-level instructions

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

## Prediction Resolution and Update Mechanism

Branch predictions need to be resolved and predictors updated to improve accuracy. This involves:

### Branch Rename Snapshots

When a misprediction occurs, the speculative state (including the GHR) must be reset. This is handled through Branch Rename Snapshots:

- Allocated during Decode/Rename for each branch
- Contains the GHR state at the time of prediction
- Used to restore the GHR on a misprediction
- Deallocated when the branch is resolved in the Execute stage

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

### Predictor Updates

Predictors are updated at different stages:

1. **NLP**: Updated when a branch is mispredicted or when the Backing Predictor redirects the front-end
2. **BPD**: Generally updated during the Commit stage to avoid pollution from wrong-path information
3. **BPD (mispredictions)**: Partially updated during Execute when a misprediction occurs to reset speculative updates

```mermaid
graph TB
    subgraph "Prediction Phase (Fetch Stages)"
        FetchPC["Fetch PC"] --> NLP["Next-Line Predictor"]
        FetchPC --> BPD["Backing Predictor"]
        NLP --> FetchPred["Fetch Prediction"]
        BPD --> F4Pred["F4 Prediction"]
        FetchPred --> FTQ["Fetch Target Queue"]
        F4Pred --> FTQ
    end
    
    subgraph "Resolution Phase"
        BranchUnit["Branch Unit (Execute)"] --> MispredDetect{"Misprediction?"}
        MispredDetect -->|"Yes"| UpdateGHR["Reset Speculative GHR"]
        MispredDetect -->|"Yes"| Redirect["Redirect Frontend"]
        BranchUnit --> ROB["Reorder Buffer"]
    end
    
    subgraph "Update Phase (Commit)"
        ROB --> CommitBranch["Commit Branch"]
        CommitBranch --> UpdateFTQ["Dequeue FTQ Entry"]
        UpdateFTQ --> UpdatePredictors["Update Predictors"]
    end
    
    FTQ --> BranchUnit
    UpdateGHR --> BPD
    UpdatePredictors --> NLP
    UpdatePredictors --> BPD
    
    classDef default stroke:#333,stroke-width:1px;
```

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

## Two-bit Counter Tables Implementation

The two-bit counter tables are a fundamental building block of branch predictors. In BOOM:

- Each counter has two bits: a prediction bit (p-bit) and a hysteresis bit (h-bit)
- The FSM transitions between states (strongly taken, weakly taken, weakly not-taken, strongly not-taken)
- The tables are implemented efficiently to save power and area:
  - P-bit table: read every cycle, written only on mispredictions
  - H-bit table: read only on mispredictions, written when a branch is resolved

```mermaid
stateDiagram-v2
    direction LR
    
    STN: "Strongly Not-Taken (00)"
    WNT: "Weakly Not-Taken (01)"
    WT: "Weakly Taken (10)"
    ST: "Strongly Taken (11)"
    
    STN --> WNT: Taken
    STN --> STN: Not Taken
    
    WNT --> ST: Taken (Misprediction)
    WNT --> STN: Not Taken
    
    WT --> ST: Taken
    WT --> STN: Not Taken (Misprediction)
    
    ST --> ST: Taken
    ST --> WT: Not Taken
```

Sources: [docs/sections/branch-prediction/backing-predictor.rst]()

## Key Interfaces and Integration

The front-end interfaces with several other components of the BOOM core:

1. **Instruction Cache**: Provides instructions to the fetch unit
2. **Decode Stage**: Receives Fetch Packets from the Fetch Buffer
3. **Branch Unit**: Resolves branches and sends redirects on mispredictions
4. **Reorder Buffer**: Commits instructions and signals when to update predictors

The branch prediction components interact through:

1. **Fetch Target Queue (FTQ)**: Stores prediction information for updating predictors at commit
2. **Branch Rename Snapshots**: Stores state needed to recover from mispredictions

Sources: [docs/sections/instruction-fetch-stage.rst](), [docs/sections/branch-prediction/backing-predictor.rst]()

## Performance Considerations

The branch prediction and instruction fetch components significantly impact performance:

- The NLP provides fast, single-cycle predictions but is limited in capacity and complexity
- The BPD provides high accuracy but takes multiple cycles to produce predictions
- The two-level prediction scheme balances speed and accuracy
- The FTQ allows for decoupling branch prediction from the rest of the pipeline
- The branch rename snapshots enable fast recovery from mispredictions
- The design of the two-bit counter tables optimizes for power and area efficiency

Sources: [docs/sections/branch-prediction/backing-predictor.rst](), [docs/sections/branch-prediction/nl-predictor.rst]()

---

# Page: Back-end: Decode and Execution Units

# Back-end: Decode and Execution Units

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/decode-stage.rst](docs/sections/decode-stage.rst)
- [docs/sections/execution-stages.rst](docs/sections/execution-stages.rst)
- [docs/sections/future-work.rst](docs/sections/future-work.rst)
- [docs/sections/issue-units.rst](docs/sections/issue-units.rst)
- [docs/sections/load-store-unit.rst](docs/sections/load-store-unit.rst)
- [docs/sections/memory-system.rst](docs/sections/memory-system.rst)
- [docs/sections/physical-realization.rst](docs/sections/physical-realization.rst)
- [docs/sections/reg-file-bypass-network.rst](docs/sections/reg-file-bypass-network.rst)
- [docs/sections/rename-stage.rst](docs/sections/rename-stage.rst)
- [docs/sections/reorder-buffer.rst](docs/sections/reorder-buffer.rst)
- [src/main/scala/v3/exu/execution-units/fpu.scala](src/main/scala/v3/exu/execution-units/fpu.scala)
- [src/main/scala/v4/common/consts.scala](src/main/scala/v4/common/consts.scala)
- [src/main/scala/v4/exu/decode.scala](src/main/scala/v4/exu/decode.scala)
- [src/main/scala/v4/exu/execution-units/execution-unit.scala](src/main/scala/v4/exu/execution-units/execution-unit.scala)
- [src/main/scala/v4/exu/execution-units/fdiv.scala](src/main/scala/v4/exu/execution-units/fdiv.scala)
- [src/main/scala/v4/exu/execution-units/fpu.scala](src/main/scala/v4/exu/execution-units/fpu.scala)
- [src/main/scala/v4/exu/rename/rename-stage.scala](src/main/scala/v4/exu/rename/rename-stage.scala)
- [src/main/scala/v4/lsu/tracegen.scala](src/main/scala/v4/lsu/tracegen.scala)

</details>



This page describes the back-end components of the BOOM processor pipeline, focusing on how instructions are decoded after being fetched, and then executed in various specialized execution units. For information about instruction fetching and branch prediction, see [Front-end: Branch Prediction and Instruction Fetch](#2.1), and for memory operations handling, see [Memory System: Load/Store Unit](#2.3).

## Decode Stage

The Decode stage takes instructions from the Fetch Buffer, decodes them, and allocates the necessary resources required by each instruction. 

```mermaid
flowchart LR
    FB["Fetch Buffer"] --> Decode["Decode Stage"]
    Decode --> Rename["Rename Stage"]
    Decode --> RV["RVC Expander"]
    RV --> Decode
    
    Rename --> Dispatch["Dispatch Stage"]
    Dispatch --> IQ["Issue Queues"]
    
    subgraph "Decode Operations"
        direction TB
        DEC1["Extract register specifiers"]
        DEC2["Determine execution unit requirements"]
        DEC3["Identify immediate values"]
        DEC4["Generate control signals"]
    end
```

The Decode stage performs several key functions:
1. Extracts register specifiers (rs1, rs2, rd) from fixed locations in the instruction
2. Determines which execution unit will be required
3. Identifies immediate values and their format based on instruction type
4. Generates control signals for later pipeline stages

BOOM decodes RVC (Compressed) instructions by expanding them using Rocket's `RVCExpander` module. Since the RISC-V ISA uses fixed locations for register specifiers, BOOM can read the Map Table before instruction decoding is fully complete, allowing the Decode and Rename stages to be efficiently combined.

Sources: [docs/sections/decode-stage.rst:1-13](), [src/main/scala/v4/exu/decode.scala:1-365]()

## Execution Units Architecture

BOOM organizes its execution resources into a hierarchical structure with Execution Units and Functional Units.

```mermaid
flowchart TB
    subgraph "Issue Queue"
        IQ1["Integer IQ"]
        IQ2["Memory IQ"]
        IQ3["FP IQ"]
    end

    subgraph "Execution Units"
        ALU_EU["ALU Execution Unit"]
        MEM_EU["Mem Execution Unit"]
        UNQ_EU["Unique Execution Unit"]
        FP_EU["FP Execution Unit"]
    end

    subgraph "Functional Units"
        ALU["Integer ALU"]
        IMUL["Integer Multiply"]
        IDIV["Integer Divide"]
        FPU["Floating Point Unit"]
        FDIV["FP Div/Sqrt Unit"]
        CSR["CSR Unit"]
        AGEN["Address Generation"]
        DGEN["Data Generation"]
    end

    IQ1 --> ALU_EU
    IQ1 --> UNQ_EU
    IQ2 --> MEM_EU
    IQ3 --> FP_EU

    ALU_EU --> ALU
    UNQ_EU --> IMUL
    UNQ_EU --> IDIV
    UNQ_EU --> CSR
    MEM_EU --> AGEN
    MEM_EU --> DGEN
    FP_EU --> FPU
    FP_EU --> FDIV
```

### Execution Units vs Functional Units

- **Execution Unit**: A higher-level module connected to a specific issue port that schedules μops. Each issue port from the Issue Queue talks to one Execution Unit.
- **Functional Unit**: The lower-level hardware that actually performs operations (ALU, multiplier, divider, etc.). An Execution Unit may contain multiple Functional Units.

This separation provides flexibility in processor configuration, allowing different mixes of functional units to be assigned to issue ports.

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:1-200]()

### Types of Functional Units

BOOM implements two main types of functional units:

1. **Pipelined Functional Units**: Accept a new μop every cycle with fixed latency (e.g., ALU, FPU)
2. **Unpipelined Functional Units**: Take variable cycle count to complete a single operation (e.g., divider)

```mermaid
classDiagram
    class FunctionalUnit {
        <<abstract>>
        +request port
        +response port
    }
    
    class PipelinedFU {
        +fixed latency
        +pipelined execution
        +can accept new µop every cycle
    }
    
    class UnpipelinedFU {
        +variable latency
        +busy signal
        +can't accept new operations while busy
    }
    
    class ALUUnit {
        +integer arithmetic/logic
        +branch resolution
    }
    
    class FPUnit {
        +FP arithmetic
        +FP conversions
    }
    
    class DivUnit {
        +integer division
        +remainder operations
    }
    
    class FDivSqrtUnit {
        +FP division
        +FP square root
    }
    
    FunctionalUnit <|-- PipelinedFU
    FunctionalUnit <|-- UnpipelinedFU
    PipelinedFU <|-- ALUUnit
    PipelinedFU <|-- FPUnit
    UnpipelinedFU <|-- DivUnit
    FunctionalUnit <|-- FDivSqrtUnit
```

Sources: [docs/sections/execution-stages.rst:18-122](), [src/main/scala/v4/exu/execution-units/execution-unit.scala:65-101]()

## Execution Unit Types

BOOM implements several specialized execution units:

### ALU Execution Unit

The ALU Execution Unit (`ALUExeUnit`) handles arithmetic, logical, and branch operations. It requires two register read ports and can perform fast bypassing of results to dependent instructions. It supports all the standard RISC-V ALU operations (add, sub, xor, or, and, slt, etc.).

### Memory Execution Unit

The Memory Execution Unit (`MemExeUnit`) handles address generation (AGEN) and data generation (DGEN) for load and store operations. AGEN calculates effective addresses for memory operations, while DGEN prepares data for stores. This unit interfaces with the Load/Store Unit (LSU).

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:255-326]()

### Unique Execution Unit

The Unique Execution Unit (`UniqueExeUnit`) handles special operations that require specific hardware:

- Integer multiplication
- Integer division
- CSR operations
- Integer to floating-point conversions
- RoCC (Rocket Custom Coprocessor) operations

All of these operations are considered "unique" in that they require specialized hardware that may not be duplicated across multiple execution units.

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:330-489]()

## Floating Point Units

BOOM's floating-point support is built around the Berkeley hardfloat library. The floating-point execution units handle:

- FP arithmetic (add, sub, mul)
- FP fused multiply-add operations
- FP conversions (float-to-int, int-to-float)
- FP comparisons

```mermaid
flowchart TB
    FP_EU["FP Execution Unit"] --> FPUFMA["FP FMA Pipelines"]
    FP_EU --> FPIU["FP to Int Unit"]
    FP_EU --> FPMU["FP to FP Unit"]
    FP_EU --> FDIV["FP Div/Sqrt Unit"]
    
    FPUFMA --> DFMA["Double-precision FMA"]
    FPUFMA --> SFMA["Single-precision FMA"]
    
    subgraph "Hardfloat Library"
        DFMA
        SFMA
        FDIV
    end
```

All pipelined FP units are padded to have the same latency (typically set to match the latency of the DFMA unit) to make scheduling of the write port trivial.

### FP Division and Square Root

BOOM supports floating-point division and square-root operations through a dedicated unit that:
- Takes variable, unpredictable latency
- Can execute a divide operation and a square-root operation simultaneously
- Provides an unstable FIFO interface that requires buffering
- Handles both single and double-precision operations (single-precision operations are upscaled to double-precision)

Sources: [src/main/scala/v4/exu/execution-units/fpu.scala:1-112](), [src/main/scala/v4/exu/execution-units/fdiv.scala:1-92](), [docs/sections/execution-stages.rst:198-226]()

## Decode Tables and Execution Unit Mapping

BOOM uses decode tables to map instructions to their required execution units, operand types, and control signals. These tables are defined in the `DecodeTables` object and include:

```
Instruction → (is_valid, is_fp, functional_unit, dst_reg_type, rs1_type, rs2_type, etc.)
```

Each instruction is mapped to a specific set of control signals that determine how it's executed. For example:

- ALU operations are mapped to `FC_ALU`
- Memory operations to `AGEN` and `DGEN`
- Multiplication to `FC_MUL`
- Division to `FC_DIV`
- FP operations to `FC_FPU`, `FC_FDV`, etc.

These mappings allow the processor to route instructions to the appropriate execution units during the issue stage.

Sources: [src/main/scala/v4/exu/decode.scala:25-365](), [src/main/scala/v4/common/consts.scala:126-142]()

## Branch Resolution and Speculation

Branch instructions are handled by the Branch Unit, which is typically part of an ALU Execution Unit. It resolves branches, detects mispredictions, and triggers pipeline redirects when necessary.

```mermaid
flowchart TB
    BR["Branch Instruction"]
    BR -->|Issue| BU["Branch Unit"]
    
    BU --> BR_RES["Branch Resolution"]
    BR_RES -->|Correct| BC["Broadcast branch tag"]
    BR_RES -->|Incorrect| MP["Misprediction Handling"]
    
    MP --> PC_RED["PC Redirect"]
    MP --> KILL["Kill inflight instructions"]
    MP --> BP_UPD["Update Branch Predictor"]
    
    subgraph "Speculation Tracking"
        MASK["Branch Mask"]
        TAG["Branch Tag"]
    end
```

Key aspects of branch handling:
1. All in-flight μops get a branch mask where each bit corresponds to an unresolved branch
2. When a branch is resolved correctly, its tag is broadcast to allow μops to clear that bit in their mask
3. On a misprediction, the PC is redirected immediately and all dependent μops are killed

Sources: [docs/sections/execution-stages.rst:128-163]()

## Pipeline and Bypass Network

The execution pipeline in BOOM follows a general structure for each execution unit:

```mermaid
flowchart LR
    IQ["Issue Queue"] --> ARB["Arbitration Stage"]
    ARB --> RRD["Register Read Stage"]
    RRD --> EXE["Execute Stage"]
    EXE --> WB["Writeback Stage"]
    
    subgraph "Bypass Network"
        EXE -->|Fast Result| RRD
    end
```

The ALU units provide bypass paths to allow the results of operations to be forwarded directly to dependent instructions in the Register Read stage, enabling back-to-back execution without waiting for register file writes.

For pipelined functional units with longer latencies (like floating-point operations), all FP units are padded to the same latency to simplify the scheduling of the write port. This means some units may have additional pipeline registers that don't perform useful work but ensure consistent timing.

Sources: [docs/sections/reg-file-bypass-network.rst:1-53](), [docs/sections/execution-stages.rst:1-16]()

## Physical Implementation Considerations

Several VLSI-oriented configurations affect the execution units' behavior:

1. **Register Retiming**: The floating-point units and pipelined integer multiply unit are described combinationally and require register retiming to meet timing goals.

2. **Pipeline Configuration Options**:
   - `EnableFetchBufferFlowThrough`: Controls whether instructions can flow through the Fetch Buffer in a single cycle
   - `EnableBrResolutionRegister`: Adds a cycle delay to branch resolution to improve timing

3. **Functional Unit Latencies**: The latencies of floating-point units and integer multipliers can be configured, with all FP units typically set to match the latency of the DFMA unit.

Sources: [docs/sections/physical-realization.rst:44-89]()

## Relationship to Other Pipeline Components

The Decode and Execution Units interact closely with other pipeline components:

1. **Rename Stage**: Provides physical register specifiers for source and destination registers
2. **Issue Queues**: Hold and schedule ready instructions to appropriate execution units
3. **Register Files**: Provide source operands and store results
4. **Reorder Buffer (ROB)**: Tracks in-flight instructions and handles architectural state updates

When instructions complete execution, their results are written back to the Physical Register File, and the ROB is notified to mark them as completed. Once an instruction reaches the head of the ROB and is no longer busy, it can be committed.

Sources: [docs/sections/reorder-buffer.rst:6-17](), [docs/sections/rename-stage.rst:2-111]()

---

# Page: Memory System: Load/Store Unit

# Memory System: Load/Store Unit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/decode-stage.rst](docs/sections/decode-stage.rst)
- [docs/sections/execution-stages.rst](docs/sections/execution-stages.rst)
- [docs/sections/future-work.rst](docs/sections/future-work.rst)
- [docs/sections/issue-units.rst](docs/sections/issue-units.rst)
- [docs/sections/load-store-unit.rst](docs/sections/load-store-unit.rst)
- [docs/sections/memory-system.rst](docs/sections/memory-system.rst)
- [docs/sections/physical-realization.rst](docs/sections/physical-realization.rst)
- [docs/sections/reg-file-bypass-network.rst](docs/sections/reg-file-bypass-network.rst)
- [docs/sections/rename-stage.rst](docs/sections/rename-stage.rst)
- [docs/sections/reorder-buffer.rst](docs/sections/reorder-buffer.rst)
- [src/main/scala/v4/common/micro-op.scala](src/main/scala/v4/common/micro-op.scala)
- [src/main/scala/v4/exu/execution-units/functional-unit.scala](src/main/scala/v4/exu/execution-units/functional-unit.scala)
- [src/main/scala/v4/lsu/lsu.scala](src/main/scala/v4/lsu/lsu.scala)
- [src/main/scala/v4/util/util.scala](src/main/scala/v4/util/util.scala)

</details>



The Load/Store Unit (LSU) is responsible for executing memory operations in the BOOM processor. It manages loads and stores, handles memory ordering according to the RISC-V memory model, provides store-to-load forwarding, and interfaces with the memory hierarchy. This page explains the architecture and operation of the LSU in detail.

## LSU Overview and Organization

The BOOM LSU consists of three main structures: the Load Address Queue (LAQ), the Store Address Queue (SAQ), and the Store Data Queue (SDQ). These structures work together to track in-flight memory operations and ensure proper ordering.

```mermaid
graph TD
    subgraph "BOOM Core"
        Dispatch["Dispatch"]
        IssueQ["Issue Queue"]
        ROB["Reorder Buffer"]
        ExecUnits["Execution Units"]
    end
    
    subgraph "Load/Store Unit"
        LDQ["Load Queue (LDQ)"]
        STQ["Store Queue (STQ)"]
        AddrMatch["Address Matching"]
        MemOrd["Memory Ordering Logic"]
        StCommit["Store Commit Logic"]
        RetryQ["Retry Queue"]
    end
    
    subgraph "Memory System"
        DTLB["Data TLB"]
        DCache["Data Cache"]
    end
    
    Dispatch -->|"Allocate entries"| LDQ
    Dispatch -->|"Allocate entries"| STQ
    
    IssueQ -->|"Load/Store AGENs"| LDQ
    IssueQ -->|"Store Data"| STQ
    
    LDQ -->|"Check for matches"| AddrMatch
    STQ -->|"Check for matches"| AddrMatch
    
    AddrMatch -->|"Forward data"| LDQ
    
    LDQ -->|"Load request"| DTLB
    StCommit -->|"Store request"| DTLB
    
    ROB -->|"Commit signal"| StCommit
    STQ -->|"Committed stores"| StCommit
    
    MemOrd -->|"TLB miss"| RetryQ
    RetryQ -->|"Retry"| LDQ
    RetryQ -->|"Retry"| STQ
    
    DTLB -->|"Translation"| DCache
    DCache -->|"Load response"| LDQ
```

Sources: [src/main/scala/v4/lsu/lsu.scala:8-37](), [src/main/scala/v4/lsu/lsu.scala:73-106]()

## Load and Store Queues

The LSU maintains two main data structures that track all in-flight memory operations:

```mermaid
classDiagram
    class LDQEntry {
        +addr: Valid[UInt]
        +addr_is_virtual: Bool
        +addr_is_uncacheable: Bool
        +executed: Bool
        +succeeded: Bool
        +order_fail: Bool
        +observed: Bool
        +next_stq_idx: UInt
        +ld_byte_mask: UInt
        +forward_std_val: Bool
        +forward_stq_idx: UInt
    }
    
    class STQEntry {
        +addr: Valid[UInt]
        +addr_is_virtual: Bool
        +data: Valid[UInt]
        +committed: Bool
        +succeeded: Bool
        +can_execute: Bool
        +cleared: Bool
        +next_ldq_idx: UInt
    }
    
    class LDQ {
        +ldq_head: UInt
        +ldq_tail: UInt
        +valid: Bool[]
        +read(idx): LDQEntry
    }
    
    class STQ {
        +stq_head: UInt
        +stq_tail: UInt
        +stq_commit_head: UInt
        +stq_execute_head: UInt
        +valid: Bool[]
        +read(idx): STQEntry
    }
    
    LDQ *-- LDQEntry: contains
    STQ *-- STQEntry: contains
```

Sources: [src/main/scala/v4/lsu/lsu.scala:174-194](), [src/main/scala/v4/lsu/lsu.scala:196-210](), [src/main/scala/v4/lsu/lsu.scala:221-266](), [src/main/scala/v4/lsu/lsu.scala:283-288]()

### Load Queue (LDQ)

The Load Queue tracks all in-flight load instructions. Each entry contains:

- **addr**: The memory address (when calculated)
- **addr_is_virtual**: Indicates the address hasn't been translated yet
- **addr_is_uncacheable**: Indicates the address points to uncacheable memory
- **executed**: Set when the load has been sent to memory
- **succeeded**: Set when load has successfully received data
- **order_fail**: Set when a memory ordering violation is detected
- **observed**: Set when the load has been observed by a store
- **next_stq_idx**: Points to the next store in program order
- **forward_std_val**: Indicates store data forwarding is valid
- **forward_stq_idx**: Index of the store forwarding data

### Store Queue (STQ)

The Store Queue tracks all in-flight store instructions. Each entry contains:

- **addr**: The memory address (when calculated)
- **addr_is_virtual**: Indicates the address hasn't been translated yet
- **data**: The data to be stored (when available)
- **committed**: Set when the store has been committed by the ROB
- **succeeded**: Set when the store has been acknowledged by the cache
- **can_execute**: Set when the store can be sent to memory
- **cleared**: Set when the store has been removed from the ROB
- **next_ldq_idx**: Points to the next load in program order

The LSU maintains multiple pointers for these queues:

- **ldq_head/ldq_tail**: Track the oldest and newest loads
- **stq_head**: Points to the next store to send to memory
- **stq_commit_head**: Points to the next store to commit
- **stq_execute_head**: Points to the next store to execute

Sources: [src/main/scala/v4/lsu/lsu.scala:283-288]()

## LSU Operation Flow

### Load Execution

```mermaid
sequenceDiagram
    participant Dispatch as Dispatch Stage
    participant LSU as Load/Store Unit
    participant TLB as DTLB
    participant Cache as DCache
    
    Dispatch->>LSU: Allocate LDQ entry
    Note over LSU: Load address issued
    LSU->>LSU: Calculate address
    LSU->>LSU: Check STQ for matches
    
    alt Store match with valid data
        LSU->>LSU: Forward data from STQ
    else Store match without data
        LSU->>LSU: Put load to sleep
    else No match or uncacheable
        LSU->>TLB: Send load address
        TLB->>Cache: Translated request
        Cache->>LSU: Return load data
    end
    
    alt TLB miss
        LSU->>LSU: Mark addr_is_virtual
        LSU->>LSU: Add to retry queue
    end
    
    LSU->>LSU: Mark load as executed/succeeded
```

When a load instruction is processed:

1. At dispatch, an entry is allocated in the LDQ
2. The load's address is calculated when its AGEN operation executes
3. The load checks the STQ for any overlapping stores:
   - If a match is found with valid data, forwarding occurs
   - If a match is found without data, the load is put to sleep
   - If no match, the load is sent to memory
4. For TLB misses, the load is added to the retry queue
5. When data returns, the load is marked as succeeded

Sources: [src/main/scala/v4/lsu/lsu.scala:16-31](), [src/main/scala/v4/lsu/lsu.scala:444-597]()

### Store Execution

Stores follow a more complex path through the LSU:

```mermaid
sequenceDiagram
    participant Dispatch as Dispatch Stage
    participant LSU as Load/Store Unit
    participant ROB as Reorder Buffer
    participant TLB as DTLB
    participant Cache as DCache
    
    Dispatch->>LSU: Allocate STQ entry
    
    par Address Generation
        Note over LSU: Store address issued
        LSU->>LSU: Calculate address
        LSU->>LSU: Check LDQ for younger loads (ordering)
        alt Memory ordering violation
            LSU->>LSU: Signal violation to pipeline
        end
        LSU->>LSU: Store address in STQ
    and Data Generation
        Note over LSU: Store data issued
        LSU->>LSU: Store data in STQ
    end
    
    ROB->>LSU: Commit store instruction
    LSU->>LSU: Mark store as committed
    LSU->>LSU: Add to execute queue when ready
    
    Note over LSU: Store ready to execute
    LSU->>TLB: Send store address
    TLB->>Cache: Translated request
    Cache->>LSU: Store acknowledgement
    LSU->>LSU: Mark store as succeeded
    LSU->>LSU: Advance stq_head
```

Store execution involves:

1. At dispatch, an entry is allocated in the STQ
2. Address and data generation can happen independently:
   - When the address is calculated, it checks for memory ordering violations
   - Store data is placed in the STQ when available
3. After ROB commits the store, it's marked as committed in the STQ
4. Committed stores with valid address and data are moved to the execute queue
5. Stores are sent to memory in program order from the execute queue
6. After receiving acknowledgement, the store is marked as succeeded

Sources: [src/main/scala/v4/lsu/lsu.scala:34-42](), [src/main/scala/v4/lsu/lsu.scala:550-574]()

## Memory Ordering and Consistency

BOOM follows the RISC-V Weak Memory Ordering (RVWMO) model with the following characteristics:

1. **Store → Load**: Ordering can be relaxed (loads may execute before older stores)
2. **Load → Load**: Ordering is preserved for same address
3. **Store → Store**: Stores commit in program order
4. **Early read of own writes**: Through store-to-load forwarding

### Memory Ordering Violations

Memory ordering violations are detected when a store finds that a younger load to the same address has already executed. This can happen when:

```mermaid
graph TD
    subgraph "Memory Ordering Violation Example"
        I1["Store X = 1"]
        I2["Load Y = 5"]
        I3["Load X = ?"]
        
        I1 -->|"Program order"| I2
        I2 -->|"Program order"| I3
        
        I3 -->|"Executes early"| LoadX0["Load X = 0"]
        I1 -->|"Executes later"| StoreMatch["Store detects violation"]
        StoreMatch -->|"Pipeline flush"| Restart["Restart from Load X"]
    end
```

When a store's address is calculated, it searches the LDQ for younger loads that have already executed to the same address. If such a load is found, it indicates a memory ordering violation, and the pipeline must be flushed.

The LSU detects ordering violations through associative searches:
- When calculating a store address, it searches the LDQ for matching younger loads
- Store addresses are added to the STQ, allowing loads to check for dependencies

Sources: [src/main/scala/v4/lsu/lsu.scala:30-31](), [docs/sections/load-store-unit.rst:102-127]()

## Store-to-Load Forwarding

Store-to-load forwarding allows a load to get its data directly from a store in the pipeline:

```mermaid
graph TD
    subgraph "Store-to-Load Forwarding"
        STQ["Store Queue"]
        LDQ["Load Queue"]
        
        AddrCalc["Load Address Calculation"]
        AddrCalc -->|"1. Search STQ"| STQSearch["STQ Address Match"]
        
        STQSearch -->|"2a. Match found, data ready"| Forward["Forward Data to Load"]
        STQSearch -->|"2b. Match found, no data"| Sleep["Put Load to Sleep"]
        STQSearch -->|"2c. No match"| Memory["Send to Memory"]
        
        Sleep -->|"When data available"| Retry["Retry Load"]
        Retry --> STQSearch
    end
```

The forwarding process:
1. When a load address is calculated, it searches the STQ for matching stores
2. If a match is found and data is available, it's forwarded to the load
3. If a match is found but data isn't available, the load is put to sleep
4. Sleeping loads are retried when conditions change (e.g., store data arrives)

Sources: [src/main/scala/v4/lsu/lsu.scala:21-27]()

## Implementation Details

### LSU Interfaces

The LSU interfaces with multiple components in the BOOM core:

- **Core Interface (LSUCoreIO)**: Connects to the execution units, ROB, and control logic
- **Memory Interface (LSUDMemIO)**: Connects to the data cache and memory system
- **TLB Interface**: Connects to the DTLB for address translation

The LSU handles various types of operations:
- Regular loads and stores
- Atomic operations
- Memory fences (fence, fence.i, sfence)

### Retry Mechanism

The retry queue handles operations that couldn't complete due to TLB misses:

1. When an address translation fails, the operation is added to the retry queue
2. The retry queue tracks the operation and its information
3. When resources are available, operations are retried

The retry queue is implemented as a branch-killable queue that can handle branch mispredictions correctly.

Sources: [src/main/scala/v4/lsu/lsu.scala:526-547]()

### Scheduling Logic

The LSU employs sophisticated scheduling logic to arbitrate between different types of memory operations:

1. **Priority ordering**:
   - SFence operations (highest priority)
   - Store commits (when STQ is nearly full)
   - Load address generation
   - Store address generation
   - Cache releases
   - Load/store retries
   - Load wakeups
   - Normal store commits (lowest priority)

2. **Resource arbitration**:
   - TLB access
   - Data cache access
   - Load-store queue CAM searches

Sources: [src/main/scala/v4/lsu/lsu.scala:650-682]()

## Performance Considerations

The LSU design makes several performance trade-offs:

1. **Single memory port**: Loads and stores share a single port to memory
2. **Speculative loads**: Loads execute optimistically to reduce latency
3. **Store-to-load forwarding**: Reduces load latency for dependent operations
4. **Memory ordering detection**: At store address generation time

Future improvements mentioned in the code include:
- Adding a predictor for ordering failures
- Improving store data forwarding when the D-cache is busy
- Optimizing for cases when VM is disabled
- Reconsidering port count for wakeup and retry mechanisms

Sources: [src/main/scala/v4/lsu/lsu.scala:38-42]()

## Related Pages

For more information about how the LSU interacts with other components:
- See [Reorder Buffer and Commit](#2.4) for details on how stores are committed
- See [Back-end: Decode and Execution Units](#2.2) for execution unit details

---

# Page: Reorder Buffer and Commit

# Reorder Buffer and Commit

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/sections/decode-stage.rst](docs/sections/decode-stage.rst)
- [docs/sections/execution-stages.rst](docs/sections/execution-stages.rst)
- [docs/sections/future-work.rst](docs/sections/future-work.rst)
- [docs/sections/issue-units.rst](docs/sections/issue-units.rst)
- [docs/sections/load-store-unit.rst](docs/sections/load-store-unit.rst)
- [docs/sections/memory-system.rst](docs/sections/memory-system.rst)
- [docs/sections/physical-realization.rst](docs/sections/physical-realization.rst)
- [docs/sections/reg-file-bypass-network.rst](docs/sections/reg-file-bypass-network.rst)
- [docs/sections/rename-stage.rst](docs/sections/rename-stage.rst)
- [docs/sections/reorder-buffer.rst](docs/sections/reorder-buffer.rst)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)

</details>



The Reorder Buffer (ROB) is a critical component of the BOOM out-of-order processor that maintains program order while allowing for out-of-order execution. This document explains the ROB's organization, internal structure, and operation in the BOOM processor, along with how instructions are committed to make their results architecturally visible. For information about memory operations, see [Memory System: Load/Store Unit](#2.3).

## Purpose and Role

The ROB tracks all inflight instructions in the pipeline and ensures they commit in program order, providing the illusion of in-order execution to programmers. After instructions are decoded and renamed, they are dispatched to the ROB and marked as *busy*. When an instruction completes execution, it informs the ROB and is marked as *not busy*. Once the oldest instruction (at the "head" of the ROB) is no longer busy, it can commit, making its architectural state visible. If an excepting instruction reaches the head of the ROB, the pipeline is flushed, preserving precise exceptions.

Sources: [docs/sections/reorder-buffer.rst:5-16]()

## ROB Organization

```mermaid
graph TB
    subgraph "ROB Structure"
        direction LR
        head["ROB Head<br>(Commit)"]
        pnr["PNR Head"]
        tail["ROB Tail<br>(Dispatch)"]
        
        subgraph "ROB as Circular Buffer"
            direction TB
            subgraph "ROB Row 0"
                e00["Entry 0,0<br>valid: true<br>busy: false"]
                e01["Entry 0,1<br>valid: true<br>busy: false"]
                e02["Entry 0,2<br>valid: true<br>busy: false"]
            end
            
            subgraph "ROB Row 1"
                e10["Entry 1,0<br>valid: true<br>busy: true"]
                e11["Entry 1,1<br>valid: true<br>busy: false"]
                e12["Entry 1,2<br>valid: true<br>busy: true"]
            end
            
            subgraph "ROB Row N-1"
                en0["Entry N-1,0<br>valid: true<br>busy: true"]
                en1["Entry N-1,1<br>valid: false<br>busy: false"]
                en2["Entry N-1,2<br>valid: false<br>busy: false"]
            end
            
            dots["..."]
            
            "ROB Row 0" --> dots
            dots --> "ROB Row N-1"
            "ROB Row N-1" -.-> "ROB Row 0"
        end
        
        head --> "ROB Row 0"
        pnr --> "ROB Row 1"
        tail --> "ROB Row N-1"
    end
    
    dispatch["Dispatch Stage"]
    execute["Execute Units"]
    commit["Commit Logic"]
    archstate["Architectural State<br>(Register Files, Memory)"]
    
    dispatch --"Dispatch uops"--> tail
    execute --"Clear busy bit"--> "ROB Structure"
    head --"Commit uops"--> commit
    commit --> archstate
```

The ROB is implemented as a circular buffer with multiple banks to support superscalar dispatch and commit. The number of banks equals the processor's decode width (`coreWidth`). This organization is shown in the diagram above.

Key characteristics of the ROB structure:

- Total ROB entries (`numRobEntries`) is configurable, defaulting to 32 entries
- The number of ROB rows is calculated as `numRobEntries/coreWidth`
- At dispatch, up to `coreWidth` instructions are written from the Fetch Packet into an ROB row
- Each instruction is written to a different bank across the row
- A single PC is associated with the entire ROB row

This design makes adding instructions to the ROB efficient as the expensive costs are amortized across each row. While this may leave "bubbles" in the ROB for branching code, it simplifies PC tracking and commit logic.

Sources: [docs/sections/reorder-buffer.rst:18-49](), [src/main/scala/v4/common/parameters.scala:30](), [src/main/scala/v4/common/parameters.scala:332-333]()

## ROB Entry Contents

Each ROB entry contains the following state:

| Field | Description |
|-------|-------------|
| Valid bit | Indicates if the entry contains a valid instruction |
| Busy bit | Indicates if the instruction is still executing |
| Exception bit | Indicates if the instruction has raised an exception |
| Branch mask | Tracks which branches this entry is speculated under |
| Rename state | Logical destination register and stale physical register |
| FP status | Floating-point status updates |
| Misc. data | Additional data for statistics tracking |

The PC and branch prediction information is stored on a per-row basis rather than per-entry to save space. Similarly, exception state (bad virtual address, exception cause) is only tracked for the oldest known excepting instruction.

Sources: [docs/sections/reorder-buffer.rst:51-73]()

### PC Storage

The ROB must maintain the PC of every inflight instruction for:
- Exception handling (to provide the exception PC)
- Branch and jump instructions (for target calculation)
- Jump-register instructions (to verify predicted targets)

To reduce storage requirements, BOOM implements two key optimizations:
1. Only a single PC is stored per ROB row
2. The PC File is stored in two banks, allowing a single read-port to access two consecutive entries simultaneously (for JR instructions)

Branch and jump instructions access the ROB's "PC File" during the Register-read stage for use in the Branch Unit.

Sources: [docs/sections/reorder-buffer.rst:87-112]()

## The Commit Stage

```mermaid
graph LR
    subgraph "Commit Process"
        direction LR
        rob["ROB"]
        commit_logic["Commit Logic"]
        reg_file["Register Files"]
        lsu["Load/Store Unit"]
        
        rob --"io.commit.valids<br>io.commit.uops"--> commit_logic
        commit_logic --"Free stale physical registers"--> reg_file
        commit_logic --"Commit stores to memory"--> lsu
    end
    
    subgraph "Superscalar Commit"
        direction TB
        head["ROB Head"]
        row["ROB Row (W Entries)"]
        
        head --> row
        
        check_busy["Check busy<br>bits for all<br>entries in row"]
        commit_multiple["Commit multiple<br>instructions per cycle"]
        
        row --> check_busy
        check_busy --> commit_multiple
    end
```

When the instruction at the ROB head is no longer busy (and not excepting), it can commit, making its architectural state changes visible. The commit process involves:

1. Updating architectural register state
2. Freeing the stale physical destination register (which was renamed)
3. For stores, notifying the Load/Store Unit that they can be sent to memory

BOOM supports superscalar commit, where up to an entire ROB row may be committed in a single cycle. The ROB will greedily commit as many instructions as it can per row to release resources quickly. However, it doesn't look across multiple rows to find commit-able instructions.

For store instructions, the Load/Store Unit (LSU) is informed of "how many stores" can be marked as committed. The LSU then drains these committed stores to memory at its own pace.

Sources: [docs/sections/reorder-buffer.rst:114-132](), [src/main/scala/v4/exu/core.scala:784-786]()

## Exceptions and Flushes

When an excepting instruction reaches the head of the ROB, the pipeline is flushed and the ROB emptied. The Rename Map Tables must be reset to represent the non-speculative committed state, and the frontend is redirected to the appropriate PC.

BOOM provides two parameterizable options for resetting the Rename Map Tables:

1. **Rollback**: Unwind the ROB one row per cycle (similar to MIPS R10k). For each instruction, the stale physical destination register is written back into the Map Table for its logical destination.

2. **Single-cycle Reset**: Use a separate "Committed Map Table" that tracks the committed state and can reset the speculative map tables instantly.

The choice between these approaches trades off recovery latency versus area and wiring complexity.

Sources: [docs/sections/reorder-buffer.rst:134-160]()

## Pipeline Integration

```mermaid
graph TB
    subgraph "BOOM Pipeline"
        direction TB
        frontend["Frontend"]
        decode["Decode Stage"]
        rename["Rename Stage"]
        dispatch["Dispatch Stage"]
        issue["Issue Queues"]
        execute["Execute Units"]
        rob["Reorder Buffer"]
        commit["Commit Logic"]
    end
    
    frontend --> decode
    decode --> rename
    rename --> dispatch
    dispatch --"io.enq_valids<br>io.enq_uops"--> rob
    dispatch --> issue
    issue --> execute
    execute --"Clear busy bits"--> rob
    rob --"io.commit.valids<br>io.commit.uops"--> commit
    execute --"Branch resolution<br>(brinfos)"--> rob
    rob --"io.flush.valid<br>io.brupdate"--> frontend
    rob --"io.rollback"--> rename
    rob --"io.flush.valid"--> issue
```

The ROB interfaces with multiple components in the BOOM pipeline:

- **Dispatch Stage**: Sends newly decoded and renamed instructions to the ROB
- **Execute Units**: Inform the ROB when instructions have completed execution
- **Rename Stage**: Receives commit information to update the architectural register state
- **Frontend**: Receives branch misprediction and exception flush signals
- **Load/Store Unit**: Receives notification about committed stores

During normal operation:
1. Dispatch stage allocates ROB entries and sends uops to the ROB
2. Execute units complete instructions and clear the busy bits in the ROB
3. ROB commits instructions from the head when they're no longer busy
4. On exceptions or branch mispredictions, ROB signals a pipeline flush

Sources: [src/main/scala/v4/exu/core.scala:127-163](), [src/main/scala/v4/exu/core.scala:784-786]()

## Point of No Return (PNR)

The Point-of-No-Return (PNR) head runs ahead of the ROB commit head, marking the next instruction that might be misspeculated or generate an exception. These include unresolved branches and untranslated memory operations.

Instructions ahead of the commit head and behind the PNR head are guaranteed to be non-speculative, even if they have not yet written back their results.

Currently, the PNR is primarily used for RoCC instructions. RoCC co-processors typically expect instructions in-order and don't tolerate misspeculation. A RoCC instruction can only be issued to the co-processor when it has passed the PNR head and is no longer speculative.

Sources: [docs/sections/reorder-buffer.rst:181-194]()

## Configuration Parameters

The ROB size and behavior are configurable through several parameters in BOOM:

| Parameter | Description | Default | 
|-----------|-------------|---------|
| `numRobEntries` | Total number of ROB entries | 32 |
| `coreWidth` | Dispatch/commit width | Same as decode width |
| `numRobRows` | Calculated as `numRobEntries/coreWidth` | - |
| `robAddrSz` | Calculated as `log2Ceil(numRobRows) + log2Ceil(coreWidth)` | - |

These parameters allow for tuning the ROB size and organization to match performance requirements and area constraints.

Sources: [src/main/scala/v4/common/parameters.scala:30](), [src/main/scala/v4/common/parameters.scala:332-334]()

## Implementation Details

The ROB is instantiated in the BoomCore class and interfaces with various components through I/O ports:

```scala
val rob = Module(new Rob(
  numIrfWritePorts + numFpWakeupPorts,
  trace
))
```

Key ROB interfaces include:
- `io.enq_valids`: Signals from dispatch for valid uops to enqueue
- `io.enq_uops`: Uops to be enqueued from dispatch
- `io.commit.valids`: Valid signals for committing instructions
- `io.commit.uops`: Uops that are being committed
- `io.flush.valid`: Signal to flush the pipeline on exceptions or mispredictions
- `io.empty`: Signal indicating the ROB is empty
- `io.brupdate`: Branch update information for handling branch resolution

The ROB also uses the `csr_stall` signal from the CSR file to stall commits when needed, and provides debug timestamp information through `debug_tsc_reg`.

Sources: [src/main/scala/v4/exu/core.scala:160-163](), [src/main/scala/v4/exu/core.scala:784-788]()

---

# Page: Configuration Parameters

# Configuration Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)

</details>



This page documents the configuration parameters available in the Berkeley Out-of-Order Machine (BOOM) processor core. BOOM is designed to be highly configurable, allowing users to customize various aspects of the processor to meet specific performance, area, and power targets. For information about building and testing different BOOM configurations, see [Building and Testing BOOM](#3).

## Overview of Configuration System

The BOOM processor uses a Scala-based configuration system that allows for extensive customization of the microarchitecture. Configuration parameters are primarily defined in the `BoomCoreParams` case class, which is used to instantiate and parameterize the processor implementation.

```mermaid
graph TB
    subgraph "Configuration Flow"
        params["BoomCoreParams"]
        chipyard["Chipyard Generator"]
        config["Configuration Classes"]
        boom["BOOM Core Instance"]
        HasBoom["HasBoomCoreParameters Trait"]
        
        config -->|"Defines"| params
        params -->|"Consumed by"| HasBoom
        HasBoom -->|"Mixed into"| boom
        params -->|"Passed to"| chipyard
        chipyard -->|"Generates"| boom
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:24-147]()

## Core Pipeline Width Parameters

These parameters control the overall width of various pipeline stages, which directly impacts the throughput and area of the processor.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `fetchWidth` | Number of instructions fetched per cycle | 4 |
| `decodeWidth` | Number of instructions decoded per cycle | 1 |
| `lsuWidth` | Number of load/store operations executed per cycle | 1 |
| `coreWidth` | Width of decode, rename, ROB, and commit (derived from `decodeWidth`) | Same as `decodeWidth` |

The core width parameters must follow certain constraints:
- `fetchWidth` must be a power of 2
- `coreWidth` must be less than or equal to `fetchWidth`

```mermaid
graph TB
    subgraph "Pipeline Width Relations"
        fetchWidth["fetchWidth (Fetch)"]
        decodeWidth["decodeWidth (Decode)"]
        coreWidth["coreWidth (Rename/Dispatch)"]
        issueWidth["issueWidth (Issue)"]
        memWidth["lsuWidth (Memory)"]
        
        fetchWidth -->|"≥"| decodeWidth
        decodeWidth -->|"="| coreWidth
        coreWidth -->|"feeds"| issueWidth
        issueWidth -->|"contains"| memWidth
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:28-29](), [src/main/scala/v4/common/parameters.scala:36](), [src/main/scala/v4/common/parameters.scala:202-206]()

## Pipeline Structures and Buffers

These parameters define the sizes of key pipeline structures, affecting the out-of-order execution capabilities and performance of the processor.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `numRobEntries` | Size of the Reorder Buffer | 32 |
| `numFetchBufferEntries` | Size of the buffer between fetch and decode | 8 |
| `maxBrCount` | Maximum number of branches in flight | 4 |
| `ftq` | Fetch Target Queue parameters | `FtqParameters(nEntries=16)` |
| `numRxqEntries` | Size of RoCC execute queue | 4 |
| `numRcqEntries` | Size of RoCC commit queue | 8 |

Key constraints:
- `numRobEntries` must be a multiple of `coreWidth`
- `maxBrCount` must be at least 2
- `numLdqEntries-1` and `numStqEntries-1` must be greater than `coreWidth`

```mermaid
graph TB
    subgraph "Pipeline Structures"
        ROB["Reorder Buffer (numRobEntries)"]
        FTQ["Fetch Target Queue (ftq.nEntries)"]
        FB["Fetch Buffer (numFetchBufferEntries)"]
        BrCount["Branch Tracking (maxBrCount)"]
        
        FTQ -->|"feeds"| FB
        FB -->|"feeds"| ROB
        BrCount -->|"tracks branches in"| ROB
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:30](), [src/main/scala/v4/common/parameters.scala:47](), [src/main/scala/v4/common/parameters.scala:46](), [src/main/scala/v4/common/parameters.scala:66]()

## Execution Units Configuration

BOOM provides multiple issue queues and execution units that can be configured for different performance targets.

### Issue Queue Parameters

The `issueParams` sequence defines the different issue queues in the processor:

```scala
issueParams: Seq[IssueParams] = Seq(
  IssueParams(issueWidth=2, numEntries=8, iqType=IQ_MEM, dispatchWidth=1),
  IssueParams(issueWidth=1, numEntries=8, iqType=IQ_UNQ, dispatchWidth=1),
  IssueParams(issueWidth=1, numEntries=8, iqType=IQ_ALU, dispatchWidth=1),
  IssueParams(issueWidth=1, numEntries=8, iqType=IQ_FP , dispatchWidth=1))
```

Each issue queue has:
- `issueWidth`: Number of instructions that can be issued per cycle
- `numEntries`: Size of the issue queue
- `iqType`: Type of issue queue (MEM, UNQ, ALU, FP)
- `dispatchWidth`: Number of instructions that can be dispatched to the queue per cycle

Other execution unit parameters:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `imulLatency` | Integer multiplication latency | 3 |
| `intToFpLatency` | Latency for integer to floating-point conversions | 2 |
| `fpu` | Floating-point unit parameters | `FPUParams(sfmaLatency=4, dfmaLatency=4, divSqrt=true)` |

```mermaid
flowchart TB
    subgraph "Execution Resources"
        dispatch["Dispatch"]
        
        subgraph "Issue Queues"
            iqMem["IQ_MEM (numEntries=8, issueWidth=2)"]
            iqUnq["IQ_UNQ (numEntries=8, issueWidth=1)"]
            iqAlu["IQ_ALU (numEntries=8, issueWidth=1)"]
            iqFp["IQ_FP (numEntries=8, issueWidth=1)"]
        end
        
        subgraph "Execution Units"
            lsu["Load/Store Units"]
            alu["ALU Units"]
            unq["Unique Units (Mul/Div/CSR/RoCC)"]
            fpu["FP Units"]
        end
        
        dispatch --> iqMem & iqUnq & iqAlu & iqFp
        iqMem --> lsu
        iqAlu --> alu
        iqUnq --> unq
        iqFp --> fpu
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:31-35](), [src/main/scala/v4/common/parameters.scala:67-69](), [src/main/scala/v4/common/parameters.scala:93]()

## Register Files Configuration

BOOM has separate register files for integer, floating-point, and immediate values, all of which are configurable.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `numIntPhysRegisters` | Number of integer physical registers | 48 |
| `numFpPhysRegisters` | Number of floating-point physical registers | 48 |
| `numImmPhysRegisters` | Number of immediate physical registers | 32 |
| `numIrfReadPorts` | Number of integer register file read ports | 3 |
| `numFrfReadPorts` | Number of floating-point register file read ports | 3 |
| `numIrfBanks` | Number of integer register file banks | 1 |
| `numFrfBanks` | Number of floating-point register file banks | 1 |

Key constraints:
- `numIntPhysRegisters` must be at least (32 + coreWidth)
- `numFpPhysRegisters` must be at least (32 + coreWidth)

```mermaid
graph TB
    subgraph "Register Files"
        irf["Integer Register File (numIntPhysRegisters)"]
        frf["Floating-Point Register File (numFpPhysRegisters)"]
        immrf["Immediate Register File (numImmPhysRegisters)"]
        
        subgraph "Integer Register File Details"
            irfBanks["numIrfBanks"]
            irfPorts["numIrfReadPorts"]
        end
        
        subgraph "FP Register File Details"
            frfBanks["numFrfBanks"]
            frfPorts["numFrfReadPorts"]
        end
        
        irf --- irfBanks
        irf --- irfPorts
        frf --- frfBanks
        frf --- frfPorts
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:39-41](), [src/main/scala/v4/common/parameters.scala:42-43](), [src/main/scala/v4/common/parameters.scala:44-45]()

## Memory System Configuration

These parameters configure the load/store unit and memory access behavior.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `numLdqEntries` | Number of load queue entries | 8 |
| `numStqEntries` | Number of store queue entries | 8 |
| `numDCacheBanks` | Number of data cache banks | 1 |
| `dcacheSinglePorted` | Whether the D-cache is single-ported | false |
| `enableFastLoadUse` | Optimize load-to-use latency | false |
| `enableStLdForwarding` | Enable store-to-load forwarding | false |
| `enableAgenStage` | Enable separate address generation stage | false |
| `enableLoadToStoreForwarding` | Enable load-to-store forwarding | true |

```mermaid
graph TB
    subgraph "Memory System"
        lsu["Load/Store Unit"]
        ldq["Load Queue (numLdqEntries)"]
        stq["Store Queue (numStqEntries)"]
        dcache["D-Cache (numDCacheBanks)"]
        
        lsu --> ldq
        lsu --> stq
        ldq --> dcache
        stq --> dcache
        
        subgraph "Memory Optimizations"
            fastLU["enableFastLoadUse"]
            stLdFwd["enableStLdForwarding"]
            agenStage["enableAgenStage"]
            ldStFwd["enableLoadToStoreForwarding"]
        end
        
        fastLU -.-> ldq
        stLdFwd -.-> stq
        agenStage -.-> lsu
        ldStFwd -.-> stq
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:37-38](), [src/main/scala/v4/common/parameters.scala:72](), [src/main/scala/v4/common/parameters.scala:73](), [src/main/scala/v4/common/parameters.scala:52-60]()

## Branch Prediction Configuration

These parameters configure the branch prediction units and behavior.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `enableBranchPrediction` | Enable branch prediction | true |
| `branchPredictor` | Function that constructs the branch predictor | Default implementation |
| `globalHistoryLength` | Length of the global history register | 64 |
| `localHistoryLength` | Length of the local history table entries | 32 |
| `localHistoryNSets` | Number of sets in the local history table | 128 |
| `numRasEntries` | Number of return address stack entries | 32 |
| `enableRasTopRepair` | Enable RAS top entry repair | true |
| `enableGHistStallRepair` | Enable global history stall repair | true |
| `enableBTBFastRepair` | Enable BTB fast repair | true |

```mermaid
graph TB
    subgraph "Branch Prediction System"
        bpd["Branch Predictor (branchPredictor)"]
        gHist["Global History (globalHistoryLength)"]
        lHist["Local History (localHistoryLength, localHistoryNSets)"]
        ras["Return Address Stack (numRasEntries)"]
        
        bpd --- gHist
        bpd --- lHist
        bpd --- ras
        
        subgraph "Repair Mechanisms"
            rasRepair["enableRasTopRepair"]
            gHistRepair["enableGHistStallRepair"]
            btbRepair["enableBTBFastRepair"]
        end
        
        rasRepair -.-> ras
        gHistRepair -.-> gHist
        btbRepair -.-> bpd
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:80-87](), [src/main/scala/v4/common/parameters.scala:57-59]()

## Standard BOOM Configurations

BOOM comes with several standard configurations, each targeting different performance and area tradeoffs.

| Configuration | Description |
|---------------|-------------|
| Small BOOM | Minimal configuration for smaller area and lower power |
| Medium BOOM | Balanced configuration for moderate performance |
| Large BOOM | High-performance configuration with more execution resources |
| Mega BOOM | Maximum performance configuration with wide pipeline and many execution units |

Each standard configuration sets different values for the key parameters, such as:
- Pipeline widths
- Buffer sizes
- Number of execution units
- Register file sizes
- Branch prediction complexity

```mermaid
graph LR
    subgraph "BOOM Size Configurations"
        Small["Small BOOM"]
        Medium["Medium BOOM"]
        Large["Large BOOM"]
        Mega["Mega BOOM"]
        
        Small -->|"Increasing Performance"| Medium
        Medium -->|"Increasing Performance"| Large
        Large -->|"Increasing Performance"| Mega
        
        Small -->|"Increasing Area"| Medium
        Medium -->|"Increasing Area"| Large
        Large -->|"Increasing Area"| Mega
    end
```

Sources: [README.md:14-26]()

## Debug and Feature Enable Parameters

BOOM provides several debug features and optimizations that can be enabled or disabled.

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `enableCommitLogPrintf` | Enable commit log printing | false |
| `enableBranchPrintf` | Enable branch predictor debugging output | false |
| `enableMemtracePrintf` | Enable memory access tracing | false |
| `enableConservativeSNI` | Enable conservative speculative non-interference | false |
| `useFetchMonitor` | Enable fetch monitor | true |
| `trace` | Enable tracing | false |

```mermaid
graph TB
    subgraph "Debug Features"
        commit["enableCommitLogPrintf"]
        branch["enableBranchPrintf"]
        memtrace["enableMemtracePrintf"]
        fetchmon["useFetchMonitor"]
        trace["trace"]
        
        commit --> rob["ROB"]
        branch --> bpd["Branch Predictor"]
        memtrace --> lsu["LSU"]
        fetchmon --> ifu["IFU"]
        trace --> core["Core"]
    end
```

Sources: [src/main/scala/v4/common/parameters.scala:120-125](), [src/main/scala/v4/common/parameters.scala:91](), [src/main/scala/v4/common/parameters.scala:117]()

## Configuring BOOM in Chipyard

To configure a BOOM processor in Chipyard, you create a configuration class that sets the desired parameters. This is typically done by extending existing configuration classes and overriding specific parameters.

```scala
class CustomBoomConfig extends Config(
  new WithNBoomCores(1) ++                     // Single BOOM core
  new WithRenameLatency(2) ++                  // Rename latency of 2 cycles
  new WithNSmallBooms ++                       // Use SmallBoom configuration
  new WithL2TLBEntries(1024) ++                // 1024 L2 TLB entries
  new freechips.rocketchip.system.BaseConfig() // Base configuration
)
```

The output of the string representation of the BOOM core provides a summary of the configuration:

```
===Other Core Params===
Fetch Width           : 4
Decode Width          : 1
Issue Width           : 5
ROB Size              : 32
Issue Window Size     : Seq(8, 8, 8, 8)(Age-based Priority)
Load/Store Unit Size  : 8/8
Num Int Phys Registers: 48
Num FP  Phys Registers: 48
Load-to-use delay     : 5
Max Branch Count      : 4
```

Sources: [src/main/scala/v4/exu/core.scala:364-374]()

## Performance Implications of Configuration Parameters

The configuration parameters directly impact the performance, area, and power of the BOOM processor. Here are some key relationships:

1. **Pipeline Width**: Wider pipelines (higher `fetchWidth`, `decodeWidth`, etc.) increase throughput but also increase area and power.

2. **Buffer Sizes**: Larger buffers (`numRobEntries`, `numFetchBufferEntries`, etc.) improve performance by allowing more in-flight instructions but increase area.

3. **Execution Resources**: More execution units and issue queue entries improve throughput for specific instruction types but increase area and complexity.

4. **Branch Prediction**: More sophisticated branch prediction (larger history lengths, more predictor structures) improves performance on branchy code but increases area and power.

5. **Register Files**: More physical registers enable more parallelism but increase area and register file access latency.

Understanding these tradeoffs is essential for selecting the appropriate BOOM configuration for your specific needs.

Sources: [src/main/scala/v4/common/parameters.scala:24-147](), [src/main/scala/v4/exu/core.scala:364-388]()

---

# Page: Building and Testing BOOM

# Building and Testing BOOM

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/README.md](.circleci/README.md)
- [.circleci/build-run-csmith-tests.sh](.circleci/build-run-csmith-tests.sh)
- [.circleci/build-toolchains.sh](.circleci/build-toolchains.sh)
- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/create-hash.sh](.circleci/create-hash.sh)
- [.circleci/defaults.sh](.circleci/defaults.sh)
- [.circleci/do-rtl-build.sh](.circleci/do-rtl-build.sh)
- [.circleci/prepare-for-rtl-build.sh](.circleci/prepare-for-rtl-build.sh)
- [.circleci/run-tests.sh](.circleci/run-tests.sh)
- [.gitignore](.gitignore)
- [CHIPYARD.hash](CHIPYARD.hash)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)

</details>



This document provides comprehensive instructions for building and testing the BOOM (Berkeley Out-of-Order Machine) processor. It covers local development workflows, available configurations, test suites, and continuous integration infrastructure. For information about BOOM's architecture and design, see [BOOM Architecture Overview](#2), and for developer-specific information, see [Developer Guide](#4).

## Build Environment Prerequisites

Before building BOOM, you need to set up the necessary environment:

1. **RISC-V Toolchain**: Required for compiling and testing RISC-V programs
2. **Chipyard Dependencies**: BOOM is built within the Chipyard framework
3. **Verilator**: For RTL simulation
4. **SBT or Mill**: Scala build tools

BOOM requires Chisel version 6.5.0 and depends on several RocketChip libraries, as specified in the build files.

Sources: [build.sbt:3-36](), [build.sc:1-36]()

## BOOM Configurations

BOOM provides multiple pre-defined configurations with different performance/area tradeoffs:

| Configuration | Description | Test Suite Coverage |
|---------------|-------------|-------------------|
| SmallBoomConfig | Minimal configuration | Assembly & benchmark tests |
| MediumBoomConfig | Balanced configuration | Assembly & benchmark tests |
| LargeBoomConfig | High-performance configuration | Benchmark tests only |
| MegaBoomConfig | Maximum performance configuration | Benchmark tests only |
| SmallRV32BoomConfig | 32-bit variant | Assembly tests only |
| HwachaLargeBoomConfig | With vector acceleration | Vector tests only |

Sources: [.circleci/defaults.sh:136-148](), [.circleci/run-tests.sh:31-60]()

## Building BOOM

### Using SBT

BOOM can be built using SBT (Scala Build Tool), which is configured in `build.sbt`:

```bash
# At the root of the BOOM repository
sbt compile
```

The build depends on several Chisel and RocketChip libraries that are automatically fetched from Maven repositories.

### Using Mill

Alternatively, BOOM can be built using Mill:

```bash
# At the root of the BOOM repository
mill boom.compile
```

### Building with Chipyard

The recommended way to build and test BOOM is through the Chipyard framework:

```mermaid
flowchart TD
    subgraph "Build Process"
        A["Clone Chipyard"]
        B["Initialize Submodules"]
        C["Setup Toolchain"]
        D["Build BOOM Configuration"]
        E["Run Tests"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    style A fill:#f5f5f5,stroke:#333,stroke-width:1px
    style B fill:#f5f5f5,stroke:#333,stroke-width:1px
    style C fill:#f5f5f5,stroke:#333,stroke-width:1px
    style D fill:#f5f5f5,stroke:#333,stroke-width:1px
    style E fill:#f5f5f5,stroke:#333,stroke-width:1px
```

To build a specific BOOM configuration through Chipyard:

```bash
cd sims/verilator
make CONFIG=SmallBoomConfig
```

Sources: [.circleci/do-rtl-build.sh:1-62](), [.circleci/prepare-for-rtl-build.sh:1-44]()

## Testing BOOM

BOOM has comprehensive test infrastructure covering different types of tests:

### 1. RISC-V Tests

These are standard RISC-V ISA tests from the official RISC-V test suite:

```bash
# Run assembly tests
make run-asm-tests-fast

# Run benchmark tests
make run-bmark-tests-fast
```

Different configurations have different test coverage as noted in the configuration table above.

Sources: [.circleci/run-tests.sh:18-29]()

### 2. Csmith Random Tests

BOOM includes support for running Csmith-generated random C programs to stress-test the processor:

```bash
cd util/csmith
./install-csmith.sh
./run-csmith.sh --sim PATH_TO_SIMULATOR --run NUMBER_OF_TESTS
```

These tests are particularly useful for finding bugs in the processor pipeline and memory system.

Sources: [.circleci/build-run-csmith-tests.sh:1-28]()

## Continuous Integration

BOOM uses CircleCI for continuous integration testing. The CI pipeline runs a comprehensive suite of tests for different BOOM configurations.

```mermaid
flowchart TD
    subgraph "CircleCI Workflow"
        ToolchainBuild["Install RISC-V Toolchain"]
        ESPBuild["Install ESP Toolchain (for Hwacha)"]
        PrepEnv["Prepare Build Environment"]
        
        subgraph "Configuration Builds"
            SmallBuild["Build SmallBoomConfig"]
            MediumBuild["Build MediumBoomConfig"]
            LargeBuild["Build LargeBoomConfig"]
            MegaBuild["Build MegaBoomConfig"]
            HwachaBuild["Build HwachaBoomConfig"]
        end
        
        subgraph "Tests"
            RISCVTests["RISC-V ISA Tests"]
            CsmithTests["Csmith Random Tests"]
            VectorTests["Vector Tests (for Hwacha)"]
        end
        
        subgraph "FireSim Integration"
            BuildAFI["Build FPGA Image"]
            PrepareWorkloads["Prepare Workloads"]
            RunWorkloads["Run on FPGA"]
        end
    end
    
    ToolchainBuild --> PrepEnv
    ESPBuild --> PrepEnv
    PrepEnv --> SmallBuild & MediumBuild & LargeBuild & MegaBuild
    ESPBuild --> HwachaBuild
    
    SmallBuild & MediumBuild --> RISCVTests & CsmithTests
    LargeBuild & MegaBuild --> RISCVTests & CsmithTests
    HwachaBuild --> VectorTests
    
    LargeBuild --> BuildAFI
    BuildAFI --> PrepareWorkloads
    PrepareWorkloads --> RunWorkloads
    
    style ToolchainBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style ESPBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PrepEnv fill:#f5f5f5,stroke:#333,stroke-width:1px
    style SmallBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MediumBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LargeBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style MegaBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style HwachaBuild fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RISCVTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CsmithTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style VectorTests fill:#f5f5f5,stroke:#333,stroke-width:1px
    style BuildAFI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PrepareWorkloads fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunWorkloads fill:#f5f5f5,stroke:#333,stroke-width:1px
```

The CI workflow includes:

1. **Toolchain Installation**: Installing the required RISC-V and ESP (for Hwacha) toolchains
2. **Build Environment Preparation**: Setting up the Chipyard dependencies
3. **Configuration Builds**: Building different BOOM configurations
4. **Test Execution**: Running RISC-V tests and Csmith random tests
5. **FireSim Integration**: For larger configurations, testing on FPGA

Sources: [.circleci/config.yml:489-580]()

### FireSim Integration

For more extensive testing and performance evaluation, BOOM can be run on FPGAs using FireSim:

```mermaid
flowchart LR
    subgraph "BOOM Repository"
        BoomCore["BOOM Core"]
    end
    
    subgraph "CI Process"
        BuildAFI["Build FPGA Image (AFI)"]
        CreateWorkload["Create Workload"]
        LaunchFarm["Launch FPGA Farm"]
        RunSimulation["Run Simulation"]
        CollectResults["Collect Results"]
    end
    
    BoomCore --> BuildAFI
    BuildAFI --> CreateWorkload
    CreateWorkload --> LaunchFarm
    LaunchFarm --> RunSimulation
    RunSimulation --> CollectResults
    
    style BoomCore fill:#f5f5f5,stroke:#333,stroke-width:1px
    style BuildAFI fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CreateWorkload fill:#f5f5f5,stroke:#333,stroke-width:1px
    style LaunchFarm fill:#f5f5f5,stroke:#333,stroke-width:1px
    style RunSimulation fill:#f5f5f5,stroke:#333,stroke-width:1px
    style CollectResults fill:#f5f5f5,stroke:#333,stroke-width:1px
```

FireSim allows running larger workloads including:
- Linux distributions (Buildroot, Fedora)
- CoreMark benchmarks
- SPEC CPU benchmarks

For more details on FireSim integration, see [FireSim Integration](#3.2).

Sources: [.circleci/config.yml:582-641]()

## Troubleshooting Common Issues

### Build Issues

1. **Missing Dependencies**: Ensure all dependencies are installed by following the Chipyard setup
2. **Version Mismatches**: BOOM requires specific versions of Chisel (6.5.0) and Rocket-Chip libraries
3. **Memory Issues**: Building large configurations may require more memory, adjust Java memory settings if needed

### Test Failures

1. **Test Environment**: Ensure RISCV environment variables are set correctly
2. **Simulator Issues**: Verilator version compatibility issues may arise, BOOM is tested with Verilator 4.034
3. **Path Issues**: Ensure the simulator path is correctly specified for test scripts

Sources: [.circleci/defaults.sh:104]()

## Performance Evaluation

BOOM can be evaluated using various benchmark suites:

| Benchmark | Configuration | Description |
|-----------|--------------|-------------|
| CoreMark | LargeBoomConfig | Industry-standard CPU benchmark |
| SPEC17 IntSpeed | LargeBoomConfig | Compute-intensive integer benchmarks |
| Linux Boot | LargeBoomConfig | Full system emulation with Linux |

These benchmarks are typically run on FPGA using FireSim for better performance and can be used to compare different BOOM configurations or track performance improvements across versions.

Sources: [.circleci/config.yml:432-444]()

This page covers the essentials of building and testing BOOM. For detailed architectural information, refer to [BOOM Architecture Overview](#2), and for information about BOOM's CI/CD infrastructure, see [CI/CD Infrastructure](#3.1).

---

# Page: CI/CD Infrastructure

# CI/CD Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/README.md](.circleci/README.md)
- [.circleci/build-run-csmith-tests.sh](.circleci/build-run-csmith-tests.sh)
- [.circleci/build-toolchains.sh](.circleci/build-toolchains.sh)
- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/create-hash.sh](.circleci/create-hash.sh)
- [.circleci/defaults.sh](.circleci/defaults.sh)
- [.circleci/do-rtl-build.sh](.circleci/do-rtl-build.sh)
- [.circleci/prepare-for-rtl-build.sh](.circleci/prepare-for-rtl-build.sh)
- [.circleci/run-tests.sh](.circleci/run-tests.sh)
- [CHIPYARD.hash](CHIPYARD.hash)

</details>



## Purpose and Scope

This document describes the Continuous Integration and Continuous Deployment (CI/CD) infrastructure used in the RISC-V BOOM project. It covers the CircleCI configuration, automated testing workflows, build processes, and FireSim integration. For information about how to run tests locally, see [Building and Testing BOOM](#3), and for details on FireSim integration, see [FireSim Integration](#3.2).

## Overview

The BOOM project uses CircleCI as its primary CI/CD platform to automate building and testing various BOOM configurations. The infrastructure ensures that code changes don't break existing functionality by running tests across multiple BOOM configurations.

```mermaid
flowchart TB
    subgraph "CI/CD Process"
        direction TB
        PR["Pull Request"]
        Build["Build Toolchains/Environment"]
        Config["Configure BOOM Variants"]
        Test["Run Tests"]
        FS["FireSim Integration"]
        Report["Results & Reporting"]
        
        PR --> Build
        Build --> Config
        Config --> Test
        Test --> Report
        Test --> FS
        FS --> Report
    end
    
    subgraph "Test Configurations"
        SmallBoom["SmallBoomConfig"]
        MediumBoom["MediumBoomConfig"]
        LargeBoom["LargeBoomConfig"]
        MegaBoom["MegaBoomConfig"]
        HwachaBoom["HwachaLargeBoomConfig"]
        RV32Boom["SmallRV32BoomConfig"]
    end
    
    subgraph "Test Types"
        direction TB
        RISCV["RISC-V ISA Tests"]
        CSMITH["Csmith Random Tests"]
        Benchmark["Benchmark Tests"]
        Workloads["FireSim Workloads"]
    end
    
    Config --> SmallBoom & MediumBoom & LargeBoom & MegaBoom & HwachaBoom & RV32Boom
    SmallBoom & MediumBoom & LargeBoom & MegaBoom & HwachaBoom & RV32Boom --> Test
    Test --> RISCV & CSMITH & Benchmark & Workloads
```

Sources: [.circleci/config.yml:174-640](), [.circleci/defaults.sh:141-149]()

## CircleCI Configuration

The CI/CD infrastructure is primarily defined in the CircleCI configuration file. It specifies the execution environments, pipeline parameters, workflows, and jobs.

### Execution Environment

Tests run in a Docker container with the following specifications:

```
Docker Image: ucbbar/chipyard-image:1.0.1
JVM Options: -Xmx3200m (maximum heap limit)
```

Sources: [.circleci/config.yml:11-17]()

### Pipeline Parameters

The pipeline supports various parameters to control workflow execution and enable conditional job running:

- Configuration parameters for BOOM variants (e.g., `smallboom`, `mediumboom`, `largeboom`)
- FireSim workload parameters (e.g., `largefireboom_buildroot`, `largefireboom_fedora`)
- Toolchain cache versioning

Sources: [.circleci/config.yml:18-66]()

### Main Workflows

```mermaid
flowchart TD
    subgraph "CircleCI Workflows"
        direction LR
        BuildTest["build-and-test-boom-configs"]
        InitFireSim["init-firesim"]
        FinishAFI["finish-firesim-afi"]
        LaunchWorkloads["launch-firesim-workloads"]
        FinishWorkload["finish-firesim-workload"]
    end
    
    subgraph "Key Jobs"
        Tools["install-riscv-toolchain
        install-esp-toolchain"]
        Prepare["prepare-build-environment"]
        Configs["prepare-smallboomconfig
        prepare-mediumboomconfig
        prepare-largeboomconfig
        prepare-megaboomconfig
        prepare-hwachaboomconfig"]
        Tests["run-csmith-tests
        run-riscv-tests"]
        FSim["initialize-manager
        build-*-workloads
        launch-*-afi-build"]
    end
    
    BuildTest --> Tools
    BuildTest --> Prepare
    BuildTest --> Configs
    BuildTest --> Tests
    
    InitFireSim --> FSim
    
    Configs --> Tests
    Tools --> Configs
    Prepare --> Configs
```

Sources: [.circleci/config.yml:489-641]()

## Build and Test Process

### Toolchain Building

The CI pipeline first builds the necessary toolchains (RISC-V and ESP tools) using the `build-toolchains.sh` script. These toolchains are cached to speed up subsequent builds.

```
Step 1: Check out specific Chipyard version (defined in CHIPYARD.hash)
Step 2: Build toolchains using Chipyard's build-toolchains.sh script
Step 3: Cache toolchains for future use
```

Sources: [.circleci/build-toolchains.sh:1-33](), [.circleci/config.yml:78-100]()

### Environment Preparation

Before running tests, the CI system prepares the build environment by:

1. Setting up Chipyard and its submodules
2. Installing Verilator for RTL simulation
3. Configuring the BOOM repository within Chipyard

Sources: [.circleci/prepare-for-rtl-build.sh:1-44](), [.circleci/config.yml:185-204]()

### RTL Build Process

For each BOOM configuration, the CI system:

1. Prepares the RTL using the configuration-specific parameters
2. Builds the Verilog using Verilator
3. Caches the build results for test execution

The RTL builds run on a remote server configured in the CircleCI environment variables.

Sources: [.circleci/do-rtl-build.sh:1-62](), [.circleci/config.yml:102-133]()

## Test Configurations and Types

### Supported Configurations

The CI system tests the following BOOM configurations:

| Configuration | Description | Tests |
|---------------|-------------|-------|
| SmallBoomConfig | Small BOOM core | RISC-V tests, Csmith tests |
| MediumBoomConfig | Medium BOOM core | RISC-V tests, Csmith tests |
| LargeBoomConfig | Large BOOM core | RISC-V tests, Csmith tests |
| MegaBoomConfig | Mega BOOM core | RISC-V tests, Csmith tests |
| HwachaLargeBoomConfig | BOOM with Hwacha vector accelerator | RISC-V tests |
| SmallRV32BoomConfig | Small BOOM with 32-bit RISC-V | RISC-V tests |

Sources: [.circleci/defaults.sh:141-149](), [.circleci/config.yml:213-244]()

### Test Types

#### RISC-V ISA Tests

These tests verify compliance with the RISC-V instruction set architecture. They are run using the `run-tests.sh` script.

```
make run-asm-tests-fast    # Assembly tests
make run-bmark-tests-fast  # Benchmark tests
```

Sources: [.circleci/run-tests.sh:1-61](), [.circleci/config.yml:254-339]()

#### Csmith Random Tests

Csmith generates random C programs to test the correctness of the BOOM implementations. These tests help catch bugs that might not be detected by standard test suites.

```
Step 1: Install Csmith
Step 2: Run random tests (40-50 iterations)
Step 3: Verify correctness of execution
```

Sources: [.circleci/build-run-csmith-tests.sh:1-28](), [.circleci/config.yml:245-304]()

## FireSim Integration

The CI/CD pipeline integrates with FireSim to perform FPGA-accelerated simulation of BOOM configurations on AWS F1 instances.

### FireSim Workflow

```mermaid
flowchart TD
    subgraph "FireSim CI Workflow"
        direction TB
        Init["Initialize Manager
        - Setup AWS Manager Instance
        - Configure FireSim"]
        
        BuildAFI["Build FPGA Images (AFI)
        - Generate BOOM RTL
        - Synthesize for FPGA"]
        
        BuildSW["Build Software Workloads
        - Buildroot
        - Fedora
        - CoreMark
        - SPEC17"]
        
        RunSim["Launch Simulations
        - Configure Workloads
        - Run on F1 Instances"]
        
        Collect["Collect Results
        - Performance Metrics
        - Correctness Checking"]
        
        Init --> BuildAFI
        Init --> BuildSW
        BuildAFI --> RunSim
        BuildSW --> RunSim
        RunSim --> Collect
    end
```

Sources: [.circleci/config.yml:342-486](), [.circleci/README.md:20-54]()

### FireSim Configuration

The CI pipeline is configured to build and test a `LargeFireBoom` configuration on AWS. It supports several workloads:

- Buildroot Linux
- Fedora Linux
- CoreMark benchmarks
- SPEC17 benchmark suite

The pipeline automates the entire process from building the FPGA image to running the workloads and collecting results.

Sources: [.circleci/config.yml:582-641](), [.circleci/defaults.sh:119-128]()

## Extending the CI/CD Pipeline

### Adding New BOOM Configurations

To add a new BOOM configuration to the CI pipeline:

1. Define the configuration mapping in `defaults.sh`
2. Add prepare and test jobs in `config.yml`
3. Add the jobs to the workflow in `config.yml`

Sources: [.circleci/defaults.sh:141-149](), [.circleci/config.yml:213-339]()

### Configuring FireSim Workloads

To add or modify FireSim workloads:

1. Add workload parameters in the pipeline parameters section
2. Create build jobs for the workloads
3. Add run steps in the `launch-*-workloads` job
4. Configure the completion handling in `*-workload-finished` job

Sources: [.circleci/config.yml:360-486]()

## Troubleshooting

Common issues with the CI/CD pipeline:

1. **Build Failures**:
   - Check toolchain compatibility
   - Verify Docker image version
   - Ensure sufficient memory for builds

2. **FireSim Issues**:
   - AWS connectivity problems
   - AFI build failures
   - Instance termination

For FireSim-specific troubleshooting, refer to the FireSim documentation in the `.circleci/README.md` file.

Sources: [.circleci/README.md:20-54]()

---

# Page: FireSim Integration

# FireSim Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/README.md](.circleci/README.md)
- [.circleci/build-run-csmith-tests.sh](.circleci/build-run-csmith-tests.sh)
- [.circleci/build-toolchains.sh](.circleci/build-toolchains.sh)
- [.circleci/config.yml](.circleci/config.yml)
- [.circleci/create-hash.sh](.circleci/create-hash.sh)
- [.circleci/defaults.sh](.circleci/defaults.sh)
- [.circleci/do-rtl-build.sh](.circleci/do-rtl-build.sh)
- [.circleci/prepare-for-rtl-build.sh](.circleci/prepare-for-rtl-build.sh)
- [.circleci/run-tests.sh](.circleci/run-tests.sh)
- [CHIPYARD.hash](CHIPYARD.hash)
- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the technical integration of BOOM with FireSim, which enables FPGA-accelerated cycle-accurate simulation of BOOM cores on AWS F1 instances. It covers the integration architecture, supported configurations, workloads that can be run on FireSim, and the Continuous Integration (CI) infrastructure that automates the building and testing of BOOM on FireSim. For general information about building and testing BOOM, see [Building and Testing BOOM](#3).

## Integration Architecture

BOOM integrates with FireSim through the Chipyard SoC generator framework. This integration follows a specific technical flow that transforms BOOM RTL into FPGA-accelerated simulators.

### BOOM to FireSim Flow

```mermaid
graph TB
    subgraph "BOOM RTL Generation"
        BOOM["BOOM Core"]
        Chipyard["Chipyard SoC Generator"]
        BOOM --> Chipyard
    end
    
    subgraph "FireSim Transformation"
        MIDAS["MIDAS Transform"]
        Synthesis["FPGA Synthesis"]
        AFI["Amazon FPGA Image (AFI)"]
        Chipyard --> MIDAS
        MIDAS --> Synthesis
        Synthesis --> AFI
    end
    
    subgraph "Workload Execution"
        BuildWorkload["Workload Build"]
        RunWorkload["Workload Execution"]
        AFI --> BuildWorkload
        BuildWorkload --> RunWorkload
    end
```

The integration process involves:

1. **RTL Generation**: BOOM RTL is generated using Chipyard's SoC generator
2. **FPGA Transformation**: The RTL is transformed by FireSim's MIDAS (FPGA-accelerated Hardware Simulation) into a simulation model
3. **Synthesis**: The simulation model is synthesized for AWS F1 FPGAs to create an Amazon FPGA Image (AFI)
4. **Workload Execution**: Compiled workloads are run on the FPGA-accelerated simulator

Sources: [README.md:38-40](), [.circleci/defaults.sh:124-126](), [.circleci/config.yml:384-395]()

## Supported BOOM Configurations

### LargeFireBoom

The primary BOOM configuration used with FireSim in the CI infrastructure is **LargeFireBoom**, which is defined in the CI configuration:

```mermaid
graph TD
    LargeFireBoom["LargeFireBoom Configuration"] --> SingleCore["Single-core BOOM"]
    LargeFireBoom --> NoNIC["No Network Interface"]
    LargeFireBoom --> L2Cache["L2 Cache"]
    LargeFireBoom --> LLC["4MB Last-Level Cache"]
    LargeFireBoom --> DDR3["DDR3 Memory Model"]
```

This configuration is specified in the CI defaults as:

```
afis["largefireboom"]="firesim-boom-singlecore-no-nic-l2-llc4mb-ddr3"
```

The configuration name encodes its characteristics:
- Single-core BOOM processor
- No network interface controller (no-nic)
- L2 cache
- 4MB last-level cache (llc4mb)
- DDR3 memory model

Sources: [.circleci/defaults.sh:150-152]()

## FireSim Workloads

The CI infrastructure supports several workloads for BOOM on FireSim, allowing comprehensive evaluation of the design:

| Workload | Description | Timeout |
|----------|-------------|---------|
| Buildroot Linux | Lightweight Linux distribution for embedded systems | 30m |
| Fedora Linux | Full-featured Linux distribution | 30m |
| CoreMark | Benchmark suite for measuring CPU core performance | 30m |
| SPEC2017 | Industry-standard benchmark suite for CPU performance evaluation | 30h |

These workloads are built and run automatically by the CI infrastructure, with specific jobs for each workload.

Sources: [.circleci/config.yml:360-383](), [.circleci/config.yml:420-444]()

## CI Infrastructure

The CI infrastructure automates the process of building, deploying, and testing BOOM on FireSim. It uses CircleCI to orchestrate the workflow.

### Workflow Overview

```mermaid
graph TD
    subgraph "Initialization"
        Init["initialize-manager"]
        AWSSub["AWS Setup"]
        ChipyardSub["Chipyard Setup"]
        Init --> AWSSub
        Init --> ChipyardSub
    end
    
    subgraph "Building"
        BuildAFI["launch-largefireboom-afi-build"]
        BuildBR["build-largefireboom-buildroot"]
        BuildFedora["build-largefireboom-fedora"]
        BuildCM["build-largefireboom-coremark"]
        BuildSPEC["build-largefireboom-spec17"]
        BuildAFI --> BuildBR
        BuildBR --> BuildFedora
        BuildFedora --> BuildCM
        BuildCM --> BuildSPEC
    end
    
    subgraph "Running"
        RunWL["launch-largefireboom-workloads"]
        RunBR["Run Buildroot"]
        RunFedora["Run Fedora"]
        RunCM["Run CoreMark"]
        RunSPEC["Run SPEC2017"]
        RunWL --> RunBR
        RunWL --> RunFedora
        RunWL --> RunCM
        RunWL --> RunSPEC
    end
    
    subgraph "Finishing"
        FinishWL["largefireboom-workload-finished"]
        Results["Collect Results"]
        FinishWL --> Results
    end
    
    ChipyardSub --> BuildAFI
    BuildSPEC --> RunWL
    RunBR & RunFedora & RunCM & RunSPEC --> FinishWL
```

The CI workflow consists of these main stages:

1. **Initialization**: Sets up the FireSim manager instance on AWS
2. **Building**: Builds the AFI for LargeFireBoom and compiles workloads
3. **Running**: Runs the workloads on the AFI
4. **Finishing**: Collects and analyzes results

Sources: [.circleci/config.yml:582-641](), [.circleci/defaults.sh:107-126]()

### Key CI Jobs

The CI configuration includes several FireSim-related jobs:

| Job | Purpose |
|-----|---------|
| `initialize-manager` | Sets up the FireSim manager instance on AWS |
| `launch-largefireboom-afi-build` | Builds the Amazon FPGA Image for LargeFireBoom |
| `build-largefireboom-buildroot` | Builds the Buildroot workload |
| `build-largefireboom-fedora` | Builds the Fedora workload |
| `build-largefireboom-coremark` | Builds the CoreMark workload |
| `build-largefireboom-spec17-intspeed-test-600` | Builds the SPEC2017 workload |
| `launch-largefireboom-workloads` | Runs workloads on the AFI |
| `largefireboom-workload-finished` | Processes results from workloads |

Sources: [.circleci/config.yml:344-486]()

### Workflow Scheduling

The FireSim CI workflow is scheduled to run:

- Weekly every Thursday on the master branch
- The workflow can also be triggered manually through the CircleCI UI

Sources: [.circleci/config.yml:584-591]()

## Using FireSim with BOOM

To use FireSim with BOOM, you need to:

1. Clone the Chipyard repository, which contains both BOOM and FireSim
2. Configure AWS credentials for FireSim
3. Configure the target BOOM design in FireSim
4. Build the AFI for the BOOM design
5. Deploy the AFI on AWS F1 instances
6. Compile and run workloads on the deployed AFI

The detailed steps for using FireSim with BOOM can be found in the Chipyard and FireSim documentation, as FireSim is integrated into the Chipyard framework rather than being a standalone component of BOOM.

Sources: [README.md:30-40]()

## Troubleshooting

Common issues with FireSim integration include:

### AFI Build Failures
- Check the build logs in the FireSim manager instance
- Verify that AWS credentials are correctly configured
- Ensure the BOOM configuration is compatible with FireSim

### Workload Failures
- Examine the results directory on the manager instance
- Check for compilation errors in the workload build process
- Verify that the workload is compatible with the BOOM architecture

### CI-Specific Issues
- For CI failures, check the CircleCI logs for the specific job that failed
- For manager instance issues, see the FireSim CI notes in the repository

Sources: [.circleci/README.md:20-54]()

## Performance Considerations

When using FireSim with BOOM, be aware of these performance considerations:

1. **Build Time**: AFI builds can take several hours to complete
2. **Simulation Speed**: FireSim provides much faster simulation than software simulators, but is still slower than real hardware
3. **Resource Usage**: Larger BOOM configurations require more FPGA resources and may be more challenging to fit
4. **Cost**: AWS F1 instances have associated costs that should be considered for extended simulations

Sources: [.circleci/config.yml:394](), [.circleci/README.md:25-30]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [build.sbt](build.sbt)
- [build.sc](build.sc)
- [project/build.properties](project/build.properties)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)

</details>



This guide provides essential information for developers who want to modify or extend the BOOM (Berkeley Out-of-Order Machine) processor. It covers development environment setup, code organization, architecture overview, and best practices for extending the codebase. For introductory information about BOOM, see [Introduction to BOOM](#1). For detailed build instructions, refer to [Building and Testing BOOM](#3).

## Development Environment Setup

### Prerequisites

To develop for BOOM, you'll need:

1. **JDK**: Version 8 or newer
2. **SBT or Mill**: Build tools for Scala projects
3. **Verilator**: For RTL simulation (optional)
4. **Git**: For version control
5. **Chipyard**: As BOOM is meant to be used within the Chipyard framework

### Setting Up Your Development Environment

BOOM is not a self-running repository. It should be included as part of a [Chipyard](https://github.com/ucb-bar/chipyard) installation. The current recommended hash of Chipyard is stored in the `CHIPYARD.hash` file.

BOOM can be built using either SBT or Mill:

- **SBT Configuration**: [build.sbt]() specifies dependencies and Scala version
- **Mill Configuration**: [build.sc]() provides the same functionality for Mill builds

Current versions used:
- Scala: 2.13.14
- Chisel: 6.5.0

```mermaid
graph TD
    subgraph "Development Tools"
        JDK["JDK 8+"]
        SBT["SBT 1.9.1+"]
        Mill["Mill"]
        Verilator["Verilator"]
    end

    subgraph "Build Process"
        sources["BOOM Source Code"]
        build["Build Process (SBT/Mill)"]
        chisel["Chisel 6.5.0"]
        dependencies["RocketChip Dependencies"]
        verilog["Generated Verilog"]
    end

    JDK --> build
    SBT --> build
    Mill --> build
    sources --> build
    build --> verilog
    chisel --> build
    dependencies --> build
```

Sources: [README.md:29-36](), [build.sbt:1-36](), [build.sc:1-36](), [project/build.properties:1-2]()

## Code Organization

BOOM's codebase is organized into several key directories and files:

### Key Directories

- `src/main/scala/v4/`: Main source code, organized by subsystem
  - `common/`: Common parameters and traits
  - `exu/`: Execution units
  - `ifu/`: Instruction fetch unit
  - `lsu/`: Load/store unit
  - `util/`: Utility functions and components

### Code Structure

The BOOM core is implemented as a hierarchical composition of modules, each corresponding to a specific component of the processor pipeline.

```mermaid
classDiagram
    class BoomCore {
        +io: CoreBundle
        -alu_exe_units: Seq[ALUExeUnit]
        -mem_exe_units: Seq[MemExeUnit]
        -unq_exe_units: Seq[UniqueExeUnit]
        -fp_pipeline: FpPipeline
        -rob: Rob
    }
    
    class FpPipeline {
        +io: Bundle
        -exe_units: Seq[FPExeUnit]
        -issue_unit: IssueUnit
        -fregfile: BankedRF
    }
    
    class BoomCoreParams {
        +fetchWidth: Int
        +decodeWidth: Int
        +numRobEntries: Int
        +issueParams: Seq[IssueParams]
        +...many configuration parameters
    }
    
    class HasBoomCoreParameters {
        +boomParams: BoomCoreParams
        +coreWidth: Int
        +numRobEntries: Int
        +...derived parameters
    }
    
    BoomCore --> FpPipeline: contains
    BoomCore ..> HasBoomCoreParameters: uses
    HasBoomCoreParameters ..> BoomCoreParams: uses
```

Sources: [src/main/scala/v4/exu/core.scala:1-50](), [src/main/scala/v4/common/parameters.scala:1-25](), [src/main/scala/v4/exu/fp-pipeline.scala:1-30]()

## Architecture Overview

BOOM has the following pipeline stages:

- **Frontend**:
  - if0: Next-PC select
  - if1: I$ access
  - if2: Instruction return
  - if3: Enqueue to fetch buffer
  - if4: Redirect from branch predictor
  - dec: Decode

- **Backend**:
  - ren: Rename1
  - dis: Rename2/Dispatch
  - iss: Issue
  - rrd: Register Read
  - exe: Execute
  - mem: Memory
  - sxt: Sign-extend
  - wb: Writeback
  - com: Commit

```mermaid
graph LR
    subgraph "Frontend Pipeline"
        if0["if0: Next-PC\nSelect"] --> if1
        if1["if1: I$ Access"] --> if2
        if2["if2: Instruction\nReturn"] --> if3
        if3["if3: Enqueue to\nFetch Buffer"] --> if4
        if4["if4: Redirect from\nBPD"] --> dec
        dec["dec: Decode"] --> ren
    end
    
    subgraph "Backend Pipeline"
        ren["ren: Rename1"] --> dis
        dis["dis: Rename2/\nDispatch"] --> iss
        iss["iss: Issue"] --> rrd
        rrd["rrd: Register\nRead"] --> exe
        exe["exe: Execute"] --> mem
        mem["mem: Memory"] --> sxt
        sxt["sxt: Sign-extend"] --> wb
        wb["wb: Writeback"] --> com
        com["com: Commit"]
    end
    
    %% Control flow
    com -->|branch mispredict| if0
```

Sources: [src/main/scala/v4/exu/core.scala:12-27]()

### Key Components

#### 1. Execution Units

BOOM implements several types of execution units:

- **ALUExeUnit**: For integer arithmetic and logic operations
- **MemExeUnit**: For memory operations (load/store)
- **UniqueExeUnit**: For unique operations (CSR, RoCC, multiply/divide)
- **FPExeUnit**: For floating point operations

```mermaid
graph TD
    subgraph "Execution Units"
        ALU["ALUExeUnits (aluWidth)"]
        MEM["MemExeUnits (memWidth)"]
        UNQ["UniqueExeUnit\n(CSR/RoCC/Mul/Div)"]
        FP["FpPipeline\n(FPExeUnits)"]
    end
    
    subgraph "Issue Units"
        ALU_ISS["ALU Issue Unit"]
        MEM_ISS["MEM Issue Unit"]
        UNQ_ISS["UNQ Issue Unit"]
        FP_ISS["FP Issue Unit"]
    end
    
    subgraph "Register Files"
        IREGFILE["Integer RegFile"]
        FREGFILE["FP RegFile"]
        PREGFILE["Predicate RegFile"]
        IMMREGFILE["Immediate RegFile"]
        BREGFILE["Branch RegFile"]
    end
    
    ALU_ISS --> ALU
    MEM_ISS --> MEM
    UNQ_ISS --> UNQ
    FP_ISS --> FP
    
    IREGFILE --> ALU
    IREGFILE --> MEM
    IREGFILE --> UNQ
    FREGFILE --> FP
    PREGFILE --> ALU
    IMMREGFILE --> ALU
    IMMREGFILE --> MEM
    IMMREGFILE --> UNQ
    BREGFILE --> ALU
```

Sources: [src/main/scala/v4/exu/core.scala:74-101]()

#### 2. Reorder Buffer (ROB)

The ROB is responsible for maintaining program order and ensuring correct speculative execution recovery. It tracks all in-flight instructions and handles commits and flushes.

#### 3. Register Files

BOOM implements several register files:

- **Integer Register File**: For integer values
- **FP Register File**: For floating-point values
- **Predicate Register File**: For predicated execution
- **Immediate Register File**: For immediate values
- **Branch Register File**: For branch information

Sources: [src/main/scala/v4/exu/core.scala:127-159]()

## Configuration Parameters

BOOM is highly configurable through a rich set of parameters. The key parameters are defined in the `BoomCoreParams` class.

### Core Parameters Table

| Parameter | Description | Example Value |
|-----------|-------------|---------------|
| fetchWidth | Width of fetch stage | 4 |
| decodeWidth | Width of decode stage | 1 |
| numRobEntries | Number of ROB entries | 32 |
| issueParams | Configuration for issue queues | Various |
| lsuWidth | Width of load/store unit | 1 |
| numLdqEntries | Number of load queue entries | 8 |
| numStqEntries | Number of store queue entries | 8 |
| numIntPhysRegisters | Number of integer physical registers | 48 |
| numFpPhysRegisters | Number of FP physical registers | 48 |
| maxBrCount | Maximum number of branches in flight | 4 |

You can configure these parameters when instantiating a BOOM core in Chipyard.

Sources: [src/main/scala/v4/common/parameters.scala:25-127]()

### Derived Parameters

Many parameters are derived from the core parameters:

```scala
// Example derived parameters
val coreWidth = decodeWidth
val numRobRows = numRobEntries/coreWidth
val robAddrSz = log2Ceil(numRobRows) + log2Ceil(coreWidth)
val logicalRegCount = if (usingFPU) 64 else 32
val lregSz = log2Ceil(logicalRegCount)
```

Sources: [src/main/scala/v4/common/parameters.scala:330-345]()

## Extending BOOM

### Adding New Execution Units

To add a new execution unit:

1. Define a new execution unit class extending the appropriate base class
2. Add the unit to the appropriate collection in BoomCore
3. Connect the unit to the appropriate issue unit
4. Update the wakeup and bypass logic

### Modifying Pipeline Behavior

The pipeline behavior can be modified by:

1. Changing the parameters in BoomCoreParams
2. Modifying the control logic in specific pipeline stages
3. Adding new functional units or pipeline stages

```mermaid
graph TD
    subgraph "Extension Points"
        params["BoomCoreParams\nConfiguration"]
        exe["Execution Units\nCustomization"]
        issue["Issue Logic\nModification"]
        predictor["Branch Predictor\nCustomization"]
    end
    
    subgraph "Implementation Methods"
        extend["Extend Existing Classes"]
        override["Override Methods"]
        configure["Configure Parameters"]
        add["Add New Components"]
    end
    
    params --> configure
    exe --> extend
    exe --> add
    issue --> override
    predictor --> extend
    predictor --> configure
```

Sources: [src/main/scala/v4/common/parameters.scala:25-127](), [src/main/scala/v4/exu/core.scala:74-101]()

### Common Extension Pattern: Branch Prediction

The branch prediction mechanism can be extended by implementing a new branch predictor function:

```scala
// Define in BoomCoreParams:
branchPredictor: Function2[BranchPredictionBankResponse, Parameters, Tuple2[Seq[BranchPredictorBank], BranchPredictionBankResponse]]
```

This function takes a branch prediction response and parameters, and returns a tuple containing the branch predictor banks and the potentially modified response.

Sources: [src/main/scala/v4/common/parameters.scala:80-85]()

## Testing and Debugging

### Debugging Features

BOOM includes several debugging features that can be enabled through parameters:

```scala
// Debug parameters
enableCommitLogPrintf: Boolean = false,
enableBranchPrintf: Boolean = false,
enableMemtracePrintf: Boolean = false,
```

When enabled, these features print detailed information about commits, branches, and memory accesses, which can help in debugging.

Sources: [src/main/scala/v4/common/parameters.scala:119-123]()

### Performance Counters

BOOM incorporates hardware performance events (HPEs) for performance monitoring:

```scala
val perfEvents = new freechips.rocketchip.rocket.EventSets(Seq(
  new freechips.rocketchip.rocket.EventSet((mask, hits) => (mask & hits).orR, Seq(
    ("exception", () => rob.io.com_xcpt.valid),
    // ...other events
  )),
  // ...other event sets
))
```

These events can be used to track exceptions, branch mispredictions, cache misses, and other performance-related metrics.

Sources: [src/main/scala/v4/exu/core.scala:271-294]()

## Contribution Workflow

When contributing to BOOM, follow these steps:

1. **Fork the Repository**: Create your own fork of the BOOM repository
2. **Create a Branch**: Make your changes in a new branch
3. **Make Changes**: Implement your modifications or extensions
4. **Test**: Ensure your changes pass all tests
5. **Submit a Pull Request**: Submit your changes for review

For more details, refer to the CONTRIB_AND_STYLE document in the repository.

Sources: [README.md:66-68]()

## Conclusion

This developer guide provides an overview of the BOOM architecture and development process. By understanding the core components, pipeline stages, and configuration parameters, you can effectively modify and extend BOOM for your specific needs.

For more detailed information about specific components, refer to the other sections of the wiki:
- [BOOM Architecture Overview](#2) for more details on the architecture
- [Code Organization](#4.1) for a deeper dive into the codebase structure
- [Adding New Features](#4.2) for specific guidance on extending BOOM

---

# Page: Code Organization

# Code Organization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/v3/exu/execution-units/fpu.scala](src/main/scala/v3/exu/execution-units/fpu.scala)
- [src/main/scala/v4/common/consts.scala](src/main/scala/v4/common/consts.scala)
- [src/main/scala/v4/common/micro-op.scala](src/main/scala/v4/common/micro-op.scala)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/decode.scala](src/main/scala/v4/exu/decode.scala)
- [src/main/scala/v4/exu/execution-units/execution-unit.scala](src/main/scala/v4/exu/execution-units/execution-unit.scala)
- [src/main/scala/v4/exu/execution-units/fdiv.scala](src/main/scala/v4/exu/execution-units/fdiv.scala)
- [src/main/scala/v4/exu/execution-units/fpu.scala](src/main/scala/v4/exu/execution-units/fpu.scala)
- [src/main/scala/v4/exu/execution-units/functional-unit.scala](src/main/scala/v4/exu/execution-units/functional-unit.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)
- [src/main/scala/v4/exu/rename/rename-stage.scala](src/main/scala/v4/exu/rename/rename-stage.scala)
- [src/main/scala/v4/lsu/lsu.scala](src/main/scala/v4/lsu/lsu.scala)
- [src/main/scala/v4/lsu/tracegen.scala](src/main/scala/v4/lsu/tracegen.scala)
- [src/main/scala/v4/util/util.scala](src/main/scala/v4/util/util.scala)

</details>



This document explains the organization of the RISC-V BOOM (Berkeley Out-of-Order Machine) codebase, focusing on the directory structure, key modules, and major components that make up the processor implementation. For information about BOOM's architecture and design concepts, see [BOOM Architecture Overview](#2).

## High-Level Directory Structure

The BOOM codebase follows a modular organization, with code structured by functionality and processor components. The main source code is divided into the following directories:

```mermaid
graph TD
    Root["src/main/scala/v4"]
    Common["common/ - Core parameters, MicroOp definition"]
    Exu["exu/ - Execution units and pipeline"]
    Lsu["lsu/ - Load/Store unit"]
    Ifu["ifu/ - Instruction fetch unit"]
    Util["util/ - Shared utility functions"]
    
    Root --> Common
    Root --> Exu
    Root --> Lsu
    Root --> Ifu
    Root --> Util
```

Sources: [src/main/scala/v4/common/parameters.scala:1-369](), [src/main/scala/v4/exu/core.scala:1-1246](), [src/main/scala/v4/lsu/lsu.scala:1-2402]()

## Core Module Structure

The BOOM processor is built from a hierarchy of modules, with `BoomCore` at the top level. The following diagram shows the key components instantiated within the core:

```mermaid
graph TD
    subgraph "BoomCore"
        Core["BoomCore - Top-level processor core"]
        
        subgraph "Execution Units"
            MemEU["mem_exe_units - Memory execution units"]
            AluEU["alu_exe_units - ALU execution units"]
            UnqEU["unq_exe_units - Unique operations unit"]
            FpPipe["fp_pipeline - FP pipeline"]
        end
        
        subgraph "Pipeline Controllers"
            Decode["decode_units - Instruction decoders"]
            Rename["rename_stage - Int register renaming"]
            FpRename["fp_rename_stage - FP register renaming"]
            PredRename["pred_rename_stage - Predicate renaming"]
            ImmRename["imm_rename_stage - Immediate renaming"]
            Rob["rob - Reorder buffer"]
        end
        
        subgraph "Issue Units"
            MemIss["mem_iss_unit - Memory issue unit"]
            UnqIss["unq_iss_unit - Unique ops issue unit"]
            AluIss["alu_iss_unit - ALU issue unit"]
        end
        
        subgraph "Register Files"
            IntRF["iregfile - Integer register file"]
            PredRF["pregfile - Predicate register file"]
            ImmRF["immregfile - Immediate register file"]
            BrRF["bregfile - Branch info register file"]
        end
    end
    
    Core --> MemEU & AluEU & UnqEU & FpPipe
    Core --> Decode & Rename & FpRename & PredRename & ImmRename & Rob
    Core --> MemIss & UnqIss & AluIss
    Core --> IntRF & PredRF & ImmRF & BrRF
```

Sources: [src/main/scala/v4/exu/core.scala:50-392](), [src/main/scala/v4/common/parameters.scala:25-147]()

## Pipeline Structure

BOOM implements a superscalar out-of-order pipeline, which is broken down into the following stages:

```mermaid
graph LR
    subgraph "Front-end"
        IF0["IF0 - Next-PC selection"]
        IF1["IF1 - I$ access"]
        IF2["IF2 - Instruction return"]
        IF3["IF3 - Fetch buffer enqueue"]
        IF4["IF4 - BPD redirect"]
        DEC["Decode"]
    end

    subgraph "Back-end"
        REN["Rename - Register renaming"]
        DIS["Dispatch - Instruction dispatch"]
        ISS["Issue - Instruction scheduling"]
        RRD["Register Read"]
        EXE["Execute - Instruction execution"]
        MEM["Memory - Memory access"]
        WB["Writeback - Update register file"]
        COM["Commit - Architectural state update"]
    end

    IF0 --> IF1 --> IF2 --> IF3 --> IF4 --> DEC
    DEC --> REN --> DIS --> ISS --> RRD --> EXE --> MEM --> WB --> COM
```

Sources: [src/main/scala/v4/exu/core.scala:12-27](), [src/main/scala/v4/exu/core.scala:396-684]()

## Execution Units Class Hierarchy

The execution units follow a hierarchical design pattern, with abstract classes and traits providing common functionality that is extended by specific implementations:

```mermaid
graph TD
    subgraph "Abstract Classes"
        EU["ExecutionUnit - Base abstract class"]
        FU["FunctionalUnit - Hardware implementation"]
    end
    
    subgraph "Execution Unit Types"
        AluEU["ALUExeUnit - Integer ALU"]
        MemEU["MemExeUnit - Memory operations"]
        UnqEU["UniqueExeUnit - Complex ops"]
    end
    
    subgraph "Functional Unit Types"
        ALU["ALUUnit - Integer ALU unit"]
        FPU["FPU - Floating point unit"]
        FDIV["FDivSqrtUnit - FP division/sqrt"]
    end
    
    subgraph "Read Port Traits"
        IRF["HasIrfReadPorts - Int reg read"]
        FRF["HasFrfReadPorts - Float reg read"]
        PRF["HasPrfReadPort - Predicate reg read"]
        BRF["HasBrfReadPort - Branch reg read"]
        IMMRF["HasImmrfReadPort - Immediate read"]
        FTQ["HasFtqReadPort - Fetch target read"]
    end
    
    EU --> AluEU
    EU --> MemEU
    EU --> UnqEU
    
    FU --> ALU
    FU --> FPU
    FU --> FDIV
    
    IRF --> AluEU & MemEU & UnqEU
    IMMRF --> AluEU & MemEU & UnqEU
    PRF --> AluEU
    BRF --> AluEU
    FTQ --> AluEU
    FRF --> "FP execution units"
```

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:65-253](), [src/main/scala/v4/exu/execution-units/functional-unit.scala:40-295](), [src/main/scala/v4/exu/execution-units/fpu.scala:22-112](), [src/main/scala/v4/exu/execution-units/fdiv.scala:28-92]()

## Load-Store Unit (LSU) Organization

The LSU handles all memory accesses and includes several key components:

```mermaid
graph TD
    subgraph "Load/Store Unit"
        LSU["LSU - Main memory access controller"]
        
        subgraph "Queues"
            LDQ["Load Queue (LDQ)"]
            STQ["Store Queue (STQ)"]
            RetryQ["Retry Queue"]
            ExeQ["STQ Execute Queue"]
        end
        
        subgraph "Memory Interface"
            DMEM["DMEM Interface"]
            TLB["DTLB - Data TLB"]
        end
        
        subgraph "Entry Structures"
            LDQEntry["LDQEntry - Load queue entry"]
            STQEntry["STQEntry - Store queue entry"]
        end
    end
    
    LSU --> LDQ
    LSU --> STQ
    LSU --> RetryQ
    LSU --> ExeQ
    LSU --> DMEM
    LSU --> TLB
    
    LDQ --> LDQEntry
    STQ --> STQEntry
```

The LSU manages several queues and indices to track memory operations:
- **Load Queue (LDQ)**: Tracks load operations
- **Store Queue (STQ)**: Tracks store operations
- **Retry Queue**: For operations that missed in the TLB 
- **STQ Execute Queue**: For executing store operations

Key pointers within the LSU:
- `ldq_head`/`ldq_tail`: Load queue management
- `stq_head`: Next store to clear from STQ
- `stq_commit_head`: Next store to commit
- `stq_execute_head`: Next store to execute

Sources: [src/main/scala/v4/lsu/lsu.scala:173-290](), [src/main/scala/v4/lsu/lsu.scala:332-437]()

## MicroOp Structure

The MicroOp class is a fundamental data structure used throughout the processor that represents a decoded instruction moving through the pipeline:

```mermaid
graph TD
    MicroOp["MicroOp - Decoded instruction representation"]
    
    subgraph "Core Fields"
        Inst["inst - Instruction bits"]
        PC["debug_pc - Program counter"]
        IQType["iq_type - Issue queue type"]
        FUCode["fu_code - Functional unit"]
    end
    
    subgraph "Dependency Tracking"
        BrMask["br_mask - Branch mask"]
        BrTag["br_tag - Branch tag"]
    end
    
    subgraph "Register Information"
        Ldst["ldst - Logical destination"]
        Lrs1["lrs1 - Logical source 1"]
        Lrs2["lrs2 - Logical source 2"]
        Pdst["pdst - Physical destination"]
        Prs1["prs1 - Physical source 1"]
        Prs2["prs2 - Physical source 2"]
    end
    
    subgraph "Memory Operation"
        LdqIdx["ldq_idx - Load queue index"]
        StqIdx["stq_idx - Store queue index"]
        MemCmd["mem_cmd - Memory command"]
        MemSize["mem_size - Memory access size"]
    end
    
    MicroOp --> Inst & PC & IQType & FUCode
    MicroOp --> BrMask & BrTag
    MicroOp --> Ldst & Lrs1 & Lrs2 & Pdst & Prs1 & Prs2
    MicroOp --> LdqIdx & StqIdx & MemCmd & MemSize
```

Sources: [src/main/scala/v4/common/micro-op.scala:25-165]()

## Configuration Parameters

BOOM is highly configurable through a set of parameters defined in `BoomCoreParams`:

```mermaid
graph TD
    subgraph "Core Parameters"
        BoomCoreParams["BoomCoreParams - Main configuration"]
        
        subgraph "Key Parameters"
            PipelineWidth["fetchWidth/decodeWidth - Pipeline width"]
            IssueParams["issueParams - Issue window config"]
            ROBSize["numRobEntries - ROB size"]
            PhysRegs["numInt/FpPhysRegisters - Physical registers"]
            LSQSize["numLdq/StqEntries - LSQ size"]
        end
        
        subgraph "Derived Parameters"
            ROBRows["numRobRows - ROB organization"]
            RegAddrs["Various register address sizes"]
            PipelineParams["Various pipeline parameters"]
        end
    end
    
    BoomCoreParams --> PipelineWidth & IssueParams & ROBSize & PhysRegs & LSQSize
    BoomCoreParams --> ROBRows & RegAddrs & PipelineParams
```

Sources: [src/main/scala/v4/common/parameters.scala:25-147](), [src/main/scala/v4/common/parameters.scala:191-367]()

## Function Unit Types and Constants

The processor uses a set of constants to identify different functional unit types and operation types:

```mermaid
graph TD
    subgraph "Functional Unit Types"
        FC_ALU["FC_ALU - ALU operations"]
        FC_AGEN["FC_AGEN - Address generation"]
        FC_DGEN["FC_DGEN - Data generation"]
        FC_MUL["FC_MUL - Multiplication"]
        FC_DIV["FC_DIV - Division"]
        FC_CSR["FC_CSR - Control/status registers"]
        FC_FPU["FC_FPU - FP operations"]
        FC_I2F["FC_I2F - Int to FP conversion"]
        FC_F2I["FC_F2I - FP to Int conversion"]
    end
    
    subgraph "Issue Queue Types"
        IQ_MEM["IQ_MEM - Memory queue"]
        IQ_UNQ["IQ_UNQ - Unique ops queue"]
        IQ_ALU["IQ_ALU - ALU queue"]
        IQ_FP["IQ_FP - FP queue"]
    end
```

Sources: [src/main/scala/v4/common/consts.scala:120-141]()

## Utility Functions

The codebase includes various utility functions to support processor operations:

```mermaid
graph TD
    subgraph "Branch Handling"
        IsKilledByBranch["IsKilledByBranch - Check if killed by branch"]
        GetNewBrMask["GetNewBrMask - Update branch mask"]
        UpdateBrMask["UpdateBrMask - Update uop br mask"]
    end
    
    subgraph "Wrapper Functions"
        WrapAdd["WrapAdd - Add with wraparound"]
        WrapSub["WrapSub - Subtract with wraparound"]
        WrapInc["WrapInc - Increment with wraparound"]
    end
    
    subgraph "Other Utilities"
        Fold["Fold - XOR fold registers"]
        PerformShiftRegister["PerformShiftRegister - Shift register ops"]
    end
```

Sources: [src/main/scala/v4/util/util.scala:29-181](), [src/main/scala/v4/util/util.scala:270-452]()

## Code Interaction Flow

The following diagram illustrates how the different components of the codebase interact during instruction execution:

```mermaid
graph TD
    subgraph "Instruction Flow"
        BoomCore["BoomCore"]
        Decode["Decode Units"]
        Rename["Rename Stages"]
        IssueUnit["Issue Units"]
        ExeUnits["Execution Units"]
        LSU["Load/Store Unit"]
        ROB["Reorder Buffer"]
    end
    
    BoomCore --> Decode
    Decode --> Rename
    Rename --> IssueUnit
    IssueUnit --> ExeUnits
    IssueUnit --> LSU
    ExeUnits --> ROB
    LSU --> ROB
    ROB --> BoomCore
```

Sources: [src/main/scala/v4/exu/core.scala:396-684](), [src/main/scala/v4/exu/core.scala:742-926](), [src/main/scala/v4/exu/core.scala:968-1188](), [src/main/scala/v4/lsu/lsu.scala:438-702]()

## Execution Unit Organization

BOOM defines different types of execution units for specific operations:

| Execution Unit Type | Purpose | Key Features |
|---------------------|---------|-------------|
| `ALUExeUnit` | Integer ALU operations | Branch resolution, integer arithmetic |
| `MemExeUnit` | Memory operations | Address generation, data generation |
| `UniqueExeUnit` | Special operations | CSR, MUL, DIV, integer-FP interactions |
| `FPExeUnit` | Floating point operations | FP arithmetic, FP division/square root |

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:255-326](), [src/main/scala/v4/exu/execution-units/execution-unit.scala:330-417]()

## Register Rename Process

Register renaming follows a two-stage process:
1. **Rename1**: Read map tables and allocate physical registers from freelist
2. **Rename2/Dispatch**: Read busy table for physical operands

```mermaid
graph LR
    subgraph "Register Renaming"
        RenameStage["RenameStage"]
        FpRenameStage["FpRenameStage"]
        PredRenameStage["PredRenameStage"]
        ImmRenameStage["ImmRenameStage"]
    end
    
    subgraph "Mapping Process"
        LogicalRegs["Logical Registers"]
        PhysicalRegs["Physical Registers"]
        MapTable["Map Table"]
        FreeList["Free List"]
        BusyTable["Busy Table"]
    end
    
    LogicalRegs --> MapTable
    MapTable --> PhysicalRegs
    FreeList --> RenameStage
    RenameStage --> BusyTable
    RenameStage --> MapTable
```

Sources: [src/main/scala/v4/exu/rename/rename-stage.scala:28-127](), [src/main/scala/v4/exu/rename/rename-stage.scala:138-395]()

This organization allows BOOM to efficiently implement an out-of-order execution pipeline with high performance and configurability.

---

# Page: Adding New Features

# Adding New Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/scala/v3/exu/execution-units/fpu.scala](src/main/scala/v3/exu/execution-units/fpu.scala)
- [src/main/scala/v4/common/consts.scala](src/main/scala/v4/common/consts.scala)
- [src/main/scala/v4/common/micro-op.scala](src/main/scala/v4/common/micro-op.scala)
- [src/main/scala/v4/common/parameters.scala](src/main/scala/v4/common/parameters.scala)
- [src/main/scala/v4/exu/core.scala](src/main/scala/v4/exu/core.scala)
- [src/main/scala/v4/exu/decode.scala](src/main/scala/v4/exu/decode.scala)
- [src/main/scala/v4/exu/execution-units/execution-unit.scala](src/main/scala/v4/exu/execution-units/execution-unit.scala)
- [src/main/scala/v4/exu/execution-units/fdiv.scala](src/main/scala/v4/exu/execution-units/fdiv.scala)
- [src/main/scala/v4/exu/execution-units/fpu.scala](src/main/scala/v4/exu/execution-units/fpu.scala)
- [src/main/scala/v4/exu/execution-units/functional-unit.scala](src/main/scala/v4/exu/execution-units/functional-unit.scala)
- [src/main/scala/v4/exu/fp-pipeline.scala](src/main/scala/v4/exu/fp-pipeline.scala)
- [src/main/scala/v4/exu/rename/rename-stage.scala](src/main/scala/v4/exu/rename/rename-stage.scala)
- [src/main/scala/v4/lsu/lsu.scala](src/main/scala/v4/lsu/lsu.scala)
- [src/main/scala/v4/lsu/tracegen.scala](src/main/scala/v4/lsu/tracegen.scala)
- [src/main/scala/v4/util/util.scala](src/main/scala/v4/util/util.scala)

</details>



This document provides guidance on how to extend the RISC-V BOOM processor with new features. It covers the general approach, methodology, and best practices for adding different types of features to the BOOM codebase. For information about the overall BOOM architecture, see [BOOM Architecture Overview](#2), and for details about the code organization, see [Code Organization](#4.1).

## Understanding BOOM's Extensibility Points

BOOM is designed to be modular and extensible. Before adding new features, it's important to understand the main extensibility points in the architecture.

```mermaid
flowchart TB
    subgraph "Major Extensibility Points"
        A["Core Configuration Parameters"]
        B["Execution Units"]
        C["Functional Units"]
        D["Decode Logic"]
        E["Memory System"]
        F["Branch Prediction"]
    end

    subgraph "Processor Pipeline"
        IF["Fetch"]
        ID["Decode"]
        RN["Rename"]
        DI["Dispatch"]
        IS["Issue"]
        EX["Execute"]
        MEM["Memory"]
        WB["Writeback"]
        CM["Commit"]
    end

    A -->|Affects| IF & ID & RN & DI & IS & EX & MEM & WB & CM
    B -->|Extends| EX
    C -->|Implements| EX
    D -->|Enhances| ID
    E -->|Modifies| MEM
    F -->|Improves| IF
```

Sources: [src/main/scala/v4/common/parameters.scala:25-127](). [src/main/scala/v4/exu/core.scala:72-98](). [src/main/scala/v4/exu/execution-units/execution-unit.scala:65-101]().

## General Process for Adding New Features

Adding a new feature to BOOM typically follows these steps:

1. **Identify the feature scope** - Determine which component(s) need modification
2. **Study relevant code** - Understand the implementation patterns
3. **Add or modify parameters** - Update configuration parameters if needed
4. **Implement the feature** - Add code to the appropriate components
5. **Connect to existing pipeline** - Ensure proper integration
6. **Test the feature** - Verify functionality
7. **Update documentation** - Document your changes

## Common Types of Feature Additions

### 1. Adding a New Execution Unit

Execution units process different types of instructions. To add a new execution unit:

```mermaid
flowchart TB
    A["Identify Execution Unit Type"] --> B["Create New Class Extending ExecutionUnit"]
    B --> C["Define Required Functional Units"]
    C --> D["Implement I/O Interfaces"]
    D --> E["Add Unit to Core Module"]
    E --> F["Connect to Issue Units"]
    F --> G["Add to Wakeup and Bypass Logic"]
```

**Implementation Steps:**

1. Create a new class that extends `ExecutionUnit` in [src/main/scala/v4/exu/execution-units/execution-unit.scala]()
2. Define the functional units it will contain (ALU, multiplier, etc.)
3. Implement necessary I/O interfaces
4. Add the new execution unit to the core pipeline in [src/main/scala/v4/exu/core.scala]()
5. Connect it to appropriate issue units and register file ports

**Example:** Adding a custom vector execution unit would follow this pattern, similar to how the FP pipeline is implemented in [src/main/scala/v4/exu/fp-pipeline.scala]().

Sources: [src/main/scala/v4/exu/execution-units/execution-unit.scala:65-101](). [src/main/scala/v4/exu/core.scala:72-98](). [src/main/scala/v4/exu/fp-pipeline.scala:27-57]().

### 2. Adding a New Functional Unit

Functional units perform specific operations within execution units. To add a new functional unit:

```mermaid
flowchart TB
    A["Create New Class Extending FunctionalUnit"] --> B["Define Operation Logic"]
    B --> C["Add to Execution Unit"]
    C --> D["Update Decoder for New Operations"]
    D --> E["Add Function Code Constants"]
```

**Implementation Steps:**

1. Create a new class that extends `FunctionalUnit` in [src/main/scala/v4/exu/execution-units/functional-unit.scala]()
2. Implement the operational logic
3. Add the functional unit to an appropriate execution unit
4. Update the decoder in [src/main/scala/v4/exu/decode.scala]() to recognize operations for this unit

**Example:** The `ALUUnit` in [src/main/scala/v4/exu/execution-units/functional-unit.scala:133-294]() provides a good template.

Sources: [src/main/scala/v4/exu/execution-units/functional-unit.scala:99-125](). [src/main/scala/v4/exu/decode.scala:24-63]().

### 3. Adding New Instructions

To add support for new instructions:

```mermaid
flowchart TB
    A["Define Instruction Encoding"] --> B["Update Decode Tables"]
    B --> C["Add Function Codes"]
    C --> D["Implement Execution Logic"]
    D --> E["Test with Assembly Programs"]
```

**Implementation Steps:**

1. Define the instruction encoding and function codes in [src/main/scala/v4/common/consts.scala]()
2. Update the decode tables in [src/main/scala/v4/exu/decode.scala]() to recognize the new instruction
3. Add execution logic in appropriate functional units
4. Update the MicroOp definition in [src/main/scala/v4/common/micro-op.scala]() if needed

**Example:** See how existing instructions are defined in [src/main/scala/v4/exu/decode.scala:49-194]().

Sources: [src/main/scala/v4/exu/decode.scala:49-194](). [src/main/scala/v4/common/consts.scala:24-68](). [src/main/scala/v4/common/micro-op.scala:24-165]().

### 4. Extending the Memory System

To enhance the memory system (LSU):

```mermaid
flowchart TB
    A["Identify LSU Enhancement"] --> B["Update Memory Commands"]
    B --> C["Modify LSU Implementation"]
    C --> D["Add Micro-op Support"]
    D --> E["Update Decoder"]
```

**Implementation Steps:**

1. Update memory commands and constants if needed
2. Modify the LSU implementation in [src/main/scala/v4/lsu/lsu.scala]()
3. Update the MicroOp to support new memory operations if needed
4. Update the decoder to recognize new memory instructions

**Example:** The memory operation constants in [src/main/scala/v4/lsu/lsu.scala:41-106]() show how memory operations are defined.

Sources: [src/main/scala/v4/lsu/lsu.scala:41-106](). [src/main/scala/v4/lsu/lsu.scala:173-280]().

### 5. Modifying Configuration Parameters

Many features can be enabled or configured through parameters:

```mermaid
flowchart TB
    A["Add Parameters to BoomCoreParams"] --> B["Update HasBoomCoreParameters Trait"]
    B --> C["Use Parameters in Component Code"]
    C --> D["Set Parameter Values in Config"]
```

**Implementation Steps:**

1. Add new parameters to `BoomCoreParams` in [src/main/scala/v4/common/parameters.scala]()
2. Update the `HasBoomCoreParameters` trait if needed
3. Use the parameters in your component code
4. Set values for the parameters in configuration classes

**Example:** See how existing parameters are defined in [src/main/scala/v4/common/parameters.scala:25-127]().

Sources: [src/main/scala/v4/common/parameters.scala:25-127](). [src/main/scala/v4/common/parameters.scala:191-349]().

## Detailed Example: Adding a Custom ALU Operation

Let's walk through a detailed example of adding a custom ALU operation:

### 1. Define Constants

First, add any necessary constants to the appropriate files:

```
// Potential additions to src/main/scala/v4/common/consts.scala
val FN_CUSTOM_OP = BitPat("b????10") // Example function code
```

Sources: [src/main/scala/v4/common/consts.scala:44-47]().

### 2. Update Decode Tables

Update the decode tables to recognize the instruction:

```
// Add to decode tables in src/main/scala/v4/exu/decode.scala
BitPat(custom_instr) -> List(Y, N, fc2oh(FC_ALU), RT_FIX, RT_FIX, RT_FIX, N, IS_N, N, N, N, M_X, N, N, CSR.N, DW_XPR, FN_CUSTOM_OP, X,X,X,X,X, X,X,X,X,X,X,X, X,X,X,X)
```

Sources: [src/main/scala/v4/exu/decode.scala:92-191]().

### 3. Implement Operation Logic

Add the operation logic to the ALU unit:

```
// Add to ALUUnit in src/main/scala/v4/exu/execution-units/functional-unit.scala
// In the ALU logic section:
when (uop.fcn_op === FN_CUSTOM_OP) {
  alu_out := // Custom operation logic
}
```

Sources: [src/main/scala/v4/exu/execution-units/functional-unit.scala:133-294]().

### 4. Test Implementation

Create test programs to verify the operation works correctly.

## Code Structure and Important Files

When adding new features, these are the key files you'll likely need to modify:

| File | Purpose | Common Modifications |
|------|---------|---------------------|
| `parameters.scala` | Define configuration parameters | Add new config options |
| `consts.scala` | Define constants | Add new operation codes |
| `decode.scala` | Decode instructions | Add instruction patterns |
| `execution-unit.scala` | Execution unit framework | Add new execution units |
| `functional-unit.scala` | Define functional units | Add new operations |
| `core.scala` | Main core logic | Connect new components |
| `lsu.scala` | Load/Store Unit | Modify memory operations |
| `micro-op.scala` | Define micro-operations | Add fields for new features |

Sources: [src/main/scala/v4/common/parameters.scala](). [src/main/scala/v4/exu/execution-units/execution-unit.scala](). [src/main/scala/v4/exu/decode.scala](). [src/main/scala/v4/common/micro-op.scala](). [src/main/scala/v4/lsu/lsu.scala]().

## Processor Pipeline and Feature Integration

Understanding how features integrate into the pipeline is crucial:

```mermaid
graph TD
    subgraph "Pipeline Stages"
        FE["Frontend"]
        DE["Decode"]
        RN["Rename"]
        DI["Dispatch"]
        IS["Issue"]
        RR["Register Read"]
        EX["Execute"]
        MEM["Memory"]
        WB["Writeback"]
        COM["Commit"]
    end

    subgraph "Extensibility Points"
        BPU["Branch Prediction<br>src/main/scala/v4/ifu/"]
        DEC["Instruction Decoder<br>src/main/scala/v4/exu/decode.scala"]
        EXU["Execution Units<br>src/main/scala/v4/exu/execution-units/"]
        LSU["Load/Store Unit<br>src/main/scala/v4/lsu/lsu.scala"]
        FPU["FP Pipeline<br>src/main/scala/v4/exu/fp-pipeline.scala"]
    end

    FE --> DE --> RN --> DI --> IS --> RR --> EX --> MEM --> WB --> COM
    
    BPU -.-> FE
    DEC -.-> DE
    EXU -.-> EX
    LSU -.-> MEM
    FPU -.-> EX & MEM & WB
```

Sources: [src/main/scala/v4/exu/core.scala:12-27](). [src/main/scala/v4/exu/execution-units/execution-unit.scala:9-15](). [src/main/scala/v4/lsu/lsu.scala:8-37](). [src/main/scala/v4/exu/fp-pipeline.scala:8-11]().

## Best Practices for Feature Development

1. **Incremental changes**: Make small, testable changes rather than large overhauls
2. **Follow existing patterns**: Study how similar features are implemented
3. **Maintain configurability**: Make features configurable where appropriate
4. **Preserve existing interfaces**: Avoid breaking existing interfaces
5. **Add appropriate documentation**: Document your changes in code and commit messages
6. **Update tests**: Add or update tests to verify your feature works correctly

## Testing Your Feature

BOOM leverages several testing frameworks:

1. **Unit tests**: For testing individual components
2. **Integration tests**: For testing the complete processor
3. **FPGA simulation**: Using FireSim for more comprehensive testing
4. **Benchmark testing**: Using CoreMark/SPEC benchmarks

Testing new features typically involves:

1. Creating unit tests specific to your feature
2. Writing assembly tests that exercise the feature
3. Running existing regression tests to ensure nothing broke
4. If applicable, benchmarking to measure performance impact

Sources: [src/main/scala/v4/lsu/tracegen.scala:19-166]().

## Example Integration Points for Common Features

| Feature Type | Primary Files | Integration Points |
|--------------|--------------|-------------------|
| New ALU Op | `functional-unit.scala`, `decode.scala` | Update ALU logic and decode tables |
| New Execution Unit | `execution-unit.scala`, `core.scala` | Create new unit and connect in core |
| Memory Enhancement | `lsu.scala` | Modify LSU implementation |
| Custom Instruction | `decode.scala`, relevant execution unit | Add to decode tables and implement in execution unit |
| Configuration Option | `parameters.scala` | Add parameter and use in relevant components |

Sources: [src/main/scala/v4/exu/core.scala:72-98](). [src/main/scala/v4/common/parameters.scala:25-127](). [src/main/scala/v4/exu/execution-units/execution-unit.scala:255-326]().

## Conclusion

Adding new features to BOOM involves understanding the existing architecture, identifying the appropriate extension points, implementing the feature, and ensuring proper integration with the pipeline. By following the patterns established in the codebase and leveraging the modular design of BOOM, you can extend the processor with custom features while maintaining compatibility with the rest of the system.