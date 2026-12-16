<!-- source: DeepWiki mcp.deepwiki.com · repo gem5/gem5 · page 11 Statistics and Debugging · fetched 2026-11-19 -->

# Statistics and Debugging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/base/debug.cc](src/base/debug.cc)
- [src/base/debug.hh](src/base/debug.hh)
- [src/base/debug.test.cc](src/base/debug.test.cc)
- [src/base/match.cc](src/base/match.cc)
- [src/base/match.hh](src/base/match.hh)
- [src/base/match.test.cc](src/base/match.test.cc)
- [src/base/statistics.cc](src/base/statistics.cc)
- [src/base/statistics.hh](src/base/statistics.hh)
- [src/base/stats/SConscript](src/base/stats/SConscript)
- [src/base/stats/group.test.cc](src/base/stats/group.test.cc)
- [src/base/stats/hdf5.cc](src/base/stats/hdf5.cc)
- [src/base/stats/hdf5.hh](src/base/stats/hdf5.hh)
- [src/base/stats/info.cc](src/base/stats/info.cc)
- [src/base/stats/info.hh](src/base/stats/info.hh)
- [src/base/stats/info.test.cc](src/base/stats/info.test.cc)
- [src/base/stats/output.hh](src/base/stats/output.hh)
- [src/base/stats/storage.cc](src/base/stats/storage.cc)
- [src/base/stats/storage.hh](src/base/stats/storage.hh)
- [src/base/stats/storage.test.cc](src/base/stats/storage.test.cc)
- [src/base/stats/text.cc](src/base/stats/text.cc)
- [src/base/stats/text.hh](src/base/stats/text.hh)
- [src/base/stats/types.hh](src/base/stats/types.hh)
- [src/base/trace.cc](src/base/trace.cc)
- [src/base/trace.hh](src/base/trace.hh)
- [src/base/trace.test.cc](src/base/trace.test.cc)
- [src/cpu/pc_event.cc](src/cpu/pc_event.cc)
- [src/cpu/pc_event.hh](src/cpu/pc_event.hh)
- [src/python/m5/debug.py](src/python/m5/debug.py)
- [src/python/m5/stats/__init__.py](src/python/m5/stats/__init__.py)
- [src/python/pybind11/debug.cc](src/python/pybind11/debug.cc)
- [src/sim/debug.cc](src/sim/debug.cc)
- [src/sim/debug.hh](src/sim/debug.hh)
- [src/systemc/dt/int/SConscript](src/systemc/dt/int/SConscript)
- [tests/gem5/stats/test_hdf5.py](tests/gem5/stats/test_hdf5.py)
- [tests/gem5/verifier.py](tests/gem5/verifier.py)

</details>



## Purpose and Scope

This document describes gem5's comprehensive facilities for collecting performance statistics, debugging simulation behavior, and analyzing execution traces. It covers the statistics collection framework, debug output system, and execution tracing mechanisms that enable users to monitor, debug, and analyze simulated systems.

For detailed information on specific subsystems, see the following child pages:
- [Statistics Framework](#11.1) — Explains the stat types (Scalar, Vector, Distribution), stat groups, and output formats (text, HDF5, JSON).
- [Debug Flags and Tracing](#11.2) — Documents the debug flag system, `DPRINTF` infrastructure, and instruction tracing mechanisms.

---

## Statistics Collection Framework

gem5 provides a hierarchical statistics collection system that aggregates performance metrics across all simulation components. Statistics are organized into `Group` objects [src/base/stats/group.hh:54-55]() and can be output in various formats.

### Statistics Architecture

```mermaid
graph TB
    subgraph "Statistics Framework"
        Group["statistics::Group<br/>(src/base/stats/group.hh)"]
        Info["statistics::Info<br/>(src/base/stats/info.hh)"]
        
        Group --> ScalarInfo["statistics::ScalarInfo<br/>(Scalar counters)<br/>(src/base/stats/info.hh)"]
        Group --> Formula["statistics::Formula<br/>(Derived stats)<br/>(src/base/statistics.cc)"]
        Group --> VectorInfo["statistics::VectorInfo<br/>(Array of stats)<br/>(src/base/stats/info.hh)"]
        Group --> DistInfo["statistics::DistInfo<br/>(Histograms)<br/>(src/base/stats/info.hh)"]
    end
    
    subgraph "Output Interface"
        Output["statistics::Output<br/>(src/base/stats/output.hh)"]
        Text["statistics::Text<br/>(src/base/stats/text.hh)"]
        HDF5["statistics::HDF5<br/>(src/base/stats/hdf5.hh)"]
        JsonOutputVistor["m5.stats.JsonOutputVistor<br/>(src/python/m5/stats/gem5stats.py)"]
        
        Output --> Text
        Output --> HDF5
        Output --> JsonOutputVistor
    end

    subgraph "Control Flow"
        pythonDump["_m5.stats.pythonDump()<br/>(src/python/m5/stats/__init__.py)"]
        pythonReset["_m5.stats.pythonReset()<br/>(src/python/m5/stats/__init__.py)"]
    end
```

**Diagram: Statistics Framework and Code Entities**

Sources: [src/base/statistics.hh:97-180](), [src/base/stats/info.hh:79-181](), [src/base/statistics.cc:144-147](), [src/base/stats/text.hh](), [src/base/stats/hdf5.hh](), [src/python/m5/stats/gem5stats.py:56](), [src/python/m5/stats/__init__.py:49-50]()

### Core Statistic Types
The system supports several data representations defined in `src/base/stats/info.hh`:
- **Scalar**: Single value counters (e.g., `numCycles`) [src/base/stats/info.hh:175-181]().
- **Vector**: 1-dimensional arrays (e.g., per-thread stats) [src/base/stats/info.hh:183-198]().
- **Formula**: Stats derived from other stats using mathematical operators [src/base/statistics.cc:144-147]().
- **Distribution**: Histogram data for capturing value spreads (e.g., latency) [src/base/stats/info.hh:200-205]().

For details on implementing these types, see [Statistics Framework](#11.1).

---

## Debug Output System

gem5's debug system provides fine-grained control over diagnostic output through debug flags, enabling selective tracing of specific subsystems.

### Debug Flag Architecture

```mermaid
graph TB
    subgraph "Debug System Components"
        Flag["debug::Flag<br/>(src/base/debug.hh)"]
        SimpleFlag["debug::SimpleFlag<br/>(Individual flag)<br/>(src/base/debug.hh)"]
        CompoundFlag["debug::CompoundFlag<br/>(Group of flags)<br/>(src/base/debug.hh)"]
        AllFlagsFlag["debug::AllFlagsFlag<br/>(Special compound flag)<br/>(src/base/debug.hh)"]
        
        Flag <|-- SimpleFlag
        Flag <|-- CompoundFlag
        CompoundFlag <|-- AllFlagsFlag
    end
    
    subgraph "Tracing Mechanism"
        Logger["trace::Logger<br/>(src/base/trace.hh)"]
        OstreamLogger["trace::OstreamLogger<br/>(src/base/trace.hh)"]
        DPRINTF["DPRINTF Macro<br/>(src/base/trace.hh)"]
        
        DPRINTF --> Logger
        Logger <|-- OstreamLogger
    end
    
    subgraph "Global Control"
        setDebugFlag["gem5::setDebugFlag()<br/>(src/base/debug.cc)"]
        clearDebugFlag["gem5::clearDebugFlag()<br/>(src/base/debug.cc)"]
        dumpDebugFlags["gem5::dumpDebugFlags()<br/>(src/base/debug.cc)"]
        globalEnable["debug::Flag::globalEnable()<br/>(src/base/debug.cc)"]
        globalDisable["debug::Flag::globalDisable()<br/>(src/base/debug.cc)"]
    end

    SimpleFlag -.->|"checks"| DPRINTF
    setDebugFlag --> changeFlag["debug::changeFlag()<br/>(src/base/debug.cc)"]
    clearDebugFlag --> changeFlag
    changeFlag --> findFlag["debug::findFlag()<br/>(src/base/debug.cc)"]
    findFlag --> allFlags["debug::allFlags()<br/>(src/base/debug.cc)"]
    AllFlagsFlag --> allFlags
```

**Diagram: Debug System Code Relationships**

Sources: [src/base/debug.hh:61-148](), [src/base/trace.hh:59-149](), [src/base/debug.cc:117-122](), [src/base/debug.cc:193-215](), [src/base/debug.cc:88-89](), [src/base/debug.cc:91-92](), [src/base/debug.cc:90-96](), [src/base/debug.cc:74-85]()

### Debugging Capabilities
- **Debug Flags**: Selective enabling of output via `setDebugFlag` [src/base/debug.cc:193-196]().
- **DPRINTF Tracing**: Conditional printing using macros like `DPRINTF`, `DPRINTFR` (raw), and `DDUMP` (hex dump) [src/base/trace.hh:203-242]().
- **GDB Integration**: The `debug::breakpoint()` function triggers a `SIGTRAP` to facilitate debugger attachment [src/base/debug.cc:64-71]().
- **PC Events**: Mechanisms to trigger actions (like breaking or panicking) when the simulated CPU reaches a specific program counter [src/cpu/pc_event.cc:117-144]().

For details on using these tools, see [Debug Flags and Tracing](#11.2).

---

## Performance Analysis Tools

### Statistics Output Formats
gem5 supports multiple output backends:
- **Text**: Standard human-readable output generated by `statistics::Text` [src/base/stats/text.cc:75-88]().
- **HDF5**: Efficient binary format for large time-series data, implemented by `statistics::HDF5` [src/base/stats/hdf5.cc](). The Python interface `_hdf5Factory` in `src/python/m5/stats/__init__.py` handles its initialization [src/python/m5/stats/__init__.py:157-160]().
- **JSON**: Machine-readable format integrated through the Python `JsonOutputVistor` [src/python/m5/stats/gem5stats.py:61-78]().

### Python Statistics Interface (pystats)
gem5 provides a Python-level interface to its statistics, allowing for programmatic analysis of simulation results. The `get_simstat` function in `src/python/m5/stats/gem5stats.py` translates C++ `Info` objects into Python `Statistic` objects [src/python/m5/stats/gem5stats.py:99-132]().

| Feature | Description | Source |
| :--- | :--- | :--- |
| **Periodic Dumps** | Schedule stat dumps at fixed intervals using `_m5.stats.periodicStatDump` [src/python/m5/stats/__init__.py:52](). | [src/python/m5/stats/__init__.py:52]() |
| **Stat Groups** | Hierarchical organization of stats via `statistics::Group` [src/base/stats/group.hh:54](). | [src/base/stats/group.hh:54]() |
| **Units** | Standardized physical units (Cycles, Seconds, etc.) defined in `src/base/stats/units.hh` and used by `statistics::Info` [src/base/stats/info.hh:87](). | [src/base/stats/info.hh:87]() |

Sources: [src/base/stats/text.cc:130-147](), [src/python/m5/stats/gem5stats.py:99-132](), [src/python/m5/stats/__init__.py:137-187](), [src/base/stats/hdf5.cc](), [src/python/m5/stats/__init__.py:52]()

---

