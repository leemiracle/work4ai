<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 7 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [common/core/memory_subsystem/cache/cache_block_info.cc](common/core/memory_subsystem/cache/cache_block_info.cc)
- [common/core/memory_subsystem/cache/cache_block_info.h](common/core/memory_subsystem/cache/cache_block_info.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc)
- [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h](common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h)
- [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc](common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc)
- [common/core/syscall_model.cc](common/core/syscall_model.cc)
- [common/core/syscall_model.h](common/core/syscall_model.h)
- [common/performance_model/fastforward_performance_model.cc](common/performance_model/fastforward_performance_model.cc)
- [common/performance_model/fastforward_performance_model.h](common/performance_model/fastforward_performance_model.h)
- [common/performance_model/performance_model.cc](common/performance_model/performance_model.cc)
- [common/performance_model/performance_model.h](common/performance_model/performance_model.h)
- [common/scheduler/scheduler.cc](common/scheduler/scheduler.cc)
- [common/scheduler/scheduler.h](common/scheduler/scheduler.h)
- [common/scheduler/scheduler_pinned.cc](common/scheduler/scheduler_pinned.cc)
- [common/scheduler/scheduler_pinned.h](common/scheduler/scheduler_pinned.h)
- [common/scheduler/scheduler_pinned_base.cc](common/scheduler/scheduler_pinned_base.cc)
- [common/scheduler/scheduler_pinned_base.h](common/scheduler/scheduler_pinned_base.h)
- [common/scheduler/scheduler_roaming.cc](common/scheduler/scheduler_roaming.cc)
- [common/scheduler/scheduler_roaming.h](common/scheduler/scheduler_roaming.h)
- [common/scheduler/scheduler_sequential.cc](common/scheduler/scheduler_sequential.cc)
- [common/scheduler/scheduler_sequential.h](common/scheduler/scheduler_sequential.h)
- [common/scheduler/scheduler_static.cc](common/scheduler/scheduler_static.cc)
- [common/scheduler/scheduler_static.h](common/scheduler/scheduler_static.h)
- [common/system/thread_manager.cc](common/system/thread_manager.cc)
- [common/system/thread_manager.h](common/system/thread_manager.h)
- [config/base.cfg](config/base.cfg)
- [config/cacheonly.cfg](config/cacheonly.cfg)
- [include/sim_api.h](include/sim_api.h)
- [pin/lite/routine_replace.cc](pin/lite/routine_replace.cc)
- [pin/lite/routine_replace.h](pin/lite/routine_replace.h)
- [pin/local_storage.h](pin/local_storage.h)
- [pin/pin_sim.cc](pin/pin_sim.cc)
- [record-trace](record-trace)
- [run-sniper](run-sniper)
- [sift/recorder/cond.cc](sift/recorder/cond.cc)
- [sift/recorder/cond.h](sift/recorder/cond.h)
- [sift/recorder/emulation.cc](sift/recorder/emulation.cc)
- [sift/recorder/intrabarrier_analysis.h](sift/recorder/intrabarrier_analysis.h)
- [sift/recorder/sift_recorder.cc](sift/recorder/sift_recorder.cc)
- [sift/sift_format.h](sift/sift_format.h)
- [sift/sift_reader.cc](sift/sift_reader.cc)
- [sift/sift_reader.h](sift/sift_reader.h)
- [sift/sift_writer.cc](sift/sift_writer.cc)
- [sift/sift_writer.h](sift/sift_writer.h)
- [test/dvfs/dvfs.c](test/dvfs/dvfs.c)
- [test/fft/fft.c](test/fft/fft.c)
- [tools/buildstack.py](tools/buildstack.py)
- [tools/cpistack.py](tools/cpistack.py)
- [tools/cpistack_items.py](tools/cpistack_items.py)
- [tools/cpistack_results.py](tools/cpistack_results.py)
- [tools/dumpstats.py](tools/dumpstats.py)
- [tools/gen_topology.py](tools/gen_topology.py)
- [tools/gnuplot.py](tools/gnuplot.py)
- [tools/mcpat.py](tools/mcpat.py)
- [tools/sniper_config.py](tools/sniper_config.py)
- [tools/sniper_lib.py](tools/sniper_lib.py)
- [tools/sniper_stats.py](tools/sniper_stats.py)
- [tools/sniper_stats_compat.py](tools/sniper_stats_compat.py)
- [tools/sniper_stats_db.py](tools/sniper_stats_db.py)
- [tools/sniper_stats_jobid.py](tools/sniper_stats_jobid.py)
- [tools/sniper_stats_sqlite.py](tools/sniper_stats_sqlite.py)

</details>



This glossary defines technical terms, architectural concepts, and jargon used throughout the Sniper simulator codebase. It serves as a reference for engineers to map high-level simulation concepts to specific code entities.

## Simulation Modes and Lifecycle

### ROI (Region of Interest)
The portion of the application execution that is actually simulated in detail. ROI is typically marked in the application source code using the `SimRoiBegin()` and `SimRoiEnd()` hooks.
*   **Logic:** Managed via `in_roi` flags and magic instruction handlers.
*   **Configuration:** `[general] magic = true` in `base.cfg`.
*   **Code Pointers:**
    *   `SimRoiBegin`/`End` definitions: [include/sim_api.h:1-53]()
    *   SIFT Recorder ROI handling: [sift/recorder/sift_recorder.cc:224-237]()
    *   Configuration keys: [config/base.cfg:14-15]()

### Instrumentation Modes
Sniper supports three primary modes of execution that trade off speed for accuracy:
1.  **DETAILED**: Full performance simulation including timing models for cores and memory.
2.  **CACHE_ONLY**: Only simulates the cache hierarchy to maintain state, but does not model core timing.
3.  **FAST_FORWARD**: Skips detailed simulation, often using a simple functional model or `oneipc` to advance time quickly.

*   **Code Pointers:**
    *   Mode definitions: [pin/pin_sim.cc:206-210]()
    *   Mode switching logic: [pin/pin_sim.cc:183-186]()
    *   Default settings: [config/base.cfg:16-18]()

---

## Trace and Frontend Infrastructure

### SIFT (Sniper Instruction Flow Trace)
The custom, compressed trace format used by Sniper to pass instructions from the frontend (e.g., Pin) to the backend simulator.
*   **Writer:** The `Sift::Writer` class handles the creation of `.sift` files or pipes.
*   **Reader:** The `Sift::Reader` class parses these records in the backend.
*   **Code Pointers:**
    *   Writer Implementation: [sift/sift_writer.cc:42-104]()
    *   Record Types: [sift/sift_format.h]()
    *   Recorder Entry Point: [sift/recorder/sift_recorder.cc:183-210]()

### Frontend
The component responsible for instrumenting the target application and generating instruction streams. Sniper primarily uses a Intel Pin-based frontend.
*   **Code Pointers:**
    *   Pin Frontend Entry: [pin/pin_sim.cc:1-40]()
    *   Trace Recording Script: [record-trace:1-60]()

---

## Core and Performance Modeling

### CPI Stack (Cycles Per Instruction)
A breakdown of where cycles are spent during execution (e.g., base execution, cache misses, branch mispredictions).
*   **Calculation:** Handled by the `cpistack.py` tool.
*   **Code Pointers:**
    *   Computation Logic: [tools/cpistack.py:15-32]()
    *   Result Formatting: [tools/cpistack.py:35-50]()

### Interval Model
A high-level core performance model that uses "intervals" between miss events (like branch mispredictions or long-latency cache misses) to estimate timing without full cycle-accurate ROB simulation.
*   **Configuration:** `[perf_model/core] type = interval`.
*   **Code Pointers:**
    *   Configuration Key: [config/base.cfg:62-65]()

---

## Memory Subsystem

### Cache Controller (`CacheCntlr`)
The primary entity managing cache state transitions, coherence (MSI/MESI), and miss handling.
*   **Master/Slave:** A `CacheMasterCntlr` manages the physical cache structures, while `CacheCntlr` instances interface with specific cores or levels.
*   **Code Pointers:**
    *   Class Definition: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:201-215]()
    *   Implementation: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:123-156]()

### MSHR (Miss Status Holding Register)
Tracks outstanding cache misses to allow multiple concurrent memory requests.
*   **Code Pointers:**
    *   Entry Definition: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:144-147]()
    *   Creation Logic: [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:67-71]()

---

## System and Power Analysis

### McPAT Integration
Integration with the "Multicore Power, Area, and Timing" (McPAT) tool for estimating energy consumption.
*   **Process:** Sniper exports an XML file representing the hardware configuration and activity stats, which is then processed by the McPAT binary.
*   **Code Pointers:**
    *   Main Processing Loop: [tools/mcpat.py:127-145]()
    *   DRAM Power Modeling: [tools/mcpat.py:43-67]()

### Thread Manager
The component responsible for mapping application threads to simulated cores and handling synchronization primitives.
*   **Code Pointers:**
    *   Thread Management Logic: [common/system/thread_manager.cc]()

---

## System Architecture Diagram: Code Mapping

The following diagram bridges the conceptual "Natural Language" space to the actual "Code Entity" space.

### Data Flow: Application to Stats
Title: Instruction and Data Flow
```mermaid
graph TD
    subgraph "Frontend Space (Pin/SIFT)"
        A["Application Code"] -- "Instrumented by" --> B["pin_sim.cc"]
        B -- "Record Instruction" --> C["Sift::Writer"]
        C -- ".sift pipe/file" --> D["Sift::Reader"]
    end

    subgraph "Backend Space (Simulator)"
        D -- "Instruction" --> E["PerformanceModel"]
        E -- "Memory Access" --> F["CacheCntlr"]
        F -- "Miss/Fill" --> G["MemoryManager"]
        G -- "Access" --> H["DramCntlr"]
    end

    subgraph "Analysis Space"
        E -- "Update" --> I["SniperStats"]
        F -- "Update" --> I
        I -- "sim.stats" --> J["cpistack.py"]
        I -- "sim.stats" --> K["mcpat.py"]
    end
```
**Sources:** [pin/pin_sim.cc:140-155](), [sift/sift_writer.cc:182-190](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.cc:123-156](), [tools/cpistack.py:15-22]()

### Class Hierarchy: Memory Subsystem
Title: Memory Subsystem Code Entities
```mermaid
classDiagram
    class MemoryManager {
        <<ParametricDramDirectoryMSI>>
        -m_all_cache_cntlrs
        -m_itlb
        -m_dtlb
    }
    class CacheCntlr {
        -m_master: CacheMasterCntlr
        -m_next_cache_cntlr
        +access()
    }
    class CacheMasterCntlr {
        -m_cache: Cache
        -m_prefetcher: Prefetcher
        -m_setlocks: vector~SetLock~
    }
    class Cache {
        -m_cache_block_info_array
    }

    MemoryManager "1" *-- "many" CacheCntlr
    CacheCntlr "1" o-- "1" CacheMasterCntlr
    CacheMasterCntlr "1" *-- "1" Cache
    CacheMasterCntlr "1" *-- "1" Prefetcher
```
**Sources:** [common/core/memory_subsystem/parametric_dram_directory_msi/memory_manager.cc:33-46](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:149-175](), [common/core/memory_subsystem/parametric_dram_directory_msi/cache_cntlr.h:201-215]()