<!-- source: DeepWiki mcp.deepwiki.com · repo HewlettPackard/mcpat · page 6 Example Processor Analyses · fetched 2026-11-22 -->

# Example Processor Analyses

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExampleResults/ARM_A9_2GHz](ExampleResults/ARM_A9_2GHz)
- [ExampleResults/Alpha21364](ExampleResults/Alpha21364)
- [ExampleResults/Penryn](ExampleResults/Penryn)
- [ExampleResults/T1](ExampleResults/T1)
- [ExampleResults/Xeon](ExampleResults/Xeon)

</details>



This page provides an overview of the example processor architectures analyzed in the McPAT repository. These reference implementations demonstrate McPAT's ability to model and analyze various processor designs across different technology nodes, market segments, and architectural approaches. For detailed information about specific processor architectures, see their respective analysis pages ([ARM A9 Analysis](#6.1), [Alpha21364 Analysis](#6.2), etc.).

## Overview of Processor Models

The McPAT repository includes analysis results for five representative processor architectures, spanning from mobile/embedded processors to high-end server processors:

| Processor  | Technology | Clock Rate | Cores | Target Market      | Year (approx.) |
|------------|------------|------------|-------|-------------------|----------------|
| ARM A9     | 40 nm      | 2.0 GHz    | 2     | Mobile/Embedded   | 2008-2010      |
| Alpha21364 | 180 nm     | 1.2 GHz    | 1     | Server            | 2003           |
| Penryn     | 45 nm      | 2.6 GHz    | 2     | Desktop/Mobile    | 2007-2008      |
| T1         | 90 nm      | 1.2 GHz    | 8     | Server            | 2005           |
| Xeon       | 65 nm      | 3.4 GHz    | 2     | Server            | 2006-2007      |

These processors represent a variety of design approaches, from the area and power-efficient ARM A9 to the high-performance Alpha21364 and Xeon processors.

Sources: [ExampleResults/ARM_A9_2GHz:9](), [ExampleResults/Alpha21364:18](), [ExampleResults/Penryn:9](), [ExampleResults/T1:9](), [ExampleResults/Xeon:9]()

## Processor Architecture Comparison

```mermaid
graph TD
    subgraph "Processor Architectures in Repository"
        ARM["ARM A9"]
        Alpha["Alpha21364"]
        Penryn["Penryn"]
        T1["T1"]
        Xeon["Xeon"]
    end

    ARM --> ARM_specs["2 cores, 40nm<br>2 GHz<br>Mobile/Embedded"]
    ARM --> ARM_area["Area: 5.40 mm²"]
    ARM --> ARM_power["Peak: 1.74W<br>Runtime: 2.96W"]
    
    Alpha --> Alpha_specs["1 core, 180nm<br>1.2 GHz<br>Server"]
    Alpha --> Alpha_area["Area: 311.69 mm²"]
    Alpha --> Alpha_power["Peak: 86.03W<br>Runtime: 83.68W"]
    
    Penryn --> Penryn_specs["2 cores, 45nm<br>2.6 GHz<br>Desktop/Mobile"]
    Penryn --> Penryn_area["Area: 92.02 mm²"]
    Penryn --> Penryn_power["Peak: 45.98W<br>Runtime: 36.14W"]
    
    T1 --> T1_specs["8 cores, 90nm<br>1.2 GHz<br>Server"]
    T1 --> T1_area["Area: 269.70 mm²"]
    T1 --> T1_power["Peak: 52.59W<br>Runtime: 38.18W"]
    
    Xeon --> Xeon_specs["2 cores, 65nm<br>3.4 GHz<br>Server"]
    Xeon --> Xeon_area["Area: 410.51 mm²"]
    Xeon --> Xeon_power["Peak: 134.94W<br>Runtime: 72.92W"]
```

Sources: [ExampleResults/ARM_A9_2GHz:13-19](), [ExampleResults/Alpha21364:22-28](), [ExampleResults/Penryn:13-20](), [ExampleResults/T1:13-20](), [ExampleResults/Xeon:13-20]()

## Power, Area, and Thermal Characteristics

The following table compares key power and area metrics across the five processor models:

| Processor  | Area (mm²) | Peak Power (W) | Total Leakage (W) | Peak Dynamic (W) | Runtime Dynamic (W) |
|------------|------------|---------------|-------------------|-------------------|---------------------|
| ARM A9     | 5.40       | 1.74          | 0.11              | 1.63              | 2.96                |
| Alpha21364 | 311.69     | 86.03         | 0.14              | 85.89             | 83.68               |
| Penryn     | 92.02      | 45.98         | 9.27              | 36.70             | 36.14               |
| T1         | 269.70     | 52.59         | 9.99              | 42.60             | 38.18               |
| Xeon       | 410.51     | 134.94        | 36.83             | 98.11             | 72.92               |

This data illustrates the substantial differences in power consumption and die area across different processor designs and target markets. The mobile-focused ARM A9 has dramatically lower power consumption and area compared to the server-class processors.

Sources: [ExampleResults/ARM_A9_2GHz:13-19](), [ExampleResults/Alpha21364:22-28](), [ExampleResults/Penryn:13-20](), [ExampleResults/T1:13-20](), [ExampleResults/Xeon:13-20]()

## Component-Level Analysis

### Memory Hierarchy

The processors feature different memory hierarchy configurations:

```mermaid
graph TD
    subgraph "Memory Hierarchy Comparison"
        ARM_MEM["ARM A9<br>Memory Hierarchy"]
        Alpha_MEM["Alpha21364<br>Memory Hierarchy"]
        Penryn_MEM["Penryn<br>Memory Hierarchy"]
        T1_MEM["T1<br>Memory Hierarchy"]
        Xeon_MEM["Xeon<br>Memory Hierarchy"]
    end
    
    ARM_MEM --> ARM_L1["L1 Cache (I/D)"]
    ARM_MEM --> ARM_DIR["First Level Directory<br>0.54 mm²"]
    
    Alpha_MEM --> Alpha_L1["L1 Cache (I/D)"]
    Alpha_MEM --> Alpha_L2["L2 Cache<br>135.61 mm²"]
    Alpha_MEM --> Alpha_DIR["Second Level Directory<br>1.67 mm²"]
    
    Penryn_MEM --> Penryn_L1["L1 Cache (I/D)"]
    Penryn_MEM --> Penryn_L2["L2 Cache<br>48.25 mm²"]
    
    T1_MEM --> T1_L1["L1 Cache (I/D)"]
    T1_MEM --> T1_L2["L2 Cache<br>107.20 mm²"]
    T1_MEM --> T1_DIR["First Level Directory<br>14.09 mm²"]
    
    Xeon_MEM --> Xeon_L1["L1 Cache (I/D)"]
    Xeon_MEM --> Xeon_L2["L2 Cache<br>16.00 mm²"]
    Xeon_MEM --> Xeon_L3["L3 Cache<br>293.28 mm²"]
```

The memory hierarchy varies significantly across processors, with some featuring extensive multi-level caches and directories, while others have simpler configurations.

Sources: [ExampleResults/ARM_A9_2GHz:29-42](), [ExampleResults/Alpha21364:43-53](), [ExampleResults/Penryn:31-38](), [ExampleResults/T1:42-58](), [ExampleResults/Xeon:32-39,362-368]()

### Core Components

The composition and power characteristics of core components also vary across processors:

| Processor  | IFU Power (W) | LSU Power (W) | Execution Unit Power (W) | Total Core Power (W) |
|------------|---------------|---------------|--------------------------|----------------------|
| ARM A9     | 0.34          | 0.08          | 0.34                     | 0.79                 |
| Alpha21364 | 8.68          | 8.72          | 23.17                    | 51.62                |
| Penryn     | 1.87          | 2.95          | 8.70                     | 14.51                |
| T1         | 0.82          | 0.33          | 1.76                     | 3.15                 |
| Xeon       | 5.65          | 3.93          | 22.06                    | 39.30                |

This table shows the peak dynamic power of key core components: Instruction Fetch Unit (IFU), Load Store Unit (LSU), and Execution Units.

Sources: [ExampleResults/ARM_A9_2GHz:53-81](), [ExampleResults/Alpha21364:78-105](), [ExampleResults/Penryn:58-86](), [ExampleResults/T1:76-106](), [ExampleResults/Xeon:58-86]()

## Detailed Analysis by Processor

### ARM A9

The ARM A9 is a low-power processor designed for mobile and embedded applications:

```mermaid
graph TD
    ARM_A9["ARM A9 Processor<br>5.40 mm², 1.74W Peak"]
    ARM_A9 --> ARM_Cores["Cores (2)<br>4.85 mm², 1.57W"]
    ARM_A9 --> ARM_Directory["First Level Directory<br>0.54 mm², 0.05W"]
    ARM_A9 --> ARM_NoC["NoC (Bus)<br>0.01 mm², 0.02W"]
    
    ARM_Cores --> ARM_Core["Core<br>2.42 mm², 0.79W"]
    
    ARM_Core --> ARM_IFU["Instruction Fetch Unit<br>0.52 mm², 0.34W"]
    ARM_Core --> ARM_RU["Renaming Unit<br>0.02 mm², 0.02W"]
    ARM_Core --> ARM_LSU["Load Store Unit<br>0.37 mm², 0.08W"]
    ARM_Core --> ARM_MMU["Memory Management Unit<br>0.02 mm², 0.01W"]
    ARM_Core --> ARM_EXU["Execution Unit<br>1.43 mm², 0.34W"]
    
    ARM_IFU --> ARM_ICache["Instruction Cache<br>0.32 mm², 0.06W"]
    ARM_IFU --> ARM_BTB["Branch Target Buffer<br>0.12 mm², 0.01W"]
    ARM_IFU --> ARM_BP["Branch Predictor<br>0.07 mm², 0.01W"]
    
    ARM_EXU --> ARM_IntALU["Integer ALUs (3)<br>0.10 mm², 0.03W"]
    ARM_EXU --> ARM_FPU["Floating Point Units (1)<br>0.97 mm², 0.00W"]
    ARM_EXU --> ARM_ComplexALU["Complex ALUs (1)<br>0.10 mm², 0.02W"]
```

The ARM A9 represents the low-power end of the spectrum, with minimal area and power consumption. It has a simple memory hierarchy and modest execution resources, optimized for efficiency rather than raw performance.

Sources: [ExampleResults/ARM_A9_2GHz:12-42](), [ExampleResults/ARM_A9_2GHz:46-281]()

### Alpha21364

The Alpha21364 is a high-performance server processor from the early 2000s:

```mermaid
graph TD
    Alpha["Alpha21364 Processor<br>311.69 mm², 86.03W Peak"]
    Alpha --> Alpha_Core["Core<br>127.71 mm², 51.62W"]
    Alpha --> Alpha_L2["L2 Cache<br>135.61 mm², 4.76W"]
    Alpha --> Alpha_Directory["Second Level Directory<br>1.67 mm², 0.83W"]
    Alpha --> Alpha_NoC["NoC<br>28.94 mm², 14.94W"]
    Alpha --> Alpha_MC["Memory Controllers (2)<br>17.76 mm², 13.74W"]
    
    Alpha_Core --> Alpha_IFU["Instruction Fetch Unit<br>27.20 mm², 8.68W"]
    Alpha_Core --> Alpha_RU["Renaming Unit<br>3.11 mm², 8.43W"]
    Alpha_Core --> Alpha_LSU["Load Store Unit<br>48.65 mm², 8.72W"]
    Alpha_Core --> Alpha_MMU["Memory Management Unit<br>10.92 mm², 2.62W"]
    Alpha_Core --> Alpha_EXU["Execution Unit<br>29.31 mm², 23.17W"]
    
    Alpha_NoC --> Alpha_Router["Router<br>28.26 mm², 7.33W"]
    Alpha_NoC --> Alpha_Links["Links<br>0.67 mm², 7.61W"]
```

The Alpha21364 features a single high-performance core with extensive execution resources, large caches, and dedicated memory controllers. Despite its older technology node (180nm), it consumes significant power, reflecting its focus on maximum performance.

Sources: [ExampleResults/Alpha21364:21-60](), [ExampleResults/Alpha21364:70-307]()

### Penryn

Penryn is an Intel processor for desktop and mobile systems from the Core 2 era:

```mermaid
graph TD
    Penryn["Penryn Processor<br>92.02 mm², 45.98W Peak"]
    Penryn --> Penryn_Cores["Cores (2)<br>42.85 mm², 29.01W"]
    Penryn --> Penryn_L2["L2 Cache<br>48.25 mm², 3.63W"]
    Penryn --> Penryn_NoC["NoC (Bus)<br>0.92 mm², 4.06W"]
    
    Penryn_Cores --> Penryn_Core["Core<br>21.43 mm², 14.51W"]
    
    Penryn_Core --> Penryn_IFU["Instruction Fetch Unit<br>3.39 mm², 1.87W"]
    Penryn_Core --> Penryn_RU["Renaming Unit<br>0.07 mm², 0.75W"]
    Penryn_Core --> Penryn_LSU["Load Store Unit<br>4.94 mm², 2.95W"]
    Penryn_Core --> Penryn_MMU["Memory Management Unit<br>0.37 mm², 0.25W"]
    Penryn_Core --> Penryn_EXU["Execution Unit<br>8.27 mm², 8.70W"]
    
    Penryn_EXU --> Penryn_ALU["Integer ALUs (6)<br>0.47 mm², 1.58W"]
    Penryn_EXU --> Penryn_FPU["Floating Point Units (2)<br>4.66 mm², 0.52W"]
    Penryn_EXU --> Penryn_ComplexALU["Complex ALUs (1)<br>0.24 mm², 0.19W"]
```

Penryn represents a balanced design targeting both desktop and mobile systems. It features moderate execution resources, a substantial L2 cache, and power-saving technologies like power gating.

Sources: [ExampleResults/Penryn:12-47](), [ExampleResults/Penryn:50-328]()

### T1

Sun's T1 processor (UltraSPARC T1) is an early many-core server processor:

```mermaid
graph TD
    T1["T1 Processor<br>269.70 mm², 52.59W Peak"]
    T1 --> T1_Cores["Cores (8)<br>107.92 mm², 25.24W"]
    T1 --> T1_L2["L2 Cache<br>107.20 mm², 5.31W"]
    T1 --> T1_Directory["First Level Directory<br>14.09 mm², 3.58W"]
    T1 --> T1_NoC["NoC<br>9.29 mm², 3.61W"]
    T1 --> T1_MC["Memory Controllers (4)<br>31.20 mm², 4.87W"]
    
    T1_Cores --> T1_Core["Core<br>13.49 mm², 3.15W"]
    
    T1_Core --> T1_IFU["Instruction Fetch Unit<br>4.52 mm², 0.82W"]
    T1_Core --> T1_LSU["Load Store Unit<br>1.83 mm², 0.33W"]
    T1_Core --> T1_MMU["Memory Management Unit<br>1.38 mm², 0.24W"]
    T1_Core --> T1_EXU["Execution Unit<br>2.46 mm², 1.76W"]
    
    T1_NoC --> T1_Router["Router<br>4.64 mm², 1.81W"]
    T1_NoC --> T1_VCB["Virtual Channel Buffer<br>1.29 mm², 0.32W"]
    T1_NoC --> T1_Crossbar["Crossbar<br>1.36 mm², 1.48W"]
```

The T1 processor takes a different approach with eight simpler cores, making it one of the early champions of thread-level parallelism. Each core has relatively modest execution resources, but together they deliver substantial throughput.

Sources: [ExampleResults/T1:12-66](), [ExampleResults/T1:67-241](), [ExampleResults/T1:294-332]()

### Xeon

The Xeon processor is a high-performance server processor from Intel:

```mermaid
graph TD
    Xeon["Xeon Processor<br>410.51 mm², 134.94W Peak"]
    Xeon --> Xeon_Cores["Cores (2)<br>111.71 mm², 78.60W"]
    Xeon --> Xeon_L3["L3 Cache<br>293.28 mm², 6.70W"]
    Xeon --> Xeon_NoC["NoC (Bus)<br>5.51 mm², 12.81W"]
    
    Xeon_Cores --> Xeon_Core["Core<br>55.86 mm², 39.30W"]
    
    Xeon_Core --> Xeon_L2["L2 Cache<br>16.00 mm², 3.17W"]
    Xeon_Core --> Xeon_IFU["Instruction Fetch Unit<br>8.46 mm², 5.65W"]
    Xeon_Core --> Xeon_RU["Renaming Unit<br>0.58 mm², 3.33W"]
    Xeon_Core --> Xeon_LSU["Load Store Unit<br>4.41 mm², 3.93W"]
    Xeon_Core --> Xeon_MMU["Memory Management Unit<br>0.79 mm², 1.17W"]
    Xeon_Core --> Xeon_EXU["Execution Unit<br>16.53 mm², 22.06W"]
    
    Xeon_EXU --> Xeon_ALU["Integer ALUs (6)<br>0.67 mm², 4.56W"]
    Xeon_EXU --> Xeon_FPU["Floating Point Units (2)<br>9.72 mm², 1.43W"]
    Xeon_EXU --> Xeon_ComplexALU["Complex ALUs (1)<br>0.34 mm², 0.51W"]
```

The Xeon processor represents the high-performance server segment, with substantial execution resources, a large L3 cache, and high power consumption. It emphasizes single-thread performance while maintaining reasonable power efficiency for its time.

Sources: [ExampleResults/Xeon:12-48](), [ExampleResults/Xeon:50-359](), [ExampleResults/Xeon:362-386]()

## Conclusion

The McPAT repository provides analysis results for diverse processor architectures spanning different market segments and design philosophies. These example analyses demonstrate the framework's ability to model various microarchitectural approaches and evaluate their impact on power, area, and performance characteristics.

For detailed information on the methodology used in these analyses, see:
- [Power Analysis Methodology](#3)
- [Area Analysis Methodology](#4)
- [Input File Format](#5)

For more detailed analysis of each processor architecture, see their respective dedicated pages.

Sources: [ExampleResults/ARM_A9_2GHz](), [ExampleResults/Alpha21364](), [ExampleResults/Penryn](), [ExampleResults/T1](), [ExampleResults/Xeon]()

---

