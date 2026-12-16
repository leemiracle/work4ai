<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator · page 7 Analysis and Testing · fetched 2026-11-22 -->

# Analysis and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/StatType.cpp](src/StatType.cpp)
- [src/StatType.h](src/StatType.h)
- [src/Statistics.h](src/Statistics.h)
- [test_ddr3.py](test_ddr3.py)

</details>



This document covers Ramulator's capabilities for analyzing simulation results and testing the simulator's correctness and performance. The analysis framework centers around a comprehensive statistics collection system that tracks performance metrics during simulation, while the testing infrastructure provides tools for benchmarking and cross-simulator validation.

For detailed information about configuring simulations, see [Configuration and Setup](#6). For integration with external simulators, see [Integration and Interfaces](#5).

## Overview

Ramulator provides two main analysis and testing capabilities:

1. **Statistics Framework** - A comprehensive system for collecting, aggregating, and reporting performance metrics during simulation
2. **Testing Infrastructure** - Tools for benchmarking Ramulator against other DRAM simulators and validating correctness

The statistics system supports both standalone operation and integration with gem5, while the testing infrastructure enables comparative analysis across multiple simulator platforms.

## Core Components Architecture

```mermaid
graph TB
    subgraph "Statistics Framework"
        StatBase["StatBase<br/>Base Statistics Class"]
        StatList["StatList<br/>Statistics Management"]
        StatTypes["Statistical Types"]
        Output["Statistics Output"]
    end
    
    subgraph "Statistical Types"
        Scalar["Stats::Scalar<br/>Simple Counters"]
        Average["Stats::Average<br/>Time-weighted Averages"]
        Vector["Stats::Vector<br/>Array of Scalars"]
        Distribution["Stats::Distribution<br/>Value Distributions"]
        Histogram["Stats::Histogram<br/>Dynamic Histograms"]
    end
    
    subgraph "Wrapper Layer"
        ScalarStat["ScalarStat<br/>Ramulator Wrapper"]
        AverageStat["AverageStat<br/>Ramulator Wrapper"]
        VectorStat["VectorStat<br/>Ramulator Wrapper"]
        DistributionStat["DistributionStat<br/>Ramulator Wrapper"]
    end
    
    subgraph "Testing Infrastructure"
        TestScript["test_ddr3.py<br/>Cross-simulator Testing"]
        TraceGen["Trace Generation<br/>gen_random(), gen_stream()"]
        SimCompare["Simulator Comparison<br/>Ramulator, DRAMSim2, USIMM, etc."]
        PerfMeasure["Performance Measurement<br/>Runtime, Memory, Cycles"]
    end
    
    subgraph "Integration Points"
        Gem5Stats["gem5 Statistics<br/>Stats::* classes"]
        StandaloneStats["Standalone Statistics<br/>Custom StatType classes"]
        TraceFormats["Multiple Trace Formats<br/>ramulator, usimm, drsim, nvmain"]
    end
    
    StatBase --> StatTypes
    StatList --> StatBase
    StatBase --> Output
    
    Scalar --> ScalarStat
    Average --> AverageStat
    Vector --> VectorStat
    Distribution --> DistributionStat
    
    TestScript --> TraceGen
    TestScript --> SimCompare
    SimCompare --> PerfMeasure
    
    ScalarStat --> Gem5Stats
    ScalarStat --> StandaloneStats
    TraceGen --> TraceFormats
```

Sources: [src/StatType.h:1-669](), [src/Statistics.h:1-246](), [test_ddr3.py:1-171]()

## Statistics Collection Flow

The statistics framework operates through a hierarchical collection system that automatically registers and manages performance metrics:

```mermaid
graph TD
    subgraph "Registration Phase"
        StatCreation["Statistic Creation<br/>ScalarStat, VectorStat, etc."]
        AutoRegister["Automatic Registration<br/>all_stats.push_back()"]
        StatList["StatList Registration<br/>statlist.add()"]
    end
    
    subgraph "Collection Phase"
        SimEvents["Simulation Events<br/>Memory Requests, DRAM Operations"]
        StatUpdate["Statistic Updates<br/>operator++, operator+=, sample()"]
        TimeTracking["Time Tracking<br/>curTick, prepare()"]
    end
    
    subgraph "Output Phase"
        PrepareStats["Prepare Statistics<br/>stat.prepare()"]
        FilterStats["Filter Statistics<br/>is_display(), is_nozero()"]
        PrintStats["Print Statistics<br/>stat.print()"]
        OutputFile["Output File<br/>*.stats"]
    end
    
    subgraph "Stat Types Processing"
        ScalarProcess["Scalar Processing<br/>Simple Value Storage"]
        AverageProcess["Average Processing<br/>Time-weighted Calculation"]
        VectorProcess["Vector Processing<br/>Element-wise Operations"]
        DistProcess["Distribution Processing<br/>Bucket Management"]
    end
    
    StatCreation --> AutoRegister
    AutoRegister --> StatList
    
    SimEvents --> StatUpdate
    StatUpdate --> TimeTracking
    
    StatUpdate --> ScalarProcess
    StatUpdate --> AverageProcess
    StatUpdate --> VectorProcess
    StatUpdate --> DistProcess
    
    TimeTracking --> PrepareStats
    PrepareStats --> FilterStats
    FilterStats --> PrintStats
    PrintStats --> OutputFile
```

The `all_stats` vector at [src/StatType.h:35]() automatically collects all created statistics, while the `StatList` class at [src/StatType.h:86-117]() manages output formatting and filtering.

Sources: [src/StatType.h:34-84](), [src/StatType.h:86-117](), [src/Statistics.h:45-111]()

## Testing Infrastructure Components

The testing system provides comprehensive benchmarking and validation capabilities through automated trace generation and cross-simulator comparison:

```mermaid
graph TB
    subgraph "Trace Generation System"
        TraceTypes["Trace Types<br/>Random, Stream"]
        GenRandom["gen_random()<br/>Random Address Patterns"]
        GenStream["gen_stream()<br/>Sequential Access Patterns"]
        TraceFormats["Output Formats<br/>ramulator, usimm, drsim, nvmain"]
    end
    
    subgraph "Simulator Integration"
        RamulatorSim["Ramulator<br/>./ramulator configs/DDR3-config.cfg"]
        DRAMSim2["DRAMSim2<br/>DRAMSim -t trace -s system.ini"]
        USIMM["USIMM<br/>usimm 2Gb_x8.vi trace"]
        DrSim["DrSim<br/>drsim --config ddr3-1600.cfg"]
        NVMain["NVMain<br/>nvmain.fast config trace"]
    end
    
    subgraph "Performance Measurement"
        RuntimeMeasure["Runtime Measurement<br/>psutil.Process.cpu_times()"]
        MemoryMeasure["Memory Measurement<br/>psutil.Process.memory_info()"]
        CycleMeasure["Cycle Measurement<br/>parse_clk() methods"]
        ResultCompare["Result Comparison<br/>Cross-simulator Validation"]
    end
    
    subgraph "Output Analysis"
        ResultDict["Result Dictionary<br/>Trace, Cycles, Runtime, Memory"]
        StatsParsing["Statistics Parsing<br/>Simulator-specific Output"]
        ReportGen["Report Generation<br/>Formatted Results"]
    end
    
    TraceTypes --> GenRandom
    TraceTypes --> GenStream
    GenRandom --> TraceFormats
    GenStream --> TraceFormats
    
    TraceFormats --> RamulatorSim
    TraceFormats --> DRAMSim2
    TraceFormats --> USIMM
    TraceFormats --> DrSim
    TraceFormats --> NVMain
    
    RamulatorSim --> RuntimeMeasure
    RamulatorSim --> MemoryMeasure
    RamulatorSim --> CycleMeasure
    
    RuntimeMeasure --> ResultDict
    MemoryMeasure --> ResultDict
    CycleMeasure --> ResultDict
    ResultDict --> ResultCompare
    ResultCompare --> ReportGen
    
    CycleMeasure --> StatsParsing
    StatsParsing --> ReportGen
```

The main testing script implements the `Sim` base class at [test_ddr3.py:11-18]() with specific implementations for each simulator, including `Ramulator` at [test_ddr3.py:20-31](), `DRAMSim2` at [test_ddr3.py:32-45](), and others.

Sources: [test_ddr3.py:11-82](), [test_ddr3.py:83-99](), [test_ddr3.py:101-168]()

## Statistics Framework Integration

The statistics system provides dual-mode operation supporting both standalone and gem5-integrated execution:

| Mode | Base Classes | Wrapper Classes | Output Method |
|------|--------------|-----------------|---------------|
| Standalone | `Stats::Scalar`, `Stats::Vector` | `ScalarStat`, `VectorStat` | Custom `StatType.h` system |
| gem5 Integration | `gem5::Stats::Scalar`, `gem5::Stats::Vector` | `ScalarStat`, `VectorStat` | gem5 statistics framework |

The integration is controlled by the `INTEGRATED_WITH_GEM5` preprocessor directive at [src/Statistics.h:11](), which switches between implementation backends while maintaining identical API through the wrapper classes at [src/Statistics.h:189-232]().

Key statistic types include:
- **ScalarStat** - Simple counters for events like memory requests
- **AverageStat** - Time-weighted averages for metrics like queue occupancy  
- **VectorStat** - Arrays of scalars for per-bank or per-channel metrics
- **DistributionStat** - Value distributions for latency analysis

Sources: [src/Statistics.h:7-16](), [src/Statistics.h:45-111](), [src/Statistics.h:189-232]()

## Cross-Simulator Testing Workflow

The testing infrastructure enables comprehensive validation through automated comparison across multiple DRAM simulators:

```mermaid
graph LR
    subgraph "Test Configuration"
        TestParams["Test Parameters<br/>n_reqs, rw_ratio, trace_type"]
        SimList["Simulator List<br/>sims = [Ramulator(), DRAMSim2(), ...]"]
        TraceConfig["Trace Configuration<br/>tempfile.NamedTemporaryFile()"]
    end
    
    subgraph "Trace Generation"
        MakeCB["make_cb(files)<br/>Multi-format Callback"]
        RandomTrace["Random Trace<br/>gen_random(cb, n, rw, s, bits)"]
        StreamTrace["Stream Trace<br/>gen_stream(cb, n, rw)"]
        TraceFiles["Trace Files<br/>{name: tempfile} dict"]
    end
    
    subgraph "Simulation Execution"
        SimLoop["Simulator Loop<br/>for sim in sims"]
        ProcessLaunch["Process Launch<br/>subprocess.Popen(sim.argv())"]
        MonitorLoop["Monitoring Loop<br/>psutil.Process monitoring"]
        ResultParsing["Result Parsing<br/>sim.parse_clk()"]
    end
    
    subgraph "Performance Analysis"
        MetricCollection["Metric Collection<br/>Runtime, Memory, Cycles"]
        ResultDict["Result Dictionary<br/>per-simulator results"]
        CrossValidation["Cross Validation<br/>Cycle count comparison"]
        ReportOutput["Report Output<br/>Formatted results"]
    end
    
    TestParams --> SimList
    TestParams --> TraceConfig
    TraceConfig --> MakeCB
    MakeCB --> RandomTrace
    MakeCB --> StreamTrace
    RandomTrace --> TraceFiles
    StreamTrace --> TraceFiles
    
    TraceFiles --> SimLoop
    SimLoop --> ProcessLaunch
    ProcessLaunch --> MonitorLoop
    MonitorLoop --> ResultParsing
    
    ResultParsing --> MetricCollection
    MetricCollection --> ResultDict
    ResultDict --> CrossValidation
    CrossValidation --> ReportOutput
```

The testing system uses the `main()` function at [test_ddr3.py:101-168]() to orchestrate the entire workflow, with performance monitoring via `psutil` at [test_ddr3.py:146-156]() and result parsing through simulator-specific `parse_clk()` methods.

Sources: [test_ddr3.py:101-168](), [test_ddr3.py:83-99](), [test_ddr3.py:20-82]()

---

