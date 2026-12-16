<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 1 GDB Dashboard Overview · fetched 2026-11-16 -->

# GDB Dashboard Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)
- [README.md](README.md)

</details>



GDB Dashboard is a modular visual interface for GDB implemented as a standalone `.gdbinit` file using the GDB Python API. It provides a real-time view of program state during debugging sessions, displaying key information such as source code, assembly, variables, and stack traces in a structured layout without requiring manual commands.

For installation instructions, see [Installation and Setup](#2).

## Purpose and Scope

The primary purpose of GDB Dashboard is to enhance the debugging experience by:

1. Reducing the number of commands required to inspect program state
2. Automatically displaying relevant debugging information when program execution stops
3. Presenting debugging data in a structured, visually organized manner
4. Providing a modular, customizable interface that adapts to different debugging needs

This overview document explains the fundamental concepts and architecture of GDB Dashboard. For detailed information about specific modules, see [Dashboard Modules](#4), and for command reference, see [Command Reference](#5).

Sources: [README.md:1-26](), [.gdbinit:3-6]()

## System Architecture

GDB Dashboard is designed as an event-driven system that hooks into GDB's event system to automatically display information when program execution stops.

### Architecture Overview

```mermaid
graph TD
    User["User"] --> GDB["GDB"]
    GDB -- "loads" --> GDBINIT[".gdbinit file"]
    GDBINIT -- "initializes" --> Dashboard["Dashboard System"]
    Dashboard -- "uses" --> PythonAPI["GDB Python API"]
    Dashboard -- "optionally uses" --> Pygments["Pygments Library"]
    
    Dashboard -- "manages" --> Modules["Dashboard Modules"]
    
    GDB -- "debugs" --> Program["Target Program"]
    GDB -- "events" --> Dashboard
    Dashboard -- "displays info" --> User

    subgraph "Module System"
        Modules --> Source["Source Module"]
        Modules --> Assembly["Assembly Module"]
        Modules --> Variables["Variables Module"]
        Modules --> Stack["Stack Module"]
        Modules --> Memory["Memory Module"]
        Modules --> Registers["Registers Module"]
        Modules --> Threads["Threads Module"]
        Modules --> Expressions["Expressions Module"]
        Modules --> Breakpoints["Breakpoints Module"]
        Modules --> History["History Module"]
    end
```

The Dashboard system hooks into GDB's event system to automatically display program state when execution stops. It uses a modular architecture where each module is responsible for displaying specific information about the target program.

Sources: [.gdbinit:403-415](), [.gdbinit:424-439](), [.gdbinit:440-456]()

### Core Components 

The Dashboard consists of several key components:

1. **Dashboard Class** - The core controller that manages modules and handles events
2. **Module System** - A collection of modules that display specific types of information
3. **Command System** - Hierarchical commands for controlling the dashboard
4. **Event Handlers** - Functions that respond to GDB events like `stop`, `continue`, and `exit`
5. **Configuration System** - Mechanism for customizing dashboard appearance and behavior

```mermaid
classDiagram
    class Dashboard {
        +modules
        +output
        +enabled
        +start()
        +render()
        +redisplay()
        +on_continue()
        +on_stop()
        +on_exit()
        +enable()
        +disable()
        +load_modules()
    }
    
    class Module {
        <<abstract>>
        +label()
        +lines()
        +attributes()
        +commands()
    }
    
    class ModuleInfo {
        +name
        +enabled
        +output
        +instance
    }
    
    Dashboard "1" -- "*" ModuleInfo : contains
    ModuleInfo "1" -- "1" Module : wraps
    
    Module <|-- SourceModule
    Module <|-- AssemblyModule
    Module <|-- VariablesModule
    Module <|-- StackModule
    Module <|-- MemoryModule
    Module <|-- RegistersModule
    Module <|-- ThreadsModule
    Module <|-- ExpressionsModule
    Module <|-- BreakpointsModule
    Module <|-- HistoryModule
```

The `Dashboard` class is the central controller that manages the entire system. It loads modules, handles events from GDB, and renders the dashboard display. Each module is wrapped in a `ModuleInfo` object that tracks its enabled state and output configuration.

Sources: [.gdbinit:403-602](), [.gdbinit:724-786](), [.gdbinit:1092-1166]()

## Event System

GDB Dashboard operates by responding to GDB events to update its display at appropriate times during debugging:

```mermaid
sequenceDiagram
    participant User
    participant GDB
    participant Dashboard
    participant Modules
    
    User->>GDB: Start GDB with program
    GDB->>Dashboard: Initialize (load .gdbinit)
    Dashboard->>Dashboard: Load modules
    Dashboard->>GDB: Register event handlers
    
    User->>GDB: Run/continue program
    GDB->>Dashboard: Fire continue event
    Dashboard->>Dashboard: on_continue()
    Dashboard->>User: Display output/messages area
    
    GDB->>Dashboard: Fire stop event (breakpoint/step)
    Dashboard->>Dashboard: on_stop()
    Dashboard->>Dashboard: render()
    loop For each module
        Dashboard->>Modules: lines(width, height, style_changed)
        Modules-->>Dashboard: Return formatted content
    end
    Dashboard->>User: Display formatted dashboard
```

When a program stops (at a breakpoint, after a step, etc.), GDB triggers the `stop` event, which the Dashboard catches and uses to update its display. Similarly, when a program continues execution, the `continue` event is triggered and handled.

Sources: [.gdbinit:424-439](), [.gdbinit:440-456](), [.gdbinit:457-473](), [.gdbinit:492-578]()

## Module System

The module system is the core of GDB Dashboard's functionality. Each module is specialized to display specific information about the debugged program:

### Available Modules

| Module | Description | Key Features |
|--------|-------------|--------------|
| Source | Shows source code around current execution point | Syntax highlighting, line indicators |
| Assembly | Shows disassembled code | Function boundaries, current instruction highlighting |
| Variables | Shows arguments and local variables | Compact or expanded view, value formatting |
| Stack | Shows call stack | Frame selection, optional argument/local display |
| Memory | Shows memory contents | Watch specific regions, highlight changes |
| Registers | Shows CPU registers | Highlight changed values, custom register lists |
| Threads | Lists available threads | Shows thread status and location |
| Expressions | Watches custom expressions | Evaluate expressions in different radices |
| Breakpoints | Lists breakpoints | Shows breakpoint properties and hit counts |
| History | Shows GDB value history | Quick access to previous results |

Each module implements the abstract `Module` class interface which requires:
- `label()` - Returns the module label shown in the divider
- `lines(term_width, term_height, style_changed)` - Generates the module content
- `attributes()` - Returns configurable attributes
- `commands()` - Returns module-specific commands

Sources: [.gdbinit:1092-1166](), [.gdbinit:1170-1330](), [.gdbinit:1331-1560](), [.gdbinit:1562-1647]()

### Module Implementation Example

Each module follows a similar pattern of implementation. For example, the Source module:

1. Defines its attributes (height, tab-size, etc.)
2. Implements commands (e.g., scroll)
3. Provides the `lines()` method to render its content
4. Handles its specific data (e.g., source file loading)

This pattern allows modules to be independent of each other while sharing a common interface with the Dashboard core.

Sources: [.gdbinit:1170-1330]()

## Command System

GDB Dashboard provides a hierarchical command system for interacting with and configuring the dashboard:

```mermaid
graph TD
    dashboard["dashboard"] --> config["dashboard -configuration"]
    dashboard --> output["dashboard -output"]
    dashboard --> enabled["dashboard -enabled"]
    dashboard --> layout["dashboard -layout"]
    dashboard --> style["dashboard -style"]
    
    dashboard --> module["dashboard <module>"]
    
    module --> mod_output["dashboard <module> -output"]
    module --> mod_style["dashboard <module> -style"]
    module --> mod_cmd["dashboard <module> <command>"]
    
    mod_cmd --> source_scroll["dashboard source scroll"]
    mod_cmd --> memory_watch["dashboard memory watch"]
    mod_cmd --> memory_unwatch["dashboard memory unwatch"]
    mod_cmd --> expressions_watch["dashboard expressions watch"]
```

The command system allows users to:

1. Configure global dashboard settings
2. Control which modules are displayed and in what order
3. Configure module-specific settings
4. Execute module-specific commands

For example, `dashboard -layout` controls which modules are displayed and in what order, while `dashboard source scroll` scrolls the Source module.

Sources: [.gdbinit:787-932](), [.gdbinit:933-1022](), [.gdbinit:1023-1090]()

## Configuration System

GDB Dashboard provides a flexible configuration system that allows customization of both global and module-specific attributes:

### Configuration Methods

Users can configure GDB Dashboard in several ways:

1. **Command Line** - Using `dashboard -style`, `dashboard <module> -style`, etc.
2. **Configuration Files** - Placing custom settings in `.gdbinit.d/` directory
3. **Saving Configuration** - Using `dashboard -configuration` to save current settings

### Stylable Attributes

The dashboard provides many stylable attributes that control its appearance and behavior:

| Category | Examples |
|----------|----------|
| Display | ANSI output, syntax highlighting, discard scrollback |
| Values | Compact values, max value length, dereference pointers |
| Dividers | Fill characters, label styles, alignment |
| Modules | Module-specific attributes (height, display options) |

Sources: [.gdbinit:40-188](), [.gdbinit:800-861](), [.gdbinit:1023-1090]()

## Integration with GDB

GDB Dashboard integrates seamlessly with the normal GDB workflow:

1. It automatically displays when a program stops
2. It doesn't interfere with standard GDB commands
3. It provides a custom prompt showing the program state
4. It can redirect output to separate terminals/files

The dashboard appears automatically when program execution stops (at breakpoints, after steps, etc.) and clears when the program continues running, maintaining the normal GDB interaction model while adding visual information.

Sources: [.gdbinit:424-456](), [.gdbinit:583-602](), [.gdbinit:624-637]()

## Summary

GDB Dashboard enhances the GDB debugging experience by providing a modular, real-time view of program state. Its architecture is designed to be:

1. **Modular** - Independent modules handle different aspects of program state
2. **Event-driven** - Automatic updates in response to GDB events
3. **Customizable** - Flexible configuration options for appearance and behavior
4. **Non-intrusive** - Integrates with normal GDB workflow without replacing commands

This overview provides a foundation for understanding how GDB Dashboard works. For more details on specific aspects, refer to the other wiki pages linked throughout this document.

---

