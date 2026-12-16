<!-- source: DeepWiki mcp.deepwiki.com · repo HewlettPackard/mcpat · page 3 Power Analysis Methodology · fetched 2026-11-22 -->

# Power Analysis Methodology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ExampleResults/ARM_A9_2GHz](ExampleResults/ARM_A9_2GHz)
- [ExampleResults/Penryn](ExampleResults/Penryn)
- [ExampleResults/T1_SBT_64](ExampleResults/T1_SBT_64)

</details>



## Purpose and Scope

This document explains the methodology used in McPAT for analyzing power consumption in processor architectures. It covers how McPAT models, calculates, and reports different types of power consumption (dynamic, leakage) across processor components, as well as power optimization techniques like power gating. For information about area analysis, see [Area Analysis Methodology](#4).

## Power Components Overview

McPAT analyzes three fundamental power components in processor architectures:

```mermaid
flowchart TD
    TotalPower["Total Power"] --> DynamicPower["Dynamic Power"]
    TotalPower --> LeakagePower["Leakage Power"]
    DynamicPower --> PeakDynamic["Peak Dynamic Power"]
    DynamicPower --> RuntimeDynamic["Runtime Dynamic Power"]
    LeakagePower --> Subthreshold["Subthreshold Leakage"]
    LeakagePower --> GateLeakage["Gate Leakage"]
```

**Diagram: Power Components in McPAT**

Sources: ExampleResults/ARM_A9_2GHz:14-19, ExampleResults/Penryn:14-19

### Power Component Definitions

| Power Component | Definition | Source in Output Files |
|-----------------|------------|------------------------|
| Peak Dynamic Power | Maximum power consumed during switching activity | `Peak Dynamic` |
| Runtime Dynamic Power | Actual dynamic power during operation (activity-dependent) | `Runtime Dynamic` |
| Subthreshold Leakage | Current leakage between source and drain when transistor is "off" | `Subthreshold Leakage` |
| Gate Leakage | Current leakage through the gate oxide insulation | `Gate Leakage` |
| Total Leakage | Sum of subthreshold and gate leakage | `Total Leakage` |

Sources: ExampleResults/ARM_A9_2GHz:14-19, ExampleResults/Penryn:14-19

## Power Analysis Workflow

McPAT performs power analysis through a hierarchical approach that begins with processor specifications and generates detailed power estimates at multiple levels.

```mermaid
flowchart TD
    XMLInput["XML Input Description"]
    XMLInput --> ProcessorParams["Processor Parameters Extraction"]
    ProcessorParams --> ComponentModels["Component-level Models"]
    ComponentModels --> DynamicPowerCalc["Dynamic Power Calculation"]
    ComponentModels --> LeakagePowerCalc["Leakage Power Calculation"]
    DynamicPowerCalc --> ActivityFactor["Activity Factor Application"]
    ActivityFactor --> RuntimeDynamic["Runtime Dynamic Power"]
    DynamicPowerCalc --> PeakDynamic["Peak Dynamic Power"]
    LeakagePowerCalc --> PowerGating["Power Gating Analysis"]
    LeakagePowerCalc --> SubthresholdLeakage["Subthreshold Leakage"]
    LeakagePowerCalc --> GateLeakage["Gate Leakage"]
    RuntimeDynamic --> TotalPower["Total Power Calculation"]
    PeakDynamic --> TotalPower
    SubthresholdLeakage --> TotalPower
    GateLeakage --> TotalPower
    TotalPower --> HierarchicalReport["Hierarchical Power Report"]
```

**Diagram: Power Analysis Process Flow in McPAT**

Sources: ExampleResults/ARM_A9_2GHz:1-43, ExampleResults/Penryn:1-47

## Hierarchical Power Analysis

McPAT breaks down power analysis across multiple levels of the processor hierarchy.

```mermaid
flowchart TD
    Processor["Processor"] --> Cores["Cores"]
    Processor --> CacheSystems["Cache Systems"]
    Processor --> NoC["Network on Chip"]
    
    Cores --> Core["Core Components"]
    Core --> IF["Instruction Fetch Unit"]
    Core --> LSU["Load Store Unit"]
    Core --> MMU["Memory Management Unit"]
    Core --> EXU["Execution Unit"]
    Core --> RU["Renaming Unit"]
    
    IF --> ICache["Instruction Cache"]
    IF --> BranchPred["Branch Predictor"]
    IF --> BTB["Branch Target Buffer"]
    IF --> InstrBuffer["Instruction Buffer"]
    IF --> InstrDecoder["Instruction Decoder"]
    
    LSU --> DCache["Data Cache"]
    LSU --> LoadQ["Load Queue"]
    LSU --> StoreQ["Store Queue"]
    
    EXU --> RegFiles["Register Files"]
    EXU --> InstrSched["Instruction Scheduler"]
    EXU --> IntALUs["Integer ALUs"]
    EXU --> FPUnits["Floating Point Units"]
    EXU --> ComplexALUs["Complex ALUs"]
    EXU --> ResultsBus["Results Broadcast Bus"]
    
    CacheSystems --> L2["L2 Cache"]
    CacheSystems --> L3["L3 Cache"]
    
    NoC --> Router["Router"]
    NoC --> Links["Links"]
```

**Diagram: Hierarchical Power Analysis Components**

Sources: ExampleResults/ARM_A9_2GHz:12-282, ExampleResults/Penryn:12-327, ExampleResults/T1_SBT_64:12-280

## Power Gating Analysis

McPAT includes support for analyzing power gating, an important power optimization technique. The framework calculates and reports both regular leakage power and leakage power with power gating applied.

```mermaid
flowchart LR
    LeakagePower["Leakage Power"] --> PowerGating["Power Gating Applied"]
    LeakagePower --> NoPowerGating["No Power Gating"]
    
    PowerGating --> ReducedLeakage["Reduced Subthreshold Leakage"]
    NoPowerGating --> FullLeakage["Full Subthreshold Leakage"]
    
    ReducedLeakage --> PowerGatedComponents["Components with Power Gating:<br>Cores, Caches, Execution Units"]
    FullLeakage --> AlwaysOnComponents["Always-On Components"]
```

**Diagram: Power Gating Analysis in McPAT**

Sources: ExampleResults/Penryn:18, ExampleResults/T1_SBT_64:18

### Power Gating Effectiveness

The table below shows the effectiveness of power gating in reducing leakage power for various components, based on example results:

| Component | Subthreshold Leakage | With Power Gating | Reduction |
|-----------|----------------------|-------------------|-----------|
| Processor (Penryn) | 8.67012 W | 4.25769 W | 50.9% |
| Cores (Penryn) | 5.85366 W | 2.66249 W | 54.5% |
| L2 Cache (Penryn) | 2.78837 W | 1.58256 W | 43.2% |
| Instruction Fetch (Penryn) | 0.374573 W | 0.177025 W | 52.7% |
| Load Store Unit (Penryn) | 0.3089 W | 0.143598 W | 53.5% |

Sources: ExampleResults/Penryn:16-18, ExampleResults/Penryn:24-28, ExampleResults/Penryn:34-36, ExampleResults/Penryn:61-63, ExampleResults/Penryn:182-184

## Component-Level Power Analysis Examples

### Core Components Power Distribution

The following table illustrates the typical power distribution across core components based on the Penryn example:

| Component | Peak Dynamic | Subthreshold Leakage | Runtime Dynamic | % of Core Dynamic |
|-----------|--------------|----------------------|-----------------|-------------------|
| Instruction Fetch | 1.866 W | 0.375 W | 2.535 W | 12.9% |
| Renaming Unit | 0.749 W | 0.013 W | 0.916 W | 5.2% |
| Load Store Unit | 2.945 W | 0.309 W | 6.832 W | 20.3% |
| Memory Management | 0.250 W | 0.033 W | 1.196 W | 1.7% |
| Execution Unit | 8.695 W | 1.095 W | 11.476 W | 59.9% |

Sources: ExampleResults/Penryn:59-239

### Power Analysis of Execution Units

Execution units typically consume a significant portion of core power. The breakdown below shows the relative power consumption of different execution unit components:

| Execution Component | Peak Dynamic | Subthreshold Leakage | Runtime Dynamic | % of Exec Dynamic |
|---------------------|--------------|----------------------|-----------------|-------------------|
| Register Files | 0.644 W | 0.006 W | 0.331 W | 7.4% |
| Instruction Scheduler | 3.356 W | 0.077 W | 4.056 W | 38.6% |
| Integer ALUs | 1.581 W | 0.236 W | 0.826 W | 18.2% |
| Floating Point Units | 0.517 W | 0.585 W | 0.967 W | 5.9% |
| Complex ALUs | 0.193 W | 0.118 W | 1.148 W | 2.2% |
| Results Broadcast Bus | 2.189 W | 0.060 W | 3.718 W | 25.2% |

Sources: ExampleResults/Penryn:241-327

## Dynamic Power Analysis

Dynamic power consumption in McPAT is calculated based on the switching activity of transistors and the capacitive load being driven. The analysis accounts for:

1. Circuit capacitance
2. Switching activity factor
3. Supply voltage
4. Operating frequency

The fundamental equation used is:

P_dynamic = α × C × V² × f

Where:
- α is the activity factor
- C is the capacitance
- V is the supply voltage
- f is the operating frequency

McPAT reports two types of dynamic power:
1. **Peak Dynamic Power**: The maximum possible dynamic power assuming maximum activity
2. **Runtime Dynamic Power**: The actual dynamic power considering realistic activity factors

Sources: ExampleResults/ARM_A9_2GHz:16, ExampleResults/ARM_A9_2GHz:19, ExampleResults/Penryn:16, ExampleResults/Penryn:19

## Leakage Power Analysis

McPAT performs detailed analysis of leakage power, which consists of two main components:

### 1. Subthreshold Leakage

This occurs due to current flowing between source and drain when the transistor is supposedly "off". It's highly dependent on:
- Threshold voltage
- Temperature
- Channel dimensions

### 2. Gate Leakage

This is caused by tunneling current through the gate oxide insulation. It depends on:
- Oxide thickness
- Gate area
- Supply voltage

McPAT calculates these leakage components separately and also reports the total leakage power.

Sources: ExampleResults/ARM_A9_2GHz:15, ExampleResults/ARM_A9_2GHz:17-18, ExampleResults/Penryn:15, ExampleResults/Penryn:17-18

## Technology Considerations in Power Analysis

McPAT's power analysis is technology-aware, with adjustments based on the manufacturing process node:

| Technology Node | Examples in Repository | Device Type |
|-----------------|------------------------|-------------|
| 22 nm | T1_SBT_64 | ITRS high performance |
| 40 nm | ARM_A9_2GHz | ITRS low operating power |
| 45 nm | Penryn | ITRS high performance |

The tool also considers:
1. Use of long-channel devices where appropriate
2. Interconnect metal projection assumptions
3. Device type (high performance vs. low operating power)

Sources: ExampleResults/ARM_A9_2GHz:6-8, ExampleResults/Penryn:6-8, ExampleResults/T1_SBT_64:6-8

## Interpreting Power Reports

McPAT provides power reports at various levels of detail. A typical report includes:

1. Processor-level summary (total power, leakage, dynamic)
2. Major component breakdown (cores, caches, NoC)
3. Core-level breakdown (instruction fetch, execution, etc.)
4. Detailed component analysis

When analyzing reports, consider:
- The relative contribution of dynamic vs. leakage power
- The effectiveness of power gating
- Component-wise power distribution
- The relationship between power and performance

The power metrics should be evaluated alongside performance metrics to understand efficiency tradeoffs.

Sources: ExampleResults/ARM_A9_2GHz:4-306, ExampleResults/Penryn:4-355, ExampleResults/T1_SBT_64:4-281

---

