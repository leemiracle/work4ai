<!-- source: DeepWiki mcp.deepwiki.com · repo snare/voltron · page 5 Debugger Integration · fetched 2026-11-16 -->

# Debugger Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [voltron/dbg.py](voltron/dbg.py)
- [voltron/entry.py](voltron/entry.py)
- [voltron/plugins/debugger/dbg_gdb.py](voltron/plugins/debugger/dbg_gdb.py)
- [voltron/plugins/debugger/dbg_lldb.py](voltron/plugins/debugger/dbg_lldb.py)
- [voltron/plugins/debugger/dbg_vdb.py](voltron/plugins/debugger/dbg_vdb.py)
- [voltron/plugins/debugger/dbg_windbg.py](voltron/plugins/debugger/dbg_windbg.py)

</details>



This document explains how Voltron integrates with different debuggers to provide a unified interface for retrieving debugging information. Voltron supports multiple debuggers through a plugin-based adaptor system that abstracts away the differences between debugger APIs. For information about specific debugger adaptors, see [LLDB Adaptor](#5.1), [GDB Adaptor](#5.2), and [Other Debugger Adaptors](#5.3).

## Architecture Overview

Voltron's debugger integration is built around the concept of adaptors - special classes that translate between Voltron's API and the native API of each supported debugger. These adaptors are implemented as plugins and are loaded dynamically based on the detected debugger host.

```mermaid
classDiagram
    class DebuggerAdaptor {
        +target_exists()
        +target_is_valid()
        +target_is_busy()
        +add_listener()
        +remove_listener()
        +update_state()
        +capabilities()
        +registers()
        +memory()
        +disassemble()
        +dereference()
        +command()
    }
    
    class DebuggerCommand {
        +handle_command()
        +register_hooks()
        +unregister_hooks()
    }
    
    class DebuggerAdaptorPlugin {
        +host: string
        +adaptor_class
        +command_class
    }
    
    class LLDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class GDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class VDBAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    class WinDbgAdaptor {
        +registers()
        +memory()
        +disassemble()
        +command()
    }
    
    DebuggerAdaptor <|-- LLDBAdaptor
    DebuggerAdaptor <|-- GDBAdaptor
    DebuggerAdaptor <|-- VDBAdaptor
    DebuggerAdaptor <|-- WinDbgAdaptor
    
    DebuggerAdaptorPlugin "1" --> "1" DebuggerAdaptor: uses
    DebuggerAdaptorPlugin "1" --> "1" DebuggerCommand: uses
```

Sources: [voltron/dbg.py:87-202](), [voltron/plugins/debugger/dbg_lldb.py:35-522](), [voltron/plugins/debugger/dbg_gdb.py:61-663](), [voltron/plugins/debugger/dbg_vdb.py:30-478](), [voltron/plugins/debugger/dbg_windbg.py:25-458]()

## Entry Point and Initialization

When Voltron is loaded into a debugger, the `entry.py` script detects which debugger it's running in and loads the appropriate adaptor. This is the core mechanism that enables Voltron to work across different debuggers.

```mermaid
sequenceDiagram
    participant Debugger as "Debugger Host"
    participant Entry as "entry.py"
    participant PluginManager as "Plugin Manager"
    participant Server as "Voltron Server"
    participant Adaptor as "Debugger Adaptor"
    
    Debugger->>Entry: Load Voltron
    Entry->>PluginManager: register_plugins()
    Entry->>Entry: Detect debugger host
    
    alt LLDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("lldb")
        PluginManager-->>Entry: LLDBAdaptorPlugin
    else GDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("gdb")
        PluginManager-->>Entry: GDBAdaptorPlugin
    else VDB Detected
        Entry->>PluginManager: debugger_plugin_for_host("vdb")
        PluginManager-->>Entry: VDBAdaptorPlugin
    else WinDbg Detected
        Entry->>PluginManager: debugger_plugin_for_host("windbg")
        PluginManager-->>Entry: WinDbgAdaptorPlugin
    end
    
    Entry->>Adaptor: Create adaptor instance
    Entry->>Server: Create and start server
    Server-->>Adaptor: Connect to adaptor
```

Sources: [voltron/entry.py:22-120]()

The initialization process:

1. Voltron's `entry.py` is loaded by the debugger
2. It detects the host debugger environment
3. It registers all available plugins via the plugin manager
4. It gets the appropriate debugger adaptor plugin for the host
5. It creates the adaptor and command instances
6. It starts the Voltron server

## Core Adaptor Functionality

Each debugger adaptor implements a common set of methods defined by the `DebuggerAdaptor` base class. These methods provide the core functionality needed to extract information from the debugger.

### Target Management

Adaptors provide methods to query target information including:

- Information about the current target (executable, architecture, state)
- Target state (running, stopped, invalid)
- Target validity and busy status

### Memory and Register Access

The adaptor provides methods to access the target's memory and registers:

```mermaid
flowchart TD
    Client["Client"] --> Request["API Request"]
    Request --> Adaptor["Debugger Adaptor"]
    
    subgraph "Memory Access Methods"
        Adaptor --> Memory["memory()"]
        Adaptor --> Stack["stack()"]
        Adaptor --> Dereference["dereference()"]
    end
    
    subgraph "Register Access Methods"
        Adaptor --> Registers["registers()"]
        Adaptor --> PC["program_counter()"]
        Adaptor --> SP["stack_pointer()"]
    end
    
    Memory --> DebuggerAPI["Debugger-Specific API"]
    Stack --> DebuggerAPI
    Dereference --> DebuggerAPI
    Registers --> DebuggerAPI
    PC --> DebuggerAPI
    SP --> DebuggerAPI
    
    DebuggerAPI --> TargetProcess["Target Process"]
```

Sources: [voltron/plugins/debugger/dbg_gdb.py:185-275](), [voltron/plugins/debugger/dbg_lldb.py:173-322](), [voltron/plugins/debugger/dbg_vdb.py:126-230](), [voltron/plugins/debugger/dbg_windbg.py:113-240]()

### Disassembly and Debugging Information

Methods for disassembly, breakpoint information, and backtrace:

- `disassemble()`: Get disassembled instructions at a given address
- `breakpoints()`: Get information about set breakpoints
- `backtrace()`: Get stack frame information

### Command Execution

All adaptors provide a `command()` method to execute debugger-specific commands and return their output.

## Decorator Usage

Voltron uses Python decorators extensively to add common functionality to adaptor methods:

| Decorator | Purpose |
|-----------|---------|
| `@validate_target` | Ensures the target exists and is valid |
| `@validate_busy` | Raises an exception if the target is busy |
| `@lock_host` | Acquires a lock before accessing the debugger to avoid API conflicts |
| `@post_event` (GDB only) | Ensures the method runs on the main thread |

Sources: [voltron/dbg.py:17-84](), [voltron/plugins/debugger/dbg_gdb.py:23-59]()

## Debugger Commands and Event Handling

Each adaptor comes with a corresponding command class that:

1. Registers a command in the debugger (`voltron`)
2. Sets up hooks for debugger events (stop, continue, exit)
3. Updates Voltron's state when these events occur
4. Dispatches the Voltron server's queue when appropriate

```mermaid
sequenceDiagram
    participant Debugger as "Debugger"
    participant Command as "DebuggerCommand"
    participant Adaptor as "DebuggerAdaptor"
    participant Server as "Voltron Server"
    participant Views as "Voltron Views"
    
    Debugger->>Command: Stop Event
    Command->>Adaptor: update_state()
    Adaptor->>Adaptor: Notify listeners
    Command->>Server: dispatch_queue()
    Server->>Views: Update with new information
    
    Debugger->>Command: Continue Event
    Command->>Adaptor: Mark as busy
    
    Debugger->>Command: Exit Event  
    Command->>Server: cancel_queue()
    Command->>Server: stop()
```

Sources: [voltron/plugins/debugger/dbg_lldb.py:545-595](), [voltron/plugins/debugger/dbg_gdb.py:663-715](), [voltron/plugins/debugger/dbg_vdb.py:480-532]()

## Architecture-Specific Handling

Debugger adaptors include architecture-specific code to handle:

1. Register mapping for different architectures
2. Memory addressing and size differences
3. Disassembly formats
4. Architecture-specific register sets (e.g., SSE, FPU)

```
Supported architectures include:
- x86
- x86_64
- ARM (various versions)
- PowerPC
```

Sources: [voltron/dbg.py:93-115](), [voltron/plugins/debugger/dbg_gdb.py:62-77](), [voltron/plugins/debugger/dbg_lldb.py:66-76]()

## Adaptor Capabilities

Each adaptor can report its capabilities via the `capabilities()` method. Currently, the main capability is `async`, which indicates that the debugger can be queried from a background thread. This allows Voltron to make non-blocking API requests without having to queue them for the next time the debugger stops.

| Debugger | Async Support |
|----------|--------------|
| LLDB     | Yes          |
| GDB      | Yes          |
| VDB      | Yes          |
| WinDbg   | Yes          |

Sources: [voltron/plugins/debugger/dbg_lldb.py:513-522](), [voltron/plugins/debugger/dbg_gdb.py:459-468](), [voltron/plugins/debugger/dbg_vdb.py:407-416](), [voltron/plugins/debugger/dbg_windbg.py:392-401]()

## Plugin Registration

Debugger adaptors are registered as plugins through the `DebuggerAdaptorPlugin` class, which specifies:

1. The host debugger name
2. The adaptor class to use
3. The command class to use

```python
class LLDBAdaptorPlugin(DebuggerAdaptorPlugin):
    host = 'lldb'
    adaptor_class = LLDBAdaptor
    command_class = LLDBCommand
```

Sources: [voltron/plugins/debugger/dbg_lldb.py:592-595](), [voltron/plugins/debugger/dbg_gdb.py:711-714](), [voltron/plugins/debugger/dbg_vdb.py:529-532](), [voltron/plugins/debugger/dbg_windbg.py:493-496]()

## Conclusion

Voltron's debugger integration provides a unified interface for accessing debugging information across multiple debuggers. The adaptor system abstracts away the differences between debugger APIs, allowing other components of Voltron (like views) to work consistently regardless of the underlying debugger.

For more information about specific debugger adaptors, see:
- [LLDB Adaptor](#5.1) 
- [GDB Adaptor](#5.2)
- [Other Debugger Adaptors](#5.3)

For details on how these adaptors are used by other components, see [Core Components](#4) and [Views](#6).

---

