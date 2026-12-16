<!-- source: DeepWiki mcp.deepwiki.com · repo riscv-boom/riscv-boom · page 4 Developer Guide · fetched 2026-11-19 -->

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

