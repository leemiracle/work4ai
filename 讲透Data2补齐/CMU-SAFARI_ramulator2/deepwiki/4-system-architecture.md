<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 4 System Architecture · fetched 2026-11-22 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [python/ramulator/__init__.py](python/ramulator/__init__.py)
- [python/ramulator/memory_system/__init__.py](python/ramulator/memory_system/__init__.py)

</details>



## Purpose and Scope

This page provides a comprehensive overview of Ramulator 2.1's system architecture, describing how major subsystems interconnect and collaborate to perform cycle-accurate DRAM simulation. The architecture follows a modular design where components interact through well-defined interfaces. 

A key feature of version 2.1 is the **Python-first configuration and orchestration layer**, which uses a `Simulation` class to bridge the Python DSL with the high-performance C++ simulation engine. The system remains organized into a frontend/memory_system split, instantiated dynamically via a self-registering factory pattern.

For detailed explanations of specific subsystems, see [Frontend Interface](#4.1), [Memory System Interface](#4.2), and [Request & Buffer System](#4.3).

**Sources:** [python/ramulator/__init__.py:28-65](), [src/memory_system/memory_system.h:14-15](), [src/dram_controller/controller.h:20-21]()

---

## Layered Architecture

Ramulator 2.1 is organized into four distinct architectural layers. The Python DSL acts as the primary user interface, while the C++ core handles the performance-critical simulation logic.

### Bridging Python and C++ Space

The following diagram illustrates how Python-side component definitions map to the underlying C++ implementation entities.

```mermaid
graph TB
    subgraph PY["Python DSL Space"]
        PYSIM["Simulation Class<br/>(python/ramulator/__init__.py)"]
        PYFE["Frontend Components<br/>(ramulator.frontend.*)"]
        PYMS["Memory System Components<br/>(ramulator.memory_system.*)"]
        PYDRAM["DRAM Standards<br/>(ramulator.dram.*)"]
    end
    
    subgraph CPP["C++ Engine Space"]
        CSIM["Simulation Class<br/>(src/simulation/simulation.h)"]
        CFE["IFrontEnd Interface<br/>(src/frontend/frontend.h)"]
        CMS["IMemorySystem Interface<br/>(src/memory_system/memory_system.h)"]
        CCTRL["IDRAMController Interface<br/>(src/dram_controller/controller.h)"]
        CDRAM["IDRAM Interface<br/>(src/dram/dram.h)"]
    end
    
    PYSIM -- "instantiates" --> CSIM
    PYFE -- "to_config() -> Factory" --> CFE
    PYMS -- "to_config() -> Factory" --> CMS
    PYDRAM -- "codegen.py" --> CDRAM
    
    CSIM --> CFE
    CSIM --> CMS
    CMS --> CCTRL
    CCTRL --> CDRAM
```

**Sources:** [python/ramulator/__init__.py:28-44](), [python/ramulator/components.py:1-50](), [src/base/factory.h:1-20]()

### Functional Layering

| Layer | Components | Responsibilities |
|-------|-----------|------------------|
| **Orchestration** | `Simulation`, `Config` | Coordinates initialization, execution loop, and statistics collection. |
| **Frontend** | `IFrontEnd`, `ITranslation` | Generates memory `Request` objects from traces or external simulators (gem5). |
| **Memory System** | `IMemorySystem`, `IAddrMapper` | Routes requests to controllers and manages clock domain crossings. |
| **Controller** | `IDRAMController`, `IScheduler`, `IRefreshManager` | Implements DRAM protocol logic, command scheduling, and timing enforcement. |

**Sources:** [python/ramulator/__init__.py:28-65](), [src/frontend/frontend.h:14-40](), [src/memory_system/memory_system.h:14-30]()

---

## Top-Level Component Interfaces

The simulation is driven by the interaction between the `IFrontEnd` and the `IMemorySystem`.

### IFrontEnd Interface
The `IFrontEnd` abstracts the source of memory requests. It handles trace reading, instruction counting, and virtual-to-physical address translation. 
For details, see [Frontend Interface](#4.1).

**Sources:** [src/frontend/frontend.h:14-40]()

### IMemorySystem Interface
The `IMemorySystem` serves as the entry point for the DRAM subsystem. Its primary role is to receive requests via `send()` and advance the state of all underlying controllers via `tick()`.

```mermaid
graph LR
    subgraph IMS["IMemorySystem Interface [memory_system.h]"]
        SEND["send(Request)<br/>Entry for memory requests"]
        TICKMS["tick()<br/>Advances controllers"]
        CONNFE["connect_frontend(IFrontEnd*)<br/>Links completion callbacks"]
    end
    
    subgraph IMPL["GenericDRAM Implementation"]
        MAP["Channel Mapper<br/>(Interleaving)"]
        CTRLS["IDRAMController List<br/>(Channels)"]
    end
    
    IMS --> IMPL
    SEND --> MAP
    MAP --> CTRLS
```

For details, see [Memory System Interface](#4.2).

**Sources:** [src/memory_system/memory_system.h:14-73](), [python/ramulator/memory_system/generic_dram.py:1-10]()

---

## Simulation Lifecycle

The `Simulation` class manages the transition from configuration to execution.

1.  **Configuration (Python):** User defines a component tree (Frontend, MemorySystem, Controllers).
2.  **Instantiation (C++):** The `Simulation` constructor takes the configuration, and the `Factory` creates the corresponding C++ objects.
3.  **Connection:** The Frontend and MemorySystem are bidirectionally linked so that the MemorySystem can signal request completion back to the Frontend.
4.  **Execution Loop:** The `run()` method calls `tick()` on both subsystems until the Frontend signals completion.
5.  **Finalization:** `finalize()` is called to flush remaining requests and aggregate statistics.

```mermaid
sequenceDiagram
    participant P as Python Script
    participant S as Simulation (C++)
    participant F as IFrontEnd
    participant M as IMemorySystem
    
    P->>S: Simulation(config)
    S->>F: connect_memory_system(M)
    S->>M: connect_frontend(F)
    
    loop until F.finished()
        S->>F: tick()
        F->>M: send(Request)
        S->>M: tick()
        M-->>F: callback(Request)
    end
    
    S->>P: finalize() / get_stats()
```

**Sources:** [python/ramulator/__init__.py:28-65](), [src/memory_system/memory_system.h:51-57]()

---

## Controller and Subsystems

The `IDRAMController` is the core of the memory system, aggregating several specialized sub-components to manage DRAM protocol complexity.

*   **IScheduler:** Prioritizes requests in the controller's buffers (e.g., FR-FCFS).
*   **IRefreshManager:** Issues refresh commands to satisfy DRAM retention requirements.
*   **IRowPolicy:** Decides when to close (precharge) open DRAM rows.
*   **IControllerPlugin:** Provides a hook-based system for implementing defenses (e.g., RowHammer mitigation) or monitors.

For details on the data structures passed between these components, see [Request & Buffer System](#4.3).

**Sources:** [src/dram_controller/controller.h:20-53](), [python/ramulator/controller/__init__.py:1-20]()

---

## Summary

Ramulator 2.1's architecture achieves modularity and ease of use through:

1.  **Python DSL Orchestration:** Simplifies complex configurations and enables scriptable experiments.
2.  **Clear Interface Boundaries:** `IFrontEnd` and `IMemorySystem` decouple the request source from the DRAM implementation.
3.  **Plug-and-Play Subsystems:** Schedulers, row policies, and plugins can be swapped via configuration without recompiling the core engine.
4.  **Automated Code Generation:** DRAM standards are defined in Python and transpiled to optimized C++, ensuring timing correctness across various protocols.

**Sources:** [README.md:14-36](), [python/ramulator/__init__.py:1-26]()

---

