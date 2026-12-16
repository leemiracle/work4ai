<!-- source: DeepWiki mcp.deepwiki.com · repo avatartwo/avatar2 · page 7 Plugins · fetched 2026-11-16 -->

# Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [avatar2/plugins/__init__.py](avatar2/plugins/__init__.py)
- [avatar2/plugins/gdb_core_dumper.py](avatar2/plugins/gdb_core_dumper.py)
- [avatar2/plugins/gdb_memory_map_loader.py](avatar2/plugins/gdb_memory_map_loader.py)
- [handbook/0x06_plugins.md](handbook/0x06_plugins.md)
- [tests/gdb_memory_map_loader.py](tests/gdb_memory_map_loader.py)

</details>



The Avatar² plugin system allows for extending the functionality of the `Avatar` orchestrator and its `Target` objects without bloating the core codebase [handbook/0x06_plugins.md:3-7](). Plugins can add new methods to existing classes, register callbacks to the [Watchmen & Messaging System](#2.2), or introduce entirely new orchestration logic.

## Plugin Loading Mechanism

Plugins are loaded via the `load_plugin()` method of the `Avatar` instance. When a plugin is loaded, Avatar² looks for a `load_plugin(avatar)` function within the plugin module and executes it [avatar2/plugins/gdb_memory_map_loader.py:65-72]().

```python
from avatar2 import Avatar
avatar = Avatar()
avatar.load_plugin('orchestrator') # Loads the orchestrator plugin
```

### The Plugin Namespace
Plugins typically perform the following actions during initialization:
1.  **Inject Methods**: Use `MethodType` to attach new functions to the `Avatar` object or all currently registered `Target` objects [avatar2/plugins/gdb_core_dumper.py:60-66]().
2.  **Register Watchmen**: Add callbacks to events like `AddTarget` to ensure that targets added *after* the plugin is loaded also receive the new methods [avatar2/plugins/gdb_memory_map_loader.py:60-68]().
3.  **State Management**: Initialize internal variables within the `Avatar` object to track plugin-specific state (e.g., orchestration transitions).

### Plugin-to-Entity Association
The following diagram illustrates how the `load_plugin` mechanism bridges the plugin code with the core Avatar² entities.

**Plugin Injection Architecture**
```mermaid
graph TD
    subgraph "Avatar² Core"
        A["Avatar (Class)"]
        T["Target (Class)"]
        W["Watchmen (Event System)"]
    end

    subgraph "Plugin: gdb_memory_map_loader"
        LP["load_plugin(avatar)"]
        T_CB["target_added_callback()"]
        LMM["load_memory_mappings()"]
    end

    LP -->| "MethodType()" | A
    LP -->| "add_watchman('AddTarget')" | W
    W -->| "triggers" | T_CB
    T_CB -->| "injects methods" | T
    LMM -.->| "calls" | GDB["GDBProtocol.get_mappings()"]
```
Sources: [avatar2/plugins/gdb_memory_map_loader.py:10-72](), [avatar2/plugins/gdb_core_dumper.py:51-67]()

---

## Bundled Plugins Overview

### Orchestrator, Disassembler & Assembler
These plugins provide the foundational tools for automated execution and code analysis.
*   **Orchestrator**: Moves beyond sequential scripts by defining `Transition` objects. It automates state synchronization (registers and memory) between targets when specific execution addresses are hit [handbook/0x06_plugins.md:21-50]().
*   **Disassembler**: Integrates the Capstone engine to provide `disassemble()` and `disassemble_pretty()` methods to all targets [handbook/0x06_plugins.md:54-60]().
*   **Assembler**: Integrates the Keystone engine to allow for on-the-fly assembly of instructions into target memory.

For details, see [Orchestrator, Disassembler & Assembler Plugins](#7.1).

### GDB-Specific Plugins
These plugins extend `GDBTarget` with features specific to the GDB protocol and debugging workflows.
*   **GDB Core Dumper**: Adds `dump_core(filename)` to targets. It leverages the GDB `generate-core-file` command to save the current execution state to disk [avatar2/plugins/gdb_core_dumper.py:16-48]().
*   **GDB Memory Map Loader**: Automates the population of the Avatar memory layout by parsing `info proc mappings` from a remote GDB session [avatar2/plugins/gdb_memory_map_loader.py:18-53]().
*   **GDB Server**: Allows Avatar² to act as a GDB stub, exposing a virtualized or forwarded target to external debuggers like IDA Pro or Ghidra.

For details, see [GDB Plugins (Core Dumper, Memory Map Loader, GDB Server)](#7.2).

### ARM-Specific Plugins
Specialized plugins for ARM architectures, focusing on hardware-in-the-loop and interrupt handling.
*   **ARMv7-M Interrupt Forwarder**: Forwards hardware interrupts from a physical microcontroller to a virtual target (like QEMU) [8.2]().
*   **HWRunner**: Facilitates "Hardware-in-the-loop" function calls, allowing a virtual target to execute specific functions on physical hardware.
*   **SVD Mapper**: Parses System View Description (SVD) files to automatically create peripheral memory ranges and register definitions.

For details, see [ARM-Specific Plugins](#7.3).

---

## Summary Table of Key Methods

| Plugin | Method Added to Target | Description |
| :--- | :--- | :--- |
| `orchestrator` | `add_transition()` | Defines a trigger for state transfer between targets [handbook/0x06_plugins.md:40]() |
| `disassembler` | `disassemble_pretty()` | Returns a string of disassembled instructions at the current PC [handbook/0x06_plugins.md:58]() |
| `gdb_core_dumper` | `dump_core()` | Triggers a core dump via the GDB protocol [avatar2/plugins/gdb_core_dumper.py:52]() |
| `gdb_memory_map_loader` | `load_memory_mappings()` | Syncs Avatar memory ranges with the target's OS mappings [avatar2/plugins/gdb_memory_map_loader.py:57]() |

**Entity Mapping: GDB Plugin Interactions**
```mermaid
graph LR
    subgraph "Target Space"
        GT["GDBTarget"]
    end

    subgraph "Plugin Space"
        GCD["gdb_core_dumper"]
        GML["gdb_memory_map_loader"]
    end

    subgraph "Protocol Space"
        GEP["GDBProtocol.execution"]
    end

    GCD -- "target.dump_core()" --> GEP
    GML -- "target.load_memory_mappings()" --> GEP
    GEP -- "console_command('generate-core-file')" --> GCD
    GEP -- "get_mappings()" --> GML
```
Sources: [avatar2/plugins/gdb_core_dumper.py:36-46](), [avatar2/plugins/gdb_memory_map_loader.py:28-39]()

---

