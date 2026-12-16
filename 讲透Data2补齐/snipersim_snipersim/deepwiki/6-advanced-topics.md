<!-- source: DeepWiki mcp.deepwiki.com · repo snipersim/snipersim · page 6 Advanced Topics · fetched 2026-11-22 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [common/misc/progress.cc](common/misc/progress.cc)
- [common/misc/progress.h](common/misc/progress.h)
- [common/scheduler/scheduler_dynamic.cc](common/scheduler/scheduler_dynamic.cc)
- [common/scheduler/scheduler_dynamic.h](common/scheduler/scheduler_dynamic.h)
- [common/scripting/hooks_py.cc](common/scripting/hooks_py.cc)
- [common/scripting/hooks_py.h](common/scripting/hooks_py.h)
- [common/scripting/py_control.cc](common/scripting/py_control.cc)
- [common/scripting/py_hooks.cc](common/scripting/py_hooks.cc)
- [common/scripting/py_mem.cc](common/scripting/py_mem.cc)
- [common/scripting/py_thread.cc](common/scripting/py_thread.cc)
- [common/system/hooks_manager.cc](common/system/hooks_manager.cc)
- [common/system/hooks_manager.h](common/system/hooks_manager.h)
- [common/system/hooks_manager_init.cc](common/system/hooks_manager_init.cc)
- [common/system/magic_server.h](common/system/magic_server.h)
- [scripts/sim/__init__.py](scripts/sim/__init__.py)
- [scripts/stop-by-icount.py](scripts/stop-by-icount.py)
- [scripts/stop-by-time.py](scripts/stop-by-time.py)

</details>



This page covers advanced features and extension mechanisms for power users and developers of the Sniper multi-core simulator. It provides an overview of Python integration, configuration options, and guidelines for extending Sniper's functionality, including specialized features like sampling and multi-ISA support.

## Python Integration and Hooks System

Sniper provides a powerful Python integration system that allows users to extend simulator functionality without modifying the C++ codebase. This is primarily achieved through the hooks system, which allows Python callbacks to be registered for specific simulation events.

### Hook System Architecture

The hook system defines various event types that occur during simulation, such as simulation start/end, thread creation, or periodic time intervals. The `HooksManager` class maintains a registry of these callbacks and executes them when events occur [common/system/hooks_manager.h:56-105]().

```mermaid
flowchart TD
    subgraph "C++ Simulator Core"
        HM["HooksManager"]
        HTEnum["HookType::hook_type_t\n(enum in hooks_manager.h)"]
        HTEnum --> HM
        SimEvents["Simulation Events\n(Thread, ROI, Syscall)"]
        SimEvents --> |"callHooks()"| HM
    end
    
    subgraph "Python Integration (HooksPy)"
        PH["py_hooks.cc / hooks_py.cc"]
        SimMod["sim module API\n(sim_config, sim_stats, etc.)"]
        PH --> |"registerHook()"| HM
    end
    
    subgraph "User Python Scripts"
        UserScript["User Script (.py)"]
        UserScript --> |"import sim"| SimMod
        UserScript --> |"sim.util.register()"| PH
    end

    HM -.-> |"callback to Python"| PH
    PH -.-> |"execute"| UserScript
```
Sources: [common/system/hooks_manager.h:11-105](), [common/scripting/hooks_py.cc:132-144](), [common/scripting/py_hooks.cc:43-179]()

### Available Hook Types and Modules

The `sim` Python module provides access to several sub-modules for controlling the simulation [scripts/sim/__init__.py:1-9]():
*   `sim_config`: Access simulation configuration parameters.
*   `sim_stats`: Query simulation statistics from the SQLite database [scripts/sim/__init__.py:11-12]().
*   `sim_control`: Control simulation state (ROI, instrumentation mode, abort) [common/scripting/py_control.cc:64-70]().
*   `sim_hooks`: Interface for registering event callbacks.
*   `sim_thread`: Query thread-specific information and set affinities [common/scripting/py_thread.cc:139-145]().

For details on the API and example scripts for DVFS or energy modeling, see [Python Integration and Hooks](#6.1).

## Advanced Configuration Options

Sniper uses a comprehensive configuration system based on `.cfg` files. The `base.cfg` file serves as the foundation, which can be overridden by specific architecture or application configurations.

### Configuration Hierarchy and Schedulers

Configuration options are organized by subsystem. A critical area for advanced users is the thread scheduler, which determines how application threads are mapped to simulated cores [common/scheduler/scheduler.cc:13-29]().

| Scheduler Category | Key Class | Purpose |
|--------------------|-----------|---------|
| **Static** | `SchedulerStatic` | Fixed mapping based on `core_mask`. |
| **Pinned** | `SchedulerPinned` | Threads pinned to cores with time-sharing (quantum-based). |
| **Dynamic** | `SchedulerDynamic` | Base class for schedulers that react to periodic events or thread stalls [common/scheduler/scheduler_dynamic.h:9-65](). |
| **Roaming** | `SchedulerRoaming` | Allows threads to migrate between cores during execution. |

For a comprehensive reference of cache parameters, performance model selections (ROB vs. Interval), and heterogeneous core setups, see [Configuration Options](#6.2).

## Building and Extending Sniper

For developers looking to modify Sniper, the simulator provides several extension points, from adding new performance models to supporting new ISAs.

### Extending with Custom Models

Developers can extend Sniper by implementing new C++ classes and registering them in the factory methods. For example, a custom scheduler would inherit from `Scheduler` or `SchedulerDynamic` and register its hooks for events like `HOOK_PERIODIC` [common/scheduler/scheduler_dynamic.cc:11-15]().

### Multi-ISA and Sampling Support

Sniper includes advanced features for modern research needs:
*   **RISC-V Support**: Integration for simulating RISC-V binaries.
*   **PacSim Sampling**: A methodology for accelerated simulation through sampling.
*   **DynamoRIO Frontend**: An alternative to the Pin frontend for instruction flow capture.

### Build System Overview

The build system is managed by a root `Makefile` that coordinates the compilation of the core simulator, the SIFT trace infrastructure, and various frontends [Makefile:1-333]().

```mermaid
graph LR
    subgraph "Build Targets"
        SN["sniper (executable)"]
        LC["libcarbon_sim.a"]
        LS["libsift.a"]
    end

    subgraph "Source Components"
        Common["common/"]
        Sift["sift/"]
        Standalone["standalone/"]
    end

    Common --> LC
    Sift --> LS
    LC --> SN
    LS --> SN
    Standalone --> SN
```
Sources: [Makefile:1-35](), [common/Makefile:1-10](), [standalone/Makefile:1-20]()

For detailed guides on adding performance models, fault injection, and the decoder library for multi-ISA support, see [Building and Extending Sniper](#6.3).

## Specialized Control Scripts

Sniper includes several Python scripts that demonstrate advanced control of the simulation flow. For instance, `stop-by-icount.py` allows users to automatically end the Region of Interest (ROI) after a specific instruction count is reached [scripts/stop-by-icount.py:1-6]().

```mermaid
sequenceDiagram
    participant App as Application
    participant MS as MagicServer
    participant Py as stop-by-icount.py
    participant Ctrl as sim_control

    App->>MS: Magic Marker (ROI Begin)
    MS->>Py: hook_roi_begin()
    Py->>Py: Start counting instructions
    Note over Py: Periodic check (EveryIns)
    Py->>Ctrl: set_roi(False)
    Py->>Ctrl: abort()
    Ctrl->>MS: setPerformance(false)
```
Sources: [scripts/stop-by-icount.py:83-108](), [common/scripting/py_control.cc:7-17](), [common/misc/progress.cc:40-73]()

For more information on these utilities, refer to the [Analysis Tools](#5) and [Python Integration and Hooks](#6.1) sections.

---

