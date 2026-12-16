<!-- source: DeepWiki mcp.deepwiki.com · repo CMU-SAFARI/ramulator2 · page 8 Plugin Architecture · fetched 2026-11-22 -->

# Plugin Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ramulator/controller_plugin/__init__.py](python/ramulator/controller_plugin/__init__.py)
- [python/ramulator/controller_plugin/bin_trace_recorder.py](python/ramulator/controller_plugin/bin_trace_recorder.py)
- [python/ramulator/controller_plugin/cmd_trace_recorder.py](python/ramulator/controller_plugin/cmd_trace_recorder.py)
- [python/ramulator/controller_plugin/command_counter.py](python/ramulator/controller_plugin/command_counter.py)
- [python/ramulator/controller_plugin/issued_command_validation_hook.py](python/ramulator/controller_plugin/issued_command_validation_hook.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Ramulator 2.1's plugin architecture, which enables modular extension of DRAM controller functionality without modifying core controller logic. Plugins implement defense mechanisms (e.g., RowHammer mitigation), performance optimizations, and analysis tools (e.g., command tracing). This architecture allows researchers to rapidly prototype and evaluate new memory system mechanisms using the Python DSL and C++ backend.

For detailed information about specific plugin implementations, see:
- **Plugin System Overview**: [Plugin System Overview](#8.1) — Detailed lifecycle, `priority_send` injection, and recording utilities.
- **RowHammer Defense Plugins**: [RowHammer Defense Plugins](#8.2) — Overview of mitigation strategies including BlockHammer, PARA, and vendor-specific TRR.

For controller architecture context, see [DRAM Controllers](#6).

---

## Architectural Overview

The plugin system provides an observer-and-injector pattern where plugins:
1. **Observe** normal request flow during controller tick cycles via the `update()` hook.
2. **Analyze** request patterns, command sequences, and DRAM state.
3. **Inject** high-priority defensive or optimization requests when needed.

### Plugin System Architecture

```mermaid
graph TB
    subgraph "Controller Core [src/ramulator/controller/impl/generic_ddr.cpp]"
        CtrlTick["GenericDDR::tick()"]
        ScheduleReq["schedule_request()"]
        IssueCmd["IDRAM::issue_command()"]
        PriorityBuf["m_priority_buffer"]
    end
    
    subgraph "Plugin Framework [src/ramulator/controller/plugin.h]"
        PluginVector["std::vector<IControllerPlugin*><br/>m_plugins"]
        PluginLoop["for (auto plugin : m_plugins)"]
        UpdateCall["plugin->update(request_found, req_it)"]
        PrioritySend["IController::priority_send(Request&)"]
    end
    
    subgraph "Plugin Implementations [python/ramulator/controller_plugin/]"
        BlockHammer["BlockHammer"]
        PARA["PARA"]
        Graphene["Graphene"]
        AQUA["AQUA"]
        TraceRec["Bin/CmdTraceRecorder"]
        Counter["CommandCounter"]
    end
    
    CtrlTick --> ScheduleReq
    ScheduleReq --> PluginLoop
    PluginLoop --> UpdateCall
    
    UpdateCall -.implemented by.-> BlockHammer
    UpdateCall -.implemented by.-> PARA
    UpdateCall -.implemented by.-> AQUA
    UpdateCall -.implemented by.-> TraceRec
    UpdateCall -.implemented by.-> Counter
    
    BlockHammer -- "Injects" --> PrioritySend
    PARA -- "Injects" --> PrioritySend
    
    PrioritySend --> PriorityBuf
    PriorityBuf --> IssueCmd
```

**Sources:** [src/ramulator/controller/impl/generic_ddr.cpp:106-125](), [src/ramulator/controller/plugin.h:9-25](), [python/ramulator/controller_plugin/__init__.py:7-24]()

---

## The IControllerPlugin Interface

All plugins implement the `IControllerPlugin` interface, which defines the contract between the controller and plugin components. This interface is registered as a factory-enabled component, allowing plugins to be instantiated from Python DSL configurations.

### Key Interface Methods

| Method | Purpose | Called By | Frequency |
|--------|---------|-----------|-----------|
| `init()` | Parse parameters, allocate data structures | Factory during instantiation | Once |
| `setup()` | Access controller/DRAM interfaces, register statistics | Controller during setup phase | Once |
| `update()` | Observe requests, analyze state, inject defensive requests | Controller tick cycle | Every cycle |

### Plugin Class Hierarchy

```mermaid
classDiagram
    class IControllerPlugin {
        <<interface>>
        #IController* m_ctrl
        +setup(IController* ctrl)*
        +update(bool request_found, req_it)*
    }
    class CommandCounter {
        +update(bool request_found, req_it)
    }
    class BinTraceRecorder {
        +update(bool request_found, req_it)
    }
    IControllerPlugin <|-- CommandCounter
    IControllerPlugin <|-- BinTraceRecorder
```

**Sources:** [src/ramulator/controller/plugin.h:9-25](), [python/ramulator/controller_plugin/command_counter.py:13-17](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]()

---

## Plugin Configuration and Instantiation

Plugins are defined in Python and mapped to C++ implementations via the `impl` attribute. They are added to a controller's `plugins` list in the configuration script.

### Python DSL Configuration Example

```python
# Example from a configuration script
controller.plugins = [
    CommandCounter(
        commands_to_count = ["ACT", "PRE"],
        path = "cmd_counts.txt"
    ),
    BinTraceRecorder(
        path = "simulation.ram2bin"
    )
]
```

The controller instantiates these plugins during its initialization phase, storing them in a `m_plugins` vector for per-cycle updates.

**Sources:** [python/ramulator/controller_plugin/command_counter.py:13-17](), [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17](), [src/ramulator/controller/impl/generic_ddr.cpp:45-50]()

---

## Available Plugin Implementations

Ramulator 2.1 groups plugins by their primary function:

### Analysis and Utility Plugins
These plugins are used for data collection and validation without altering request timing.

| Plugin | Purpose | Source |
|--------|---------|--------|
| `CommandCounter` | Counts occurrences of specific DRAM commands. | [python/ramulator/controller_plugin/command_counter.py:13-17]() |
| `CmdTraceRecorder` | Records a text-based trace of issued commands. | [python/ramulator/controller_plugin/cmd_trace_recorder.py:13-17]() |
| `BinTraceRecorder` | Records a binary `.ram2bin` trace for the visualizer. | [python/ramulator/controller_plugin/bin_trace_recorder.py:13-17]() |
| `IssuedCommandValidationHook` | Hook for verifying command sequence correctness. | [python/ramulator/controller_plugin/issued_command_validation_hook.py:12-14]() |

### RowHammer Defense and Management
These plugins implement complex logic to mitigate RowHammer or manage DRAM maintenance.

| Category | Plugins |
|----------|---------|
| **Counter-based** | `Graphene`, `Hydra`, `TWiCeIdeal` |
| **Probabilistic** | `PARA` |
| **Vendor-specific** | `SamsungTRR`, `HynixTRR`, `IdealTRR` |
| **System-level** | `AQUA`, `RRS`, `BlockHammer` |
| **Maintenance** | `RFMManager` |

**Sources:** [python/ramulator/controller_plugin/__init__.py:7-24]()

---

## Summary

The plugin architecture provides a flexible framework for implementing memory system mechanisms. By providing a clean interface (`IControllerPlugin`) and a high-priority injection path (`priority_send`), Ramulator 2.1 allows for complex behaviors to be implemented as modular components.

For more details, see the child pages:
- [Plugin System Overview](#8.1)
- [RowHammer Defense Plugins](#8.2)

---

