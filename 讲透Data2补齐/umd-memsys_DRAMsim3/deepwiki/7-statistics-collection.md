<!-- source: DeepWiki mcp.deepwiki.com · repo umd-memsys/DRAMsim3 · page 7 Statistics Collection · fetched 2026-11-22 -->

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [src/controller.cc](src/controller.cc)
- [src/controller.h](src/controller.h)
- [src/simple_stats.cc](src/simple_stats.cc)
- [src/simple_stats.h](src/simple_stats.h)

</details>



This document details the statistics collection system in DRAMsim3, which tracks and reports various performance, energy, and operational metrics during DRAM simulation. The statistics system provides both per-epoch and final summary reports, supporting both textual and JSON output formats.

## Overview

DRAMsim3 implements a comprehensive statistics collection framework through the `SimpleStats` class that records metrics such as command counts, latencies, energy consumption, and memory bandwidth. The Controller component tracks events during simulation and updates the statistics accordingly, with periodic and final output capabilities.

```mermaid
graph TD
    subgraph "Statistics Collection System"
        SimpleStats["SimpleStats Class"]
        Stats["Statistics Types"]
        Collection["Collection Process"]
        Output["Output System"]
    end

    Stats -->|"includes"| Counters["Counters"]
    Stats -->|"includes"| VecCounters["Vector Counters"]
    Stats -->|"includes"| Histograms["Histograms"]
    Stats -->|"includes"| Energy["Energy Metrics"]
    Stats -->|"includes"| Calculated["Calculated Stats"]

    Controller["Controller"] -->|"updates"| SimpleStats
    Transaction["Transaction Completion"] -->|"triggers update"| SimpleStats
    CommandIssue["Command Issue"] -->|"triggers update"| SimpleStats
    ClockTick["Clock Tick"] -->|"increments cycles"| SimpleStats

    SimpleStats -->|"manages"| Collection
    SimpleStats -->|"generates"| Output
    Output -->|"produces"| JSONOutput["JSON Output"]
    Output -->|"produces"| TextOutput["Text Output"]
    
    epoch["Epoch Boundary"] -->|"triggers"| EpochStats["PrintEpochStats()"]
    simulation["Simulation End"] -->|"triggers"| FinalStats["PrintFinalStats()"]
    
    EpochStats -->|"calls"| Output
    FinalStats -->|"calls"| Output
```

Sources: [src/simple_stats.h:1-104](), [src/controller.h:14-35]()

## SimpleStats Class Structure

The `SimpleStats` class is the core component of the statistics system, maintaining various types of statistics and providing methods to update, calculate, and report them.

```mermaid
classDiagram
    class SimpleStats {
        -Config& config_
        -int channel_id_
        
        -counters_: Map<string, uint64_t>
        -epoch_counters_: Map<string, uint64_t>
        -vec_counters_: Map<string, vector<uint64_t>>
        -epoch_vec_counters_: Map<string, vector<uint64_t>>
        -doubles_: Map<string, double>
        -vec_doubles_: Map<string, vector<double>>
        -calculated_: Map<string, double>
        -histo_counts_: Map<string, Map<int, uint64_t>>
        -epoch_histo_counts_: Map<string, Map<int, uint64_t>>
        
        +SimpleStats(Config& config, int channel_id)
        +Increment(string name)
        +IncrementVec(string name, int pos)
        +IncrementVecBy(string name, int pos, int num)
        +AddValue(string name, int value)
        +RankBackgroundEnergy(int rank): double
        +PrintEpochStats()
        +PrintFinalStats()
        +Reset()
        
        -InitStat(string name, string type, string desc)
        -InitVecStat(string name, string type, string desc, string part_name, int len)
        -InitHistoStat(string name, string desc, int start, int end, int bins)
        -UpdateCounters()
        -UpdateHistoBins()
        -GetHistoAvg(HistoCount&): double
        -UpdatePrints(bool epoch)
        -UpdateEpochStats()
        -UpdateFinalStats()
    }
```

Sources: [src/simple_stats.h:14-102]()

## Types of Statistics

DRAMsim3 collects the following types of statistics:

### 1. Counter Statistics
Simple numeric counters that track occurrences of events.

### 2. Vector Counter Statistics
Arrays of counters, typically organized per-rank or per-bank.

### 3. Histogram Statistics
Distributions of values like latencies, organized into bins.

### 4. Energy Statistics
Metrics tracking energy consumption of different operations.

### 5. Calculated Statistics
Derived metrics computed from other statistics.

Here's a table of some key statistics collected:

| Category | Statistic Name | Description |
|----------|----------------|-------------|
| Counter | num_cycles | Number of DRAM cycles |
| Counter | num_reads_done | Number of read requests completed |
| Counter | num_writes_done | Number of write requests completed |
| Counter | num_act_cmds | Number of ACTIVATE commands |
| Counter | num_pre_cmds | Number of PRECHARGE commands |
| Counter | num_ref_cmds | Number of REFRESH commands |
| Vector | all_bank_idle_cycles | Cycles where all banks in a rank are idle |
| Vector | rank_active_cycles | Cycles where a rank is active |
| Histogram | read_latency | Distribution of read request latencies |
| Histogram | write_latency | Distribution of write command latencies |
| Energy | act_energy | Energy consumed by activations |
| Energy | read_energy | Energy consumed by reads |
| Energy | write_energy | Energy consumed by writes |
| Calculated | average_bandwidth | Average bandwidth utilization |
| Calculated | total_energy | Total energy consumption |
| Calculated | average_power | Average power consumption |

Sources: [src/simple_stats.cc:19-78]()

## Statistics Initialization

All statistics are initialized in the `SimpleStats` constructor. The initialization process involves:

1. Creating counters, vectors, and histograms with names and descriptions
2. Setting up data structures to track statistics during simulation
3. Configuring output formats

There are three initialization methods used for different types of statistics:
- `InitStat()` for simple counters and double values
- `InitVecStat()` for vector statistics
- `InitHistoStat()` for histogram statistics

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant StatsContainers

    Controller->>SimpleStats: Create(config, channel_id)
    SimpleStats->>SimpleStats: Constructor
    
    loop for each statistic
        SimpleStats->>SimpleStats: InitStat(name, type, description)
        SimpleStats->>StatsContainers: Create counter/double
    end
    
    loop for each vector statistic
        SimpleStats->>SimpleStats: InitVecStat(name, type, desc, part_name, len)
        SimpleStats->>StatsContainers: Create vector counter/double
    end
    
    loop for each histogram
        SimpleStats->>SimpleStats: InitHistoStat(name, desc, start, end, bins)
        SimpleStats->>StatsContainers: Setup histogram bins
    end
```

Sources: [src/simple_stats.cc:19-234](), [src/simple_stats.h:49-55]()

## Statistics Collection Process

Statistics are collected throughout the simulation process, primarily by the Controller component. The collection happens at different points:

### Command Issuance
When commands are issued to the DRAM, the Controller updates corresponding statistics:

```mermaid
flowchart TD
    start["IssueCommand(cmd)"]
    updateStats["UpdateCommandStats(cmd)"]
    checkType["Check cmd.cmd_type"]
    incRead["Increment 'num_read_cmds'"]
    incWrite["Increment 'num_write_cmds'"]
    incAct["Increment 'num_act_cmds'"]
    incPre["Increment 'num_pre_cmds'"]
    incRef["Increment 'num_ref_cmds'"]
    incRefb["Increment 'num_refb_cmds'"]
    checkRowHit["Check for row hit"]
    incRowHit["Increment row hit counter"]
    
    start --> updateStats
    updateStats --> checkType
    
    checkType -->|"READ/READ_PRECHARGE"| incRead
    checkType -->|"WRITE/WRITE_PRECHARGE"| incWrite
    checkType -->|"ACTIVATE"| incAct
    checkType -->|"PRECHARGE"| incPre
    checkType -->|"REFRESH"| incRef
    checkType -->|"REFRESH_BANK"| incRefb
    
    incRead --> checkRowHit
    incWrite --> checkRowHit
    
    checkRowHit -->|"Row hit"| incRowHit
```

Sources: [src/controller.cc:229-345]()

### Transaction Completion
When a memory transaction is completed:

1. The appropriate counter (reads_done or writes_done) is incremented
2. For reads, the latency is calculated and added to the latency histogram
3. For writes, the latency is calculated upon command issuance

Sources: [src/controller.cc:45-63](), [src/controller.cc:229-266]()

### Clock Tick
Each simulation cycle increments the cycle counter:

```c++
void Controller::ClockTick() {
    // ... [other operations]
    
    clk_++;
    cmd_queue_.ClockTick();
    simple_stats_.Increment("num_cycles");
    return;
}
```

Sources: [src/controller.cc:65-149]()

### Histogram Data Collection
Histograms track distributions of values like latencies. Values are added to histograms using:

```c++
void SimpleStats::AddValue(const std::string name, const int value) {
    auto& epoch_counts = epoch_histo_counts_[name];
    if (epoch_counts.count(value) <= 0) {
        epoch_counts[value] = 1;
    } else {
        epoch_counts[value] += 1;
    }
}
```

Sources: [src/simple_stats.cc:80-87]()

## Energy and Performance Metrics

DRAMsim3 calculates various energy and performance metrics:

### Energy Metrics
- Command-related energy: act_energy, read_energy, write_energy, ref_energy
- Background energy: act_stb_energy, pre_stb_energy, sref_energy
- Total energy consumption

Energy calculations are performed during epoch and final statistics updates. For example:

```c++
doubles_["act_energy"] = counters_["num_act_cmds"] * config_.act_energy_inc;
doubles_["read_energy"] = counters_["num_read_cmds"] * config_.read_energy_inc;
// ... [other energy calculations]
```

### Performance Metrics
- Average bandwidth
- Average read latency
- Average request interarrival latency

These metrics are calculated using counters and histograms. For example, bandwidth is calculated as:

```c++
uint64_t total_reqs = counters_["num_reads_done"] + counters_["num_writes_done"];
double total_time = counters_["num_cycles"] * config_.tCK;
double avg_bw = total_reqs * config_.request_size_bytes / total_time;
calculated_["average_bandwidth"] = avg_bw;
```

Sources: [src/simple_stats.cc:362-477]()

## Output and Reporting

DRAMsim3 provides two main types of statistics reporting:

### Epoch Statistics
Periodically reported statistics during simulation, called from the controller's `PrintEpochStats()` method:

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant JSONOutput
    participant TextOutput
    
    Controller->>SimpleStats: PrintEpochStats()
    SimpleStats->>SimpleStats: UpdateEpochStats()
    SimpleStats->>SimpleStats: UpdateCounters()
    SimpleStats->>SimpleStats: Calculate energy metrics
    SimpleStats->>SimpleStats: UpdateHistoBins()
    SimpleStats->>SimpleStats: Calculate performance metrics
    SimpleStats->>SimpleStats: UpdatePrints(true)
    
    alt output_level >= 1
        SimpleStats->>JSONOutput: Write epoch JSON
    end
    
    alt output_level >= 2
        SimpleStats->>TextOutput: Print text stats to console
    end
    
    SimpleStats->>SimpleStats: Reset epoch counters
```

Sources: [src/controller.cc:282-292](), [src/simple_stats.cc:107-120](), [src/simple_stats.cc:362-424]()

### Final Statistics
Comprehensive statistics reported at the end of simulation:

```mermaid
sequenceDiagram
    participant Controller
    participant SimpleStats
    participant JSONOutput
    participant TextOutput
    
    Controller->>SimpleStats: PrintFinalStats()
    SimpleStats->>SimpleStats: UpdateFinalStats()
    SimpleStats->>SimpleStats: UpdateCounters()
    SimpleStats->>SimpleStats: Calculate energy metrics
    SimpleStats->>SimpleStats: UpdateHistoBins()
    SimpleStats->>SimpleStats: Calculate performance metrics
    SimpleStats->>SimpleStats: UpdatePrints(false)
    
    alt output_level >= 0
        SimpleStats->>JSONOutput: Write JSON stats
    end
    
    alt output_level >= 1
        SimpleStats->>TextOutput: Write text stats to file
    end
```

Sources: [src/controller.cc:293-304](), [src/simple_stats.cc:123-144](), [src/simple_stats.cc:426-476]()

### Output Formats
DRAMsim3 statistics are output in two formats:

1. **JSON Format**: Structured data for easy parsing and analysis
2. **Text Format**: Human-readable statistics with descriptions

The output level is configurable in the DRAMsim3 configuration, allowing different levels of detail:
- Level 0: Only final JSON statistics
- Level 1: Final JSON and text statistics
- Level 2: Epoch and final statistics in both formats

Sources: [src/simple_stats.cc:107-144]()

## Integration with Controller

The statistics system is tightly integrated with the Controller component:

```mermaid
classDiagram
    class Controller {
        -uint64_t clk_
        -SimpleStats simple_stats_
        -ChannelState channel_state_
        -CommandQueue cmd_queue_
        
        +ClockTick()
        +AddTransaction(Transaction)
        +IssueCommand(Command)
        +PrintEpochStats()
        +PrintFinalStats()
        +ResetStats()
        -UpdateCommandStats(Command)
    }
    
    class SimpleStats {
        +Increment(string)
        +IncrementVec(string, int)
        +AddValue(string, int)
        +PrintEpochStats()
        +PrintFinalStats()
        +Reset()
    }
    
    Controller --> SimpleStats : uses
```

The Controller creates a SimpleStats instance during initialization and calls its methods to:
1. Increment counters when commands are issued
2. Add values to histograms for latency tracking
3. Print statistics at epoch boundaries and simulation end

Sources: [src/controller.h:14-83](), [src/controller.cc:8-29]()

## Resetting Statistics

The statistics system provides a reset capability through the `Reset()` method, which clears all counters, vectors, and histograms:

```c++
void SimpleStats::Reset() {
    // Reset all statistics containers to initial state
    // ...
}

void Controller::ResetStats() { 
    simple_stats_.Reset(); 
}
```

This feature is useful for multi-phase simulations where statistics need to be collected separately for different phases.

Sources: [src/simple_stats.cc:146-174](), [src/controller.h:37]()

---

