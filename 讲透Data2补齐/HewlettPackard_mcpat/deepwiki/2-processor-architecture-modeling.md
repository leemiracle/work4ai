<!-- source: DeepWiki mcp.deepwiki.com · repo HewlettPackard/mcpat · page 2 Processor Architecture Modeling · fetched 2026-11-22 -->

# Processor Architecture Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExampleResults/ARM_A9_2GHz_withIOC](ExampleResults/ARM_A9_2GHz_withIOC)
- [ExampleResults/Xeon](ExampleResults/Xeon)
- [ProcessorDescriptionFiles/Xeon.xml](ProcessorDescriptionFiles/Xeon.xml)

</details>



This page explains how McPAT models the architecture of processors, describing the general structure and components that make up a processor model in the framework. This understanding is essential for creating accurate processor descriptions for power, area, and timing analysis.

For details on how to specify these model parameters in input files, see [Input File Format](#5). For specifics about power analysis methodology, see [Power Analysis Methodology](#3).

## Overview of Processor Architecture Model

McPAT uses a hierarchical model to represent processor architectures. The model captures both the physical organization of components and their functional relationships. This comprehensive model enables accurate power, area, and timing analysis across a wide range of processor designs from simple embedded processors to complex server-class architectures.

```mermaid
graph TD
    Processor["Processor"] --> Cores["Cores (1-N)"]
    Processor --> CacheHierarchy["Cache Hierarchy"]
    Processor --> NoC["Network on Chip"]
    Processor --> MemControllers["Memory Controllers"]
    Processor --> IOControllers["I/O Controllers"]
    
    Cores --> Core["Core Components"]
    CacheHierarchy --> L2["L2 Cache"]
    CacheHierarchy --> L3["L3 Cache"]
    CacheHierarchy --> Directories["Cache Directories"]
    
    IOControllers --> NIU["Network Interface Units"]
    IOControllers --> PCIe["PCIe Controllers"]
    IOControllers --> Flash["Flash Controllers"]
    
    Core --> IFU["Instruction Fetch Unit"]
    Core --> RNU["Renaming Unit"]
    Core --> LSU["Load Store Unit"]
    Core --> MMU["Memory Management Unit"]
    Core --> EXU["Execution Unit"]
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:1-453](), [ExampleResults/ARM_A9_2GHz_withIOC:12-389](), [ExampleResults/Xeon:12-386]()

## Processor Components

The top-level processor model in McPAT consists of several major component types that together form a complete system-on-chip:

| Component | Purpose | Parameters |
|-----------|---------|------------|
| Cores | Execute instructions | Count, clock rate, technology |
| Cache Hierarchy | Store and manage data/instructions | Cache levels, sizes, associativity |
| Network-on-Chip | Connect components | Topology, link width, routing |
| Memory Controllers | Interface with system memory | Type, transfer rate, channels |
| I/O Controllers | Interface with external devices | NIUs, PCIe, Flash controllers |

Each of these components is further modeled with detailed parameters that affect their power consumption, area, and timing characteristics.

Sources: [ProcessorDescriptionFiles/Xeon.xml:3-37](), [ExampleResults/ARM_A9_2GHz_withIOC:12-76]()

## Core Architecture

The core is the fundamental processing unit within a processor. McPAT models each core as a collection of functional units that work together to execute instructions.

```mermaid
graph TD
    Core["Core"] --> IFU["Instruction Fetch Unit"]
    Core --> RNU["Renaming Unit"]
    Core --> LSU["Load Store Unit"]
    Core --> MMU["Memory Management Unit"]
    Core --> EXU["Execution Unit"]
    
    IFU --> IC["Instruction Cache"]
    IFU --> BP["Branch Predictor"]
    IFU --> BTB["Branch Target Buffer"]
    IFU --> IB["Instruction Buffer"]
    IFU --> ID["Instruction Decoder"]
    
    BP --> GlobalPred["Global Predictor"]
    BP --> LocalPred["Local Predictor"]
    BP --> Chooser["Chooser"]
    BP --> RAS["Return Address Stack"]
    
    RNU --> FrontEndRAT["Front End RAT"]
    RNU --> FreeList["Free List"]
    
    LSU --> DC["Data Cache"]
    LSU --> LoadQ["Load Queue"]
    LSU --> StoreQ["Store Queue"]
    
    MMU --> ITLB["Instruction TLB"]
    MMU --> DTLB["Data TLB"]
    
    EXU --> RegFile["Register Files"]
    EXU --> InstSched["Instruction Scheduler"]
    EXU --> IntALU["Integer ALUs"]
    EXU --> FPU["Floating Point Units"]
    EXU --> ComplexALU["Complex ALUs (Mul/Div)"]
    EXU --> RBB["Results Broadcast Bus"]
```

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:78-313](), [ExampleResults/Xeon:50-359]()

### Instruction Fetch Unit

The Instruction Fetch Unit (IFU) is responsible for fetching instructions from memory and supplying them to the execution pipeline. It includes:

- **Instruction Cache**: A small, fast cache dedicated to storing instructions
- **Branch Predictor**: Predicts the outcome of branch instructions to minimize pipeline stalls
- **Branch Target Buffer**: Stores predicted branch target addresses
- **Instruction Buffer**: Temporary storage for fetched instructions
- **Instruction Decoder**: Decodes instructions for execution

Parameters such as cache size, prediction algorithm type, and buffer sizes significantly impact both performance and power consumption.

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:85-162](), [ExampleResults/Xeon:58-145](), [ProcessorDescriptionFiles/Xeon.xml:55-70](), [ProcessorDescriptionFiles/Xeon.xml:202-215]()

### Renaming Unit

The Renaming Unit handles register renaming in out-of-order processors to eliminate false dependencies. It includes:

- **Register Alias Tables (RAT)**: Maps architectural registers to physical registers
- **Free Lists**: Tracks available physical registers
- **Checkpoint mechanism**: For speculative execution recovery

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:163-197](), [ExampleResults/Xeon:147-201](), [ProcessorDescriptionFiles/Xeon.xml:100-112]()

### Load Store Unit

The Load Store Unit (LSU) manages data transfers between the core and memory hierarchy:

- **Data Cache**: Fast storage for frequently accessed data
- **Load Queue**: Tracks outstanding load operations
- **Store Queue**: Buffers store operations until they can be committed

The LSU ensures proper ordering of memory operations and handles memory dependencies.

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:198-218](), [ExampleResults/Xeon:203-233](), [ProcessorDescriptionFiles/Xeon.xml:113-120]()

### Memory Management Unit

The Memory Management Unit (MMU) handles address translation and memory protection:

- **Instruction TLB**: Caches address translations for instructions
- **Data TLB**: Caches address translations for data

The MMU translates virtual addresses to physical addresses and enforces memory protection policies.

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:219-238](), [ExampleResults/Xeon:235-257]()

### Execution Unit

The Execution Unit performs the actual computation:

- **Register Files**: Store operands and results
- **Instruction Scheduler**: Determines which instructions can execute
- **ALUs**: Perform arithmetic and logical operations
- **FPUs**: Execute floating-point operations
- **Complex ALUs**: Handle complex operations like multiplication and division
- **Results Broadcast Bus**: Distributes execution results

McPAT models multiple execution units with configurable counts and capabilities.

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:239-313](), [ExampleResults/Xeon:258-351](), [ProcessorDescriptionFiles/Xeon.xml:76-84]()

## Cache Hierarchy

The cache hierarchy in McPAT typically includes multiple levels of caches with different characteristics:

```mermaid
graph TD
    Processor["Processor"] --> Cores["Cores"]
    Processor --> L2["L2 Cache"]
    Processor --> L3["L3 Cache"]
    
    Cores --> Core1["Core 1"]
    Cores --> Core2["Core 2"]
    Cores --> CoreN["Core N..."]
    
    Core1 --> IL1_1["L1 Instruction Cache"]
    Core1 --> DL1_1["L1 Data Cache"]
    
    Core2 --> IL1_2["L1 Instruction Cache"]
    Core2 --> DL1_2["L1 Data Cache"]
    
    L2 --> L2_Private["Private L2 (Optional)"]
    L2 --> L2_Shared["Shared L2 (Optional)"]
    
    L2_Private --> L2P1["Core 1 L2"]
    L2_Private --> L2P2["Core 2 L2"]
    
    L3 --> L3_Bank1["Bank 1"]
    L3 --> L3_Bank2["Bank 2"]
    L3 --> L3_BankN["Bank N..."]
```

Key cache parameters modeled include:
- **Capacity**: Total size of the cache
- **Block width**: Size of cache lines
- **Associativity**: Number of ways in a set-associative cache
- **Banks**: Number of parallel accessible units
- **Throughput**: Operations per cycle
- **Latency**: Access time in cycles
- **Replacement policy**: Algorithm for evicting cache lines

Sources: [ProcessorDescriptionFiles/Xeon.xml:8-11](), [ProcessorDescriptionFiles/Xeon.xml:227-244](), [ProcessorDescriptionFiles/Xeon.xml:308-309](), [ProcessorDescriptionFiles/Xeon.xml:328-329]()

## Network-on-Chip

The Network-on-Chip (NoC) connects various components within the processor. McPAT models different NoC architectures:

- **Bus-based**: Simple shared communication medium
- **Network-based**: More scalable communication infrastructure with routers

NoC parameters include topology, link width, routing algorithm, and buffer sizes.

```mermaid
graph TD
    NoC["Network-on-Chip"] --> Topology["Topology"]
    NoC --> Links["Links"]
    NoC --> Routers["Routers"]
    
    Topology --> Bus["Bus"]
    Topology --> Mesh["Mesh"]
    Topology --> Ring["Ring"]
    
    Links --> LinkWidth["Link Width (bits)"]
    Links --> LinkLatency["Link Latency (cycles)"]
    Links --> LinkThroughput["Link Throughput"]
    
    Routers --> InputPorts["Input Ports"]
    Routers --> OutputPorts["Output Ports"]
    Routers --> FlitBits["Flit Bits"]
    Routers --> BufferSizes["Buffer Sizes"]
```

Sources: [ProcessorDescriptionFiles/Xeon.xml:346-374](), [ExampleResults/ARM_A9_2GHz_withIOC:377-390](), [ExampleResults/Xeon:371-386]()

## Memory Controllers and I/O Components

McPAT models memory controllers that interface with external memory systems:

- **Front End Engine**: Handles memory requests and scheduling
- **Transaction Engine**: Manages memory transactions
- **PHY**: Physical interface to memory devices

I/O components include:
- **Network Interface Units (NIUs)**: Connect to external networks
- **PCIe Controllers**: Interface with PCIe devices
- **Flash Controllers**: Manage flash memory devices

These components are critical for system-level power and performance analysis.

```mermaid
graph TD
    IOSubsystem["I/O Subsystem"] --> MemControllers["Memory Controllers"]
    IOSubsystem --> NIUs["Network Interface Units"]
    IOSubsystem --> PCIeControllers["PCIe Controllers"]
    IOSubsystem --> FlashControllers["Flash Controllers"]
    
    MemControllers --> FrontEnd["Front End Engine"]
    MemControllers --> TransEngine["Transaction Engine"]
    MemControllers --> PHY["PHY Layer"]
    
    FrontEnd --> ReqWindow["Request Window"]
    FrontEnd --> MemScheduler["Memory Scheduler"]
    
    PCIeControllers --> PCIePHY["PCIe PHY"]
    PCIeControllers --> PCIeController["PCIe Controller Logic"]
    PCIeControllers --> PCIeBuffer["PCIe Buffers"]
```

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:324-374](), [ProcessorDescriptionFiles/Xeon.xml:377-449]()

## Processor Architecture Specification in McPAT

McPAT uses XML-based input files to describe processor architectures. These files specify the component hierarchy, parameters, and statistics needed for power, area, and timing analysis.

Key processor-level parameters include:
- Number of cores, caches, and other components
- Technology node (e.g., 45nm, 65nm)
- Target clock rate
- Homogeneity of components (whether all cores are identical)
- Device types (high performance, low power, etc.)

Core-level parameters include:
- Pipeline configuration (width, depth)
- Branch prediction mechanisms
- Cache configurations
- Register file sizes
- Number and type of execution units

Sources: [ProcessorDescriptionFiles/Xeon.xml:1-453]()

## Example Processor Models

McPAT includes several example processor models that demonstrate its modeling capabilities:

### ARM A9

A 2-core mobile processor with:
- 45nm technology
- 2 GHz clock rate
- L1 caches and directory
- Memory controller and I/O components

### Intel Xeon

A high-performance server processor with:
- 65nm technology
- 3.4 GHz clock rate
- 2 out-of-order cores
- Three-level cache hierarchy
- Advanced branch prediction

The table below compares key metrics of these processors:

| Processor | Cores | Technology | Clock | L2 Cache | L3 Cache | Peak Power | Area |
|-----------|-------|------------|-------|----------|----------|------------|------|
| ARM A9    | 2     | 45nm       | 2 GHz | Private  | None     | 2.49W      | 6.59mm² |
| Xeon      | 2     | 65nm       | 3.4 GHz | 1MB     | 16MB     | 134.93W    | 410.51mm² |

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:12-26](), [ExampleResults/Xeon:12-29]()

## Power, Area, and Timing Analysis

Once the processor architecture is modeled, McPAT computes detailed power and area metrics for each component. The outputs include:

- **Dynamic Power**: Power consumed during active operation
  - Peak dynamic: Maximum power during operation
  - Runtime dynamic: Average power based on utilization
  
- **Leakage Power**: Power consumed regardless of activity
  - Subthreshold leakage: Current flowing when transistors are off
  - Gate leakage: Current through the gate oxide
  
- **Area**: Physical silicon area for each component

McPAT also reports timing information such as latency and throughput for various components.

For detailed information on power analysis methodology, see [Power Analysis Methodology](#3). For area analysis details, see [Area Analysis Methodology](#4).

Sources: [ExampleResults/ARM_A9_2GHz_withIOC:13-19](), [ExampleResults/Xeon:13-20]()

---

