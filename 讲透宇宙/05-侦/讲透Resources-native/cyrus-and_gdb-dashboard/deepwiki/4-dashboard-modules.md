<!-- source: DeepWiki mcp.deepwiki.com · repo cyrus-and/gdb-dashboard · page 4 Dashboard Modules · fetched 2026-11-16 -->

# Dashboard Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gdbinit](.gdbinit)

</details>



## Purpose and Overview

This page provides a comprehensive overview of the modules available in the GDB Dashboard system. Modules are the core components that display specific debugging information, creating a visual representation of the program state. Each module is specialized to show different aspects of the debug session, such as source code, memory contents, or register values.

For more information about the overall architecture of the GDB Dashboard, see [Dashboard Architecture](#3). For details about the internal module system design, see [Module System](#3.1).

## Module Architecture

Modules in GDB Dashboard are Python classes that inherit from the `Dashboard.Module` base class. Each module implements specific methods to produce a section in the visual dashboard.

```mermaid
classDiagram
    class "Dashboard.Module" {
        <<abstract>>
        +label()
        +lines(width, height, style_changed)
        +attributes()
        +commands()
    }
    
    "Dashboard.Module" <|-- "Source"
    "Dashboard.Module" <|-- "Assembly"
    "Dashboard.Module" <|-- "Variables"
    "Dashboard.Module" <|-- "Stack"
    "Dashboard.Module" <|-- "Memory"
    "Dashboard.Module" <|-- "Registers"
    "Dashboard.Module" <|-- "Threads"
    "Dashboard.Module" <|-- "Expressions"
    "Dashboard.Module" <|-- "Breakpoints"
    "Dashboard.Module" <|-- "History"
    
    class "Source" {
        +scroll()
    }
    
    class "Memory" {
        +watch()
        +unwatch()
        +clear()
    }
    
    class "Expressions" {
        +watch()
        +unwatch()
        +clear()
    }
```

Sources: [.gdbinit:1094-1166](), [.gdbinit:1170-2359]()

### Module Base Class

The `Dashboard.Module` abstract base class defines the interface that all modules must implement:

- `label()`: Returns the module title displayed in the divider
- `lines(term_width, term_height, style_changed)`: Generates the module content as a list of strings
- `attributes()`: Defines module-specific configurable attributes
- `commands()`: Defines module-specific commands

These methods are the foundation of the module system, allowing each module to provide specialized functionality while maintaining a consistent interface.

Sources: [.gdbinit:1094-1166]()

### Module Lifecycle

Modules are instantiated once at initialization time and kept during the entire GDB session. The dashboard controller manages the module lifecycle.

```mermaid
sequenceDiagram
    participant "Dashboard" as D
    participant "ModuleInfo" as MI
    participant "Module" as M
    
    D->>D: load_modules()
    loop For each module class
        D->>MI: create ModuleInfo
        MI->>M: instantiate
        MI->>MI: register commands
    end
    
    D->>D: render()
    loop For each enabled module
        D->>M: lines(width, height, style_changed)
        M-->>D: return formatted content
    end
```

Sources: [.gdbinit:475-480](), [.gdbinit:492-578]()

## Available Modules

The GDB Dashboard provides ten built-in modules, each targeting a specific aspect of debugging information:

| Module | Description | Key Features |
|--------|-------------|-------------|
| Source | Displays program source code | Syntax highlighting, current line highlighting, breakpoint indication |
| Assembly | Shows disassembled code | View machine instructions, highlight current instruction |
| Variables | Shows arguments and locals of selected frame | Compact/expanded views, value formatting |
| Stack | Shows call stack trace | Frame details, optional arguments and locals |
| History | Lists recent value history entries | Shows recent expression evaluations from GDB |
| Memory | Inspects memory regions | Watch specific regions, highlight changes |
| Registers | Shows CPU registers and values | Highlights changed values, customizable register list |
| Threads | Lists available threads | Shows thread status and location |
| Expressions | Watches user expressions | Evaluate and track custom expressions |
| Breakpoints | Displays breakpoints list | Shows all types of breakpoints, conditions, hit counts |

Sources: [.gdbinit:1170-2359]()

### Module Details

Here's more detailed information about each module:

#### Source Module

Displays the program source code around the current execution point. It automatically retrieves the source file and highlights the current line and any existing breakpoints.

**Key features:**
- Syntax highlighting (using Pygments if available)
- Current line highlighting
- Breakpoint indication
- Scrollable view

**Commands:**
- `dashboard source scroll [N]`: Scroll by N steps or reset if no argument

Sources: [.gdbinit:1170-1330]()

#### Assembly Module

Shows disassembled code surrounding the program counter, marking the current instruction and the instructions constituting the current statement.

**Key features:**
- Display of machine instructions with addresses
- Optional display of opcodes
- Function offset information
- Instruction highlighting

**Commands:**
- `dashboard assembly scroll [N]`: Scroll by N steps or reset if no argument

Sources: [.gdbinit:1331-1560]()

#### Variables Module

Shows arguments and local variables of the selected frame.

**Key features:**
- Toggle between arguments and locals display
- Compact or expanded view
- Value formatting with dereferenced pointers
- Optional alignment and sorting

Sources: [.gdbinit:1562-1648]()

#### Stack Module

Displays the current stack trace including function names and file locations.

**Key features:**
- Function name and location information
- Address and offset display
- Optional display of arguments and locals per frame
- Customizable frame count limit

Sources: [.gdbinit:1650-1789]()

#### History Module

Lists the last entries of the GDB value history.

**Key features:**
- Displays recent values referenced by `$N` in GDB
- Customizable number of entries

Sources: [.gdbinit:1791-1819]()

#### Memory Module

Allows inspection of memory regions and tracking changes.

**Key features:**
- Watch specific memory regions
- Display memory in hex and ASCII representation
- Highlight memory changes
- Cumulative change tracking

**Commands:**
- `dashboard memory watch [EXPR] [LEN]`: Watch memory region
- `dashboard memory unwatch [EXPR]`: Stop watching a region
- `dashboard memory clear`: Clear all watched regions

Sources: [.gdbinit:1821-1985]()

#### Registers Module

Shows CPU registers and their values, highlighting changes.

**Key features:**
- Displays register values in a columnar layout
- Highlights changed values
- Customizable register list
- Flexible layout options

Sources: [.gdbinit:1986-2109]()

#### Threads Module

Lists currently available threads with their status.

**Key features:**
- Display thread IDs and names
- Show thread locations
- Option to skip running threads
- Option to show threads from all inferiors

Sources: [.gdbinit:2110-2172]()

#### Expressions Module

Watches user-defined expressions and displays their values.

**Key features:**
- Track custom expressions
- Support for custom radix display
- Dynamic evaluation on each stop

**Commands:**
- `dashboard expressions watch [EXPR]`: Add expression to watch
- `dashboard expressions unwatch [N]`: Remove expression by index
- `dashboard expressions clear`: Clear all expressions

Sources: [.gdbinit:2173-2266]()

#### Breakpoints Module

Displays the list of breakpoints with their properties.

**Key features:**
- Shows breakpoint addresses and locations
- Indicates enabled/disabled state
- Displays conditions and hit counts
- Support for all breakpoint types (breakpoints, watchpoints, catchpoints)

Sources: [.gdbinit:2271-2359]()

## Module Integration

Each module is integrated into the dashboard through a `ModuleInfo` wrapper that manages its state and commands.

```mermaid
flowchart TB
    subgraph "Dashboard System"
        D["Dashboard"]
        MI["ModuleInfo"]
        CMD["Commands"]
        
        D -->|"creates"| MI
        MI -->|"registers"| CMD
    end
    
    subgraph "Module Implementation"
        M["Module Instance"]
        L["label()"]
        LN["lines()"]
        A["attributes()"]
        C["commands()"]
        
        M -->|"provides"| L
        M -->|"provides"| LN
        M -->|"provides"| A
        M -->|"provides"| C
    end
    
    MI -->|"wraps"| M
    
    UI["User Interface"]
    D -->|"renders to"| UI
    CMD -->|"controls"| M
```

Sources: [.gdbinit:726-786]()

## Module Configuration

Each module can define configurable attributes through its `attributes()` method, which allows users to customize its behavior.

```mermaid
flowchart LR
    subgraph "Module Configuration"
        A["attributes() method"]
        DR["Default Values"]
        C["Configuration Command"]
        U["User Configuration"]
        
        A -->|"defines"| DR
        A -->|"processed by"| C
        U -->|"applied via"| C
    end
    
    subgraph "Dashboard System"
        D["Dashboard"]
        SC["StyleCommand"]
        
        D -->|"creates"| SC
    end
    
    A -->|"registered with"| SC
```

For example, the Source module defines these attributes:

| Attribute | Purpose | Default |
|-----------|---------|---------|
| height | Height of the module (0 = full height) | 10 |
| tab-size | Number of spaces for tabs | 4 |
| path | Show path in module label | false |
| highlight-line | Highlight entire current line | false |

To configure a module attribute, use the command:
```
dashboard <module> -style <attribute> <value>
```

Sources: [.gdbinit:1023-1090](), [.gdbinit:1124-1148]()

## Module Commands

Modules can define custom commands through the `commands()` method. These commands are registered with the dashboard command system and are accessible via:

```
dashboard <module> <command> [arguments]
```

For example, the Memory module provides these commands:
- `dashboard memory watch <expr> [length]`: Watch a memory region
- `dashboard memory unwatch <expr>`: Stop watching a region
- `dashboard memory clear`: Clear all watched regions

Sources: [.gdbinit:1151-1166](), [.gdbinit:787-786]()

## Module Rendering

When the dashboard is rendered, each enabled module is asked to produce its content through the `lines()` method:

```mermaid
sequenceDiagram
    participant "GDB" as G
    participant "Dashboard" as D
    participant "Module" as M
    
    G->>G: Stop at breakpoint
    G->>D: Fire stop event
    D->>D: on_stop()
    D->>D: render()
    
    loop For each enabled module
        D->>M: lines(width, height, style_changed)
        activate M
        note right of M: Module generates content
        M-->>D: Return list of strings
        deactivate M
        D->>D: Format with divider
    end
    
    D->>G: Display formatted output
```

The rendering process takes into account the terminal dimensions and styling preferences, allowing modules to adapt their output to the available space.

Sources: [.gdbinit:492-578]()

## Layout Management

The dashboard layout determines which modules are displayed and in what order. The layout can be configured with the `dashboard -layout` command.

For example, to show only the Source, Variables, and Registers modules in that order:
```
dashboard -layout source variables registers
```

Modules can be disabled by prefixing with `!`:
```
dashboard -layout source !variables registers
```

For more details on layout configuration, see [Command Reference](#5).

Sources: [.gdbinit:934-1022]()

---

