<!-- source: DeepWiki mcp.deepwiki.com · repo s5z/zsim · page 7 Statistics Collection · fetched 2026-11-22 -->

# Statistics Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/detailed_mem.cpp](src/detailed_mem.cpp)
- [src/hdf5_stats.cpp](src/hdf5_stats.cpp)
- [src/proc_stats.cpp](src/proc_stats.cpp)
- [src/proc_stats.h](src/proc_stats.h)
- [src/scheduler.h](src/scheduler.h)
- [src/stats_filter.cpp](src/stats_filter.cpp)

</details>



This document describes the statistics collection system in zsim, which is responsible for gathering, aggregating, and exporting simulation metrics. The zsim statistics system provides infrastructure for collecting both hardware and software metrics during simulation, with support for hierarchical organization, flexible data types, and efficient export to HDF5 files.

Sources: [src/hdf5_stats.cpp](), [src/proc_stats.cpp](), [src/stats_filter.cpp]()

## System Architecture

The statistics collection system in zsim consists of several interconnected components that work together to gather metrics throughout the simulation and export them in a structured format.

### Statistics System Components

```mermaid
graph TD
    subgraph "Statistics Management"
        StatsSys["Statistics System"]
        StatsSys -->|Provides Base Classes| StatsHierarchy["Stats Class Hierarchy"]
        StatsSys -->|Manages| StatsExport["Stats Export"]
        StatsSys -->|Provides| StatUpdating["Stats Updating"]
    end

    subgraph "Stats Class Hierarchy"
        StatsHierarchy -->|Base| Stat["Stat"]
        Stat -->|Type| ScalarStat["ScalarStat"]
        Stat -->|Type| VectorStat["VectorStat"]
        Stat -->|Type| AggregateStat["AggregateStat"]
        ScalarStat -->|Implementation| Counter["Counter"]
        VectorStat -->|Implementation| VectorCounter["VectorCounter"]
    end

    subgraph "Process Statistics"
        ProcStats["ProcStats"]
        ProcStats -->|Uses| ProcessCounter["ProcessCounter"]
        ProcStats -->|Uses| ProcessVectorCounter["ProcessVectorCounter"]
        ProcStats -->|Tracks| PerProcMetrics["Per-Process Metrics"]
        ProcStats -->|Integrates with| Scheduler["Scheduler"]
    end

    subgraph "Stats Export"
        StatsExport -->|Backend| HDF5Backend["HDF5Backend"]
        HDF5Backend -->|Implements| HDF5BackendImpl["HDF5BackendImpl"]
        HDF5BackendImpl -->|Writes To| HDF5File["HDF5 File"]
        StatsExport -->|Utility| StatsFilter["StatsFilter"]
    end

    StatsSys -->|Creates| ProcStats
    ProcStats -.->|Reads| Stat
    StatsHierarchy -.->|Used By| StatsExport
```

Sources: [src/hdf5_stats.cpp:40-50](), [src/proc_stats.cpp:32-56](), [src/stats_filter.cpp:35-64]()

## Statistics Class Hierarchy

The zsim statistics system uses a hierarchical organization based on a few core class types:

```mermaid
classDiagram
    class Stat {
        +const char* name()
        +const char* desc()
        +virtual ~Stat()
    }
    
    class ScalarStat {
        +uint64_t get()
    }
    
    class VectorStat {
        +uint64_t size()
        +uint64_t count(uint32_t idx)
        +bool hasCounterNames()
    }
    
    class AggregateStat {
        +bool isRegular()
        +uint32_t size()
        +Stat* get(uint32_t idx)
        +void append(Stat* s)
    }
    
    class Counter {
        +void inc(uint64_t delta)
    }
    
    class VectorCounter {
        +void inc(uint32_t idx, uint64_t delta)
    }
    
    Stat <|-- ScalarStat
    Stat <|-- VectorStat
    Stat <|-- AggregateStat
    ScalarStat <|-- Counter
    VectorStat <|-- VectorCounter
```

- **Stat**: Base class for all statistics
- **ScalarStat**: Represents a single 64-bit counter
- **VectorStat**: Represents an array of 64-bit counters
- **AggregateStat**: Contains multiple child statistics (either regular or irregular)
- **Counter**: Mutable implementation of ScalarStat that can be incremented
- **VectorCounter**: Mutable implementation of VectorStat that can be incremented per index

Statistics are organized into a tree structure using `AggregateStat` objects as nodes and `ScalarStat` or `VectorStat` objects as leaves.

Sources: [src/proc_stats.cpp:58-70](), [src/proc_stats.cpp:72-87]()

## HDF5 Backend

Statistics are exported to HDF5 files using the HDF5 backend, which provides efficient storage and retrieval of structured data.

```mermaid
sequenceDiagram
    participant Simulator as "Simulation Code"
    participant Backend as "HDF5Backend"
    participant Impl as "HDF5BackendImpl"
    participant HDF5 as "HDF5 File"
    
    Simulator->>Backend: dump(buffered)
    Backend->>Impl: dump(buffered)
    Impl->>Impl: dumpWalk(rootStat)
    Note over Impl: Traverse statistics tree<br>copying values to buffer
    
    alt buffer full or !buffered
        Impl->>HDF5: H5Fopen(filename)
        Impl->>HDF5: H5TBappend_records()
        Impl->>HDF5: H5Fclose()
        Impl->>Impl: Reset buffer
    end
```

Key features of the HDF5 backend:
- Creates a large table in the HDF5 file with a row for each statistics dump
- Handles complex data types through the HDF5 type system
- Supports buffered writes to reduce I/O overhead
- Closes and reopens the file on each dump to allow reading mid-simulation
- Supports skipping vectors and summarizing regular aggregates for more compact output

Sources: [src/hdf5_stats.cpp:38-249](), [src/hdf5_stats.cpp:251-258]()

### Key Implementation Details

The HDF5 backend uses a recursive traversal of the statistics tree to collect values:

1. **Type Mapping**: Maps zsim statistic types to HDF5 types
2. **Data Collection**: Recursively traverses the tree, collecting values into a buffer
3. **Buffered Writing**: Can buffer multiple records before writing to the file
4. **Optimization**: Deduplicates HDF5 types to reduce memory usage

Sources: [src/hdf5_stats.cpp:60-93](), [src/hdf5_stats.cpp:126-169](), [src/hdf5_stats.cpp:226-248]()

## Process Statistics

The process statistics system (`ProcStats`) provides per-process aggregation of core-level statistics.

```mermaid
graph TD
    subgraph "Core-Process Mapping"
        CoreStats["Core Statistics"]
        ProcStats["Process Statistics"]
        Scheduler["Scheduler"]
        
        CoreStats -->|"Aggregated by Process"| ProcStats
        Scheduler -->|"Provides core-to-process mapping"| ProcStats
    end
    
    subgraph "Update Mechanism"
        ProcCounter["ProcessCounter"]
        ProcVCounter["ProcessVectorCounter"]
        UpdateMethod["update() method"]
        
        ProcCounter -->|"Calls on access"| UpdateMethod
        ProcVCounter -->|"Calls on access"| UpdateMethod
        UpdateMethod -->|"Copies values"| StatsBuffer["Statistics Buffer"]
    end
    
    ProcStats -->|"Uses"| ProcCounter
    ProcStats -->|"Uses"| ProcVCounter
```

The `ProcStats` class:
- Creates a mirror hierarchy of the core statistics for each process
- Uses custom counter classes that trigger updates when accessed
- Updates statistics on-demand to minimize overhead
- Tracks which cores are executing which processes using scheduler information
- Maintains buffers to efficiently compute differences between updates

Sources: [src/proc_stats.cpp:132-169](), [src/proc_stats.cpp:171-202](), [src/proc_stats.h:32-57]()

### Update Mechanism

The process statistics update mechanism is lazy and efficient:

1. When a process statistic is accessed, it triggers an update via `ProcessCounter` or `ProcessVectorCounter`
2. The update method dumps the current core statistics into a buffer
3. It calculates the difference between the current values and the previously saved values
4. The differences are then added to the corresponding process statistics

This approach ensures that:
- Statistics are only updated when needed
- Overhead is minimized
- Process statistics remain accurate even as processes move between cores

Sources: [src/proc_stats.cpp:32-56](), [src/proc_stats.cpp:171-202]()

## Statistics Filtering

The statistics system includes filtering capabilities to select a subset of statistics for export based on regular expressions.

```mermaid
graph TD
    subgraph "Filtering Process"
        RootStat["Root AggregateStat"]
        RegexFilter["Regex Filter"]
        FilterFunction["FilterStats()"]
        FilteredStat["Filtered AggregateStat"]
        
        RootStat -->|"Input"| FilterFunction
        RegexFilter -->|"Pattern"| FilterFunction
        FilterFunction -->|"Output"| FilteredStat
    end
    
    subgraph "Recursive Filtering"
        FilterStatsLevel["FilterStatsLevel()"]
        MatchCheck["Check regex match"]
        ChildFiltering["Filter children"]
        
        FilterFunction -->|"Calls"| FilterStatsLevel
        FilterStatsLevel -->|"For each stat"| MatchCheck
        MatchCheck -->|"For aggregates"| ChildFiltering
        ChildFiltering -->|"Recursive call"| FilterStatsLevel
    end
```

Key aspects of statistics filtering:
- Operates recursively on the statistics hierarchy
- Creates a new tree containing only statistics that match the filter
- Preserves the hierarchical structure of matched statistics
- Uses C++ standard regex for pattern matching

Sources: [src/stats_filter.cpp:35-64]()

## Adding New Statistics

To add new statistics to components in zsim:

1. **Define statistics**: Create `Counter`, `VectorCounter`, or `AggregateStat` objects in your class
2. **Initialize statistics**: In an `initStats` method, initialize the statistics with names and descriptions
3. **Update statistics**: Increment counters as events occur during simulation
4. **Append to parent**: Append your statistics to a parent aggregate statistic

Example pattern from various components:

```
// In class definition
Counter statName;

// In initStats method
statName.init("shortName", "Longer description");
parentStat->append(&statName);

// During simulation
statName.inc();  // Increment by 1
```

Sources: [src/detailed_mem.cpp:1138-1165]()

## Accessing Statistics in Configuration

zsim's statistics system is designed to be configurable through the simulation configuration file. Key configuration options include:

- **Dump frequency**: How often statistics are written to the HDF5 file
- **Output file**: Path where the HDF5 file will be written
- **Filter patterns**: Regular expressions to select which statistics to export
- **Buffering settings**: Controls for buffer size and flushing behavior

The statistics export typically happens at regular intervals during simulation and at the end of simulation.

## Integration with Other Systems

The statistics system is integrated with other zsim subsystems:

- **Scheduler**: Provides core-to-process mapping information for process statistics
- **Cores and Caches**: Report performance metrics through counters
- **Memory Controller**: Reports detailed memory access statistics
- **Process Tree**: Provides process information for per-process statistics

This integration ensures comprehensive and accurate statistics collection across the simulator.

Sources: [src/scheduler.h:198-213](), [src/detailed_mem.cpp:1138-1165]()

---

